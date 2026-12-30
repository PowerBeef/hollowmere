# SPDX-License-Identifier: MIT
"""Chairs, stools, the drawing room's suite, the chapel's pews."""
import math

import kit
from parts import *


@piece('chair', tex=1)
def chair(p):
    """A balloon-back dining chair: turned front legs, sabre back legs that
    run up into the back's posts, a carved splat, a red drop-in seat."""
    W, m, mv = 0.15, mahogany(), mahogany('z')
    p.group = 'seat'
    p.box(-W, -W, 0.25, W, W, 0.305, m, 0.008)
    p.relief((-W + 0.014, -W + 0.014, 0.303), (2 * W - 0.028, 0, 0), (0, 2 * W - 0.028, 0), pillow(0.028, 0.35), redvelvet())
    p.group = 'legs'
    for s in (-1, 1):
        p.lathe(turned(0, 0.26, 0.028, 'leg'), mv, s * (W - 0.024), W - 0.024)
        p.rod([(s * (W - 0.02), -W - 0.035, 0), (s * (W - 0.02), -W + 0.004, 0.12), (s * (W - 0.02), -W + 0.02, 0.28)], 0.018, mv)
        p.rod([(s * (W - 0.02), -W + 0.02, 0.11), (s * (W - 0.02), W - 0.03, 0.11)], 0.010, m)
    p.rod([(-W + 0.02, 0, 0.11), (W - 0.02, 0, 0.11)], 0.010, m)
    p.group = 'back'
    yb = -W + 0.012
    for s in (-1, 1):
        p.rod([(s * (W - 0.02), yb, 0.28), (s * (W - 0.014), yb - 0.004, 0.45), (s * (W - 0.004), yb - 0.01, 0.60), (s * (W - 0.030), yb - 0.012, 0.70),
               (s * 0.07, yb - 0.012, 0.735), (0, yb - 0.012, 0.728)], 0.0175, mv)
    p.plate([(-0.055, 0.722), (-0.03, 0.75), (0, 0.765), (0.03, 0.75), (0.055, 0.722), (0.028, 0.70), (0, 0.695), (-0.028, 0.70)], m, yb + 0.012, thick=0.03)
    p.plate([(-0.022, 0.30), (0.022, 0.30), (0.030, 0.36), (0.060, 0.44), (0.066, 0.52), (0.042, 0.58), (0.034, 0.66), (0.044, 0.72), (-0.044, 0.72), (-0.034, 0.66),
             (-0.042, 0.58), (-0.066, 0.52), (-0.060, 0.44), (-0.030, 0.36)], mv, yb + 0.004, thick=0.018,
            holes=[[(0, 0.42), (0.026, 0.48), (0.018, 0.545), (0, 0.57), (-0.018, 0.545), (-0.026, 0.48)]])
    p.box(-W + 0.03, yb - 0.01, 0.345, W - 0.03, yb + 0.008, 0.37, m, 0.004)
    p.wall('back', (W, yb), (-W, yb), 0.0, 0.77, (0, -1), cut=True, two=True, thin=True, out=0.05, deep=0.08)     # (seen from behind: the seat is in the way in front)
    p.wall('side', (-W + 0.01, -W - 0.05), (-W + 0.01, W), 0.0, 0.31, (-1, 0), cut=True, two=True, thin=True, show=['seat', 'legs'], out=0.05, deep=0.10)
    p.wall('side', (W - 0.01, W), (W - 0.01, -W - 0.05), 0.0, 0.31, (1, 0), cut=True, two=True, thin=True, mirror=True)
    p.wall('front', (-W, W - 0.01), (W, W - 0.01), 0.0, 0.31, (0, 1), cut=True, two=True, thin=True, show=['seat', 'legs'], out=0.05, deep=0.10, snug=2)
    p.top('top', -W + 0.005, -W + 0.005, W - 0.005, W - 0.005, 0.312, show=['seat'])
    p.far = (3.5, [f for f in p.faces if f['key'] != 'side'])
    p.boxes = [(-0.15, -0.15, 0.15, 0.15)]


