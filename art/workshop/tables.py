# SPDX-License-Identifier: MIT
"""Tables, the desk, the slab, the altar."""
import math

import numpy as np

import kit
from parts import *


@piece('table_dining', tex=4)
def table_dining(p):
    """Laid for a dinner nobody came to: a stained cloth that hangs in folds,
    plates, glasses gone over, a runner down the middle; turned legs."""
    W, D, T = 0.9, 0.34, 0.5
    cl = kit.cloth('damask', (0.66, 0.62, 0.52), stain=0.75, stains=(0.36, 0.20, 0.11), weave=0.1)
    m = mahogany('z')
    for x in (-W + 0.08, W - 0.08):
        for y in (-D + 0.07, D - 0.07):
            p.lathe(turned(0, 0.36, 0.045, 'leg'), m, x, y)
    p.box(-W + 0.05, -D + 0.04, 0.34, W - 0.05, D - 0.04, 0.44, mahogany(), 0.008)
    p.box(-W + 0.004, -D + 0.004, 0.475, W - 0.004, D - 0.004, 0.497, cl, 0.01, 3)
    # the hanging edge, longer at the corners
    drop = 0.20
    for (O, U, n, sd) in (((-W, D, 0.495), (2 * W, 0, 0), 9, 1), ((W, -D, 0.495), (-2 * W, 0, 0), 9, 2), ((-W, -D, 0.495), (0, 2 * D, 0), 4, 3), ((W, D, 0.495), (0, -2 * D, 0), 4, 4)):
        f = folds(n, 0.013, sd, gather=0.9)
        p.relief(O, U, (0, 0, -drop), lambda u, v, f=f: (f(u, v) + 0.005 * v - 0.003, 0, 0.13 * v * (np.abs(2 * u - 1) ** 8) + 0.05 * v * np.sin(9 * u + sd)), cl, 120, 16)
    china, rim = kit.plain('china', (0.72, 0.70, 0.62), 0.25, 0.5), kit.metal('gilt', (0.60, 0.42, 0.16), tarnish=0.3)
    silver, glass = kit.metal('silver', (0.50, 0.50, 0.49), tarnish=0.5), kit.plain('glass', (0.30, 0.36, 0.35), 0.1, 0.9)
    rot, wine = kit.cloth('rot', (0.20, 0.16, 0.08), stain=0.8, stains=(0.30, 0.33, 0.18)), kit.plain('winestain', (0.28, 0.05, 0.06), 0.5, dirt=0)
    run = redvelvet()
    p.box(-W + 0.03, -0.055, 0.495, W - 0.03, 0.055, 0.5015, run, 0.001)
    for s in (-1, 1):
        p.rod([(-W + 0.03, s * 0.055, 0.502), (W - 0.03, s * 0.055, 0.502)], 0.004, rim)
    def place(x, y, turn, food):
        c, s_ = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        at = lambda a, b: (x + a * c - b * s_, y + a * s_ + b * c)
        p.lathe([(0.05, 0), (0.055, 0.004), (0.085, 0.012), (0.088, 0.014), (0.083, 0.014), (0.055, 0.007), (0, 0.007)], china, x, y, 28, base=0.498)
        p.rod([(x + 0.0855 * math.cos(a), y + 0.0855 * math.sin(a), 0.513) for a in [k * math.pi / 8 for k in range(16)]], 0.003, rim, closed=True)
        if food:
            for k in range(5):
                q = at(p.rng.uniform(-0.03, 0.03), p.rng.uniform(-0.03, 0.03))
                p.ball(*q, 0.508, p.rng.uniform(0.012, 0.022), rot, sz=0.5)
        for a, L in ((-0.112, 0.13), (-0.128, 0.12), (0.112, 0.14)):
            (x0, y0), (x1, y1) = at(a, -L / 2), at(a, L / 2)
            p.rod([(x0, y0, 0.503), (x1, y1, 0.503)], 0.0042, silver, smooth=False)
            p.ball(x0, y0, 0.503, 0.010, silver, sz=0.35)
        gx, gy = at(0.10, -0.105)
        p.lathe([(0.026, 0), (0.024, 0.004), (0.005, 0.01), (0.005, 0.045), (0.022, 0.06), (0.026, 0.085), (0.022, 0.10)], glass, gx, gy, 14, base=0.498)
    for x in (-0.65, 0.0, 0.65):
        place(x, D - 0.115, 0, x != 0)
        place(x + 0.02, -D + 0.115, 180, x == 0)
    for x, y, r in ((-0.38, 0.12, 0.055), (0.31, -0.10, 0.045), (0.42, 0.17, 0.07)):
        p.lathe([(r, 0), (r * 0.96, 0.0012), (0, 0.0012)], wine, x, y, 22, base=0.497, squash=(1.2, 0.8))
    for k, s in enumerate((-1, 1)):
        p.top(f'top{k}', min(0, s * W), -D, max(0, s * W), D, T, out=0.15, deep=0.05)
    zc = 0.285
    p.wall('front', (-W, D), (W, D), zc, T, (0, 1), rep=2, cut=True, out=0.05, deep=0.05)
    p.wall('front', (W, -D), (-W, -D), zc, T, (0, -1), rep=2, cut=True)
    p.wall('end', (-W, -D), (-W, D), zc, T, (-1, 0), cut=True, out=0.05, deep=0.05)
    p.wall('end', (W, D), (W, -D), zc, T, (1, 0), cut=True)
    for x in (-W + 0.08, W - 0.08):
        for y in (-D + 0.07, D - 0.07):
            p.cross('leg', x, y, 0.05, 0, 0.34)
    p.far = (3.0, [f for i, f in enumerate(p.faces) if f['key'] != 'leg' or i % 2 == 0])           # (a leg one face)
    p.boxes = [(-W, -D, W, D)]


