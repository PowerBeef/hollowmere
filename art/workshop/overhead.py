# SPDX-License-Identifier: MIT
"""What hangs over one's head: lamps, the arches of the cellar and the
chapel, the attic's roof timbers, the portal between hall and corridor."""
import math

import kit
from kit import Vector
from parts import *


def links(p, z0, z1, mat, x=0.0, y=0.0, r=0.011, wire=0.0035):
    """A hanging chain."""
    n = max(2, round((z1 - z0) / (r * 2.6)))
    for k in range(n):
        z = z0 + (k + 0.5) * (z1 - z0) / n
        h = (z1 - z0) / n * 0.72
        pts = []
        for j in range(10):
            a = 2 * math.pi * j / 10
            o, u = r * 0.62 * math.cos(a), h * math.sin(a)
            pts.append((x + (o if k % 2 else 0), y + (0 if k % 2 else o), z + u))
        p.rod(pts, wire, mat, closed=True)


def rose(p, mat, r=0.055, x=0.0, y=0.0):
    p.lathe([(0.010, 0), (0.022, 0.006), (0.030, 0.020), (r * 0.8, 0.030), (r, 0.040), (r, 0.05)], mat, x, y, 24, base=1.95)


def lantern(p, glass, tint, caged=False):
    """A hall lantern: six panes in a brass cage under a crown."""
    b = oldbrass() if not caged else kit.iron('cageiron', (0.20, 0.20, 0.20), rust=0.4)
    n = 6
    r0, r1, z0, z1 = 0.072, 0.092, 1.52, 1.72
    R = lambda r, k, d=0.0: ((r + d) * math.cos(math.pi / 6 + 2 * math.pi * k / n), (r + d) * math.sin(math.pi / 6 + 2 * math.pi * k / n))
    p.group = 'glow'
    V, F = [], []
    for r, z in ((r0 - 0.004, z0), (r1 - 0.004, z1)):
        V += [(*R(r, k), z) for k in range(n)]
    F = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))]
    p.mesh(V, F, glass)
    p.group = 'frame'
    for k in range(n):
        p.rod([(*R(r0, k), z0 - 0.004), (*R(r1, k), z1 + 0.004)], 0.0085, b, smooth=False)
        a, c = R(r0, k), R(r0, k + 1)
        d, e = R(r1, k), R(r1, k + 1)
        p.rod([(*a, z0), (*c, z0)], 0.010, b, smooth=False)
        p.rod([(*d, z1), (*e, z1)], 0.011, b, smooth=False)
        if caged:
            for t in (0.33, 0.66):
                q = lambda A, B_: tuple(A[i] + (B_[i] - A[i]) * t for i in range(2))
                p.rod([(*q(a, d), z0 + (z1 - z0) * t), (*q(c, e), z0 + (z1 - z0) * t)], 0.0048, b, smooth=False)
        else:
            m0, m1 = [(a[i] + c[i]) / 2 for i in range(2)], [(d[i] + e[i]) / 2 for i in range(2)]
            p.rod([(*m0, z0), (*[(m0[i] + m1[i]) / 2 for i in range(2)], z0 + 0.12)], 0.0035, b, smooth=False)
        p.lathe([(0.008, 0), (0.011, 0.012), (0.003, 0.034), (0, 0.036)], b, *R(r1, k), 8, base=z1 + 0.008)
    # crown and foot
    p.lathe([(r1 + 0.012, 0), (r1 + 0.004, 0.012), (0.070, 0.030), (0.048, 0.062), (0.030, 0.070), (0.034, 0.080), (0.016, 0.094), (0.010, 0.115)], b, n=24, base=z1 + 0.004)
    p.lathe([(0, 0), (0.010, 0.004), (0.016, 0.018), (0.009, 0.030), (0.030, 0.044), (0.060, 0.056), (r0 + 0.006, 0.066), (r0 + 0.006, 0.076)], b, n=24, base=z0 - 0.076)
    p.group = 'chain'
    links(p, z1 + 0.115, 1.955, b)
    rose(p, b, 0.052)
    # light: six panes, a six-sided crown, foot and chain seen through
    k = dict(glow=True, out=0.02, deep=0.05, show=['frame', 'glow'], px=(16, 32))
    p.ring('pane', [(r0 + 0.006, z0 - 0.012), (r1 + 0.008, z1 + 0.014)], n, math.pi / 6, **k)
    p.ring('crown', [(r1 + 0.012, z1 + 0.010), (0.034, z1 + 0.076)], n, math.pi / 6, show=['frame'], out=0.05, deep=0.10, px=(16, 10))
    p.ring('foot', [(0.020, z0 - 0.048), (r0 + 0.008, z0 - 0.008)], n, math.pi / 6, show=['frame'], out=0.04, deep=0.08, px=(12, 8))
    w = 0.056
    p.cross('chain', 0, 0, w, z1 + 0.070, 2.0, show=['frame', 'chain'], px=(12, 24), rim=0.3)
    near = p.faces
    p.faces = []
    for (a, c, nn) in (((-0.11, 0), (0.11, 0), (0, 1)), ((0, 0.11), (0, -0.11), (1, 0))):
        p.wall('all', a, c, z0 - 0.09, 2.0, nn, cut=True, two=True, thin=True, glow=True, out=0.15, deep=0.3, px=(24, 60), rim=0.3)
    p.far, p.faces = (2.6, p.faces), near
    p.ceiling, p.solid, p.boxes = True, False, []


