# SPDX-License-Identifier: MIT
"""Shelves and what is on them, racks, trunks, crates, barrels."""
import math

import kit
from parts import *

SPINES = [(0.36, 0.09, 0.08), (0.12, 0.17, 0.28), (0.13, 0.25, 0.16), (0.32, 0.20, 0.10), (0.42, 0.33, 0.18), (0.20, 0.10, 0.14), (0.10, 0.10, 0.11), (0.45, 0.42, 0.33), (0.38, 0.17, 0.07)]


def books(p, x0, x1, y0, y1, z, room, lean=0.14):
    """A shelf of books: uneven, some fallen over, bands and titles in gilt."""
    gilt, page = kit.metal('gilt', (0.66, 0.50, 0.20), tarnish=0.2), kit.plain('pages', (0.66, 0.60, 0.46))
    x = x0
    r = p.rng
    while x < x1 - 0.012:
        if r.random() < 0.06:
            x += r.uniform(0.02, 0.05)
            continue
        t, h, d = r.uniform(0.017, 0.040), room * r.uniform(0.68, 0.94), (y1 - y0) * r.uniform(0.8, 1.0)
        if x + t > x1:
            break
        if r.random() < 0.07 and x + h * 0.8 < x1:         # a pile lying flat
            zz = z
            for _ in range(r.randint(2, 4)):
                tt, L = r.uniform(0.018, 0.034), r.uniform(0.12, 0.17)
                c = r.randrange(len(SPINES))
                p.box(x, y1 - d, zz, x + L, y1, zz + tt, kit.cloth(f'spine{c}', SPINES[c], rough=0.55, weave=0.05), 0.003)
                p.box(x + 0.02, y1 - 0.002, zz + 0.002, x + 0.026, y1 + 0.001, zz + tt - 0.002, gilt, 0)
                zz += tt + 0.001
            x += 0.18
            continue
        c = r.randrange(len(SPINES))
        tip = ('y', r.uniform(-2, 2) if r.random() > lean else r.choice((-1, 1)) * r.uniform(5, 9))
        p.box(x, y1 - d, z, x + t, y1, z + h, kit.cloth(f'spine{c}', SPINES[c], rough=0.55, weave=0.05), 0.004, tip=tip)
        for q in ((0.16, 0.20, 0.80, 0.84) if r.random() < 0.6 else (0.70,)):
            p.box(x + 0.0015, y1 - 0.004, z + h * q, x + t - 0.0015, y1 + 0.0016, z + h * q + 0.007, gilt, 0, tip=None)
        if r.random() < 0.4:
            p.box(x + 0.003, y1 - 0.004, z + h * 0.52, x + t - 0.003, y1 + 0.0012, z + h * 0.68, kit.cloth('label', (0.30, 0.05, 0.05) if c % 2 else (0.07, 0.08, 0.10), weave=0), 0)
        x += t + r.uniform(0.0, 0.004)


