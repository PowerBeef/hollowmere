# SPDX-License-Identifier: MIT
"""The hall and what stands about the house: the staircase and the wreck of
its upper flight, the gallery's railing, doors, lamps, things under sheets."""
import math

import numpy as np

import kit
from kit import Vector
from parts import *

# ------------------------------------------------------------ the staircase
# Nine steps rise along +y against the wall at -x; the open side is +x. From
# the half landing the upper flight carried on north into a well in the
# ceiling. It has fallen in.
W, N, RUN, RISE = 0.48, 9, 0.22, 0.12
L, TOP = N * RUN, N * RISE
LB = L + 0.35                                   # the back of the landing
PITCH = RISE / RUN
XB = W + 0.035                                  # the balustrade's line


def nos(y):
    """Height of the line through the nosings at y."""
    return RISE + y * PITCH


def carpet():
    """The stair runner: a red ground, a key border, lozenges up the middle."""
    h, w = 96, 64
    y, x = np.mgrid[:h, :w]
    e = np.minimum(x, w - 1 - x)
    im = np.zeros((h, w, 3))
    im[:] = (0.40, 0.07, 0.075)
    im[(e < 3)] = (0.14, 0.08, 0.10)
    im[(e >= 4) & (e < 6)] = (0.58, 0.42, 0.18)
    im[(e >= 8) & (e < 10) & (y % 8 < 5)] = (0.58, 0.42, 0.18)
    d = np.abs(x - 31.5) * 0.9 + np.abs(y % 32 - 15.5)
    im[d < 12] = (0.58, 0.42, 0.18)
    im[d < 9.5] = (0.12, 0.15, 0.24)
    im[d < 4] = (0.58, 0.42, 0.18)
    rng = np.random.default_rng(3)
    return im * (0.86 + 0.22 * rng.random((h, w, 1)))


def baluster_(p, x, y, z0, z1, mat, r=0.021):
    p.lathe([(a, z) for a, z in turned(z0, z1, r, 'baluster')], mat, x, y, 14)


def newel(p, x, y, z0, z1, m, drop=False):
    """A square newel, sunk panels on its faces, a moulded cap, a ball."""
    h = 0.05
    p.box(x - h, y - h, z0, x + h, y + h, z1, m, 0.007)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for a, b in ((z0 + 0.10, z0 + (z1 - z0) * 0.52), (z0 + (z1 - z0) * 0.60, z1 - 0.05)):
            cx, cy = x + sx * h, y + sy * h
            wx, wy = (0.0035, 0.030) if sx else (0.030, 0.0035)
            p.box(cx - wx, cy - wy, a, cx + wx, cy + wy, b, m, 0.003)
    p.box(x - h - 0.014, y - h - 0.014, z1, x + h + 0.014, y + h + 0.014, z1 + 0.018, m, 0.006)
    p.box(x - h - 0.004, y - h - 0.004, z1 + 0.016, x + h + 0.004, y + h + 0.004, z1 + 0.032, m, 0.006)
    p.lathe([(0.020, 0), (0.026, 0.010), (0.018, 0.018), (0.038, 0.045), (0.040, 0.060), (0.030, 0.082), (0.008, 0.094), (0, 0.095)], m, x, y, 22, base=z1 + 0.030)
    if drop:
        p.lathe([(0, 0), (0.012, 0.004), (0.030, 0.026), (0.022, 0.042), (0.034, 0.056)], m, x, y, 16, base=z0 - 0.055)


def splinter(p, y0, z0, y1, z1, hgt, x, mat, thick=0.03, up=True):
    """A board along y (its lower edge from (y0, z0) to (y1, z1)) that ends in splinters."""
    r = p.rng
    pts = [(y0, z0), (y1 - 0.05, z0 + (z1 - z0) * (y1 - 0.05 - y0) / (y1 - y0))]
    for k in range(5):
        t = (k + 0.5) / 5
        pts.append((y1 + r.uniform(-0.01, 0.055), z1 + hgt * t * 0.95 + r.uniform(-0.006, 0.006)))
        pts.append((y1 - r.uniform(0.03, 0.07), z1 + hgt * (t + 0.09)))
    pts += [(y0, z0 + hgt)]
    p.plate([(a, b) for a, b in pts], mat, x + thick / 2, facing='e', thick=thick, bevel=0.004)


