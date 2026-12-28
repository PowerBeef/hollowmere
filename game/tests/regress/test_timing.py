# SPDX-License-Identifier: MIT
"""The test ROM's timing screen (game/src/timing.dev.c): L and R held while it
starts. It is there for a real console; here it has to agree with bench.py."""
import json

import harness
import hm
import paths

VIEWS = ('hall', 'stairs', 'dining', 'corridor', 'generator', 'ward', 'chapel', 'boxroom')
SIZE, DONE = 12, 2


def test_timing_screen_agrees_with_the_budget(t):
    budget = json.load(open(paths.TESTS + '/budget.json'))
    for emu, path in harness.emulators().items():
        L = ["hold L|R", "run 400", "hold -"] + ["run 5200", f"expect8 {{g_timingState}} == {DONE} the table is not up yet"]
        L += [f"shot {{out}}/{emu}.ppm", "echo r"]
        L += [f"peek32 {{g_timing+{SIZE * i + 4 * j}}}" for i in range(len(VIEWS)) for j in range(3)]
        L += ["echo none", "peek8 {g_hasCheckpoint}"] + (["peek32 0x0E000000"] if emu == 'mgba' else [])
        r = dict(t.run(L, name=emu, harness=path).sections())
        v, want = r['r'], budget[harness.emulator(path)]
        t.check(r['none'] in ([0], [0, 0xFFFFFFFF]), f"the timing screen wrote a checkpoint in {emu}: {r['none']}")
        for i, n in enumerate(VIEWS):
            draw, work, rest = v[3 * i:3 * i + 3]
            t.check(abs(draw / want[n][0] - 1) < 0.01, f"{n} in {emu}: {draw:,} cycles to draw on the screen, {want[n][0]:,} in the budget")
            t.check(500000 < work < 900000 and rest & 0xFFFF >= 90 and rest >> 16 <= 70,
                    f"{n} in {emu}: {work:,} cycles a frame, {rest & 0xFFFF}% on time, level {(rest >> 16) / 10}")
