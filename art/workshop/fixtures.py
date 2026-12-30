# SPDX-License-Identifier: MIT
"""What is built in or plumbed in: hearths, the range, sinks, baths, and the
cellar's machines. The piano and the hall clock are here too."""
import math

import numpy as np

import kit
from parts import *


def fire_picture(p, state):
    """A hearth's front, 1.10 by 0.72: slate slips round a cast-iron arch, a
    basket grate, and in it what `state` says: 'cold' (laid), 'dead', or a
    flame picture 0..2."""
    W, H = 0.55, 0.72
    mb, slip = kit.marble(), kit.stone('slate', (0.17, 0.18, 0.20), rough=0.4, bump=0.2)
    ir, soot = castiron(), kit.stone('soot', (0.10, 0.085, 0.075), rough=1.0, bump=0.4)
    # pilasters with sunk panels, frieze with a carved tablet, stepped cornice
    for s in (-1, 1):
        x0, x1 = (-W, -W + 0.17) if s < 0 else (W - 0.17, W)
        p.box(x0, 0.02, 0, x1, 0.20, 0.55, mb, 0.004)
        p.box(x0 + 0.035, 0.19, 0.09, x1 - 0.035, 0.212, 0.50, mb, 0.010, 3)
        p.box(x0 - 0.0, 0.05, 0, x1 + 0.0, 0.218, 0.055, mb, 0.006)
        p.box(x0 - 0.0, 0.05, 0.535, x1 + 0.0, 0.222, 0.575, mb, 0.008)
        cx = (x0 + x1) / 2
        p.lathe([(0.036, 0), (0.036, 0.008), (0.026, 0.012), (0.022, 0.006), (0.010, 0.014), (0, 0.016)], mb, cx, 0.625, 20, axis='y', base=0.20)
    p.box(-W, 0.02, 0.55, W, 0.20, H, mb, 0.004)
    p.box(-0.20, 0.19, 0.585, 0.20, 0.214, 0.685, mb, 0.008)
    p.rod([(-0.15, 0.214, 0.66), (-0.08, 0.216, 0.615), (0, 0.216, 0.635), (0.08, 0.216, 0.615), (0.15, 0.214, 0.66)], 0.010, mb, taper=[0.6, 1, 1.3, 1, 0.6])
    p.box(-W, 0.05, H - 0.03, W, 0.232, H, mb, 0.006)
    for s in (-1, 1):
        x0, x1 = (-W + 0.17, -0.27) if s < 0 else (0.27, W - 0.17)
        p.box(x0, 0.02, 0, x1, 0.19, 0.55, slip, 0.002)
    p.box(-0.38, 0.02, 0.475, 0.38, 0.19, 0.55, slip, 0.002)
    arch = [(-0.27, 0), (-0.27, 0.36)] + [(0.27 * -math.cos(a), 0.36 + 0.10 * math.sin(a)) for a in [math.pi * k / 14 for k in range(1, 14)]] + [(0.27, 0.36), (0.27, 0)]
    outer = [(-0.285, 0), (-0.285, 0.485), (0.285, 0.485), (0.285, 0)]
    p.plate(outer, ir, 0.205, thick=0.025, bevel=0.004, holes=[[(x * 0.93, 0.004 + z * 0.955) for x, z in arch]])
    for a in [math.pi * k / 7 for k in range(1, 7)]:
        p.ball(-0.262 * math.cos(a), 0.206, 0.355 + 0.105 * math.sin(a), 0.009, ir)
    # firebox: sloping cheeks of firebrick
    p.box(-0.30, -0.10, 0, 0.30, -0.06, 0.55, soot, 0)
    p.box(-0.32, -0.08, 0, -0.245, 0.17, 0.52, soot, 0)
    p.box(0.245, -0.08, 0, 0.32, 0.17, 0.52, soot, 0)
    p.box(-0.3, -0.08, 0.47, 0.3, 0.17, 0.52, soot, 0)
    p.box(-0.3, -0.08, -0.02, 0.3, 0.2, 0.006, soot, 0)
    brick = kit.stone('firebrick', (0.24, 0.13, 0.09), rough=1.0)
    for j in range(6):
        for i in range(5):
            x = -0.26 + i * 0.115 + (j % 2) * 0.055
            p.box(x, -0.075, 0.03 + j * 0.07, x + 0.105, -0.05, 0.09 + j * 0.07, brick, 0.004)
    # basket
    lit = isinstance(state, int)
    hot = kit.glow('hotbar', (0.55, 0.16, 0.05), 1.0) if lit else ir
    for z in (0.075, 0.105, 0.135, 0.165):
        p.rod([(-0.185, 0.10, z), (0, 0.135, z), (0.185, 0.10, z)], 0.0075, hot if z < 0.15 else ir)
    for k in range(7):
        x = -0.18 + k * 0.06
        p.rod([(x, 0.115 + 0.018 * (1 - (x / 0.18) ** 2), 0.06), (x, 0.115 + 0.018 * (1 - (x / 0.18) ** 2), 0.185)], 0.007, ir)
    for s in (-1, 1):
        p.lathe([(0.016, 0), (0.010, 0.03), (0.010, 0.19), (0.018, 0.21), (0.012, 0.235), (0.020, 0.255), (0, 0.28)], brass(), s * 0.20, 0.11, 14)
    r = p.rng
    ash = kit.stone('ash', (0.33, 0.31, 0.29), rough=1.0)
    if state == 'dead':
        for k in range(16):
            p.ball(r.uniform(-0.16, 0.16), r.uniform(0.0, 0.08), 0.085 + r.uniform(0, 0.02), r.uniform(0.02, 0.035), ash, sz=0.6)
        p.lathe([(0.15, 0.0), (0.10, 0.02), (0.03, 0.035), (0, 0.036)], ash, 0.0, 0.13, 20, base=0.006, squash=(1.3, 0.4))
        for k in range(4):
            p.rod([(-0.1 + k * 0.06, 0.05, 0.11), (-0.05 + k * 0.05, 0.07, 0.125)], 0.014, soot, smooth=False)
    else:
        bark = kit.wood('bark', (0.22, 0.14, 0.09), 'x', rough=0.95, contrast=1.3) if not lit else kit.stone('charred', (0.09, 0.055, 0.045), rough=1.0)
        end = pine('y') if not lit else kit.glow('ember', (0.95, 0.42, 0.10), 1.0)
        for (x0, z0, x1, z1, y, rr) in ((-0.17, 0.115, 0.16, 0.12, 0.03, 0.036), (-0.16, 0.12, 0.17, 0.115, 0.085, 0.032), (-0.15, 0.185, 0.14, 0.18, 0.055, 0.034), (-0.12, 0.235, 0.12, 0.25, 0.05, 0.026)):
            p.rod([(x0, y, z0), ((x0 + x1) / 2, y + 0.006, (z0 + z1) / 2 + 0.004), (x1, y, z1)], rr, bark, res=5)
            for x, z, s in ((x0, z0, -1), (x1, z1, 1)):
                p.lathe([(rr * 0.86, 0), (rr * 0.8, 0.004), (0, 0.004)], end, y, z, 14, axis='x', base=x if s > 0 else x - 0.004)
        if state == 'cold':
            for k in range(14):
                x = r.uniform(-0.15, 0.13)
                p.rod([(x, r.uniform(0.0, 0.1), 0.085), (x + r.uniform(-0.05, 0.05), r.uniform(0.0, 0.1), 0.10)], 0.006, pine(), smooth=False)
        else:
            for k in range(26):
                p.ball(r.uniform(-0.17, 0.17), r.uniform(0.0, 0.11), 0.085 + r.uniform(0, 0.03), r.uniform(0.016, 0.028),
                       kit.glow('ember', (0.95, 0.42, 0.10), 1.0) if r.random() < 0.6 else kit.glow('ember2', (0.70, 0.18, 0.05), 1.0))
    p.boxes = []


