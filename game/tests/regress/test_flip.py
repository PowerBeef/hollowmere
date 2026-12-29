# SPDX-License-Identifier: MIT
"""Regression test: a finished frame goes up as soon as the beam allows
(late_flip in runtime.c), behind the top cinema bar if it has to."""
import harness
import hm


def test_a_frame_may_end_at_any_moment(t):
    """Holds every frame of a frozen view until a given moment of the lines
    around the top of the screen, and looks at each refresh: all must show
    the same picture. (A table of window edges stopped in the three cycles
    before its transfer once ran five lines late for one refresh, hence the
    fine steps through one line.) In both emulators: they disagree on what a
    register written in the middle of a line does."""
    moments = [line % 228 << 16 | n for line in range(224, 243) for n in range(0, 110, 10)]
    moments += [3 << 16 | b << 8 | a for a in range(0, 110) for b in range(8)]
    L = hm.boot() + hm.dismiss() + hm.load_level(3) + ["run 320"] + hm.dismiss() + hm.teleport(5.77, 6.23, 20.25, settle=60) + hm.dismiss(20)
    L += ["poke32 {g_dbgFreeze} 40000", "run 40", "poke32 {g_govOff} 1", "run 30", f"poke32 {{g_dbgPhase}} {200 << 16}", "run 12", "snap"]
    for i, m in enumerate(moments):
        L += [f"poke32 {{g_dbgPhase}} {m or 1}", "run 3"]
        for k in range(4):
            L += ["run 1", f"cmp {i}_{k}"]
    L += ["poke32 {g_dbgPhase} 0"]
    for emu, path in harness.emulators().items():
        seen = t.run(L, harness=path).cmps()
        bad = [(hex(moments[int(name.split("_")[0])]), c) for name, c in seen.items() if c[0]]
        t.check(len(seen) == 4 * len(moments), f"only {len(seen)} refreshes were compared in {emu}")
        t.check(not bad, f"{len(bad)} refreshes show another picture in {emu}; first: a frame held until g_dbgPhase {bad[:1]}")


def test_no_refresh_is_slept_through(t):
    """The frame loop looked whether its picture was up and, if not, went to
    sleep until an interrupt. A vertical blank between the two put the
    picture up and was over before the sleep began, which lasted a refresh
    longer. Ends the frames of a frozen view that takes three and a half
    refreshes at every few cycles around the start of the fourth's blank:
    each must stay up for four refreshes, none for five, and the game must
    count them all. (The refreshes are the harness's: a blank whose interrupt
    was lost is missing from the game's own count as well.)"""
    moments = [159 << 16 | b << 8 | a for a in range(50, 94) for b in (0, 3, 6)]
    L = hm.boot() + hm.dismiss() + ["run 300"] + hm.dismiss() + hm.teleport(6.30, 10.20, 285, settle=60) + hm.dismiss(20)
    L += ["poke32 {g_dbgFreeze} 40000", "run 40"] + harness.FULL_DETAIL + ["run 30", "echo free", "peek32 {g_profUpdate}", "peek32 {g_profRaw}"]
    for m in moments:
        L += [f"poke32 {{g_dbgPhase}} {m}", "run 12", f"echo {m:#x}"] + ["run 1", "peek32 {g_lastFlip}", "peek32 {g_vblanks}"] * 14
    L += ["poke32 {g_dbgPhase} 0"]
    for emu, path in harness.emulators().items():
        seen = t.run(L, harness=path).sections()
        work = sum(seen[0][1])
        t.check(3 * 280896 < work < 4 * 280896 - 30000, f"the view takes {work:,} cycles in {emu}: not the three and a half refreshes this needs")
        t.check(len(seen) == len(moments) + 1, f"only {len(seen) - 1} moments were tried in {emu}")
        bad = []
        for name, v in seen[1:]:
            flips, count = v[0::2], v[1::2]
            new = [i for i in range(1, len(flips)) if flips[i] != flips[i - 1]]
            up = {b - a for a, b in zip(new, new[1:])}
            lost = len(count) - 1 - (count[-1] - count[0])
            if up != {4} or lost > 0:
                bad.append(f"g_dbgPhase {name}: {sorted(up)} refreshes a frame, {lost} not counted")
        t.check(not bad, f"{len(bad)} of {len(moments)} moments lose a refresh in {emu}; first: {bad[:1]}")