@piece('pendant', tex=1)
def pendant(p):
    lantern(p, kit.glow('coolglass', (0.42, 0.86, 0.95), 0.86), 'cool')


@piece('cage', tex=1)
def cage(p):
    lantern(p, kit.glow('redglass', (0.98, 0.52, 0.16), 0.86), 'red', caged=True)


@piece('electrolier', tex=2)
def electrolier(p):
    """Six brass arms with opal shades round a turned stem."""
    b = brass()
    opal = kit.glow('opal', (1.0, 0.80, 0.45), 0.98)
    dim = kit.glow('opaledge', (0.96, 0.62, 0.26), 0.86)
    p.group = 'stem'
    p.lathe([(0, 0), (0.010, 0.003), (0.016, 0.016), (0.008, 0.028), (0.026, 0.044), (0.044, 0.066), (0.046, 0.082), (0.030, 0.100), (0.016, 0.112), (0.016, 0.135), (0.030, 0.150), (0.036, 0.165), (0.024, 0.180), (0.012, 0.195),
             (0.010, 0.29), (0.020, 0.30), (0.024, 0.312), (0.014, 0.325), (0.008, 0.335), (0.008, 0.36)], b, n=28, base=1.47)
    links(p, 1.825, 1.955, b)
    rose(p, b, 0.062)
    for k in range(6):
        a = math.pi / 3 * k
        c, s = math.cos(a), math.sin(a)
        P = lambda r, z: (r * c, r * s, z)
        p.group = f'arm{k % 3}'
        p.rod([P(0.02, 1.625), P(0.07, 1.585), P(0.135, 1.560), P(0.195, 1.580), P(0.212, 1.625), P(0.210, 1.655)], 0.0095, b)
        p.rod([P(0.10, 1.567), P(0.085, 1.61), P(0.105, 1.635), P(0.125, 1.618), P(0.112, 1.600)], 0.006, b)
        p.rod([P(0.150, 1.563), P(0.165, 1.535), P(0.145, 1.520), P(0.132, 1.535)], 0.0055, b)
        x, y, _ = P(0.210, 0)
        p.lathe([(0.012, 0), (0.026, 0.008), (0.020, 0.018), (0.013, 0.026)], b, x, y, 16, base=1.648)
        p.group = f'glow{k % 3}'
        p.lathe([(0.014, 0), (0.030, 0.010), (0.044, 0.034), (0.047, 0.058), (0.042, 0.082)], opal, x, y, 20, base=1.670)
        p.lathe([(0.042, 0), (0.049, 0.012), (0.050, 0.018)], dim, x, y, 20, base=1.750)
    # light: three planes through the stem, each with the two arms that lie in it
    R = 0.270
    for k in range(3):
        a = math.pi / 3 * k
        c, s = math.cos(a), math.sin(a)
        p.wall('arms', (-R * c, -R * s), (R * c, R * s), 1.46, 1.785, (-s, c), cut=True, two=True, thin=True, glow=True,
               show=['stem', 'arm0', 'glow0'], out=0.06, deep=0.12, px=(64, 38), rim=0.35)
    p.cross('chain', 0, 0, 0.062, 1.785, 2.0, show=['stem'], px=(12, 22), rim=0.3)
    near = p.faces
    p.faces = []
    for (a, c, nn) in (((-R, 0), (R, 0), (0, 1)), ((0, R), (0, -R), (1, 0))):
        p.wall('all', a, c, 1.46, 2.0, nn, cut=True, two=True, thin=True, glow=True, out=0.3, deep=0.6, px=(40, 42), rim=0.35)
    p.far, p.faces = (3.4, p.faces), near
    p.ceiling, p.solid, p.boxes = True, False, []


