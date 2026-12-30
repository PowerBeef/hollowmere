# SPDX-License-Identifier: MIT
"""The cellar's plant, the piano and the hall clock: things with works."""
import math

import numpy as np

import kit
from parts import *


def bolts(p, pts, r=0.008, mat=None, axis='y'):
    for (x, y, z) in pts:
        k = dict(sx=1, sy=1, sz=1)
        k['s' + axis] = 0.55
        p.ball(x, y, z, r, mat or castiron(), n=8, **k)


def gauge(p, x, y, z, r, angle):
    p.lathe([(r, 0), (r, 0.018), (r * 0.86, 0.024), (r * 0.84, 0.016), (0, 0.016)], brass(), x, z, 24, axis='y', base=y)
    p.lathe([(r * 0.84, 0), (0, 0.0005)], kit.plain('dial', (0.72, 0.68, 0.55), dirt=0), x, z, 24, axis='y', base=y + 0.0165)
    ink = kit.plain('ink', (0.08, 0.07, 0.08), dirt=0)
    for k in range(7):
        a = math.radians(-40 + k * 260 / 6)
        p.rod([(x + r * 0.60 * math.cos(a), y + 0.018, z + r * 0.60 * math.sin(a)), (x + r * 0.76 * math.cos(a), y + 0.018, z + r * 0.76 * math.sin(a))], r * 0.05, ink, smooth=False)
    a = math.radians(angle)
    p.rod([(x, y + 0.019, z), (x + r * 0.68 * math.cos(a), y + 0.019, z + r * 0.68 * math.sin(a))], r * 0.06, kit.plain('needle', (0.55, 0.08, 0.06), dirt=0), smooth=False)