def stairs(p):
    m, mz, my = mahogany(), mahogany('z'), mahogany('y')
    ok = oak()
    white = kit.paint('balusterpaint', (0.52, 0.48, 0.40), rough=0.45, chips=0.35, under=(0.28, 0.17, 0.10), stain=0.4)
    run = kit.picture('runner', carpet(), 0.95)
    b = brass()
    for k in range(N):
        y0, z0 = k * RUN, k * RISE
        p.box(-W, y0 + 0.012, z0, W, y0 + 0.03, z0 + RISE - 0.018, m, 0.002)
        p.box(-W, y0 - 0.014, z0 + RISE - 0.024, W, y0 + RUN + 0.014, z0 + RISE, ok, 0.008, 3)
        # the runner over the nosing, held in the angle by a rod
        p.relief((0.27, y0 + 0.012, z0 + RISE - 0.004), (-0.54, 0, 0), (0, 0, -RISE + 0.004), lambda u, v: 0.022 - 0.014 * np.minimum(1, v * 3), run, 4, 6, uv=True)
        p.relief((-0.27, y0 - 0.018, z0 + RISE + 0.004), (0.54, 0, 0), (0, RUN + 0.030, 0), lambda u, v: 0.0 * u, run, 4, 6, uv=True)
        p.rod([(-0.30, y0 - 0.004 + RUN, z0 + RISE + 0.012), (0.30, y0 - 0.004 + RUN, z0 + RISE + 0.012)], 0.0075, b, smooth=False)
        for s in (-1, 1):
            p.ball(s * 0.305, y0 - 0.004 + RUN, z0 + RISE + 0.012, 0.012, b)
    # closed string: a board along the nosings with a moulding on each edge
    xs = W + 0.03
    sb = lambda y: max(0.0, nos(y) - 0.17)
    p.plate([(-0.02, 0), (0.30, 0), (L, sb(L)), (L, nos(L) + 0.055), (-0.02, nos(-0.02) + 0.055)], my, xs + 0.030, facing='e', thick=0.045, bevel=0.006)
    for dz, r in ((0.055, 0.017), (0.018, 0.007), (-0.142, 0.012)):
        y0 = -0.02 if dz > 0 else max(0.05, (0.142 - RISE + 0.012) / PITCH)
        p.rod([(xs + 0.022, y0, nos(y0) + dz), (xs + 0.022, L, nos(L) + dz)], r, my, smooth=False)
    # carved brackets under each step's end
    for k in range(N):
        y, z = (k + 0.5) * RUN, nos((k + 0.5) * RUN) - 0.055
        p.rod([(xs + 0.034, y - 0.07, z - 0.045), (xs + 0.036, y - 0.02, z + 0.005), (xs + 0.036, y + 0.035, z + 0.012), (xs + 0.036, y + 0.05, z + 0.038), (xs + 0.034, y + 0.03, z + 0.045)], 0.009, my, taper=[0.6, 1.0, 1.1, 0.9, 0.7])
    # spandrel of framed panels, following the slope
    xp = W + 0.028
    p.plate([(0.30, 0), (L, 0), (L, sb(L) + 0.02), (0.33, sb(0.33) + 0.02)], mz, xp - 0.006, facing='e', thick=0.02, bevel=0.0)
    ys = [0.40, 0.70, 1.02, 1.34, 1.66, L - 0.01]
    p.box(xp - 0.012, 0.30, 0, xp + 0.012, L, 0.075, my, 0.005)
    for y in ys:
        p.box(xp - 0.012, y - 0.024, 0.05, xp + 0.010, y + 0.024, sb(y) + 0.015, mz, 0.004)
    for y0, y1 in zip(ys, ys[1:]):
        a, c = y0 + 0.050, y1 - 0.050
        if sb(a) - 0.05 > 0.13:
            p.plate([(a, 0.105), (c, 0.105), (c, sb(c) - 0.045), (a, sb(a) - 0.045)], mz, xp + 0.010, facing='e', thick=0.020, bevel=0.010)
    # under the landing: the cupboard's door
    p.box(xp - 0.03, L, 0, xp - 0.004, LB, TOP - 0.10, mz, 0)
    p.plate([(L + 0.03, 0.03), (LB - 0.03, 0.03), (LB - 0.03, TOP - 0.15), (L + 0.03, TOP - 0.15)], mz, xp + 0.012, facing='e', thick=0.020, bevel=0.005)
    for z0, z1 in ((0.08, 0.42), (0.50, TOP - 0.20)):
        p.plate([(L + 0.075, z0), (LB - 0.075, z0), (LB - 0.075, z1), (L + 0.075, z1)], mz, xp + 0.020, facing='e', thick=0.016, bevel=0.008)
    p.ball(xp + 0.032, L + 0.055, 0.47, 0.015, b)
    for z in (0.16, 0.78):
        p.box(xp + 0.006, LB - 0.040, z, xp + 0.018, LB - 0.022, z + 0.06, b, 0.002)
    # the half landing: joists closed by a fascia, boards, a square of carpet
    p.box(-W, L, TOP - 0.10, W + 0.02, LB, TOP - 0.022, m, 0)
    for k in range(3):
        p.box(-W, L + k * 0.35 / 3 + 0.001, TOP - 0.024, W + 0.035, L + (k + 1) * 0.35 / 3 - 0.001, TOP, ok, 0.004)
    p.box(xs - 0.01, L, TOP - 0.13, xs + 0.032, LB + 0.02, TOP + 0.004, my, 0.006)
    p.box(-W, LB - 0.01, TOP - 0.13, W + 0.05, LB + 0.02, TOP + 0.004, m, 0.006)
    for z in (TOP - 0.115, TOP - 0.012):
        p.rod([(xs + 0.034, L, z), (xs + 0.034, LB + 0.02, z)], 0.010, my, smooth=False)
        p.rod([(-W, LB + 0.022, z), (W + 0.05, LB + 0.022, z)], 0.010, m, smooth=False)
    p.relief((-0.27, LB - 0.39, TOP + 0.003), (0.54, 0, 0), (0, 0.36, 0), lambda u, v: 0.0 * u, run, 4, 6, uv=True)
    # its back, panelled
    p.box(-W, LB - 0.02, 0, W + 0.04, LB, TOP - 0.12, mz, 0)
    for x0, x1 in ((-W + 0.01, -0.155), (-0.145, 0.165), (0.175, W + 0.03)):
        p.panel(x0, 0.02, x1, 0.46, LB + 0.012, mz, rail=0.045)
        p.panel(x0, 0.47, x1, TOP - 0.135, LB + 0.012, mz, rail=0.045)
    # balusters, two to a step, the handrail, the newels
    p.group = 'rail'
    for k in range(2 * N):
        y = (k + 0.5) * RUN / 2
        baluster_(p, XB, y, nos(y) + 0.055, nos(y) + 0.56, white)
    p.rod([(XB, -0.05, nos(-0.05) + 0.585), (XB, L + 0.05, nos(L + 0.05) + 0.585)], 0.030, my, smooth=False)
    p.rod([(XB, -0.05, nos(-0.05) + 0.562), (XB, L + 0.05, nos(L + 0.05) + 0.562)], 0.022, my, smooth=False)
    zr = TOP + 0.60
    for y in (L + 0.115, L + 0.195):
        baluster_(p, XB, y, TOP, zr - 0.02, white)
    p.rod([(XB, L + 0.03, zr), (XB, LB - 0.05, zr)], 0.030, my, smooth=False)
    p.group = 'post'
    newel(p, XB, -0.05, 0.0, 0.88, mz)
    p.group = 'post2'
    newel(p, XB, L + 0.03, TOP - 0.16, TOP + 0.72, mz, drop=True)
    newel(p, XB, LB - 0.05, TOP - 0.16, TOP + 0.72, mz, drop=True)
    # what is left of the upper flight: two stubs of string, a riser torn
    # across, a baluster, the first foot of rail
    p.group = 'stub'
    up = lambda y: TOP + RISE + (y - LB) * PITCH
    splinter(p, LB - 0.02, up(LB) - 0.17, LB + 0.19, up(LB + 0.21) - 0.17, 0.22, XB, my, 0.045)
    splinter(p, LB - 0.02, up(LB) - 0.17, LB + 0.12, up(LB + 0.14) - 0.17, 0.22, -W + 0.03, my, 0.045)
    p.rod([(XB, LB - 0.05, zr + 0.055), (XB, LB + 0.09, up(LB + 0.09) + 0.575), (XB, LB + 0.155, up(LB + 0.155) + 0.58)], 0.028, my, taper=[1, 1, 0.45], smooth=False)
    baluster_(p, XB, LB + 0.06, up(LB + 0.06) + 0.05, up(LB + 0.06) + 0.56, white)
    p.group = 'torn'
    r = p.rng
    pts = [(-W + 0.02, TOP), (W + 0.02, TOP)]
    x = W + 0.02
    while x > -W + 0.04:
        pts.append((x, TOP + (0.115 if x > 0.18 or x < -0.33 else r.uniform(0.02, 0.10))))
        x -= r.uniform(0.03, 0.06)
    pts.append((-W + 0.02, TOP + 0.11))
    p.plate(pts, m, LB + 0.03, thick=0.02, bevel=0.002)
    p.box(0.12, LB + 0.01, TOP + 0.10, W + 0.02, LB + 0.13, TOP + 0.122, ok, 0.006)


