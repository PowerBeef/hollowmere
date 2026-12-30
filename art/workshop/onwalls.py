# SPDX-License-Identifier: MIT
"""What hangs on a wall or frames a door in it. These are pictures only:
game/content/walltex.py lays them over the wall's own texture, 64 texels to
the tile. x runs along the wall, y out of it, z up from the floor."""
import math

import numpy as np

import kit
from parts import *


def on_wall(p, x0, z0, x1, z1, key='all', **kw):
    """The picture of what hangs between these, at the wall's own scale."""
    p.picture = True
    o = dict(cut=True, out=0.12, deep=0.16, px=(round((x1 - x0) * 64), round((z1 - z0) * 64)), rim=0.5, sharp=0.75)
    o.update(kw)
    p.wall(key, (x0, 0.02), (x1, 0.02), z0, z1, (0, 1), **o)


def gilt(): return kit.metal('gilt', (0.68, 0.49, 0.20), rough=0.42, tarnish=0.6)


def blob(im, cy, cx, ry, rx, col, soft=0.25, shade=0.0):
    """An ellipse of paint, lit from the upper left."""
    y, x = np.mgrid[:im.shape[0], :im.shape[1]]
    u, v = (x - cx) / rx, (y - cy) / ry
    a = np.clip((1 - np.hypot(u, v)) / soft, 0, 1)[..., None]
    lit = 1 - shade * np.clip(u * 0.8 + v * 0.55 + 0.1, -0.6, 1)[..., None]
    im[:] = im * (1 - a) + np.array(col) * lit * a


def sitter():
    """A woman in black with a white collar, painted long ago: only the face
    and the folded hands come out of the varnish."""
    h, w = 176, 104
    rng = np.random.default_rng(12)
    from scipy import ndimage
    n = ndimage.gaussian_filter(rng.random((h, w)), 9)
    n = (n - n.min()) / np.ptp(n)
    y, x = np.mgrid[:h, :w]
    glowing = np.exp(-(((x - 36) / 42) ** 2 + ((y - 58) / 60) ** 2))
    im = np.array([0.13, 0.095, 0.065]) * (0.6 + 0.5 * n)[..., None] + np.array([0.20, 0.13, 0.07]) * glowing[..., None]
    blob(im, 176, 52, 92, 52, (0.055, 0.045, 0.055), 0.12, 0.5)            # her dress
    blob(im, 112, 26, 26, 22, (0.075, 0.062, 0.075), 0.4, 0.5)
    blob(im, 48, 52, 33, 26, (0.12, 0.07, 0.045), 0.2, 0.5)                # hair, parted
    blob(im, 84, 52, 22, 10, (0.50, 0.36, 0.26), 0.3, 0.5)                 # neck
    blob(im, 96, 52, 9, 24, (0.66, 0.60, 0.48), 0.3, 0.4)                  # collar
    blob(im, 106, 47, 9, 9, (0.62, 0.56, 0.45), 0.4, 0.4)
    blob(im, 106, 58, 9, 9, (0.52, 0.47, 0.38), 0.4, 0.4)
    blob(im, 102, 52, 3.5, 3.5, (0.45, 0.09, 0.07), 0.5)
    blob(im, 56, 51, 29, 19.5, (0.74, 0.56, 0.42), 0.22, 0.62)             # face
    blob(im, 63, 62, 14, 7, (0.48, 0.32, 0.23), 1.0)
    for ex, s in ((43, 1), (59, 0.8)):
        blob(im, 53, ex, 5.5, 6.5, (0.33, 0.21, 0.16), 0.9)                # sockets, eyes
        blob(im, 54, ex, 2.2, 4.2, (0.70 * s, 0.64 * s, 0.55 * s), 0.5)
        blob(im, 54, ex + 0.4, 2.8, 2.3, (0.05, 0.04, 0.04), 0.5)
        blob(im, 46.5, ex, 1.4, 5.5, (0.18, 0.11, 0.08), 0.7)
    blob(im, 62, 52.5, 6.0, 2.6, (0.55, 0.38, 0.28), 0.9)
    blob(im, 72, 51, 2.2, 5.5, (0.45, 0.17, 0.14), 0.7)
    blob(im, 33, 41, 14, 17, (0.13, 0.075, 0.05), 0.4, 0.3)
    blob(im, 33, 63, 14, 15, (0.10, 0.06, 0.04), 0.4, 0.3)
    blob(im, 152, 46, 8, 15, (0.60, 0.44, 0.33), 0.35, 0.6)                # hands
    blob(im, 156, 58, 8, 13, (0.52, 0.37, 0.28), 0.35, 0.6)
    im *= (0.93 + 0.12 * rng.random((h, w)))[..., None]
    return im.clip(0, 1)