@piece('generator', tex=4)
def generator(p):
    """A diesel set: a ribbed engine with its rocker cover and injector pipes,
    a flywheel under a guard, the round alternator behind it, all on a bed of
    girders, and the board with the starting lever in front."""
    W, D, H = 0.90, 0.32, 0.80
    g = kit.paint('machinegreen', (0.20, 0.33, 0.25), rough=0.4, chips=0.45, under=(0.24, 0.16, 0.11), stain=0.5, stains=(0.10, 0.09, 0.07))
    ir, b, cu = castiron(), brass(), kit.metal('copperpipe', (0.55, 0.28, 0.16), tarnish=0.4)
    dk = kit.plain('gap', (0.05, 0.05, 0.05), dirt=0)
    red = kit.paint('signalred', (0.50, 0.10, 0.07), chips=0.3)
    # bed
    for y in (-D + 0.03, D - 0.03):
        p.box(-W, y - 0.03, 0, W, y + 0.03, 0.02, ir, 0.004)
        p.box(-W, y - 0.012, 0, W, y + 0.012, 0.11, ir, 0.004)
        p.box(-W, y - 0.03, 0.095, W, y + 0.03, 0.115, ir, 0.004)
    for x in (-0.86, -0.3, 0.3, 0.86):
        p.box(x - 0.03, -D + 0.02, 0.02, x + 0.03, D - 0.02, 0.1, ir, 0.004)
    # engine block
    x0, x1 = -W + 0.03, 0.12
    p.box(x0, -D + 0.06, 0.115, x1, D - 0.06, 0.60, g, 0.016, 3)
    p.box(x0 + 0.02, -D + 0.09, 0.60, x1 - 0.02, D - 0.09, 0.68, g, 0.012, 3)
    for k in range(4):
        cx = x0 + 0.13 + k * 0.215
        p.box(cx - 0.085, -0.10, 0.68, cx + 0.085, 0.10, 0.765, g, 0.025, 4)
        p.lathe([(0.018, 0), (0.018, 0.02), (0.010, 0.026), (0, 0.027)], b, cx, 0, 12, base=0.765)
        for s in (-1, 1):
            y = s * (D - 0.06)
            p.box(cx - 0.075, min(y, y + s * 0.016), 0.36, cx + 0.075, max(y, y + s * 0.016), 0.55, g, 0.010, 3)
            bolts(p, [(cx + i * 0.058, y + s * 0.017, 0.455 + j * 0.075) for i in (-1, 1) for j in (-1, 1)], 0.009, b)
            for q in range(6):
                z = 0.395 + q * 0.024
                p.box(cx - 0.045, min(y, y + s * 0.024), z, cx + 0.045, max(y, y + s * 0.024), z + 0.012, g, 0.003)
            p.box(cx - 0.06, min(y, y + s * 0.010), 0.15, cx + 0.06, max(y, y + s * 0.010), 0.32, g, 0.006)
            bolts(p, [(cx + i * 0.045, y + s * 0.011, 0.235 + j * 0.065) for i in (-1, 1) for j in (-1, 1)], 0.007)
        p.rod([(cx, D - 0.05, 0.585), (cx, D - 0.035, 0.64), (cx, D - 0.09, 0.70), (cx, 0.09, 0.73)], 0.009, cu)
    p.rod([(x0 + 0.06, D - 0.045, 0.585), (x1 - 0.05, D - 0.045, 0.585)], 0.016, cu)
    p.rod([(x0 + 0.06, -D + 0.045, 0.62), (x1 - 0.05, -D + 0.045, 0.62)], 0.034, kit.iron('manifold', (0.24, 0.19, 0.17), rust=0.9))
    # flywheel and guard
    p.lathe([(0.27, -0.045), (0.275, -0.03), (0.275, 0.03), (0.27, 0.045)], ir, 0, 0.40, 40, axis='x', base=0.20)
    for y, sgn in ((-D + 0.02, -1), (D - 0.02, 1)):
        p.box(0.135, y - 0.004, 0.115, 0.27, y + 0.004, 0.70, red, 0.003)
        for k in range(7):
            p.box(0.15, y - 0.007, 0.17 + k * 0.07, 0.255, y + 0.007, 0.205 + k * 0.07, dk, 0)
    p.box(0.135, -D + 0.02, 0.692, 0.27, D - 0.02, 0.704, red, 0.004)
    # alternator
    p.lathe([(0.12, 0), (0.24, 0.015), (0.26, 0.05), (0.26, 0.40), (0.24, 0.44), (0.12, 0.47), (0.10, 0.52), (0, 0.53)], g, 0, 0.40, 40, axis='x', base=0.29)
    for k in range(20):
        a = 2 * math.pi * k / 20
        p.box(0.36, 0.262 * math.cos(a) - 0.008, 0.40 + 0.262 * math.sin(a) - 0.008, 0.66, 0.262 * math.cos(a) + 0.008, 0.40 + 0.262 * math.sin(a) + 0.008, g, 0.003)
    p.box(0.34, -0.20, 0.115, 0.70, 0.20, 0.20, g, 0.008)
    p.group = 'box'
    p.box(0.40, -0.12, 0.64, 0.64, 0.12, 0.78, g, 0.012, 3)
    p.group = None
    p.rod([(0.60, -0.02, 0.80), (0.60, -0.02, 0.86)], 0.02, ir)
    # board with the lever
    p.group = 'board'
    p.box(-0.25, D - 0.05, 0.25, 0.25, D + 0.035, 0.75, kit.paint('boardgrey', (0.25, 0.27, 0.27), rough=0.4, chips=0.4), 0.010, 3)
    y = D + 0.035
    bolts(p, [(sx * 0.225, y, z) for sx in (-1, 1) for z in (0.275, 0.725)], 0.010, b)
    gauge(p, -0.135, y, 0.63, 0.075, 200)
    gauge(p, 0.045, y, 0.63, 0.075, 205)
    p.box(-0.21, y - 0.002, 0.29, 0.02, y + 0.006, 0.40, b, 0.003)
    p.text('HOLLOWMERE', -0.095, y + 0.006, 0.368, 0.030, dk)
    p.text('No 2', -0.095, y + 0.006, 0.325, 0.034, dk)
    for k in range(3):
        p.lathe([(0.017, 0), (0.017, 0.008), (0.012, 0.016), (0, 0.018)], [red, g, kit.paint('amber', (0.60, 0.38, 0.10))][k], -0.17 + k * 0.075, 0.465, 14, axis='y', base=y)
    p.box(0.145, y - 0.004, 0.34, 0.205, y + 0.006, 0.60, dk, 0.004)
    p.rod([(0.175, y, 0.40), (0.175, y + 0.05, 0.56)], 0.011, ir, smooth=False)
    p.ball(0.175, y + 0.055, 0.575, 0.027, red)
    p.group = None
    ex = kit.iron('exhaust', (0.24, 0.19, 0.17), rust=0.9)
    p.lathe([(0.075, 0), (0.08, 0.02), (0.05, 0.035), (0.05, 0.09), (0.085, 0.12), (0.085, 0.30), (0.05, 0.33), (0.05, 0.40)], ex, 0.6, 0, 20, base=0.78)
    # light: the bed, the block with its rocker covers, the guard, the
    # alternator's drum with its feet and terminal box, the board, the exhaust
    nb = ['board']
    for sgn in (1, -1):
        p.wall('bed', (-sgn * W, sgn * D), (sgn * W, sgn * D), 0, 0.118, (0, sgn), hide=nb, out=0.02, deep=0.10, px=(64, 6))
    for x, sgn in ((-W, -1), (W, 1)):
        p.wall('bedend', (x, sgn * D), (x, -sgn * D), 0, 0.118, (sgn, 0), hide=nb, out=0.02, deep=0.3, px=(24, 6))
    y = D - 0.055
    p.wall('engs', (x0, y), (0.135, y), 0.115, 0.69, (0, 1), hide=nb, out=0.07, deep=0.12, weight=1.2)
    p.wall('engn', (0.135, -y), (x0, -y), 0.115, 0.69, (0, -1), hide=nb, out=0.06, deep=0.12, weight=0.8)
    p.wall('engw', (x0, -y), (x0, y), 0.115, 0.69, (-1, 0), hide=nb, out=0.02, deep=0.10, weight=0.8)
    p.top('engt', x0, -y, 0.135, y, 0.69, hide=nb, out=0.12, deep=0.12)
    p.wall('rocker', (x0, 0), (0.135, 0), 0.69, 0.795, (0, 1), cut=True, two=True, thin=True, hide=nb, out=0.12, deep=0.24, px=(60, 8))
    p.carton('guard', 0.133, -D + 0.014, 0.115, 0.272, D - 0.014, 0.706, hide=nb, out=0.01, deep=0.05)
    n, R, zc, xa, xb = 8, 0.268, 0.40, 0.29, 0.76
    q = R / math.cos(math.pi / n) * 0.99
    P = [(q * math.cos(math.pi / n + 2 * math.pi * k / n), zc + q * math.sin(math.pi / n + 2 * math.pi * k / n)) for k in range(n)]
    from mathutils import Vector
    for k in range(n):
        (ya, za), (yb, zb) = P[k], P[(k + 1) % n]
        m = 2 * math.pi * (k + 1) / n
        if math.sin(m) < -0.9:
            continue
        key = f"alt{round(9 * math.sin(m))}"
        first = key not in p.charts
        p.poly(key, [(xa, yb, zb), (xb, yb, zb), (xb, ya, za), (xa, ya, za)], (0, math.cos(m), math.sin(m)), up=(0, -math.sin(m) if abs(math.sin(m)) > 0.9 else 0, 1) if abs(math.sin(m)) > 0.9 else (0, 0, 1),
               like=None if first else p.charts[key]['uv0'], hide=['board', 'box'], out=0.04, deep=0.14)
        if first:
            p.charts[key]['uv0'] = p.faces[-1]['uv']
    p.charts['cap'] = dict(frame=(Vector((xb, 0, zc)), Vector((0, -1, 0)), Vector((0, 0, -1)), Vector((1, 0, 0))), w=2 * q, h=2 * q, top=None, out=0.10, deep=0.2, hide=nb)
    uv = lambda v: (0.5 - v[0] / (2 * q), (zc - v[1]) / (2 * q) + 0.5)
    for t in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)):
        Q = [P[i] for i in t]
        p.poly('cap', [(xb, a, z) for a, z in Q], (1, 0, 0), like=[uv(v) for v in Q])
    for sgn in (1, -1):
        p.wall('foot', (0.52 - sgn * 0.18, sgn * 0.20), (0.52 + sgn * 0.18, sgn * 0.20), 0.115, 0.21, (0, sgn), hide=nb, out=0.02, deep=0.05, px=(24, 6))
    p.carton('term', 0.40, -0.12, 0.655, 0.64, 0.12, 0.782, hide=nb, out=0.02, deep=0.06)
    p.wall('board', (-0.25, D + 0.036), (0.25, D + 0.036), 0.25, 0.75, (0, 1), show=['board'], out=0.10, deep=0.05, weight=1.3)
    p.wall('bside', (-0.25, D - 0.05), (-0.25, D + 0.036), 0.25, 0.75, (-1, 0), show=['board'], out=0.02, deep=0.05)
    p.wall('bside', (0.25, D + 0.036), (0.25, D - 0.05), 0.25, 0.75, (1, 0))
    p.top('btop', -0.25, D - 0.05, 0.25, D + 0.036, 0.75, show=['board'], out=0.02, deep=0.05, px=(24, 4))
    p.wall('pipe', (0.515, 0), (0.685, 0), 0.78, 1.2, (0, 1), cut=True, two=True, thin=True, out=0.1, deep=0.2)
    p.wall('pipe', (0.60, 0.085), (0.60, -0.085), 0.78, 1.2, (1, 0), cut=True, two=True, thin=True)
    p.boxes = [(-0.9, -0.32, 0.9, 0.36)]


