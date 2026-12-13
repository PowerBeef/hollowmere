# SPDX-License-Identifier: MIT
"""Print the soundtrack to stereo WAVs with mGBA, from a built checkout.

python3 game/tests/acceptance/score.py OUT
The title is normal playback. For the remaining tracks, sit in Options
and cue the cartridge's mixer and sequencer in isolation. No changes to
the ROM or a player's save. These are listening arrangements, without
player movement, random events, danger or cuts between rooms.
"""
from pathlib import Path
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness as h, hm, sounds, music
sys.path.insert(0, os.path.join(paths.TESTS, 'regress'))
from test_audio import table, voice_pokes, VOICE, MIX_LEN

# Title, bed, level, free-running sequencer (tune, instrument, gain),
# additional voices (refresh, sound, left, right). All positions are in
# GBA refreshes so the title teeth and bowed parts share a downbeat.
TRACKS = [
    ('The Water Count', 'overture', 165, None, []),
    ('The Crossing', 'crossing', 127, None, []),
    ('The House', 'amb_house', 112, None,
        [(360, 'musicbox_phrase', 78, 106), (2410, 'clock_strike', 88, 57), (2560, 'clock_strike', 88, 57)]),
    ('Beneath', 'amb_basement', 112, None, [(1258, 'drip', 48, 95), (2564, 'whisper', 46, 29)]),
    ('The Empty Cot', 'amb_ward', 112, ('lullaby', 'musicbox', 70), []),
    ('Rounds', 'pursuit', 129, None, []),
    ('Vespers', 'amb_chapel', 112, ('vespers', 'harmonium', 80), [(970, 'count', 39, 66)]),
    ('The Little Bell', None, 0, ('ending', 'piano', 220), [(2120, 'afterimage', 157, 138)]),
    ('West', 'credits', 184, None, []),
]


def capture(index, dest):
    title, bed, volume, sequence, cues = TRACKS[index]
    nv, bank = table(paths.RELEASE_ROM, paths.RELEASE_ELF)
    def slot(i, name, left, right):
        id = sounds.BANK.index(name)
        data, samples, _ = bank[id]
        return voice_pokes(i, data=data, end=samples << 12, id=id, volL=left, volR=right)
    tag = '%02d' % (index + 1)
    recording = dest / (tag + '.wav')
    s = h.boot()[:3]
    if index:
        s += hm.act(16, 'DOWN') + hm.act(50)
        s += ['poke32 {s_seq} 0'] + [f'poke8 {{g_voices+{i*VOICE+26}}} 0' for i in range(nv)]
        s += ['run 12']
        if bed:
            s += slot(0, bed, volume, volume)
        if sequence:
            name, instrument, gain = sequence
            events, _ = music.SEQUENCES[name]()
            s += ['poke32 {s_seqIdx} 0', 'poke16 {s_seqT} 0', 'poke16 {s_seqLoop} 0',
                  f'poke32 {{s_seqLen}} {len(events)}', f'poke8 {{s_seqVol}} {gain}',
                  f'poke16 {{s_seqInst}} {sounds.BANK.index(instrument)}',
                  f'poke32 {{s_seq}} {h.symbols(paths.RELEASE_ELF)["mus_"+name]}']
    s += [f'audio {recording}']
    elapsed = 0
    for tick, name, left, right in cues:
        s += [f'run {tick-elapsed}'] + slot(nv-1, name, left, right)
        elapsed = tick
    frames = bank[sounds.BANK.index(bed)][1] // MIX_LEN if bed else 2550
    s += [f'run {frames-elapsed}', 'audio -']
    h.run(s, str(dest), tag, rom=paths.RELEASE_ROM)
    with wave.open(str(recording)) as f:
        signal = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float) / 32768
        assert f.getnchannels() == 2 and .002 < signal.std() and abs(signal).max() < 1
        print(tag, title, round(f.getnframes()/f.getframerate(), 2), 's',
              round(20*np.log10(abs(signal).max()), 1), 'dBFS peak', flush=True)


if __name__ == '__main__':
    target = Path(sys.argv[1]).resolve()
    target.mkdir(exist_ok=True, parents=True)
    for i in range(len(TRACKS)):
        capture(i, target)
