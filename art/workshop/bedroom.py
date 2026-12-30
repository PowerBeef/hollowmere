# SPDX-License-Identifier: MIT
"""Beds, the cot, and what stands about them: wardrobe, dresser, washstand."""
import math

import numpy as np

import kit
from parts import *


def covers(p, W, y0, y1, z, drop, cloth, seed, lumps=0.02):
    """A blanket thrown over a mattress: its top and the two sides it hangs down."""
    rng = np.random.default_rng(seed)
    k = [(rng.uniform(2, 9), rng.uniform(3, 14), rng.uniform(0, 6.3)) for _ in range(7)]

    def h(u, v):
        e = (np.minimum(u, 1 - u) / 0.09).clip(0, 1)
        w = sum(np.sin(a * u + b * v + c) for a, b, c in k) / 7
        body = 0.55 * np.exp(-((u - 0.5) / 0.30) ** 2)
        return (lumps * (w + body)) * np.sqrt(e) - 0.012 * (1 - e) ** 2
    p.relief((-W, y0, z), (2 * W, 0, 0), (0, y1 - y0, 0), h, cloth, 60, 90)
    for s in (-1, 1):
        f = folds(3.5, 0.008, seed + s)
        O, U = ((-W, y0, z), (0, y1 - y0, 0)) if s < 0 else ((W, y1, z), (0, y0 - y1, 0))
        p.relief(O, U, (0, 0, -drop), lambda u, v, f=f: (f(u, v) * v + 0.004, 0, 0.05 * v * np.sin(7 * u + seed)), cloth, 60, 14)


def pillow_on(p, x0, y0, x1, y1, z, h, cloth, seed=0):
    p.box(x0, y0, z, x1, y1, z + h * 0.55, cloth, h * 0.27, 4)
    p.relief((x0 + 0.004, y0 + 0.004, z + h * 0.42), (x1 - x0 - 0.008, 0, 0), (0, y1 - y0 - 0.008, 0), pillow(h * 0.60, 0.42, seed, h * 0.10), cloth, 40, 30)


