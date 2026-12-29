#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Boots the release ROM (no debug hooks) through the game's tests/boot.txt
and a minute of random input: bootcheck.py OUTDIR
Fails if the emulator reports an error, if no 3D frame is rendered, or if the
ROM still contains the test build's symbols.

Then boots it from random memory, in every emulator that is built. Emulators
start from zeros; a console's work RAM holds anything, and its video memory
what the boot logo left. Fails if one picture on the way to the first level
differs from the normal boot's."""
import os
import sys
import paths
import harness


RANDOM_STARTS = 4


def pictures(out, emu, program, seed):
    """{name: bytes} of the first sixteen refreshes and of every step of the boot script."""
    folder = os.path.join(out, f"{emu}{seed}")
    os.makedirs(folder, exist_ok=True)
    steps = [('first', ["run 1"])] * 16 + [('boot', [line]) for line in harness.boot()]
    L, names = [], []
    for i, (part, lines) in enumerate(steps):
        names.append(f"{part}{i:02d}.ppm")
        L += lines + [f"shot {folder}/{names[-1]}"]
    harness.run(L, folder, 'boot', rom=paths.RELEASE_ROM, elf=paths.RELEASE_ELF, harness=program, ram=seed)
    seen = {}
    for n in names:
        with open(os.path.join(folder, n), 'rb') as f:
            seen[n] = f.read()
        if seed:
            os.remove(os.path.join(folder, n))
    return seen


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    syms = harness.symbols(paths.RELEASE_ELF)
    leaked = [s for s in ('g_debugCmd', 'g_dbgFreeze', 'g_pcSamples', 'g_profStage', 'g_objPub') if s in syms]
    if leaked:
        print(f"bootcheck.py: the release ROM has test-build symbols: {', '.join(leaked)}", file=sys.stderr)
        return 1
    L = harness.boot() + ["expect32 {g_renderCount} > 0 no 3D frame after boot", "peek32 {g_renderCount}",
                          "seed 3", "monkey 3600 0x3FF", "peek32 {g_renderCount}", "peek32 {g_vblanks}",
                          f"shot {out}/after.ppm"]
    r = harness.run(L, out, 'boot', rom=paths.RELEASE_ROM, elf=paths.RELEASE_ELF)
    v = r.values()
    if v[1] <= v[0]:
        raise harness.HarnessError("no rendering progress after boot")
    emus = harness.emulators()
    for emu, program in emus.items():
        normal = pictures(out, emu, program, 0)
        if len(set(normal.values())) < 2:
            raise harness.HarnessError(f"the pictures of the boot are all alike in {emu}: nothing to compare")
        for seed in range(1, RANDOM_STARTS + 1):
            other = pictures(out, emu, program, seed)
            wrong = [n for n in normal if normal[n] != other[n]]
            if wrong:
                raise harness.HarnessError(f"started from random memory (--ram {seed}) in {emu}, {len(wrong)} of {len(normal)} pictures "
                                           f"differ from the normal boot's: {', '.join(wrong[:4])}")
    print(f"{RANDOM_STARTS} boots from random memory show the same {len(normal)} pictures as a normal one in {' and '.join(emus)}")
    print(f"release ROM: {v[0]} frames after boot, {v[1]} after a minute of random input, no emulator errors")


if __name__ == '__main__':
    harness.main(main)