@piece('fusebox', tex=1)
def fusebox(p):
    """The fuse board: an iron case with its door swung off, three porcelain
    holders, a knife switch, cloth-covered cable."""
    W, z0, z1, D = 0.20, 0.55, 1.05, 0.10
    c = kit.paint('fusegrey', (0.27, 0.31, 0.30), rough=0.45, chips=0.5, under=(0.30, 0.17, 0.10), stain=0.3)
    por, b, dk = kit.paint('porcelain', (0.70, 0.68, 0.60), rough=0.2, stain=0.3), brass(), kit.plain('slateback', (0.10, 0.11, 0.12), 0.4)
    p.box(-W, 0, z0, W, 0.02, z1, c, 0.004)
    for x0, x1, a, b_ in ((-W, W, z0, z0 + 0.02), (-W, W, z1 - 0.02, z1), (-W, -W + 0.02, z0, z1), (W - 0.02, W, z0, z1)):
        p.box(x0, 0, a, x1, D, b_, c, 0.006)
    p.box(-W + 0.02, 0.02, z0 + 0.02, W - 0.02, 0.035, z1 - 0.02, dk, 0)
    for k in range(3):
        x = -0.115 + k * 0.115
        p.box(x - 0.040, 0.03, 0.75, x + 0.040, 0.062, 0.985, por, 0.010, 3)
        for z in (0.785, 0.95):
            p.box(x - 0.024, 0.055, z - 0.014, x + 0.024, 0.080, z + 0.014, b, 0.004)
        p.box(x - 0.012, 0.058, 0.80, x + 0.012, 0.064, 0.935, dk, 0.002)
    p.box(-0.13, 0.03, 0.60, 0.13, 0.055, 0.71, por, 0.008, 3)
    p.rod([(-0.09, 0.07, 0.655), (0.09, 0.07, 0.655)], 0.012, b, smooth=False)
    p.box(-0.02, 0.06, 0.62, 0.02, 0.095, 0.69, kit.paint('signalred', (0.50, 0.10, 0.07), chips=0.3), 0.008, 3)
    cab = kit.cloth('cable', (0.24, 0.17, 0.11), weave=0.6)
    for x in (-0.12, 0.0, 0.12):
        p.rod([(x, 0.05, 1.02), (x, 0.05, 1.0), (x, 0.05, 0.97)], 0.010, cab)
        p.rod([(x, 0.05, 0.76), (x * 0.8, 0.055, 0.73), (x * 0.6, 0.05, 0.70)], 0.009, cab)
    bolts(p, [(sx * (W - 0.010), D, z) for sx in (-1, 1) for z in (z0 + 0.03, 0.8, z1 - 0.03)], 0.007, b)
    p.wall('front', (-W, D), (W, D), z0, z1, (0, 1), out=0.03, deep=0.2, px=(52, 64))
    p.carton('side', -W, 0, z0, W, D, z1, 'we', out=0.02, deep=0.1, px=(8, 40))
    p.solid = False
    p.boxes = []


