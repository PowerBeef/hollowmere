#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The figures the documents point to: figures.py OUTDIR [--record] [--house]
Measures the build (what fills the cartridge, the stack, the frame rate and
detail of the scenes of pace.py in both emulators) and compares it with the
game's tests/FIGURES.md. Exits 1 if one of them has moved further than its
tolerance: the file would no longer be true. --record writes it anew.

--house measures the frame rate from every sixth place and heading of the
levels as well (sweep.py --fps --every 6, about half an hour) and records that
part of the file, with the date and the ROM it was measured on. The check
leaves that part alone."""
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import paths
import harness

FILE = os.path.join(paths.TESTS, 'FIGURES.md')
HOUSE = '## Over the whole house'
HEAD = f"""# Figures

Written by `python3 engine/tools/figures.py build/figures --record`: do not edit it by hand. `check.py` measures the first two tables again and fails when a figure has moved further than the last column allows. Every speed is an emulator's: nothing here has been run on a console.
"""
MB = 1e6


def cartridge():
    """[(label, text, number, tolerance)]"""
    linked = re.findall(r'\.incbin "([^"]+)"', open(os.path.join(paths.GEN, 'data.s')).read())      # (gen/bin may hold pieces of an older build)
    def blobs(kind):
        f = [os.path.join(paths.ROOT, p) for p in linked if os.path.basename(p).startswith(kind + '_')]
        return sum(map(os.path.getsize, f)) / MB, len(f)
    rows = [('The cartridge', f"{os.path.getsize(paths.RELEASE_ROM) / MB:.1f} MB", .3)]
    for label, kind in (('Wall textures, each in seven layouts', 'wt'), ('Sounds', 'snd'), ("Sprites: the enemy's frames at four sizes, items", 'spr'), ('Textures of the models', 'pt')):
        size, n = blobs(kind)
        rows.append((f"{label}", f"{size:.1f} MB in {n:,} pieces", .3))
    return rows


def stack(out):
    text = subprocess.run([sys.executable, paths.tool('stackcheck.py'), os.path.join(out, 'stack')], capture_output=True, text=True).stdout
    m = {tag: (int(size), int(deep)) for tag, size, deep in re.findall(r'^(\w+) +main stack: (\d+) bytes, deepest use (\d+)', text, re.M)}
    if 'release' not in m:
        raise harness.HarnessError(f"stackcheck.py gave no figures:\n{text}")
    return [('Fast RAM left for the stack', f"{m['release'][0]:,} bytes", 100), ('... the deepest use seen of it, in random play of every level', f"{max(d for _, d in m.values()):,} bytes", 100)]


def speed(out):
    """rows with one value for each emulator"""
    import pace
    table = pace.measure(pace.scenes_of(), out)
    if len(table) < 2:
        raise harness.HarnessError("the figures are taken in both emulators: make harness-nba")
    T = list(table.values())
    n = len(T[0])
    slowest = min(T[-1], key=lambda s: T[-1][s][0])
    rows = [(f"Mean of {n} scenes", [f"{sum(x[0] for x in t.values()) / n:.1f} fps" for t in T], .2),
            (f"The slowest, `{slowest}`", [f"{t[slowest][0]:.1f} fps" for t in T], .4),
            ('Scenes under 19.5 fps', [f"{sum(x[0] < 19.5 for x in t.values())}" for t in T], 1),
            ('Frames on time (three refreshes)', [f"{100 * sum(x[1] for x in t.values()) / n:.0f}%" for t in T], 1.5),
            ('Mean detail level (0 is full, 6 the lowest)', [f"{sum(x[2] for x in t.values()) / n:.1f}" for t in T], .3)]
    return [harness.emulator(p) for p in harness.emulators().values()], rows


def house(out):
    subprocess.run([sys.executable, paths.tool('sweep.py'), out, '--fps', '--every', '6'], stdout=subprocess.DEVNULL)      # (exits 1 when a view is slow)
    with open(os.path.join(out, 'fps.json')) as f:
        v = [x for level in json.load(f).values() for x in level.values()]
    with open(paths.RELEASE_ROM, 'rb') as f:
        rom = hashlib.sha256(f.read()).hexdigest()[:8]
    n, fps, q = len(v), [x[3] for x in v], [x[4] for x in v]
    rows = [('Places and headings, standing still for two seconds each', f"{n:,}"), ('Under 19.5 fps', f"{sum(f < 19.5 for f in fps)}"),
            ('The slowest', f"{min(fps):.1f} fps"), ('At full detail', f"{100 * q.count(0) / n:.0f}%"),
            ('At the half-width levels, 5 and 6', f"{q.count(5)} and {q.count(6)}")]
    day = datetime.date.today()
    return (f"{HOUSE}\n\nMeasured in {harness.emulator()} on {day.day} {day:%B %Y}, on the release ROM `{rom}`, by `figures.py --house`; not measured again by the checks.\n\n"
            + "| | |\n|---|---|\n" + ''.join(f"| {a} | {b} |\n" for a, b in rows))


def number(text):
    return float(re.search(r'[\d,.]*\d', text)[0].replace(',', ''))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1 or set(sys.argv[1:]) - {args[0], '--record', '--house'}:
        sys.exit(__doc__)
    out = os.path.abspath(args[0])
    os.makedirs(out, exist_ok=True)
    old = ''
    if os.path.exists(FILE):
        with open(FILE) as f:
            old = f.read()
    emus, fast = speed(out)
    plain = cartridge() + stack(out)
    new = (HEAD + "\n## The build\n\n| | | May move by |\n|---|---|---|\n" + ''.join(f"| {a} | {b} | {tol:g} |\n" for a, b, tol in plain)
           + "\n## The hardest scenes\n\nThe benchmark views, the slowest places, walks, turns and the pursuits (`views.py`), with the detail governor on. 19.9 fps is the most: three refreshes a frame.\n\n"
           + f"| | {' | '.join(emus)} | May move by |\n|---|{'---|' * len(emus)}---|\n" + ''.join(f"| {a} | {' | '.join(b)} | {tol:g} |\n" for a, b, tol in fast) + "\n")
    whole = '--house' in sys.argv
    if whole or '--record' in sys.argv:
        part = house(out) if whole else old[old.index(HOUSE):] if HOUSE in old else ''
        with open(FILE, 'w') as f:
            f.write(new + part)
        print(f"figures: wrote {os.path.relpath(FILE)}")
        return 0
    was = {r[0]: r[1:] for r in re.findall(r'^\| ([^|]+) \| (.+) \|$', old.split(HOUSE)[0], re.M)}
    wrong = []
    for label, now, tol in [(a, [b], t) for a, b, t in plain] + fast:
        before = was.get(label, ('',))[0].split(' | ')[:len(now)]
        if len(before) != len(now) or not all(before) or any(abs(number(a) - number(b)) > tol for a, b in zip(before, now)):
            wrong.append(f"{label}: {' and '.join(now)}, not {' and '.join(before) or 'recorded'}")
    for w in wrong:
        print(f"  {w}")
    print(f"figures: {len(plain) + len(fast) - len(wrong)} of {len(plain) + len(fast)} as recorded in {os.path.relpath(FILE)}"
          + (f" (figures.py {args[0]} --record writes it anew)" if wrong else ""))
    return 1 if wrong else 0


if __name__ == '__main__':
    harness.main(main)
