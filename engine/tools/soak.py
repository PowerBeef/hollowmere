#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Plays every level at random: soak.py OUTDIR [--frames N] [--seed S] [--level L]
N refreshes in each level (default 48,000, a bit over 13 minutes of play),
with the enemy about and every key but START, so that a run stays in its
level until the player dies in it or finds the way out. Fails if the
emulator reports an error (a bad memory access, a jump to nowhere) or if the
game stops drawing for 8,000 refreshes.

The same seed gives the same run. A nightly run (.github/workflows/nightly.yml)
takes a new one each time: repeat one that failed with the seed it printed."""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
import paths
import harness

STEP = 8000
KEYS = 0x3F7            # all but START: the pause menu leads out of the level


def play(level, frames, seed, out):
    L = harness.boot() + (harness.load_level(level) if level else []) + ["run 200", f"seed {seed * 16 + level}", "peek32 {g_renderCount}"]
    for at in range(0, frames, STEP):
        L += [f"monkey {min(STEP, frames - at)} {KEYS:#x}", "peek32 {g_renderCount}"]
    drawn = harness.run(L, out, f'level{level}', timeout=3600).values()
    for i, (a, b) in enumerate(zip(drawn, drawn[1:])):
        if a == b:
            raise harness.HarnessError(f"level {level}: nothing drawn between refreshes {i * STEP} and {i * STEP + STEP} (seed {seed})")
    return drawn[-1] - drawn[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out')
    ap.add_argument('--frames', type=int, default=48000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--level', type=int)
    a = ap.parse_args()
    if a.frames < 1 or a.seed < 0:
        ap.error("--frames must be above 0 and --seed not below it")
    from manifest import LEVELS
    out = os.path.abspath(a.out)
    levels = range(len(LEVELS)) if a.level is None else [a.level]
    bad = 0
    harness.symbols()
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for lv, job in [(lv, pool.submit(play, lv, a.frames, a.seed, out)) for lv in levels]:
            try:
                print(f"  pass  level {lv} ({LEVELS[lv]}): {job.result():,} pictures drawn")
            except harness.HarnessError as e:
                bad += 1
                print(f"  FAIL  level {lv} ({LEVELS[lv]}): {e}")
    print(f"soak: {len(levels) - bad} of {len(levels)} levels played for {a.frames:,} refreshes each, seed {a.seed}")
    return 1 if bad else 0


if __name__ == '__main__':
    harness.main(main)