@piece('stairs_grand', tex=5)
def stairs_grand(p):
    stairs(p)
    solid = dict(hide=['rail', 'post', 'post2', 'stub', 'torn'])
    for k in range(N):
        y0, y1, z0, z1 = k * RUN, (k + 1) * RUN, k * RISE, (k + 1) * RISE
        p.wall('riser', (W, y0), (-W, y0), z0, z1, (0, -1), px=(64, 8), out=0.03, deep=0.06, **solid)
        p.top('tread', -W, y0, W, y1, z1, px=(64, 14), out=0.02, deep=0.08, **solid)
    steps, p.faces = p.faces, []
    # the open side: string and spandrel in three lengths, the cupboard, the back
    xf = W + 0.062
    side = dict(out=0.03, deep=0.10, **solid)
    cut = [0.0, 0.66, 1.32, L]
    for i, (a, b_) in enumerate(zip(cut, cut[1:])):
        p.wall(f'side{i}', (xf, b_), (xf, a), 0.0, (nos(b_) + 0.066, nos(a) + 0.066), (1, 0), **side)
    p.wall('cupboard', (xf, LB + 0.02), (xf, L), 0, TOP + 0.004, (1, 0), px=(26, 64), **side)
    p.wall('back', (-W, LB + 0.022), (xf, LB + 0.022), 0, TOP + 0.004, (0, 1), **side)
    p.top('landing', -W, L, xf, LB + 0.022, TOP + 0.002, out=0.02, deep=0.06, weight=0.7, **solid)
    # the balustrade: one picture of three steps' length, three times
    for i, (a, b_) in enumerate(zip(cut, cut[1:])):
        p.wall('rail', (XB, b_), (XB, a), (nos(b_) + 0.045, nos(a) + 0.045), (nos(b_) + 0.62, nos(a) + 0.62), (1, 0), cut=True, two=True, thin=True, show=['rail'],
               out=0.06, deep=0.12, px=(64, 52))
    q = 0.03
    P = [(XB - q, L, nos(L) + 0.612), (XB + q, L, nos(L) + 0.612), (XB + q, 0, nos(0) + 0.612), (XB - q, 0, nos(0) + 0.612)]
    p.poly('railtop', P, (0, -RISE, RUN), up=(0, 1, 0), show=['rail'], out=0.02, deep=0.05, px=(4, 60))
    zr = TOP + 0.63
    p.wall('rail2', (XB, LB - 0.06), (XB, L + 0.04), TOP, zr, (1, 0), cut=True, two=True, thin=True, show=['rail'], out=0.06, deep=0.12)
    # newels
    h = 0.052
    def post(y, z0, key):
        z1 = z0 + 0.88
        for a, b_, n in (((XB + h, y + h), (XB + h, y - h), (1, 0)), ((XB - h, y - h), (XB - h, y + h), (-1, 0)), ((XB - h, y + h), (XB + h, y + h), (0, 1)), ((XB + h, y - h), (XB - h, y - h), (0, -1))):
            p.wall('post', a, b_, z0, z1, n, show=['post'], out=0.03, deep=0.05, px=(10, 64), lod=99)
        k = 0.068
        p.wall('ball', (XB, y + k), (XB, y - k), z1, z1 + 0.125, (1, 0), cut=True, two=True, thin=True, show=['post'], out=0.1, deep=0.2, px=(14, 14))
        p.wall('ball', (XB - k, y), (XB + k, y), z1, z1 + 0.125, (0, 1), cut=True, two=True, thin=True)
    post(-0.05, 0.0, 'foot')
    post(L + 0.03, TOP - 0.16, 'top')
    post(LB - 0.05, TOP - 0.16, 'top')
    # the stubs
    p.wall('stub', (XB, LB + 0.27), (XB, LB - 0.02), TOP - 0.06, TOP + 0.86, (1, 0), cut=True, two=True, show=['stub'], out=0.06, deep=0.12, px=(18, 56))
    p.wall('torn', (-W, LB + 0.03), (xf - 0.02, LB + 0.03), TOP, TOP + 0.13, (0, 1), cut=True, two=True, show=['torn'], out=0.12, deep=0.05, px=(64, 10))
    near = p.faces
    p.faces = []
    p.poly('flight', [(-W, L, TOP), (W, L, TOP), (W, 0.0, RISE * 0.4), (-W, 0.0, RISE * 0.4)], (0, -(TOP - RISE * 0.4), L), up=(0, 1, 0), out=0.12, deep=0.25, px=(64, 64), **solid)
    # from further off a newel is two see-through faces, its ball with it
    for y, z0 in ((-0.05, 0.0), (L + 0.03, TOP - 0.16), (LB - 0.05, TOP - 0.16)):
        k = 0.068
        p.wall('newel', (XB, y + k), (XB, y - k), z0, z0 + 1.005, (1, 0), cut=True, two=True, thin=True, show=['post'], out=0.1, deep=0.2, px=(10, 56))
        p.wall('newel', (XB - k, y), (XB + k, y), z0, z0 + 1.005, (0, 1), cut=True, two=True, thin=True)
    p.far = (2.25, p.faces + [f for f in near if f['key'] not in ('railtop', 'post', 'ball')])
    p.faces = steps + near
    p.boxes = [(-W - 0.05, 0, W + 0.08, LB), (-0.45, LB, W + 0.08, LB + 0.5)]


# where the wreck's origin is: off the staircase's, towards the foot and the
# open side (place it at the staircase's origin + WRECK, turned like it)
WRECK = (77 / 256, -38 / 256)


@piece('stairs_wreck', tex=3)
def stairs_wreck(p):
    """The upper flight where it lies: strings, treads and balusters heaped
    behind the landing; above, the well it climbed into, its trimmer torn."""
    dx, dy = -WRECK[0], -WRECK[1]
    m, my, mz, ok = mahogany(rough=0.6), mahogany('y', rough=0.6), mahogany('z', rough=0.6), oak()
    white = kit.paint('balusterpaint', (0.52, 0.48, 0.40), rough=0.45, chips=0.35, under=(0.28, 0.17, 0.10), stain=0.4)
    pl = kit.stone('plaster', (0.46, 0.43, 0.37), rough=1.0, bump=0.3)
    r = p.rng
    X = lambda x: x + dx
    Y = lambda y: y + dy
    y0 = LB + 0.03
    p.group = 'heap'
    # two lengths of string leaning on the landing, treads slid down them
    for x, a, len_ in ((-0.33, 24, 0.70), (0.20, 31, 0.78), (0.44, 18, 0.55)):
        o = p.box(X(x) - 0.022, Y(y0 + 0.20) - 0.055, 0.0, X(x) + 0.022, Y(y0 + 0.20) + 0.055, len_, my, 0.005, tip=('x', -a))
        o.location.z = len_ / 2 * math.cos(math.radians(a)) + 0.01
    for k in range(9):
        w = r.uniform(0.35, 0.72)
        x, y, z = r.uniform(-0.18, 0.22), y0 + r.uniform(0.10, 0.36), 0.03 + k * 0.032
        o = p.box(X(x) - w / 2, Y(y) - 0.10, z, X(x) + w / 2, Y(y) + 0.10, z + 0.024, ok if k % 3 else m, 0.004, turn=r.uniform(-28, 28), tip=('x', r.uniform(-22, 10)))
    for k in range(9):
        x, y, z = r.uniform(-0.40, 0.45), y0 + r.uniform(0.06, 0.40), r.uniform(0.05, 0.30)
        o = p.lathe(turned(-0.22, 0.22, 0.020, 'baluster'), white, 0, 0, 12)
        o.matrix_world = kit.Matrix.Translation(kit.B((X(x), Y(y), z))) @ kit.Matrix.Rotation(r.uniform(0, 6.28), 4, 'Z') @ kit.Matrix.Rotation(r.uniform(0.9, 1.7), 4, 'X')
    p.rod([(X(-0.45), Y(y0 + 0.38), 0.03), (X(0.10), Y(y0 + 0.30), 0.22), (X(0.52), Y(y0 + 0.16), 0.40)], 0.028, m, smooth=False)
    for k in range(26):
        p.ball(X(r.uniform(-0.45, 0.52)), Y(y0 + r.uniform(0.05, 0.46)), 0.01, r.uniform(0.012, 0.045), pl, sz=0.7, n=8)
    # the well: a framed opening in the ceiling, black beyond, laths hanging
    p.group = 'well'
    a, b_, x0, x1 = LB + 0.10, LB + 1.62, -W, W + 0.08
    dark = kit.plain('beyond', (0.012, 0.012, 0.018), dirt=0)
    zc = 1.985
    p.box(X(x0) - 0.05, Y(a) - 0.05, zc + 0.20, X(x1) + 0.05, Y(b_) + 0.05, zc + 0.22, dark, 0)
    for q0, q1, s0, s1 in ((x0 - 0.07, x0, a - 0.07, b_ + 0.07), (x1, x1 + 0.07, a - 0.07, b_ + 0.07), (x0, x1, a - 0.07, a), (x0, x1, b_, b_ + 0.07)):
        p.box(X(q0), Y(s0), zc - 0.012, X(q1), Y(s1), zc + 0.14, m if q1 - q0 > 0.1 else my, 0.008)
    for k in range(7):                                      # joist ends and torn boards round the edge
        x = r.uniform(x0 + 0.05, x1 - 0.05)
        ln = r.uniform(0.08, 0.30)
        near_ = k % 2
        yy = a if near_ else b_ - ln
        p.box(X(x) - 0.04, Y(yy), zc + 0.03, X(x) + 0.04, Y(yy + ln), zc + 0.06, ok, 0.004, turn=r.uniform(-9, 9))
    for k in range(9):
        x = x0 + 0.06 + k * 0.115
        p.rod([(X(x), Y(b_ - 0.02), zc + 0.08), (X(x + r.uniform(-0.04, 0.04)), Y(b_ - r.uniform(0.15, 0.45)), zc + r.uniform(0.02, 0.10))], 0.008, pine(), smooth=False)
    # the top end of the strings still hangs from it
    p.group = 'hang'
    for x in (XB,):
        pts = [(Y(b_), 1.99), (Y(b_), 1.70), (Y(b_ - 0.10), 1.655), (Y(b_ - 0.20), 1.63), (Y(b_ - 0.26), 1.57), (Y(b_ - 0.235), 1.655), (Y(b_ - 0.33), 1.60), (Y(b_ - 0.27), 1.70), (Y(b_ - 0.31), 1.72), (Y(b_ - 0.14), 1.87), (Y(b_ - 0.03), 1.94), (Y(b_ - 0.03), 1.99)]
        p.plate(pts, my, X(x) + 0.02, facing='e', thick=0.045, bevel=0.005)
    k = dict(cut=True, two=True, show=['heap'])
    p.wall('h1', (X(-0.50), Y(LB + 0.27)), (X(0.56), Y(LB + 0.27)), 0, 0.72, (0, 1), out=0.30, deep=0.60, heap=True, **k)
    p.wall('h2', (X(0.30), Y(LB + 0.52)), (X(0.30), Y(LB)), 0, 0.72, (1, 0), out=0.35, deep=0.70, heap=True, **k)
    P = [(X(x0 - 0.07), Y(a - 0.07)), (X(x1 + 0.07), Y(a - 0.07)), (X(x1 + 0.07), Y(b_ + 0.07)), (X(x0 - 0.07), Y(b_ + 0.07))]
    p.flat('well', P, zc - 0.012, up=False, show=['well'], out=0.03, deep=0.4, px=(48, 64))
    p.wall('hang', (X(XB), Y(b_)), (X(XB), Y(b_ - 0.35)), 1.55, 1.99, (1, 0), cut=True, two=True, show=['hang'], out=0.05, deep=0.1)
    p.wall('hang', (X(-W + 0.03), Y(b_)), (X(-W + 0.03), Y(b_ - 0.35)), 1.55, 1.99, (1, 0), cut=True, two=True)
    p.ceiling, p.solid = True, False
    p.boxes = []