@piece('bed', tex=4)
def bed(p):
    """The doctor's bed: a mahogany headboard with a swan-neck crest, posts
    with finials, two pillows, a folded sheet over a quilted eiderdown."""
    W, L, m, mz = 0.46, 1.32, mahogany(), mahogany('z')
    # headboard
    crest = [(-W + 0.03, 0.10), (W - 0.03, 0.10), (W - 0.03, 0.74), (W - 0.08, 0.79), (0.22, 0.81), (0.14, 0.87), (0.07, 0.94), (0.035, 0.945), (0.02, 0.91), (0, 0.895),
             (-0.02, 0.91), (-0.035, 0.945), (-0.07, 0.94), (-0.14, 0.87), (-0.22, 0.81), (-W + 0.08, 0.79), (-W + 0.03, 0.74)]
    p.plate(crest, m, 0.055, thick=0.035, bevel=0.008)
    p.panel(-W + 0.07, 0.38, -0.01, 0.76, 0.068, m, rail=0.04)
    p.panel(0.01, 0.38, W - 0.07, 0.76, 0.068, m, rail=0.04)
    p.lathe([(0.014, 0), (0.026, 0.02), (0.030, 0.045), (0.020, 0.07), (0.008, 0.085), (0, 0.09)], brass(), 0, 0.045, 16, base=0.895)
    for y, top in ((0.045, 0.86), (L - 0.045, 0.50)):
        for s in (-1, 1):
            p.lathe(turned(0, 0.22, 0.040, 'leg'), mz, s * (W - 0.005), y)
            p.box(s * (W - 0.005) - 0.030, y - 0.030, 0.20, s * (W - 0.005) + 0.030, y + 0.030, 0.36, mz, 0.006)
            p.lathe([(0.026, 0.36), (0.030, 0.38), (0.022, 0.40), (0.026, top - 0.14), (0.030, top - 0.06), (0.018, top - 0.045), (0.034, top - 0.02), (0.034, top), (0.012, top + 0.012), (0.026, top + 0.04), (0.012, top + 0.065), (0, top + 0.07)], mz, s * (W - 0.005), y)
    # footboard
    foot = [(-W + 0.03, 0.12), (W - 0.03, 0.12), (W - 0.03, 0.43), (W - 0.12, 0.46), (0.12, 0.475), (0, 0.50), (-0.12, 0.475), (-W + 0.12, 0.46), (-W + 0.03, 0.43)]
    p.plate(foot, m, L - 0.028, thick=0.032, bevel=0.007)
    for x0, x1 in ((-W + 0.06, -0.155), (-0.145, 0.145), (0.155, W - 0.06)):
        p.panel(x0, 0.19, x1, 0.425, L - 0.016, m, rail=0.03)
    for s in (-1, 1):
        p.box(s * (W - 0.02) - 0.014, 0.06, 0.17, s * (W - 0.02) + 0.014, L - 0.06, 0.29, mahogany('y'), 0.006)
    # bedding
    p.group = 'bedding'
    p.box(-W + 0.03, 0.075, 0.28, W - 0.03, L - 0.08, 0.40, cloth_ticking(), 0.03, 4)
    sh = linen()
    quilt = kit.cloth('eiderdown', (0.38, 0.13, 0.13), sheen=0.4, weave=0.1, stain=0.3, stains=(0.14, 0.05, 0.05))
    pillow_on(p, -0.40, 0.085, -0.02, 0.33, 0.40, 0.09, sh, 1)
    pillow_on(p, 0.02, 0.085, 0.40, 0.33, 0.40, 0.09, sh, 2)
    fn, pts = tufts(5, 8, 0.012, 0.012, 0.05)
    p.relief((-W + 0.005, 0.44, 0.425), (2 * W - 0.01, 0, 0), (0, L - 0.53, 0), fn, quilt, 80, 90)
    covers(p, W - 0.004, 0.33, 0.47, 0.422, 0.10, sh, 4, 0.008)
    for s in (-1, 1):
        f = folds(4, 0.007, 3 + s)
        O, U = ((-W + 0.005, 0.44, 0.43), (0, L - 0.53, 0)) if s < 0 else ((W - 0.005, L - 0.09, 0.43), (0, -L + 0.53, 0))
        p.relief(O, U, (0, 0, -0.20), lambda u, v, f=f: (f(u, v) * v + 0.006, 0, 0.04 * v * np.sin(8 * u)), quilt, 50, 14)
    # light
    hw = W + 0.035
    p.wall('head', (-hw, 0.075), (hw, 0.075), 0.36, 0.985, (0, 1), cut=True, two=True, out=0.06, deep=0.10, px=(64, 44), hide=['bedding'])
    p.wall('foot', (-hw, L - 0.012), (hw, L - 0.012), 0, 0.575, (0, 1), cut=True, out=0.05, deep=0.07, px=(64, 38), snug=2)
    p.wall('footin', (hw, L - 0.06), (-hw, L - 0.06), 0.36, 0.575, (0, -1), cut=True, out=0.02, deep=0.07, hide=['bedding'])
    p.top('top', -W, 0.33, W, L - 0.06, 0.432, out=0.08, deep=0.1)
    p.top('pillows', -0.41, 0.075, 0.41, 0.33, 0.475, out=0.06, deep=0.1)
    p.wall('pillow', (-0.41, 0.33), (0.41, 0.33), 0.43, 0.475, (0, 1), out=0.02, deep=0.15)
    for s, mir in ((-1, False), (1, True)):
        a, b = (s * (W + 0.004), 0.05), (s * (W + 0.004), L - 0.02)
        a, b = (b, a) if mir else (a, b)
        p.wall('side', a, b, 0, 0.44, (s, 0), cut=True, mirror=mir, out=0.05, deep=0.10, snug=2)
        c, d = (s * 0.41, 0.075), (s * 0.41, 0.33)
        c, d = (d, c) if mir else (c, d)
        p.wall('pside', c, d, 0.43, 0.475, (s, 0), mirror=mir, out=0.02, deep=0.15)
    p.boxes = [(-W - 0.02, 0, W + 0.02, L)]


def cloth_ticking():
    return kit.cloth('ticking', (0.62, 0.59, 0.50), stain=0.6, stripes=('x', 0.05, 0.014, (0.16, 0.20, 0.32)))


