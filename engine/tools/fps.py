#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Frame rate with the detail governor on: fps.py OUTDIR [--turn] [--only a,b] [--min FPS]
For each of the game's benchmark views (tests/views.py): settle, then count
the frames rendered over 180 vblanks (59.73 a second). --turn holds LEFT while
measuring, so the view sweeps round the room. Exits 1 when a view is below
--min (default: the game's MIN_FPS) in any emulator.

Timed in mGBA and, once `make harness-nba` has built it, in a cycle-accurate
emulator as well: mGBA leaves out some of the waiting on video memory, so a
frame can fit there and not on the hardware. EMULATOR=mgba or EMULATOR=nba
times in one of them only."""
import os
import sys
import paths
import harness
import views as V

VBLANK_HZ = 16777216 / 280896


def script(views, turn, out):
    L = harness.boot() + harness.dismiss()
    level = 0
    for lv, n, x, y, d in views:
        if lv != level:
            L += harness.load_level(lv) + harness.dismiss()
            level = lv
        L += harness.teleport(x, y, d) + ["poke32 {g_govOff} 0"] + harness.dismiss() + ["run 120"] + harness.dismiss(0)
        L += [f"echo {n}", "peek32 {g_renderCount}", "peek32 {g_vblanks}"]
        if turn: L.append("hold LEFT")
        L += ["run 180", "hold -", "peek32 {g_renderCount}", "peek32 {g_vblanks}", "peek8 {g_quality}",
              "peek32 {g_profUpdate}", "peek32 {g_profRaw}", f"shot {out}/{n}.ppm"]
    return L


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    a = sys.argv[2:]
    turn, only, floor = False, None, getattr(V, 'MIN_FPS', 0)
    while a:
        if a[0] == '--turn': turn = True; a = a[1:]
        elif a[0] == '--only': only = a[1].split(','); a = a[2:]
        elif a[0] == '--min': floor = float(a[1]); a = a[2:]
        else: sys.exit(f"fps.py: unknown option {a[0]}\n{__doc__}")
    views = [v for v in V.VIEWS if not only or v[1] in only]
    if not views:
        sys.exit("fps.py: no such view")
    emus = harness.emulators()
    fps, line, slow = {}, {n: '' for _, n, *_ in views}, []
    for emu, path in emus.items():
        folder = os.path.join(out, emu)
        r = harness.run(script(views, turn, folder), folder, 'fps', harness=path)
        rows = [(n, v) for n, v in r.sections() if len(v) >= 7]
        if len(rows) != len(views):
            print(f"fps.py: {len(views) - len(rows)} views gave no numbers in {emu}", file=sys.stderr)
            return 1
        fps[emu] = []
        for n, (r0, v0, r1, v1, q, upd, raw) in rows:
            f = (r1 - r0) * VBLANK_HZ / max(1, v1 - v0)
            fps[emu].append(f)
            if f < floor: slow.append(f"{n} ({emu})")
            line[n] += f"{f:7.1f} {q:5d} {upd:8,d} {raw:10,d} {'<-' if f < floor else '  '}"
    print(f"{'':>10}" + ''.join(f"  {harness.emulator(p):<34}" for p in emus.values()))
    print(f"{'view':>10}" + f"{'fps':>7} {'level':>5} {'update':>8} {'render':>10}   " * len(emus))
    for n, l in line.items():
        print(f"{n:>10}{l.rstrip()}")
    if 'nba' not in emus:
        print("(timed in one emulator: `make harness-nba` builds the cycle-accurate one)")
    print("(an emulator's model of the hardware: nothing here has been run on a console)")
    print(f"{'mean':>10} " + ', '.join(f"{sum(f) / len(f):5.1f} fps in {harness.emulator(emus[e])}" for e, f in fps.items()))
    if slow:
        print(f"fps.py: below {floor} fps at: {', '.join(slow)}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    harness.main(main)