@piece('railing', tex=1)
def railing(p):
    """One tile of the gallery's balustrade over the stairwell."""
    m, white = mahogany(), kit.paint('balusterpaint', (0.52, 0.48, 0.40), rough=0.45, chips=0.35, under=(0.28, 0.17, 0.10), stain=0.4)
    for k in range(8):
        p.lathe(turned(0.055, 0.58, 0.026, 'baluster'), white, -0.4375 + k * 0.125, 0, 16)
    p.box(-0.52, -0.035, 0, 0.52, 0.035, 0.03, m, 0.004)
    p.box(-0.52, -0.024, 0.03, 0.52, 0.024, 0.06, m, 0.006)
    p.rod([(-0.52, 0, 0.625), (0.52, 0, 0.625)], 0.032, m, smooth=False)
    p.box(-0.52, -0.022, 0.575, 0.52, 0.022, 0.612, m, 0.006)
    p.wall('rail', (-0.5, 0), (0.5, 0), 0, 0.655, (0, 1), cut=True, two=True, thin=True, out=0.05, deep=0.10, px=(64, 52))
    p.top('hand', -0.5, -0.032, 0.5, 0.032, 0.648, out=0.02, deep=0.05, px=(64, 6), lod=6)
    p.boxes = [(-0.5, -0.04, 0.5, 0.04)]


# ------------------------------------------------------------ doors
def leaf_(p, w, h, build):
    """A door's leaf, seen from the front: its hinges at x = 0, u = 0."""
    p.picture = True
    build(p, w, h)
    p.wall('front', (0, 0.02), (w, 0.02), 0, h, (0, 1), out=0.08, deep=0.12, px=(64, 64), sharp=0.7)


def furniture_(p, w, z, y, b, hz):
    """Knob, rose and keyhole near the free edge; hinges on the other."""
    x = w - 0.052
    p.box(x - 0.021, y, z - 0.085, x + 0.021, y + 0.006, z + 0.055, b, 0.006, 3)
    p.lathe([(0.012, 0), (0.010, 0.02), (0.024, 0.032), (0.028, 0.045), (0.020, 0.058), (0, 0.062)], b, x, z, 18, axis='y', base=y + 0.004)
    p.box(x - 0.005, y + 0.004, z - 0.066, x + 0.005, y + 0.0075, z - 0.040, kit.plain('gap', (0.03, 0.02, 0.02), dirt=0), 0)
    for q in hz:
        p.lathe([(0.013, 0), (0.013, 0.095), (0.007, 0.105), (0, 0.108)], b, 0.010, y - 0.004, 12, base=q)
        p.box(0.004, y - 0.004, q + 0.008, 0.032, y + 0.004, q + 0.090, b, 0.002)


@piece('leaf_panel', tex=1)
def leaf_panel(p):
    """The house's doors: six fielded panels in mahogany, brass furniture."""
    def build(p, w, h):
        m, mz, b = mahogany(), mahogany('z'), brass()
        p.box(0, -0.02, 0, w, 0.006, h, mz, 0)
        s = 0.072
        for x0, x1 in ((0, s), (w / 2 - s * 0.42, w / 2 + s * 0.42), (w - s, w)):
            p.box(x0, -0.02, 0, x1, 0.022, h, mz, 0.004)
        zs = [(0, 0.15), (0.62, 0.73), (1.10, 1.17), (h - 0.085, h)]
        for a, c in zs:
            p.box(0.002, -0.02, a, w - 0.002, 0.0205, c, m, 0.004)
        for (_, z0), (z1, _) in zip(zs, zs[1:]):
            for x0, x1 in ((s, w / 2 - s * 0.42), (w / 2 + s * 0.42, w - s)):
                g = 0.022
                p.box(x0 + g, -0.01, z0 + g, x1 - g, 0.020, z1 - g, mz, 0.012, 1)
                for (a, c, q, r) in ((x0, x1, z0, z0), (x0, x1, z1, z1)):
                    p.rod([(a, 0.014, q), (c, 0.014, r)], 0.0075, m, smooth=False)
                for a in (x0, x1):
                    p.rod([(a, 0.014, z0), (a, 0.014, z1)], 0.0075, mz, smooth=False)
        furniture_(p, w, 0.68, 0.022, b, (0.12, 1.16))
    leaf_(p, 38 / 64, 45 / 32, build)


@piece('leaf_double', tex=1)
def leaf_double(p):
    """Half of a pair: glazing bars above, a panel and a kicking plate below."""
    def build(p, w, h):
        m, mz, b = mahogany(), mahogany('z'), brass()
        s = 0.058
        gl = kit.plain('nightglass', (0.085, 0.11, 0.17), 0.08, 1.0, dirt=0.2)
        p.box(0, -0.02, 0, w, 0.004, 0.70, mz, 0)
        p.box(s, -0.004, 0.70, w - s, 0.002, h - 0.06, gl, 0)
        for x0, x1 in ((0, s), (w - s, w)):
            p.box(x0, -0.02, 0, x1, 0.022, h, mz, 0.004)
        for a, c in ((0, 0.16), (0.62, 0.73), (h - 0.075, h)):
            p.box(0.002, -0.02, a, w - 0.002, 0.0205, c, m, 0.004)
        x0, x1 = s, w - s
        cx = (x0 + x1) / 2
        p.box(cx - 0.009, 0, 0.73, cx + 0.009, 0.016, h - 0.075, mz, 0.004)
        for z in (0.95, 1.175):
            p.box(x0, 0, z - 0.009, x1, 0.016, z + 0.009, m, 0.004)
        p.rod([(x0, 0.006, 1.255), ((x0 + cx) / 2, 0.010, 1.36), (cx, 0.010, 1.40)], 0.010, m)
        p.rod([(x1, 0.006, 1.255), ((x1 + cx) / 2, 0.010, 1.36), (cx, 0.010, 1.40)], 0.010, m)
        g = 0.022
        p.box(x0 + g, -0.01, 0.16 + g, x1 - g, 0.020, 0.62 - g, mz, 0.012, 1)
        for z in (0.16, 0.62):
            p.rod([(x0, 0.014, z), (x1, 0.014, z)], 0.0075, m, smooth=False)
        for x in (x0, x1):
            p.rod([(x, 0.014, 0.16), (x, 0.014, 0.62)], 0.0075, mz, smooth=False)
        p.box(0.02, 0.018, 0.018, w - 0.02, 0.025, 0.125, oldbrass(), 0.003)
        x = w - 0.030
        p.box(x - 0.016, 0.02, 0.60, x + 0.016, 0.028, 0.80, b, 0.005)
        p.rod([(x, 0.03, 0.645), (x, 0.062, 0.665), (x, 0.062, 0.735), (x, 0.03, 0.755)], 0.010, b)
        for q in (0.12, 1.26):
            p.lathe([(0.012, 0), (0.012, 0.095), (0.006, 0.105), (0, 0.108)], b, 0.009, 0.018, 12, base=q)
            p.box(0.004, 0.018, q + 0.008, 0.028, 0.026, q + 0.090, b, 0.002)
    leaf_(p, 28 / 64, 48 / 32, build)