def _fire(state):
    def make(p):
        fire_picture(p, state)
        p.picture = True
        p.wall('front', (-0.55, 0.2), (0.55, 0.2), 0, 0.72, (0, 1), out=0.05, deep=0.35, px=(64, 64))
        if isinstance(state, int):
            # the fire lights its own hearth
            import bpy
            for x, z, e in ((0, 0.22, 2.2), (-0.1, 0.16, 0.8), (0.1, 0.16, 0.8)):
                l = bpy.data.objects.new('Fire', bpy.data.lights.new('Fire', 'POINT'))
                l.data.energy, l.data.color, l.data.shadow_soft_size = e, (1.0, 0.45, 0.14), 0.08
                l.location = kit.B((x, 0.10, z))
                p.col.objects.link(l)
        else:                                               # enough daylight in the firebox to see what lies in it
            import bpy
            l = bpy.data.objects.new('Look', bpy.data.lights.new('Look', 'POINT'))
            l.data.energy, l.data.shadow_soft_size = 1.3, 0.10
            l.location = kit.B((0, 0.24, 0.36))
            p.col.objects.link(l)
    return make


for _n, _s in (('fire_cold', 'cold'), ('fire_dead', 'dead'), ('fire_lit', 0)):
    piece(_n, tex=1)(_fire(_s))