@piece('bookcase', tex=3)
def bookcase(p):
    """A tall bookcase: four shelves of old books between reeded sides, a
    cornice, a plinth."""
    W, D, H = 0.45, 0.24, 1.45
    m, mz = walnut(), walnut('z')
    p.box(-W, 0, 0, -W + 0.03, D, H - 0.06, mz, 0.004)
    p.box(W - 0.03, 0, 0, W, D, H - 0.06, mz, 0.004)
    p.box(-W, 0, 0, W, 0.012, H - 0.06, mz, 0)
    zs = [0.07, 0.41, 0.74, 1.06, 1.36]
    for z in zs:
        p.box(-W + 0.02, 0.01, z - 0.022, W - 0.02, D - 0.006, z, m, 0.004)
    for z0, z1 in zip(zs, zs[1:]):
        books(p, -W + 0.036, W - 0.036, 0.03, D - 0.022, z0 + 0.001, z1 - z0 - 0.024)
    p.moulding(-W, 0, W, D, 0, [(0.018, 0.045), (0.010, 0.014)], m)
    p.moulding(-W, 0, W, D, H - 0.075, [(0.010, 0.018), (0.024, 0.022), (0.036, 0.026)], m)
    for s in (-1, 1):
        for k in (-1, 0, 1):
            p.rod([(s * (W - 0.015) + 0.008 * k, D + 0.001, 0.08), (s * (W - 0.015) + 0.008 * k, D + 0.001, H - 0.09)], 0.0032, mz)
        for z0, z1 in ((0.10, 0.70), (0.76, 1.34)):
            x = s * W
            for y0, y1 in ((0.015, 0.06), (D - 0.06, D - 0.015)):
                p.box(x - 0.004, y0, z0, x + 0.008, y1, z1, mz, 0.003)
            for a in (z0, z1 - 0.045):
                p.box(x - 0.004, 0.06, a, x + 0.0075, D - 0.06, a + 0.045, mz, 0.003)
    p.rows('front', (-W, D), (W, D), (0, 0.72, H), (0, 1), out=0.05, deep=0.3)
    for s, mir in ((-1, False), (1, True)):
        a, b = (s * W, 0), (s * W, D)
        a, b = (b, a) if mir else (a, b)
        p.wall('side', a, b, 0, H, (s, 0), mirror=mir, out=0.03, deep=0.1, weight=0.7)
    p.carton('cornice', -W - 0.034, 0, H - 0.066, W + 0.034, D + 0.034, H, 'swet', out=0.02, deep=0.1, weight=0.8)
    p.boxes = [(-W, 0, W, D)]


def jar(p, x, y, z, r, h, stuff, lid):
    glass = kit.plain('jarglass', (0.40, 0.45, 0.42), 0.12, 0.9, dirt=0.3)
    p.lathe([(r * 0.92, 0), (r, 0.006), (r, h * 0.78), (r * 0.8, h * 0.88), (r * 0.78, h * 0.92), (0, h * 0.92)], glass if stuff is None else stuff, x, y, 16, base=z)
    p.lathe([(r * 0.86, h * 0.86), (r * 0.88, h), (0, h)], lid, x, y, 16, base=z)


def shelving(p, fill):
    """Open deal shelving, each shelf's things standing free behind its edge."""
    W, D = 0.45, 0.22
    m, mz = pine(), pine('z')
    p.group = 'frame'
    for x in (-W, W - 0.035):
        p.box(x, 0, 0, x + 0.035, 0.03, 1.15, mz, 0.005)
        p.box(x, D - 0.03, 0, x + 0.035, D, 1.15, mz, 0.005)
        for z in (0.24, 0.64, 1.04):
            p.box(x + 0.006, 0.02, z, x + 0.028, D - 0.02, z + 0.055, pine('y'), 0.004)
    p.box(-W + 0.03, 0.004, 0.02, W - 0.03, 0.016, 0.10, m, 0.003)
    p.rod([(-W + 0.02, 0.012, 0.32), (W - 0.02, 0.012, 1.08)], 0.008, castiron(), smooth=False)
    p.rod([(W - 0.02, 0.012, 0.32), (-W + 0.02, 0.012, 1.08)], 0.008, castiron(), smooth=False)
    for z in (0.3, 0.7, 1.1):
        for k in range(3):
            y0 = k * D / 3
            p.box(-W + 0.002, y0 + 0.001, z, W - 0.002, y0 + D / 3 - 0.001, z + 0.03, m, 0.004)
        for x in (-W + 0.017, W - 0.017):
            p.ball(x, D, z + 0.015, 0.007, castiron(), sy=0.5)
    p.group = 'stuff'
    p.box(-W + 0.02, 0.002, 0.0, W - 0.02, 0.006, 1.12, kit.plain('shade', (0.07, 0.055, 0.05), dirt=0), 0)
    fill(p, W, D)
    p.wall('stuff', (-W + 0.03, 0.115), (W - 0.03, 0.115), 0, 1.10, (0, 1), show=['stuff'], out=0.10, deep=0.2, px=(64, 64))
    p.wall('frame', (-W, D), (W, D), 0, 1.15, (0, 1), cut=True, two=True, show=['frame'], out=0.03, deep=0.045, px=(64, 64))
    for k, z in enumerate((0.33, 0.73)):
        p.top('board', -W + 0.02, 0.10, W - 0.02, D - 0.004, z, show=['frame'], out=0.01, deep=0.02)
    p.top('board', -W, 0, W, D, 1.13)
    p.wall('side', (-W, 0), (-W, D), 0, 1.15, (-1, 0), cut=True, two=True, thin=True, show=['frame'], out=0.03, deep=0.05)
    p.wall('side', (W, D), (W, 0), 0, 1.15, (1, 0), cut=True, two=True, thin=True, mirror=True)
    p.boxes = [(-W, 0, W, D)]


