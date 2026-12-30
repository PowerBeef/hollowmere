# SPDX-License-Identifier: MIT
"""From a Piece to the cartridge: every light face's picture taken of the
detailed model, the pictures packed into 64x64 textures, the faces written
down with where theirs is."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy import ndimage

from kit import B, SPP, SS

TMP = f'/tmp/workshop-{os.getpid()}'


def _lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def area(im, h, w):
    """Mean over each texel's share of the picture."""
    def cover(n, m):
        e = np.linspace(0, m, n + 1)
        k = np.arange(m)
        c = np.clip(np.minimum(e[1:, None], k + 1) - np.maximum(e[:-1, None], k), 0, None)
        return c / c.sum(1, keepdims=True)
    return np.einsum('yj,xi,jic->yxc', cover(h, im.shape[0]), cover(w, im.shape[1]), im, optimize=True)


def light(N, D):
    """The key light for a face: over the shoulder of whoever looks at it."""
    s = bpy.context.scene
    sun = bpy.data.objects['Key']
    side = N.cross(D)                                   # (left of the picture)
    if abs(N.z) > 0.7:
        L, power = N * 0.85 - D * 0.45 + side * 0.3, 1.35
    else:
        L, power = N * 0.72 + Vector((0, 0, 0.66)) + side * 0.26, 2.2
    sun.data.energy = power
    sun.matrix_world = Vector((0, 0, 1)).rotation_difference(B(L).normalized()).to_matrix().to_4x4()
    return s


def shoot(chart, px):
    """The chart's picture, (h, w, 4) linear with colours multiplied by alpha."""
    mid, U, D, N = chart['frame']
    w, h = chart['w'], chart['h']
    S = min(max(px[0] / w, px[1] / h) * SS, 460 / max(w, h))
    rx, ry = max(4, round(w * S)), max(4, round(h * S))
    s = light(N, D)
    out, deep = chart.get('out', 0.05), chart.get('deep', 0.6)
    cam = s.camera
    M = Matrix((B(U), -B(D), B(N))).transposed().to_4x4()
    M.translation = B(mid + N * out)
    cam.matrix_world = M
    cam.data.ortho_scale = w
    cam.data.clip_start, cam.data.clip_end = 0.0005, out + deep
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = rx, ry, 100
    s.render.pixel_aspect_x, s.render.pixel_aspect_y = 1, 1
    # (the height follows from square pixels: rx / w * h)
    # what is left out casts no shadow either: the light model has it elsewhere
    show, hide = chart.get('show'), chart.get('hide', ())
    for o in s.objects:
        if 'group' in o:
            g = o['group']
            o.hide_render = g == 'under' or (g not in show if show is not None else g in hide)
    os.makedirs(TMP, exist_ok=True)
    s.render.filepath = TMP + '/chart.png'
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(s.render.filepath, check_existing=False)
    im.colorspace_settings.name = 'Non-Color'
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].astype(float)
    bpy.data.images.remove(im)
    rgb = _lin(a[..., :3]) * a[..., 3:]
    a = np.concatenate([rgb, a[..., 3:]], 2)
    if chart['top']:                                    # sloping top and foot: each column drawn out to full height
        t0, t1, b0, b1 = chart['top']
        H, W = a.shape[:2]
        x = (np.arange(W) + 0.5) / W
        t, b = (t0 + (t1 - t0) * x) * H, (b0 + (b1 - b0) * x) * H
        rows = t + (np.arange(H)[:, None] + 0.5) / H * (b - t)
        a = np.stack([ndimage.map_coordinates(a[..., c], [rows - 0.5, np.broadcast_to(np.arange(W), rows.shape)], order=1, mode='nearest')
                      for c in range(4)], 2)
    return a


def glowing(chart, px):
    """Which texels give light of their own (group 'glow'), everything else held out."""
    s = bpy.context.scene
    was = [(o, o.is_holdout) for o in s.objects if 'group' in o]
    for o, _ in was:
        o.is_holdout = o['group'] != 'glow'
    a = shoot(chart, px)
    for o, h in was:
        o.is_holdout = h
    return area(a, px[1], px[0])[..., 3] > 0.5


