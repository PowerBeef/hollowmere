# SPDX-License-Identifier: MIT
"""Hollowmere's furniture library: low-poly 3D models for the manor.

Every piece is built in Blender by art/workshop, twice: in full detail, and
as the few faces drawn here, which wear pictures of the first. This module
reads the result (game/assets/workshop); the door leaves, whose picture is
chosen by the level, are made here.

Conventions: units are tiles (1 tile = 1.5 m, rooms are 2 tiles tall).
Wall-standing pieces have their back on y = 0 and face +y (their front);
free-standing pieces are centred on the origin. Placement angles in the
level files turn the front toward the room.
"""
import json
from pathlib import Path

from meshkit import Mesh

MODELS = {}


def model(name):
    def deco(fn):
        MODELS[name] = fn
        return fn
    return deco


# ------------------------------------------------------------- the workshop
def workshop():
    """The pieces of art/workshop: light faces, and where on the piece's own
    textures each one's picture is. Texture k of a piece is proptex's
    "piece:k"; 255 stands for the texture that the level or the game gives
    the instance."""
    path = Path(__file__).resolve().parents[1] / 'assets' / 'workshop' / 'models.json'
    for name, data in json.loads(path.read_text()).items():
        if data.get('picture'):             # (only its texture is wanted: a door's leaf, a hearth's front, a frame)
            continue

        def mesh(name=name, piece=name, shape=data, data=data):
            m = Mesh(name)
            m.verts = [tuple(v) for v in shape['verts']]
            for f in shape['faces']:
                g = dict(v=list(f['v']), tex=255 if f['t'] == 255 else f"{piece}:{f['t']}", uv=[tuple(c) for c in f['uv']],
                         n=tuple(f['n']), flags=f['flags'])
                g.update({k: f[k] for k in ('cut', 'lod') if k in f})
                m.faces.append(g)
            m.boxes = [tuple(b) for b in data['boxes']]
            m.solid, m.half, m.ceiling_mount, m.occlude = data['solid'], data['half'], data['ceiling'], data['occlude']
            if 'far' in shape:
                m.far, m.far_dist = name + '_far', shape['far']['distance']
            return m
        MODELS[name] = mesh
        if 'far' in data:
            MODELS[name + '_far'] = lambda name=name, data=data, mesh=mesh: mesh(name + '_far', name, data['far'], data)


workshop()


@model('hide_spot')
def hide_spot():
    """Nothing to draw: marks a hiding place built into something else (the
    cupboard under the hall stairs), so it can carry the hide interaction."""
    m = Mesh('hide_spot')
    m.solid = False
    m.boxes = []
    return m


# ------------------------------------------------------------- door leaves
def door_leaf(name, width, height):
    """Hinge on the model's y axis at x=0; the leaf extends along +x. Both
    faces show the leaf's picture with its hinge side (u=0, proptex.leaf) at
    the hinge, as the closed door painted into the wall does. (Its top edge
    is over one's head.)"""
    m = Mesh(name)
    t = 0.02
    m.wall((0, -t), (width, -t), 0, height, 255, (0, -1), u0=0, u1=64, v_top=0, v_bot=64)
    m.wall((width, t), (0, t), 0, height, 255, (0, 1), u0=64, u1=0, v_top=0, v_bot=64)
    m.wall((width, -t), (width, t), 0, height, 255, (1, 0), u0=4, u1=7, v_top=0, v_bot=64)
    m.wall((0, t), (0, -t), 0, height, 255, (-1, 0), u0=4, u1=7, v_top=0, v_bot=64)
    m.solid = False
    m.boxes = []
    return m


@model('leaf_single')
def leaf_single():
    return door_leaf('leaf_single', 38 / 64, 45 / 32)


@model('leaf_half')
def leaf_half():
    return door_leaf('leaf_half', 28 / 64, 48 / 32)


def build_all():
    out = {}
    for name, fn in MODELS.items():
        m = fn()
        m.name = name
        out[name] = m
    return out


if __name__ == '__main__':
    for n, m in build_all().items():
        print(m.stats())
