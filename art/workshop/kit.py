# SPDX-License-Identifier: MIT
"""The workshop's bench: build a piece twice in Blender, bake the first onto
the second.

A Piece holds a detailed model (any number of polygons: bevels, turnings,
folds, carving) and the light one the cartridge draws (at most 64 faces).
Each light face looks at the detailed model straight on, through a camera of
its own, and keeps what it sees as its picture. Where it sees nothing the
picture has a hole, if the face is allowed any (cut=True), which is how a
chair back of two triangles gets its spindles.

Units are the game's: tiles of 1.5 m, x east, y south, z up; a piece that
stands against a wall has its back on y = 0 and faces +y. Colours are sRGB
0..1, as they come out on the cartridge in full light.
"""
import math
import random

import bpy                  # (first: it brings the two below)
import bmesh
import numpy as np
from mathutils import Matrix, Vector

SS = 5                      # samples a texel is rendered from, each way
SPP = 12                    # and Cycles samples for each of those
TILE = 64


def B(p):
    """Game coordinates to Blender's (whose y runs the other way)."""
    return Vector((p[0], -p[1], p[2]))


def srgb(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'
    c.samples = SPP
    c.use_adaptive_sampling = False
    c.use_denoising = False
    c.max_bounces = 3
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transparent_max_bounces = 24
    c.seed = 3
    c.pixel_filter_type = 'BOX'
    s.render.film_transparent = True
    s.render.use_persistent_data = True
    s.view_settings.view_transform = 'Standard'
    s.view_settings.look = 'None'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    s.render.image_settings.color_depth = '16'
    # a soft sky: brighter above, so that ledges catch light and undersides
    # do not; a flat white face looking out sideways gets 0.52 of its light here
    w = s.world = bpy.data.worlds.new('Workshop')
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    out, bg = n.new('ShaderNodeOutputWorld'), n.new('ShaderNodeBackground')
    tc, sep, ramp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = -1, 1
    ramp.inputs['To Min'].default_value, ramp.inputs['To Max'].default_value = 0.26, 0.78
    l.new(tc.outputs['Generated'], sep.inputs[0])
    l.new(sep.outputs['Z'], ramp.inputs['Value'])
    l.new(ramp.outputs[0], bg.inputs['Strength'])
    l.new(bg.outputs[0], out.inputs[0])
    sun = bpy.data.objects.new('Key', bpy.data.lights.new('Key', 'SUN'))
    sun.data.angle = math.radians(14)
    s.collection.objects.link(sun)
    cam = bpy.data.objects.new('Easel', bpy.data.cameras.new('Easel'))
    cam.data.type = 'ORTHO'
    cam.data.sensor_fit = 'HORIZONTAL'
    s.collection.objects.link(cam)
    s.camera = cam
    MATS.clear()
    return s


# -------------------------------------------------------------- materials
MATS = {}


def material(name, build):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    build(m, n, l)
    # a camera that starts inside a solid looks out through its far skin
    out = next(k for k in n if k.type == 'OUTPUT_MATERIAL')
    was = out.inputs[0].links[0].from_socket
    geo, eye, both = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeLightPath'), n.new('ShaderNodeMath')
    both.operation = 'MULTIPLY'
    l.new(geo.outputs['Backfacing'], both.inputs[0])
    l.new(eye.outputs['Is Camera Ray'], both.inputs[1])
    clear, mix = n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader')
    l.new(both.outputs[0], mix.inputs[0])
    l.new(was, mix.inputs[1])
    l.new(clear.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])
    MATS[name] = m
    return m


def _bsdf(n, rough, metal=0.0, spec=0.35):
    b = n.get('Principled BSDF')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    return b


def _noise(n, l, vec, scale, detail=3.0, rough=0.55, stretch=None, dist=0.0):
    if stretch:
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = stretch
        l.new(vec, mp.inputs[0])
        vec = mp.outputs[0]
    t = n.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = scale
    t.inputs['Detail'].default_value = detail
    t.inputs['Roughness'].default_value = rough
    t.inputs['Distortion'].default_value = dist
    l.new(vec, t.inputs['Vector'])
    return t.outputs[0]


def _ramp(n, l, fac, stops):
    r = n.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(0.5)
    for el, (p, c) in zip(e, stops):
        el.position = p
        el.color = (*srgb(c), 1) if len(c) == 3 else c
    l.new(fac, r.inputs[0])
    return r.outputs[0]


def _mix(n, l, a, b, fac, mode='MIX'):
    m = n.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = mode
    for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
        if hasattr(v, 'links'):
            l.new(v, sock)
        else:
            sock.default_value = v if not isinstance(v, tuple) else (*srgb(v), 1)
    return m.outputs[2]