def upholstered(p, W, D, back, cloth, pipe, m, seats, wings, za, nx):
    """The suite's armchair and sofa: a sprung seat with loose cushions, rolled
    arms that end in a scroll, a buttoned back."""
    leg = lambda x, y: p.lathe(turned(0, 0.075, 0.032, 'leg'), m, x, y)
    for x in (-W + 0.05, W - 0.05):
        leg(x, D - 0.05)
        p.box(x - 0.02, -D + 0.03, 0, x + 0.02, -D + 0.07, 0.08, m, 0.006)
    if seats > 1:
        leg(0, D - 0.05)
    arm = 0.10
    p.box(-W + 0.004, -D + 0.02, 0.066, W - 0.004, D - 0.018, 0.205, cloth, 0.02, 3)
    p.relief((-W + 0.03, D - 0.022, 0.205), (2 * W - 0.06, 0, 0), (0, 0, -0.13), pillow(0.014, 0.10), cloth)
    p.rod([(-W + 0.01, D - 0.016, 0.075), (W - 0.01, D - 0.016, 0.075)], 0.006, pipe)
    w1 = (2 * W - 2 * arm) / seats
    for k in range(seats):
        x0 = -W + arm + k * w1
        p.box(x0 + 0.003, -D + 0.14, 0.20, x0 + w1 - 0.003, D - 0.002, 0.285, cloth, 0.03, 4)
        p.relief((x0 + 0.006, -D + 0.15, 0.281), (w1 - 0.012, 0, 0), (0, 2 * D - 0.165, 0), pillow(0.024, 0.4, 3 + k, 0.005), cloth)
        for z in (0.212, 0.272):
            p.rod([(x0 + 0.008, D - 0.001, z), (x0 + w1 - 0.008, D - 0.001, z)], 0.006, pipe)
    for s in (-1, 1):
        x = s * (W - 0.054)
        p.box(x - 0.040, -D + 0.05, 0.10, x + 0.046 * (1 if s > 0 else 1), D - 0.026, za - 0.04, cloth, 0.03, 3)
        p.lathe([(0.040, 0), (0.052, 0.02), (0.054, 0.1), (0.054, 2 * D - 0.14), (0.052, 2 * D - 0.05), (0.0, 2 * D - 0.03)], cloth, x, za - 0.052, 20, axis='y', base=-D + 0.02)
        p.lathe([(0.048, 0), (0.052, 0.010), (0.042, 0.020), (0.0, 0.022)], cloth, x, za - 0.052, 20, axis='y', base=D - 0.032)
        p.lathe([(0.030, 0), (0.033, 0.005), (0.028, 0.008), (0.0, 0.008)], pipe, x, za - 0.052, 16, axis='y', base=D - 0.012)
        p.lathe([(0.013, 0), (0.013, 0.012), (0.0, 0.016)], cloth, x, za - 0.052, 12, axis='y', base=D - 0.010)
        p.rod([(x + s * 0.040, D - 0.020, 0.09), (x + s * 0.034, D - 0.020, za - 0.10)], 0.005, pipe)
    p.box(-W + 0.006, -D, 0.08, W - 0.006, -D + 0.085, back - 0.03, cloth, 0.035, 4)
    fn, pts = tufts(nx, 5 if back > 0.7 else 4, 0.026, 0.034, 0.10)
    O, U, V = (-W + 0.05, -D + 0.084, back - 0.02), (2 * W - 0.10, 0, 0), (0, 0.02, 0.28 - back)
    p.relief(O, U, V, fn, cloth, 40 * nx // 2, 72)
    for bu, bv in pts:
        p.ball(O[0] + bu * U[0], O[1] + bv * V[1] + 0.004, O[2] + bv * V[2], 0.009, pipe, sy=0.6)
    p.lathe([(0.02, 0), (0.038, 0.03), (0.041, 2 * W * 0.5), (0.038, 2 * W - 0.05), (0.02, 2 * W - 0.02)], cloth, -D + 0.046, back - 0.042, 18, axis='x', base=-W + 0.01)
    if wings:
        for s in (-1, 1):
            x = s * (W - 0.035)
            p.box(x - 0.030, -D + 0.03, za - 0.05, x + 0.033, -D + 0.20, back - 0.06, cloth, 0.028, 4)
            p.lathe([(0.02, 0), (0.034, 0.03), (0.034, 0.27), (0.02, 0.32)], cloth, x, -D + 0.195, 16, base=za - 0.05)
    # the outside of the back, which a room sees as often as its front: a frame of polished wood, the cloth nailed into it
    y0, y1, z0, z1 = -D - 0.012, -D + 0.012, 0.085, back - 0.05
    mv, mh = (kit.wood('frame_' + g, MAHOGANY, g, rough=0.5, wear=0) for g in 'zx')
    for s in (-1, 1):
        p.box(min(s * W, s * (W - 0.055)) , y0, z0, max(s * W, s * (W - 0.055)), y1, z1, mv, 0.007, 3)
    p.box(-W + 0.05, y0 + 0.003, z0, W - 0.05, y1, z0 + 0.065, mh, 0.006)
    p.plate([(-W + 0.05, z1 - 0.055), (0, z1 - 0.075), (W - 0.05, z1 - 0.055), (W - 0.05, z1), (-W + 0.05, z1)], mh, y1, thick=0.022, bevel=0.005)
    n = max(1, round((2 * W - 0.11) / 0.42))
    w = (2 * W - 0.11) / n
    for k in range(1, n):
        x = -W + 0.055 + k * w
        p.box(x - 0.022, y0 + 0.002, z0 + 0.05, x + 0.022, y1, z1 - 0.05, mv, 0.006)
    outside = kit.cloth(cloth.name + '_back', tuple(0.74 * c for c in (GREEN if 'green' in cloth.name else RED)), sheen=0.3, weave=0.12)
    for k in range(n):
        a, b = -W + 0.055 + k * w + (0.022 if k else 0), -W + 0.055 + (k + 1) * w - (0.022 if k < n - 1 else 0)
        c, d = z0 + 0.065, z1 - 0.064
        p.relief((b, -D + 0.004, d), (a - b, 0, 0), (0, 0, c - d), pillow(0.030, 0.30, 11 + k, 0.004), outside)
        for x in (a + 0.011, b - 0.011):
            for q in range(int((d - c) / 0.036) + 1):
                p.ball(x, y0 + 0.004, c + 0.012 + q * (d - c - 0.024) / int((d - c) / 0.036), 0.0085, brass(), sy=0.6)
        for z in (c + 0.011, d - 0.011):
            for q in range(1, int((b - a) / 0.036)):
                p.ball(a + 0.011 + q * (b - a - 0.022) / int((b - a) / 0.036), y0 + 0.004, z, 0.0085, brass(), sy=0.6)
    # and nails along the foot of its sides
    for s in (-1, 1):
        for q in range(int((2 * D - 0.10) / 0.036)):
            p.ball(s * (W - 0.004), -D + 0.06 + q * 0.036, 0.112, 0.0085, brass(), sx=0.6)
        p.rod([(s * (W - 0.004), -D + 0.10, 0.145), (s * (W - 0.004), D - 0.05, 0.145), (s * (W - 0.004), D - 0.05, za - 0.115), (s * (W - 0.004), -D + 0.10, za - 0.115)], 0.0055, pipe, smooth=False, closed=True)
    # ---- light
    yb, yw, zs = -D + 0.11, -D + 0.225, 0.292
    rp = dict(rep=seats) if seats > 1 else {}
    p.wall('front', (-W, D - 0.01), (W, D - 0.01), 0.0, za, (0, 1), cut=True, snug=3, out=0.05, deep=0.10)
    p.top('seat', -W + arm, yb, W - arm, D - 0.012, zs, out=0.05, deep=0.1)
    p.wall('back', (-W, yb), (W, yb), za - 0.02, back, (0, 1), cut=True, snug=3, out=0.12, deep=0.2)
    p.wall('back2', (-W + arm, yb), (W - arm, yb), zs, za - 0.02, (0, 1), out=0.10, deep=0.2)
    p.wall('rear', (W, -D), (-W, -D), 0.0, back, (0, -1), cut=True, snug=3, out=0.05, deep=0.3, weight=0.6)
    for s, mir in ((-1, False), (1, True)):
        e = (lambda a, b: (b, a)) if mir else (lambda a, b: (a, b))
        A, xi = (s * W, -D), s * (W - arm)
        p.wall('side', *e(A, (s * W, D - 0.01)), 0.0, za, (s, 0), cut=True, snug=3, mirror=mir, out=0.04, deep=0.3)
        p.wall('inside', *e((xi, D - 0.01), (xi, yb)), zs, za - 0.004, (-s, 0), mirror=mir, out=0.03, deep=0.12)
        front = yw if wings else yb
        p.top('arm' + str(mir), min(s * W, xi), front, max(s * W, xi), D - 0.01, za - 0.004, out=0.05, deep=0.2)
        if wings:
            p.wall('wing', *e(A, (s * W, yw)), za, back - 0.03, (s, 0), cut=True, snug=2, mirror=mir, out=0.04, deep=0.3)
            xw = s * (W - 0.065)
            p.wall('wingin', *e((xw, yw), (xw, yb)), za, back - 0.05, (-s, 0), mirror=mir, out=0.02, deep=0.1)
            p.wall('wingedge', *(((-W, yw), (xw, yw)) if s < 0 else ((xw, yw), (W, yw))), za, back - 0.04, (0, 1), mirror=mir, out=0.03, deep=0.1)
        else:
            p.wall('cheek', *e(A, (s * W, yb)), za, back - 0.015, (s, 0), cut=True, snug=2, mirror=mir, out=0.04, deep=0.3)
    p.top('crest', -W, -D, W, yb, back - 0.02, out=0.05, deep=0.2, weight=0.7)
    p.boxes = [(-W, -D, W, D)]


@piece('armchair', tex=2)
def armchair(p):
    """A wing chair in red velvet."""
    upholstered(p, 0.30, 0.30, 0.795, redvelvet(), kit.cloth('redpiping', (0.25, 0.04, 0.05), weave=0), mahogany('z'), 1, True, 0.468, 4)


@piece('sofa', tex=3)
def sofa(p):
    """The drawing room's three-seater, in green."""
    upholstered(p, 0.72, 0.30, 0.70, greenvelvet(), kit.cloth('greenpiping', (0.06, 0.17, 0.115), weave=0), mahogany('z'), 3, False, 0.468, 10)


@piece('stool', tex=1)
def stool(p):
    """A dressing stool: a buttoned cushion on four turned legs."""
    W, D, m, v = 0.18, 0.12, mahogany('z'), redvelvet()
    for x in (-W + 0.025, W - 0.025):
        for y in (-D + 0.025, D - 0.025):
            p.lathe(turned(0, 0.25, 0.027, 'leg'), m, x, y)
    p.box(-W, -D, 0.225, W, D, 0.275, mahogany(), 0.008)
    p.plate([(-W + 0.05, 0.226), (-W + 0.09, 0.205), (-0.02, 0.222), (0, 0.205), (0.02, 0.222), (W - 0.09, 0.205), (W - 0.05, 0.226)], mahogany(), D - 0.002, thick=0.012, bevel=0.002)
    fn, pts = tufts(4, 3, 0.014, 0.03, 0.14)
    p.box(-W + 0.004, -D + 0.004, 0.272, W - 0.004, D - 0.004, 0.316, v, 0.018, 3)
    p.relief((-W + 0.01, -D + 0.01, 0.306), (2 * W - 0.02, 0, 0), (0, 2 * D - 0.02, 0), fn, v, 72, 56)
    fringe = kit.cloth('fringe', (0.62, 0.46, 0.20), weave=0)
    for s in (-1, 1):
        p.rod([(-W, s * D, 0.278), (W, s * D, 0.278)], 0.006, fringe)
        p.rod([(s * W, -D, 0.278), (s * W, D, 0.278)], 0.006, fringe)
    for k, (a, b, n) in enumerate((((-W, D), (W, D), (0, 1)), ((W, -D), (-W, -D), (0, -1)))):
        p.wall('long', a, b, 0, 0.325, n, cut=True, two=True, thin=True, snug=2, out=0.05, deep=0.09)
    p.wall('short', (-W, -D), (-W, D), 0, 0.325, (-1, 0), cut=True, two=True, thin=True, snug=2, out=0.05, deep=0.09)
    p.wall('short', (W, D), (W, -D), 0, 0.325, (1, 0), cut=True, two=True, thin=True)
    p.top('top', -W, -D, W, D, 0.33, out=0.05, deep=0.2)
    p.boxes = [(-0.18, -0.12, 0.18, 0.12)]


@piece('pew', tex=3)
def pew(p):
    """A chapel pew: carved ends with a scrolled arm, a red cushion on the
    seat, a panelled back with a ledge of hymn books for the row behind."""
    W, D, o, oz = 0.75, 0.18, oak(rough=0.4), oak('z', rough=0.4)
    red = redvelvet()
    p.box(-W + 0.02, -D + 0.03, 0.262, W - 0.02, D - 0.01, 0.292, o, 0.008)
    for k in range(2):
        x0 = -W + 0.035 + k * (W - 0.035)
        p.box(x0 + 0.004, -D + 0.045, 0.285, x0 + W - 0.04, D - 0.014, 0.318, red, 0.016, 3)
    p.box(-W + 0.02, D - 0.04, 0.225, W - 0.02, D - 0.022, 0.265, o, 0.004)
    # back: rails and four panels each way
    yb = -D + 0.035
    p.box(-W + 0.02, -D + 0.008, 0.10, W - 0.02, yb - 0.004, 0.66, o, 0)
    for y0, y1 in ((yb - 0.006, yb + 0.008), (-D - 0.004, -D + 0.012)):
        for z0, z1 in ((0.10, 0.16), (0.33, 0.375), (0.61, 0.665)):
            p.box(-W + 0.02, y0, z0, W - 0.02, y1, z1, o, 0.004)
        for k in range(5):
            x = -W + 0.03 + k * (2 * W - 0.06) / 4
            p.box(x - 0.022, y0, 0.10, x + 0.022, y1, 0.66, oz, 0.004)
    p.box(-W + 0.01, -D - 0.013, 0.66, W - 0.01, yb + 0.018, 0.69, o, 0.010, 3)
    # book ledge behind, with hymnals and a kneeler
    p.box(-W + 0.03, -D - 0.040, 0.475, W - 0.03, -D, 0.488, o, 0.004)
    p.box(-W + 0.03, -D - 0.040, 0.488, W - 0.03, -D - 0.032, 0.505, o, 0.003)
    cols = [kit.cloth(f'hymnal{i}', c, rough=0.6, weave=0) for i, c in enumerate(((0.33, 0.07, 0.07), (0.10, 0.12, 0.20), (0.13, 0.20, 0.12), (0.17, 0.14, 0.12)))]
    page = kit.plain('pages', (0.70, 0.64, 0.48))
    for x, h, t in ((-0.62, 0.10, 0), (-0.50, 0.095, 1), (-0.25, 0.10, 2), (0.08, 0.098, 0), (0.20, 0.09, 3), (0.24, 0.10, 0), (0.56, 0.098, 1)):
        p.box(x, -D - 0.030, 0.488, x + 0.075, -D - 0.008, 0.488 + h, cols[t], 0.003, tip=('y', p.rng.uniform(-6, 6)))
        p.box(x + 0.004, -D - 0.027, 0.489, x + 0.078, -D - 0.011, 0.486 + h, page, 0.001)
    # ends
    prof = [(-D - 0.005, 0), (D + 0.005, 0), (D + 0.005, 0.05), (D - 0.012, 0.075), (D - 0.012, 0.36), (D + 0.012, 0.40), (D + 0.014, 0.445), (D - 0.01, 0.475), (D - 0.05, 0.475),
            (D - 0.075, 0.45), (D - 0.11, 0.455), (D - 0.16, 0.50), (-D + 0.10, 0.58), (-D + 0.085, 0.67), (-D + 0.07, 0.715), (-D + 0.035, 0.735), (-D, 0.72), (-D - 0.02, 0.68), (-D - 0.005, 0.62)]
    for s in (-1, 1):
        x = s * W
        p.plate(prof, oz, x + (0.016 if s > 0 else 0.016), facing='e', thick=0.034, bevel=0.006)
        for q in (-1, 1):
            xq = x + q * 0.018
            p.box(xq - 0.006, -D + 0.035, 0.10, xq + 0.006, D - 0.045, 0.40, o, 0.005)
            p.plate([(0.0 + 0.055 * math.sin(a) * (1 + 0.35 * math.cos(4 * a)), 0.25 + 0.075 * math.cos(a) * (1 + 0.35 * math.cos(4 * a))) for a in [2 * math.pi * k / 40 for k in range(40)]],
                    oz, xq + 0.010 if q > 0 else xq - 0.002, facing='e', thick=0.012, bevel=0.004)
    H = 0.74
    p.occlude = False               # (what a pew hides is floor and other pews: no wall worth marking)
    p.top('seat', -W, yb, W, D - 0.012, 0.312, out=0.04, deep=0.2)
    p.wall('lining', (-W, yb), (W, yb), 0.312, 0.69, (0, 1), rep=2, out=0.02, deep=0.1)
    p.wall('rear', (W, -D), (-W, -D), 0.09, 0.69, (0, -1), rep=2, out=0.08, deep=0.1)
    p.wall('end', (-W, -D - 0.02), (-W, D + 0.015), 0, H, (-1, 0), cut=True, two=True, thin=True, out=0.05, deep=0.06)
    p.wall('end', (W, D + 0.015), (W, -D - 0.02), 0, H, (1, 0), cut=True, two=True, thin=True, mirror=True)
    # from further off the back ends higher (less of it to fill: six stand in view of the chapel's door)
    def shorter(f, z=0.25):
        k = (0.69 - z) / (0.69 - 0.09)
        return dict(f, v=[(x, y, max(h, z)) for x, y, h in f['v']], uv=[(u, v * k) for u, v in f['uv']])
    p.far = (3.0, [shorter(f) if f['key'] == 'rear' else f for f in p.faces])
    p.wall('edge', (-W, D - 0.012), (W, D - 0.012), 0.22, 0.312, (0, 1), rep=2, out=0.02, deep=0.1)
    p.top('cap', -W, -D - 0.02, W, yb + 0.015, 0.69, out=0.03, deep=0.1)
    p.boxes = [(-W, -D, W, D)]
