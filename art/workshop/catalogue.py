# SPDX-License-Identifier: MIT
"""art/Workshop.blend: every piece as a collection of its own, the detailed
model and beside it the light one with its baked pictures, laid out in rows
by family. For looking at and trying things in; the pieces themselves are
code (seating.py, tables.py...), and nothing is read back from the file."""
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit
from kit import B

ASSETS = Path(__file__).resolve().parents[2] / 'game' / 'assets' / 'workshop'


def lookout(name, png):
    """The light model's material: the baked sheet, unlit, holes cut out."""
    m = bpy.data.materials.new(name + ' baked')
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    im = bpy.data.images.load(str(png))
    im.pack()
    t = n.new('ShaderNodeTexImage')
    t.image, t.interpolation = im, 'Closest'
    em, tr, mix, out, th = (n.new('ShaderNode' + k) for k in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial', 'Math'))
    th.operation = 'GREATER_THAN'
    l.new(t.outputs['Color'], em.inputs[0])
    l.new(t.outputs['Alpha'], th.inputs[0])
    l.new(th.outputs[0], mix.inputs[0])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs[0])
    return m


def light_model(p, d):
    """The faces the cartridge draws."""
    rows = d['tex'] * 64
    me = bpy.data.meshes.new(p.name + ' light')
    faces = [f for f in d['faces'] if f.get('cut') != 2 and f['t'] != 255]
    me.from_pydata([B(tuple(c / 256 for c in v)) for v in d['verts']], [], [f['v'] for f in faces])
    uv = me.uv_layers.new(name='Baked')
    k = 0
    for f in faces:
        for u, v in f['uv']:
            uv.data[k].uv = (u / 64, 1 - (64 * f['t'] + v) / rows)
            k += 1
    me.materials.append(lookout(p.name, ASSETS / f'{p.name}.png'))
    return bpy.data.objects.new(p.name + ' light', me)


def write(pieces, path):
    kit.reset()
    s = bpy.context.scene
    book = json.loads((ASSETS / 'models.json').read_text())
    x = y = 0.0
    family = None
    for name, (fn, opt) in pieces.items():
        if fn.__module__ != family:                     # a new row
            family, x, y = fn.__module__, 0.0, y - 5.0
        p = kit.Piece(name, **opt)
        fn(p)
        obs = list(p.col.objects)
        if not book[name].get('picture'):
            o = light_model(p, book[name])
            p.col.objects.link(o)
            o.matrix_world = Matrix.Translation(Vector((0, -2.2, 0)))
            obs.append(o)
        bpy.context.view_layer.update()
        xs = [(o.matrix_world @ Vector(c)).x for o in obs if o.type != 'LIGHT' for c in o.bound_box]
        for o in obs:
            o.matrix_world = Matrix.Translation(Vector((x - min(xs), y, 0))) @ o.matrix_world
            o.visible_camera = True
        x += max(xs) - min(xs) + 0.5
    for o in s.objects:                                 # (what only held a cloth up while it fell)
        if o.get('group') == 'under':
            o.hide_viewport = True
    s.render.film_transparent = False
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print(f"{path}: {len(pieces)} pieces, {path.stat().st_size / 1e6:.1f} MB")
