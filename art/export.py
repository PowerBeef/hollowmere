# SPDX-License-Identifier: MIT
"""Re-export edited Blender meshes. Retain the custom gba_flags face attribute.
blender -b art/Hollowmere.blend --python-exit-code 1 --python art/export.py
"""
from pathlib import Path
import json
import bpy
from math import hypot

def bake(root):
    result={}
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if not o.get('cartridge'):continue
        m=o.data
        vs=[(round(v.co.x*256),round(-v.co.y*256),round(v.co.z*256)) for v in m.vertices]
        faces=[]
        for f in m.polygons:
            indices=list(f.vertices)
            assert len(indices) in (3,4)
            uv=[]
            for loop in f.loop_indices:
                p=m.uv_layers.active.data[loop].uv
                uv.append([round(p.x*64),round((1-p.y)*64)])
            flags=m.attributes['gba_flags'].data[f.index].value
            n=(round(f.normal.x*64),round(-f.normal.y*64),round(f.normal.z*64))
            if flags&1:
                a,b,c,d=[vs[v] for v in indices]
                assert a[:2]==d[:2] and b[:2]==c[:2] and d[2]>a[2] and c[2]>b[2]
                assert not n[2]
            faces.append(dict(v=indices,tex=m.materials[f.material_index].name,n=n,flags=flags,uv=uv))
        assert len(vs)<=128 and len(faces)<=64
        result[o.name]=dict(verts=vs,faces=faces,far=o['fallback'],distance=o['threshold'])
    (root/'game/assets/atelier/meshes.json').write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')

if __name__=='__main__':bake(Path.cwd())