@piece('bed_iron', tex=2)
def bed_iron(p):
    """A ward bed: tubular ends one sees through, chipped paint, a thin striped
    mattress, a grey-green blanket tucked in under a turned-down sheet."""
    W, L, e = 0.34, 1.3, wardpaint()
    def end(y, h, bars, knobs):
        for s in (-1, 1):
            p.rod([(s * (W - 0.018), y, 0), (s * (W - 0.018), y, h)], 0.0165, e)
            p.ball(s * (W - 0.018), y, h + 0.008, 0.022, knobs)
            p.lathe([(0.022, 0), (0.024, 0.01), (0.018, 0.03)], kit.plain('rubber', (0.09, 0.09, 0.09)), s * (W - 0.018), y, 12)
        for z in (h - 0.035, h * 0.45, 0.20):
            p.rod([(-W + 0.018, y, z), (W - 0.018, y, z)], 0.0125, e)
        for k in range(bars):
            x = -W + 0.018 + (2 * W - 0.036) * (k + 1) / (bars + 1)
            p.rod([(x, y, 0.20), (x, y, h - 0.035)], 0.0095, e)
            p.ball(x, y, h * 0.45, 0.015, e)
    end(0.022, 0.73, 6, brass())
    end(L - 0.022, 0.53, 6, brass())
    # the case-notes board on the foot
    p.box(-0.055, L - 0.012, 0.29, 0.075, L + 0.002, 0.45, pine('z'), 0.004)
    p.box(-0.045, L - 0.002, 0.30, 0.065, L + 0.004, 0.435, kit.plain('chart', (0.68, 0.64, 0.52), dirt=0.2), 0.001)
    ink = kit.plain('ink', (0.10, 0.09, 0.12), dirt=0)
    for k in range(5):
        p.box(-0.035, L + 0.003, 0.41 - 0.022 * k, 0.035 + 0.018 * (k % 2), L + 0.0052, 0.416 - 0.022 * k, ink, 0)
    p.box(-0.005, L, 0.432, 0.025, L + 0.012, 0.455, castiron(), 0.003)
    for s in (-1, 1):
        p.rod([(s * (W - 0.03), 0.03, 0.205), (s * (W - 0.03), L - 0.03, 0.205)], 0.013, e)
    p.group = 'bedding'
    p.box(-W + 0.022, 0.04, 0.215, W - 0.022, L - 0.045, 0.325, cloth_ticking(), 0.03, 4)
    sh, bl = linen(), kit.cloth('wardblanket', (0.30, 0.42, 0.39), weave=0.5, stain=0.35, stains=(0.17, 0.22, 0.19), stripes=('y', 0.40, 0.03, (0.60, 0.58, 0.47)))
    pillow_on(p, -0.255, 0.055, 0.255, 0.27, 0.32, 0.075, sh, 5)
    covers(p, W - 0.008, 0.40, L - 0.05, 0.338, 0.13, bl, 6, 0.012)
    covers(p, W - 0.004, 0.33, 0.43, 0.345, 0.12, sh, 7, 0.006)
    p.box(-W + 0.03, 0.26, 0.31, W - 0.03, 0.40, 0.332, sh, 0.008)
    ends = dict(cut=True, two=True, thin=True, hide=['bedding'])
    p.wall('head', (-W, 0.022), (W, 0.022), 0, 0.76, (0, 1), out=0.03, deep=0.06, rim=0.34, **ends)
    p.wall('foot', (-W, L - 0.012), (W, L - 0.012), 0, 0.56, (0, 1), out=0.03, deep=0.06, rim=0.34, **ends)
    p.top('top', -W + 0.004, 0.035, W - 0.004, L - 0.03, 0.345, out=0.08, deep=0.1, weight=0.9)
    for s, mir in ((-1, False), (1, True)):
        x = s * (W - 0.002)
        a, b = (x, 0.03), (x, L - 0.03)
        a, b = (b, a) if mir else (a, b)
        p.wall('side', a, b, 0.19, 0.345, (s, 0), mirror=mir, out=0.04, deep=0.1)
        c, d = (s * 0.255, 0.055), (s * 0.255, 0.27)
        c, d = (d, c) if mir else (c, d)
        p.wall('pside', c, d, 0.345, 0.385, (s, 0), mirror=mir, out=0.02, deep=0.2)
    p.top('pillow', -0.255, 0.055, 0.255, 0.27, 0.385, out=0.05, deep=0.1)
    p.wall('pfront', (-0.255, 0.27), (0.255, 0.27), 0.345, 0.385, (0, 1), out=0.02, deep=0.15)
    n = len(p.faces)
    p.far = (3.0, p.faces[:5])
    p.boxes = [(-W, 0, W, L)]