@piece('boiler', tex=3)
def boiler(p):
    """A riveted horizontal boiler on brick saddles: firebox door, gauge glass
    and dial on its front plate, a steam dome, the flue to the ceiling."""
    R, zc, y0, y1 = 0.36, 0.52, -0.60, 0.42
    pl = kit.iron('boilerplate', (0.20, 0.19, 0.18), rust=0.7, rough=0.5, rustc=(0.38, 0.19, 0.09))
    ir, b = castiron(), brass()
    p.lathe([(R - 0.002, y0), (R, y0 + 0.01), (R, y1 - 0.01), (R - 0.002, y1)], pl, 0, zc, 56, axis='y')
    for y in (y0 + 0.03, -0.26, 0.06, y1 - 0.03):
        p.lathe([(R + 0.001, -0.024), (R + 0.007, -0.022), (R + 0.007, 0.022), (R + 0.001, 0.024)], pl, 0, zc, 56, axis='y', base=y)
        for k in range(28):
            a = 2 * math.pi * k / 28
            for dy in (-0.012, 0.012):
                p.ball((R + 0.008) * math.cos(a), y + dy, zc + (R + 0.008) * math.sin(a), 0.0075, pl, n=8)
    p.lathe([(R - 0.03, 0), (R - 0.03, 0.012), (0, 0.014)], pl, 0, zc, 56, axis='y', base=y1)
    for k in range(26):
        a = 2 * math.pi * k / 26
        p.ball((R - 0.045) * math.cos(a), y1 + 0.013, zc + (R - 0.045) * math.sin(a), 0.0095, pl, n=8, sy=0.6)
    y = y1 + 0.012
    p.box(-0.16, y, 0.22, 0.16, y + 0.028, 0.50, ir, 0.008)
    for s, (a, b_) in ((-1, (-0.148, -0.004)), (1, (0.004, 0.148))):
        p.box(a, y + 0.02, 0.232, b_, y + 0.042, 0.488, ir, 0.010, 3)
        p.group = 'glow'
        for k in range(4):
            p.box(a + 0.03, y + 0.035, 0.27 + k * 0.042, b_ - 0.03, y + 0.0445, 0.285 + k * 0.042, kit.glow('ember', (0.95, 0.42, 0.10), 0.8), 0)
        p.group = None
        p.box(s * 0.155 - 0.02, y + 0.018, 0.28, s * 0.155 + 0.012, y + 0.046, 0.305, ir, 0.004)
        p.box(s * 0.155 - 0.02, y + 0.018, 0.42, s * 0.155 + 0.012, y + 0.046, 0.445, ir, 0.004)
    p.rod([(-0.03, y + 0.055, 0.43), (0.05, y + 0.055, 0.40)], 0.010, b, smooth=False)
    gauge(p, 0.0, y, 0.70, 0.085, 60)
    for s in (-1, 1):
        p.rod([(s * 0.17, y + 0.025, 0.58), (s * 0.17, y + 0.025, 0.76)], 0.011, kit.plain('gaugeglass', (0.45, 0.52, 0.50), 0.1, 0.9))
        for z in (0.58, 0.76):
            p.rod([(s * 0.17, y - 0.01, z), (s * 0.17, y + 0.025, z)], 0.016, b, smooth=False)
            p.ball(s * 0.17, y + 0.03, z, 0.020, b)
    p.group = 'top'
    p.lathe([(0.15, 0), (0.135, 0.02), (0.13, 0.12), (0.105, 0.16), (0.05, 0.18), (0.05, 0.20), (0, 0.205)], pl, 0, -0.05, 28, base=zc + R - 0.03)
    p.rod([(0.05, -0.05, 0.99), (0.12, -0.05, 1.01), (0.15, -0.05, 1.06)], 0.012, b)
    p.lathe([(0.10, 0), (0.115, 0.02), (0.115, 0.05), (0.09, 0.055), (0.09, 1.3)], pl, 0, -0.42, 26, base=zc + R - 0.07)
    for z in (1.10, 1.48, 1.86):
        p.lathe([(0.091, 0), (0.100, 0.004), (0.100, 0.036), (0.091, 0.04)], pl, 0, -0.42, 26, base=z)
    p.group = None
    br, mor = kit.stone('saddlebrick', (0.34, 0.17, 0.115), rough=0.95), kit.stone('mortar', (0.30, 0.28, 0.25), rough=1.0)
    for yc in (-0.38, 0.22):
        p.box(-0.295, yc - 0.075, 0, 0.295, yc + 0.075, 0.30, mor, 0)
        for j in range(4):
            for i in range(-1, 4):
                a, b_ = max(-0.30, -0.30 + (i + 0.5 * (j % 2)) * 0.17), min(0.30, -0.30 + (i + 1 + 0.5 * (j % 2)) * 0.17)
                if b_ - a > 0.03:
                    p.box(a + 0.004, yc - 0.082, j * 0.062 + 0.004, b_ - 0.004, yc + 0.082, j * 0.062 + 0.058, br, 0.004)
    # light: a ten-sided drum
    n = 10
    from mathutils import Vector
    ang = [math.pi / n + 2 * math.pi * k / n for k in range(n)]
    q = R / math.cos(math.pi / n) * 0.985
    P = [(q * math.cos(a), zc + q * math.sin(a)) for a in ang]
    for k in range(n):
        (xa, za), (xb, zb) = P[k], P[(k + 1) % n]
        m = ang[k] + math.pi / n
        if math.sin(m) < -0.9:
            continue                                        # (never seen: the underside)
        N = (math.cos(m), 0, math.sin(m))
        c = [(xb, y1, zb), (xa, y1, za), (xa, y0, za), (xb, y0, zb)]
        key = f"drum{round(9 * math.sin(m))}"                # (the two sides alike, each height its own)
        first = key not in p.charts
        p.poly(key, c, N, up=(0, -1, 0), like=None if first else p.charts[key]['uv0'], out=0.05, deep=0.2, hide=['top'])
        if first:
            p.charts[key]['uv0'] = p.faces[-1]['uv']
    w = 2 * q
    for yy, s, key in ((y1 + 0.012, 1, 'front'), (y0, -1, 'rear')):
        p.charts[key] = dict(frame=(Vector((0, yy, zc)), Vector((s, 0, 0)), Vector((0, 0, -1)), Vector((0, s, 0))), w=w, h=w, top=None, out=0.08, deep=0.2, weight=1.0 if s > 0 else 0.5, hide=['top'], glow=s > 0)
        uv = lambda v: (s * v[0] / w + 0.5, (zc - v[1]) / w + 0.5)
        for t in ((0, 1, 2, 3), (0, 3, 4, 9), (4, 5, 8, 9), (5, 6, 7, 8)):
            Q = [P[i] for i in t]
            p.poly(key, [(x, yy, z) for x, z in Q], (0, s, 0), like=[uv(v) for v in Q])
    p.wall('dome', (-0.15, -0.05), (0.15, -0.05), zc + R - 0.04, 1.075, (0, 1), cut=True, two=True, thin=True, out=0.2, deep=0.2)
    p.wall('dome', (0, 0.10), (0, -0.20), zc + R - 0.04, 1.075, (1, 0), cut=True, two=True, thin=True)
    p.ring('pipe', [(0.095, zc + R * 0.8), (0.095, 2.0)], 6, math.pi / 6, cy=-0.42, out=0.05, deep=0.1, px=(8, 48))
    for yc in (-0.38, 0.22):
        p.wall('saddle', (-0.30, yc + 0.08), (0.30, yc + 0.08), 0, 0.27, (0, 1), out=0.02, deep=0.05) if yc > 0 else p.wall('saddle', (-0.30, yc + 0.08), (0.30, yc + 0.08), 0, 0.27, (0, 1))
        p.wall('saddle', (0.30, yc - 0.08), (-0.30, yc - 0.08), 0, 0.27, (0, -1))
        p.wall('saddles', (-0.30, yc - 0.08), (-0.30, yc + 0.08), 0, 0.27, (-1, 0), out=0.02, deep=0.05)
        p.wall('saddles', (0.30, yc + 0.08), (0.30, yc - 0.08), 0, 0.27, (1, 0), mirror=True)
    p.boxes = [(-R, y0, R, y1 + 0.04)]


