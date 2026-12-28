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