@piece('shelves', tex=3)
def shelves(p):
    """Preserves, crocks and bottles nobody has touched for a season."""
    def fill(p, W, D):
        r = p.rng
        tin, cork = kit.metal('tinlid', (0.52, 0.42, 0.24), tarnish=0.6), pine()
        jams = [kit.plain(f'jam{i}', c, 0.18, 0.8, dirt=0.3) for i, c in enumerate(((0.42, 0.10, 0.07), (0.50, 0.28, 0.08), (0.24, 0.30, 0.12), (0.30, 0.10, 0.16), (0.46, 0.38, 0.20)))]
        paper, glaze = kit.plain('labelpaper', (0.66, 0.60, 0.46), dirt=0), kit.paint('salt', (0.50, 0.42, 0.31), rough=0.3)
        dark = [kit.plain(f'bottle{i}', c, 0.12, 0.9, dirt=0.3) for i, c in enumerate(((0.07, 0.18, 0.10), (0.20, 0.10, 0.05), (0.10, 0.14, 0.18)))]
        for z in (0.33, 0.73):
            x = -W + 0.07
            while x < W - 0.06:
                k = r.random()
                if k < 0.5:
                    a, h = r.uniform(0.030, 0.042), r.uniform(0.12, 0.17)
                    jar(p, x + a, 0.13, z, a, h, r.choice(jams), tin)
                    p.box(x + a - 0.022, 0.13 + a - 0.004, z + h * 0.28, x + a + 0.022, 0.13 + a + 0.003, z + h * 0.58, paper, 0.001)
                    x += 2 * a + r.uniform(0.006, 0.02)
                elif k < 0.8:
                    a, h = r.uniform(0.024, 0.032), r.uniform(0.20, 0.29)
                    p.lathe([(a, 0), (a, h * 0.58), (a * 0.42, h * 0.74), (a * 0.36, h * 0.95), (a * 0.46, h * 0.96), (a * 0.46, h), (0, h)], r.choice(dark), x + a, 0.13, 16, base=z)
                    p.box(x + a - 0.018, 0.13 + a - 0.003, z + h * 0.2, x + a + 0.018, 0.13 + a + 0.002, z + h * 0.42, paper, 0.001)
                    x += 2 * a + r.uniform(0.006, 0.02)
                else:
                    a, h = r.uniform(0.05, 0.062), r.uniform(0.14, 0.18)
                    p.lathe([(a * 0.85, 0), (a, h * 0.2), (a, h * 0.7), (a * 0.72, h * 0.88), (a * 0.78, h * 0.95), (0, h * 0.96)], glaze, x + a, 0.12, 20, base=z)
                    p.box(x + a - 0.04, 0.08, z + h * 0.94, x + a + 0.04, 0.16, z + h * 0.94 + 0.012, cork, 0.003)
                    x += 2 * a + 0.012
        # below: a sack, a crock, a box of kindling
        sack = kit.cloth('sacking', (0.42, 0.33, 0.21), weave=0.6, stain=0.3)
        p.lathe([(0.11, 0), (0.15, 0.03), (0.155, 0.11), (0.12, 0.19), (0.05, 0.225), (0.045, 0.24), (0.075, 0.275), (0, 0.27)], sack, -0.24, 0.11, 22, squash=(1.1, 0.62))
        p.rod([(-0.24 + 0.05 * math.cos(a), 0.11 + 0.032 * math.sin(a), 0.232) for a in [k * math.pi / 6 for k in range(12)]], 0.007, kit.plain('string', (0.30, 0.23, 0.14)), closed=True)
        p.lathe([(0.075, 0), (0.09, 0.04), (0.09, 0.17), (0.07, 0.20), (0.075, 0.215), (0, 0.215)], glaze, 0.02, 0.11, 22)
        for k in range(4):
            p.box(0.14, 0.055, 0.01 + k * 0.05, 0.38, 0.17, 0.052 + k * 0.05, pine(), 0.004)
    shelving(p, fill)