def _dirt(n, l, col, amount, dist, tone=0.25):
    """Darkens where the surface is shut in: seams, corners, under ledges."""
    ao = n.new('ShaderNodeAmbientOcclusion')
    ao.samples = 6
    ao.inputs['Distance'].default_value = dist
    r = n.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.25, 0.85
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = amount, 0
    l.new(ao.outputs['AO'], r.inputs['Value'])
    dark = n.new('ShaderNodeMix')
    dark.data_type, dark.blend_type = 'RGBA', 'MULTIPLY'
    dark.inputs[7].default_value = (tone, tone, tone, 1)
    l.new(r.outputs[0], dark.inputs[0])
    l.new(col, dark.inputs[6])
    return dark.outputs[2]


def _bump(n, l, b, h, strength, dist):
    k = n.new('ShaderNodeBump')
    k.inputs['Strength'].default_value = strength
    k.inputs['Distance'].default_value = dist
    l.new(h, k.inputs['Height'])
    l.new(k.outputs[0], b.inputs['Normal'])


def _pos(n):
    return n.new('ShaderNodeNewGeometry').outputs['Position']


def shades(c, lo=0.6, hi=1.4):
    return tuple(v * lo for v in c), tuple(min(1, v * hi) for v in c)


def wood(name, c, grain='x', rough=0.38, contrast=1.0, wear=0.0, dirt=0.75, scale=1.0):
    """Polished timber, the grain along x, y or z."""
    def build(m, n, l):
        b = _bsdf(n, rough, spec=0.45)
        v = _pos(n)
        st = {'x': (0.16, 1, 1), 'y': (1, 0.16, 1), 'z': (1, 1, 0.16)}[grain]
        lo, hi = shades(c, 1 - 0.46 * contrast, 1 + 0.42 * contrast)
        g = _noise(n, l, v, 17 * scale, 5, 0.62, st, 0.6)
        col = _ramp(n, l, g, [(0.30, lo), (0.52, c), (0.72, hi)])
        cloud = _noise(n, l, v, 3.1, 2)
        col = _mix(n, l, col, tuple(x * 0.62 for x in c), _ramp(n, l, cloud, [(0.42, (0, 0, 0, 1)), (0.75, (0.55, 0.55, 0.55, 1))]))
        if wear:
            pale = tuple(min(1, x * 1.5 + 0.12) for x in c)
            w = _noise(n, l, v, 9, 6, 0.7)
            col = _mix(n, l, col, pale, _ramp(n, l, w, [(0.66 - 0.2 * wear, (0, 0, 0, 1)), (0.74, (0.75, 0.75, 0.75, 1))]))
        l.new(_dirt(n, l, col, dirt, 0.05), b.inputs['Base Color'])
        _bump(n, l, b, g, 0.16, 0.01)
    return material(name, build)


def paint(name, c, rough=0.5, chips=0.0, under=(0.30, 0.20, 0.13), dirt=0.6, stain=0.35, stains=(0.35, 0.27, 0.16)):
    """Paint or enamel, chipped down to what is under it and stained."""
    def build(m, n, l):
        b = _bsdf(n, rough, spec=0.4)
        v = _pos(n)
        a = _noise(n, l, v, 4.2, 4)
        lo, hi = shades(c, 0.84, 1.1)
        col = _ramp(n, l, a, [(0.3, lo), (0.7, hi)])
        if stain:
            s = _noise(n, l, v, 5.5, 5, 0.6, (1, 1, 0.35))
            col = _mix(n, l, col, stains, _ramp(n, l, s, [(0.56, (0, 0, 0, 1)), (0.74, (stain,) * 3 + (1,))]))
        if chips:
            k = _noise(n, l, v, 13, 6, 0.68)
            t = 0.74 - 0.22 * chips
            mask = _ramp(n, l, k, [(t, (0, 0, 0, 1)), (t + 0.025, (1, 1, 1, 1))])
            col = _mix(n, l, col, under, mask)
        l.new(_dirt(n, l, col, dirt, 0.06, 0.35), b.inputs['Base Color'])
        _bump(n, l, b, a, 0.05, 0.01)
    return material(name, build)


