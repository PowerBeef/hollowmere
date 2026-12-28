#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""The engine's integer division (div.s) and mixer (mix.s) against plain
Python models, on random input: asmtest.py [ELF]
Runs the routines of a built ROM in the Unicorn CPU emulator
(pip install unicorn), without the rest of the machine. Exits 1 at the first
wrong result."""
import random
import struct
import subprocess
import sys
import tempfile
import paths

try:
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM
    from unicorn import arm_const as R
except ImportError:
    sys.exit("asmtest.py: needs the unicorn package (pip install unicorn)")

ELF = sys.argv[1] if len(sys.argv) > 1 else paths.RELEASE_ELF
STOP, STACK = 0x100, 0x0300F000
SAVED = [getattr(R, f"UC_ARM_REG_R{i}") for i in range(4, 12)]
ARGS = [getattr(R, f"UC_ARM_REG_R{i}") for i in range(4)]

sym = {}
for line in subprocess.check_output(['arm-none-eabi-nm', ELF]).decode().splitlines():
    p = line.split()
    if len(p) == 3:
        sym[p[2]] = int(p[0], 16)
with tempfile.TemporaryDirectory() as d:
    subprocess.check_call(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.iwram', ELF, d + '/iwram'])
    code = open(d + '/iwram', 'rb').read()
mu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
for base, size in ((0, 0x1000), (0x02000000, 0x40000), (0x03000000, 0x10000), (0x08000000, 0x10000)):
    mu.mem_map(base, size)
mu.mem_write(0x03000000, code)
rnd = random.Random(5)


def call(fn, args, stack=()):
    """r0 and r1 after a call; the stack and r4-r11 must come back as they were."""
    sp = STACK - 4 * len(stack)
    for i, v in enumerate(stack):
        mu.mem_write(sp + 4 * i, struct.pack('<I', v & 0xffffffff))
    mu.reg_write(R.UC_ARM_REG_SP, sp)
    keep = [rnd.getrandbits(32) for _ in SAVED]
    for r, v in zip(SAVED, keep):
        mu.reg_write(r, v)
    for r, v in zip(ARGS, args):
        mu.reg_write(r, v & 0xffffffff)
    mu.reg_write(R.UC_ARM_REG_LR, STOP)
    mu.emu_start(sym[fn], STOP)
    assert mu.reg_read(R.UC_ARM_REG_SP) == sp and [mu.reg_read(r) for r in SAVED] == keep, f"{fn} does not keep its registers"
    return mu.reg_read(ARGS[0]), mu.reg_read(ARGS[1])


def s32(x):
    return x - (1 << 32) if x & 0x80000000 else x


def division(cases=60000):
    n = 0
    for _ in range(cases):
        a = rnd.getrandbits(rnd.choice((4, 8, 16, 24, 31, 32)))
        b = rnd.getrandbits(rnd.choice((1, 4, 8, 16, 24, 31, 32))) or 1
        assert call('__aeabi_uidivmod', (a, b)) == (a // b, a % b), (a, b)
        sa = s32(a) if rnd.random() < .5 else -min(a, 0x7fffffff)
        sb = (s32(b) if rnd.random() < .5 else -min(b, 0x7fffffff)) or 1
        if (sa, sb) != (-2**31, -1):
            q = abs(sa) // abs(sb) * (-1 if (sa < 0) != (sb < 0) else 1)
            got = call('__aeabi_idivmod', (sa, sb))
            assert (s32(got[0]), s32(got[1])) == (q, sa - q * sb), (sa, sb)
        n += 2
    for a in (0, 1, 5, -1, -7, 2**31 - 1, -2**31):      # by zero: what libgcc's routines return
        assert call('__aeabi_idivmod', (a, 0)) == (0 if a == 0 else 0x7fffffff if a > 0 else 0x80000000, 0), a
        assert call('__aeabi_uidivmod', (a, 0)) == (0xffffffff if a else 0, 0), a
        n += 2
    return n


def mixer(rounds=1500, part=112):
    acc, left, right, rom = 0x03009000, 0x02000000, 0x02001000, 0x08000100
    n = clipped = 0
    for _ in range(rounds):
        ref = [(0, 0)] * part
        data = bytes(rnd.getrandbits(8) for _ in range(4096))
        mu.mem_write(rom, data)
        mu.mem_write(acc, struct.pack(f'<{part}I', *[0x80008000] * part))       # (mix_clear)
        room = 256                                                              # what the limiter lets through
        for _ in range(rnd.randint(0, 7)):
            vl, vr = rnd.randint(0, min(128, room)), rnd.randint(0, min(128, room))
            room -= max(vl, vr)
            if rnd.random() < .5:
                m = rnd.choice((16, 32, 64, 96, 112)); at = rnd.randint(0, part - m); inc = 4096
                pos = (rnd.randint(0, 900) * 4) << 12 | rnd.getrandbits(12)
                end, _ = call('mix_unity', (acc + 4 * at, rom, pos, m), (vl | vr << 16,))
            else:
                m = rnd.randint(1, part); at = rnd.randint(0, part - m); inc = rnd.randint(500, 9000)
                pos = rnd.randint(0, 1000 << 12)
                end, _ = call('mix_packed', (acc + 4 * at, rom, pos, inc), (m, vl | vr << 16))
            assert end == pos + inc * m, (pos, inc, m)
            for k in range(m):
                s = data[(pos + inc * k) >> 12]
                s = s - 256 if s > 127 else s
                ref[at + k] = (ref[at + k][0] + s * vl, ref[at + k][1] + s * vr)
        call('mix_out', (acc, left, right, part))
        got = zip(struct.unpack(f'<{part}b', mu.mem_read(left, part)), struct.unpack(f'<{part}b', mu.mem_read(right, part)))
        want = [tuple(max(-128, min(127, c >> 7)) for c in s) for s in ref]
        assert list(got) == want
        clipped += sum(1 for s in ref if any(not -16384 <= c < 16384 for c in s))
        n += part
    return n, clipped


print(f"asmtest: {division()} divisions right, " + "%d stereo samples right (%d of them clipped)" % mixer())