@piece('shelves_linen', tex=3)
def shelves_linen(p):
    """Sheets, towels and blankets in folded piles, a wicker hamper below."""
    def fill(p, W, D):
        r = p.rng
        cl = [kit.cloth(f'fold{i}', c, stain=s, weave=0.3) for i, (c, s) in enumerate((((0.68, 0.66, 0.58), 0.3), ((0.60, 0.60, 0.56), 0.4), ((0.40, 0.47, 0.50), 0.2), ((0.58, 0.50, 0.42), 0.4), ((0.66, 0.64, 0.60), 0.6)))]
        stripe = kit.cloth('towel', (0.68, 0.66, 0.60), stain=0.2, stripes=('x', 0.05, 0.012, (0.50, 0.14, 0.13)))
        for z, room in ((0.33, 0.36), (0.73, 0.36)):
            x = -W + 0.05
            while x < W - 0.14:
                w, zz, c = r.uniform(0.15, 0.20), z, r.choice(cl + [stripe])
                top = z + room * r.uniform(0.45, 0.9)
                while zz < top:
                    t, dx = r.uniform(0.020, 0.034), r.uniform(-0.006, 0.006)
                    p.box(x + dx, 0.05, zz, x + w + dx, D - 0.03 + r.uniform(-0.008, 0.006), zz + t, c if r.random() < 0.8 else r.choice(cl), t * 0.45, 3)
                    zz += t * 0.96
                x += w + r.uniform(0.008, 0.024)
        w = kit.cloth('wicker', (0.42, 0.29, 0.15), weave=0.5)
        for k in range(9):
            z = 0.02 + k * 0.025
            p.rod([(-0.36, D - 0.04 + 0.004 * (k % 2), z), (0.10, D - 0.04 + 0.004 * ((k + 1) % 2), z)], 0.013, w)
        for k in range(12):
            x = -0.35 + k * 0.04
            p.rod([(x, D - 0.028, 0.01), (x, D - 0.028, 0.235)], 0.006, w)
        p.box(-0.375, 0.05, 0.235, 0.115, D - 0.02, 0.262, w, 0.008)
        p.box(-0.36, 0.06, 0.01, 0.10, D - 0.045, 0.235, w, 0)
        p.box(0.17, 0.06, 0.005, 0.40, D - 0.03, 0.16, cl[1], 0.04, 4)
        p.box(0.19, 0.07, 0.15, 0.39, D - 0.04, 0.225, cl[2], 0.03, 4)
    shelving(p, fill)