@piece('cistern', tex=3)
def cistern(p):
    """The attic's water tank: riveted plates weeping rust at the seams, a
    ballcock's box, the feed and overflow pipes, two timber bearers."""
    W, D, z0, z1 = 0.60, 0.70, 0.12, 0.80
    pl = kit.iron('tankplate', (0.22, 0.24, 0.24), rust=0.6, rough=0.55, rustc=(0.38, 0.20, 0.10))
    ox, ty = oak(rough=0.8), oak('y', rough=0.8)
    for x in (-0.48, 0.38):
        p.box(x, 0.02, 0, x + 0.10, D - 0.02, 0.12, ty, 0.006)
    p.box(-W + 0.01, 0.0, z0, W - 0.01, D - 0.012, z1 - 0.02, pl, 0.004)
    p.box(-W, 0, z1 - 0.035, W, D, z1, pl, 0.006)
    p.box(-W, 0, z0, W, D, z0 + 0.03, pl, 0.006)
    for x in (-W + 0.03, -0.2, 0.2, W - 0.03):
        p.box(x - 0.022, D - 0.014, z0, x + 0.022, D - 0.002, z1 - 0.02, pl, 0.003)
        bolts(p, [(x + s * 0.011, D - 0.001, z0 + 0.06 + k * 0.05) for k in range(12) for s in (-1, 1)], 0.0075, pl)
    bolts(p, [(-W + 0.04 + k * 0.0525, D + 0.001, z) for k in range(22) for z in (z0 + 0.015, z1 - 0.018)], 0.0075, pl)
    for s in (-1, 1):
        for y in (0.04, D / 2, D - 0.04):
            p.box(s * W - 0.012, y - 0.022, z0, s * W + 0.0, y + 0.022, z1 - 0.02, pl, 0.003)
            bolts(p, [(s * W, y + q * 0.011, z0 + 0.06 + k * 0.05) for k in range(12) for q in (-1, 1)], 0.0075, pl, axis='x')
    # boarded lid with the ballcock's trap
    n = 6
    for k in range(n):
        y = 0.02 + k * (D - 0.06) / n
        p.box(-W + 0.03, y + 0.002, z1 - 0.01, W - 0.03, y + (D - 0.06) / n - 0.002, z1 + 0.004, ox, 0.004)
    p.box(-0.40, 0.16, z1, -0.10, 0.50, z1 + 0.012, ox, 0.006)
    p.rod([(-0.28, 0.33, z1 + 0.012), (-0.28, 0.33, z1 + 0.03), (-0.22, 0.33, z1 + 0.03), (-0.22, 0.33, z1 + 0.012)], 0.007, castiron(), smooth=False)
    cu = kit.metal('copperpipe', (0.55, 0.28, 0.16), tarnish=0.4)
    p.rod([(W - 0.14, 0.14, 0.80), (W - 0.14, 0.14, 2.0)], 0.030, cu, smooth=False)
    for z in (0.83, 1.35, 1.8):
        p.lathe([(0.031, 0), (0.042, 0.004), (0.042, 0.03), (0.031, 0.034)], brass(), W - 0.14, 0.14, 14, base=z)
    p.rod([(0.30, D - 0.01, 0.70), (0.30, D + 0.03, 0.70), (0.30, D + 0.03, 0.60), (0.30, D + 0.025, 0.05)], 0.018, cu)
    p.box(-0.10, D - 0.004, 0.42, 0.10, D + 0.004, 0.52, brass(), 0.003)
    dk = kit.plain('ink', (0.08, 0.07, 0.08), dirt=0)
    p.text('300 GALLS', 0, D + 0.004, 0.47, 0.034, dk)
    p.wall('front', (-W, D), (W, D), 0, z1, (0, 1), cut=True, out=0.05, deep=0.10, px=(64, 56))
    p.carton('side', -W, 0, 0, W, D, z1, 'we', cut=True, out=0.03, deep=0.10)
    p.top('top', -W, 0, W, D, z1, out=0.05, deep=0.1)
    p.wall('pipe', (W - 0.182, 0.14), (W - 0.098, 0.14), z1, 2.0, (0, 1), cut=True, two=True, thin=True, out=0.05, deep=0.08, px=(6, 48))
    p.wall('pipe', (W - 0.14, 0.182), (W - 0.14, 0.098), z1, 2.0, (1, 0), cut=True, two=True, thin=True)
    p.boxes = [(-W, 0, W, D)]


