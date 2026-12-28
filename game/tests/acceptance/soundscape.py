# SPDX-License-Identifier: MIT
"""The Water Count. Inspect the linked bank, then listen to the live mixer
and exercise the retail options with buttons and a fresh cartridge."""
from pathlib import Path
import hashlib, os, re, struct, sys, wave
import numpy as np
sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness as h, hm, music, sounds
sys.path.insert(0, os.path.join(paths.TESTS, 'regress'))
from test_audio import table, VOICE, MIX_LEN
from test_perf import watch, frames_of


def check_bank():
    data = Path(paths.RELEASE_ROM).read_bytes()
    _, entries = table(paths.RELEASE_ROM, paths.RELEASE_ELF)
    assert len(entries) == len(sounds.BANK) == len(set(sounds.BANK)) == 89
    hashes = set()
    for name, (address, length, loop) in zip(sounds.BANK, entries):
        offset = address - 0x08000000
        assert 0 <= offset and offset + length <= len(data), name
        assert 0 < length < 1 << 20 and loop == int(name in sounds.LOOPS), name
        pcm = np.frombuffer(data, np.int8, length, offset)
        hashes.add(hashlib.sha256(pcm).digest())
        assert abs(pcm.mean()) < 3 and pcm.std() > 4, name
        assert -120 <= pcm.min() and pcm.max() <= 120, name
        if loop:
            assert pcm[0] == pcm[-1], name
        if name == 'overture':
            assert length == music.lullaby()[1] * MIX_LEN
    assert len(hashes) == len(entries)
    for name, sequence in music.SEQUENCES.items():
        notes, end = sequence()
        assert notes and notes == sorted(notes)
        assert all(0 <= t < end and 0 < note < 128 and 0 < gain <= 255
                   for t, note, gain in notes), name
    print(len(entries), 'distinct samples,', len(sounds.LOOPS), 'closed loops and',
          len(music.SEQUENCES), 'sequences checked')


def check_world(out):
    count, _ = table(paths.ROM, paths.ELF)
    def snapshot(name):
        return [f'dump {{g_voices}} {count * VOICE} {out}/{name}.bin',
                f'dump {{s_last}} 32 {out}/{name}.txt',
                f'dump {{s_on}} 1 {out}/{name}.on']
    def voices(name):
        buf = (out / (name + '.bin')).read_bytes()
        active = {}
        for i in range(count):
            left, right, index, on = struct.unpack_from('<hhHB', buf, i*VOICE+20)
            if on:
                active[sounds.BANK[index]] = (left, right)
        return active
    def caption(name):
        if not (out / (name + '.on')).read_bytes()[0]:
            return ''
        return (out / (name + '.txt')).read_bytes().split(b'\0')[0].decode()
    def flag(name):
        header = (Path(paths.GEN) / 'assets.h').read_text()
        key = int(re.search(r'#define FLAG_' + name + r' (\d+)', header)[1])
        return [f'poke8 {{g_state+{hm.FLAGS+key//8}}} {1 << (key%8)}']
    s = h.boot() + hm.dismiss() + ['run 800', 'poke8 {g_settings+5} 1']
    s += h.teleport(6.5, 9.5, 0) + hm.start_event(hm.event_id(0, 'musicbox'), 50)
    s += snapshot('east') + [f'shot {out}/east.ppm']
    s += h.teleport(6.5, 9.5, 180, 52) + snapshot('west') + [f'shot {out}/west.ppm']
    s += flag('L1_KEY') + ['run 80'] + snapshot('key')
    s += h.teleport(1.5, 4.5, 0) + hm.spawn(9, hm.CR_CHASE, 42) + snapshot('chase')
    s += hm.dismiss(320) + snapshot('safe')
    s += h.load_level(1) + snapshot('cold') + flag('L2_POWER') + ['run 250'] + snapshot('power')
    s += h.load_level(2) + snapshot('ward') + h.load_level(3, 420) + snapshot('attic')
    s += [f'shot {out}/attic.ppm']
    s += hm.start_event(hm.event_id(3, 'nave'), 95) + snapshot('nave')
    s += hm.start_event(hm.event_id(3, 'lantern'), 30) + snapshot('lantern')
    s += ['run 45'] + snapshot('bell')
    h.run(s, str(out), 'world')
    for name in ('east','west','key','chase','safe','cold','power','ward','attic','nave','lantern','bell'):
        print(name, voices(name), caption(name))
    assert 'amb_house' in voices('east')
    for pose, sign, label in [('east', 1, '< Music box'), ('west', -1, 'Music box  >')]:
        left, right = voices(pose)['musicbox_phrase']
        assert sign * (left - right) > 0 and caption(pose) == label
    assert 'musicbox_phrase' not in voices('key')
    assert caption('key') == '' and caption('safe') == ''
    assert caption('chase').startswith('Wet steps')
    assert voices('chase')['amb_house'][0] < voices('safe')['amb_house'][0]
    assert 'pursuit' in voices('chase') and 'pursuit' not in voices('safe')
    assert 'amb_basement' in voices('cold') and 'motor' not in voices('cold')
    assert 'motor' in voices('power') and 'motor' not in voices('ward')
    assert 'amb_ward' in voices('ward')
    assert {'amb_chapel', 'count'} <= voices('attic').keys()
    assert caption('attic') == 'One. Two. Three.  >'
    assert not {'count', 'harmonium'} & voices('nave').keys()
    assert set(voices('lantern')) == {'cscream'}
    assert 'bell' in voices('bell') and 'cbreath' not in voices('bell')


