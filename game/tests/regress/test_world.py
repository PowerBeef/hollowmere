# SPDX-License-Identifier: MIT
"""Regression tests: lights, the Sister's path finding, doors, walking along walls."""
import math

from PIL import Image

import harness
import hm
from hm import CR_WAIT

GRID = 64 * 64          # the light grid: 64 x 64 half-tile cells, light in the low five bits
LIGHT_GRID = 0x02000000  # g_lightgrid (engine.h: the start of EWRAM)


# How often the lamps alone are looked at for the brightest each cell gets.
# (A candle's brightest step comes up about one time in four: with the ten
# looks this test first took, a cell's brightest was missed one time in
# twenty, and a later flicker read as a trail. Sixty do not miss it.)
LAMPS = 60


def test_lantern_leaves_no_light_behind(t):
    """The light of the Sister's lantern goes with her: where she has walked,
    and after she is gone, the light grid shows only what the lamps give."""
    def dump(tag):
        return [f"dump {LIGHT_GRID:#x} {GRID} {{out}}/{tag}.bin"]

    def grid(tag):
        return [b & 31 for b in open(f"{t.out}/{tag}.bin", 'rb').read()]
    L = hm.boot() + hm.dismiss() + ["run 300"] + hm.dismiss() + [f"poke8 {{g_player+{hm.PL_FROZEN}}} 1"]     # (held still: she takes no notice)
    for k in range(LAMPS):
        L += ["run 7"] + dump(f"lamps{k}")                   # the lamps alone, flickering
    L += hm.spawn(3.0, hm.CR_PATROL, settle=0)
    for k in range(4):
        L += ["run 180", f"expect8 {{g_cr}} == {hm.CR_PATROL} she is on her rounds"] + dump(f"walk{k}") + ["peeks32 {g_cr+4}", "peeks32 {g_cr+8}"]
    L += hm.dismiss() + ["run 30"] + dump('gone')
    v = t.run(L).values()
    most = [max(c) for c in zip(*(grid(f"lamps{k}") for k in range(LAMPS)))]
    moved = set()
    for k in range(4):
        x, y = v[2 * k] >> 15, v[2 * k + 1] >> 15            # where she is, in light cells; the lantern reaches seven
        moved.add((x, y))
        lit = grid(f"walk{k}")
        trail = [i for i in range(GRID) if lit[i] > most[i] and max(abs((i & 63) - x), abs((i >> 6) - y)) > 7]
        t.check(not trail, f"after {3 * (k + 1)} s: {len(trail)} cells out of the lantern's reach are lit by it: a trail")
    t.check(len(moved) >= 3, "she did not walk")
    left = [i for i, (a, b) in enumerate(zip(grid('gone'), most)) if a > b]
    t.check(not left, f"{len(left)} cells are still lit after she is gone")


def test_lamps_flicker_at_the_same_rate_at_15_fps(t):
    """The dining-room candles flicker ten times a second at 20 frames a
    second and at 15."""
    cell = (15 << 6) | 23                                    # the light cell at the candles (11.5, 7.5)
    L = hm.boot() + hm.dismiss() + ["run 300"] + hm.dismiss() + hm.teleport(11.5, 9.3, 90)      # facing the wall: a quick frame
    for vblanks in (3, 4):                                    # per frame: 20 and 15 frames a second
        L += [f"poke8 {{g_minFrames}} {vblanks}", "run 120", "peek32 {g_renderCount}"]
        for _ in range(600):
            L += ["run 1", f"peek8 {LIGHT_GRID + cell:#x}"]
        L += ["peek32 {g_renderCount}"]
    v = t.run(L).values()
    rate = []
    for k in range(2):
        part = v[k * 602:(k + 1) * 602]
        frames, levels = part[-1] - part[0], [x & 31 for x in part[1:-1]]
        changes = sum(1 for a, b in zip(levels, levels[1:]) if a != b)
        rate.append((frames / 10, changes / 10))
    (fps20, f20), (fps15, f15) = rate
    t.check(19 <= fps20 <= 20.5 and 14 <= fps15 <= 15.5, f"frame rates {fps20} and {fps15}: the test did not set them")
    t.check(f20 >= 5 and f15 >= 5, f"the candles change {f20} and {f15} times a second: no flicker to compare")
    t.check(abs(f20 - f15) <= 0.2 * max(f20, f15), f"the candles change {f20} times a second at 20 fps and {f15} at 15 fps")


