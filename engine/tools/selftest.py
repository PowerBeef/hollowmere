#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Checks that the test tools can fail: selftest.py OUTDIR
Feeds each harness that is built scripts and ROMs that are wrong on purpose
and checks its exit status each time: 1 for a failed expectation, 2 for a
script or file error, 3 for a ROM that crashes (mGBA's only: the accurate
emulator does not report one). Exits 1 if a harness lets any through."""
import os
import subprocess
import sys
import paths
import harness


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = os.path.abspath(sys.argv[1])
    os.makedirs(out, exist_ok=True)
    rom = paths.ROM
    if not os.path.exists(rom):
        raise harness.HarnessError(f"no ROM at {rom}: make test-rom")
    # a ROM whose first instruction jumps into nowhere
    crashed = os.path.join(out, 'crashed.gba')
    b = bytearray(open(rom, 'rb').read())
    entry = (((int.from_bytes(b[0:4], 'little') & 0xFFFFFF) << 2) + 8)
    b[entry:entry + 4] = (0xE3A0F40E).to_bytes(4, 'little')         # mov pc, #0x0E000000
    open(crashed, 'wb').write(b)
    cases = [
        # name, rom, script, expected exit
        ('fine', rom, "run 30\nexpect32 0x03000000 >= 0\n", 0),
        ('failed expectation', rom, "run 30\nexpect8 0x03000000 > 255 never true\n", 1),
        ('wait until true', rom, "wait16 0x04000006 == 160 1\nwait32 0x080000AC != 0 0\n", 0),
        ('wait in vain', rom, "wait8 0x03000000 > 255 20 never true\n", 1),
        ('wait without a limit', rom, "wait8 0x03000000 > 255\n", 2),
        ('unknown command', rom, "run 10\nfrobnicate 3\n", 2),
        ('unknown key', rom, "hold UPP\n", 2),
        ('unresolved symbol', rom, "poke32 {g_debugCmd} 5\n", 2),
        ('bad number', rom, "run abc\n", 2),
        ('bad output path', rom, f"run 2\nshot {out}/no/such/dir/x.ppm\n", 2),
        ('bad dump path', rom, f"dump 0x03000000 16 {out}/no/such/dir/x.bin\n", 2),
        ('missing ROM', os.path.join(out, 'missing.gba'), "run 10\n", 2),
        ('crashed ROM', crashed, "run 600\n", 3),
    ]
    bad = 0
    emus = harness.emulators()
    for emu, program in emus.items():
        for name, r, script, want in cases + [('missing BIOS', rom, "run 1\n", 2)] * (emu == 'nba'):
            if want == 3 and emu == 'nba':
                continue
            path = os.path.join(out, name.replace(' ', '_') + '.txt')
            open(path, 'w').write(script)
            opt = ['--bios', os.path.join(out, 'missing.bin')] if name == 'missing BIOS' else []
            try:
                p = subprocess.run([program] + opt + [r, path], capture_output=True, text=True, timeout=120)
                got = p.returncode
            except subprocess.TimeoutExpired:
                got = 'timeout'
            ok = got == want
            bad += not ok
            print(f"  {'pass' if ok else 'FAIL'}  {emu}: {name}: exit {got}" + ('' if ok else f", expected {want}"))
    # both read the same memory, press the same random keys and count the same frames
    if len(emus) > 1:
        script = ["run 60", "peek32 0x080000AC", "peek16 0x04000006", "peek32 {g_vblanks}", "seed 7", "monkey 300 0", "frame"]
        saw = {emu: harness.run(script, out, f'same_{emu}', harness=program) for emu, program in emus.items()}
        a, b = [(r.values()[:2], r.lines[-3:] and [l for l in r.lines if l.startswith('frame ')]) for r in saw.values()]
        ok = a == b
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  both emulators: the same ROM, the same line of the display at a frame's end, the same frame count" + ('' if ok else f": {a} and {b}"))
        # --ram fills memory with the same bytes in both (read where the ROM does not write: after its last variable)
        free = harness.symbols(paths.ELF)['__sbss_end'] + 63 & ~63
        if free < 0x02040000:
            script = ["run 2"] + [f"peek32 {free + 4 * i:#x}" for i in range(min(8, (0x02040000 - free) // 4))]
            a, b = [harness.run(script, out, f'ram_{emu}', harness=program, ram=5).values() for emu, program in emus.items()]
            ok = a == b and len(set(a)) == len(a)
            bad += not ok
            print(f"  {'pass' if ok else 'FAIL'}  both emulators: the same random memory for a seed" + ('' if ok else f": {a} and {b}"))
    # the Python layer turns each of those into an error too
    for name, fn in (('helper: failed expectation', lambda: harness.run(["expect8 0x03000000 > 255"], out, 'h1')),
                     ('helper: unknown symbol', lambda: harness.run(["peek8 {no_such_symbol}"], out, 'h2')),
                     ('helper: missing ROM', lambda: harness.run(["run 1"], out, 'h3', rom=os.path.join(out, 'missing.gba'), elf=paths.ELF))):
        try:
            fn()
            ok = False
        except harness.HarnessError:
            ok = True
        bad += not ok
        print(f"  {'pass' if ok else 'FAIL'}  {name}")
    print(f"selftest: {'OK' if not bad else '%d problems' % bad}")
    return 1 if bad else 0


if __name__ == '__main__':
    harness.main(main)