def develop(a, chart, px):
    """To texels: sRGB with a hole or a colour everywhere."""
    t = area(a, px[1], px[0])
    alpha = t[..., 3]
    rgb = t[..., :3] / np.maximum(alpha[..., None], 1e-5)
    rgb = _srgb(rgb * chart.get('gain', 1.0))
    solid = alpha > chart.get('rim', 0.42) if chart.get('cut') else np.ones_like(alpha, bool)
    # a rounded edge falls a texel or two short of the corner it shares with
    # the next face: draw it out, or one sees through the join
    k = chart.get('snug', 0)
    if k and chart.get('cut'):
        for im in (solid, solid[:, ::-1], solid.T):     # (left, right, top)
            for row in im:
                i = np.argmax(row)
                if row[i] and i <= k:
                    row[:i] = True
    if not (solid & (alpha > 0.02)).any():
        raise SystemExit(f"nothing to see for a face of {chart['key']}")
    if chart.get('heap'):                               # a pile: from its outline down there is no seeing through it, only into it
        under = np.maximum.accumulate(solid, axis=0) & ~solid
        solid |= under
    seen = alpha > (0.02 if chart.get('cut') or not (alpha > 0.6).any() else 0.6)
    if not seen.all():                                  # colour the holes like their surroundings (for the smaller sizes)
        i = ndimage.distance_transform_edt(~seen, return_distances=False, return_indices=True)
        rgb = rgb[tuple(i)]
    if chart.get('heap'):
        rgb = np.where(under[..., None], rgb * 0.38, rgb)
    k = chart.get('sharp', 0.55)
    if k and min(px) >= 6:
        soft = np.stack([ndimage.uniform_filter(rgb[..., c], 3, mode='nearest') for c in range(3)], 2)
        rgb = rgb + k * (rgb - soft)
    return np.concatenate([rgb.clip(0, 1), solid[..., None] * 1.0], 2)


def pack(charts, bins):
    """Texel sizes and places: the finest scale at which all fit."""
    def sizes(d):
        out = {}
        for k, c in charts.items():
            if 'px' in c:
                out[k] = c['px']
                continue
            h = c['h'] * (1 if not c['top'] else (c['top'][2] + c['top'][3] - c['top'][0] - c['top'][1]) / 2)
            g = d * c.get('weight', 1)
            def r(v):
                v = v * g
                v = max(2, round(v / 2) * 2)
                return int(min(64, v))
            out[k] = (64 if c.get('rep', 1) > 1 else r(c['w']), r(h))
        return out

    def place(sz, order):
        """Each picture into the free corner it fits closest (maximal rectangles)."""
        at, free = {}, [[(0, 0, 64, 64)] for _ in range(bins)]
        for k in order:
            w, h = sz[k]
            best = None
            for b in range(bins):
                for (x, y, fw, fh) in free[b]:
                    if w <= fw and h <= fh:
                        q = (min(fw - w, fh - h), b, y, x)
                        if best is None or q < best:
                            best = q
            if best is None:
                return None
            _, b, y, x = best
            at[k] = (b, x, y)
            new = []
            for (fx, fy, fw, fh) in free[b]:
                if x >= fx + fw or x + w <= fx or y >= fy + fh or y + h <= fy:
                    new.append((fx, fy, fw, fh))
                    continue
                if x > fx:
                    new.append((fx, fy, x - fx, fh))
                if x + w < fx + fw:
                    new.append((x + w, fy, fx + fw - x - w, fh))
                if y > fy:
                    new.append((fx, fy, fw, y - fy))
                if y + h < fy + fh:
                    new.append((fx, y + h, fw, fy + fh - y - h))
            free[b] = [r for i, r in enumerate(new) if not any(
                (o[0] <= r[0] and o[1] <= r[1] and o[0] + o[2] >= r[0] + r[2] and o[1] + o[3] >= r[1] + r[3]) and (o != r or j < i) and j != i
                for j, o in enumerate(new))]
        return at
    for d in np.arange(170, 12, -1.0):
        sz = sizes(d)
        if sum(w * h for w, h in sz.values()) > 4096 * bins:
            continue
        for key in (lambda k: -sz[k][0] * sz[k][1], lambda k: (-max(sz[k]), -min(sz[k])), lambda k: (-sz[k][1], -sz[k][0]), lambda k: (-sz[k][0], -sz[k][1])):
            at = place(sz, sorted(sz, key=key))
            if at is not None:
                return sz, at, d
    raise SystemExit("the pictures do not fit: give the piece more textures")