# ------------------------------------------------------------ arches
def arch(p, pts, h, mat, bed, blocks, corbel, key):
    """Half an arch ribbon along pts (crown to springing, soffit line) of
    dressed blocks with a roll along each edge, and its mirror image."""
    r = p.rng
    for sx in (-1, 1):
        for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
            n = blocks[i]
            L_ = math.hypot(x1 - x0, z1 - z0)
            for k in range(n):
                a, b_ = k / n, (k + 1) / n
                g = 0.004 / L_
                q = [(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in (a + g, b_ - g)]
                d = r.uniform(-0.004, 0.004)
                P = [(sx * q[0][0], q[0][1]), (sx * q[1][0], q[1][1]), (sx * q[1][0], q[1][1] + h), (sx * q[0][0], q[0][1] + h)]
                p.plate(P if sx < 0 else P[::-1], mat, d, thick=0.150, bevel=0.007)
            p.plate([(sx * x0, z0 + 0.004), (sx * x1, z1 + 0.004), (sx * x1, z1 + h - 0.004), (sx * x0, z0 + h - 0.004)][::-sx], bed, -0.006, thick=0.13, bevel=0)
            for dz, rr in ((0.020, 0.013), (h - 0.016, 0.009)):
                p.rod([(sx * x0, 0.004, z0 + dz), (sx * x1, 0.004, z1 + dz)], rr, mat, smooth=False)
    # keystone
    x, z = 0.055, pts[0][1]
    p.plate([(-x, z - 0.018), (x, z - 0.018), (x * 1.35, z + h), (-x * 1.35, z + h)], mat, 0.022, thick=0.16, bevel=0.010)
    # light: the front in lengths, the underside, corbels
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
        p.wall(f'{key}{i}', (-x1, 0), (-x0, 0), (z1, z0), (z1 + h, z0 + h), (0, 1), two=True, thin=True, lod=99, out=0.04, deep=0.08, px=(48, 16), hide=['corbel'])
        p.wall(f'{key}{i}', (x0, 0), (x1, 0), (z0, z1), (z0 + h, z1 + h), (0, 1), two=True, thin=True, lod=99, mirror=True)
        for sx in (-1, 1):
            P = [Vector((sx * x0, 0, z0)), Vector((sx * x1, 0, z1)), Vector((sx * x1, -0.145, z1)), Vector((sx * x0, -0.145, z0))]
            p.poly(f'under{sx}', P, (sx * (z1 - z0), 0, -(x1 - x0)), up=(0, -1, 0), two=False, shade=2, out=0.03, deep=0.06, px=(32, 10), hide=['corbel'])
    corbel(p)


def corbel(p, xc, zt, mat, w=0.06, h=0.42):
    """A carved bracket the arch springs from: abacus, leaves, a boss below."""
    p.group = 'corbel'
    for sx in (-1, 1):
        a, b_ = sorted((sx * (xc - w), sx * (xc + w)))
        p.box(a - 0.008, -0.185, zt - 0.055, b_ + 0.008, 0.052, zt, mat, 0.010)
        p.box(a, -0.175, zt - 0.080, b_, 0.042, zt - 0.055, mat, 0.008)
        p.lathe([(0, 0), (0.018, 0.006), (0.026, 0.030), (0.020, 0.05), (0.034, 0.075), (0.050, 0.16), (0.062, 0.24), (0.070, h - 0.08)], mat, sx * xc, -0.07, 20, base=zt - h, squash=(0.9, 1.5))
        for k in range(8):
            t = 2 * math.pi * (k + 0.5) / 8
            c, s = math.cos(t), math.sin(t)
            Q = lambda r, z: (sx * xc + r * 0.9 * c, -0.07 + r * 1.5 * s, zt - h + z)
            p.rod([Q(0.034, 0.09), Q(0.054, 0.17), Q(0.074, 0.25), Q(0.086, 0.29), Q(0.080, 0.31)], 0.013, mat, taper=[0.5, 1.1, 1.0, 0.8, 0.6])
    p.group = None


def corbel_faces(p, x0, x1, z0, z1):
    kw = dict(out=0.05, deep=0.16, px=(12, 26))
    p.wall('cf', (-x1, 0.045), (-x0, 0.045), z0, z1, (0, 1), two=True, thin=True, **kw)
    p.wall('cf', (x0, 0.045), (x1, 0.045), z0, z1, (0, 1), two=True, thin=True, mirror=True)
    p.wall('cs', (-x0, 0.045), (-x0, -0.18), z0, z1, (1, 0), out=0.05, deep=0.16, px=(20, 26))
    p.wall('cs', (x0, -0.18), (x0, 0.045), z0, z1, (-1, 0), mirror=True)


@piece('chapel_rib', tex=2)
def chapel_rib(p):
    """The arch over the chapel's altar step."""
    st = kit.stone('ribstone', (0.45, 0.42, 0.36), bump=0.6)
    bed = kit.stone('bed', (0.16, 0.15, 0.14))
    pts = [(0.0, 476 / 256), (241 / 256, 433 / 256), (404 / 256, 349 / 256), (510 / 256, 276 / 256)]
    corbel(p, 1.935, 1.225, st)
    arch(p, pts, 36 / 256, st, bed, (5, 4, 3), lambda q: corbel_faces(q, 1.862, 1.995, 0.80, 1.225), 'r')
    p.ceiling, p.solid, p.boxes = True, False, []
    p.far = (2.25, [f for f in p.faces if not f['key'].startswith('under') and f['key'] != 'cs'])


@piece('underpass', tex=2)
def underpass(p):
    """An arch carrying the house over the cellar passage: rough brick, a
    stone at the crown, stone springers."""
    bk = kit.stone('archbrick', (0.35, 0.21, 0.15), bump=0.7)
    st = kit.stone('springer', (0.40, 0.38, 0.33), bump=0.6)
    pts = [(0.0, 467 / 256), (174 / 256, 451 / 256), (310 / 256, 394 / 256), (382 / 256, 310 / 256)]
    corbel(p, 1.435, 1.355, st, w=0.05)
    arch(p, pts, 37 / 256, bk, kit.stone('bed', (0.16, 0.15, 0.14)), (12, 10, 7), lambda q: corbel_faces(q, 1.368, 1.494, 0.925, 1.355), 'r')
    p.ceiling, p.solid, p.boxes = True, False, []
    p.far = (2.25, [f for f in p.faces if not f['key'].startswith('under') and f['key'] != 'cs'])


@piece('tie_beam', tex=2)
def tie_beam(p):
    """An attic truss: an adzed oak tie, two braces pegged into wall posts,
    iron straps at the joints."""
    ok = kit.wood('adzed', (0.30, 0.20, 0.12), 'x', rough=0.85, wear=0.35, contrast=1.3)
    oz = kit.wood('adzedz', (0.30, 0.20, 0.12), 'z', rough=0.85, wear=0.35, contrast=1.3)
    ir = kit.iron('strap', (0.13, 0.13, 0.14), rust=0.45)
    H = 639 / 256
    zb, zt = 451 / 256, 494 / 256
    p.group = 'beam'
    p.box(-H, -0.09, zb, H, 0.0, zt, ok, 0.014, 3)
    for sx in (-1, 1):
        p.group = 'post'
        p.box(*sorted((sx * 2.36, sx * H))[:1], -0.10, 0.80, sorted((sx * 2.36, sx * H))[1], 0.02, 1.995, oz, 0.012)
        p.group = 'beam'
        x0, x1 = 415 / 256, H
        P = [(sx * x0, 443 / 256), (sx * x1, 251 / 256), (sx * x1, 296 / 256), (sx * x0, 480 / 256)]
        p.plate(P if sx < 0 else P[::-1], ok, 0.010, thick=0.08, bevel=0.010)
        for x in (2.30, 1.70):
            p.box(sx * x - 0.026, 0.0, zb - 0.01, sx * x + 0.026, 0.012, zt + 0.01, ir, 0.002)
            for z in (zb + 0.035, zt - 0.035):
                p.ball(sx * x, 0.014, z, 0.013, ir, sy=0.6)
        for t in (0.12, 0.84):
            p.lathe([(0.013, 0), (0.012, 0.016), (0, 0.018)], ok, sx * (x0 + (x1 - x0) * t), 461 / 256 - (443 - 251) / 256 * t, 10, axis='y', base=0.008)
    k = dict(two=True, thin=True)
    p.wall('mid', (-1.2, 0.012), (1.2, 0.012), zb, zt, (0, 1), out=0.03, deep=0.10, px=(64, 10), **k)
    p.wall('end', (-H, 0.012), (-1.2, 0.012), zb, zt, (0, 1), out=0.03, deep=0.10, px=(64, 10), **k)
    p.wall('end', (1.2, 0.012), (H, 0.012), zb, zt, (0, 1), mirror=True, **k)
    p.wall('brace', (-H, 0.014), (-415 / 256, 0.014), (251 / 256, 443 / 256), (296 / 256, 480 / 256), (0, 1), out=0.03, deep=0.06, px=(48, 12), **k)
    p.wall('brace', (415 / 256, 0.014), (H, 0.014), (443 / 256, 251 / 256), (480 / 256, 296 / 256), (0, 1), mirror=True, **k)
    p.wall('post', (-2.36, 0.022), (-2.36, -0.10), 0.80, 1.995, (1, 0), out=0.02, deep=0.10, px=(8, 37), hide=['beam'])
    p.wall('post', (2.36, -0.10), (2.36, 0.022), 0.80, 1.995, (-1, 0), mirror=True)
    p.wall('postf', (-H, 0.022), (-2.36, 0.022), 0.80, 1.995, (0, 1), out=0.02, deep=0.10, px=(8, 37), hide=['beam'], **k)
    p.wall('postf', (2.36, 0.022), (H, 0.022), 0.80, 1.995, (0, 1), mirror=True, **k)
    p.flat('soffit', [(-1.2, -0.09), (1.2, -0.09), (1.2, 0.012), (-1.2, 0.012)], zb, up=False, shade=2, out=0.03, deep=0.06, px=(64, 6), lod=3)
    p.group = None
    p.ceiling, p.solid, p.boxes = True, False, []


@piece('fanlight', tex=2)
def fanlight(p):
    """The portal between hall and corridor: fluted pilasters, a carved
    transom, a fan of leaded panes under a moulded arch."""
    m, mz = mahogany(), mahogany('z')
    b = oldbrass()
    lead = kit.plain('lead', (0.13, 0.13, 0.15), 0.4)
    glass = [kit.plain('g' + n, c, 0.08, 0.9, dirt=0.25) for n, c in (('blue', (0.20, 0.33, 0.44)), ('amber', (0.62, 0.40, 0.13)), ('ruby', (0.46, 0.09, 0.08)), ('green', (0.20, 0.34, 0.22)))]
    x0, x1, zt = 0.490, 0.602, 1.44
    for s in (-1, 1):
        a, c = sorted((s * x0, s * x1))
        cx = (a + c) / 2
        p.box(a, -0.09, 0, c, 0.012, zt, mz, 0.004)
        p.box(a - 0.008, -0.09, 0, c + 0.008, 0.030, 0.15, mz, 0.006)
        p.box(a - 0.004, -0.09, 0.15, c + 0.004, 0.024, 0.175, m, 0.008)
        for k in range(4):
            p.rod([(cx - 0.036 + k * 0.024, 0.014, 0.23), (cx - 0.036 + k * 0.024, 0.014, 1.27)], 0.0075, mz, smooth=False)
        p.box(a - 0.004, -0.09, 1.30, c + 0.004, 0.024, 1.322, m, 0.008)
        for k in (-1, 0, 1):
            p.rod([(cx + k * 0.022, 0.018, 1.325), (cx + k * 0.030, 0.030, 1.37), (cx + k * 0.042, 0.044, 1.405), (cx + k * 0.044, 0.040, 1.422)], 0.012, mz, taper=[0.7, 1.2, 1.1, 0.7])
        p.box(a - 0.014, -0.09, 1.415, c + 0.014, 0.046, 1.445, m, 0.008)
    X = 0.62
    p.box(-X, -0.09, 1.445, X, 0.020, 1.545, m, 0.004)
    p.box(-X, -0.09, 1.535, X, 0.044, 1.560, m, 0.009)
    for k in range(27):
        p.box(-0.585 + k * 0.045 - 0.013, 0.01, 1.512, -0.585 + k * 0.045 + 0.013, 0.036, 1.534, m, 0.003)
    p.lathe([(0.036, 0), (0.030, 0.012), (0.018, 0.020), (0, 0.024)], m, 0, 1.488, 20, axis='y', base=0.018)
    # tympanum: a board with a half-round hole, glass behind, bars across
    cz, rx, rz = 1.560, 0.47, 0.345
    half = [(rx * math.cos(math.pi * k / 24), cz + rz * math.sin(math.pi * k / 24)) for k in range(25)]
    p.plate([(X, cz), (X, 2.0), (-X, 2.0), (-X, cz)] + half[::-1], m, 0.012, thick=0.06, bevel=0.004)
    p.rod([(x, 0.014, z) for x, z in half], 0.018, m, smooth=False)
    p.rod([(x * 1.09, 0.012, cz + (z - cz) * 1.11) for x, z in half], 0.009, m, smooth=False)
    n = 8
    for ring, (f0, f1) in enumerate(((0.0, 0.34), (0.34, 1.0))):
        for k in range(n):
            q = [math.pi * (k + j / 4) / n for j in range(5)]
            P = [(f1 * rx * math.cos(t), cz + f1 * rz * math.sin(t)) for t in q] + [(f0 * rx * math.cos(t), cz + f0 * rz * math.sin(t)) for t in q[::-1]]
            if ring == 0:
                P = P[:5] + [(0, cz)]
            p.plate(P[::-1], glass[(2 if k % 2 else 1) if ring == 0 else (0 if k % 2 else 3)], -0.03, thick=0.006, bevel=0)
    for k in range(1, n):
        t = math.pi * k / n
        p.rod([(0.08 * math.cos(t), -0.02, cz + 0.06 * math.sin(t)), (rx * math.cos(t), -0.02, cz + rz * math.sin(t))], 0.0085, m, smooth=False)
    p.rod([(0.34 * rx * math.cos(math.pi * k / 16), -0.02, cz + 0.34 * rz * math.sin(math.pi * k / 16)) for k in range(17)], 0.008, m)
    p.lathe([(0.085, 0), (0.080, 0.018), (0.05, 0.026), (0, 0.03)], m, 0, cz, 28, axis='y', base=-0.02, squash=(1, 0.75))
    # keystone, spandrel roundels, cornice
    p.plate([(-0.030, cz + rz - 0.02), (0.030, cz + rz - 0.02), (0.045, 1.965), (-0.045, 1.965)], m, 0.040, thick=0.05, bevel=0.008)
    for s in (-1, 1):
        p.lathe([(0.046, 0), (0.042, 0.010), (0.028, 0.012), (0.018, 0.022), (0, 0.026)], m, s * 0.535, 1.865, 20, axis='y', base=0.010)
    p.box(-X, -0.06, 1.960, X, 0.045, 2.0, m, 0.012)
    kw = dict(two=True, out=0.06, deep=0.16)
    p.wall('head', (-X, 0.02), (X, 0.02), 1.44, 2.0, (0, 1), px=(64, 34), **kw)
    p.wall('pil', (-0.612, 0.02), (-0.485, 0.02), 0, 1.44, (0, 1), px=(12, 64), **kw)
    p.wall('pil', (0.485, 0.02), (0.612, 0.02), 0, 1.44, (0, 1), mirror=True, two=True)
    p.wall('jamb', (-0.485, 0.02), (-0.485, -0.09), 0, 1.44, (1, 0), out=0.02, deep=0.10, px=(10, 40), shade=0)
    p.wall('jamb', (0.485, -0.09), (0.485, 0.02), 0, 1.44, (-1, 0), mirror=True, shade=0)
    p.flat('sill', [(-0.5, -0.09), (0.5, -0.09), (0.5, 0.02), (-0.5, 0.02)], 1.44, up=False, shade=2, out=0.02, deep=0.10, px=(48, 6))
    p.ceiling, p.solid, p.boxes = True, False, []