@piece('leaf_cellar', tex=1)
def leaf_cellar(p):
    """Boards on ledges: long strap hinges, a rim lock, a ring to pull."""
    def build(p, w, h):
        o, oz, ir = oak(rough=0.75), kit.wood('cellaroak', (0.33, 0.22, 0.13), 'z', rough=0.8, wear=0.35, contrast=1.2), kit.iron('strap', (0.13, 0.13, 0.14), rust=0.45)
        n = 5
        for k in range(n):
            p.box(k * w / n + 0.0025, -0.02, 0, (k + 1) * w / n - 0.0025, 0.012 + p.rng.uniform(-0.002, 0.002), h - p.rng.uniform(0, 0.006), oz, 0.005)
        p.box(0, -0.02, 0, w, -0.004, h, kit.plain('gap', (0.03, 0.02, 0.02), dirt=0), 0)
        for z in (0.18, 1.12):
            L_ = w * 0.80
            p.plate([(0, z), (L_ - 0.10, z + 0.012), (L_ - 0.04, z - 0.012), (L_, z + 0.035), (L_ - 0.04, z + 0.082), (L_ - 0.10, z + 0.058), (0, z + 0.07)], ir, 0.022, thick=0.012, bevel=0.003)
            for k in range(5):
                p.ball(0.05 + k * 0.085, 0.022, z + 0.035, 0.011, ir, sy=0.6)
            p.lathe([(0.017, 0), (0.017, 0.10), (0, 0.104)], ir, 0.012, 0.016, 12, base=z - 0.015)
        for z in (0.55, 0.62):
            for k in range(n):
                p.ball((k + 0.5) * w / n, 0.013, z, 0.008, ir, sy=0.6)
        x = w - 0.085
        p.box(x - 0.055, 0.01, 0.62, x + 0.060, 0.038, 0.78, ir, 0.006)
        p.lathe([(0.020, 0), (0.016, 0.008), (0, 0.010)], ir, x, 0.74, 16, axis='y', base=0.038)
        p.rod([(x + 0.034 * math.sin(a), 0.048, 0.700 - 0.034 * math.cos(a) + 0.006) for a in [2 * math.pi * k / 16 for k in range(16)]], 0.0075, ir, closed=True)
        p.box(x - 0.030, 0.036, 0.63, x - 0.020, 0.0395, 0.655, kit.plain('gap', (0.03, 0.02, 0.02), dirt=0), 0)
    leaf_(p, 38 / 64, 45 / 32, build)


# ------------------------------------------------------------ standing things
@piece('rug', tex=1)
def rug(p):
    """A Turkey rug worn thin in the middle, a fringe at each end."""
    h, w = 240, 360
    y, x = np.mgrid[:h, :w].astype(float)
    ex, ey = np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)
    e = np.minimum(ex, ey)
    red, blue, cream, gold, dark = (0.42, 0.085, 0.08), (0.11, 0.15, 0.25), (0.62, 0.55, 0.42), (0.55, 0.38, 0.17), (0.16, 0.07, 0.08)
    im = np.zeros((h, w, 3))
    im[:] = red
    along = np.where(ex < ey, y, x)
    im[e < 46] = blue
    im[(e >= 10) & (e < 14)] = gold
    im[(e >= 42) & (e < 46)] = gold
    im[e < 10] = dark
    ph = (along + 14) % 28 - 14
    d = np.abs(ph) + np.abs(e - 28)
    im[(e >= 14) & (e < 42) & (d < 11)] = cream
    im[(e >= 14) & (e < 42) & (d < 7)] = red
    im[(e >= 14) & (e < 42) & (d < 3)] = gold
    cx, cy = w / 2 - 0.5, h / 2 - 0.5
    m = np.abs(x - cx) / 112 + np.abs(y - cy) / 66
    st = (np.floor(np.abs(x - cx) / 7) % 2) * 0.03
    im[m + st < 0.98] = gold
    im[m + st < 0.92] = blue
    im[m + st < 0.62] = cream
    im[m + st < 0.56] = red
    im[m + st < 0.26] = gold
    im[m + st < 0.18] = dark
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = np.abs(x - cx - sx * 104) + np.abs(y - cy - sy * 50)
            im[(q < 15) & (e >= 46)] = cream
            im[(q < 10) & (e >= 46)] = blue
            im[(q < 4) & (e >= 46)] = gold
    rng = np.random.default_rng(7)
    from scipy import ndimage
    worn = ndimage.gaussian_filter(rng.random((h, w)), 16)
    worn = np.clip((worn - np.quantile(worn, 0.72)) / np.ptp(worn) * 4, 0, 0.45)[..., None]
    im = im * (1 - worn) + np.array((0.40, 0.33, 0.25)) * worn
    im *= 0.88 + 0.18 * rng.random((h, w, 1))
    p.relief((-0.655, -0.445, 0.006), (1.31, 0, 0), (0, 0.89, 0), lambda u, v: 0.004 * np.sin(9 * u + 5 * v) * 0.4, kit.picture('turkey', im, 1.0), 40, 30, uv=True)
    fr = kit.cloth('rugfringe', (0.60, 0.53, 0.40))
    for s in (-1, 1):
        for k in range(44):
            yy = -0.44 + k * 0.88 / 43
            p.rod([(s * 0.65, yy, 0.006), (s * 0.70, yy + p.rng.uniform(-0.008, 0.008), 0.003)], 0.0045, fr, smooth=False)
    p.top('rug', -0.7, -0.45, 0.7, 0.45, 0.006, out=0.05, deep=0.03, px=(64, 64))
    p.half = True
    p.solid = False
    p.boxes = []


def pleated(p, r0, r1, z0, z1, mat, n=36, depth=0.006, cx=0, cy=0):
    V, F = [], []
    M = n * 4
    for r, z in ((r0, z0), (r0 * 0.6 + r1 * 0.4 - 0.006, z0 * 0.6 + z1 * 0.4), (r1, z1)):
        for k in range(M):
            a = 2 * math.pi * k / M
            q = r + depth * math.cos(n * a)
            V.append((cx + q * math.cos(a), cy + q * math.sin(a), z))
    for i in range(2):
        F += [(i * M + k, i * M + (k + 1) % M, (i + 1) * M + (k + 1) % M, (i + 1) * M + k) for k in range(M)]
    return p.mesh(V, F, mat, smooth=60)