@piece('wine_rack', tex=3)
def wine_rack(p):
    """A wall of pigeonholes, a bottle lying in most of them."""
    W, D, H = 0.45, 0.28, 1.30
    m, mz = oak(rough=0.7), oak('z', rough=0.7)
    p.box(-W, 0, 0, -W + 0.028, D, H, mz, 0.004)
    p.box(W - 0.028, 0, 0, W, D, H, mz, 0.004)
    p.box(-W, 0, H - 0.035, W, D + 0.012, H, m, 0.006)
    p.box(-W, 0, 0, W, D, 0.045, m, 0.004)
    p.box(-W + 0.02, 0.01, 0, W - 0.02, 0.02, H, kit.plain('shade', (0.07, 0.055, 0.05), dirt=0), 0)
    nx, nz = 6, 8
    cw, ch = (2 * W - 0.056) / nx, (H - 0.08) / nz
    for k in range(1, nx):
        x = -W + 0.028 + k * cw
        p.box(x - 0.0055, 0.02, 0.045, x + 0.0055, D - 0.004, H - 0.03, mz, 0.002)
    for k in range(1, nz):
        z = 0.045 + k * ch
        p.box(-W + 0.028, 0.02, z - 0.0055, W - 0.028, D, z + 0.0055, m, 0.002)
    glass = [kit.plain(f'bottle{i}', c, 0.12, 0.9, dirt=0.3) for i, c in enumerate(((0.07, 0.18, 0.10), (0.10, 0.15, 0.09), (0.16, 0.10, 0.06)))]
    foil = [kit.metal('foil' + str(i), c, tarnish=0.3) for i, c in enumerate(((0.50, 0.10, 0.09), (0.62, 0.48, 0.20), (0.15, 0.17, 0.20)))]
    cork, dust = kit.plain('cork', (0.52, 0.38, 0.22)), kit.plain('dusty', (0.24, 0.27, 0.21), 0.7)
    for i in range(nx):
        for j in range(nz):
            x, z = -W + 0.028 + (i + 0.5) * cw, 0.045 + j * ch + 0.0055
            k = p.rng.random()
            if k < 0.14:
                continue
            r, g = 0.050, p.rng.choice(glass) if k < 0.75 else dust
            if k < 0.62:                                    # neck out
                p.lathe([(r, 0), (r, 0.10), (0.018, 0.155), (0.016, 0.175), (0, 0.175)], g, x, z + r, 20, axis='y', base=0.06)
                p.lathe([(0.0175, 0), (0.0185, 0.03), (0.021, 0.034), (0.021, 0.042), (0.012, 0.044)], p.rng.choice(foil), x, z + r, 14, axis='y', base=0.22)
                p.lathe([(0.012, 0), (0, 0.002)], cork, x, z + r, 12, axis='y', base=0.262)
            else:                                           # base out, with its punt
                p.lathe([(r, 0), (r, 0.18), (r * 0.9, 0.19), (r * 0.62, 0.185), (r * 0.2, 0.165), (0, 0.16)], g, x, z + r, 22, axis='y', base=0.05)
    p.rows('front', (-W, D), (W, D), (0, 0.045 + 4 * ch, H), (0, 1), out=0.03, deep=0.3)
    p.carton('side', -W, 0, 0, W, D, H, 'we', out=0.02, deep=0.1, weight=0.6)
    p.top('top', -W, 0, W, D, H, out=0.02, deep=0.1, weight=0.6)
    p.boxes = [(-W, 0, W, D)]