def check_floors(out):
    # Walk from real room poses. No forced materials, step counters or sounds.
    scenes = [
        (0, 6.40, 10.32, 264, 'stone'), (0, .98, 4.5, 0, 'step'),
        (0, 3.32, 6.0, 143, 'parquet'), (0, 7.6, 3.4, 300, 'tile'),
        (1, 9.5, 8.6, 320, 'concrete'), (1, 9.75, 9.78, 54, 'water'),
        (2, .6, 4.5, 0, 'carpet'), (3, 10.98, 8.33, 270, 'choir'),
    ]
    assert {scene[-1] for scene in scenes} == set(sounds.SURFACES)
    count, _ = table(paths.ROM, paths.ELF)
    s = hm.boot() + hm.dismiss() + ['run 280']
    previous = 0
    for level, x, y, angle, surface in scenes:
        if level != previous:
            s += hm.load_level(level) + hm.dismiss(70)
        previous = level
        s += hm.teleport(x, y, angle, settle=24) + ['hold UP']
        for i in range(9):
            s += ['run 7', f'dump {{g_voices}} {VOICE*count} {out}/{surface}{i}.bin']
        s += ['hold -', 'run 60']
    h.run(s, str(out), 'walk')
    for *_, expected in scenes:
        heard = set()
        for i in range(9):
            buf = (out / f'{expected}{i}.bin').read_bytes()
            for j in range(count):
                k, on = struct.unpack_from('<HB', buf, j*VOICE+24)
                if on and sounds.BANK[k][:-1] in sounds.SURFACES:
                    heard.add(sounds.BANK[k])
        assert heard and {name[:-1] for name in heard} == {expected}, (expected, heard)
    print('All eight floor materials matched the live footfalls')


def check_caption_budget(out):
    # Vary the phase of the 16-tick caption poll relative to a path search
    # and a lighting change. One phase exceeded the chase update budget
    # when the HUD expanded the entire width of a short line.
    # (The worst update depends on the moment the chase starts. Over 32 of
    # them v3.0.0 reaches 104,668 cycles, which these four just miss.)
    for offset in (0, 4, 8, 12):
        s = h.boot() + hm.dismiss() + [f'run {600+offset}', 'poke8 {g_settings+5} 1']
        s += h.teleport(1.5, 4.5, 0) + hm.spawn(9, hm.CR_CHASE) + ['echo chase']
        for x in (1.5, 2.5) * 3:
            s += h.teleport(x, 4.5, 0, settle=0) + watch(24)
        results = h.run(s + ['peek8 {g_cr}'], str(out), f'caption{offset}')
        readings = dict(results.sections())['chase']
        worst = max(update for update, _ in frames_of(readings[:-1]).values())
        print('Caption chase', offset, 'worst update', worst)
        assert readings[-1] == hm.CR_CHASE and worst < 115000


def check_mute(out):
    save = out / 'sound.sav'
    save.unlink(missing_ok=True)
    title = h.boot()[:3]
    s = title + hm.act(12, 'DOWN') + hm.act(30) + hm.act(12, 'DOWN')
    s += hm.act(12, 'LEFT')*3 + hm.act(12, 'DOWN')*3 + hm.act(20, 'RIGHT') + hm.act(40, 'B')
    checks = ['expect8 {g_settings+1} == 0', 'expect8 {g_settings+5} == 1',
              'expect8 {g_masterVol} == 0']
    h.run(s + checks, str(out), 'options', rom=paths.RELEASE_ROM, save=str(save))
    h.run(title + checks + [f'audio {out}/mute.wav', 'run 125', 'audio -'],
          str(out), 'muted', rom=paths.RELEASE_ROM, save=str(save))
    with wave.open(str(out/'mute.wav')) as f:
        assert f.getnchannels() == 2 and f.getsampwidth() == 2
        samples = np.frombuffer(f.readframes(f.getnframes()), '<i2').reshape(-1, 2)
        assert len(samples) >= f.getframerate()
        assert np.ptp(samples[-f.getframerate():].astype(np.int32), axis=0).max() <= 2
    print('Retail cold boot retained captions and produced silence')


if __name__ == '__main__':
    target = Path(sys.argv[1]).resolve()
    target.mkdir(parents=True, exist_ok=True)
    check_bank()
    check_mute(target)
    check_world(target)
    check_floors(target)
    check_caption_budget(target)