@piece('lamp_standard', tex=1)
def lamp_standard(p):
    """A standard lamp: a weighted brass foot, a fluted stem, a pleated silk
    shade with a bobbled fringe and a pull chain."""
    b, silk = brass(), kit.cloth('lampsilk', (0.66, 0.50, 0.27), sheen=0.3, weave=0.05, stain=0.3)
    p.lathe([(0.14, 0), (0.145, 0.012), (0.13, 0.024), (0.10, 0.030), (0.085, 0.045), (0.045, 0.055), (0.030, 0.075), (0.026, 0.10), (0.016, 0.12), (0.016, 0.48), (0.026, 0.49), (0.030, 0.51), (0.026, 0.53),
             (0.015, 0.545), (0.015, 0.92), (0.026, 0.935), (0.018, 0.95), (0.014, 1.0)], b, n=28)
    p.group = 'shade'
    pleated(p, 0.195, 0.105, 0.985, 1.20, silk)
    dk = kit.cloth('shadetrim', (0.40, 0.14, 0.12))
    for r, z in ((0.199, 0.985), (0.109, 1.20)):
        p.rod([(r * math.cos(a), r * math.sin(a), z) for a in [k * math.pi / 16 for k in range(32)]], 0.008, dk, closed=True)
    for k in range(40):
        a = 2 * math.pi * k / 40
        p.rod([(0.197 * math.cos(a), 0.197 * math.sin(a), 0.98), (0.198 * math.cos(a), 0.198 * math.sin(a), 0.945)], 0.004, silk, smooth=False)
        p.ball(0.198 * math.cos(a), 0.198 * math.sin(a), 0.94, 0.0085, dk, n=8)
    p.group = None
    p.rod([(0.07, 0.02, 0.98), (0.07, 0.02, 0.86)], 0.003, b, smooth=False)
    p.ball(0.07, 0.02, 0.85, 0.010, b)
    p.wall('stem', (-0.15, 0), (0.15, 0), 0, 1.0, (0, 1), cut=True, two=True, thin=True, hide=['shade'], out=0.2, deep=0.4, px=(18, 64), rim=0.30)
    p.wall('stem', (0, 0.15), (0, -0.15), 0, 1.0, (1, 0), cut=True, two=True, thin=True)
    p.ring('shade', [(0.208, 0.93), (0.112, 1.205)], 8, math.pi / 8, show=['shade'], out=0.05, deep=0.1, px=(24, 40))
    p.boxes = [(-0.1, -0.1, 0.1, 0.1)]


@piece('candlestand', tex=1)
def candlestand(p):
    """A church's pricket stand: three lion feet, a knopped stem, a crown of
    a drip pan (its candles are a sprite)."""
    b = brass()
    p.lathe([(0.030, 0.07), (0.045, 0.085), (0.028, 0.11), (0.015, 0.13), (0.015, 0.30), (0.026, 0.315), (0.015, 0.33), (0.015, 0.48), (0.028, 0.50), (0.040, 0.53), (0.028, 0.56), (0.015, 0.58), (0.015, 0.78),
             (0.026, 0.795), (0.015, 0.81), (0.013, 0.92), (0.030, 0.94), (0.060, 0.955), (0.100, 0.975), (0.108, 1.0), (0.104, 1.012), (0.09, 1.0), (0, 0.998)], b, n=28)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * (k + 0.5) / 3
        c, s = math.cos(a), math.sin(a)
        p.rod([(0.02 * c, 0.02 * s, 0.10), (0.07 * c, 0.07 * s, 0.10), (0.11 * c, 0.11 * s, 0.045), (0.135 * c, 0.135 * s, 0.022), (0.155 * c, 0.155 * s, 0.018)], 0.017, b, taper=[1.0, 1.0, 0.8, 0.8, 1.4])
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.lathe([(0.008, 0), (0.010, 0.012), (0.002, 0.030), (0, 0.031)], b, 0.104 * math.cos(a), 0.104 * math.sin(a), 8, base=1.004)
    p.wall('stand', (-0.16, 0), (0.16, 0), 0, 1.03, (0, 1), cut=True, two=True, thin=True, out=0.2, deep=0.4, px=(24, 64), rim=0.30)
    p.wall('stand2', (0, 0.16), (0, -0.16), 0, 1.03, (1, 0), cut=True, two=True, thin=True, out=0.2, deep=0.4, px=(24, 64), rim=0.30)
    p.top('pan', -0.08, -0.08, 0.08, 0.08, 1.0275, out=0.05, deep=0.1, px=(12, 12), lod=5)       # (where the candles stand)
    p.boxes = [(-0.08, -0.08, 0.08, 0.08)]


@piece('coatstand', tex=2)
def coatstand(p):
    """A bentwood coat stand with somebody's overcoat, scarf and hat still on
    it: from across the hall it is a man standing there."""
    mz = kit.wood('bentwood', (0.38, 0.20, 0.11), 'z', rough=0.3)
    wool_ = kit.cloth('overcoat', (0.20, 0.19, 0.205), weave=0.4, stain=0.2, stains=(0.09, 0.08, 0.08))
    lapel = kit.cloth('lapel', (0.10, 0.095, 0.11), weave=0.2)
    p.group = 'stand'
    p.lathe([(0.020, 0), (0.024, 0.03), (0.019, 0.05), (0.019, 1.18), (0.028, 1.20), (0.020, 1.22), (0.026, 1.26), (0, 1.29)], mz, n=16)
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        c, s = math.cos(a), math.sin(a)
        p.rod([(0.018 * c, 0.018 * s, 0.32), (0.09 * c, 0.09 * s, 0.22), (0.16 * c, 0.16 * s, 0.05), (0.20 * c, 0.20 * s, 0.014)], 0.015, mz)
        p.rod([(0.018 * c, 0.018 * s, 1.05), (0.09 * c, 0.09 * s, 1.07), (0.14 * c, 0.14 * s, 1.15), (0.12 * c, 0.12 * s, 1.21), (0.14 * c, 0.14 * s, 1.235)], 0.011, mz)
        p.ball(0.142 * c, 0.142 * s, 1.238, 0.017, mz)
    p.rod([(0.11 * math.cos(a), 0.11 * math.sin(a), 0.17) for a in [k * math.pi / 8 for k in range(16)]], 0.010, mz, closed=True)
    p.group = 'hat'
    felt, band = kit.cloth('felt', (0.40, 0.31, 0.23), weave=0.2), kit.cloth('hatband', (0.13, 0.09, 0.09))
    p.lathe([(0.06, 0), (0.135, -0.010), (0.150, 0.0), (0.145, 0.010), (0.082, 0.006), (0.080, 0.05), (0.070, 0.095), (0.045, 0.105), (0, 0.090)], felt, 0, 0.0, 30, base=1.27, squash=(0.92, 1.0))
    p.lathe([(0.083, 0.008), (0.0835, 0.032), (0.080, 0.034)], band, 0, 0, 30, base=1.27, squash=(0.92, 1.0))
    # the coat: a cloth shell with folds, shoulders at 1.10, hem at 0.34
    p.group = 'coat'
    N_, R = 72, 26
    V, F = [], []
    rng = np.random.default_rng(11)
    ph = rng.uniform(0, 6.28, 4)
    for i in range(R + 1):
        t = i / R                                       # 0 at the collar, 1 at the hem
        z = 1.155 - 0.815 * t
        wx = np.interp(t, [0, 0.06, 0.14, 0.45, 1], [0.045, 0.115, 0.170, 0.150, 0.195])
        wy = np.interp(t, [0, 0.06, 0.14, 0.45, 1], [0.040, 0.070, 0.090, 0.095, 0.135])
        for k in range(N_):
            a = 2 * math.pi * k / N_
            f = t * (0.012 * math.sin(7 * a + ph[0] + 1.5 * t) + 0.009 * math.sin(11 * a + ph[1]) + 0.006 * math.sin(17 * a + ph[2]))
            open_ = -0.012 * math.exp(-((a - math.pi / 2) / 0.05) ** 2)
            V.append(((wx + f) * math.cos(a), 0.045 + (wy + f + open_) * math.sin(a), z))
    for i in range(R):
        F += [(i * N_ + k, i * N_ + (k + 1) % N_, (i + 1) * N_ + (k + 1) % N_, (i + 1) * N_ + k) for k in range(N_)]
    p.mesh(V, F, wool_, smooth=80)
    for s in (-1, 1):
        p.rod([(s * 0.150, 0.045, 1.05), (s * 0.196, 0.060, 0.93), (s * 0.208, 0.075, 0.76), (s * 0.200, 0.085, 0.60)], 0.048, wool_, taper=[1.0, 1.05, 0.92, 0.85])
        p.plate([(s * 0.012, 1.145), (s * 0.060, 1.150), (s * 0.085, 1.02), (s * 0.050, 0.985), (s * 0.055, 0.955), (s * 0.010, 0.82)], lapel, 0.150, thick=0.016, bevel=0.005)
        p.box(s * 0.095 - 0.040, 0.130, 0.665, s * 0.095 + 0.040, 0.160, 0.690, lapel, 0.005)
    bt = kit.plain('button', (0.33, 0.24, 0.15), 0.3)
    for z in (0.79, 0.70, 0.61):
        p.ball(0.020, 0.150, z, 0.012, bt, sy=0.5)
    sc = kit.cloth('scarf', (0.42, 0.12, 0.10), weave=0.6, stripes=('z', 0.09, 0.02, (0.52, 0.44, 0.30)))
    p.rod([(-0.075, 0.05, 1.12), (-0.080, 0.13, 1.08), (-0.075, 0.160, 0.95), (-0.070, 0.158, 0.80)], 0.022, sc)
    p.rod([(-0.075, 0.05, 1.12), (0.0, -0.01, 1.165), (0.075, 0.05, 1.12), (0.080, 0.13, 1.08), (0.078, 0.158, 1.0)], 0.022, sc)
    # light: the coat has four sides, the rest is seen through
    x0, x1, y0, y1 = -0.225, 0.225, -0.085, 0.170
    zt, zb = 1.175, 0.325
    c = dict(cut=True, show=['coat'])
    p.wall('front', (x0, y1), (x1, y1), zb, zt, (0, 1), out=0.05, deep=0.13, **c)
    p.wall('back', (x1, y0), (x0, y0), zb, zt, (0, -1), out=0.05, deep=0.13, weight=0.8, **c)
    p.wall('left', (x0 + 0.03, y0), (x0 + 0.03, y1), zb, zt, (-1, 0), out=0.08, deep=0.2, weight=0.9, **c)
    p.wall('left', (x1 - 0.03, y1), (x1 - 0.03, y0), zb, zt, (1, 0), mirror=True, cut=True)
    o = dict(cut=True, two=True, thin=True)
    p.wall('feet', (-0.215, 0), (0.215, 0), 0, 0.36, (0, 1), show=['stand'], out=0.25, deep=0.5, **o)
    p.wall('feet', (0, 0.215), (0, -0.215), 0, 0.36, (1, 0), **o)
    p.wall('head', (-0.165, 0.0), (0.165, 0.0), 1.0, 1.385, (0, 1), show=['stand', 'hat'], out=0.2, deep=0.4, **o)
    p.wall('head2', (0.0, 0.165), (0.0, -0.165), 1.0, 1.385, (1, 0), show=['stand', 'hat'], out=0.2, deep=0.4, **o)
    p.boxes = [(-0.14, -0.12, 0.14, 0.2)]