def ghost(f, solid):
    """The middle of a big face with holes, where it has none: the engine does
    not draw the wall behind that part. (Four texels clear of any hole: from
    afar a smaller size of the picture is drawn, its edges less exact.)"""
    m = ndimage.minimum_filter(solid, 9, mode='constant', cval=True)
    m[:2], m[-2:], m[:, :2], m[:, -2:] = False, False, False, False
    H, W = m.shape
    a, b, tb, ta = f['v']
    wide, high = math.hypot(b[0] - a[0], b[1] - a[1]), ta[2] - a[2]
    best, up = None, np.zeros(W, int)
    for y in range(H):                                  # the largest rectangle of solid texels
        up = np.where(m[y], up + 1, 0)
        for x0 in range(W):
            t = up[x0]
            for x1 in range(x0, W):
                t = min(t, up[x1])
                if not t:
                    break
                size = (x1 - x0 + 1) * t
                if best is None or size > best[0]:
                    best = (size, x0, x1 + 1, y + 1 - t, y + 1)
    if best is None or a[2] != b[2] or ta[2] != tb[2]:
        return None
    _, x0, x1, y0, y1 = best
    if f['uv'][0][0] == 1:                              # (turned round)
        x0, x1 = W - x1, W - x0
    if (x1 - x0) / W * wide < 0.3 or (y1 - y0) / H * high < 0.25:
        return None
    def at(u, v):
        return [round((a[i] + (b[i] - a[i]) * u) * 256) for i in (0, 1)] + [round((ta[2] - high * v) * 256)]
    L, R = at(x0 / W, 0)[:2], at(x1 / W, 0)[:2]
    z0, z1 = at(0, y1 / H)[2], at(0, y0 / H)[2]
    return [L + [z0], R + [z0], R + [z1], L + [z1]]