@piece('cot', tex=1)
def cot(p):
    """A nursery cot: painted spindles between turned posts, a small mattress,
    a crocheted blanket pushed down to one end."""
    W, L = 0.24, 0.275
    e = kit.paint('cotpaint', (0.66, 0.65, 0.58), rough=0.5, chips=0.45, under=(0.33, 0.21, 0.13))
    for x in (-W + 0.018, W - 0.018):
        for y in (-L + 0.018, L - 0.018):
            p.lathe([(0.012, 0), (0.018, 0.02), (0.016, 0.10), (0.021, 0.13), (0.021, 0.17), (0.015, 0.19), (0.015, 0.50), (0.021, 0.52), (0.021, 0.58), (0.010, 0.595), (0.022, 0.62), (0.012, 0.645), (0, 0.65)], e, x, y, 14)
    for s in (-1, 1):
        for z, r in ((0.555, 0.014), (0.165, 0.013)):
            p.rod([(-W + 0.02, s * (L - 0.018), z), (W - 0.02, s * (L - 0.018), z)], r, e)
            p.rod([(s * (W - 0.018), -L + 0.02, z), (s * (W - 0.018), L - 0.02, z)], r, e)
        for k in range(5):
            t = (k + 1) / 6
            x, y = -W + 0.018 + (2 * W - 0.036) * t, -L + 0.018 + (2 * L - 0.036) * t
            p.rod([(x, s * (L - 0.018), 0.165), (x, s * (L - 0.018), 0.555)], 0.0085, e)
            p.rod([(s * (W - 0.018), y, 0.165), (s * (W - 0.018), y, 0.555)], 0.0085, e)
    p.box(-W + 0.03, -L + 0.03, 0.18, W - 0.03, L - 0.03, 0.25, cloth_ticking(), 0.02, 3)
    sh = linen()
    pillow_on(p, -0.13, -L + 0.045, 0.13, -L + 0.17, 0.25, 0.045, sh, 2)
    bl = kit.cloth('cotblanket', (0.46, 0.44, 0.52), weave=0.6, stain=0.3, stripes=('y', 0.10, 0.03, (0.62, 0.42, 0.40)))
    p.relief((-W + 0.03, -0.03, 0.262), (2 * W - 0.06, 0, 0), (0, L, 0), lambda u, v: 0.010 + 0.012 * np.sin(9 * u + 4 * v) * np.sin(7 * v + 1) + 0.02 * np.exp(-((v - 0.08) / 0.09) ** 2), bl, 40, 40)
    k = dict(cut=True, two=True, thin=True, out=0.05, deep=0.055, rim=0.36)
    p.wall('front', (-W, L - 0.014), (W, L - 0.014), 0, 0.655, (0, 1), **k)
    p.wall('front', (W, -L + 0.014), (-W, -L + 0.014), 0, 0.655, (0, -1), **k)
    p.wall('side', (-W + 0.014, -L), (-W + 0.014, L), 0, 0.655, (-1, 0), **k)
    p.wall('side', (W - 0.014, L), (W - 0.014, -L), 0, 0.655, (1, 0), mirror=True, **k)
    p.top('top', -W + 0.025, -L + 0.025, W - 0.025, L - 0.025, 0.265, out=0.10, deep=0.1)
    p.boxes = [(-W, -L, W, L)]