@piece('covered', tex=3)
def covered(p):
    """An armchair under a dust sheet. The sheet is Blender's cloth, let fall
    over a chair's shape."""
    m = pine()
    p.box(-0.30, -0.30, 0, 0.30, 0.30, 0.30, m, 0.03, 3)
    p.box(-0.30, -0.30, 0.2, 0.30, -0.17, 0.80, m, 0.05, 3)
    for s in (-1, 1):
        p.box(s * 0.255 - 0.045, -0.28, 0.2, s * 0.255 + 0.045, 0.28, 0.47, m, 0.04, 3)
    p.drape(kit.cloth('dustsheet', (0.60, 0.59, 0.54), stain=0.5, stains=(0.38, 0.33, 0.24), weave=0.3), (1.86, 1.98), (0, -0.02), 0.84, frames=95, n=80)
    # light: the wedge the sheet makes of it
    F0, F1, C1, C0, R0 = (0.37, 0), (0.315, 0.43), (-0.165, 0.80), (-0.315, 0.80), (-0.37, 0)       # (y, z) round its side
    X, xa = 0.385, 0.325
    kw = dict(out=0.10, deep=0.22)
    P = lambda s, q, x: Vector((s * x, q[0], q[1]))
    p.poly('skirt', [P(-1, F0, X), P(1, F0, X), P(1, F1, xa), P(-1, F1, xa)], (0, F1[1], F0[0] - F1[0]), **kw)
    p.poly('slope', [P(-1, F1, xa), P(1, F1, xa), P(1, C1, xa), P(-1, C1, xa)], (0, C1[1] - F1[1], F1[0] - C1[0]), up=(0, -1, 1), weight=1.2, **kw)
    p.poly('crest', [P(-1, C1, xa), P(1, C1, xa), P(1, C0, xa), P(-1, C0, xa)], (0, 0, 1), up=(0, -1, 0), **kw)
    p.poly('rear', [P(1, R0, X), P(-1, R0, X), P(-1, C0, xa), P(1, C0, xa)], (0, -C0[1], C0[0] - R0[0]), weight=0.8, **kw)
    for s in (-1, 1):
        k = 'w' if s < 0 else 'e'
        out = lambda a, b, c: (b - a).cross(c - a) * (1 if (b - a).cross(c - a).x * s > 0 else -1)
        p.poly('side' + k, [P(s, R0, X), P(s, F0, X), P(s, C1, xa), P(s, C0, xa)], out(P(s, R0, X), P(s, F0, X), P(s, C1, xa)), weight=0.8, **kw)
        p.poly('wing' + k, [P(s, F0, X), P(s, F1, xa), P(s, C1, xa)], out(P(s, F0, X), P(s, F1, xa), P(s, C1, xa)), weight=0.8, lod=99, **kw)
    p.boxes = [(-0.38, -0.36, 0.38, 0.4)]


@piece('covered_tall', tex=4)
def covered_tall(p):
    """Something tall under a sheet: a cheval glass, probably."""
    m = pine()
    p.box(-0.19, -0.05, 0.25, 0.19, 0.05, 1.12, m, 0.04, 3)
    p.lathe([(0.19, 0), (0.19, 0.10), (0, 0.12)], m, 0, 1.02, 24, axis='y', base=-0.05, squash=(1, 1))
    for s in (-1, 1):
        p.box(s * 0.20 - 0.02, -0.03, 0, s * 0.20 + 0.02, 0.03, 1.0, m, 0.01)
        p.box(s * 0.20 - 0.02, -0.22, 0, s * 0.20 + 0.02, 0.22, 0.06, m, 0.01)
    p.drape(kit.cloth('dustsheet', (0.60, 0.59, 0.54), stain=0.5, stains=(0.38, 0.33, 0.24), weave=0.3), (2.25, 2.7), (0.02, 0.01), 1.26, frames=100, n=84)
    # three heights of a six-sided shape, its waist narrow, its skirt wide
    rows = [(0.42, 0.34, 0.0), (0.315, 0.19, 0.30), (0.235, 0.105, 1.06), (0.115, 0.075, 1.225)]
    n = 6
    def pt(r, k):
        x, y = ((1, 0), (0.6, 1), (-0.6, 1), (-1, 0), (-0.6, -1), (0.6, -1))[k % n]
        return Vector((r[0] * x, r[1] * y, r[2]))
    for i in range(3):
        for k in range(n):
            lo, hi = rows[i], rows[i + 1]
            P = [pt(lo, k + 1), pt(lo, k), pt(hi, k), pt(hi, k + 1)]
            nn = (P[1] - P[0]).cross(P[3] - P[0])
            if nn.dot(Vector((P[0].x + P[1].x, P[0].y + P[1].y, 0))) < 0:
                nn = -nn
            # (not quite flat where the shape narrows unevenly: a hair, at this size)
            p.poly(f's{i}{k}', P, nn, out=0.10, deep=0.18)
    P = [pt(rows[3], k) for k in range(n)]
    for t in ((0, 1, 2, 3), (0, 3, 4, 5)):
        p.poly('lid', [P[i] for i in t], (0, 0, 1), out=0.1, deep=0.2) if t[1] == 1 else p.poly('lid2', [P[i] for i in t], (0, 0, 1), out=0.1, deep=0.2)
    near, p.faces = p.faces, []
    p.wall('allf', (-0.42, 0), (0.42, 0), 0, 1.27, (0, 1), cut=True, two=True, thin=True, out=0.45, deep=0.9)
    p.wall('alls', (0, 0.36), (0, -0.36), 0, 1.27, (1, 0), cut=True, two=True, thin=True, out=0.45, deep=0.9)
    p.far, p.faces = (3.5, p.faces), near
    p.boxes = [(-0.28, -0.28, 0.28, 0.28)]


