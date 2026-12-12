# SPDX-License-Identifier: MIT
"""Blender 4.3.2. Run from the checkout with
blender -b --factory-startup --python-exit-code 1 --python art/atelier.py
Model coordinates are in tiles, +Z up, with the map's south axis inverted.
Edit the actual meshes and UVs in the resulting blend, then run export.py.
"""
import bpy
from pathlib import Path
from math import sin,cos,tau,hypot
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from export import bake

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.5
scene.render.engine='CYCLES'
scene.cycles.samples=12
collection=bpy.data.collections.new('Hollowmere | Cartridge meshes')
scene.collection.children.link(collection)
colors={'brass':'ae763b','copper':'865141','bone':'cbba8d','chain':'573833','opal':'ffc168',
        'velour':'612639','divider':'538e8b','rib':'795338','archstone':'5b5d62',
        'moss':'626354','wood_dark':'3e2920','charcoal':'282c37','wardlamp':'90c7cb',
        'redglass':'ff7036','tassel':'a06f32','iron':'58616c'}

class Piece:
    def __init__(self,name,pos,far='',dist=0):
        self.name,self.pos,self.far,self.dist=name,pos,far,dist
        self.points=[];self.quads=[];self.tags=[];self.uv=[]
    def wall(self,a,b,base,top,tex,light=0,keep=False,u=64,v=64):
        lo,hi=base if isinstance(base,tuple) else (base,base)
        ta,tb=top if isinstance(top,tuple) else (top,top)
        self.add([(*a,lo),(*b,hi),(*b,tb),(*a,ta)],tex,light,3+8*keep,u,v)
    def add(self,xyz,tex,light,flags=2,u=64,v=64):
        q=[]
        for x,y,z in xyz:
            p=tuple(round(a*256)/256 for a in (x,-y,z))
            if p not in self.points:self.points.append(p)
            q.append(self.points.index(p))
        self.quads.append(q)
        self.tags.append((tex,flags+((light&15)<<4)))
        self.uv.extend([(0,1-v/64),(u/64,1-v/64),(u/64,1),(0,1)])
    def band(self,r,z,d,tex,n=6,light=0):
        def xy(i):return (r*cos(tau*(i+.5)/n),r*sin(tau*(i+.5)/n))
        for i in range(n): self.wall(xy(i),xy(i+1),z,z+d,tex,light)
    def finish(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.points,[],self.quads);me.update()
        assert not me.validate(),self.name
        flags=me.attributes.new('gba_flags','INT','FACE')
        uv=me.uv_layers.new(name='Texels')
        for item,data in zip(uv.data,self.uv):item.uv=data
        for poly,(tex,val) in zip(me.polygons,self.tags):
            if tex not in bpy.data.materials:
                m=bpy.data.materials.new(tex)
                col=bytes.fromhex(colors[tex]); m.diffuse_color=tuple((x/255)**2 for x in col)+(1,)
            if tex not in me.materials:me.materials.append(bpy.data.materials[tex])
            poly.material_index=me.materials.find(tex)
            me.attributes['gba_flags'].data[poly.index].value=val
        ob=bpy.data.objects.new(self.name,me);collection.objects.link(ob)
        ob.location=(*self.pos,0);ob['fallback']=self.far;ob['threshold']=self.dist
        ob['cartridge']=True
        print(ob.name,len(me.vertices),len(me.polygons))

def arch(name,span,samples,texture,near,slot):
    # Front and back of each rib use a single two-sided face. The underside
    # joins its lower edge to the back, and the corbels end at solid stone.
    p=Piece(name,slot, name+'_far' if near else '',2.25)
    for direction in (-1,1):
        for j,((a,z),(b,w)) in enumerate(zip(samples,samples[1:])):
            a*=direction;b*=direction
            p.wall((a,0),(b,0),(z,w),(min(1.996,z+.145),min(1.996,w+.145)),texture,2 if j==0 else 1,True)
            if near:
                p.add([(a,0,z),(b,0,w),(b,-.145,w),(a,-.145,z)],'charcoal',-1)
        # two moulded stone supports against the side walls
        x=span*direction; i=(span-.12)*direction; z=samples[-1][1]
        p.wall((i,-.18),(i,.044),z-.29,z+.14,'moss',1,True)
        if near:
            for y in (-.18,.044):
                p.wall((i,y),(x,y),z-.29,z+.14,'moss',0,True)
    p.finish()