@piece('piano', tex=3)
def piano(p):
    """An upright piano: fretwork panels lined with silk, brass candle sconces,
    a music desk with a sheet left on it, keys gone yellow."""
    W, D, H = 0.50, 0.32, 0.86
    m, mz, b = ebony(), ebony('z'), brass()
    kd = 0.12
    p.box(-W, 0, 0.05, W, D - 0.03, H - 0.03, mz, 0.006)
    p.box(-W - 0.012, 0, H - 0.03, W + 0.012, D + 0.012, H, m, 0.010, 3)
    p.box(-W - 0.004, 0, 0, W + 0.004, D + 0.004, 0.055, m, 0.008)
    silk = kit.cloth('fretsilk', (0.40, 0.13, 0.12), sheen=0.5)
    gold = kit.metal('gilt', (0.60, 0.42, 0.16), tarnish=0.3)
    y = D - 0.012
    # upper door: three panels, the middle one behind the desk
    for x0, x1 in ((-W + 0.02, -0.19), (-0.18, 0.18), (0.19, W - 0.02)):
        p.box(x0, D - 0.035, 0.535, x1, y - 0.008, H - 0.04, silk, 0)
        for a, c, q, r in ((x0, x1, 0.535, 0.560), (x0, x1, H - 0.065, H - 0.04), (x0, x0 + 0.025, 0.535, H - 0.04), (x1 - 0.025, x1, 0.535, H - 0.04)):
            p.box(a, D - 0.03, q, c, y + 0.004, r, m, 0.004)
        cx, cz = (x0 + x1) / 2, (0.535 + H - 0.04) / 2
        for k in range(8):
            a = math.pi * k / 4
            R = 0.085
            p.rod([(cx, y, cz), (cx + 0.5 * R * math.cos(a + 0.35), y, cz + 0.5 * R * math.sin(a + 0.35)), (cx + R * math.cos(a), y, cz + R * math.sin(a))], 0.0055, m)
        p.rod([(cx + 0.085 * math.cos(2 * math.pi * k / 20), y, cz + 0.085 * math.sin(2 * math.pi * k / 20)) for k in range(20)], 0.006, m, closed=True)
    paper = kit.plain('paper', (0.70, 0.64, 0.50), dirt=0.2)
    p.group = 'desk'
    p.box(-0.17, D + 0.01, 0.53, 0.17, D + 0.03, 0.545, m, 0.003)
    for s in (-1, 1):
        p.box(s * 0.062 - 0.060, D + 0.004, 0.545, s * 0.062 + 0.060, D + 0.008, 0.72, paper, 0.001)
        for k in range(5):
            for q in range(3):
                z = 0.70 - k * 0.032 - q * 0.005
                p.box(s * 0.062 - 0.050, D + 0.007, z, s * 0.062 + 0.050, D + 0.0088, z + 0.0014, kit.plain('ink', (0.08, 0.07, 0.08), dirt=0), 0)
    p.group = None
    for s in (-1, 1):
        x = s * 0.36
        p.lathe([(0.020, 0), (0.020, 0.006), (0.010, 0.010), (0, 0.011)], b, x, 0.66, 14, axis='y', base=y)
        p.rod([(x, y, 0.66), (x, y + 0.05, 0.635), (x + s * 0.02, y + 0.09, 0.65), (x + s * 0.03, y + 0.10, 0.675)], 0.007, b)
        p.lathe([(0.022, 0), (0.026, 0.006), (0.012, 0.008), (0.013, 0.025), (0, 0.026)], b, x + s * 0.03, y + 0.10, 14, base=0.675)
        p.lathe([(0.010, 0), (0.010, 0.055), (0.006, 0.06), (0, 0.061)], kit.plain('candle', (0.72, 0.68, 0.55)), x + s * 0.03, y + 0.10, 12, base=0.70)
    # keyboard
    p.box(-W, D - 0.03, 0.44, W, D + kd, 0.475, m, 0.006)
    for s in (-1, 1):
        x = s * (W - 0.028)
        p.box(x - 0.028, D - 0.04, 0.47, x + 0.028, D + kd, 0.525, m, 0.010, 3)
        p.lathe([(0.030, 0), (0.024, 0.03), (0.030, 0.06), (0.020, 0.10), (0.030, 0.20), (0.034, 0.32), (0.022, 0.36), (0.034, 0.39), (0.034, 0.41)], mz, s * (W - 0.04), D + kd - 0.045, 16, base=0.04)
        p.box(s * (W - 0.04) - 0.04, D - 0.04, 0, s * (W - 0.04) + 0.04, D + kd, 0.045, m, 0.010)
    iv, bk = kit.paint('ivory', (0.68, 0.62, 0.47), rough=0.3, stain=0.4), kit.plain('ebonykey', (0.05, 0.045, 0.045), 0.2, 0.6)
    n = 28
    kw = (2 * W - 0.12) / n
    for k in range(n):
        x = -W + 0.06 + k * kw
        p.box(x + 0.0012, D - 0.03, 0.475, x + kw - 0.0012, D + kd - 0.012, 0.497, iv, 0.002)
        if k % 7 in (0, 1, 3, 4, 5) and k < n - 1:
            p.box(x + kw * 0.70, D - 0.03, 0.495, x + kw * 1.30, D + kd - 0.055, 0.512, bk, 0.003)
    p.box(-W + 0.055, D - 0.035, 0.495, W - 0.055, D - 0.026, 0.515, kit.cloth('namefelt', (0.40, 0.07, 0.08)), 0.002)
    # lower door and pedals
    p.panel(-W + 0.06, 0.08, W - 0.06, 0.42, D - 0.012, m, rail=0.05)
    for x in (-0.05, 0.05):
        p.box(x - 0.014, D - 0.02, 0.030, x + 0.014, D + 0.055, 0.044, b, 0.006, 3)
    p.wall('upper', (-W, D), (W, D), 0.50, H, (0, 1), out=0.10, deep=0.2, hide=['desk'])
    p.wall('desk', (-0.17, D + 0.02), (0.17, D + 0.02), 0.50, 0.725, (0, 1), cut=True, show=['desk'], out=0.05, deep=0.05)
    p.wall('lower', (-W, D - 0.002), (W, D - 0.002), 0, 0.45, (0, 1), out=0.06, deep=0.1)
    p.top('keys', -W, D, W, D + kd, 0.505, out=0.03, deep=0.1, px=(64, 14))
    p.wall('slip', (-W, D + kd), (W, D + kd), 0.44, 0.505, (0, 1), out=0.02, deep=0.1, px=(64, 6))
    p.top('lid', -W, 0, W, D, H, out=0.03, deep=0.1, weight=0.7)
    p.wall('side', (-W, 0), (-W, D), 0, H, (-1, 0), out=0.02, deep=0.1, weight=0.7)
    p.wall('side', (W, D), (W, 0), 0, H, (1, 0), mirror=True)
    p.wall('cheek', (-W, D), (-W, D + kd), 0.0, 0.525, (-1, 0), cut=True, two=True, thin=True, out=0.02, deep=0.08)
    p.wall('cheek', (W, D + kd), (W, D), 0.0, 0.525, (1, 0), cut=True, two=True, thin=True, mirror=True)
    p.boxes = [(-W, 0, W, D + 0.12)]