@piece('dressform', tex=2)
def dressform(p):
    """A dressmaker's dummy: a laced linen torso marked with seams, a turned
    cap, a tape round its neck, an iron stand on three feet."""
    li = kit.cloth('jersey', (0.50, 0.42, 0.31), weave=0.4, stain=0.6, stains=(0.28, 0.20, 0.13))
    seam, mz, ir = kit.plain('seam', (0.20, 0.13, 0.09), dirt=0), mahogany('z'), castiron()
    p.group = 'body'
    rings = [(0.60, 0.112, 0.085), (0.62, 0.142, 0.106), (0.66, 0.150, 0.112), (0.70, 0.138, 0.102), (0.755, 0.105, 0.078), (0.79, 0.098, 0.074), (0.84, 0.116, 0.092), (0.885, 0.142, 0.115), (0.92, 0.148, 0.112),
             (0.965, 0.142, 0.085), (1.00, 0.115, 0.062), (1.02, 0.060, 0.050), (1.045, 0.045, 0.043), (1.065, 0.043, 0.041)]
    N_ = 48
    def at(i, k, out=0.0):
        z, a, b = rings[i]
        t = 2 * math.pi * k / N_
        c, s = math.cos(t), math.sin(t)
        bust = 0.022 * math.exp(-((z - 0.89) / 0.045) ** 2) * (math.exp(-((t - 1.15) / 0.38) ** 2) + math.exp(-((t - 1.99) / 0.38) ** 2))
        return ((a + out) * c, (b + bust + out) * s, z)
    V = [at(i, k) for i in range(len(rings)) for k in range(N_)]
    F = [(i * N_ + k, i * N_ + (k + 1) % N_, (i + 1) * N_ + (k + 1) % N_, (i + 1) * N_ + k) for i in range(len(rings) - 1) for k in range(N_)]
    F += [tuple(range(N_)), tuple((len(rings) - 1) * N_ + k for k in range(N_))]
    p.mesh(V, F, li, smooth=70)
    for k in (0, 7, 12, 17, 24, 31, 36, 41):
        p.rod([at(i, k, 0.0015) for i in range(1, len(rings))], 0.0032, seam)
    for i in (5, 8):
        p.rod([at(i, k, 0.002) for k in range(N_)], 0.0035, seam, closed=True)
    for s in (-1, 1):
        p.lathe([(0.052, 0), (0.046, 0.006), (0, 0.007)], mz, 0.0, 0.948, 20, axis='x', base=0.128 if s > 0 else -0.135, squash=(0.72, 0.9))
    tape = kit.cloth('tape', (0.62, 0.50, 0.20), weave=0)
    p.rod([(-0.055, 0.075, 0.80), (-0.060, 0.128, 0.88), (-0.058, 0.09, 1.00), (0, -0.055, 1.045), (0.058, 0.09, 1.00), (0.062, 0.132, 0.90), (0.060, 0.115, 0.84)], 0.007, tape)
    p.lathe([(0.045, 0), (0.048, 0.008), (0.020, 0.020), (0.014, 0.035), (0.022, 0.05), (0.016, 0.066), (0, 0.072)], mz, 0, 0, 20, base=1.062)
    p.group = 'stand'
    p.lathe([(0.016, 0.10), (0.022, 0.115), (0.013, 0.13), (0.013, 0.40), (0.024, 0.41), (0.024, 0.45), (0.011, 0.46), (0.011, 0.62)], ir, n=16)
    p.box(0.02, -0.006, 0.425, 0.05, 0.006, 0.437, brass(), 0.003)
    for k in range(3):
        a = math.pi / 2 + 2 * math.pi * (k + 0.5) / 3
        c, s = math.cos(a), math.sin(a)
        p.rod([(0.01 * c, 0.01 * s, 0.13), (0.08 * c, 0.08 * s, 0.12), (0.13 * c, 0.13 * s, 0.035), (0.175 * c, 0.175 * s, 0.012), (0.185 * c, 0.185 * s, 0.03)], 0.011, ir)
    rows = [(0.150, 0.112, 0.60), (0.106, 0.082, 0.775), (0.152, 0.125, 0.91), (0.060, 0.052, 1.03)]
    n = 6
    def pt(r, k):
        a = 2 * math.pi * k / n
        return Vector((r[0] * math.cos(a), r[1] * math.sin(a), r[2]))
    for i in range(3):
        for k in range(n):
            lo, hi = rows[i], rows[i + 1]
            P = [pt(lo, k + 1), pt(lo, k), pt(hi, k), pt(hi, k + 1)]
            nn = (P[1] - P[0]).cross(P[3] - P[0])
            if nn.dot(Vector((P[0].x + P[1].x, P[0].y + P[1].y, 0))) < 0:
                nn = -nn
            p.poly(f's{i}{k}', P, nn, show=['body'], out=0.05, deep=0.15)
    p.wall('cap', (-0.05, 0), (0.05, 0), 1.02, 1.135, (0, 1), cut=True, two=True, thin=True, show=['body'], out=0.1, deep=0.2, px=(12, 14))
    p.wall('cap', (0, 0.05), (0, -0.05), 1.02, 1.135, (1, 0), cut=True, two=True, thin=True)
    p.wall('stand', (-0.19, 0), (0.19, 0), 0, 0.61, (0, 1), cut=True, two=True, thin=True, show=['stand'], out=0.25, deep=0.5, rim=0.30)
    p.wall('stand', (0, 0.19), (0, -0.19), 0, 0.61, (1, 0), cut=True, two=True, thin=True)
    near = p.faces
    p.faces = [f for f in near if f['key'] in ('cap', 'stand')]
    p.wall('bodyf', (-0.155, 0), (0.155, 0), 0.595, 1.07, (0, 1), cut=True, two=True, show=['body'], out=0.2, deep=0.2)
    p.wall('bodys', (0, 0.135), (0, -0.115), 0.595, 1.07, (1, 0), cut=True, two=True, show=['body'], out=0.2, deep=0.2)
    p.far, p.faces = (3.0, p.faces), near
    p.boxes = [(-0.12, -0.12, 0.12, 0.12)]


@piece('screen', tex=1)
def screen(p):
    """A ward's bed curtain on its rail: runs out from the wall, open below."""
    e = wardpaint()
    cl = kit.cloth('wardcurtain', (0.36, 0.52, 0.49), weave=0.3, stain=0.45, stains=(0.24, 0.30, 0.25))
    p.rod([(0, 0, 1.90), (0, 1.21, 1.90)], 0.013, e, smooth=False)
    p.rod([(0, 1.195, 1.90), (0, 1.195, 2.0)], 0.011, e, smooth=False)
    p.rod([(0, 0.60, 1.90), (0, 0.60, 2.0)], 0.011, e, smooth=False)
    p.ball(0, 1.215, 1.90, 0.018, e)
    f = folds(8, 0.026, 4)
    p.relief((0, 0.02, 1.865), (0, 1.12, 0), (0, 0, -1.66), lambda u, v: (f(u, v) * (0.75 + 0.25 * v), 0, 0.012 * np.sin(50 * u) * (v > 0.98)), cl, 160, 40)
    for k in range(12):
        y = 0.05 + k * 0.096
        p.rod([(0.018 * math.cos(a), y, 1.888 + 0.022 * math.sin(a)) for a in [j * math.pi / 5 for j in range(10)]], 0.0035, castiron(), closed=True)
    hem = kit.cloth('hem', (0.27, 0.40, 0.38))
    kw = dict(cut=True, two=True, out=0.08, deep=0.16)
    p.wall('up', (0, 0), (0, 1.23), 1.05, 2.0, (-1, 0), px=(64, 48), **kw)
    p.wall('down', (0, 0), (0, 1.23), 0.19, 1.05, (-1, 0), **kw)
    p.ceiling, p.solid = True, False
    p.boxes = []