@piece('chest', tex=2)
def chest(p):
    """A travelling trunk: canvas gone brown, beech slats, brass corners and
    lock, a leather handle at each end, somebody's initials."""
    W, D, H = 0.31, 0.19, 0.32
    can = kit.cloth('trunkcanvas', (0.25, 0.17, 0.11), rough=0.6, weave=0.3, stain=0.3, stains=(0.13, 0.09, 0.06))
    sl, sly, b, ir = oak(rough=0.5), oak('y', rough=0.5), brass(), oldbrass()
    p.box(-W + 0.006, -D + 0.006, 0.012, W - 0.006, D - 0.006, 0.226, can, 0.008)
    p.box(-W + 0.004, -D + 0.004, 0.232, W - 0.004, D - 0.004, H - 0.006, can, 0.018, 4)
    p.box(-W + 0.008, -D + 0.008, 0.224, W - 0.008, D - 0.008, 0.234, kit.plain('gap', (0.05, 0.03, 0.02), dirt=0), 0)
    for z in (0.030, 0.118, 0.212, 0.246):
        p.box(-W, -D, z - 0.012, W, D, z + 0.012, sl, 0.004)
    for x in (-0.20, 0.0, 0.20):
        p.box(x - 0.018, -D + 0.02, H - 0.010, x + 0.018, D - 0.02, H + 0.001, sly, 0.004)
    for x in (-0.20, 0.20):
        for z0, z1 in ((0.012, 0.226), (0.232, H - 0.02)):
            p.box(x - 0.018, -D - 0.002, z0, x + 0.018, D + 0.002, z1, oak('z', rough=0.5), 0.003)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0, z1 in ((0.004, 0.05), (0.19, 0.226), (0.234, 0.268), (H - 0.045, H)):
                p.box(sx * W - (0.045 if sx > 0 else -0.0) - 0.002 * (sx < 0), sy * D - (0.045 if sy > 0 else 0) - 0.002 * (sy < 0), z0,
                      sx * W + (0.045 if sx < 0 else 0) + 0.002 * (sx > 0), sy * D + (0.045 if sy < 0 else 0) + 0.002 * (sy > 0), z1, b, 0.006)
    for x, w in ((0, 0.034), (-0.105, 0.016), (0.105, 0.016)):
        p.box(x - w, D, 0.165, x + w, D + 0.010, 0.275, b, 0.004)
    p.lathe([(0.009, 0), (0.009, 0.002), (0, 0.002)], kit.plain('gap', (0.05, 0.03, 0.02), dirt=0), 0, 0.195, 10, axis='y', base=D + 0.010)
    for s in (-1, 1):
        p.rod([(s * W, -0.075, 0.16), (s * (W + 0.018), -0.045, 0.145), (s * (W + 0.018), 0.045, 0.145), (s * W, 0.075, 0.16)], 0.010, leather())
        for y in (-0.078, 0.078):
            p.box(s * W - 0.006, y - 0.016, 0.145, s * W + 0.007, y + 0.016, 0.178, ir, 0.003)
    p.text('T . M .', 0.0, D + 0.004, 0.072, 0.055, kit.plain('initials', (0.62, 0.55, 0.38), dirt=0.2))
    p.carton('t', -W, -D, 0, W, D, H, 'nswet', out=0.03, deep=0.1)
    p.boxes = [(-0.3, -0.18, 0.3, 0.18)]


def crate_(p, x0, y0, z0, x1, y1, z1, label=None, lid=True, turn=0):
    """A packing case: boards nailed to battens, gaps between."""
    m, mz, my, nail = pine(), pine('z'), pine('y'), castiron()
    n = 4
    h = (z1 - z0) / n
    p.box(x0 + 0.02, y0 + 0.02, z0 + 0.01, x1 - 0.02, y1 - 0.02, z1 - 0.02, kit.plain('shade', (0.07, 0.055, 0.05), dirt=0), 0)
    for k in range(n):
        a, b = z0 + k * h + 0.003, z0 + (k + 1) * h - 0.003
        j = lambda: p.rng.uniform(-0.003, 0.003)
        for y, s in ((y0, -1), (y1, 1)):
            p.box(x0 + j(), y - 0.007 - s * 0.014, a, x1 + j(), y + 0.007 - s * 0.014, b, m, 0.003)
        for x, s in ((x0, -1), (x1, 1)):
            p.box(x - 0.007 - s * 0.014, y0 + 0.012, a, x + 0.007 - s * 0.014, y1 - 0.012, b, my, 0.003)
    for x, sx in ((x0, 1), (x1, -1)):
        for y, sy in ((y0, 1), (y1, -1)):
            p.box(x, y - (0 if sy > 0 else 0.008) - 0.0, z0, x + sx * 0.052, y + (0.008 if sy > 0 else 0.0), z1, mz, 0.003)
            p.box(x - (0 if sx > 0 else 0.008), y, z0, x + (0.008 if sx > 0 else 0), y + sy * 0.052, z1, mz, 0.003)
            for k in range(n):
                p.ball(x + sx * 0.026, y - sy * 0.0005, z0 + (k + 0.5) * h, 0.006, nail, sy=0.4)
                p.ball(x - sx * 0.0005, y + sy * 0.026, z0 + (k + 0.5) * h, 0.006, nail, sx=0.4)
    q = 5
    w = (y1 - y0) / q
    for k in range(q):
        p.box(x0 + p.rng.uniform(-0.004, 0.004), y0 + k * w + 0.003, z1 - 0.015, x1 + p.rng.uniform(-0.004, 0.004), y0 + (k + 1) * w - 0.003, z1, m, 0.003)
    for x in (x0 + 0.03, x1 - 0.03):
        for k in range(q):
            p.ball(x, y0 + (k + 0.5) * w, z1, 0.006, nail, sz=0.4)
    if label:
        ink = kit.plain('stencil', (0.13, 0.10, 0.08), dirt=0)
        for i, (t, size) in enumerate(label):
            p.text(t, (x0 + x1) / 2, y1 + 0.001, (z0 + z1) / 2 + (0.05 if i == 0 else -0.055), size, ink)