for j in range(2):
    arch('chapel_rib' if j==0 else 'chapel_rib_far',1.992,
         [(0,1.86),(.94,1.69),(1.58,1.365),(1.992,1.08)],'rib',j==0,(0,3*j))
    arch('underpass' if j==0 else 'underpass_far',1.492,
         [(0,1.824),(.68,1.76),(1.21,1.54),(1.492,1.21)],'archstone',j==0,(5,3*j))

def lamp(name,kind,slot,size,rich):
    p=Piece(name,slot,name+'_far' if rich else '',2.5 if size>.12 else 3.4)
    r=size
    p.wall((-.019,0),(.019,0),1.714,1.996,'chain',2,True)
    p.wall((0,-.019),(0,.019),1.714,1.996,'chain',2,True)
    if rich:
        p.band(r,1.49,.21,kind,6,6)
        p.band(r*1.06,1.452,.045,'tassel',3 if r<.12 else 6,3)
        p.band(r*1.04,1.68,.05,'copper',6,2)
        if r>.12:
            for i in range(4):
                a=tau*(i+.5)/4
                def ray(f):return (f*cos(a),f*sin(a))
                p.wall(ray(r*.9),ray(r*1.65),(1.48,1.54),(1.52,1.58),'brass',2,True)
                x,y=ray(r*1.60)
                p.wall((x-.052,y),(x+.052,y),1.56,1.735,kind,6,True)
                p.wall((x,y-.052),(x,y+.052),1.56,1.735,kind,6,True)
        p.add([(-r,-r,1.48),(r,-r,1.48),(r,r,1.48),(-r,r,1.48)],'brass',1)
    elif r>.12:
        # Keep the brass crown and four points of light visible at distance.
        p.band(r*1.16,1.45,.28,kind,4,6)
        for sign in (-1,1):
            x=sign*r*1.26
            p.wall((x-.046,x),(x+.046,x),1.56,1.73,kind,5,True)
            p.wall((x,-x-.046),(x,-x+.046),1.56,1.73,kind,5,True)
    else:
        p.wall((-r,0),(r,0),1.45,1.73,kind,6,True)
        p.wall((0,-r),(0,r),1.45,1.73,kind,6,True)
    p.finish()

for k,(n,tex,size) in enumerate([('electrolier','opal',.167),('cage','redglass',.103),('pendant','wardlamp',.092)]):
    lamp(n,tex,(10+k,0),size,True);lamp(n+'_far',tex,(10+k,1.6),size,False)

for far in (False, True):
    p=Piece('screen_far' if far else 'screen',(10,3+far*2),'screen_far' if not far else '',2.9)
    p.wall((0,-.03),(0,1.22),1.862,1.886,'iron',2,True)
    for y in (.015,1.18):p.wall((-.014,y),(.014,y),1.88,1.996,'iron',1,True)
    # a privacy curtain drawn back at the end of a ward bed
    m=2 if far else 5
    for j in range(m):
        def pleat(i):return (.028*(-1)**i,.58*i/m)
        p.wall(pleat(j),pleat(j+1),(.19+.02*(j&1),.19+.02*((j+1)&1)),1.866,'divider',2 if j%2 else 0,True)
    p.finish()

p=Piece('tie_beam',(4,6))
p.wall((-1.2,0),(1.2,0),1.76,1.93,'wood_dark',1,True,u=144,v=14)
for i in (-1,1):
    p.wall((i*1.2,0),(i*2.496,0),1.76,1.93,'wood_dark',1,True,u=108,v=14)
    p.wall((i*1.62,0),(i*2.496,0),(1.73,.98),(1.87,1.15),'wood_dark',0,True)
    p.wall((i*2.41,.03),(i*2.41,-.09),.85,1.992,'wood_dark',2,True)
p.finish()

# A shallow arched hood and gold returns above the mansion entrance.
p=Piece('fanlight',(10,7))
for i in (-1,1):
    p.wall((0,0),(.58*i,0),(1.715,1.54),(1.825,1.65),'rib',3,True)
    p.wall((.51*i,.02),(.595*i,.02),.02,1.60,'moss',3,True)
    p.wall((.565*i,0),(.565*i,-.082),.02,1.57,'wood_dark',1,True)
p.finish()
bake(Path.cwd())
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'art'/'Hollowmere.blend'),compress=True)