def finish(p, folder, quiet=False):
    """Takes and packs a piece's pictures; returns its entry for models.json."""
    for k, c in p.charts.items():
        c['key'] = f"{p.name}: {k}"
    if p.sprite:
        from PIL import Image
        c = p.charts['all']
        t = develop(shoot(c, p.sprite), c, p.sprite)
        if any(o.get('group') == 'glow' for o in p.col.objects):
            t[..., 3] = np.where((t[..., 3] > 0.5) & glowing(c, p.sprite), 0.8, t[..., 3])
        Image.fromarray((t * 255).round().astype('uint8'), 'RGBA').save(f"{folder}/{p.name}.png", optimize=True)
        if not quiet:
            print(f"  {p.name:22} a sprite")
        return dict(tex=0, picture=True)
    sz, at, dens = pack(p.charts, p.tex)
    p.tex = 1 + max(b for b, _, _ in at.values())         # (as many as it took)
    sheet = np.zeros((64 * p.tex, 64, 4))
    for k, c in p.charts.items():
        b, x, y = at[k]
        w, h = sz[k]
        sheet[b * 64 + y:b * 64 + y + h, x:x + w] = t = develop(shoot(c, sz[k]), c, sz[k])
        if c.get('glow'):
            t[..., 3] = np.where((t[..., 3] > 0.5) & glowing(c, sz[k]), 0.8, t[..., 3])     # (proptex reads 0.8 as a lamp's own light)
            sheet[b * 64 + y:b * 64 + y + h, x:x + w] = t
    # between the pictures: the colours next to them, for the smaller sizes and for a texel's worth of rounding
    for b in range(p.tex):
        bare = np.ones((64, 64), bool)
        for k, (b_, x, y) in at.items():
            if b_ == b:
                bare[y:y + sz[k][1], x:x + sz[k][0]] = False
        page = sheet[b * 64:b * 64 + 64]
        near = ndimage.distance_transform_edt(bare, return_distances=False, return_indices=True)
        page[bare, :3] = page[tuple(near)][bare, :3]
    from PIL import Image
    Image.fromarray((sheet * 255).round().astype('uint8'), 'RGBA').save(f"{folder}/{p.name}.png", optimize=True)

    if p.picture:
        if not quiet:
            print(f"  {p.name:22} a picture")
        return dict(tex=p.tex, picture=True, parts={k: [at[k][1], 64 * at[k][0] + at[k][2], *sz[k]] for k in p.charts})

    def write(faces):
        verts, out = [], []
        for f in faces:
            idx = []
            for q in f['v']:
                q = [round(c * 256) for c in q]
                if q not in verts:
                    verts.append(q)
                idx.append(verts.index(q))
            b, x, y = at[f['key']]
            w, h = sz[f['key']]
            uv = [[min(255, round(x + u * w)), round(y + v * h)] for u, v in f['uv']] if not f['inst'] else [[round(64 * u), round(64 * v)] for u, v in f['uv']]
            n = Vector(f['n']).normalized()
            e = dict(v=idx, t=255 if f['inst'] else b, uv=uv, n=[round(c * 64) for c in n],
                     flags=(1 if f['vert'] else 0) | (2 if f['two'] else 0) | (8 if f['thin'] else 0) | (f['shade'] & 15) << 4)
            if f['cut']:
                e['cut'] = 1
            if f['lod'] is not None:
                e['lod'] = f['lod']
            out.append(e)
            if f['cut'] and not f['two'] and p.occlude:
                g = ghost(f, sheet[b * 64 + y:b * 64 + y + h, x:x + w, 3] > 0.5)
                if g:
                    idx = []
                    for q in g:
                        if q not in verts:
                            verts.append(q)
                        idx.append(verts.index(q))
                    out.append(dict(v=idx, t=b, uv=[[0, 64], [64, 64], [64, 0], [0, 0]], n=e['n'], flags=1, cut=2))
        return dict(verts=verts, faces=out)
    d = write(p.faces)
    d.update(tex=p.tex, boxes=[[round(c, 4) for c in b] for b in p.boxes], solid=p.solid, half=p.half, ceiling=p.ceiling, occlude=p.occlude)
    if p.far:
        dist, faces = p.far
        d['far'] = dict(write(faces), distance=dist)
    if not quiet:
        print(f"  {p.name:22} {len(d['verts']):3} vertices {len(d['faces']):3} faces"
              + (f", far {len(d['far']['faces']):2}" if p.far else '') + f", {len(p.charts):2} pictures at {dens:.0f} texels a tile")
    return d


# --------------------------------------------------------------- previews
COLK, FOCAL, EYE = 160, 160, 1.0


