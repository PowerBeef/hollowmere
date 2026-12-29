#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Frame pacing where the game is slowest: pace.py OUTDIR [--only a,b]
Records the vblank of every page change, with the governor, the sound and the
game running, at the game's benchmark views, its slow places and its moving
scenes (VIEWS, SLOW and MOVING in tests/views.py): 180 vblanks standing still,
130 moving. For each scene and emulator it prints
    fps       page changes a second (19.9 is the most: three vblanks a frame)
    on time   the share of frames that stayed up for three vblanks
    level     the mean detail level of those frames (0 = full)
and then the means, the scenes under 19.5 fps and the scenes that never left
the lowest detail. Times in both emulators, as fps.py does."""
import os
import sys
import paths
import harness
import views as V

VBLANK_HZ = 16777216 / 280896
STILL, MOVING = 180, 130


def script(scenes):
    L = harness.boot() + harness.dismiss() + ["run 320"] + harness.dismiss()
    level = 0
    for lv, n, x, y, d, keys, lines in scenes:
        if lv != level:
            L += harness.dismiss(12) + harness.load_level(lv) + ["run 320"] + harness.dismiss()
            level = lv
        L += harness.dismiss() + harness.teleport(x, y, d) + ["poke32 {g_govOff} 0"] + harness.dismiss(60 if keys else 120)
        L += lines + ([f"hold {keys}"] if keys else [])
        L += [f"echo {n}"] + ["run 1", "peek32 {g_lastFlip}", "peek8 {g_quality}"] * (MOVING if keys else STILL) + ["hold -"]
        if lines:           # (whatever they set going ends with the level)
            L += harness.load_level(lv) + ["run 320"] + harness.dismiss()
    return L


def pacing(v):
    """(fps, share of frames on time, mean level, always at the lowest?) of a scene's peeks."""
    flips, levels = v[0::2], v[1::2]
    new = [i for i in range(1, len(flips)) if flips[i] != flips[i - 1]]
    up = [flips[b] - flips[a] for a, b in zip(new, new[1:])]
    if not up:
        return None
    q = [levels[i] for i in new[1:]]
    return VBLANK_HZ * len(up) / sum(up), sum(u <= 3 for u in up) / len(up), sum(q) / len(q), min(q)


def scenes_of(only=None):
    s = [(*v, None, []) for v in V.VIEWS + getattr(V, 'SLOW', [])] + list(getattr(V, 'MOVING', []))
    return sorted((x for x in s if not only or x[1] in only), key=lambda x: x[0])


def measure(scenes, out):
    """{emulator: {scene: pacing()}}"""
    table = {}
    for emu, path in harness.emulators().items():
        r = harness.run(script(scenes), out, f'pace_{emu}', timeout=1500, harness=path)
        table[emu] = {n: pacing(v) for n, v in r.sections() if len(v) >= 2 * MOVING}
        if len(table[emu]) != len(scenes) or None in table[emu].values():
            raise harness.HarnessError(f"not every scene gave its numbers in {emu}")
    return table


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    a = sys.argv[2:]
    only = a[1].split(',') if len(a) == 2 and a[0] == '--only' else None
    if a and not only:
        sys.exit(f"pace.py: unknown option {a[0]}\n{__doc__}")
    scenes = scenes_of(only)
    if not scenes:
        sys.exit("pace.py: no such scene")
    emus, table = harness.emulators(), measure(scenes, out)
    print(f"{'':>16}" + ''.join(f"  {harness.emulator(p):<26}" for p in emus.values()))
    print(f"{'scene':>16}" + "     fps  on time  level   " * len(emus))
    first = table[next(reversed(emus))]
    for n in sorted(first, key=lambda n: first[n][0]):
        print(f"{n:>16}" + ''.join(f"  {t[n][0]:6.1f} {100 * t[n][1]:7.0f}% {t[n][2]:6.1f}   " for t in table.values()).rstrip())
    print(f"{'mean':>16}" + ''.join(f"  {sum(x[0] for x in t.values()) / len(t):6.2f} {100 * sum(x[1] for x in t.values()) / len(t):7.0f}% "
                                    f"{sum(x[2] for x in t.values()) / len(t):6.2f}   " for t in table.values()).rstrip())
    lowest = max(x[3] for t in table.values() for x in t.values())
    for what, count in (("under 19.5 fps", lambda x: x[0] < 19.5), (f"always at level {lowest}", lambda x: x[3] == lowest)):
        print(f"{what:>16}" + ''.join(f"  {sum(map(count, t.values())):6d} of {len(t)}{'':14}" for t in table.values()).rstrip())


if __name__ == '__main__':
    harness.main(main)
