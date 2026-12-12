# SPDX-License-Identifier: MIT
"""The four chapter still lifes. Run from the repository root.
blender -b --factory-startup -t 4 --python-exit-code 1 --python art/relics.py
"""
import bpy
from math import tau,pi,sin,cos
from mathutils import Vector
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Hollowmere')
scene.world.color=(.007,.013,.022)
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.max_bounces=4
scene.cycles.use_denoising=False
scene.render.resolution_percentage=100
scene.render.resolution_x=600
scene.render.resolution_y=400
scene.render.image_settings.file_format='PNG'
scene.view_settings.look='AgX - Medium High Contrast'
def finish(name,hexcolor,metal=.1,roughness=.43,grain=21,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes;connect=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    col=[(a/255)**2.2 for a in bytes.fromhex(hexcolor)]
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=roughness
    pat=n.new('ShaderNodeTexNoise');pat.inputs['Scale'].default_value=grain
    pat.inputs['Detail'].default_value=4
    ramp=n.new('ShaderNodeValToRGB')
    for e,v,p in zip(ramp.color_ramp.elements,[.145,1.32],[.3,.68]):
        e.position=p;e.color=(*(c*v for c in col),1)
    connect(pat.outputs['Fac'],ramp.inputs[0]);connect(ramp.outputs[0],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28
    bump.inputs['Distance'].default_value=.018
    connect(pat.outputs['Fac'],bump.inputs['Height']);connect(bump.outputs[0],bs.inputs['Normal'])
    if glow:
        bs.inputs['Emission Color'].default_value=(*col,1)
        bs.inputs['Emission Strength'].default_value=glow
    return m

brass=finish('Aged brass','cd8633',.78,.34)
gold=finish('Polished highlights','eca555',.77,.20)
black=finish('Black enamel','0a1018',.36,.32)
iron=finish('Verdigris','47686b',.75,.40)
red=finish('Vermilion lacquer','cb3723',.47,.34)
face=finish('Foxed paper','c7b791',0,.51,9)
leather=finish('Burgundy leather','40151c',.1)
wood=finish('Ebony','202125',.25)
lamp=finish('Hurricane glass','ff8d38',.08,.25,9,3)
def local(x,y,z):return (x+base,y,z)
def part(m,name,bevel=0):
    o=bpy.context.object;o.name=name;o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Edge catch','BEVEL');mod.width=bevel;mod.segments=3
    return o
def box(x,y,z,w,d,h,a,mat,b=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=local(x,y,z))
    o=part(mat,'Inlay',b);o.dimensions=(w,d,h)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=a
    return o
def coin(x,y,z,r,d,m,n=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=local(x,y,z))
    return part(m,'Casting',min(.019,d*.18))
def rim(x,y,z,r,d,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(location=local(x,y,z),major_radius=r,minor_radius=d,major_segments=64,minor_segments=10,rotation=rot)
    return part(m,'Ring')
def text(x,y,z,s,size,m,a=0):
    bpy.ops.object.text_add(location=local(x,y,z))
    o=part(m,'Stamp');o.data.body=s;o.data.size=size;o.data.align_x='CENTER';o.data.align_y='CENTER';o.rotation_euler.z=a
    o.data.extrude=.004
def bar(a,b,r,m):
    v=Vector(b)-Vector(a);c=(Vector(a)+Vector(b))*.5
    o=coin(*c,r,v.length,m,16);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def light(pt,target,energy,color,size,kind='AREA'):
    bpy.ops.object.light_add(type=kind,location=local(*pt));o=bpy.context.object
    o.data.energy=energy;o.data.color=color
    if kind=='AREA':
        o.data.shape='DISK';o.data.size=size
        o.rotation_euler=(Vector(local(*target))-o.location).to_track_quat('-Z','Y').to_euler()
    else:o.data.shadow_soft_size=size
cams=[]
for k in range(4):
    base=k*24
    for i in range(-4,5):box(-1.,i*.79,-.09,9,.781,.18,.12,wood)
    light((-1.91,-.62,3.7),(0,0,.2),210,(1,.59,.27),2.4)
    light((1.45,1.3,2),(0,0,.25),235,(.22,.68,1),1.65)
    light((.01,-3.3,1.7),(0,0,.14),36,(.45,.69,1),2)
    if k==0:
        coin(.0,0,.15,1.51,.29,wood);coin(0,0,.32,1.404,.15,brass)
        coin(0,0,.41,1.24,.066,face)
        for r,w,m in [(1.44,.044,gold),(1.4,.036,black),(1.28,.076,gold),(1.192,.04,brass),(.91,.012,black),(.57,.015,brass)]:
            rim(0,0,.44,r,w,m)
        for i in range(60):
            a=i*tau/60
            box(1.135*sin(a),1.135*cos(a),.462,.018,.066 if i%5==0 else .029,.013,-a,black,0)
        for i,s in enumerate('XII I II III IV V VI VII VIII IX X XI'.split()):
            a=i*tau/12
            text(1*sin(a),1*cos(a),.451,s,.159,black,-a)
        for l,a in [(.77,tau*2.17/12),(1.025,tau*10/60)]:
            box(.37*l*sin(a),.37*l*cos(a),.492,.057,l*1.24,.043,-a,black)
            coin(l*.71*sin(a),l*.71*cos(a),.51,.096,.04,black,4)
        coin(0,0,.516,.14,.078,brass);coin(0,0,.57,.075,.04,gold)
        text(0,-.36,.453,'H',.21,brass)
    elif k==1:
        for i in (-.72,.65):
            bar((i-.3,-2,.19),(i+.3,2,.19),.18,iron)
            for y in (-1,1):bar((i+y*.15,y,.19),(i+y*.15+.021,y+.14,.19),.23,brass)
        bar((-2,0,.37),(2,0,.37),.281,iron)
        coin(0,0,.54,.54,.36,iron)
        rim(0,0,.69,.54,.052,brass)
        for i in range(8):
            a=i*tau/8
            coin(.42*cos(a),.42*sin(a),.73,.07,.1,brass,6)
        coin(0,0,.90,.22,.66,brass)
        rim(0,0,1.14,1.13,.118,red)
        for i in range(5):
            a=tau*i/5+.34
            bar((0,0,1.15),(1.135*cos(a),1.135*sin(a),1.15),.078,red)
        coin(0,0,1.144,.33,.20,red);coin(0,0,1.274,.18,.165,brass,6)
    elif k==2:
        # Ward keys, oval brass fob and a leather-bound casebook.
        box(0,0,.14,2.86,3.32,.274,-.26,leather,.064)
        for x in (-1.22,-1.13,1.31):
            box(x*cos(.26),-x*sin(.26),.28,.024,3.32,.018,-.26,gold)
        a=-.98
        def key(x,y,s,z):
            def at(l,b):return x+s*(cos(a)*l-sin(a)*b),y+s*(sin(a)*l+cos(a)*b)
            rim(x,y,z,.358*s,.071*s,brass)
            for j in (-1,1):rim(*at(-.20,.279*j),z,.168*s,.052*s,gold)
            bar((*at(.35,0),z),(*at(2.08,0),z),.081*s,gold)
            for t in (.45,.58,1.56):
                bar((*at(t,0),z),(*at(t+.085,0),z),.123*s,brass)
            for t in (1.73,1.93):
                box(*at(t,.121),z,.143*s,.35*s,.11*s,a,brass)
        key(-.59,.85,1,.39)
        a=-1.59;key(-.65,.78,.81,.545)
        rim(-.48,.95,.58,.245,.04,gold,(.41,0,0))
        coin(.728,.582,.331,.423,.089,brass)
        rim(.728,.582,.384,.38,.018,gold)
        text(.728,.582,.386,'III',.431,black,-.17)
    else:
        # Chapel lantern, an octagonal case with arched handle and a bright core.
        box(0,0,.064,2.8,3.97,.13,.18,leather)
        for x in (-1.12,1.12):box(x,0,.135,.048,3.98,.015,.18,gold)
        for v in [-1.02,-.924,.66,.745]:
            bar((0,v,.63),(0,v+.088,.63),.612 if v<0 else .54,brass)
        bar((0,-.855,.63),(0,.68,.63),.425,lamp)
        for i in range(8):
            a=tau*i/8+.393
            x=.482*cos(a);z=.63+.482*sin(a)
            bar((x,-.87,z),(x,.695,z),.033,iron)
        for y in (-.48,.215):rim(0,y,.63,.495,.026,brass,(pi/2,0,0))
        bar((0,.837,.63),(0,.964,.63),.31,iron)
        rim(0,1.185,.63,.29,.043,gold)
        light((-.67,.04,.6),(0,0,0),22,(1,.25,.039),.47,'POINT')
    bpy.ops.object.camera_add(location=local(-1.24,-3.45,10))
    cam=bpy.context.object;cam.name='Chapter '+str(k+1)
    cam.data.type='ORTHO';cam.data.ortho_scale=5.0
    cam.rotation_euler=(Vector(local(-1.20,0,.46))-cam.location).to_track_quat('-Z','Y').to_euler()
    cams.append(cam)

scene.camera=cams[0]
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'art'/'Relics.blend'),compress=True)
for i,c in enumerate(cams):
    scene.camera=c
    scene.render.filepath=str(Path.cwd()/f'game/assets/atelier/relic{i}.png')
    bpy.ops.render.render(write_still=True)