@piece('fireplace', tex=1)
def fireplace(p):
    """The marble chimneypiece round it: its front is the instance's own
    picture (fire_*, above), set by game/src/hearth.c."""
    fire_picture(p, 'cold')
    W, mb = 0.55, kit.marble()
    p.box(-0.62, 0, 0.72, 0.62, 0.28, 0.77, mb, 0.012, 3)
    p.box(-0.59, 0, 0.705, 0.59, 0.25, 0.725, mb, 0.006)
    st = kit.stone('hearthstone', (0.30, 0.29, 0.28))
    for k in range(4):
        p.box(-0.5 + k * 0.25 + 0.002, 0.18, 0, -0.25 + k * 0.25 - 0.002, 0.37, 0.02, st, 0.004)
    b = brass()
    # fender and irons
    for s in (-1, 1):
        p.rod([(s * 0.40, 0.21, 0.085), (s * 0.40, 0.34, 0.085)], 0.008, b, smooth=False)
        p.lathe([(0.014, 0), (0.018, 0.01), (0.008, 0.03), (0.008, 0.08), (0.016, 0.095), (0.014, 0.11), (0, 0.12)], b, s * 0.40, 0.345, 14, base=0.018)
    p.rod([(-0.40, 0.345, 0.085), (0.40, 0.345, 0.085)], 0.009, b)
    p.rod([(-0.40, 0.345, 0.032), (0.40, 0.345, 0.032)], 0.008, b)
    for k in range(19):
        x = -0.36 + k * 0.04
        p.rod([(x, 0.345, 0.03), (x, 0.345, 0.085)], 0.0045, b)
    p.wall('front', (-W, 0.2), (W, 0.2), 0, 0.72, (0, 1), inst=True, px=(2, 2), out=0.0, deep=0.3)
    p.carton('side', -W, 0, 0, W, 0.2, 0.72, 'we', out=0.03, deep=0.1)
    p.carton('shelf', -0.62, 0, 0.72, 0.62, 0.28, 0.77, 'swet', out=0.03, deep=0.1)
    p.top('hearth', -0.5, 0.2, 0.5, 0.37, 0.02, lod=4, out=0.02, deep=0.1, show=None)
    p.wall('fender', (-0.42, 0.345), (0.42, 0.345), 0, 0.14, (0, 1), cut=True, two=True, thin=True, lod=4, out=0.03, deep=0.045)
    p.boxes = [(-0.55, 0, 0.55, 0.3)]