def test_door_locked_after_she_chose_her_way(t):
    """Chasing the player into the drawing room, the Sister heads for its
    corridor door. Locked before she gets there, the door stays shut and she
    comes round through the hall instead of giving up."""
    CORRIDOR_DOOR, HALL_DOOR, DS_LOCKED = 5, 8, 4          # doors (2,5,N) and (4,7,W) of chapter I

    def door(i):
        return f"{{g_doors+{16 * i + 4}}}"
    L = hm.boot() + hm.dismiss() + ["run 300"] + hm.dismiss()
    L += [f"expect8 {{g_doors+{16 * CORRIDOR_DOOR}}} == 2 door {CORRIDOR_DOOR} is the drawing room's", f"expect8 {{g_doors+{16 * HALL_DOOR + 1}}} == 7 door {HALL_DOOR} is the hall's"]
    L += hm.teleport(12.5, 4.5, 180) + hm.spawn(6.0, hm.CR_CHASE)                  # she stands in the corridor at (6.5, 4.5)
    L += hm.teleport(1.5, 5.5, 90, settle=10)                                      # the player: in the drawing room, by that door
    L += [f"poke8 {{g_state+{64 + CORRIDOR_DOOR}}} {DS_LOCKED}", "run 600"]
    L += [f"peek16 {door(CORRIDOR_DOOR)}", f"peek16 {door(HALL_DOOR)}", "peeks32 {g_cr+4}", "peeks32 {g_cr+8}", f"peek16 {{g_state+{hm.DEATHS}}}"]
    shut, hall, x, y, deaths = t.run(L).values()
    t.check(shut == 0, "she opened the locked door")
    t.check(hall > 0 and (deaths or (x < 4 << 16 and y >= 5 << 16)),
            f"she did not come round through the hall (hall door {hall}, she is at {x / 65536:.1f}, {y / 65536:.1f}, deaths {deaths})")


def test_door_keeps_its_face_when_it_opens(t):
    """A door just off its latch looks like the shut one, handle and hinges on
    the same sides, from both rooms. (The leaf's picture was mirrored: the
    handle jumped over to the hinges as the door began to move.)"""
    from PIL import ImageChops, ImageFilter, ImageStat
    DOOR, OPEN = 16, 4                                        # Door (engine.h): its size, .open
    # the study's door (single) and the dining room's (double), from both
    # sides, and where in the view to look: the leaf, or the left one of two
    doors = [(3, 5.5, 4.95, 270, 80, 160), (3, 5.5, 2.9, 90, 80, 160), (7, 7.8, 6.5, 0, 64, 118), (7, 10.2, 6.5, 180, 64, 118)]
    L = hm.boot() + hm.dismiss() + ["run 300"] + hm.dismiss() + hm.HUD_OFF + harness.FULL_DETAIL
    for i, (d, x, y, a, _, _) in enumerate(doors):
        L += hm.teleport(x, y, a, settle=30) + ["poke32 {g_dbgFreeze} 4000", "poke16 {g_minLight} 22"]
        for tag, open_ in (('shut', 0), ('ajar', 0x200)):
            L += [f"poke16 {{g_doors+{d * DOOR + OPEN}}} {open_}", "run 12", f"shot {{out}}/{tag}{i}.ppm"]
        L += [f"poke16 {{g_doors+{d * DOOR + OPEN}}} 0", "poke32 {g_dbgFreeze} 0", "run 12"]
    t.run(L)
    for i, (d, x, y, a, c0, c1) in enumerate(doors):
        box = (c0, 40, c1, 130)
        shut, ajar = (t.image(f"{tag}{i}.ppm").crop(box).filter(ImageFilter.BoxBlur(3)) for tag in ('shut', 'ajar'))     # (not the grain)
        def off(im):
            return sum(ImageStat.Stat(ImageChops.difference(shut, im)).mean)
        same, turned = off(ajar), off(ajar.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
        t.check(same < 0.8 * turned, f"door {d} from ({x}, {y}): ajar it differs from shut by {same:.1f}, mirrored by {turned:.1f}")


def test_strafing_is_as_fast_to_either_side(t):
    """Strafing along a wall gets as far to the left as to the right, also
    while running into it. (Wherever two tiles of the wall met, the player was
    pushed back on the way west and north: up to a tenth of the speed was lost
    on that side, and at a slant nearly all of it.)"""
    RUN = 2750 / 65536                                       # tiles a tick (player.c)
    STRAFE, TICKS = 1300 / 65536, 64
    # a wall of three tiles, its middle just before the player, who faces it;
    # the slant is how far he is turned away from the side he strafes to
    walls = [(7.5, 4.22, 270, "north wall of the corridor"), (3.78, 2.25, 0, "east wall of the library"), (0.22, 2.0, 180, "west wall of the library")]
    cases = [(w, slant, key, side) for w in walls for slant in (0, 12) for key, side in (('L', 1), ('R', -1))]
    L = hm.boot() + hm.dismiss() + ["run 300"]
    for (x, y, a, _), slant, key, side in cases:
        L += hm.dismiss() + hm.teleport(x, y, a + side * slant, settle=20) + ["hold UP|B", "run 12", "peeks32 {g_player}", "peeks32 {g_player+4}"]
        L += [f"hold UP|B|{key}", f"run {TICKS}", "hold -", "run 8", "peeks32 {g_player}", "peeks32 {g_player+4}"]
    v = [n / 65536 for n in t.run(L).values()]
    went = [abs(v[4 * i + 2] - v[4 * i]) + abs(v[4 * i + 3] - v[4 * i + 1]) for i in range(len(cases))]
    for i in range(0, len(cases), 2):
        (_, _, _, wall), slant = cases[i][:2]
        want = TICKS * (STRAFE * math.cos(math.radians(slant)) - RUN * math.sin(math.radians(slant)))
        t.check(all(abs(w - want) < 0.08 for w in went[i:i + 2]),
                f"{wall}, slant {slant}: {went[i]:.2f} tiles to the left and {went[i + 1]:.2f} to the right, not {want:.2f}")