def cloth(name, c, rough=0.9, weave=0.25, dirt=0.7, stain=0.0, stains=(0.35, 0.22, 0.12), sheen=0.0, stripes=None):
    def build(m, n, l):
        b = _bsdf(n, rough, spec=0.1)
        v = _pos(n)
        a = _noise(n, l, v, 6, 3)
        lo, hi = shades(c, 0.85, 1.12)
        col = _ramp(n, l, a, [(0.3, lo), (0.7, hi)])
        if stripes:
            axis, per, wdt, sc = stripes
            sep, mt = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath')
            l.new(v, sep.inputs[0])
            mt.operation = 'PINGPONG'
            mt.inputs[1].default_value = per / 2
            l.new(sep.outputs['XYZ'.index(axis.upper())], mt.inputs[0])
            lt = n.new('ShaderNodeMath')
            lt.operation = 'LESS_THAN'
            lt.inputs[1].default_value = wdt / 2
            l.new(mt.outputs[0], lt.inputs[0])
            col = _mix(n, l, col, sc, lt.outputs[0])
        if stain:
            s = _noise(n, l, v, 3.2, 5, 0.6)
            col = _mix(n, l, col, stains, _ramp(n, l, s, [(0.54, (0, 0, 0, 1)), (0.66, (stain,) * 3 + (1,))]))
        l.new(_dirt(n, l, col, dirt, 0.05, 0.3), b.inputs['Base Color'])
        if sheen:
            b.inputs['Sheen Weight'].default_value = sheen
            b.inputs['Sheen Tint'].default_value = (*srgb(tuple(min(1, x * 1.8 + 0.1) for x in c)), 1)
        _bump(n, l, b, _noise(n, l, v, 90, 2), weave, 0.004)
    return material(name, build)


def metal(name, c, rough=0.36, tarnish=0.5, dark=(0.10, 0.08, 0.05), dirt=0.8, grain=9):
    """Brass, copper, pewter: bright where rubbed, dark in the hollows. (Drawn
    as a glossy paint rather than a mirror: there is no room to reflect.)"""
    def build(m, n, l):
        b = _bsdf(n, rough, 0.35, 0.9)
        v = _pos(n)
        a = _noise(n, l, v, grain, 4)
        lo, hi = shades(c, 0.62, 1.3)
        col = _ramp(n, l, a, [(0.28, lo), (0.5, c), (0.72, hi)])
        if tarnish:
            k = _noise(n, l, v, grain * 0.7, 5, 0.6)
            col = _mix(n, l, col, dark, _ramp(n, l, k, [(0.5, (0, 0, 0, 1)), (0.75, (tarnish,) * 3 + (1,))]))
        l.new(_dirt(n, l, col, dirt, 0.03, 0.2), b.inputs['Base Color'])
    return material(name, build)


def iron(name='iron', c=(0.17, 0.17, 0.18), rust=0.5, rough=0.5, rustc=(0.36, 0.17, 0.08), dirt=0.7):
    def build(m, n, l):
        b = _bsdf(n, rough, 0.2, 0.7)
        v = _pos(n)
        a = _noise(n, l, v, 8, 4)
        lo, hi = shades(c, 0.7, 1.45)
        col = _ramp(n, l, a, [(0.3, lo), (0.7, hi)])
        if rust:
            k = _noise(n, l, v, 5, 6, 0.65)
            t = 0.72 - 0.22 * rust
            col = _mix(n, l, col, rustc, _ramp(n, l, k, [(t, (0, 0, 0, 1)), (t + 0.10, (0.85, 0.85, 0.85, 1))]))
        l.new(_dirt(n, l, col, dirt, 0.04, 0.3), b.inputs['Base Color'])
        _bump(n, l, b, a, 0.12, 0.01)
    return material(name, build)


def marble(name='marble', c=(0.63, 0.61, 0.56), vein=(0.30, 0.29, 0.31), dirt=0.6, scale=1.0):
    def build(m, n, l):
        b = _bsdf(n, 0.3, spec=0.5)
        v = _pos(n)
        base = _noise(n, l, v, 3 * scale, 4)
        lo, hi = shades(c, 0.82, 1.12)
        col = _ramp(n, l, base, [(0.3, lo), (0.7, hi)])
        w = n.new('ShaderNodeTexWave')
        w.inputs['Scale'].default_value = 1.3 * scale
        w.inputs['Distortion'].default_value = 11
        w.inputs['Detail'].default_value = 4
        w.inputs['Detail Scale'].default_value = 1.6
        w.wave_profile = 'SIN'
        w.bands_direction = 'DIAGONAL'
        l.new(v, w.inputs['Vector'])
        col = _mix(n, l, col, vein, _ramp(n, l, w.outputs[1], [(0.0, (0.85, 0.85, 0.85, 1)), (0.07, (0, 0, 0, 1))]))
        l.new(_dirt(n, l, col, dirt, 0.07, 0.35), b.inputs['Base Color'])
    return material(name, build)