def view(d, sheet, x, y, deg=None, size=(240, 116), eye=EYE, back=(0.10, 0.11, 0.14), mid=(0, 0)):
    """The light model as the engine would draw it from floor point (x, y),
    looking at its middle: every face, nearest first, full light."""
    V = np.array(d['verts'], float) / 256
    a = math.atan2(mid[1] - y, mid[0] - x) if deg is None else math.radians(deg)
    W, H = size
    c = np.arange(W) + 0.5 - W / 2
    r = H / 2 - np.arange(H) - 0.5
    C, R = np.meshgrid(c / COLK, r / FOCAL)
    ray = np.stack([math.cos(a) - C * math.sin(a), math.sin(a) + C * math.cos(a), R], -1).reshape(-1, 3)
    cam = np.array([x, y, eye])
    best = np.full(W * H, np.inf)
    im = np.empty((W * H, 3))
    im[:] = back
    fl = ray[:, 2] < -0.02
    t = np.where(fl, -eye / np.where(fl, ray[:, 2], -1), np.inf)
    im[fl] = np.array(back) * (0.75 + 0.35 * np.exp(-t[fl] / 3))[:, None]
    tex = sheet.astype(float) / 255
    for f in d['faces']:
        P = V[f['v']]
        n = np.array(f['n'], float)
        n /= np.linalg.norm(n)
        side = n @ (cam - P[0])
        if f.get('cut') == 2:
            continue
        if side <= 0 and not f['flags'] & 2:
            continue
        nd = ray @ n
        t = np.where(abs(nd) > 1e-9, -side / np.where(abs(nd) > 1e-9, nd, 1), np.inf)
        k = np.nonzero((t > 0.05) & (t < best))[0]
        Q = cam + t[k][:, None] * ray[k]
        uv = np.array(f['uv'], float)
        # split into triangles; texel coordinates are linear in each
        for tri in ((0, 1, 2), (0, 2, 3))[:len(P) - 2]:
            A, Bv, Cv = P[tri[0]], P[tri[1]], P[tri[2]]
            e1, e2, q = Bv - A, Cv - A, Q - A
            d11, d12, d22 = e1 @ e1, e1 @ e2, e2 @ e2
            q1, q2 = q @ e1, q @ e2
            den = d11 * d22 - d12 * d12
            if abs(den) < 1e-12:
                continue
            s, u = (d22 * q1 - d12 * q2) / den, (d11 * q2 - d12 * q1) / den
            ok = (s >= -1e-6) & (u >= -1e-6) & (s + u <= 1 + 1e-6)
            T = uv[tri[0]] + s[:, None] * (uv[tri[1]] - uv[tri[0]]) + u[:, None] * (uv[tri[2]] - uv[tri[0]])
            iu, iv = np.clip(T[:, 0], 0, 255.99).astype(int) & 63, np.clip(T[:, 1], 0, 63.99).astype(int)
            page = 0 if f['t'] == 255 else f['t']
            px = tex[page * 64 + iv, iu]
            if f.get('cut'):
                ok = ok & (px[:, 3] > 0.5)
            j = k[ok]
            j2 = t[j] < best[j]
            j = j[j2]
            best[j] = t[j]
            sh = f['flags'] >> 4
            sh = sh - 16 if sh > 7 else sh
            im[j] = (px[ok][j2][:, :3] * (1 + sh * 0.06)).clip(0, 1)
    return im.reshape(H, W, 3)


def portrait(p, path, size=(480, 360), at=(1.1, 1.5), eye=1.0, mid=None, room=1.05):
    """The detailed model, for the eye, with some room round it."""
    s = bpy.context.scene
    light(Vector((0.35, 0.93, 0)), Vector((0, 0, -1)))
    for o in s.objects:
        if 'group' in o:
            o.hide_render = o['group'] == 'under'
    if p.faces:
        V = [v for f in p.faces for v in f['v']]
    else:                                               # (a sprite: what it shows)
        mid_, w, h = p.charts['all']['frame'][0], p.charts['all']['w'] * 0.6, p.charts['all']['h'] * 0.6
        V = [mid_ - Vector((w, 0, h)), mid_ + Vector((w, 0, h))]
    lo, hi = [min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]
    mid = Vector(mid or [(a + b) / 2 for a, b in zip(lo, hi)])
    cam = s.camera
    pos = Vector((at[0], at[1], eye))
    back = (B(pos) - B(mid)).normalized()
    M = back.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    M.translation = B(pos)
    cam.matrix_world = M
    cam.data.type = 'PERSP'
    r = max((Vector(hi) - Vector(lo)).length / 2, 0.05)
    cam.data.angle = 2 * math.atan(r * room / (pos - mid).length)
    cam.data.clip_start, cam.data.clip_end = 0.01, 50
    s.render.resolution_x, s.render.resolution_y = size
    s.cycles.samples = 24
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    s.cycles.samples = SPP
    cam.data.type = 'ORTHO'
