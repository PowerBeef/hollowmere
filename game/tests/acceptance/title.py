# SPDX-License-Identifier: MIT
"""Exercise the normal ROM only. The fixture was made by v1.3.1, via checkpoint.py."""
from pathlib import Path
import sys,os
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths,harness as h,hm
d=Path(sys.argv[1]).resolve()
d.mkdir(parents=True,exist_ok=True)
image=Path(__file__).with_name('fixtures')/'nave-1.3.1.sav'
old=image.read_bytes()
assert len(old)==32768
title=h.boot()[:3]
def run(label,L,setup=True):
    assert not any(s.startswith('poke') for s in L)
    p=d/(label+'.sav')
    if setup: p.write_bytes(old)
    print(label, h.run(L,str(d),label,rom=paths.RELEASE_ROM,save=str(p)).values())
    return p.read_bytes()
restart=title+hm.act(10,'UP')+hm.act(14)+[f'shot {d}/restart.ppm']
for key in ['A','B']:
    after=run('cancel'+key,restart+hm.act(20,key)+[f'shot {d}/cancel.ppm'])
    assert after==old, 'default restart choice changed the save'
options=title+hm.act(10,'DOWN')+hm.act(20)+hm.act(10,'DOWN')*3+hm.act(20,'RIGHT')
after=run('options',options+[f'shot {d}/motion.ppm']+hm.act(20,'B')+['expect8 {g_settings+4} == 1'])
assert after[32:544]==old[32:544]
run('options',title+['expect8 {g_settings+4} == 1'],setup=False)
after=run('replace',restart+hm.act(10,'RIGHT')+hm.act(100)+hm.act(45)*11+['run 280','expect8 {g_state+4} == 0',
    'expect32 {g_frame} > 0', f'shot {d}/chapter1.ppm'])
assert after[32:544]!=old[32:544], 'explicit restart did not create a new chapter'
print('Both cancel paths, persistent motion setting and deliberate restart passed')
