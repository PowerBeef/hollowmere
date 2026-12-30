#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Records the pictures, loops and trailer of the README from the built game:

  make all test-rom harness && make GAME=examples/minimal assets all test-rom
  python3 docs/capture.py OUT [stills] [loops] [trailer]

OUT gets stills/*.png (the example game's too), walk.gif, door.gif, fire.gif,
sister.png and trailer.mp4 (loops and trailer need ffmpeg). pieces.png, some
furniture in detail and as the game draws it, is made in Blender instead:

  python3 art/workshop/build.py --pairs OUT/pieces.png

The scenes are staged: the test ROM's debug commands place the player and cue
the Night Sister, and the text over the view is hidden. From there the game
runs as it does for a player, and every picture is one it drew. The title is
the release ROM's.
"""
import os
import shutil
import subprocess
import sys
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'engine' / 'tools'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import paths
import harness as h
import hm

VIEW = (0, 18, 240, 134)            # the 3D view between the cinema bars
SHOWN = 3                           # refreshes a frame stays up
RATE = '262144/13167'               # frames a second: 59.7275 / 3
CAPTIONS = ["poke8 {g_settings+5} 1"]

# level, name, x, y, degrees[, keys to hold and for how many refreshes]
ROOMS = [
    (0, 'gallery', .98, 4.5, 0), (0, 'library', 3.65, 3.27, 220), (0, 'clock', 5.25, 6.5, 180), (0, 'stairs', 4.6, 8.3, 20), (0, 'dining', 9.5, 5.5, 40),
    (1, 'passage', 7.5, 2.6, 90), (1, 'spring', 9.75, 9.78, 54),
    (2, 'ward', 4.50, 3.65, 270), (2, 'nursery', 3.38, 5.4, 128),
    (3, 'nave', 10.98, 8.33, 270), (3, 'east', 9.52, 4.46, 328),
]


def level(n, wait=360):
    return h.boot() + h.dismiss(48) + (h.load_level(n) if n else []) + [f"run {wait}"] + h.dismiss(48)


def save(ppm, png, box=None, scale=4):
    """The picture, enlarged by whole pixels, with the few colours it has."""
    im = Image.open(ppm).convert('RGB')
    if box:
        im = im.crop(box)
    im = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
    n = len(im.getcolors(1 << 24))
    if n <= 256:
        im = im.quantize(n, dither=Image.Dither.NONE)
    im.save(png, optimize=True)


def stills(out, raw):
    def rooms(lv):
        L = level(lv) + hm.HUD_OFF
        for l, name, x, y, a in ROOMS:
            if l == lv:
                L += h.teleport(x, y, a, settle=150) + h.dismiss(30) + [f"shot {raw}/{name}.ppm"]
        h.run(L, raw, f'rooms{lv}')

    def plates(_):
        h.run(h.boot()[:3] + ['run 180', f'shot {raw}/title.ppm'], raw, 'title', rom=paths.RELEASE_ROM, elf=paths.RELEASE_ELF)
        L = h.boot() + h.dismiss(48)
        for lv in range(4):
            L += h.load_level(lv, 138) + [f'shot {raw}/chapter-{lv + 1}.ppm', 'run 310'] + h.dismiss(48)
        h.run(L, raw, 'plates')

    def menus(_):
        found = ["poke32 {g_state+8} 7"]                                # the first three notes
        L = level(0) + h.teleport(2.0, 2.45, 270, settle=90) + ['tap A', 'run 60', f'shot {raw}/ledger.ppm'] + ['tap A', 'run 30'] * 4 + ['run 420']
        L += h.dismiss(48) + h.teleport(5.25, .95, 270, settle=90) + ['tap A', 'run 60', f'shot {raw}/letter.ppm'] + ['tap A', 'run 30'] * 3
        for x, y in ((2, 7.4), (11.5, 6.0), (9.2, 3.3), (12.7, 1.6), (12.6, 3.2), (3.0, 4.5), (6.5, 8.2)):
            L += h.dismiss(8) + h.teleport(x, y, 270, settle=40)        # (so that the map knows the rooms)
        L += h.dismiss(48) + found
        L += ['tap START', 'run 40', 'tap DOWN', 'run 10', 'tap A', 'run 60', f'shot {raw}/map.ppm', 'tap B', 'run 30']
        L += ['tap DOWN', 'run 10', 'tap A', 'run 40', 'tap DOWN', 'run 20', f'shot {raw}/journal.ppm', 'tap B', 'run 30']
        L += ['tap DOWN', 'run 10', 'tap A', 'run 40'] + ['tap DOWN', 'run 8'] * 4 + ['tap RIGHT', 'run 20', f'shot {raw}/options.ppm']
        h.run(L, raw, 'menus')

    def cues(_):
        L = level(0, 900) + CAPTIONS + h.teleport(6.5, 9.5, 0) + hm.start_event(hm.event_id(0, 'musicbox'), 50) + [f'shot {raw}/cue-east.ppm']
        L += h.teleport(6.5, 9.5, 180, 52) + [f'shot {raw}/cue-west.ppm']
        h.run(L, raw, 'cues')

    def minimal(_):
        rom = ROOT / 'build' / 'minimal' / 'dev' / 'minimal-dev.gba'
        if not rom.exists():
            raise h.HarnessError("the example game is not built: make GAME=examples/minimal assets all test-rom")
        h.run(['run 150', 'hold UP', 'run 12', 'hold -', 'run 20', f'shot {raw}/minimal.ppm'], raw, 'minimal', rom=str(rom), elf=str(rom.with_suffix('.elf')))

    jobs = [(rooms, lv) for lv in range(4)] + [(plates, 0), (menus, 0), (cues, 0), (minimal, 0)]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for job in [pool.submit(f, a) for f, a in jobs]:
            job.result()
    (out / 'stills').mkdir(exist_ok=True)
    for ppm in sorted(raw.glob('*.ppm')):
        room = ppm.stem in [r[1] for r in ROOMS]
        save(ppm, out / 'stills' / (ppm.stem + '.png'), VIEW if room else None, 4 if room else 3)


# The moving scenes: level, name, x, y, degrees, lines before the first
# picture, [(keys, refreshes[, lines before them])...]
HEARTH = [f"poke8 {{g_state+{hm.LIGHT_LEVEL + 12}}} {hm.HS_BURNING}",
          f"poke8 {{g_player+{hm.PL_FROZEN}}} 1"]                       # (held still, the player goes unnoticed: until she kneels)
CALM = ["poke8 {g_settings+4} 1"]           # Options -> Motion: reduced
SCENES = [
    (0, 'corridor', .98, 4.5, 0, [], [('-', 12), ('UP', 330)]),
    (0, 'clock', 6.6, 6.5, 180, [], [('-', 60), ('UP', 54), ('-', 240)]),
    (1, 'passage', 7.5, 2.6, 90, [], [('-', 30), ('UP', 216), ('-', 60)]),
    (1, 'works', 9.5, 8.6, 320, [], [('-', 40), ('LEFT', 15), ('-', 90), ('RIGHT', 24), ('-', 130)]),
    (2, 'ward', 4.50, 3.65, 270, [], [('-', 60), ('UP', 60), ('-', 30), ('RIGHT', 12), ('-', 40), ('LEFT', 12), ('-', 90)]),
    (2, 'nursery', 3.38, 5.4, 128, [], [('-', 60), ('RIGHT', 10), ('-', 90), ('LEFT', 14), ('-', 150)]),
    (3, 'attic', 3.98, 2.6, 215, [], [('-', 70), ('RIGHT', 12), ('-', 90), ('LEFT', 12), ('-', 120)]),
    (3, 'nave', 10.98, 8.38, 270, [], [('-', 60), ('UP', 230), ('-', 140)]),
    (3, 'chase', 10.98, 6.5, 270, hm.spawn(5.0, hm.CR_CHASE, 6), [('DOWN', 78), ('-', 60)]),
    (3, 'glass', 10.92, 2.04, 32, [], [('-', 70), ('LEFT', 9), ('-', 100)]),
    (0, 'door', 2.2, 7.4, 277, CALM, [('-', 36), ('-', 110, hm.spawn(2.95, hm.CR_CHASE, 0))]),
    (2, 'hearth', 4.35, 1.05, 57, CALM + HEARTH, [('-', 780), ('-', 780, [f"poke8 {{g_player+{hm.PL_FROZEN}}} 0"])]),
]


def record(raw, names):
    """Each scene's pictures, one for every frame the game shows, and its sound."""
    def one(scene):
        lv, name, x, y, a, before, keys = scene
        L = level(lv) + hm.HUD_OFF + h.teleport(x, y, a, settle=90) + (h.dismiss(30) if not before else []) + before + [f"audio {raw}/{name}.wav"]
        n = 0
        for key, refreshes, *extra in keys:
            L += (extra[0] if extra else []) + [f"hold {key}"]
            for _ in range(refreshes // SHOWN):
                if name == 'hearth':
                    L.append(f"poke16 {{g_cr+{hm.CR_ALERT}}} 0")
                L += [f"run {SHOWN}", f"shot {raw}/{name}{n:04d}.ppm", "peek8 {g_cr}", "peek32 {g_lastFlip}",
                      f"peek8 {{g_state+{hm.LIGHT_LEVEL + 12}}}"]
                n += 1
        v = h.run(L + ["audio -"], raw, name, timeout=900).values()
        return name, n, v[0::3], v[1::3], v[2::3]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        return {r[0]: r[1:] for r in pool.map(one, [s for s in SCENES if s[1] in names])}


def by_the_fire(take):
    """(first, cold, last) picture of the hearth scene: from the door opening until she has got up from the cold hearth."""
    n, states, _, hearth = take
    cold = hearth.index(hm.HS_DEAD)
    up = max(i for i, s in enumerate(states) if s == hm.CR_TEND)
    return cold - 82, cold, min(up + 8, n)


def ffmpeg(*args, feed):
    """Runs it with the pictures of `feed` (bytes objects) as its input."""
    if not shutil.which('ffmpeg'):
        raise h.HarnessError("the loops and the trailer need ffmpeg")
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *map(str, args)], stdin=subprocess.PIPE)
    for picture in feed:
        p.stdin.write(picture)
    p.stdin.close()
    if p.wait():
        raise h.HarnessError("ffmpeg failed")


def gif(path, pictures, width, delay):
    """A loop of the 3D view with one palette for all its pictures."""
    views = [Image.open(p).convert('RGB').crop(VIEW) for p in pictures]
    n = width // views[0].width
    raw = (v.resize((v.width * n, v.height * n), Image.Resampling.NEAREST).tobytes() for v in views)
    ffmpeg('-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f"{views[0].width * n}x{views[0].height * n}", '-r', f"100/{delay}", '-i', '-', '-vf',
           'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', '-loop', 0, path, feed=raw)
    print(f"{path.name}: {len(views)} pictures, {len(views) * delay / 100:.1f} s, {path.stat().st_size / 1e6:.1f} MB")


def loops(out, raw):
    R = record(raw, ['corridor', 'clock', 'passage', 'ward', 'nave', 'chase', 'door', 'hearth'])
    pick = lambda name, a, b, step=1: [raw / f"{name}{i:04d}.ppm" for i in range(a, min(b, R[name][0]), step)]
    gif(out / 'walk.gif', pick('corridor', 0, 84, 2) + pick('clock', 14, 60, 2) + pick('passage', 4, 74, 2) + pick('ward', 14, 40, 2)
        + pick('nave', 14, 112, 2) + pick('chase', 0, 46, 2), 720, 10)
    caught = next((i for i, s in enumerate(R['door'][1]) if s == hm.CR_KILL), R['door'][0])
    first, cold, last = by_the_fire(R['hearth'])
    gif(out / 'door.gif', pick('door', 0, caught), 480, 5)
    gif(out / 'fire.gif', pick('hearth', first, last), 480, 5)
    (out / 'stills').mkdir(exist_ok=True)
    save(raw / f"door{caught - 5:04d}.ppm", out / 'stills' / 'door.png', VIEW)
    save(raw / f"hearth{cold - 12:04d}.ppm", out / 'stills' / 'hearth.png', VIEW)
    save(raw / f"chase{R['chase'][0] - 6:04d}.ppm", out / 'stills' / 'pursuit.png')
    strip(out / 'sister.png', [(raw / f"hearth{i:04d}.ppm", x) for i, x in ((cold - 52, 100), (cold - 24, 72), (cold - 10, 72), (cold + 26, 72))]
          + [(raw / f"door{caught - 9:04d}.ppm", 65), (raw / f"door{caught - 3:04d}.ppm", 112)])


def font(size):
    return ImageFont.truetype(str(ROOT / 'game' / 'assets' / 'fonts' / 'texgyrebonum-bold.otf'), size)


def strip(path, frames):
    """Crops of the view side by side, twice their size: (picture, the crop's left edge)."""
    w, tall, gap, edge = 246, 2 * (VIEW[3] - VIEW[1]), 7, 13
    im = Image.new('RGB', (edge * 2 + len(frames) * w + (len(frames) - 1) * gap, tall + 50), (9, 19, 28))
    ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=(112, 88, 44))
    for i, (ppm, x) in enumerate(frames):
        a = Image.open(ppm).convert('RGB').crop((x, VIEW[1], x + w // 2, VIEW[3]))
        im.paste(a.resize((w, tall), Image.Resampling.NEAREST), (edge + i * (w + gap), 25))
    im.save(path, optimize=True)


# The trailer: scene, first and last picture, the line under the view. "title"
# is the release ROM's own title screen, "end" a closing card.
CUT = [
    ('title', 0, 196, None), ('corridor', 2, 112, 'I  ·  The House'), ('clock', 0, 108, None), ('passage', 0, 96, 'II  ·  Beneath'), ('works', 2, 98, None),
    ('ward', 2, 100, 'III  ·  The Wards'), ('nursery', 2, 92, None), ('hearth', None, None, None), ('attic', 0, 72, 'IV  ·  The Chapel'),
    ('nave', 2, 142, None), ('door', None, None, None), ('chase', 0, 46, None), ('glass', 0, 58, None), ('end', 0, 70, None),
]
CREAM = (236, 214, 170)
SIZE = (960, 640)
FADE = 7                            # pictures at each end of a scene


def sound(path, first, last):
    """The scene's stereo sound between two pictures, faded at both ends."""
    with wave.open(str(path)) as w:
        rate, data = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, 2).astype(np.float32)
    per = rate * SHOWN * 280896 / 2 ** 24
    part = data[int(first * per):int(last * per)]
    want = int(last * per) - int(first * per)
    part = np.concatenate([part, np.zeros((want - len(part), 2), np.float32)])
    f = min(int(FADE * per), want // 2)
    ramp = np.linspace(0, 1, f)[:, None]
    part[:f] *= ramp
    part[-f:] *= ramp[::-1]
    return rate, part


def trailer(out, raw):
    R = record(raw, [c[0] for c in CUT])
    n = CUT[0][2]
    L = h.boot()[:1] + ['run 100', f"audio {raw}/title.wav"]
    for i in range(n):
        L += [f"run {SHOWN}", f"shot {raw}/title{i:04d}.ppm"]
    h.run(L + ['audio -'], raw, 'title', rom=paths.RELEASE_ROM, elf=paths.RELEASE_ELF)
    first, _, last = by_the_fire(R['hearth'])
    caught = next(i for i, s in enumerate(R['door'][1]) if s == hm.CR_KILL)
    ends = dict(hearth=(first + 4, last), door=(6, caught))
    cut = [(name, *ends.get(name, (a, b)), line) for name, a, b, line in CUT]
    per = SHOWN * 280896 / 2 ** 24      # seconds a picture stays

    def pictures():
        for name, a, b, line in cut:
            for i in range(a, b):
                if name == 'end':
                    im = Image.new('RGB', SIZE)
                    lines = [((480, 300), 'HOLLOWMERE', 54), ((480, 362), f"The Water Count  ·  {version()}", 26)]
                else:
                    im = Image.open(raw / f"{name}{i:04d}.ppm").convert('RGB').resize(SIZE, Image.Resampling.NEAREST)
                    lines = [((480, 596), line, 26)] if line else []
                for at, text, size in lines:
                    ImageDraw.Draw(im).text(at, text, CREAM, font(size), 'mm')
                k = min(1., (i - a + 1) / FADE, (b - i) / FADE)
                yield im.tobytes() if k == 1 else (np.asarray(im) * k).astype(np.uint8).tobytes()

    tracks = [sound(raw / f"{name}.wav", a, b) for name, a, b, _ in cut if name != 'end']
    rate = tracks[0][0]
    silence = np.zeros((int((cut[-1][2] - cut[-1][1]) * rate * per), 2), np.float32)
    with wave.open(str(raw / 'mix.wav'), 'wb') as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(np.clip(np.concatenate([t for _, t in tracks] + [silence]), -32768, 32767).astype('<i2').tobytes())
    ffmpeg('-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % SIZE, '-r', RATE, '-i', '-', '-i', raw / 'mix.wav',
           '-c:v', 'libx264', '-preset', 'veryslow', '-crf', 20, '-tune', 'animation', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
           '-movflags', '+faststart', '-metadata', f"title=Hollowmere {version()}  ·  The Water Count",
           '-metadata', 'comment=Game Boy Advance, recorded in mGBA. Staged scenes from all four chapters with the sound of the game.',
           out / 'trailer.mp4', feed=pictures())
    print(f"trailer.mp4: {sum(b - a for _, a, b, _ in cut) * per:.1f} s, {(out / 'trailer.mp4').stat().st_size / 1e6:.1f} MB")


def version():
    with open(ROOT / 'game' / 'src' / 'game.h') as f:
        v = next(l.split('"')[1] for l in f if l.startswith('#define GAME_VERSION'))
    return v[1:].removesuffix('.0')


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    out = Path(sys.argv[1]).resolve()
    parts = sys.argv[2:] or ['stills', 'loops', 'trailer']
    h.symbols()
    h.symbols(paths.RELEASE_ELF)
    for part in parts:
        raw = ROOT / 'build' / 'capture' / part
        raw.mkdir(parents=True, exist_ok=True)
        out.mkdir(parents=True, exist_ok=True)
        globals()[part](out, raw)


if __name__ == '__main__':
    h.main(main)