@piece('crate', tex=2)
def crate(p):
    """One packing case, addressed to the house."""
    crate_(p, -0.22, -0.22, 0, 0.22, 0.22, 0.44, [('HOLLOWMERE', 0.058), ('GLASS', 0.075)])
    p.wall('front', (-0.22, 0.22), (0.22, 0.22), 0, 0.44, (0, 1), out=0.03, deep=0.1)
    p.wall('side', (0.22, -0.22), (-0.22, -0.22), 0, 0.44, (0, -1), out=0.03, deep=0.1)
    p.wall('side', (-0.22, -0.22), (-0.22, 0.22), 0, 0.44, (-1, 0))
    p.wall('side', (0.22, 0.22), (0.22, -0.22), 0, 0.44, (1, 0), mirror=True)
    p.top('top', -0.22, -0.22, 0.22, 0.22, 0.44, out=0.03, deep=0.1)
    p.boxes = [(-0.22, -0.22, 0.22, 0.22)]


@piece('crates', tex=3)
def crates(p):
    """Three cases, one on top of the others."""
    A, B_, C = (-0.24, -0.2, 0, 0.2, 0.24, 0.44), (0.22, -0.26, 0, 0.6, 0.12, 0.38), (-0.14, -0.14, 0.44, 0.18, 0.18, 0.76)
    p.group = 'a'
    crate_(p, *A, [('HOLLOWMERE', 0.058), ('LINEN', 0.075)])
    p.group = 'b'
    crate_(p, *B_, [('THIS SIDE', 0.055), ('UP', 0.09)])
    p.group = 'c'
    crate_(p, *C, None)
    for g, (x0, y0, z0, x1, y1, z1) in zip('abc', (A, B_, C)):
        kw = dict(show=[g], out=0.03, deep=0.1)
        p.wall('front' + g, (x0, y1), (x1, y1), z0, z1, (0, 1), **kw)
        p.wall('sidea', (x1, y0), (x0, y0), z0, z1, (0, -1), show=['a'], out=0.03, deep=0.1)
        p.wall('sidea', (x0, y0), (x0, y1), z0, z1, (-1, 0))
        p.wall('sidea', (x1, y1), (x1, y0), z0, z1, (1, 0), mirror=True)
        p.top('topb' if g != 'a' else 'topa', x0, y0, x1, y1, z1, **kw)
    p.boxes = [(-0.24, -0.2, 0.2, 0.24), (0.22, -0.26, 0.6, 0.12), (-0.14, -0.14, 0.18, 0.18)]


