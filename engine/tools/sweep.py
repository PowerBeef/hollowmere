#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Looks for pixels the renderer leaves undrawn, from every place the player
can stand: sweep.py OUTDIR [--every N] [--level L] [--views FILE] [--keep] [--rom ROM]
With --fps [--min FPS] it measures the frame rate at those places instead
(the governor on, two seconds a view after it has settled) and exits 1 when
a view is under FPS (default 19.5).

In every free quarter of every cell of every level (centre and four corners),
8 to 16 headings each, at four detail levels with the frame-rate governor
held: the 3D view is flooded with one colour, a frame is rendered, flooded
with another, rendered again. A pixel that differs between the two frames was
written by neither. --every N takes one view in N (the quick check); --level
limits it to one level; --views FILE to the view numbers in a JSON list;
--keep saves an image of every view with holes; --rom runs another test ROM
(its .elf beside it). Writes holes.json:
{level: {view number: [x, y, heading, {detail: pixels}]}}. Exits 1 when any
view has an undrawn pixel.

The view numbers of a level stay the same as long as its map does."""
import importlib
import json
import os
import sys

import paths
import harness
import audit
import levelc
sys.path.insert(0, paths.CONTENT)
import furniture  # noqa: E402
from manifest import LEVELS  # noqa: E402

R = 0.22            # the player's collision radius, with a little room
DETAIL = {  # governor level: full band half-width, floor split, vertical halving, wall half height, half distance, LOD scale
    0: (120, 0, 0, 0, 0x2400, 256),
    4: (120, 35, 1, 192, 0x1400, 384),
    5: (0, 35, 0, 400, 0, 512),
    6: (0, 35, 1, 400, 0, 768),
}
P0, P1, LEN = 0x06000000 + 2400, 0x0600A000 + 2400, 128 * 240      # the view's rows of both pages


def knobs(q):
    band, split, vh, whalf, hd, lod = DETAIL[q]
    return ["poke32 {g_govOff} 1", f"poke32 {{g_lodScale}} {lod}", f"poke32 {{g_floorSplit}} {split}",
            f"poke32 {{g_wallHalfLh}} {whalf}", f"poke32 {{g_halfDist}} {hd << 4}", f"poke32 {{g_fullC0}} {120 - band}",
            f"poke32 {{g_fullC1}} {120 + band}", f"poke32 {{g_vhalf}} {vh}"]


def flood(c):
    return [f"fill {P0:#x} {LEN} {c}", f"fill {P1:#x} {LEN} {c}"]


def hole_check(name, image=None):
    """Script lines: count the pixels of the current view that no frame writes
    (reported by the harness as CMP name count x0 y0 x1 y1). The game must be
    frozen (g_dbgFreeze) so that both frames show the same thing."""
    return flood(247) + ["run 24", "snap"] + flood(225) + ["run 24", f"cmp {name}" + (f" {image}" if image else "")]


def parsed(level):
    """(the compiled layout of a level index: cells, collision boxes; the room letters that are only a drop)"""
    mod = importlib.import_module(LEVELS[level])
    models = {n: fn() for n, fn in furniture.MODELS.items()}
    ids = dict(wall=audit.Any(), flat=audit.Any(), ptex=audit.Any(), model={k: 0 for k in models}, thing=audit.Any())
    return levelc.parse(mod, ids, models), {r for r, d in mod.ROOMS.items() if d.get('map') == 'void'}


def standable(level):
    """A function (x, y) -> can the player stand there, for a level index."""
    L, void = parsed(level)

    def free(x, y):
        cx, cy = int(x), int(y)
        if not (0 <= x < L.W and 0 <= y < L.H) or L.cell[cy][cx] == ' ' or L.cell[cy][cx] in void:
            return False
        return not any(x0 - R < x < x1 + R and y0 - R < y < y1 + R for (x0, y0, x1, y1) in L.boxes)
    free.size = (L.W, L.H)
    return free


def views_of(level):
    """[(number, x, y, heading)] for a level index."""
    free = standable(level)
    W, H = free.size
    out = []
    for cy in range(H):
        for cx in range(W):
            for k, (ox, oy) in enumerate([(0.5, 0.5), (0.23, 0.23), (0.77, 0.77), (0.23, 0.77), (0.77, 0.23)]):
                x, y = cx + ox, cy + oy
                if not free(x, y):
                    continue
                angs = [i * 22.5 for i in range(16)] if k == 0 else [11.25 + i * 45 + (k - 1) * 3 for i in range(8)]
                out += [(x, y, a) for a in angs]
    return [(i, x, y, a) for i, (x, y, a) in enumerate(out)]


def sweep(level, views, out, keep=False, rom=None, elf=None):
    """{view number: [x, y, heading, {detail: undrawn pixels}]} for the views with holes."""
    S = harness.boot() + harness.dismiss()
    if level:
        S += harness.load_level(level)
    S += ["run 300"] + harness.dismiss() + ["run 600"] + harness.dismiss()      # let the opening lines pass
    S += ["poke32 {g_dbgFreeze} 4000", "run 2"]
    # The half-resolution override in draw_prop saves and restores the
    # previous g_halfDist. A single poke in the middle of that draw can be
    # undone. Set it across several boundaries, then keep the whole pass
    # on the same profile. Always wait for the placement to finish.
    for q in DETAIL:
        S += knobs(q)
        S += [f"poke32 {{g_halfDist}} {DETAIL[q][4] << 4}", "run 1"] * 8
        for i, x, y, a in views:
            S += harness.teleport(x, y, a, settle=0) + ["run 12", "expect32 {g_debugCmd} == 0"]
            S += hole_check(f"{i}_{q}", f"{out}/L{level}_{i}_{q}.ppm" if keep else None)
    kw = dict(rom=rom, elf=elf) if rom else {}
    r = harness.run(S, out, f"L{level}", timeout=7200, **kw)
    pos = {i: (x, y, a) for i, x, y, a in views}
    bad = {}
    for name, c in r.cmps().items():
        if c[0]:
            i, q = (int(v) for v in name.split('_'))
            bad.setdefault(i, [*pos[i], {}])[3][q] = c[0]
    return bad


def fps_sweep(level, views, out, rom=None, elf=None):
    """{view number: (x, y, heading, frames a second, detail level)} for every view."""
    S = harness.boot() + harness.dismiss()
    if level:
        S += harness.load_level(level)
    S += ["run 300"] + harness.dismiss() + ["run 600"] + harness.dismiss() + ["poke32 {g_govOff} 0"]
    for i, x, y, a in views:
        S += harness.teleport(x, y, a) + harness.dismiss() + ["run 90", "peek32 {g_renderCount}", "run 120", "peek32 {g_renderCount}", "peek8 {g_quality}"]
    kw = dict(rom=rom, elf=elf) if rom else {}
    v = harness.run(S, out, f"fps{level}", timeout=7200, **kw).values()
    return {i: (x, y, a, (v[3 * k + 1] - v[3 * k]) / (120 / 59.7275), v[3 * k + 2]) for k, (i, x, y, a) in enumerate(views)}


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    os.makedirs(out, exist_ok=True)

    def opt(name, default=None):
        return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default
    every = int(opt('--every', 1))
    only = opt('--level')
    pick = set(json.load(open(opt('--views')))) if opt('--views') else None
    total, nviews, result = 0, 0, {}
    for lv in range(len(LEVELS)):
        if only is not None and lv != int(only):
            continue
        views = views_of(lv)
        if pick is not None:
            views = [v for v in views if v[0] in pick]
        views = views[::every]
        rom = opt('--rom')
        if '--fps' in sys.argv:
            least = float(opt('--min', 19.5))
            res = fps_sweep(lv, views, out, rom=rom, elf=rom[:-4] + '.elf' if rom else None)
            slow = {i: r for i, r in res.items() if r[3] < least}
            result[lv] = {i: list(r) for i, r in res.items()}
            nviews += len(views)
            total += len(slow)
            full = sum(1 for r in res.values() if r[4] == 0)
            print(f"level {lv}: {len(views)} views, {len(slow)} under {least:g} fps, {sum(1 for r in res.values() if r[3] < 15.5)} at 15 fps or less, "
                  f"{full} ({100 * full // max(1, len(views))}%) at full detail")
            for i, (x, y, a, f, q) in sorted(slow.items(), key=lambda kv: kv[1][3])[:12]:
                print(f"   view {i}: ({x:.2f}, {y:.2f}) heading {a:g}: {f:.1f} fps at detail level {q}")
            continue
        bad = sweep(lv, views, out, keep='--keep' in sys.argv, rom=rom, elf=rom[:-4] + '.elf' if rom else None)
        result[lv] = bad
        nviews += len(views)
        total += len(bad)
        worst = max((max(v[3].values()) for v in bad.values()), default=0)
        print(f"level {lv}: {len(views)} views, {len(bad)} with undrawn pixels" + (f" (worst {worst} pixels)" if bad else ""))
        for i, (x, y, a, d) in sorted(bad.items())[:12]:
            print(f"   view {i}: ({x:.2f}, {y:.2f}) heading {a:g}: " + ', '.join(f"detail {q}: {n}" for q, n in sorted(d.items())))
    if '--fps' in sys.argv:
        json.dump(result, open(os.path.join(out, 'fps.json'), 'w'), indent=1)
        print(f"sweep: {nviews} views, {total} under {float(opt('--min', 19.5)):g} fps")
        return 1 if total else 0
    json.dump(result, open(os.path.join(out, 'holes.json'), 'w'), indent=1)
    print(f"sweep: {nviews} views x {len(DETAIL)} detail levels, {total} with undrawn pixels")
    return 1 if total else 0


if __name__ == '__main__':
    harness.main(main)
