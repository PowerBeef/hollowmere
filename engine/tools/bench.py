#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Fixed-view benchmark: bench.py OUTDIR [--lod N] [--only name,name] [--split N] [--whalf N] [--hd TILES] [--band N] [--vhalf N]
                      bench.py OUTDIR --budget | --record
Prints, for each of the game's benchmark views (tests/views.py), the cycles
each render stage takes with the world frozen and interrupts off, and writes
OUTDIR/bench.png. 20 fps is 3 vblanks: 842,688 cycles a frame, less the
interrupts and the game's update.

--budget draws every view at full detail, at half width and at the lowest detail in each emulator
that is built and compares the cycles with the game's tests/budget.json. It
exits 1 when a view costs over 1% more. (The frame rate cannot show that: the
detail governor pays for extra work with detail, and the frames stay on time.)
--record writes the file anew. Lower the budget in the commit that made the
drawing cheaper; raise it only when the picture is worth the cycles."""
import json
import os
import sys
import paths
import harness
from PIL import Image, ImageDraw
try:
    from views import VIEWS          # the game's benchmark views (tests/views.py)
except ModuleNotFoundError:
    VIEWS = []

BUDGET = os.path.join(paths.TESTS, 'budget.json')
SLACK = 0.01
LEVELS = [('full detail', []), ('half width', harness.HALF_DETAIL), ('lowest', harness.LOWEST_DETAIL)]        # (the governor's levels 0, 5 and 6)
RUNF = int(os.environ.get("RUNF", "30"))       # vblanks from the teleport to the reading (any other gives the same numbers)
# From here on each view is a function of the level's start state, the camera
# and the knobs alone: the lamps' flicker and the flashlight's sway would
# otherwise move the render column with the vblank it is read at.
FREEZE = ["poke32 {g_dbgFreeze} 4000", "run 4"]


def script(views, lod=256, knobs=(), noirq=1, wait=RUNF):
    """The harness script visiting the views; echoes each view's name before its counters."""
    L = harness.boot() + harness.dismiss() + FREEZE
    level = 0
    for lv, n, x, y, d in views:
        if lv != level:
            L += ["poke32 {g_dbgFreeze} 0", "run 4"] + harness.load_level(lv) + harness.dismiss() + FREEZE
            level = lv
        L += harness.teleport(x, y, d, settle=0)
        # (the drawer saves and restores g_halfDist around single props, which
        # can undo a poke in the middle of a frame: send the knobs over several)
        L += (["poke32 {g_govOff} 1", f"poke32 {{g_lodScale}} {lod}", f"poke32 {{g_profNoIrq}} {noirq}",
               "poke32 {g_floorSplit} 0", "poke32 {g_wallHalfLh} 0", f"poke32 {{g_halfDist}} {0x24000}",
               "poke32 {g_fullC0} 0", "poke32 {g_fullC1} 240", "poke32 {g_vhalf} 0"] + list(knobs) + ["run 1"]) * 8
        L += [f"run {wait}", f"shot {{out}}/{n}.ppm", f"echo {n}",
              "peek32 {g_profStage}", "peek32 {g_profStage+4}", "peek32 {g_profStage+8}", "peek32 {g_profStage+12}",
              "peek32 {g_profRaw}", "peek32 {g_profUpdate}", "peek32 {g_profIrq}",
              "peek32 {g_objPub+4}", "peek32 {g_objPub+8}", "peek32 {g_objPub+12}", "peek32 {g_lodScale}"]
    return L


def costs(out, emu, path):
    """{view: [cycles to draw it at each of LEVELS]} in one emulator."""
    got = {}
    for i, (_, knobs) in enumerate(LEVELS):
        L = [l for l in script(VIEWS, knobs=knobs) if not l.startswith('shot')]
        r = harness.run(L, out, f"budget_{emu}{i}", timeout=600, harness=path)
        for n, v in r.sections():
            if len(v) >= 11: got.setdefault(n, []).append(v[4])
    if sorted(got) != sorted(v[1] for v in VIEWS) or any(len(v) != len(LEVELS) for v in got.values()):
        raise harness.HarnessError(f"not every view gave its numbers in {emu}")
    return got