@piece('table_kitchen', tex=2)
def table_kitchen(p):
    """A scrubbed deal table: a thick board top knifed over years of cooking,
    a drawer in the apron, square tapered legs."""
    W, D = 0.55, 0.32
    top, leg = pine(), pine('z')
    n = 5
    for k in range(n):
        y0 = -D + 2 * D * k / n
        p.box(-W, y0 + 0.0015, 0.462, W, y0 + 2 * D / n - 0.0015, 0.5, top, 0.004)
    for x in (-W + 0.055, W - 0.055):
        for y in (-D + 0.055, D - 0.055):
            p.lathe([(0.030, 0), (0.034, 0.03), (0.026, 0.05), (0.036, 0.12), (0.052, 0.26), (0.052, 0.27), (0.042, 0.28), (0.058, 0.30), (0.058, 0.46)], leg, x, y, 4)
    for y0, y1 in ((-D + 0.03, -D + 0.05), (D - 0.05, D - 0.03)):
        p.box(-W + 0.08, y0, 0.36, W - 0.08, y1, 0.465, top, 0.004)
    for x0, x1 in ((-W + 0.03, -W + 0.05), (W - 0.05, W - 0.03)):
        p.box(x0, -D + 0.08, 0.36, x1, D - 0.08, 0.465, pine('y'), 0.004)
    p.drawer(-0.17, 0.375, 0.17, 0.455, D - 0.032, top, oldbrass(), pulls=1, r=0.018)
    cut = kit.plain('knifed', (0.20, 0.13, 0.08), dirt=0)
    for k in range(26):
        x, y, a, L = p.rng.uniform(-0.4, 0.4), p.rng.uniform(-0.24, 0.24), p.rng.uniform(0, 3.14), p.rng.uniform(0.04, 0.13)
        p.box(x - L / 2, y - 0.0012, 0.4995, x + L / 2, y + 0.0012, 0.5006, cut, 0, turn=math.degrees(a))
    ring = kit.plain('ringstain', (0.24, 0.16, 0.10), dirt=0)
    for x, y, r in ((0.30, 0.12, 0.05), (-0.33, -0.10, 0.06), (0.24, 0.07, 0.045)):
        p.rod([(x + r * math.cos(a), y + r * math.sin(a), 0.4992) for a in [k * math.pi / 8 for k in range(16)]], 0.0035, ring, closed=True)
    p.top('top', -W, -D, W, D, 0.5, out=0.05, deep=0.05)
    p.wall('front', (-W, D), (W, D), 0, 0.5, (0, 1), cut=True, out=0.05, deep=0.13, snug=2)
    p.wall('back', (W, -D), (-W, -D), 0, 0.5, (0, -1), cut=True, out=0.05, deep=0.13, snug=2)
    p.wall('end', (-W, -D), (-W, D), 0, 0.5, (-1, 0), cut=True, out=0.05, deep=0.13, snug=2)
    p.wall('end', (W, D), (W, -D), 0, 0.5, (1, 0), cut=True)
    # the far legs' inner sides
    for x in (-W + 0.055, W - 0.055):
        for y in (-D + 0.055, D - 0.055):
            p.cross('leg', x, y, 0.055, 0, 0.37)
    p.boxes = [(-W, -D, W, D)]