def stone(name='stone', c=(0.40, 0.39, 0.36), dirt=0.8, rough=0.85, bump=0.5):
    def build(m, n, l):
        b = _bsdf(n, rough, spec=0.2)
        v = _pos(n)
        a = _noise(n, l, v, 11, 6, 0.65)
        lo, hi = shades(c, 0.66, 1.3)
        col = _ramp(n, l, a, [(0.28, lo), (0.72, hi)])
        l.new(_dirt(n, l, col, dirt, 0.06, 0.25), b.inputs['Base Color'])
        _bump(n, l, b, a, bump, 0.02)
    return material(name, build)


def plain(name, c, rough=0.6, spec=0.3, dirt=0.5, metallic=0.0):
    def build(m, n, l):
        b = _bsdf(n, rough, metallic, spec)
        rgb = n.new('ShaderNodeRGB')
        rgb.outputs[0].default_value = (*srgb(c), 1)
        l.new(_dirt(n, l, rgb.outputs[0], dirt, 0.04, 0.3) if dirt else rgb.outputs[0], b.inputs['Base Color'])
    return material(name, build)


def glow(name, c, strength=1.0):
    def build(m, n, l):
        n.clear()
        o, e = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeEmission')
        e.inputs[0].default_value = (*srgb(c), 1)
        e.inputs[1].default_value = strength
        l.new(e.outputs[0], o.inputs[0])
    return material(name, build)


def picture(name, rgb, rough=0.6):
    """A painted surface: an array (h, w, 3) laid over the object's UVs."""
    def build(m, n, l):
        h, w = rgb.shape[:2]
        im = bpy.data.images.new(name, w, h, alpha=False)
        px = np.ones((h, w, 4), np.float32)
        px[..., :3] = rgb[::-1]
        im.pixels.foreach_set(px.ravel())
        im.pack()
        t = n.new('ShaderNodeTexImage')
        t.image = im
        b = _bsdf(n, rough, spec=0.2)
        l.new(_dirt(n, l, t.outputs[0], 0.5, 0.04, 0.35), b.inputs['Base Color'])
    return material(name, build)