@piece('clock', tex=3)
def clock(p):
    """The hall's long-case clock, stopped at ten past two: a swan-neck hood
    on twisted columns, a painted dial, the pendulum behind glass."""
    m, mz, b = mahogany(), mahogany('z'), brass()
    gold = kit.metal('gilt', (0.62, 0.45, 0.17), tarnish=0.2)
    dk = kit.plain('ink', (0.06, 0.05, 0.05), dirt=0)
    # base
    p.box(-0.165, 0, 0.0, 0.165, 0.195, 0.05, m, 0.006)
    p.box(-0.150, 0, 0.05, 0.150, 0.185, 0.33, mz, 0.005)
    p.panel(-0.130, 0.075, 0.130, 0.305, 0.195, mz, rail=0.04)
    p.moulding(-0.142, 0, 0.142, 0.180, 0.325, [(0.018, 0.012), (0.008, 0.016)], m)
    # trunk with its glazed door
    p.box(-0.125, 0, 0.34, 0.125, 0.165, 0.84, mz, 0.005)
    y = 0.165
    for s in (-1, 1):
        p.lathe([(0.012, 0), (0.014, 0.02), (0.009, 0.03), (0.009, 0.43), (0.014, 0.44), (0.012, 0.46)], mz, s * 0.112, y - 0.002, 12, base=0.365)
        for k in range(8):
            p.box(s * 0.112 - 0.0098, y + 0.004, 0.42 + k * 0.045, s * 0.112 + 0.0098, y + 0.009, 0.427 + k * 0.045, dk, 0)
    door = [(-0.088, 0.365), (0.088, 0.365), (0.088, 0.76)] + [(0.088 * math.cos(a), 0.76 + 0.055 * math.sin(a)) for a in [math.pi * k / 12 for k in range(1, 12)]] + [(-0.088, 0.76)]
    hole = [(x * 0.74, 0.40 + (z - 0.365) * 0.895) for x, z in door]
    p.plate(door, mz, y + 0.014, thick=0.018, bevel=0.005, holes=[hole])
    p.box(-0.075, y - 0.02, 0.38, 0.075, y - 0.012, 0.81, kit.plain('casedark', (0.045, 0.04, 0.05), dirt=0), 0)
    p.rod([(0, y - 0.003, 0.80), (0, y - 0.003, 0.50)], 0.0045, b, smooth=False)
    p.lathe([(0.042, 0), (0.040, 0.006), (0.020, 0.010), (0, 0.011)], b, 0, 0.475, 26, axis='y', base=y - 0.008)
    for s in (-1, 1):
        p.lathe([(0.013, 0), (0.014, 0.005), (0.014, 0.075), (0.012, 0.08), (0, 0.084)], b, s * 0.034, y - 0.002, 14, base=0.60 if s < 0 else 0.535)
        p.rod([(s * 0.034, y - 0.002, 0.68 if s < 0 else 0.62), (s * 0.034, y - 0.002, 0.80)], 0.0018, b, smooth=False)
    p.ball(0.074, y + 0.018, 0.57, 0.008, b)
    # hood
    p.moulding(-0.130, 0, 0.130, 0.170, 0.835, [(0.010, 0.012), (0.024, 0.014), (0.034, 0.012)], m)
    p.box(-0.155, 0, 0.872, 0.155, 0.19, 1.185, mz, 0.005)
    yh = 0.19
    N = 64
    yy, xx = (np.mgrid[:N, :N] + 0.5) / N * 2 - 1
    r = np.hypot(xx, yy)
    img = np.zeros((N, N, 3))
    img[:] = (0.44, 0.30, 0.12)
    dial = r < 0.93
    img[dial] = (0.74, 0.69, 0.53)
    a = np.arctan2(xx, -yy)
    hour = np.abs(((a / (2 * np.pi) * 12 + 0.5) % 1) - 0.5) / 12 * 2 * np.pi * r
    img[dial & (r > 0.60) & (r < 0.84) & (hour < 0.050)] = (0.09, 0.07, 0.07)
    img[dial & (np.abs(r - 0.885) < 0.022)] = (0.30, 0.20, 0.13)
    img[dial & (np.abs(r - 0.30) < 0.02)] = (0.55, 0.42, 0.25)
    for (cx, cy) in ((-0.88, -0.88), (0.88, -0.88), (-0.88, 0.88), (0.88, 0.88)):
        img[np.hypot(xx - cx * 0.95, yy - cy * 0.95) < 0.16] = (0.80, 0.60, 0.24)
    p.relief((-0.118, yh + 0.004, 1.155), (0.236, 0, 0), (0, 0, -0.236), lambda u, v: 0 * u, kit.picture('dialface', img, 0.4), 2, 2, uv=True)
    cz = 1.037
    for ang, L, w in ((math.radians(65), 0.060, 0.0075), (math.radians(60), 0.092, 0.0052)):      # ten past two
        p.rod([(-0.014 * math.sin(ang), yh + 0.012, cz - 0.014 * math.cos(ang)), (L * math.sin(ang), yh + 0.012, cz + L * math.cos(ang))], w, dk, smooth=False)
    p.ball(0, yh + 0.014, cz, 0.011, b)
    for x0, x1, z0, z1 in ((-0.140, 0.140, 0.895, 0.919), (-0.140, 0.140, 1.155, 1.179), (-0.140, -0.118, 0.895, 1.179), (0.118, 0.140, 0.895, 1.179)):
        p.box(x0, yh - 0.004, z0, x1, yh + 0.018, z1, mz, 0.005)
    for s in (-1, 1):
        p.lathe([(0.014, 0), (0.016, 0.012), (0.010, 0.02), (0.010, 0.27), (0.016, 0.28), (0.014, 0.30)], mz, s * 0.153, yh + 0.004, 12, base=0.88)
        for z in (0.888, 1.172):
            p.ball(s * 0.153, yh + 0.004, z, 0.017, gold, sz=0.5)
    p.moulding(-0.155, 0, 0.155, 0.195, 1.182, [(0.010, 0.010), (0.022, 0.014)], m)
    for s in (-1, 1):
        neck = [(s * 0.175, 1.205), (s * 0.175, 1.225), (s * 0.13, 1.24), (s * 0.085, 1.285), (s * 0.055, 1.325), (s * 0.030, 1.325), (s * 0.026, 1.295), (s * 0.045, 1.28), (s * 0.02, 1.205)]
        p.plate(neck, m, yh + 0.024, thick=0.04, bevel=0.007)
        p.lathe([(0.017, 0), (0.017, 0.006), (0.008, 0.012), (0, 0.013)], gold, s * 0.042, 1.312, 14, axis='y', base=yh + 0.024)
    p.lathe([(0.014, 0), (0.016, 0.02), (0.008, 0.03), (0.022, 0.055), (0.018, 0.075), (0.006, 0.10), (0, 0.125)], gold, 0, yh, 16, base=1.21)
    # light
    p.wall('base', (-0.165, 0.195), (0.165, 0.195), 0, 0.35, (0, 1), out=0.03, deep=0.1)
    p.wall('trunk', (-0.125, 0.172), (0.125, 0.172), 0.35, 0.84, (0, 1), out=0.03, deep=0.1)
    p.wall('hood', (-0.180, 0.20), (0.180, 0.20), 0.84, 1.34, (0, 1), cut=True, out=0.05, deep=0.09)
    for s, mir in ((-1, False), (1, True)):
        e = (lambda a, c: (c, a)) if mir else (lambda a, c: (a, c))
        p.wall('bs', *e((s * 0.165, 0), (s * 0.165, 0.195)), 0, 0.35, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
        p.wall('ts', *e((s * 0.125, 0), (s * 0.125, 0.172)), 0.35, 0.84, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
        p.wall('hs', *e((s * 0.172, 0), (s * 0.172, 0.20)), 0.84, 1.21, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
    p.top('bt', -0.165, 0, 0.165, 0.195, 0.35, out=0.02, deep=0.05, weight=0.5)
    p.boxes = [(-0.17, 0, 0.17, 0.2)]