@piece('stove', tex=3)
def stove(p):
    """A cast-iron range: two ovens, a barred firebox, a rail with a cloth on
    it, hot plates, a kettle's ring of rust, the flue behind."""
    W, D, H = 0.42, 0.42, 0.58
    ir, b, dk = castiron(), brass(), kit.plain('gap', (0.05, 0.04, 0.04), dirt=0)
    p.box(-W, 0, 0.05, W, D - 0.02, H - 0.025, ir, 0.008)
    for x in (-W + 0.05, W - 0.05):
        for y in (0.05, D - 0.06):
            p.lathe([(0.034, 0), (0.024, 0.02), (0.036, 0.055)], ir, x, y, 12)
    p.box(-W - 0.015, 0, H - 0.028, W + 0.015, D + 0.012, H, ir, 0.010, 3)
    y = D - 0.02
    def door(x0, z0, x1, z1):
        p.box(x0, y - 0.01, z0, x1, y + 0.014, z1, ir, 0.008)
        p.box(x0 + 0.03, y + 0.005, z0 + 0.03, x1 - 0.03, y + 0.020, z1 - 0.03, ir, 0.012, 3)
        p.lathe([(0.012, 0), (0.008, 0.01), (0.016, 0.02), (0.014, 0.032), (0, 0.036)], b, x1 - 0.022, (z0 + z1) / 2, 14, axis='y', base=y + 0.014)
        for z in (z0 + 0.03, z1 - 0.05):
            p.box(x0 - 0.008, y + 0.006, z, x0 + 0.022, y + 0.019, z + 0.022, ir, 0.004)
    door(-W + 0.03, 0.09, -0.09, 0.33)
    door(0.09, 0.09, W - 0.03, 0.44)
    p.box(-W + 0.03, y - 0.004, 0.35, -0.09, y + 0.012, 0.51, ir, 0.006)
    p.text('RAVEN', -0.24, y + 0.012, 0.43, 0.075, b)
    p.box(-0.075, y - 0.03, 0.09, 0.075, y + 0.002, 0.44, dk, 0)
    glowm = kit.glow('banked', (0.45, 0.13, 0.05), 0.9)
    for k in range(7):
        p.ball(p.rng.uniform(-0.05, 0.05), y - 0.012, 0.23 + p.rng.uniform(0, 0.05), 0.018, glowm)
    for k in range(8):
        z = 0.20 + k * 0.03
        p.rod([(-0.078, y + 0.008, z), (0.078, y + 0.008, z)], 0.0065, ir)
    p.box(-0.075, y - 0.01, 0.09, 0.075, y + 0.012, 0.175, ir, 0.006)
    p.ball(0, y + 0.018, 0.13, 0.012, b)
    p.rod([(-W + 0.03, D + 0.035, 0.525), (W - 0.03, D + 0.035, 0.525)], 0.010, b)
    for x in (-W + 0.05, W - 0.05):
        p.rod([(x, D - 0.02, 0.525), (x, D + 0.035, 0.525)], 0.008, b, smooth=False)
    cl = kit.cloth('teatowel', (0.60, 0.57, 0.48), stain=0.5, stripes=('z', 0.07, 0.016, (0.16, 0.24, 0.34)))
    f = folds(1.5, 0.005, 4)
    p.relief((0.16, D + 0.046, 0.532), (0.15, 0, 0), (0, 0, -0.24), lambda u, v: f(u, v) * v, cl, 20, 24)
    plate = kit.iron('plate', (0.24, 0.23, 0.23), rust=0.35, rough=0.35)
    for x, yy, r in ((-0.24, 0.24, 0.115), (0.02, 0.24, 0.095), (0.26, 0.24, 0.10)):
        p.lathe([(r + 0.012, 0), (r + 0.012, 0.004), (r + 0.006, 0.006), (r + 0.003, 0.001), (r, 0.006), (r * 0.62, 0.007), (r * 0.60, 0.002), (r * 0.57, 0.007), (0, 0.007)], plate, x, yy, 30, base=H - 0.001)
        p.box(x - 0.012, yy - 0.004, H + 0.003, x + 0.012, yy + 0.004, H + 0.0085, dk, 0)
    p.box(-W, 0, H, W, 0.03, 0.80, ir, 0.006)
    p.box(-W - 0.01, 0, 0.785, W + 0.01, 0.10, 0.805, ir, 0.006)
    for k in range(5):
        x = -0.33 + k * 0.165
        p.box(x - 0.06, 0.02, 0.63, x + 0.06, 0.038, 0.76, ir, 0.012, 3)
    p.lathe([(0.072, 0), (0.072, 0.015), (0.060, 0.02), (0.060, 1.2)], ir, 0.25, 0.08, 20, base=0.80)
    for z in (1.18, 1.62):
        p.lathe([(0.061, 0), (0.068, 0.004), (0.068, 0.03), (0.061, 0.034)], ir, 0.25, 0.08, 20, base=z)
    c = W + 0.015
    p.wall('front', (-c, D), (c, D), 0, H, (0, 1), out=0.07, deep=0.15)
    p.carton('side', -c, 0, 0, c, D, H, 'we', out=0.03, deep=0.1, weight=0.8)
    p.top('top', -c, 0, c, D + 0.01, H, out=0.02, deep=0.1)
    p.wall('back', (-c, 0.036), (c, 0.036), H, 0.805, (0, 1), out=0.02, deep=0.1, two=True)
    p.top('rack', -c, 0, c, 0.10, 0.805, out=0.01, deep=0.05, weight=0.6)
    R = 0.066
    for k in range(6):
        a = math.pi / 6 + math.pi / 3 * k
        A, B_ = (0.25 + R * math.cos(a + math.pi / 3), 0.08 + R * math.sin(a + math.pi / 3)), (0.25 + R * math.cos(a), 0.08 + R * math.sin(a))
        p.wall('pipe', A, B_, 0.80, 2.0, (math.cos(a + math.pi / 6), math.sin(a + math.pi / 6)), out=0.03, deep=0.1, px=(6, 48))
    p.boxes = [(-0.44, 0, 0.44, 0.44)]