@piece('wardrobe', tex=3)
def wardrobe(p):
    """A double wardrobe: a stepped cornice, two doors of panels with a carved
    lozenge, a drawer below, bracket feet."""
    W, D, H = 0.42, 0.38, 1.36
    m, mz, b = mahogany(), mahogany('z'), brass()
    p.box(-W, 0, 0.075, W, D - 0.03, H, mz, 0.006)
    p.moulding(-W, 0, W, D - 0.028, H, [(0.012, 0.018), (0.028, 0.022), (0.040, 0.026), (0.034, 0.014)], m)
    p.moulding(-W, 0, W, D - 0.028, 0.055, [(0.014, 0.022), (0.006, 0.012)], m)
    for s in (-1, 1):
        x = s * (W + 0.004)
        p.plate([(x, 0), (x, 0.065), (x - s * 0.17, 0.065), (x - s * 0.13, 0.045), (x - s * 0.085, 0.035), (x - s * 0.075, 0)], m, D - 0.008, thick=0.03, bevel=0.004)
        p.plate([(0.02, 0), (0.02, 0.065), (D - 0.02, 0.065), (D - 0.02, 0), (D - 0.09, 0), (D - 0.10, 0.035), (0.11, 0.035), (0.10, 0)], m, x + (0.0 if s > 0 else 0.02), facing='e', thick=0.02, bevel=0.003)
    p.drawer(-W + 0.018, 0.095, W - 0.018, 0.26, D - 0.03, m, b, 2, r=0.018, proud=0.014)
    gap = kit.plain('gap', (0.05, 0.03, 0.02), dirt=0)
    for s in (-1, 1):
        x0, x1 = (-W + 0.015, -0.004) if s < 0 else (0.004, W - 0.015)
        p.panel(x0, 0.28, x1, 0.70, D - 0.006, mz, rail=0.055)
        p.panel(x0, 0.71, x1, 1.335, D - 0.006, mz, rail=0.055)
        cx = (x0 + x1) / 2
        p.plate([(cx, 0.93), (cx + 0.055, 1.02), (cx, 1.11), (cx - 0.055, 1.02)], m, D + 0.004, thick=0.012, bevel=0.005)
        p.ball(cx, D + 0.002, 1.02, 0.016, m, sy=0.6)
        p.knob(-s * -0.036, D - 0.006, 0.74, b, 0.016)
        p.lathe([(0.018, 0), (0.018, 0.004), (0, 0.004)], b, s * 0.036, 0.69, 14, axis='y', base=D - 0.006)
        p.box(s * 0.036 - 0.004, D - 0.004, 0.676, s * 0.036 + 0.004, D + 0.0005, 0.694, gap, 0)
        for z in (0.36, 1.22):
            p.box(s * (W - 0.014) - 0.008, D - 0.01, z, s * (W - 0.014) + 0.008, D + 0.002, z + 0.05, b, 0.003)
    p.box(-0.004, D - 0.02, 0.28, 0.004, D - 0.008, 1.335, gap, 0)
    for s in (-1, 1):
        for z0, z1 in ((0.12, 0.62), (0.68, 1.30)):
            x = s * W
            p.box(x - 0.004, 0.035, z0, x + 0.010, 0.085, z1, mz, 0.004)
            p.box(x - 0.004, D - 0.115, z0, x + 0.010, D - 0.065, z1, mz, 0.004)
            p.box(x - 0.004, 0.085, z0, x + 0.0095, D - 0.115, z0 + 0.055, mz, 0.004)
            p.box(x - 0.004, 0.085, z1 - 0.055, x + 0.0095, D - 0.115, z1, mz, 0.004)
    p.rows('front', (-W, D), (W, D), (0, 0.70, H), (0, 1), out=0.04, deep=0.1)
    for s, mir in ((-1, False), (1, True)):
        a, b_ = (s * W, 0), (s * W, D)
        a, b_ = (b_, a) if mir else (a, b_)
        p.wall('side', a, b_, 0, H, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
    c = 0.038
    p.carton('cornice', -W - c, 0, H - 0.004, W + c, D + 0.012, H + 0.08, 'swe', out=0.02, deep=0.1)
    p.top('lid', -W - c, 0, W + c, D + 0.012, H + 0.08, weight=0.4)
    p.boxes = [(-0.45, 0, 0.45, 0.41)]


@piece('dresser', tex=2)
def dresser(p):
    """A dressing chest: four long drawers, a marble top, a swing mirror gone
    cloudy between scrolled posts."""
    W, D = 0.36, 0.30
    m, mz, b = mahogany(), mahogany('z'), brass()
    p.box(-W, 0, 0.05, W, D - 0.012, 0.585, mz, 0.006)
    p.moulding(-W, 0, W, D - 0.012, 0.04, [(0.012, 0.018), (0.005, 0.010)], m)
    for s in (-1, 1):
        p.lathe([(0.022, 0), (0.034, 0.015), (0.036, 0.03), (0.026, 0.045)], mz, s * (W - 0.03), D - 0.035, 18)
        p.lathe([(0.016, 0.07), (0.020, 0.09), (0.015, 0.11), (0.015, 0.52), (0.020, 0.54), (0.016, 0.57)], mz, s * (W - 0.018), D - 0.014, 14)
    zs = (0.075, 0.215, 0.345, 0.465, 0.575)
    for z0, z1 in zip(zs, zs[1:]):
        p.drawer(-W + 0.038, z0, W - 0.038, z1, D - 0.012, m, b, 2, r=0.016)
        p.box(-0.006, D - 0.004, (z0 + z1) / 2 + 0.014, 0.006, D + 0.0005, (z0 + z1) / 2 + 0.030, b, 0.002)
    p.box(-W - 0.018, 0, 0.585, W + 0.018, D + 0.022, 0.62, kit.marble(), 0.010, 3)
    # mirror
    for s in (-1, 1):
        p.rod([(s * 0.315, 0.05, 0.62), (s * 0.325, 0.05, 0.75), (s * 0.30, 0.05, 0.86), (s * 0.31, 0.05, 1.00), (s * 0.295, 0.05, 1.06)], 0.014, mz, taper=[1.6, 1.0, 0.8, 1.0, 1.2])
        p.ball(s * 0.297, 0.05, 1.075, 0.018, mz)
        p.box(s * 0.32 - 0.03, 0.02, 0.62, s * 0.32 + 0.03, 0.10, 0.64, m, 0.006)
        p.ball(s * 0.30, 0.06, 0.88, 0.014, b)
    N = 28
    oval = lambda a, c, dz=0.0: [(a * math.cos(2 * math.pi * k / N), 0.895 + c * math.sin(2 * math.pi * k / N) + dz) for k in range(N)]
    p.plate(oval(0.268, 0.262), mz, 0.075, thick=0.03, bevel=0.010, holes=[oval(0.225, 0.219)])
    p.plate([(-0.07, 1.145), (0.07, 1.145), (0.04, 1.17), (0.02, 1.20), (0, 1.21), (-0.02, 1.20), (-0.04, 1.17)], m, 0.075, thick=0.022, bevel=0.005)
    hh, ww = 64, 64
    yy, xx = np.mgrid[:hh, :ww] / 63.0
    rng = np.random.default_rng(4)
    from scipy import ndimage
    cloud = ndimage.gaussian_filter(rng.random((hh, ww)), 5)
    cloud = (cloud - cloud.min()) / np.ptp(cloud)
    g = 0.20 + 0.22 * np.exp(-(((xx + yy * 0.5 - 0.65) / 0.16) ** 2)) + 0.14 * cloud
    img = np.stack([g * 0.80, g * 0.98, g * 1.10], 2)
    def round_(u, v):                                   # (a square sheet drawn in to an oval)
        x, y = 2 * u - 1, 2 * v - 1
        return 0 * u, (x * np.sqrt(1 - y * y / 2) - x) / 2, (y * np.sqrt(1 - x * x / 2) - y) / 2
    spots = ndimage.gaussian_filter(rng.random((hh, ww)), 1.6)
    img[spots > np.quantile(spots, 0.93)] *= 0.45
    p.relief((-0.235, 0.056, 1.125), (0.47, 0, 0), (0, 0, -0.46), round_, kit.picture('oldmirror', img, 0.3), 24, 24, uv=True)
    p.wall('front', (-W, D), (W, D), 0, 0.585, (0, 1), out=0.04, deep=0.1)
    p.carton('slab', -W - 0.018, 0, 0.585, W + 0.018, D + 0.022, 0.62, 'swet', out=0.03, deep=0.1, weight=0.8)
    for s, mir in ((-1, False), (1, True)):
        a, b_ = (s * W, 0), (s * W, D)
        a, b_ = (b_, a) if mir else (a, b_)
        p.wall('side', a, b_, 0, 0.585, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
    p.wall('mirror', (-0.345, 0.066), (0.345, 0.066), 0.62, 1.215, (0, 1), cut=True, two=True, out=0.05, deep=0.08)
    p.boxes = [(-0.38, 0, 0.38, 0.33)]


@piece('nightstand', tex=1)
def nightstand(p):
    """A bedside cupboard: one drawer, a door, a little gallery round the top."""
    W, D = 0.16, 0.28
    m, mz, b = mahogany(), mahogany('z'), brass()
    p.box(-W + 0.006, 0, 0.06, W - 0.006, D - 0.012, 0.405, mz, 0.005)
    p.box(-W - 0.004, 0, 0.402, W + 0.004, D + 0.004, 0.42, m, 0.006, 3)
    for x in (-W + 0.022, W - 0.022):
        for y in (0.025, D - 0.03):
            p.lathe([(0.010, 0), (0.015, 0.02), (0.012, 0.03), (0.020, 0.07)], mz, x, y, 12)
    p.drawer(-W + 0.016, 0.295, W - 0.016, 0.395, D - 0.012, m, b, 1, r=0.015)
    p.panel(-W + 0.016, 0.075, W - 0.016, 0.285, D - 0.002, mz, rail=0.04)
    p.knob(W - 0.042, D - 0.002, 0.19, b, 0.011)
    p.wall('front', (-W, D), (W, D), 0, 0.42, (0, 1), cut=True, snug=2, out=0.04, deep=0.1)
    p.carton('side', -W, 0, 0, W, D, 0.42, 'we', out=0.03, deep=0.1, cut=True, snug=2)
    p.top('top', -W, 0, W, D, 0.42, out=0.03, deep=0.1)
    p.boxes = [(-W, 0, W, D)]


@piece('washstand', tex=2)
def washstand(p):
    """A marble-topped washstand: tiles behind, a basin and ewer, a towel over
    the rail at the end, doors below."""
    W, D = 0.30, 0.30
    m, mz, b, mb = mahogany(), mahogany('z'), brass(), kit.marble()
    p.box(-W, 0, 0.05, W, D - 0.012, 0.50, mz, 0.006)
    p.moulding(-W, 0, W, D - 0.012, 0.03, [(0.012, 0.018), (0.005, 0.010)], m)
    for s in (-1, 1):
        p.lathe([(0.020, 0), (0.030, 0.015), (0.022, 0.035)], mz, s * (W - 0.03), D - 0.035, 14)
        x0, x1 = (-W + 0.012, -0.004) if s < 0 else (0.004, W - 0.012)
        p.panel(x0, 0.07, x1, 0.37, D, mz, rail=0.045)
        p.knob(s * 0.028, D, 0.24, b, 0.013)
    p.drawer(-W + 0.012, 0.385, W - 0.012, 0.49, D - 0.012, m, b, 2, r=0.014)
    p.box(-W - 0.018, 0, 0.498, W + 0.018, D + 0.018, 0.53, mb, 0.008, 3)
    # splashback of tiles
    p.box(-W, 0, 0.53, W, 0.022, 0.76, m, 0.005)
    tile, deco = kit.paint('tile', (0.56, 0.62, 0.58), rough=0.2, stain=0.2), kit.paint('tiledeco', (0.20, 0.34, 0.42), rough=0.2, stain=0.0)
    for i in range(5):
        for j in range(2):
            x, z = -W + 0.02 + i * 0.112, 0.54 + j * 0.105
            p.box(x + 0.003, 0.015, z + 0.003, x + 0.109, 0.027, z + 0.102, tile, 0.003)
            p.plate([(x + 0.056 + 0.030 * math.cos(a) * (1 + 0.5 * math.cos(4 * a)), z + 0.052 + 0.030 * math.sin(a) * (1 + 0.5 * math.cos(4 * a))) for a in [math.pi * k / 16 for k in range(32)]], deco, 0.029, thick=0.004, bevel=0.0005)
    china, band = kit.paint('china2', (0.70, 0.69, 0.62), rough=0.2, stain=0.15), kit.plain('band', (0.20, 0.30, 0.42), 0.25)
    bx, by = -0.07, 0.165
    p.group = 'jug'
    p.lathe([(0.06, 0), (0.065, 0.008), (0.05, 0.014), (0.10, 0.04), (0.128, 0.072), (0.134, 0.075), (0.126, 0.072), (0.09, 0.035), (0.03, 0.02), (0, 0.018)], china, bx, by, 32, base=0.53)
    p.rod([(bx + 0.130 * math.cos(a), by + 0.130 * math.sin(a), 0.604) for a in [k * math.pi / 12 for k in range(24)]], 0.005, band, closed=True)
    jx, jy = 0.205, 0.15
    p.lathe([(0.042, 0), (0.045, 0.008), (0.034, 0.016), (0.062, 0.06), (0.068, 0.095), (0.055, 0.14), (0.034, 0.175), (0.036, 0.20), (0.048, 0.225), (0.044, 0.226), (0.03, 0.20), (0, 0.19)], china, jx, jy, 28, base=0.53)
    p.rod([(jx + 0.034, jy, 0.735), (jx + 0.085, jy, 0.74), (jx + 0.095, jy, 0.69), (jx + 0.066, jy, 0.63)], 0.008, china)
    p.rod([(jx + 0.0675 * math.cos(a), jy + 0.0675 * math.sin(a), 0.62) for a in [k * math.pi / 12 for k in range(24)]], 0.005, band, closed=True)
    p.group = None
    p.box(-0.29, 0.21, 0.53, -0.22, 0.26, 0.548, kit.plain('soap', (0.56, 0.50, 0.32), 0.4), 0.008, 3)
    p.wall('front', (-W, D), (W, D), 0, 0.5, (0, 1), out=0.04, deep=0.1)
    p.carton('slab', -W - 0.018, 0, 0.5, W + 0.018, D + 0.018, 0.53, 'swet', out=0.10, deep=0.1, hide=['jug'])
    for s, mir in ((-1, False), (1, True)):
        a, b_ = (s * W, 0), (s * W, D)
        a, b_ = (b_, a) if mir else (a, b_)
        p.wall('side', a, b_, 0, 0.5, (s, 0), mirror=mir, out=0.02, deep=0.1, weight=0.8)
    p.wall('splash', (-W, 0.028), (W, 0.028), 0.53, 0.76, (0, 1), out=0.01, deep=0.1, hide=['jug'])
    p.charts['bowltop'] = dict(frame=(kit.Vector((bx, by, 0.605)), kit.Vector((1, 0, 0)), kit.Vector((0, 1, 0)), kit.Vector((0, 0, 1))), w=0.272, h=0.272, top=None, show=['jug'], out=0.02, deep=0.1)
    n, R = 6, 0.136
    ring = [(bx + R * math.cos(2 * math.pi * k / n), by + R * math.sin(2 * math.pi * k / n)) for k in range(n)]
    uv = lambda v: ((v[0] - bx) / 0.272 + 0.5, (v[1] - by) / 0.272 + 0.5)
    for q in ((0, 1, 2, 3), (0, 3, 4, 5)):
        P = [ring[i] for i in q]
        p.flat('bowltop', P, 0.602, like=[uv(v) for v in P])
    p.wall('bowl', (bx - 0.136, by), (bx + 0.136, by), 0.53, 0.606, (0, 1), cut=True, two=True, show=['jug'], out=0.2, deep=0.02)
    p.wall('bowl', (bx, by + 0.136), (bx, by - 0.136), 0.53, 0.606, (1, 0), cut=True, two=True)
    p.wall('jug', (jx - 0.07, jy), (jx + 0.105, jy), 0.53, 0.757, (0, 1), cut=True, two=True, show=['jug'], out=0.09, deep=0.1)
    p.wall('jugside', (jx, jy + 0.07), (jx, jy - 0.07), 0.53, 0.757, (1, 0), cut=True, two=True, show=['jug'], out=0.12, deep=0.1)
    p.boxes = [(-0.32, 0, 0.32, 0.32)]