@piece('barrel', tex=2)
def barrel(p):
    """An oak cask: staves swelling to the middle, four iron hoops, a bung,
    the head sunk below the chime."""
    H, n = 0.60, 20
    m, ir = oak('z', rough=0.65), kit.iron('hoop', (0.20, 0.19, 0.19), rust=0.6)
    prof = lambda z: 0.168 + 0.046 * math.sin(math.pi * z / H) ** 0.85 if 0 < z < H else 0.168
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n + 0.012, 2 * math.pi * (k + 1) / n - 0.012
        V, F, q = [], [], 13
        j = p.rng.uniform(-0.002, 0.002)
        for i in range(q):
            z = H * i / (q - 1)
            for r in (prof(z) + j, prof(z) - 0.02):
                for a in (a0, (a0 + a1) / 2, a1):
                    V.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(q - 1):
            A, Bq = i * 6, i * 6 + 6
            F += [(A, A + 1, Bq + 1, Bq), (A + 1, A + 2, Bq + 2, Bq + 1), (A + 3, A + 4, Bq + 4, Bq + 3), (A + 4, A + 5, Bq + 5, Bq + 4), (A, A + 3, Bq + 3, Bq), (A + 2, A + 5, Bq + 5, Bq + 2)]
        e = (q - 1) * 6
        F += [(0, 1, 4, 3), (1, 2, 5, 4), (e, e + 1, e + 4, e + 3), (e + 1, e + 2, e + 5, e + 4)]
        p.mesh(V, F, m)
    for z in (0.045, 0.155, 0.415, 0.525):
        p.lathe([(prof(z - 0.018) + 0.001, z - 0.018), (prof(z - 0.018) + 0.007, z - 0.016), (prof(z + 0.018) + 0.007, z + 0.016), (prof(z + 0.018) + 0.001, z + 0.018)], ir, n=40)
    p.lathe([(0.155, 0.02), (0.155, H - 0.03), (0, H - 0.03)], kit.plain('shade', (0.07, 0.055, 0.05), dirt=0), n=30)
    for k in range(5):
        y0 = -0.15 + k * 0.06
        hw = math.sqrt(max(0, 0.152 ** 2 - max(abs(y0), abs(y0 + 0.06)) ** 2)) + 0.012
        p.box(-hw, y0 + 0.001, H - 0.045, hw, y0 + 0.059, H - 0.025, oak(rough=0.65), 0.002)
    p.lathe([(0.020, 0), (0.017, 0.012), (0, 0.013)], pine(), 0, 0.30, 14, axis='y', base=0.209)
    rows = [(0.170, 0), (0.212, 0.17), (0.212, 0.43), (0.170, 0.60)]
    p.ring('side', rows, 10, math.pi / 10, kinds=2, out=0.04, deep=0.2)
    c = math.cos(math.pi / 10)
    N = 10
    pts = [(0.170 * math.cos(math.pi / 10 + 2 * math.pi * k / N), 0.170 * math.sin(math.pi / 10 + 2 * math.pi * k / N)) for k in range(N)]
    p.charts['top'] = dict(frame=(kit.Vector((0, 0, H)), kit.Vector((1, 0, 0)), kit.Vector((0, 1, 0)), kit.Vector((0, 0, 1))), w=0.34, h=0.34, top=None, out=0.03, deep=0.1)
    uv = lambda v: (v[0] / 0.34 + 0.5, v[1] / 0.34 + 0.5)
    for q in ((0, 1, 2, 3), (0, 3, 4, 9), (4, 5, 8, 9), (5, 6, 7, 8)):
        P = [pts[i] for i in q]
        p.flat('top', P, H, like=[uv(v) for v in P])
    # from afar: a see-through outline from any side, and the head
    near, p.faces = p.faces, []
    p.wall('far', (-0.216, 0), (0.216, 0), 0, H, (0, 1), cut=True, two=True, out=0.25, deep=0.24, weight=0.8)
    p.wall('far', (0, 0.216), (0, -0.216), 0, H, (1, 0), cut=True, two=True)
    p.far, p.faces = (3.5, p.faces + [f for f in near if f['key'] == 'top']), near
    p.boxes = [(-0.2, -0.2, 0.2, 0.2)]
