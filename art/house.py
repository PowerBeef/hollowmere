# SPDX-License-Identifier: MIT
"""Open-topped house for inspecting placement. Run from the checkout after layout.py.
blender -b --factory-startup --python-exit-code 1 --python art/house.py -- build/layout
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

folder = Path(sys.argv[-1])
raw = json.loads((folder/'house.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Hollowmere   |   Four floors'
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.5
scene.view_settings.view_transform = 'Standard'
scene.render.engine = 'CYCLES'
scene.render.resolution_x = 1080
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.cycles.samples = 2
scene.cycles.use_denoising = False
scene.world = bpy.data.worlds.new('Blue hour')
scene.world.color = (.007,.009,.018)


def group(parent, name):
    collection = bpy.data.collections.new(name)
    parent.children.link(collection)
    return collection


def surface(key):
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    emit = nodes.new('ShaderNodeEmission')
    emit.location.x = -240
    links.new(emit.outputs[0],out.inputs[0])
    if key != 'dynamic':
        image = bpy.data.images.load(str(folder/(key+'.png')))
        image.pack()
        image.filepath = '//preview/'+key+'.png'
        tx = nodes.new('ShaderNodeTexImage')
        tx.image = image
        tx.interpolation = 'Closest'
        tx.location.x = -580
        links.new(tx.outputs[0],emit.inputs[0])
        if image.channels == 4:                 # a baked piece: see through its holes
            clear, mix, there = (nodes.new('ShaderNode'+k) for k in ('BsdfTransparent','MixShader','Math'))
            there.operation = 'GREATER_THAN'
            links.new(tx.outputs[1],there.inputs[0])
            links.new(there.outputs[0],mix.inputs[0])
            links.new(clear.outputs[0],mix.inputs[1])
            links.new(emit.outputs[0],mix.inputs[2])
            links.new(mix.outputs[0],out.inputs[0])
        nodes.active = tx
    else:
        emit.inputs[0].default_value = (.15,.12,.08,1.)
    return m


def mesh(name, faces):
    vertices, polygons, uv = [], [], []
    for key, verts, pairs in faces:
        polygons.append(list(range(len(vertices),len(vertices)+len(verts))))
        vertices.extend(verts)
        uv.extend(pairs)
    me = bpy.data.meshes.new(name)
    me.from_pydata(vertices, [], polygons)
    me.update()
    layer = me.uv_layers.new(name='Cartridge')
    for loop, xy in zip(layer.data,uv):
        loop.uv = xy
    for f,(key,_,_) in zip(me.polygons, faces):
        ix = me.materials.find(key)
        if ix < 0:
            me.materials.append(surface(key))
            ix = len(me.materials)-1
        f.material_index = ix
    return me


meshes = {k: mesh(k,faces) for k,faces in raw['models'].items()}
markers = group(scene.collection, 'Pickup anchors   |   toggle to inspect')
markers.hide_viewport = True
markers.hide_render = True
for i,level in enumerate(raw['levels']):
    label = ('I','II','III','IV')[i]
    origin = Vector((17*(i%2), -16*(i//2), 0))
    main = group(scene.collection, label+'   |   '+level['name'])
    shell = bpy.data.objects.new('Open shell '+label,mesh(label,level['planes']))
    main.objects.link(shell)
    shell.location = origin
    shell.hide_select = True
    for j,key,loc,angle in level['objects']:
        ob = bpy.data.objects.new(f'{label}   {j:02}   {key}',meshes[key])
        main.objects.link(ob)
        ob.location = origin+Vector(loc)
        ob.rotation_euler.z = angle
        ob['prop_index'] = j
        ob['chapter'] = i+1
        ob['tile_origin'] = list(origin)
    for j,key,loc,index,h in level['items']:
        ob = bpy.data.objects.new(f'{label}  {j:02}  {key}  •  support {index}',None)
        markers.objects.link(ob)
        ob.location = origin+Vector(loc)
        ob.empty_display_type = 'SPHERE'
        ob.empty_display_size = min(.07,h/2)
        ob.show_in_front = True
        ob['support_index'] = index

def camera(name, pos, target, lens=27, scale=0):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    scene.collection.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    data.lens = lens
    data.display_size = .25
    data.clip_start = .04
    if scale:
        data.type = 'ORTHO'
        data.ortho_scale = scale
    return cam

camera('Hall clock', (5.19,-6.5,1), (4.23,-6.5,1), 42)
camera('Drawing room window', (2.2,-5.5,1), (0,-5.5,1), 38)
camera('East glass', (27.92,-18.04,.82), (30,-18.41,1.08), 26)
camera('Nave', (27.98,-24.33,.88), (28,-16.5,.96), 25)
camera('The cellar', (24.50,-2.6,.85), (24.5,-10,.93))
camera('Four plans', (15,-14,33), (15,-14,0), scale=46)
scene.camera = camera('The sanctuary', (32,-27,10), (28,-20,.62), scale=11.2)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type != 'VIEW_3D':
            continue
        v = area.spaces.active
        v.shading.type = 'SOLID'
        v.shading.light = 'FLAT'
        v.shading.color_type = 'TEXTURE'
        v.shading.show_cavity = True
        v.shading.cavity_type = 'BOTH'
        v.overlay.show_overlays = False
        v.region_3d.view_distance = 29
        v.region_3d.view_location = (15,-14,.7)
        v.region_3d.view_rotation = (Vector((-.18,.4,-1))).to_track_quat('-Z','Y')
        v.region_3d.view_perspective = 'ORTHO'
print('Survey:',len(scene.objects),'objects,',len(bpy.data.images),'packed images')
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'art'/'House.blend'),compress=True)