@piece('sink', tex=2)
def sink(p):
    """A deep glazed sink on a painted cupboard: a brass swan-neck tap, a
    scrubbed drainer, a crazed tile upstand."""
    W, D = 0.35, 0.34
    pt, g, b = wardpaint(), enamel(), brass()
    p.box(-W, 0, 0.05, W, D - 0.025, 0.42, pt, 0.005)
    p.box(-W + 0.02, 0, 0, W - 0.02, D - 0.05, 0.06, kit.plain('gap', (0.05, 0.04, 0.04), dirt=0), 0)
    for s in (-1, 1):
        x0, x1 = (-W + 0.012, -0.004) if s < 0 else (0.004, W - 0.012)
        p.panel(x0, 0.065, x1, 0.40, D - 0.012, pt, rail=0.05)
        p.knob(s * 0.032, D - 0.012, 0.25, b, 0.014)
    # the basin: a thick-walled trough
    z0, z1, t = 0.405, 0.58, 0.032
    p.group = 'basin'
    for x0, y0, x1, y1 in ((-W - 0.004, 0.012, W + 0.004, 0.012 + t), (-W - 0.004, D - t, W + 0.004, D + 0.004), (-W - 0.004, 0.012, -W + t, D), (W - t, 0.012, W + 0.004, D)):
        p.box(x0, y0, z0, x1, y1, z1, g, 0.012, 3)
    p.box(-W + 0.01, 0.02, z0, W - 0.01, D - 0.01, z0 + 0.03, g, 0)
    rust = kit.plain('ruststain', (0.36, 0.21, 0.11), dirt=0.2)
    p.lathe([(0.030, 0), (0.026, 0.004), (0.016, 0.003), (0, 0.002)], b, 0.02, 0.17, 18, base=z0 + 0.03)
    p.lathe([(0.05, 0), (0, 0.0012)], rust, 0.03, 0.19, 18, base=z0 + 0.030, squash=(0.8, 1.6))
    p.group = 'tap'
    p.box(-0.15, 0.0, 0.58, 0.15, 0.02, 0.70, g, 0.006)
    for s in (-1, 1):
        p.rod([(s * 0.07, 0.015, 0.655), (s * 0.07, 0.055, 0.655)], 0.010, b, smooth=False)
        p.rod([(s * 0.07 - 0.028, 0.055, 0.675), (s * 0.07 + 0.028, 0.055, 0.675)], 0.0065, b, smooth=False)
        p.rod([(s * 0.07, 0.055, 0.64), (s * 0.07, 0.055, 0.685)], 0.009, b, smooth=False)
        p.ball(s * 0.07, 0.055, 0.69, 0.010, g)
    p.rod([(-0.07, 0.045, 0.655), (0.07, 0.045, 0.655)], 0.010, b, smooth=False)
    p.rod([(0, 0.045, 0.655), (0, 0.045, 0.74), (0, 0.06, 0.785), (0, 0.11, 0.785), (0, 0.13, 0.74), (0, 0.13, 0.71)], 0.011, b)
    p.group = None
    c = W + 0.004
    p.wall('front', (-c, D), (c, D), 0, z1, (0, 1), out=0.05, deep=0.1)
    p.carton('side', -c, 0.0, 0, c, D, z1, 'we', out=0.03, deep=0.1, weight=0.8)
    p.top('top', -c, 0.0, c, D + 0.002, z1, out=0.01, deep=0.3, hide=['tap'], weight=1.2)
    p.wall('tapf', (-0.15, 0.052), (0.15, 0.052), z1, 0.80, (0, 1), cut=True, two=True, thin=True, show=['tap'], out=0.1, deep=0.06)
    p.wall('taps', (0, 0.0), (0, 0.15), z1, 0.80, (-1, 0), cut=True, two=True, thin=True, show=['tap'], out=0.02, deep=0.03)
    p.boxes = [(-0.35, 0, 0.35, 0.34)]