def island():
    """The house on its island at dusk, one window lit."""
    h, w = 128, 184
    rng = np.random.default_rng(5)
    from scipy import ndimage
    y, x = np.mgrid[:h, :w].astype(float)
    n = ndimage.gaussian_filter(rng.random((h, w)), (5, 18))
    n = (n - n.min()) / np.ptp(n)
    t = (y / 70).clip(0, 1)[..., None]
    im = np.array([0.13, 0.17, 0.24]) * (1 - t) + np.array([0.56, 0.42, 0.27]) * t
    im = im * (0.75 + 0.5 * n)[..., None]
    hill = 62 - 9 * np.exp(-((x - 30) / 34) ** 2) - 13 * np.exp(-((x - 158) / 40) ** 2)
    im[y > hill] = (0.11, 0.14, 0.15)
    lake = y > 70
    r = (0.6 + 0.8 * ndimage.gaussian_filter(rng.random((h, w)), (0.8, 7)))[..., None]
    im[lake] = (np.array([0.26, 0.26, 0.25]) * r)[lake] * (1.15 - 0.006 * (y[lake] - 70))[:, None]
    isl = y > 78 - 12 * np.sqrt(np.clip(1 - ((x - 96) / 52) ** 2, 0, 1))
    im[isl & (np.abs(x - 96) < 52) & (y < 80)] = (0.075, 0.085, 0.06)
    def rect(y0, x0, y1, x1, c): im[y0:y1, x0:x1] = c
    dark = (0.055, 0.05, 0.06)
    rect(42, 78, 69, 118, dark)
    rect(34, 88, 44, 98, dark)
    rect(30, 106, 44, 112, dark)
    for k in range(13):
        rect(42 - k, 92 + k, 43, 116 - k // 2, dark)
        rect(34 - k, 88 + k // 3, 36, 98 - k // 3, dark)
    rect(54, 100, 59, 104, (0.98, 0.72, 0.28))
    rect(84, 99, 104, 105, (0.55, 0.40, 0.18))
    for tx, th in ((62, 22), (70, 28), (126, 26), (134, 19)):
        blob(im, 66 - th / 2, tx, th / 1.6, 6, (0.05, 0.065, 0.045), 0.5)
    im *= (0.92 + 0.14 * rng.random((h, w)))[..., None]
    return im.clip(0, 1)


def frame(p, x0, z0, x1, z1, mat, w=0.052, d=0.05):
    """A moulded frame round an opening: a cove, a bead, leaves at the corners."""
    cs = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for i in range(4):
        (a, b), (c, e) = cs[i], cs[(i + 1) % 4]
        for off, r, y in ((w * 0.86, 0.013, d * 0.75), (w * 0.52, 0.012, d * 0.52), (w * 0.10, 0.009, d * 0.72)):
            q = [(a + (-off if a == x0 else off), y, b + (-off if b == z0 else off)), (c + (-off if c == x0 else off), y, e + (-off if e == z0 else off))]
            p.rod(q, r, mat, smooth=False)
    p.plate([(x0 - w, z0 - w), (x1 + w, z0 - w), (x1 + w, z1 + w), (x0 - w, z1 + w)], mat, d * 0.62, thick=d * 0.6, bevel=0.004, holes=[[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]])
    for (x, z) in cs:
        cx, cz = x + (-w / 2 if x == x0 else w / 2), z + (-w / 2 if z == z0 else w / 2)
        p.ball(cx, d * 0.75, cz, w * 0.52, mat, sy=0.45)
        for k in range(5):
            a = 2 * math.pi * k / 5
            p.ball(cx + w * 0.42 * math.cos(a), d * 0.80, cz + w * 0.42 * math.sin(a), w * 0.26, mat, sy=0.6)
    for x in (x0 - w / 2, x1 + w / 2):
        p.ball(x, d * 0.8, (z0 + z1) / 2, w * 0.36, mat, sy=0.6, sz=1.7)
    for z in (z0 - w / 2, z1 + w / 2):
        p.ball((x0 + x1) / 2, d * 0.8, z, w * 0.36, mat, sy=0.6, sx=1.7)


def canvas(p, x0, z0, x1, z1, mat, y=0.022):
    p.relief((x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), lambda u, v: 0 * u, mat, 2, 2, uv=True)


@piece('wall_portrait', tex=1)
def wall_portrait(p):
    frame(p, -0.185, 0.985, 0.185, 1.62, gilt())
    canvas(p, -0.19, 0.98, 0.19, 1.625, kit.picture('sitter', sitter(), 0.4))
    p.box(-0.055, 0.045, 0.945, 0.055, 0.060, 0.965, oldbrass(), 0.002)
    on_wall(p, -0.250, 0.922, 0.250, 1.688)


@piece('wall_landscape', tex=1)
def wall_landscape(p):
    frame(p, -0.33, 1.06, 0.33, 1.51, gilt())
    canvas(p, -0.335, 1.055, 0.335, 1.515, kit.picture('island', island(), 0.4))
    on_wall(p, -0.398, 0.985, 0.398, 1.579)


@piece('wall_mirror', tex=1)
def wall_mirror(p):
    """An oval glass, foxed and cracked, in a carved gilt frame with a crest."""
    g = gilt()
    cz, rx, rz = 1.30, 0.180, 0.285
    P = lambda s, a, y: (rx * s * math.cos(a), y, cz + rz * s * math.sin(a))
    n = 40
    for s, r, y in ((1.17, 0.018, 0.035), (1.05, 0.013, 0.030), (1.27, 0.010, 0.025)):
        p.rod([P(s, 2 * math.pi * k / n, y) for k in range(n)], r, g, closed=True)
    for k in range(26):
        x, y, z = P(1.17, 2 * math.pi * k / 26, 0.050)
        p.ball(x, y, z, 0.013, g, sy=0.8)
    for s in (-1, 1):
        p.rod([(0, 0.035, 1.63), (s * 0.045, 0.045, 1.685), (s * 0.095, 0.045, 1.655), (s * 0.085, 0.04, 1.62), (s * 0.055, 0.04, 1.63)], 0.013, g, taper=[1.4, 1.2, 1, 0.8, 0.6])
        p.rod([(0, 0.035, 0.975), (s * 0.050, 0.04, 0.945), (s * 0.085, 0.04, 0.965), (s * 0.070, 0.04, 0.99)], 0.011, g, taper=[1.4, 1.1, 0.9, 0.6])
    p.ball(0, 0.05, 1.69, 0.024, g, sz=1.6)
    # what it shows: a dim room, with a window in it; two cracks
    from scipy import ndimage
    h, w = 128, 80
    rng = np.random.default_rng(8)
    y, x = np.mgrid[:h, :w].astype(float)
    im = np.array([0.20, 0.24, 0.27]) * (1.25 - 0.006 * y - 0.004 * np.abs(x - 26))[..., None]
    im += np.array([0.10, 0.12, 0.13]) * (np.abs((x - y * 0.55 + 10) % 46 - 14) < 6)[..., None]
    n_ = ndimage.gaussian_filter(rng.random((h, w)), 4)
    n_ = (n_ - n_.min()) / np.ptp(n_)
    e = np.hypot((x - 40) / 40, (y - 64) / 64)
    im *= (1 - 0.65 * np.clip((n_ + 0.8 * e - 1.05) / 0.2, 0, 1))[..., None]
    for (ya, xa), (yb, xb) in (((40, 52), (0, 78)), ((40, 52), (92, 70)), ((40, 52), (70, 6)), ((40, 52), (12, 30))):
        for t in np.linspace(0, 1, 160):
            q, r_ = int(ya + (yb - ya) * t + 2 * math.sin(9 * t)), int(xa + (xb - xa) * t + 2 * math.sin(7 * t + 1))
            if 0 <= q < h and 0 <= r_ < w:
                im[q, r_] = (0.62, 0.68, 0.70)
    p.plate([P(1.06, 2 * math.pi * k / n, 0)[::2] for k in range(n)], kit.plain('mback', (0.1, 0.1, 0.1), dirt=0), 0.018, thick=0.01, bevel=0)
    a, b_ = rx * 1.06, rz * 1.06
    def oval(u, v):                                         # (the square drawn in to an ellipse)
        x, z = 2 * u - 1, 1 - 2 * v
        return 0 * u, (x * np.sqrt(1 - z * z / 2) - x) / 2, -(z * np.sqrt(1 - x * x / 2) - z) / 2
    p.relief((-a, 0.0185, cz + b_), (2 * a, 0, 0), (0, 0, -2 * b_), oval, kit.picture('foxed', im.clip(0, 1), 0.25), 24, 24, uv=True)
    p.group = None
    on_wall(p, -0.250, 0.922, 0.250, 1.735)


def sconce(p, lit):
    """A gas bracket turned electric: an oval plate, a swan-necked arm, a
    tulip of frosted glass."""
    b = brass()
    z = 1.40
    p.lathe([(0.052, 0), (0.050, 0.012), (0.034, 0.020), (0.020, 0.034), (0, 0.040)], b, 0, z - 0.135, 28, axis='y', squash=(1, 1.7))
    p.rod([(0, 0.03, z - 0.135), (0, 0.085, z - 0.165), (0, 0.125, z - 0.140), (0, 0.120, z - 0.085)], 0.011, b)
    for s in (-1, 1):
        p.rod([(0, 0.045, z - 0.145), (s * 0.045, 0.07, z - 0.175), (s * 0.072, 0.075, z - 0.135), (s * 0.050, 0.07, z - 0.110)], 0.0075, b, taper=[1.2, 1, 0.9, 0.6])
    p.lathe([(0.012, 0), (0.034, 0.010), (0.028, 0.022), (0.018, 0.034)], b, 0, 0.115, 20, base=z - 0.095)
    p.group = 'glow' if lit else None
    glass = kit.glow('tulip', (1.0, 0.83, 0.48), 0.98) if lit else kit.plain('dulltulip', (0.42, 0.40, 0.33), 0.35)
    prof = [(0.020, 0), (0.044, 0.018), (0.056, 0.050), (0.054, 0.085), (0.062, 0.120), (0.078, 0.140)]
    p.lathe(prof, glass, 0, 0.115, 28, base=z - 0.064)
    if lit:
        rim = kit.glow('tuliprim', (0.98, 0.62, 0.25), 0.9)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2
            p.rod([((r + 0.001) * math.cos(a), 0.115 + (r + 0.001) * math.sin(a), z - 0.064 + h) for r, h in prof], 0.0028, rim)
    p.group = None
    on_wall(p, -0.095, 1.17, 0.095, 1.49, out=0.25, deep=0.28, glow=lit)


@piece('wall_sconce', tex=1)
def wall_sconce(p):
    sconce(p, True)


@piece('wall_sconce_off', tex=1)
def wall_sconce_off(p):
    sconce(p, False)


@piece('wall_crucifix', tex=1)
def wall_crucifix(p):
    m, mz = mahogany(), mahogany('z')
    iv = kit.plain('ivory', (0.66, 0.58, 0.43), 0.45)
    p.box(-0.026, 0, 1.18, 0.026, 0.026, 1.60, mz, 0.006)
    p.box(-0.125, 0, 1.445, 0.125, 0.026, 1.495, m, 0.006)
    for x, z in ((0, 1.60), (0, 1.18), (-0.125, 1.47), (0.125, 1.47)):
        p.lathe([(0.034, 0), (0.030, 0.026), (0.018, 0.032), (0, 0.034)], m, x, z, 16, axis='y')
    p.rod([(-0.095, 0.034, 1.482), (-0.045, 0.040, 1.462), (0, 0.044, 1.452), (0.045, 0.040, 1.462), (0.095, 0.034, 1.482)], 0.0095, iv)
    p.rod([(0, 0.044, 1.455), (0.004, 0.050, 1.40), (-0.003, 0.050, 1.35), (0.010, 0.052, 1.29), (0, 0.044, 1.225)], 0.018, iv, taper=[1.15, 1.2, 1.0, 0.85, 0.55])
    p.ball(-0.012, 0.056, 1.485, 0.021, iv)
    on_wall(p, -0.165, 1.14, 0.165, 1.64)


@piece('wall_clock', tex=1)
def wall_clock(p):
    """A drop-dial clock: a round face in a turned bezel, the bob behind a
    little arched glass below."""
    m, mz, b = mahogany(), mahogany('z'), brass()
    cz, R = 1.44, 0.175
    p.box(-0.135, 0, 0.985, 0.135, 0.07, 1.30, mz, 0.012)
    p.plate([(-0.135, 0.99), (-0.06, 0.93), (0.06, 0.93), (0.135, 0.99)], m, 0.06, thick=0.05, bevel=0.008)
    p.lathe([(R + 0.015, 0), (R + 0.015, 0.06), (R - 0.005, 0.085), (R - 0.03, 0.078), (R - 0.035, 0.06)], m, 0, cz, 48, axis='y')
    p.lathe([(R - 0.032, 0.056), (R - 0.028, 0.072), (R - 0.040, 0.070), (R - 0.046, 0.054)], b, 0, cz, 48, axis='y')
    fc = kit.plain('dial', (0.76, 0.69, 0.53), 0.4)
    ink = kit.plain('ink', (0.05, 0.045, 0.05), dirt=0)
    p.lathe([(R - 0.040, 0), (R - 0.042, 0.002), (0, 0.003)], fc, 0, cz, 48, axis='y', base=0.062)
    for k in range(12):
        a = math.pi * k / 6
        l0, l1, w = (0.092, 0.126, 0.0062) if k % 3 == 0 else (0.106, 0.126, 0.0042)
        p.rod([(l0 * math.sin(a), 0.067, cz + l0 * math.cos(a)), (l1 * math.sin(a), 0.067, cz + l1 * math.cos(a))], w, ink, smooth=False)
    for a, l, w in ((65, 0.072, 0.0085), (60, 0.112, 0.0055)):
        a = math.radians(a)
        p.rod([(-0.02 * math.sin(a), 0.072, cz - 0.02 * math.cos(a)), (l * math.sin(a), 0.072, cz + l * math.cos(a))], w, ink, smooth=False)
    p.ball(0, 0.074, cz, 0.013, b)
    p.plate([(-0.075, 1.03), (0.075, 1.03), (0.075, 1.17)] + [(0.075 * math.cos(t), 1.17 + 0.06 * math.sin(t)) for t in [math.pi * k / 10 for k in range(1, 10)]] + [(-0.075, 1.17)], kit.plain('case', (0.035, 0.04, 0.05), 0.15, dirt=0), 0.076, thick=0.008, bevel=0)
    p.rod([(-0.078, 0.078, 1.03), (0.078, 0.078, 1.03)], 0.008, b, smooth=False)
    p.rod([(0.078, 0.078, 1.03), (0.078, 0.078, 1.17)] + [(0.078 * math.cos(t), 0.078, 1.17 + 0.063 * math.sin(t)) for t in [math.pi * k / 8 for k in range(1, 8)]] + [(-0.078, 0.078, 1.17), (-0.078, 0.078, 1.03)], 0.008, b)
    p.rod([(0, 0.080, 1.23), (0.012, 0.080, 1.10)], 0.0045, b, smooth=False)
    p.lathe([(0.034, 0), (0.030, 0.006), (0, 0.010)], b, 0.013, 1.09, 24, axis='y', base=0.078)
    on_wall(p, -0.205, 0.922, 0.205, 1.640)


@piece('casing', tex=1)
def casing(p):
    """A door's wooden frame, cut into the parts walltex.make_frame fits
    round an opening of any size: the jamb's foot and shaft, the corner
    block, the head, the cornice over it."""
    m, mz = mahogany(), mahogany('z')
    w = 0.094                                                       # six texels
    def reeds(a, b_, vert, mat):
        for t, r in ((0.13, 0.011), (0.38, 0.008), (0.62, 0.008), (0.87, 0.011)):
            q = w * t
            p.rod([(q, 0.024, a), (q, 0.024, b_)] if vert else [(a, 0.024, 2 + q), (b_, 0.024, 2 + q)], r, mat, smooth=False)
    p.box(0, 0, 0, w, 0.024, 2.0, mz, 0)
    reeds(0.2, 1.2, True, mz)
    p.box(-0.004, 0, 0, w + 0.004, 0.044, 0.175, mz, 0.006)
    p.box(-0.002, 0, 0.170, w + 0.002, 0.036, 0.1875, m, 0.006)
    p.box(0, 0, 2.0, 2.0, 0.024, 2.0 + w, m, 0)
    reeds(0.2, 1.4, False, m)
    p.box(-0.002, 0, 2.0 - 0.002, w + 0.002, 0.040, 2.0 + w, m, 0.004)
    p.lathe([(0.038, 0), (0.034, 0.008), (0.026, 0.003), (0.018, 0.010), (0, 0.014)], m, w / 2, 2.0 + w / 2, 24, axis='y', base=0.040)
    z = 2.3
    p.box(-0.1, 0, z, 1.2, 0.040, z + 0.03, m, 0.004)
    for k in range(16):
        p.box(0.03 + k * 0.0625, 0.03, z + 0.004, 0.065 + k * 0.0625, 0.052, z + 0.030, m, 0.003)
    p.box(-0.1, 0, z + 0.030, 1.2, 0.062, z + 0.0625, m, 0.008)
    p.box(-0.1, 0, z + 0.0625, 1.2, 0.085, z + 0.094, m, 0.010)
    k = dict(cut=False, sharp=0.6)
    on_wall(p, 0, 0, w, 0.1875, 'foot', **k)
    on_wall(p, 0, 0.4, w, 0.9, 'shaft', **k)
    on_wall(p, 0, 2.0, w, 2.0 + w, 'corner', **k)
    on_wall(p, 0.4, 2.0, 0.9, 2.0 + w, 'head', **k)
    on_wall(p, 0.015625, z, 1.015625, z + 0.094, 'cornice', **k)