@piece('table_round', tex=1)
def table_round(p):
    """An occasional table: a lace cloth over a tilt top, a turned pillar on
    three carved feet."""
    R, n = 0.26, 8
    m, lace = mahogany('z'), kit.cloth('lace', (0.68, 0.64, 0.54), stain=0.3)
    p.group = 'top'
    p.lathe([(R - 0.02, 0.44), (R - 0.005, 0.45), (R, 0.46), (R - 0.004, 0.474), (0, 0.476)], mahogany(), n=48)
    V, F, N, rings = [], [], 96, 9
    for i in range(rings):
        for k in range(N):
            a = 2 * math.pi * k / N
            sc = 0.5 + 0.5 * math.cos(16 * a)
            if i < 3:
                r, z = R * (0.35 + 0.33 * i), 0.4785
            else:
                t = (i - 3) / (rings - 4)
                r, z = R + 0.003 + t * 0.010 + 0.007 * t * math.cos(11 * a), 0.4785 - t * (0.105 + 0.022 * sc)
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(rings - 1):
        F += [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for k in range(N)]
    p.mesh(V + [(0, 0, 0.4785)], F + [(rings * N, k, (k + 1) % N) for k in range(N)], lace, smooth=60)
    eye = kit.plain('lacehole', (0.22, 0.17, 0.13), dirt=0)
    for k in range(32):
        a = 2 * math.pi * (k + 0.5) / 32
        rr = R + 0.013 + 0.007 * math.cos(11 * a)
        p.ball(rr * math.cos(a), rr * math.sin(a), 0.392 + 0.008 * math.cos(16 * a), 0.0075, eye)
    for r, q in ((R * 0.80, 24), (R * 0.55, 16)):
        for k in range(q):
            a = 2 * math.pi * k / q
            p.ball(r * math.cos(a), r * math.sin(a), 0.4785, 0.008, eye, sz=0.15)
    p.group = 'stand'
    p.lathe(turned(0.10, 0.44, 0.045, 'pillar'), m, n=24)
    for k in range(4):
        a = math.pi / 2 * k
        c, s = math.cos(a), math.sin(a)
        p.rod([(0.02 * c, 0.02 * s, 0.13), (0.07 * c, 0.07 * s, 0.115), (0.12 * c, 0.12 * s, 0.045), (0.155 * c, 0.155 * s, 0.018), (0.185 * c, 0.185 * s, 0.022)], 0.020, m, taper=[1.2, 1.1, 0.9, 0.8, 1.0])
    c = math.cos(math.pi / n)
    pts = [((R + 0.012) / c * 0.985 * math.cos(math.pi / n + 2 * math.pi * k / n), (R + 0.012) / c * 0.985 * math.sin(math.pi / n + 2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        am = math.pi / n + 2 * math.pi * (k + 0.5) / n
        p.wall('edge', pts[(k + 1) % n], pts[k], 0.345, 0.48, (math.cos(am), math.sin(am)), cut=True, show=['top'], out=0.04, deep=0.10, px=(24, 16))
    # the top in three pieces that share one round picture
    q = pts
    p.charts['top'] = dict(frame=(kit.Vector((0, 0, 0.48)), kit.Vector((1, 0, 0)), kit.Vector((0, 1, 0)), kit.Vector((0, 0, 1))), w=2 * R + 0.03, h=2 * R + 0.03, top=None, show=['top'], out=0.05, deep=0.05)
    L = 2 * R + 0.03
    uv = lambda v: (min(1, max(0, v[0] / L + 0.5)), min(1, max(0, v[1] / L + 0.5)))
    for a, b, c_, d in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)):
        P = [q[i] for i in (a, b, c_, d)]
        p.flat('top', P, 0.48, like=[uv(v) for v in P])
    p.wall('stand', (-0.20, 0), (0.20, 0), 0, 0.44, (0, 1), cut=True, two=True, thin=True, show=['stand'], out=0.25, deep=0.5)
    p.wall('stand', (0, 0.20), (0, -0.20), 0, 0.44, (1, 0), cut=True, two=True, thin=True)
    p.boxes = [(-0.22, -0.22, 0.22, 0.22)]


@piece('desk', tex=3)
def desk(p):
    """A pedestal desk: three drawers a side, a tooled leather top, a blotter,
    letters, an inkstand and a lamp's ring of dust."""
    W, D = 0.5, 0.3
    m, mz, b = mahogany(), mahogany('z'), brass()
    p.box(-W, 0, 0.475, W, D, 0.515, m, 0.010, 3)
    lea = leather((0.13, 0.20, 0.14))
    p.box(-W + 0.05, 0.035, 0.505, W - 0.05, D - 0.035, 0.519, lea, 0.002)
    gold = kit.metal('tooling', (0.62, 0.47, 0.20), tarnish=0.2)
    for i in (0.066, 0.080):
        x0, x1, y0, y1 = -W + i, W - i, i - 0.015, D - i + 0.015
        p.rod([(x0, y0, 0.519), (x1, y0, 0.519), (x1, y1, 0.519), (x0, y1, 0.519)], 0.0022, gold, smooth=False, closed=True)
    paper, ink = kit.plain('paper', (0.70, 0.64, 0.50), dirt=0.2), kit.plain('ink', (0.09, 0.08, 0.10), dirt=0)
    p.box(-0.12, 0.10, 0.519, 0.12, 0.24, 0.5215, kit.plain('blotter', (0.42, 0.20, 0.17)), 0.001)
    for x, y, t in ((-0.03, 0.17, 7), (0.05, 0.165, -12), (0.30, 0.13, 24)):
        p.box(x - 0.045, y - 0.06, 0.5215, x + 0.045, y + 0.06, 0.5235, paper, 0, turn=t)
    p.box(-0.36, 0.07, 0.519, -0.24, 0.12, 0.532, ebony(), 0.004)
    p.lathe([(0.018, 0), (0.020, 0.02), (0.010, 0.028), (0, 0.03)], b, -0.33, 0.095, 14, base=0.53)
    p.lathe([(0.016, 0), (0.016, 0.02), (0.012, 0.022), (0, 0.022)], ink, -0.27, 0.095, 14, base=0.53)
    for s in (-1, 1):
        x0, x1 = (-W + 0.012, -W + 0.28) if s < 0 else (W - 0.28, W - 0.012)
        p.box(x0, 0.015, 0.055, x1, D - 0.035, 0.476, mz, 0.005)
        p.box(x0 - 0.008, 0.01, 0, x1 + 0.008, D - 0.020, 0.06, m, 0.010, 3)
        for z0, z1 in ((0.065, 0.21), (0.21, 0.345), (0.345, 0.465)):
            p.drawer(x0 + 0.012, z0, x1 - 0.012, z1, D - 0.035, m, b, 2, r=0.013)
    p.drawer(-0.215, 0.385, 0.215, 0.467, D - 0.035, m, b, 2, r=0.013)
    p.box(-0.22, 0.02, 0.10, 0.22, 0.045, 0.476, m, 0.003)
    p.box(-0.22, 0.05, 0.375, 0.22, D - 0.05, 0.392, m, 0.002)
    k = W - 0.28
    p.top('top', -W, 0, W, D, 0.52, out=0.06, deep=0.05)
    p.wall('front', (-W, D), (W, D), 0.0, 0.52, (0, 1), cut=True, out=0.05, deep=0.07, snug=2)
    p.wall('knee', (-k, 0.045), (k, 0.045), 0.0, 0.39, (0, 1), out=0.15, deep=0.05)
    p.wall('in', (-k, D - 0.01), (-k, 0.045), 0, 0.385, (1, 0), out=0.02, deep=0.03)
    p.wall('in', (k, 0.045), (k, D - 0.01), 0, 0.385, (-1, 0), mirror=True)
    p.carton('end', -W, 0, 0, W, D, 0.52, 'we', out=0.03, deep=0.1)
    p.boxes = [(-W, 0, W, D)]


@piece('table_surgery', tex=2)
def table_surgery(p):
    """The cold room's slab: a chipped enamel tray with a rolled lip and a
    drain, a folded sheet, leather straps, tubular legs on castors."""
    W, D = 0.62, 0.22
    e, ch = enamel(), kit.metal('steel', (0.42, 0.44, 0.44), tarnish=0.55, dark=(0.18, 0.12, 0.08))
    p.box(-W, -D, 0.488, W, D, 0.503, e, 0.006)
    for a, b in (((-W, -D), (W, -D)), ((W, -D), (W, D)), ((W, D), (-W, D)), ((-W, D), (-W, -D))):
        p.rod([(*a, 0.518), (*b, 0.518)], 0.014, e)
    p.lathe([(0.03, 0), (0.026, 0.003), (0, 0.003)], castiron(), W - 0.14, 0, 18, base=0.502)
    sh = kit.cloth('mortsheet', (0.60, 0.61, 0.57), stain=0.7, stains=(0.34, 0.16, 0.11))
    p.relief((-W + 0.03, -D + 0.02, 0.506), (2 * W - 0.30, 0, 0), (0, 2 * D - 0.04, 0),
             lambda u, v: 0.010 + 0.007 * np.sin(14 * u + 3 * np.sin(5 * v)) + 0.006 * np.sin(23 * v + 6 * u) + 0.02 * np.exp(-((u - 0.04) / 0.05) ** 2), sh, 90, 40)
    st, bk = leather((0.22, 0.12, 0.07)), brass()
    for x in (-0.30, 0.10):
        p.box(x - 0.024, -D - 0.016, 0.44, x + 0.024, D + 0.016, 0.535, st, 0.006)
        p.box(x - 0.030, D - 0.09, 0.533, x + 0.030, D - 0.05, 0.541, bk, 0.003)
        p.box(x - 0.018, D - 0.082, 0.536, x + 0.018, D - 0.058, 0.543, st, 0.001)
    for x in (-W + 0.07, W - 0.07):
        for y in (-D + 0.03, D - 0.03):
            p.rod([(x, y, 0.05), (x, y, 0.49)], 0.013, ch)
            p.lathe([(0.030, -0.012), (0.034, -0.006), (0.034, 0.006), (0.030, 0.012)], kit.plain('rubber', (0.09, 0.09, 0.09)), x, 0.034, 16, axis='y', base=y)
        p.rod([(x, -D + 0.03, 0.17), (x, D - 0.03, 0.17)], 0.010, ch)
    for y in (-D + 0.03, D - 0.03):
        p.rod([(-W + 0.07, y, 0.17), (W - 0.07, y, 0.17)], 0.010, ch)
    p.top('top', -W - 0.012, -D - 0.012, W + 0.012, D + 0.012, 0.53, out=0.05, deep=0.1)
    p.wall('side', (-W - 0.012, D), (W + 0.012, D), 0, 0.53, (0, 1), cut=True, two=True, thin=True, out=0.05, deep=0.10)
    p.wall('side', (W + 0.012, -D), (-W - 0.012, -D), 0, 0.53, (0, -1), cut=True, two=True, thin=True, mirror=True)
    p.wall('end', (-W + 0.07, -D), (-W + 0.07, D), 0, 0.50, (-1, 0), cut=True, two=True, thin=True, out=0.03, deep=0.05)
    p.wall('end', (W - 0.07, D), (W - 0.07, -D), 0, 0.50, (1, 0), cut=True, two=True, thin=True)
    p.wall('lip', (-W - 0.012, -D), (-W - 0.012, D), 0.48, 0.53, (-1, 0), out=0.03, deep=0.05)
    p.wall('lip', (W + 0.012, D), (W + 0.012, -D), 0.48, 0.53, (1, 0))
    p.boxes = [(-W, -D, W, D)]


@piece('altar', tex=3)
def altar(p):
    """A stone altar: a blind arcade round it, a red frontal with a gold cross
    and a fringe, a linen cloth, two brass pricks for the candles."""
    W, D, H = 0.6, 0.25, 0.62
    st, gold = kit.stone('altarstone', (0.42, 0.40, 0.36)), kit.metal('orphrey', (0.66, 0.48, 0.18), tarnish=0.25)
    p.box(-W + 0.04, -D + 0.035, 0.07, W - 0.04, D - 0.035, 0.55, st, 0.004)
    p.moulding(-W + 0.04, -D + 0.035, W - 0.04, D - 0.035, 0, [(0.036, 0.045), (0.022, 0.03)], st, back=True)
    p.moulding(-W + 0.04, -D + 0.035, W - 0.04, D - 0.035, 0.535, [(0.018, 0.022), (0.036, 0.055)], st, back=True)
    def arcade(axis, face, sgn, lo, hi, n):
        w = (hi - lo) / n
        for k in range(n + 1):
            c = lo + k * w
            if axis == 'x':
                p.lathe([(0.020, 0), (0.020, 0.02), (0.012, 0.03), (0.012, 0.26), (0.022, 0.285), (0.022, 0.30)], st, c, face, 12, base=0.08)
            else:
                p.lathe([(0.020, 0), (0.020, 0.02), (0.012, 0.03), (0.012, 0.26), (0.022, 0.285), (0.022, 0.30)], st, face, c, 12, base=0.08)
        for k in range(n):
            c = lo + (k + 0.5) * w
            pts = [(c + (w / 2) * math.cos(a), 0.385 + 0.075 * math.sin(a) * 1.25) for a in [math.pi * i / 8 for i in range(9)]]
            p.rod([((q, face, z) if axis == 'x' else (face, q, z)) for q, z in pts], 0.013, st)
    for s in (-1, 1):
        arcade('y', s * (W - 0.036), s, -D + 0.06, D - 0.06, 2)
    arcade('x', -D + 0.030, -1, -W + 0.08, W - 0.08, 5)
    red = kit.cloth('frontal', (0.44, 0.06, 0.08), sheen=0.5, weave=0.1)
    f = folds(3, 0.004, 5)
    p.relief((-W + 0.03, D + 0.002, H - 0.006), (2 * W - 0.06, 0, 0), (0, 0, -0.52), lambda u, v: 0.004 + f(u, v), red, 80, 40)
    yf = D + 0.012
    p.box(-W + 0.03, yf - 0.004, H - 0.135, W - 0.03, yf + 0.005, H - 0.115, gold, 0.002)
    for x in (-W + 0.09, W - 0.09):
        p.box(x - 0.012, yf - 0.004, 0.13, x + 0.012, yf + 0.005, H - 0.03, gold, 0.002)
    for k in range(44):
        x = -W + 0.04 + k * (2 * W - 0.08) / 43
        p.rod([(x, yf, H - 0.115), (x, yf + 0.004, H - 0.15)], 0.0035, gold)
        p.rod([(x, yf - 0.003, 0.115), (x, yf, 0.075)], 0.0035, gold)
    p.box(-W + 0.03, yf - 0.004, 0.105, W - 0.03, yf + 0.004, 0.12, gold, 0.002)
    cz = 0.30
    p.plate([(-0.018, cz - 0.15), (0.018, cz - 0.15), (0.03, cz - 0.17), (0.018, cz + 0.0), (0.018, cz + 0.03), (0.10, cz + 0.018), (0.11, cz + 0.05), (0.10, cz + 0.082), (0.018, cz + 0.07), (0.03, cz + 0.16), (-0.03, cz + 0.16),
             (-0.018, cz + 0.07), (-0.10, cz + 0.082), (-0.11, cz + 0.05), (-0.10, cz + 0.018), (-0.018, cz + 0.03), (-0.018, cz)], gold, yf + 0.008, thick=0.008, bevel=0.002)
    p.rod([(0.062 * math.cos(a), yf + 0.004, cz + 0.05 + 0.062 * math.sin(a)) for a in [k * math.pi / 10 for k in range(20)]], 0.006, gold, closed=True)
    li = linen()
    p.box(-W + 0.002, -D + 0.03, H - 0.004, W - 0.002, D + 0.004, H + 0.004, li, 0.002)
    for s in (-1, 1):
        f2 = folds(2.5, 0.006, 8 + s)
        O, U = ((-W, -D + 0.04, H), (0, 2 * D - 0.05, 0)) if s < 0 else ((W, D - 0.01, H), (0, -2 * D + 0.05, 0))
        p.relief(O, U, (0, 0, -0.30), lambda u, v, f2=f2: 0.004 + f2(u, v) * v, li, 40, 24)
        p.box(s * W - (0.004 if s > 0 else -0.0) - 0.004, -D + 0.05, H - 0.285, s * W + 0.012, D - 0.02, H - 0.27, gold, 0.002)
    for x0 in (-W + 0.05, W - 0.09):
        p.box(x0, -D + 0.03, H + 0.003, x0 + 0.04, D, H + 0.0055, gold, 0.001)
    red2 = kit.plain('embroidery', (0.45, 0.10, 0.09), dirt=0)
    for x, y in ((-0.42, -0.15), (0.42, -0.15), (-0.42, 0.15), (0.42, 0.15), (0, 0)):
        p.box(x - 0.028, y - 0.006, H + 0.003, x + 0.028, y + 0.006, H + 0.006, red2, 0)
        p.box(x - 0.006, y - 0.028, H + 0.003, x + 0.006, y + 0.028, H + 0.006, red2, 0)
    p.wall('front', (-W, D), (W, D), 0, H, (0, 1), out=0.05, deep=0.1, px=(64, 64))
    p.wall('rear', (W, -D), (-W, -D), 0, H, (0, -1), out=0.05, deep=0.1, weight=0.6)
    p.carton('end', -W, -D, 0, W, D, H, 'we', out=0.05, deep=0.1, weight=0.9)
    p.top('top', -W, -D, W, D, H, out=0.05, deep=0.05)
    p.boxes = [(-W, -D, W, D)]