# ---------------------------------------------------------------- shapes
class Piece:
    """One piece of furniture: detailed objects (self.hi) and light faces."""

    def __init__(self, name, tex=1, dens=150, shade=0):
        self.name, self.tex, self.dens, self.shade = name, tex, dens, shade
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)
        self.faces, self.charts = [], {}
        self.boxes, self.solid, self.half, self.ceiling, self.occlude = [], True, False, False, True
        self.far = None
        self.picture = False            # only its picture is wanted (a door's leaf, a hearth's front), no model
        self.sprite = None              # or that at a size of its own (items.py): texels
        self.group = None               # what new objects belong to (chart(show=...) picks by it)
        self.rng = random.Random(name)

    # ---- detailed objects
    def add(self, me, mat, matrix=None, smooth=None, bevel=0, seg=2, sub=0):
        o = bpy.data.objects.new(me.name, me)
        if mat is not None and not me.materials:
            me.materials.append(mat)
        if matrix is not None:
            o.matrix_world = matrix
        self.col.objects.link(o)
        o['group'] = self.group or ''
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL')
            b.width, b.segments, b.limit_method, b.angle_limit = bevel, seg, 'ANGLE', math.radians(40)
            b.harden_normals = False
        if sub:
            b = o.modifiers.new('Smooth', 'SUBSURF')
            b.levels = b.render_levels = sub
        if smooth is not None:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(smooth))
        return o

    def mesh(self, verts, faces, mat, smooth=None, bevel=0, seg=2, sub=0, inside=False):
        """From game coordinates; the faces' sides are worked out (inside: a
        vessel's lining, seen from within)."""
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([B(v) for v in verts], [], faces)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if inside:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        return self.add(me, mat, None, smooth, bevel, seg, sub)

    def box(self, x0, y0, z0, x1, y1, z1, mat, bevel=0.006, seg=2, turn=0, tip=None, sub=0):
        """turn: degrees about its own upright; tip: (axis, degrees) about its middle."""
        c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]
        # (a hair off: two boards whose faces fall in one plane would fight over it)
        hx, hy, hz = (abs(b - a) / 2 + self.rng.uniform(0, 0.0007) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
        me = bpy.data.meshes.new(self.name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2)
        for v in bm.verts:
            v.co = Vector((v.co.x * hx, v.co.y * hy, v.co.z * hz))
        bm.to_mesh(me)
        bm.free()
        M = Matrix.Translation(B(c))
        if turn:
            M = M @ Matrix.Rotation(math.radians(-turn), 4, 'Z')
        if tip:
            M = M @ Matrix.Rotation(math.radians(tip[1]), 4, tip[0].upper())
        return self.add(me, mat, M, None, min(bevel, 0.98 * min(hx, hy, hz)), seg, sub)

    def lathe(self, profile, mat, cx=0.0, cy=0.0, n=24, smooth=38, axis='z', base=0.0, squash=(1, 1)):
        """A turning: profile [(radius, height), ...], bottom to top."""
        V, F = [], []
        for r, z in profile:
            for k in range(n):
                a = 2 * math.pi * (k + 0.5) / n
                p = (max(r, 1e-4) * math.cos(a) * squash[0], max(r, 1e-4) * math.sin(a) * squash[1], z)
                V.append({'z': (cx + p[0], cy + p[1], base + p[2]), 'x': (base + p[2], cx + p[0], cy + p[1]),
                          'y': (cx + p[0], base + p[2], cy + p[1])}[axis])
        m = len(profile)
        for i in range(m - 1):
            for k in range(n):
                F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
        F += [tuple(range(n)), tuple((m - 1) * n + k for k in range(n))]
        return self.mesh(V, F, mat, smooth)

    def ball(self, x, y, z, r, mat, sx=1, sy=1, sz=1, n=16):
        me = bpy.data.meshes.new(self.name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=1)
        bm.to_mesh(me)
        bm.free()
        return self.add(me, mat, Matrix.Translation(B((x, y, z))) @ Matrix.Diagonal((r * sx, r * sy, r * sz, 1)), 60)

    def rod(self, pts, r, mat, res=3, smooth=True, closed=False, taper=None):
        """A round bar along a line of points."""
        cu = bpy.data.curves.new(self.name, 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth, cu.bevel_resolution = r, res
        cu.use_fill_caps = True
        sp = cu.splines.new('NURBS' if smooth and len(pts) > 2 else 'POLY')
        sp.points.add(len(pts) - 1)
        for q, p in zip(sp.points, pts):
            q.co = (*B(p), 1)
        if taper:
            for q, t in zip(sp.points, taper):
                q.radius = t
        sp.use_cyclic_u = closed
        if sp.type == 'NURBS':
            sp.use_endpoint_u = not closed
            sp.order_u = 3
            cu.resolution_u = 6
        cu.materials.append(mat)
        o = bpy.data.objects.new(self.name, cu)
        self.col.objects.link(o)
        o['group'] = self.group or ''
        return o

    def plate(self, outline, mat, at, facing='s', thick=0.02, bevel=0.004, holes=()):
        """A flat outline [(across, up)] cut from a board: facing 's' (across is
        x, at = its front's y), 'e' (across is y, at = x) or 't' (x and y, at = z)."""
        cu = bpy.data.curves.new(self.name, 'CURVE')
        cu.dimensions = '2D'
        cu.fill_mode = 'BOTH'
        cu.extrude = max(thick / 2 - bevel, 0.0005)
        cu.bevel_depth, cu.bevel_resolution = bevel, 2
        for ring in (outline, *holes):
            sp = cu.splines.new('POLY')
            sp.points.add(len(ring) - 1)
            for q, p in zip(sp.points, ring):
                q.co = (p[0], p[1], 0, 1)
            sp.use_cyclic_u = True
        cu.materials.append(mat)
        o = bpy.data.objects.new(self.name, cu)
        d = thick / 2
        if facing == 's':
            U, V, N, O = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)), B((0, at - d, 0))
        elif facing == 'e':
            U, V, N, O = Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((-1, 0, 0)), B((at - d, 0, 0))
        else:
            U, V, N, O = Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, -1)), B((0, 0, at - d))
        o.matrix_world = Matrix(((U.x, V.x, N.x, O.x), (U.y, V.y, N.y, O.y), (U.z, V.z, N.z, O.z), (0, 0, 0, 1)))
        self.col.objects.link(o)
        o['group'] = self.group or ''
        return o

    def relief(self, O, U, V, fn, mat, nu=48, nv=48, smooth=80, uv=False):
        """A sheet from O along U and V (game vectors), pushed out along
        U x V by fn(u, v) with u, v in 0..1 (arrays): cushions, folds, carving."""
        O, U, V = (np.array(a, float) for a in (O, U, V))
        N = np.cross(U, V)
        N /= np.linalg.norm(N)
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
        h = fn(u, v)
        off = h if isinstance(h, tuple) else (h, 0, 0)
        P = O + u[..., None] * U + v[..., None] * V + np.asarray(off[0])[..., None] * N
        if isinstance(h, tuple):
            P = P + np.asarray(off[1] * np.ones_like(u))[..., None] * U + np.asarray(off[2] * np.ones_like(u))[..., None] * V
        P = P.reshape(-1, 3)
        F = [((j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1, j * (nu + 1) + i) for j in range(nv) for i in range(nu)]      # (y runs the other way in Blender)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([B(p) for p in P], [], F)
        if uv:
            lay = me.uv_layers.new(name='Paint')
            uu, vv = u.ravel(), 1 - v.ravel()           # (a picture's first row is at O)
            for lp in me.loops:
                lay.data[lp.index].uv = (uu[lp.vertex_index], vv[lp.vertex_index])
        return self.add(me, mat, None, smooth)

    def text(self, s, x, y, z, size, mat, facing='s', thick=0.002):
        cu = bpy.data.curves.new(self.name, 'FONT')
        cu.body, cu.size, cu.extrude = s, size, thick
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        cu.materials.append(mat)
        o = bpy.data.objects.new(self.name, cu)
        o.matrix_world = Matrix.Translation(B((x, y, z))) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if facing == 's' else Matrix())
        self.col.objects.link(o)
        o['group'] = self.group or ''
        return o

    def drape(self, mat, size, at, z, frames=70, n=70, stiff=1.0, group=None, seed=0, pin=None):
        """A sheet let fall over whatever is already there (Blender's cloth
        simulation), then kept as a plain mesh. The things under it stay to
        hold it up, out of sight."""
        s = bpy.context.scene
        floor = bpy.data.objects.new('Floor', bpy.data.meshes.new('Floor'))
        floor.data.from_pydata([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [], [(0, 1, 2, 3)])
        s.collection.objects.link(floor)
        under = [o for o in self.col.objects] + [floor]
        for o in under:
            c = o.modifiers.new('Collision', 'COLLISION')
            o.collision.thickness_outer = 0.012
            o.collision.cloth_friction = 12
        me = bpy.data.meshes.new(self.name)
        rng = np.random.default_rng(seed)
        W, D = size
        V = [B((at[0] - W / 2 + W * i / n, at[1] - D / 2 + D * j / n, z + 0.004 * rng.random())) for j in range(n + 1) for i in range(n + 1)]
        me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)])
        o = self.add(me, mat)
        c = o.modifiers.new('Cloth', 'CLOTH')
        c.settings.quality = 8
        c.settings.mass = 0.25
        c.settings.tension_stiffness = c.settings.compression_stiffness = 12 * stiff
        c.settings.bending_stiffness = 0.25 * stiff
        c.settings.air_damping = 1.2
        c.collision_settings.distance_min = 0.006
        c.collision_settings.use_self_collision = True
        c.collision_settings.self_distance_min = 0.006
        c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
        s.frame_start, s.frame_end = 1, frames
        for f in range(1, frames + 1):
            s.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        out = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bpy.data.objects.remove(o)
        s.frame_set(1)
        for u in under[:-1]:
            u.modifiers.remove(u.modifiers['Collision'])
            u['group'] = 'under'
            u.hide_render = True
        bpy.data.objects.remove(floor)
        self.group = group
        o = self.add(out, mat, smooth=180, sub=1)
        so = o.modifiers.new('Thick', 'SOLIDIFY')
        so.thickness = 0.004
        return o

    # ---- joinery
    def panel(self, x0, z0, x1, z1, y, mat, rail=0.05, sunk=0.014, raised=True, mid=None, field=None):
        """A framed panel facing +y, its frame's face at y: stiles and rails, the
        panel sunk between them with a raised middle."""
        t = 0.03
        self.box(x0, y - t, z0, x0 + rail, y, z1, mat, 0.005)
        self.box(x1 - rail, y - t, z0, x1, y, z1, mat, 0.005)
        self.box(x0 + rail, y - t, z0, x1 - rail, y, z0 + rail, mat, 0.005)
        self.box(x0 + rail, y - t, z1 - rail, x1 - rail, y, z1, mat, 0.005)
        self.box(x0 + rail * 0.6, y - t, z0 + rail * 0.6, x1 - rail * 0.6, y - sunk, z1 - rail * 0.6, field or mat, 0)
        if raised:
            g = 0.022
            self.box(x0 + rail + g, y - sunk - 0.01, z0 + rail + g, x1 - rail - g, y - 0.002, z1 - rail - g, field or mat, 0.011, 1)

    def knob(self, x, y, z, mat, r=0.014):
        self.lathe([(r * 0.9, 0), (r * 0.5, r * 0.5), (r * 0.6, r * 0.9), (r, r * 1.5), (r * 0.85, r * 2.2), (0.0, r * 2.5)], mat, x, z, 14, axis='y', base=y)

    def drawer(self, x0, z0, x1, z1, y, mat, brass, pulls=2, gap=0.006, proud=0.010, r=0.014):
        """A drawer front standing proud of its carcase, with knobs."""
        self.box(x0 + gap, y - 0.02, z0 + gap, x1 - gap, y + proud, z1 - gap, mat, 0.007, 2)
        for k in range(pulls):
            self.knob(x0 + (x1 - x0) * ((k + 0.5) / pulls if pulls < 3 else (k + 0.5) / pulls), y + proud, (z0 + z1) / 2, brass, r)

    def moulding(self, x0, y0, x1, y1, z, steps, mat, back=False):
        """A moulded edge round a box's plan: steps [(out, height), ...] from z up."""
        for out, h in steps:
            self.box(x0 - out, y0 - (out if back else 0), z, x1 + out, y1 + out, z + h, mat, min(h, 0.02) * 0.35, 2)
            z += h
        return z

    # ---------------------------------------------------------- light faces
    def _chart(self, key, frame, w, h, opt):
        if key not in self.charts:
            self.charts[key] = dict(frame=frame, w=w, h=h, top=None, **opt)
        return self.charts[key]

    CHART = ('glow', 'heap', 'rep', 'snug', 'show', 'hide', 'out', 'deep', 'px', 'weight', 'gain', 'shear', 'fill', 'sharp', 'tex_name', 'rim')

    def wall(self, key, a, b, z0, z1, n, cut=False, two=False, thin=False, shade=None, lod=None, mirror=False, inst=False, **opt):
        """An upright quad from floor point a to b, left to right as one looks
        at it; z0 and z1 its foot and top, or pairs (at a, at b). Faces of the
        same key share the first one's picture (mirror: turned round).
        rep=n: the picture is of the first n-th of it and repeats."""
        rep = opt.get('rep', 1)
        z0 = z0 if isinstance(z0, tuple) else (z0, z0)
        z1 = z1 if isinstance(z1, tuple) else (z1, z1)
        w = math.hypot(b[0] - a[0], b[1] - a[1])
        U = Vector(((b[0] - a[0]) / w, (b[1] - a[1]) / w, 0))
        N = Vector((n[0], n[1], 0)).normalized()
        zt, zb = max(z1), min(z0)
        ma = 0.5 / rep
        c = self._chart(key, (Vector((a[0] + (b[0] - a[0]) * ma, a[1] + (b[1] - a[1]) * ma, (zt + zb) / 2)), U, Vector((0, 0, -1)), N), w / rep, zt - zb,
                        {k: v for k, v in opt.items() if k in self.CHART})
        if c['top'] is None and (z0[0] != z0[1] or z1[0] != z1[1]):
            c['top'] = [(zt - z1[0]) / (zt - zb), (zt - z1[1]) / (zt - zb), (zt - z0[0]) / (zt - zb), (zt - z0[1]) / (zt - zb)]
        c.setdefault('cut', cut)
        uv = [(0, 1), (rep, 1), (rep, 0), (0, 0)]
        if mirror:
            uv = [(rep - u, v) for u, v in uv]
        self.faces.append(dict(key=key, v=[(*a, z0[0]), (*b, z0[1]), (*b, z1[1]), (*a, z1[0])], uv=uv, n=(n[0], n[1], 0),
                               vert=True, cut=cut, two=two, thin=thin, shade=self.shade if shade is None else shade, lod=lod, inst=inst))

    def look(self, size, world, tilt=22, foot=0.0, x=0.0):
        """The whole piece as a sprite of `size` texels showing world = (w, h)
        tiles, seen from the front and `tilt` degrees above; its lower edge
        passes through the floor at y = foot."""
        self.sprite = size
        a = math.radians(tilt)
        N, up, U = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a))), Vector((1, 0, 0))
        mid = U * x + Vector((0, foot, 0)) + up * (world[1] / 2)
        self.charts['all'] = dict(frame=(mid, U, -up, N), w=world[0], h=world[1], top=None, cut=True, out=1.0, deep=2.0, rim=0.5, sharp=0.6, glow=True)

    def rows(self, key, a, b, zs, n, **kw):
        """A tall upright face in two or more, one above the other, for more texels."""
        for i in range(len(zs) - 1):
            self.wall(f"{key}{i}", a, b, zs[i], zs[i + 1], n, **kw)

    def cross(self, key, x, y, half, z0, z1, n=1, **kw):
        """Two see-through faces at right angles through an upright: legs, stems, stands."""
        kw = dict(cut=True, two=True, thin=True, out=half + 0.02, deep=2 * half + 0.04, **kw)
        self.wall(key, (x - half, y), (x + half, y), z0, z1, (0, 1), **kw)
        if n > 1:
            self.wall(key + '+', (x, y - half), (x, y + half), z0, z1, (-1, 0), **kw)
        else:
            self.wall(key, (x, y - half), (x, y + half), z0, z1, (-1, 0), **kw)

    def poly(self, key, pts, n, up=None, two=False, shade=None, lod=None, like=None, **opt):
        """Any flat face of three or four corners. up: which way is up in its
        picture (default: away from the viewer for a table's top)."""
        P = [Vector(p) for p in pts]
        N = Vector(n).normalized()
        up = Vector(up) if up is not None else (Vector((0, -1, 0)) if abs(N.z) > 0.7 else Vector((0, 0, 1)))
        D = -(up - N * up.dot(N)).normalized()                  # down the picture
        # right of the picture, for someone looking against N (a left-handed space: x east, y south, z up)
        U = N.cross(D) * -1
        us, vs = [p.dot(U) for p in P], [p.dot(D) for p in P]
        w, h = max(us) - min(us), max(vs) - min(vs)
        mid = U * ((max(us) + min(us)) / 2) + D * ((max(vs) + min(vs)) / 2) + N * P[0].dot(N)
        self._chart(key, (mid, U, D, N), w, h, {k: v for k, v in opt.items() if k in self.CHART})
        uv = like or [((u - min(us)) / w, (v - min(vs)) / h) for u, v in zip(us, vs)]
        self.faces.append(dict(key=key, v=[tuple(p) for p in P], uv=uv, n=tuple(N), vert=False, cut=False, two=two, thin=False,
                               shade=self.shade if shade is None else shade, lod=lod, inst=False))

    def flat(self, key, pts, z, up=True, **kw):
        self.poly(key, [(x, y, z) for x, y in pts], (0, 0, 1 if up else -1), **kw)

    def top(self, key, x0, y0, x1, y1, z, **kw):
        self.flat(key, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, **kw)

    def carton(self, key, x0, y0, z0, x1, y1, z1, faces='nsewt', same=True, **kw):
        """A box's faces: key.s, .n, .e, .w, .t; its two ends share a picture
        (turned round) unless same is False."""
        S = dict(s=((x0, y1), (x1, y1), (0, 1)), n=((x1, y0), (x0, y0), (0, -1)), w=((x0, y0), (x0, y1), (-1, 0)), e=((x1, y1), (x1, y0), (1, 0)))
        for f in faces:
            if f == 't':
                self.top(key + '.t', x0, y0, x1, y1, z1, **kw)
            elif f == 'e' and same and 'w' in faces:
                self.wall(key + '.w', *S['e'][:2], z0, z1, S['e'][2], mirror=True, **kw)
            else:
                self.wall(f"{key}.{f}", *S[f][:2], z0, z1, S[f][2], **kw)

    def ring(self, key, rings, n, rot=0.0, cx=0.0, cy=0.0, ax=1.0, ay=1.0, kinds=1, **kw):
        """Faces round an upright: rings [(radius, z), ...] bottom to top, n
        sides. kinds: how many different pictures go round (they repeat)."""
        def pt(r, k):
            a = rot + 2 * math.pi * k / n
            return cx + r * ax * math.cos(a), cy + r * ay * math.sin(a)
        for i in range(len(rings) - 1):
            (r0, z0), (r1, z1) = rings[i], rings[i + 1]
            for k in range(n):
                am = rot + 2 * math.pi * (k + 0.5) / n
                a0, b0, a1, b1 = pt(r0, k + 1), pt(r0, k), pt(r1, k + 1), pt(r1, k)
                nm = (math.cos(am) / ax, math.sin(am) / ay)
                kk = f"{key}.{i}.{k % kinds}"
                if abs(r0 - r1) < 1e-6:
                    self.wall(kk, a0, b0, z0, z1, nm, **kw)
                else:
                    P = [Vector((*a0, z0)), Vector((*b0, z0)), Vector((*b1, z1)), Vector((*a1, z1))]
                    nn = (P[1] - P[0]).cross(P[3] - P[0])
                    if nn.dot(Vector((*nm, 0))) < 0:
                        nn = -nn
                    first = kk not in self.charts
                    self.poly(kk, P, nn, like=None if first else self.charts[kk]['uv0'], **kw)
                    if first:
                        self.charts[kk]['uv0'] = self.faces[-1]['uv']