def budget(out, record):
    """--budget and --record: the cost of every view against tests/budget.json."""
    if not VIEWS:
        sys.exit("bench.py: this game has no benchmark views")
    emus = {harness.emulator(path): costs(out, emu, path) for emu, path in harness.emulators().items()}
    if record:
        old = json.load(open(BUDGET)) if os.path.exists(BUDGET) else {}
        old.update(emus)
        with open(BUDGET, 'w') as f:
            f.write('{\n' + ',\n'.join(f'  "{e}": {{\n' + ',\n'.join(f'    "{n}": {json.dumps(v)}' for n, v in d.items()) + '\n  }'
                                       for e, d in old.items()) + '\n}\n')
        print(f"budget: wrote {os.path.relpath(BUDGET)}")
        return 0
    want = json.load(open(BUDGET))
    over, compared = [], 0
    for e, d in emus.items():
        if e not in want:
            print(f"{e}: no budget was recorded in this version (recorded: {', '.join(want)})")
            continue
        print(f"{e}\n{'view':>10} " + ' '.join(f"{name:>18}" for name, _ in LEVELS) + "      (cycles, against the budget)")
        for n, v in d.items():
            if len(want[e].get(n, [])) != len(LEVELS):
                over.append((100, f"{n} is not in the budget"))
                continue
            change = [100 * (a / b - 1) for a, b in zip(v, want[e][n])]
            compared += len(LEVELS)
            print(f"{n:>10} " + ' '.join(f"{a:10,d} {c:+6.2f}%" for a, c in zip(v, change)))
            over += [(c, f"{n}, {LEVELS[i][0]}, {c:+.1f}% in {e}") for i, c in enumerate(change) if c > 100 * SLACK]
        if not over and min(sum(v[i] for v in d.values()) / sum(want[e][n][i] for n in d) for i in range(len(LEVELS))) < 1 - SLACK:
            print("cheaper than its budget: keep the gain with bench.py OUT --record")
    if not compared:
        print("bench.py: nothing to compare with", file=sys.stderr)
        return 1
    if over:
        print("bench.py: over budget: " + ', '.join(m for _, m in sorted(over, reverse=True)[:5]) + (', ...' if len(over) > 5 else ''), file=sys.stderr)
    print(f"budget: {compared} costs compared, {len(over)} over budget")
    return 1 if over else 0


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    if sys.argv[2:] in (['--budget'], ['--record']):
        return budget(out, sys.argv[2] == '--record')
    lod, only, knobs = 256, None, []
    a = sys.argv[2:]
    while a:
        if a[0] == '--lod': lod = int(a[1])
        elif a[0] == '--only': only = a[1].split(',')
        elif a[0] == '--split': knobs.append(f"poke32 {{g_floorSplit}} {int(a[1])}")
        elif a[0] == '--whalf': knobs.append(f"poke32 {{g_wallHalfLh}} {int(a[1])}")
        elif a[0] == '--hd': knobs.append(f"poke32 {{g_halfDist}} {int(float(a[1]) * 65536)}")
        elif a[0] == '--band': knobs += [f"poke32 {{g_fullC0}} {120 - int(a[1])}", f"poke32 {{g_fullC1}} {120 + int(a[1])}"]
        elif a[0] == '--vhalf': knobs.append(f"poke32 {{g_vhalf}} {int(a[1])}")
        else: sys.exit(f"bench.py: unknown option {a[0]}\n{__doc__}")
        a = a[2:]
    views = [v for v in VIEWS if not only or v[1] in only]
    if not views:
        sys.exit("bench.py: no such view")
    L = [l.replace('{out}', out) for l in script(views, lod, knobs)]
    r = harness.run(L, out, 'bench', timeout=600)
    print(f"{'view':>10} {'cast':>6} {'fl+wl':>6} {'occ':>6} {'objs':>6} {'3d':>7} {'render':>7} {'update':>6} {'irq':>5} {'props':>5} {'faces':>5} {'cols':>5} {'lod':>4}")
    tot = [0] * 6
    k = 0
    for n, v in r.sections():
        if len(v) < 11: continue
        cast, flo, wal, objs, rend, upd, irq, props, faces, cols, lodv = v[:11]
        v3 = cast + flo + wal + objs
        for i, q in enumerate((cast, flo, wal, objs, v3, rend)): tot[i] += q
        k += 1
        print(f"{n:>10} {cast:6d} {flo:6d} {wal:6d} {objs:6d} {v3:7d} {rend:7d} {upd:6d} {irq:5d} {props:5d} {faces:5d} {cols:5d} {lodv:4d}")
    if k != len(views):
        print(f"bench.py: {len(views) - k} views gave no numbers", file=sys.stderr)
        return 1
    print(f"{'mean':>10} " + ' '.join(f"{t // k:6d}" for t in tot[:4]) + f" {tot[4] // k:7d} {tot[5] // k:7d}")
    ims = [(n, Image.open(f"{out}/{n}.ppm").resize((480, 320), Image.NEAREST)) for _, n, *_ in views]
    cols = 2
    sheet = Image.new('RGB', (480 * cols, 330 * ((len(ims) + 1) // 2)), (40, 40, 40))
    for i, (n, im) in enumerate(ims):
        sheet.paste(im, ((i % cols) * 480, (i // cols) * 330))
        ImageDraw.Draw(sheet).text(((i % cols) * 480 + 4, (i // cols) * 330 + 2), n, fill=(255, 255, 0))
    sheet.save(f"{out}/bench.png")


if __name__ == '__main__':
    harness.main(main)