@piece('bathtub', tex=3)
def bathtub(p):
    """A roll-top bath on claw feet, stained under the taps, dark water in
    the bottom."""
    e, b = enamel(), brass()
    ink = kit.paint('bathout', (0.20, 0.27, 0.29), rough=0.4, chips=0.3, under=(0.36, 0.34, 0.31), stain=0.3)
    RX, RY, H = 0.34, 0.62, 0.50
    N = 48
    def ring(k, z, sx, sy, dy=0.0):
        a = 2 * math.pi * k / N
        c, s = math.cos(a), math.sin(a)
        q = 0.8                                            # squarer than an oval
        return (sx * abs(c) ** q * (1 if c > 0 else -1), dy + sy * abs(s) ** q * (1 if s > 0 else -1), z)
    def shell(rows, mat, smooth=70):
        V = [ring(k, *r) for r in rows for k in range(N)]
        F = [(i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k) for i in range(len(rows) - 1) for k in range(N)]
        return V, F, mat, smooth
    p.group = 'out'
    p.mesh(*shell([(0.10, 0.17, 0.42), (0.11, 0.215, 0.475), (0.16, 0.262, 0.535), (0.28, 0.295, 0.572), (0.40, 0.305, 0.585), (0.47, 0.312, 0.592)], ink))
    p.group = 'in'
    V, F, m_, sm = shell([(0.47, 0.303, 0.583), (0.40, 0.292, 0.572), (0.28, 0.28, 0.556), (0.19, 0.245, 0.515), (0.155, 0.19, 0.44)], e)
    p.mesh(V, F, m_, sm, inside=True)
    water = kit.plain('darkwater', (0.07, 0.10, 0.10), 0.06, 1.0, dirt=0)
    p.mesh([ring(k, 0.30, 0.283, 0.558) for k in range(N)], [tuple(range(N))], water)
    p.group = 'rim'
    p.rod([ring(k, H - 0.022, 0.316, 0.597) for k in range(N)], 0.024, e, closed=True)
    p.group = 'out'
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.205, sy * 0.40
            p.rod([(x * 0.86, y * 0.94, 0.20), (x * 1.10, y * 1.02, 0.15), (x * 1.16, y * 1.05, 0.085), (x * 1.04, y * 1.02, 0.045), (x * 1.18, y * 1.06, 0.022)], 0.026, b, taper=[1.5, 1.2, 0.8, 0.8, 1.3])
            p.ball(x * 1.20, y * 1.065, 0.022, 0.026, b)
    p.group = 'tap'
    for s in (-1, 1):
        x = s * 0.075
        p.rod([(x, -RY + 0.015, H - 0.12), (x, -RY + 0.01, H + 0.05)], 0.013, b, smooth=False)
        p.rod([(x, -RY + 0.01, H + 0.05), (x, -RY + 0.045, H + 0.055), (x, -RY + 0.09, H + 0.045), (x, -RY + 0.10, H + 0.015)], 0.012, b)
        p.rod([(x - 0.03, -RY + 0.01, H + 0.085), (x + 0.03, -RY + 0.01, H + 0.085)], 0.007, b, smooth=False)
        p.rod([(x, -RY + 0.01, H + 0.04), (x, -RY + 0.01, H + 0.092)], 0.010, b, smooth=False)
    # light: eight sides leaning out to the rim, the rim, the inside, the water
    n = 8
    def corner(k, rx, ry):
        a = 2 * math.pi * k / n + math.pi / 8
        return (rx * math.cos(a), ry * math.sin(a))
    from mathutils import Vector
    lo, hi = (0.255, 0.50), (0.352, 0.655)
    for k in range(n):
        a0, b0, a1, b1 = corner(k + 1, *lo), corner(k, *lo), corner(k + 1, *hi), corner(k, *hi)
        P = [Vector((*a0, 0.09)), Vector((*b0, 0.09)), Vector((*b1, H - 0.01)), Vector((*a1, H - 0.01))]
        nn = (P[1] - P[0]).cross(P[3] - P[0])
        if nn.dot(Vector((P[0].x + P[1].x, P[0].y + P[1].y, 0))) < 0:
            nn = -nn
        # which side it is by symmetry: end, corner or long side
        kind = {0: 'cor', 1: 'end', 2: 'cor', 3: 'lng', 4: 'cor', 5: 'end', 6: 'cor', 7: 'lng'}[k]
        first = 'o' + kind not in p.charts
        p.poly('o' + kind, P, nn, like=None if first else p.charts['o' + kind]['uv0'], show=['out', 'rim'], out=0.06, deep=0.4)
        if first:
            p.charts['o' + kind]['uv0'] = p.faces[-1]['uv']
        r0, r1 = (0.348, 0.648), (0.292, 0.575)
        A, B_, C, Dd = corner(k, *r0), corner(k + 1, *r0), corner(k + 1, *r1), corner(k, *r1)
        first = 'r' + kind not in p.charts
        p.flat('r' + kind, [A, B_, C, Dd], H, like=None if first else p.charts['r' + kind]['uv0'], show=['rim'], out=0.02, deep=0.05, up=True, weight=0.7)
        if first:
            p.charts['r' + kind]['uv0'] = p.faces[-1]['uv']
        w0, w1 = r1, (0.27, 0.545)
        A, B_, C, Dd = corner(k, *w0), corner(k + 1, *w0), corner(k + 1, *w1), corner(k, *w1)
        P = [Vector((*Dd, 0.30)), Vector((*C, 0.30)), Vector((*B_, H - 0.005)), Vector((*A, H - 0.005))]
        nn = (P[1] - P[0]).cross(P[3] - P[0])
        if nn.dot(Vector((P[0].x + P[1].x, P[0].y + P[1].y, 0))) > 0:
            nn = -nn
        first = 'i' + kind not in p.charts
        p.poly('i' + kind, P, nn, like=None if first else p.charts['i' + kind]['uv0'], show=['in'], out=0.06, deep=0.3, weight=0.8)
        if first:
            p.charts['i' + kind]['uv0'] = p.faces[-1]['uv']
    L = [corner(k, 0.27, 0.545) for k in range(n)]
    w, h = 2 * 0.27, 2 * 0.545
    p.charts['water'] = dict(frame=(Vector((0, 0, 0.30)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), w=w, h=h, top=None, out=0.05, deep=0.1, weight=0.6, hide=['tap'])
    uv = lambda v: (min(1, max(0, v[0] / w + 0.5)), min(1, max(0, v[1] / h + 0.5)))
    for q in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)):
        P = [L[i] for i in q]
        p.flat('water', P, 0.30, like=[uv(v) for v in P])
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.wall('foot', (sx * 0.17, sy * 0.40), (sx * 0.27, sy * 0.43), 0, 0.14, (-sy, sx * 3), cut=True, two=True, thin=True, show=['out'], out=0.05, deep=0.10)
    p.wall('taps', (-0.12, -RY + 0.03), (0.12, -RY + 0.03), H - 0.01, H + 0.105, (0, 1), cut=True, two=True, thin=True, show=['tap'], out=0.10, deep=0.15)
    near = p.faces
    p.far = (3.0, [f for f in near if f['key'][0] == 'o' or f['key'] == 'taps'] )
    far, p.faces = p.far[1], []
    Q = [corner(k, 0.348, 0.648) for k in range(n)]
    w, h = 0.70, 1.30
    p.charts['lid'] = dict(frame=(Vector((0, 0, H)), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))), w=w, h=h, top=None, out=0.05, deep=0.4, weight=0.4, hide=['tap'])
    uv = lambda v: (min(1, max(0, v[0] / w + 0.5)), min(1, max(0, v[1] / h + 0.5)))
    for q in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)):
        P = [Q[i] for i in q]
        p.flat('lid', P, H, like=[uv(v) for v in P])
    p.far = (3.0, far + p.faces)
    p.faces = near
    p.boxes = [(-0.34, -0.62, 0.34, 0.62)]
