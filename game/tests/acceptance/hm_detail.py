# SPDX-License-Identifier: MIT
"""Run from the root of a built checkout. Output path is mandatory."""
import os,sys,csv,statistics
from pathlib import Path
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths,harness as h
from views import VIEWS
from PIL import Image
import numpy as np
out=Path(sys.argv[1]).resolve()
raw=out/'raw'
out.mkdir(exist_ok=True,parents=True)
raw.mkdir(exist_ok=True)
# (band, split, vertical halving, wall threshold, prop threshold Q12, face LOD scale)
profiles={
 'q0':(120,0,0,0,0x2400,256),'q1':(120,20,0,0,0x2000,256),
 'q2':(120,26,1,96,0x1c00,288),'q3':(120,30,1,128,0x1800,320),
 'q4':(120,35,1,192,0x1400,384),'q5':(90,35,1,256,0x1000,448),
 'q6':(60,35,1,320,0xc00,512),'q7':(0,35,1,400,0,768),
 'flats':(120,35,0,0,0x2400,256),'walls':(120,0,0,192,0x2400,256),
 'props':(120,0,0,0,0x1400,256),'lod':(120,0,0,0,0x2400,384),
 'hybrid':(120,26,0,96,0x1800,384),'hybrid2':(120,35,0,96,0x1400,512),
 'wallpriority':(120,35,0,0,0x1000,512),'proppriority':(120,35,1,192,0x2400,256)}
def settings(q):
    b,s,v,w,p,l=profiles[q]
    pairs={'g_govOff':1,'g_profNoIrq':1,'g_fullC0':120-b,'g_fullC1':120+b,'g_floorSplit':s,'g_vhalf':v,'g_wallHalfLh':w,'g_halfDist':p<<4,'g_lodScale':l}
    return [f'poke32 {{{n}}} {k}' for n,k in pairs.items()] + [f'poke32 {{g_halfDist}} {p<<4}', 'run 1']*6
def io(label):
    return [f'echo {label}']+[f'peek32 {{g_profStage+{4*i}}}' for i in range(4)]+[f'peek32 {{g_objPub+{4*i}}}' for i in (1,2,3,6)]+['peek8 {g_state+4}','peek32 {g_debugCmd}','peek32 {g_player}','peek32 {g_player+4}','peek16 {g_player+8}']
def check(lv,x,y,a,s):
    assert s==[lv,0,int(x*256)*256,int(y*256)*256,int(a/360*65536)&65535],(lv,x,y,a,s)
def run_level(lv):
    lines=h.boot()+h.dismiss()+(h.load_level(lv) if lv else [])+['run 320']+h.dismiss()+['poke8 {s_visible} 0','poke32 {g_dbgFreeze} 4000','run 12']
    for level,n,x,y,a in VIEWS:
        if lv!=level:continue
        lines+=h.teleport(x,y,a,settle=28)
        for q in profiles:
            lines+=settings(q)+['run 19','run 1']+io(n+'-'+q+'-0')
            for j in [1,2]:lines+=['run 6']+io(n+'-'+q+'-'+str(j))
    timings=dict(h.run(lines,str(raw),'k'+str(lv),timeout=1200).sections())
    lines=h.boot()+h.dismiss()+(h.load_level(lv) if lv else [])+['run 320']+h.dismiss()+['poke8 {s_visible} 0','poke32 {g_dbgFreeze} 4000','run 65']
    for level,n,x,y,a in VIEWS:
        if lv!=level:continue
        lines+=h.teleport(x,y,a,settle=28)
        for q in list(profiles)+['repeat']:
            key='q0' if q=='repeat' else q
            lines+=settings(key)+['poke32 {g_profNoIrq} 0','run 32',f'shot {raw}/{n}-{q}.ppm']+io(n+'-'+q+'-check')
    return timings | dict(h.run(lines,str(raw),'p'+str(lv),timeout=1200).sections())
def capture():
    from concurrent.futures import ThreadPoolExecutor
    h.symbols()
    with ThreadPoolExecutor(4) as ex: data={k:v for d in ex.map(run_level,range(4)) for k,v in d.items()}
    def image(n,q):
        with Image.open(raw/f'{n}-{q}.ppm') as im:return np.array(im,dtype=np.int32)[18:134,:,:3]
    with open(out/'detail.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('level view profile cast surfaces prepass objects core props faces columns cull changed_pct mean_abs_rgb center_mae min_core max_core'.split())
        for lv,n,x,y,a in VIEWS:
            ref=image(n,'q0')
            print('Repeat',n, np.mean(np.abs(image(n,'repeat')-ref)),flush=True)
            if not np.array_equal(image(n,'repeat'),ref):print('CAUTION: repeat difference',n)
            for q in profiles:
                check(lv,x,y,a,data[n+'-'+q+'-check'][8:])
                samples=[data[f'{n}-{q}-{j}'] for j in range(3)]
                for s in samples:check(lv,x,y,a,s[8:])
                samples.sort(key=lambda x:sum(x[:4]))
                s=samples[1];diff=np.abs(image(n,q)-ref)
                w.writerow([lv,n,q,*s[:4],sum(s[:4]),*s[4:8],round(100*np.mean(np.any(diff,axis=2)),3),round(diff.mean(),4),round(diff[:,60:180].mean(),4),sum(samples[0][:4]),sum(samples[-1][:4])])
    with open(out/'profiles.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('name half_band flat_split vertical_half wall_threshold prop_threshold_q12 lod'.split())
        for k,v in profiles.items():w.writerow([k,*v])
if __name__=='__main__':capture()
