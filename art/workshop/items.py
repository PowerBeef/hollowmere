# SPDX-License-Identifier: MIT
"""What the player finds and what lies about: rendered whole, as sprites
(game/content/props.py has their sizes in the world). A sprite always turns
to the eye, so each is posed to be read at once from the front and a little
above."""
import math

import numpy as np

import kit
from kit import Matrix, Vector
from parts import *


def pose(p, start, tip=0, turn=0, roll=0, at=(0, 0, 0)):
    """Turns everything made since `start` (a count of objects): roll about
    the way it faces, tip back, turn on the spot; then moves it."""
    M = Matrix.Translation(kit.B(at)) @ Matrix.Rotation(math.radians(-turn), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X') @ Matrix.Rotation(math.radians(roll), 4, 'Y')
    for o in list(p.col.objects)[start:]:
        o.matrix_world = M @ o.matrix_world


@piece('item_battery', tex=0)
def battery(p):
    """A dry cell: blue paper, a gold label with a red band, a brass cap."""
    s = 0.19
    zinc, blue = kit.metal('zinc', (0.62, 0.63, 0.62), tarnish=0.3), kit.paint('cellblue', (0.13, 0.25, 0.56), rough=0.35, chips=0.1, stain=0.1)
    gold, red = kit.paint('cellgold', (0.90, 0.68, 0.18), rough=0.35, chips=0.05, stain=0.1), kit.paint('cellred', (0.74, 0.14, 0.09), rough=0.35, chips=0.05, stain=0.1)
    r = 0.040
    p.lathe([(r - 0.003, 0), (r + 0.001, 0.003), (r + 0.001, 0.008), (r, 0.009)], zinc, n=32)
    p.lathe([(r, 0.008), (r, 0.155)], blue, n=32)
    p.lathe([(r + 0.0006, 0.046), (r + 0.0006, 0.118)], gold, n=32)
    p.lathe([(r + 0.0010, 0.068), (r + 0.0010, 0.088)], red, n=32)
    for z in (0.044, 0.118):
        p.lathe([(r + 0.0012, 0), (r + 0.0012, 0.0025)], kit.plain('white', (0.85, 0.82, 0.72), dirt=0), n=32, base=z)
    p.lathe([(r, 0.155), (r + 0.001, 0.158), (r - 0.004, 0.162), (0.016, 0.163), (0.0, 0.163)], zinc, n=32)
    p.lathe([(0.013, 0.162), (0.013, 0.172), (0.010, 0.175), (0, 0.176)], brass(), n=24)
    p.look((16, 26), (0.115, 0.187), 20, 0.044)


@piece('item_fuse', tex=0)
def fuse(p):
    """A porcelain cartridge fuse, brass-capped, its rating on a paper band."""
    por, b = kit.plain('porcelain', (0.74, 0.70, 0.60), 0.25), brass()
    r = 0.033
    p.lathe([(r, -0.07), (r, 0.07)], por, 0, r, 28, axis='x')
    p.lathe([(r + 0.0006, -0.034), (r + 0.0006, 0.034)], kit.plain('fuselabel', (0.66, 0.24, 0.13), 0.7), 0, r, 28, axis='x')
    for x in (-0.020, 0.020):
        p.lathe([(r + 0.0012, x - 0.002), (r + 0.0012, x + 0.002)], kit.plain('white', (0.85, 0.82, 0.72), dirt=0), 0, r, 28, axis='x')
    for s in (-1, 1):
        P = [(r + 0.001, 0.066), (r + 0.004, 0.068), (r + 0.004, 0.086), (r + 0.001, 0.089), (r + 0.004, 0.092), (r + 0.004, 0.106), (r - 0.002, 0.111), (0, 0.112)]
        p.lathe([(a, s * x) for a, x in (P if s > 0 else P)], b, 0, r, 28, axis='x')
    p.look((30, 14), (0.236, 0.110), 22, 0.034)


@piece('item_key', tex=0)
def key(p):
    """A big house key with a paper tag tied to its bow."""
    b = kit.metal('keybrass', (0.86, 0.66, 0.28), tarnish=0.25)
    p.rod([(-0.062 + 0.026 * math.cos(a), 0, 0.045 + 0.026 * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(24)]], 0.0085, b, closed=True)
    p.lathe([(0.010, -0.034), (0.014, -0.030), (0.010, -0.024), (0.0085, -0.018), (0.0085, 0.078), (0.004, 0.084), (0, 0.085)], b, 0, 0.045, 18, axis='x')
    for x0, x1, h in ((0.036, 0.048, 0.034), (0.052, 0.058, 0.026), (0.060, 0.074, 0.034)):
        p.box(x0, -0.004, 0.045 - h, x1, 0.004, 0.045, b, 0.0015)
    n = len(p.col.objects)
    pap = kit.cloth('tag', (0.84, 0.77, 0.58), weave=0, stain=0.2)
    p.plate([(0.000, 0.066), (0.012, 0.060), (0.070, 0.066), (0.068, 0.096), (0.010, 0.090), (0.0, 0.084)], pap, 0.012, thick=0.002, bevel=0)
    for z, w in ((0.084, 0.040), (0.074, 0.032)):
        p.box(0.020, 0.0122, z - 0.0012, 0.020 + w, 0.0135, z + 0.0012, kit.plain('ink', (0.10, 0.08, 0.12), dirt=0), 0)
    p.rod([(0.006, 0.013, 0.076), (-0.022, 0.012, 0.090), (-0.045, 0.006, 0.076), (-0.050, -0.004, 0.062)], 0.0022, kit.plain('string', (0.62, 0.52, 0.36), dirt=0))
    p.look((26, 16), (0.196, 0.118), 12, 0.0, x=-0.005)


@piece('item_note', tex=0)
def note(p):
    """A letter unfolded, propped so that its handwriting shows."""
    rng = np.random.default_rng(4)
    h, w = 120, 168
    im = np.zeros((h, w, 3)) + np.array((0.87, 0.81, 0.65))
    from scipy import ndimage
    n = ndimage.gaussian_filter(rng.random((h, w)), 9)
    im *= (0.90 + 0.20 * (n - n.min()) / np.ptp(n))[..., None]
    for j in range(5):                          # (big, few lines: they must still be lines at 22 texels)
        x = 14 if j else 30
        end = w - 16 - int(rng.integers(0, 14)) - (60 if j == 4 else 0)
        while x < end:
            L = int(rng.integers(16, 34))
            t = np.arange(x, min(x + L, end))
            y = 20 + j * 20 + 2.6 * np.sin(t * 0.7 + j) * (0.4 + rng.random())
            for a, b_ in zip(t, y):
                im[int(b_) - 3:int(b_) + 4, a] = (0.24, 0.19, 0.28)
            x += L + 9
    im[:, w // 2 - 1:w // 2 + 1] *= 0.80
    im[:, w // 2 + 1:w // 2 + 3] = (im[:, w // 2 + 1:w // 2 + 3] * 1.08).clip(0, 1)
    p.relief((-0.080, 0, 0.108), (0.160, 0, 0), (0, 0, -0.100), lambda u, v: 0.010 * np.abs(u - 0.5) * 2 + 0.020 * np.clip(u + v - 1.55, 0, 1) * 2, kit.picture('letter', im, 0.9), 40, 30, uv=True)
    pose(p, 0, tip=-50, roll=7, at=(0, 0.05, 0.010))
    p.look((22, 16), (0.178, 0.129), 38, 0.062, x=0.003)


@piece('item_matches', tex=0)
def matches(p):
    """A box of safety matches, its tray pushed a little way out."""
    red, buff = kit.paint('boxred', (0.72, 0.15, 0.09), rough=0.7, chips=0.15, under=(0.6, 0.5, 0.35), stain=0.2), kit.plain('boxbuff', (0.87, 0.77, 0.48), 0.8)
    tray, stick, head = kit.cloth('card', (0.60, 0.47, 0.28), weave=0), kit.plain('stick', (0.82, 0.70, 0.46), 0.8), kit.plain('matchhead', (0.62, 0.10, 0.07), 0.6)
    p.box(-0.050, -0.030, 0, 0.026, 0.030, 0.030, red, 0.002)
    p.box(-0.043, -0.0235, 0.0295, 0.019, 0.0235, 0.0308, buff, 0)
    p.lathe([(0.014, 0), (0.012, 0.001), (0, 0.0012)], red, -0.012, 0, 20, base=0.0306)
    p.box(-0.046, 0.0295, 0.006, 0.022, 0.0308, 0.024, kit.stone('striker', (0.24, 0.13, 0.09)), 0)
    p.box(0.020, -0.027, 0.002, 0.054, 0.027, 0.006, tray, 0)
    p.box(0.050, -0.027, 0.002, 0.054, 0.027, 0.026, tray, 0)
    for s in (-1, 1):
        p.box(0.020, s * 0.027 - 0.002, 0.002, 0.054, s * 0.027 + 0.002, 0.026, tray, 0)
    for k in range(7):
        y = -0.021 + k * 0.007
        p.box(0.010, y - 0.0024, 0.017, 0.040, y + 0.0024, 0.022, stick, 0, turn=p.rng.uniform(-4, 4))
        p.ball(0.043, y, 0.0205, 0.0042, head, sx=1.4, n=8)
    pose(p, 0, turn=24)
    p.look((20, 14), (0.130, 0.091), 40, 0.046)


@piece('item_telephone', tex=0)
def telephone(p):
    """A black Bakelite desk telephone: the handset on its cradle, the dial."""
    bk = kit.plain('bakelite', (0.115, 0.105, 0.10), 0.16, 1.0, dirt=0.4)
    b, iv = brass(), kit.plain('dialcard', (0.74, 0.70, 0.60), 0.5)
    rows = [((-0.088, 0.078), 0.0, 0.0), ((-0.086, 0.074), 0.012, 0.0), ((-0.070, 0.052), 0.045, -0.006), ((-0.050, 0.030), 0.088, -0.018), ((-0.046, 0.026), 0.096, -0.020)]
    V, F = [], []
    n = 32
    for (x, y), z, yy in rows:
        for k in range(n):
            a = 2 * math.pi * k / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2)
            V.append((x * q * c, yy + y * q * s, z))
    for i in range(len(rows) - 1):
        F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    F.append(tuple((len(rows) - 1) * n + k for k in range(n)))
    p.mesh(V, F, bk, smooth=50)
    for s in (-1, 1):
        p.box(s * 0.036 - 0.008, -0.040, 0.094, s * 0.036 + 0.008, 0.004, 0.118, bk, 0.004)
        p.lathe([(0.026, 0), (0.030, 0.006), (0.028, 0.020), (0.016, 0.034), (0, 0.036)], bk, s * 0.078, -0.018, 24, base=0.098)
    p.rod([(-0.080, -0.018, 0.128), (-0.045, -0.018, 0.143), (0, -0.018, 0.147), (0.045, -0.018, 0.143), (0.080, -0.018, 0.128)], 0.013, bk)
    st = len(p.col.objects)
    p.lathe([(0.038, 0), (0.038, 0.004), (0.036, 0.006), (0, 0.006)], iv, 0, 0, 36, axis='y')
    p.rod([(0.039 * math.cos(a), 0.004, 0.039 * math.sin(a)) for a in [math.pi * k / 18 for k in range(36)]], 0.0045, b, closed=True)
    for k in range(10):
        a = math.radians(60 - k * 30)
        p.lathe([(0.0052, 0), (0.0052, 0.0014), (0, 0.0015)], bk, 0.027 * math.cos(a), 0.027 * math.sin(a), 12, axis='y', base=0.006)
    p.lathe([(0.013, 0), (0.012, 0.003), (0, 0.004)], b, 0, 0, 24, axis='y', base=0.006)
    pose(p, st, tip=-32, at=(0, 0.048, 0.052))
    p.rod([(0.070, -0.02, 0.100), (0.094, 0.0, 0.055), (0.092, 0.03, 0.018), (0.098, 0.05, 0.004), (0.086, 0.066, 0.004)], 0.0042, bk)
    p.look((28, 26), (0.208, 0.193), 22, 0.076)


def flame(p, x, y, z, s=1.0):
    p.group = 'glow'
    p.lathe([(0, 0), (0.0055 * s, 0.004 * s), (0.0075 * s, 0.012 * s), (0.0055 * s, 0.022 * s), (0.002 * s, 0.031 * s), (0, 0.034 * s)], kit.glow('flame', (1.0, 0.80, 0.36), 1.0), x, y, 14, base=z)
    p.group = None


@piece('item_candles', tex=0)
def candles(p):
    """Four stubs on a tin tray, burnt to different lengths."""
    wax, tin = kit.plain('wax', (0.84, 0.77, 0.59), 0.4, 0.5), kit.metal('tin', (0.52, 0.46, 0.36), tarnish=0.8)
    p.lathe([(0.082, 0.004), (0.088, 0.0), (0.094, 0.010), (0.090, 0.012), (0.084, 0.006), (0, 0.005)], tin, n=36, squash=(1, 0.62))
    r = p.rng
    for x, y, h, w in ((-0.052, 0.010, 0.064, 0.0125), (-0.018, -0.012, 0.106, 0.013), (0.020, 0.014, 0.048, 0.014), (0.052, -0.006, 0.082, 0.0125)):
        p.lathe([(w * 1.5, 0), (w * 1.25, 0.004), (w, 0.012), (w, h - 0.004), (w * 0.9, h), (w * 0.5, h - 0.003), (0, h - 0.004)], wax, x, y, 18, base=0.005)
        for k in range(3):
            a = r.uniform(0.2, 2.9)
            L = r.uniform(0.35, 0.8) * h
            p.rod([(x + w * math.cos(a), y + w * math.sin(a), h + 0.003), (x + w * 1.08 * math.cos(a), y + w * 1.08 * math.sin(a), h - L * 0.5), (x + w * 1.1 * math.cos(a), y + w * 1.1 * math.sin(a), h - L + 0.005)], 0.0038, wax, taper=[0.7, 0.9, 1.4])
        p.rod([(x, y, h), (x + 0.001, y, h + 0.008)], 0.0014, kit.plain('wick', (0.06, 0.05, 0.05), dirt=0), smooth=False)
        flame(p, x, y, h + 0.006)
    p.look((26, 22), (0.200, 0.169), 20, 0.056)


@piece('item_doll', tex=0)
def doll(p):
    """A bisque doll in a faded dress, its face cracked, one eye half shut."""
    bis, hair = kit.plain('bisque', (0.86, 0.78, 0.68), 0.3, 0.6), kit.cloth('dollhair', (0.27, 0.16, 0.09), weave=1.0, sheen=0.4)
    dress, lace = kit.cloth('dolldress', (0.52, 0.29, 0.32), stain=0.5, stains=(0.28, 0.17, 0.14)), kit.cloth('lace', (0.76, 0.70, 0.58), weave=0.6)
    dk = kit.plain('ink', (0.05, 0.045, 0.05), dirt=0)
    # legs out in front, the skirt spread round them
    for s in (-1, 1):
        p.rod([(s * 0.022, 0.0, 0.030), (s * 0.030, 0.050, 0.022), (s * 0.034, 0.082, 0.016)], 0.0115, bis)
        p.ball(s * 0.036, 0.092, 0.018, 0.0135, dk, sz=1.2, sy=1.1)
        p.rod([(s * 0.036, 0, 0.122), (s * 0.058, 0.014, 0.092), (s * 0.052, 0.034, 0.066)], 0.0095, dress, taper=[1.4, 1.2, 0.9])
        p.ball(s * 0.050, 0.038, 0.060, 0.0085, bis)
    V, F, n = [], [], 48
    for z, r_ in ((0.004, 0.072), (0.022, 0.066), (0.050, 0.045), (0.078, 0.030), (0.105, 0.033), (0.128, 0.026), (0.136, 0.012)):
        for k in range(n):
            a = 2 * math.pi * k / n
            q = r_ + 0.005 * math.cos(9 * a) * max(0, 1 - z / 0.07)
            V.append((q * math.cos(a), q * 0.85 * math.sin(a), z))
    for i in range(6):
        F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    p.mesh(V, F, dress, smooth=80)
    p.rod([(0.073 * math.cos(a) * (1 + 0.05 * math.cos(9 * a)), 0.062 * math.sin(a) * (1 + 0.05 * math.cos(9 * a)), 0.005) for a in [2 * math.pi * k / 48 for k in range(48)]], 0.0045, lace, closed=True)
    p.rod([(0.026 * math.cos(a), 0.022 * math.sin(a), 0.132) for a in [2 * math.pi * k / 20 for k in range(20)]], 0.006, lace, closed=True)
    # head: too big, as they are
    z = 0.178
    p.ball(0, 0.004, z, 0.042, bis, sz=1.08, n=28)
    p.ball(0, -0.010, z + 0.008, 0.045, hair, sz=1.05, n=24)
    for s in (-1, 1):
        p.rod([(s * 0.012, 0.030, z + 0.040), (s * 0.036, 0.018, z + 0.026), (s * 0.044, 0.006, z - 0.004), (s * 0.046, 0.006, z - 0.036)], 0.0115, hair, taper=[0.7, 1.0, 1.1, 0.8])
        p.ball(s * 0.017, 0.042, z + 0.002, 0.0098, kit.plain('eyewhite', (0.80, 0.78, 0.74), 0.2, dirt=0), sy=0.45, n=14)
        p.ball(s * 0.017, 0.0455, z + 0.001, 0.0062, dk, sy=0.5, n=12)
        p.ball(s * 0.024, 0.037, z - 0.013, 0.0085, kit.plain('rouge', (0.78, 0.46, 0.40), 0.5, dirt=0), sy=0.3, n=12)
    p.ball(-0.017, 0.0445, z + 0.0065, 0.0098, bis, sy=0.5, sz=0.6, n=12)
    p.ball(0, 0.0455, z - 0.019, 0.006, kit.plain('lips', (0.55, 0.12, 0.12), 0.3, dirt=0), sz=0.5, sy=0.5, n=12)
    p.rod([(0.006, 0.044, z + 0.032), (0.012, 0.047, z + 0.018), (0.004, 0.0475, z + 0.008), (0.012, 0.046, z - 0.006), (0.024, 0.040, z - 0.020)], 0.0014, dk, smooth=False)
    p.look((22, 30), (0.170, 0.236), 14, 0.074)


@piece('item_bear', tex=0)
def bear(p):
    """A threadbare bear, sitting; one button eye, a mended belly."""
    fur = kit.cloth('bearfur', (0.50, 0.33, 0.17), weave=1.0, stain=0.5, stains=(0.28, 0.18, 0.10))
    pad, dk = kit.cloth('bearpad', (0.64, 0.50, 0.32), weave=0.3), kit.plain('ink', (0.05, 0.045, 0.05), dirt=0)
    p.ball(0, 0, 0.055, 0.047, fur, sz=1.12, n=24)
    p.ball(0, 0.012, 0.130, 0.040, fur, n=24, sz=0.94)
    p.ball(0, 0.046, 0.122, 0.019, pad, n=18, sz=0.8)
    p.ball(0, 0.064, 0.128, 0.0065, dk, n=10)
    for s in (-1, 1):
        p.ball(s * 0.031, 0.004, 0.163, 0.0155, fur, sy=0.6, n=16)
        p.ball(s * 0.031, 0.011, 0.162, 0.0095, pad, sy=0.5, n=12)
        p.rod([(s * 0.032, 0.006, 0.090), (s * 0.058, 0.026, 0.066), (s * 0.060, 0.044, 0.042)], 0.0155, fur)
        p.rod([(s * 0.024, 0.014, 0.022), (s * 0.044, 0.052, 0.020), (s * 0.050, 0.070, 0.024)], 0.0185, fur)
        p.ball(s * 0.051, 0.083, 0.027, 0.0165, pad, sy=0.4, n=16)
    p.ball(-0.015, 0.047, 0.141, 0.0060, dk, n=10)
    p.rod([(0.010, 0.049, 0.146), (0.020, 0.047, 0.137)], 0.0016, dk, smooth=False)
    p.rod([(0.020, 0.047, 0.146), (0.010, 0.049, 0.137)], 0.0016, dk, smooth=False)
    p.rod([(0.008, 0.049, 0.082), (0.012, 0.052, 0.055), (0.006, 0.050, 0.030)], 0.0020, dk, smooth=False)
    for k in range(5):
        z = 0.036 + k * 0.010
        p.rod([(0.003, 0.051, z), (0.018, 0.049, z)], 0.0016, dk, smooth=False)
    p.look((22, 24), (0.170, 0.188), 14, 0.084)


@piece('item_bucket', tex=0)
def bucket(p):
    """A galvanised pail, rusted, dark at the bottom."""
    z = kit.iron('galvanised', (0.46, 0.47, 0.46), rust=0.55, rough=0.5)
    p.lathe([(0, 0.004), (0.044, 0.004), (0.046, 0.0), (0.048, 0.006), (0.047, 0.012), (0.063, 0.112), (0.067, 0.114), (0.067, 0.121), (0.062, 0.121), (0.058, 0.111), (0.045, 0.016), (0, 0.014)], z, n=36)
    p.lathe([(0.0575, 0.043), (0.0535, 0.0435), (0, 0.0435)], kit.plain('dregs', (0.14, 0.05, 0.035), 0.12, 0.9), n=30, base=0.045)
    for h in (0.045, 0.080):
        r = 0.047 + 0.016 * (h - 0.012) / 0.10
        p.lathe([(r + 0.001, -0.002), (r + 0.003, 0), (r + 0.001, 0.002)], z, n=36, base=h)
    for s in (-1, 1):
        p.ball(s * 0.066, 0, 0.106, 0.008, z, n=10)
    p.rod([(-0.067, 0, 0.106), (-0.068, 0.030, 0.100), (-0.045, 0.066, 0.086), (0, 0.078, 0.080), (0.045, 0.066, 0.086), (0.068, 0.030, 0.100), (0.067, 0, 0.106)], 0.0032, castiron())
    p.look((18, 18), (0.150, 0.150), 24, 0.050)


@piece('item_rockinghorse', tex=0)
def rockinghorse(p):
    """A dapple grey on bow rockers, the paint going, the glass eye not."""
    c = np.zeros((64, 64, 3)) + np.array((0.55, 0.53, 0.48))
    grey = kit.paint('dapple', (0.60, 0.58, 0.53), rough=0.4, chips=0.55, under=(0.36, 0.22, 0.13), stain=0.5, stains=(0.36, 0.35, 0.33))
    red, m = kit.paint('rocker', (0.52, 0.11, 0.09), rough=0.4, chips=0.5, under=(0.30, 0.18, 0.11)), mahogany()
    mane, lea, dk = kit.cloth('mane', (0.24, 0.17, 0.12), weave=1.2), leather(), kit.plain('ink', (0.05, 0.045, 0.05), dirt=0)
    for s in (-1, 1):
        y = s * 0.055
        P = [(-0.185 + 0.37 * t, y, 0.012 + 0.20 * (t - 0.5) ** 2 * 1.5) for t in np.linspace(0, 1, 9)]
        p.rod(P, 0.0095, red)
        p.rod([(-0.070, s * 0.030, 0.190), (-0.105, s * 0.048, 0.125), (-0.135, y, 0.045)], 0.0125, grey, taper=[1.7, 1.0, 0.75])
        p.rod([(0.070, s * 0.030, 0.190), (0.112, s * 0.048, 0.120), (0.140, y, 0.045)], 0.0125, grey, taper=[1.6, 0.95, 0.75])
        for x in (-0.137, 0.142):
            p.ball(x, y, 0.040, 0.0125, dk, n=12)
    for x in (-0.10, 0, 0.10):
        p.box(x - 0.011, -0.062, 0.018 + abs(x) * 0.12, x + 0.011, 0.062, 0.028 + abs(x) * 0.12, m, 0.002)
    p.rod([(-0.095, 0, 0.200), (-0.04, 0, 0.196), (0.03, 0, 0.198), (0.085, 0, 0.208)], 0.044, grey, taper=[0.92, 1.0, 0.96, 1.0])
    p.ball(-0.100, 0, 0.202, 0.042, grey, n=20)
    p.rod([(0.080, 0, 0.215), (0.115, 0, 0.262), (0.130, 0, 0.305)], 0.030, grey, taper=[1.35, 1.0, 0.85])
    p.rod([(0.122, 0, 0.318), (0.160, 0, 0.292), (0.188, 0, 0.262)], 0.0235, grey, taper=[1.05, 0.95, 0.75])
    for s in (-1, 1):
        p.rod([(0.112, s * 0.014, 0.330), (0.110, s * 0.018, 0.354)], 0.0065, grey, taper=[1.2, 0.4])
        p.ball(0.146, s * 0.020, 0.312, 0.0055, dk, n=10)
        p.ball(0.193, s * 0.011, 0.262, 0.0035, dk, n=8)
        p.rod([(0.170, s * 0.021, 0.290), (0.172, s * 0.021, 0.262)], 0.0028, lea, smooth=False)
        p.rod([(0.175, s * 0.020, 0.268), (0.120, s * 0.035, 0.250), (0.060, s * 0.030, 0.245)], 0.0026, lea)
        p.rod([(0.0, s * 0.046, 0.215), (-0.002, s * 0.050, 0.150)], 0.0035, lea, smooth=False)
        p.rod([(-0.002 + 0.011 * math.cos(a), s * 0.051, 0.140 + 0.011 * math.sin(a)) for a in [k * math.pi / 5 for k in range(10)]], 0.0026, brass(), closed=True)
    p.rod([(0.118, 0, 0.342), (0.094, 0, 0.315), (0.078, 0, 0.275), (0.058, 0, 0.240)], 0.0145, mane, taper=[0.7, 1.1, 1.2, 0.8])
    p.rod([(-0.138, 0, 0.222), (-0.168, 0, 0.210), (-0.182, 0, 0.160), (-0.176, 0, 0.115)], 0.0125, mane, taper=[0.8, 1.2, 1.1, 0.5])
    p.box(-0.034, -0.042, 0.236, 0.034, 0.042, 0.250, lea, 0.010, 3)
    p.ball(-0.034, 0, 0.250, 0.022, lea, sx=0.5, sy=1.5, n=14)
    pose(p, 0, turn=14)
    p.look((40, 36), (0.420, 0.378), 10, 0.060, x=0.004)


@piece('item_sheets', tex=0)
def sheets(p):
    """A sheet hung on a line to dry, long ago. Something stands behind it."""
    cl = kit.cloth('wetsheet', (0.68, 0.66, 0.58), stain=0.75, stains=(0.37, 0.24, 0.14), weave=0.25)
    f = folds(5, 0.018, 9)
    def body(u, v):
        """Where whatever is behind it presses the cloth out: a head, shoulders, a hand."""
        hump = lambda x: np.cos(np.clip(x, -1, 1) * math.pi / 2) ** 2
        head = 0.080 * hump((u - 0.485) / 0.155) * hump((v - 0.235) / 0.135)
        w = 0.16 + 0.17 * np.clip((v - 0.33) / 0.10, 0, 1) - 0.06 * np.clip((v - 0.5) / 0.4, 0, 1)
        trunk = 0.070 * hump((u - 0.5) / w) ** 0.8 * np.clip((v - 0.31) / 0.10, 0, 1) * np.clip((1.02 - v) / 0.45, 0, 1)
        arm = 0.062 * hump((u - 0.70 - 0.10 * np.sin(6 * (v - 0.4))) / 0.085) * hump((v - 0.55) / 0.17)
        b = np.maximum(np.maximum(head, trunk), arm)
        return b
    def fn(u, v):
        b = body(u, v)
        return f(u, v) * (0.35 + 0.65 * v) * (1 - np.clip(b / 0.05, 0, 0.85)) + b, 0, 0.010 * np.sin(2 * math.pi * 3 * u + 1) * v + 0.006 * np.sin(2 * math.pi * 7 * u) * v
    p.relief((-0.275, 0, 0.945), (0.55, 0, 0), (0, 0, -0.90), fn, cl, 160, 220, smooth=80)
    p.rod([(-0.31, 0, 0.955), (0, 0, 0.946), (0.31, 0, 0.955)], 0.0045, kit.plain('cord', (0.42, 0.36, 0.26)), smooth=False)
    for x in (-0.25, -0.02, 0.24):
        p.box(x - 0.008, -0.012, 0.915, x + 0.008, 0.014, 0.968, pine('z'), 0.003)
    p.look((44, 72), (0.600, 0.982), 0, 0.0)


@piece('item_bodybag', tex=0)
def bodybag(p):
    """A shape on the floor sewn into canvas, three straps round it, a tag."""
    cv = kit.cloth('canvasbag', (0.38, 0.37, 0.29), stain=0.7, stains=(0.20, 0.12, 0.08), weave=0.5)
    lea = leather((0.20, 0.12, 0.08))
    prof = [(-0.42, 0.010, 0.012), (-0.405, 0.062, 0.070), (-0.36, 0.078, 0.088), (-0.31, 0.072, 0.078), (-0.265, 0.100, 0.082), (-0.20, 0.135, 0.100), (-0.08, 0.130, 0.098), (0.02, 0.118, 0.082), (0.14, 0.104, 0.072), (0.26, 0.082, 0.062), (0.34, 0.066, 0.056),
            (0.385, 0.060, 0.082), (0.41, 0.050, 0.080), (0.425, 0.010, 0.012)]
    n, V, F = 40, [], []
    r = np.random.default_rng(6)
    ph = r.uniform(0, 6.28, 6)
    xs = np.linspace(prof[0][0], prof[-1][0], 90)
    for x in xs:
        wy, wz = np.interp(x, [q[0] for q in prof], [q[1] for q in prof]), np.interp(x, [q[0] for q in prof], [q[2] for q in prof])
        for k in range(n):
            a = 2 * math.pi * k / n
            w = 0.0045 * math.sin(38 * x + 3 * math.sin(2 * a + ph[0]) + ph[1]) + 0.004 * math.sin(61 * x + 2.4 * a + ph[2]) + 0.004 * math.sin(5 * a + 14 * x + ph[3])
            k2 = min(1, wy / 0.05)
            V.append((x, (wy + w * k2) * math.cos(a), max(0.002, wz * 0.92 + (wz + w * k2) * math.sin(a))))
    for i in range(len(xs) - 1):
        F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    p.mesh(V, F, cv, smooth=80)
    for x in (-0.20, 0.05, 0.27):
        wy, wz = np.interp(x, [q[0] for q in prof], [q[1] for q in prof]), np.interp(x, [q[0] for q in prof], [q[2] for q in prof])
        p.rod([(x + 0.004 * math.sin(3 * a), (wy + 0.004) * math.cos(a), max(0.004, wz * 0.92 + (wz + 0.004) * math.sin(a))) for a in [2 * math.pi * k / 30 for k in range(30)]], 0.0085, lea, closed=True)
        a = 0.9
        p.box(x - 0.016, wy * math.cos(a) - 0.008, wz * 0.92 + wz * math.sin(a) - 0.010, x + 0.016, wy * math.cos(a) + 0.012, wz * 0.92 + wz * math.sin(a) + 0.014, oldbrass(), 0.003)
    seam = lambda x: np.interp(x, [q[0] for q in prof], [q[2] for q in prof])
    p.rod([(x, 0.035, seam(x) * 1.86 + 0.001) for x in np.linspace(-0.39, 0.36, 24)], 0.0030, kit.plain('stitches', (0.62, 0.57, 0.44), dirt=0))
    p.plate([(0.395, 0.075), (0.440, 0.066), (0.436, 0.030), (0.393, 0.038)], kit.cloth('tag', (0.84, 0.77, 0.58), weave=0, stain=0.2), 0.075, thick=0.002, bevel=0)
    p.look((64, 18), (0.890, 0.250), 24, 0.112, x=0.004)
