# SPDX-License-Identifier: MIT
"""What the pieces share: their register, the house's timbers, cloths and
metals, and turnings used more than once."""
import math

import numpy as np

import kit

PIECES = {}


def piece(name, **opt):
    """Registers a function as a piece. tex: how many 64x64 textures it may fill."""
    def deco(fn):
        PIECES[name] = (fn, opt)
        return fn
    return deco


# ---- the house's materials (one tone each, so that rooms hang together)
MAHOGANY, WALNUT, OAK, PINE = (0.345, 0.17, 0.10), (0.30, 0.18, 0.11), (0.37, 0.225, 0.125), (0.47, 0.35, 0.21)


def mahogany(g='x', **k): return kit.wood('mahogany_' + g, MAHOGANY, g, **k)
def walnut(g='x', **k): return kit.wood('walnut_' + g, WALNUT, g, **k)
def oak(g='x', **k): return kit.wood('oak_' + g, OAK, g, wear=0.2, **k)
def pine(g='x', **k): return kit.wood('pine_' + g, PINE, g, rough=0.7, wear=0.35, **k)
def ebony(g='x'): return kit.wood('ebony_' + g, (0.19, 0.135, 0.11), g, rough=0.25, contrast=0.7)
def brass(): return kit.metal('brass', (0.74, 0.55, 0.24))
def oldbrass(): return kit.metal('oldbrass', (0.50, 0.38, 0.18), rough=0.45, tarnish=0.7)
def castiron(): return kit.iron('castiron', (0.16, 0.16, 0.17), rust=0.25, rough=0.42)
def rusty(): return kit.iron('rusty', (0.22, 0.20, 0.19), rust=0.75, rough=0.65)
RED, GREEN = (0.46, 0.085, 0.095), (0.13, 0.32, 0.215)
def redvelvet(): return kit.cloth('redvelvet', RED, sheen=0.6, weave=0.12)
def greenvelvet(): return kit.cloth('greenvelvet', GREEN, sheen=0.6, weave=0.12)
def linen(): return kit.cloth('linen', (0.70, 0.67, 0.58), stain=0.4)
def wool(): return kit.cloth('wool', (0.32, 0.46, 0.44), stain=0.2)
def enamel(): return kit.paint('enamel', (0.72, 0.73, 0.69), rough=0.25, chips=0.25, under=(0.16, 0.13, 0.11), stain=0.4)
def wardpaint(): return kit.paint('wardpaint', (0.56, 0.62, 0.57), rough=0.4, chips=0.4, under=(0.26, 0.15, 0.10))
def leather(c=(0.27, 0.135, 0.085)): return kit.cloth('leather' + str(int(c[1] * 1000)), c, rough=0.42, weave=0.08)


def turned(z0, z1, r, kind='baluster', square=0.16):
    """A turned leg's outline between two heights, r its widest radius."""
    H = z1 - z0
    P = dict(
        baluster=[(0.62, 0), (0.62, 0.03), (0.86, 0.045), (0.86, 0.075), (0.5, 0.09), (0.46, 0.13), (0.74, 0.22), (0.98, 0.36), (1.0, 0.42),
                  (0.86, 0.54), (0.56, 0.68), (0.42, 0.78), (0.44, 0.83), (0.82, 0.85), (0.82, 0.885), (0.5, 0.90), (0.62, 0.92), (0.62, 1)],
        leg=[(0.40, 0), (0.62, 0.02), (0.70, 0.05), (0.52, 0.08), (0.36, 0.105), (0.50, 0.13), (0.62, 0.30), (0.84, 0.52), (0.95, 0.63),
             (0.80, 0.69), (0.52, 0.72), (0.98, 0.745), (0.98, 0.775), (0.56, 0.80), (0.8, 0.83), (0.8, 1)],
        pillar=[(1.0, 0), (1.0, 0.04), (0.78, 0.06), (0.78, 0.09), (0.60, 0.11), (0.72, 0.18), (0.92, 0.30), (0.96, 0.38), (0.80, 0.50),
                (0.54, 0.63), (0.46, 0.76), (0.50, 0.84), (0.80, 0.87), (0.80, 0.91), (0.60, 0.93), (0.95, 1.0)])[kind]
    return [(r * a, z0 + H * b) for a, b in P]


def folds(n, depth, seed=0, gather=0.0):
    """Hanging folds for Piece.relief: n of them across, deeper towards v = 1 when gathered at v = 0."""
    rng = np.random.default_rng(seed)
    ph, am = rng.uniform(0, 6.28, 6), rng.uniform(0.4, 1, 6)

    def fn(u, v):
        w = u + 0.012 * np.sin(5 * v + ph[0]) + 0.02 * np.sin(2.3 * v + ph[1])
        h = 0.55 * np.sin(2 * math.pi * n * w + ph[2]) + 0.30 * am[0] * np.sin(2 * math.pi * n * 1.63 * w + ph[3]) + 0.22 * am[1] * np.sin(2 * math.pi * n * 0.47 * w + ph[4])
        return depth * h * (1 - gather + gather * v)
    return fn


def tufts(nx, ny, depth, puff=0.0, border=0.07):
    """A buttoned cushion for Piece.relief: diamonds drawn in to buttons, its
    edges rounded off. Returns the function and the buttons' places (u, v)."""
    pts = [((i + 0.5 * (j % 2)) / nx, (j + 0.5) / ny) for j in range(ny) for i in range(nx + 1)]
    pts = [(u, v) for u, v in pts if border * 0.8 < u < 1 - border * 0.8 and border * 0.5 < v < 1 - border * 0.5]

    def fn(u, v):
        a, b = u * nx + v * ny / 2, u * nx - v * ny / 2     # along the two diagonals
        s = 0.25
        a, b = a - s, b + s
        crease = np.minimum(abs(a - np.round(a)), abs(b - np.round(b)))
        h = depth * (np.clip(crease / 0.34, 0, 1) ** 0.6 - 1)
        for bu, bv in pts:
            h = h - depth * 0.9 * np.exp(-(((u - bu) * nx) ** 2 + ((v - bv) * ny) ** 2) / 0.02)
        e = np.minimum(np.minimum(u, 1 - u) / border, np.minimum(v, 1 - v) / border).clip(0, 1)
        return h * e + puff * (1 - (1 - e) ** 2) - 0.0
    return fn, pts


def pillow(depth, flat=0.25, seed=0, wrinkle=0.0):
    """A stuffed cushion for Piece.relief."""
    rng = np.random.default_rng(seed)
    k = rng.uniform(2, 7, (5, 2)) * rng.choice([-1, 1], (5, 2))
    ph = rng.uniform(0, 6.28, 5)

    def fn(u, v):
        e = lambda t: (np.minimum(t, 1 - t) / flat).clip(0, 1)
        d = np.sqrt(1 - (1 - e(u)) ** 2) * np.sqrt(1 - (1 - e(v)) ** 2)
        w = sum(np.sin(a * u + b * v + q) for (a, b), q in zip(k * 2.2, ph)) / 5
        return depth * d + wrinkle * w * d
    return fn
