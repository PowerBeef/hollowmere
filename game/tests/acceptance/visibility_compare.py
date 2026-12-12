# SPDX-License-Identifier: MIT
"""Compare the same cameras with and without architectural visibility lists.
Build a second checkout with make DEFS=-DALL_PROPS test-rom. Run
python3 game/tests/acceptance/visibility_compare.py OUTDIR REFERENCE_ELF
from the normal build. Every dev command must be acknowledged.
"""
from pathlib import Path
import sys, csv
from hm_detail import h, raw, profiles, settings, paths, VIEWS
from chapel import S
import sweep
ref=Path(sys.argv[2]).resolve()
views=VIEWS + [(3,f'v{i:02d}',x,y,d) for i,(x,y,d) in enumerate(S) if sweep.standable(3)(x,y)]
rows=[]
for variant in ['normal','all']:
    opt={} if variant=='normal' else {'elf':str(ref),'rom':str(ref.with_suffix('.gba'))}
    data={}
    for level in range(4):
        L=h.boot()+h.dismiss()+(h.load_level(level) if level else [])+['run 320']+h.dismiss(24)
        L+=['poke8 {s_visible} 0','poke32 {g_dbgFreeze} 4000','run 60']
        for lv,name,x,y,a in views:
            if lv!=level: continue
            L+=h.teleport(x,y,a,settle=32)
            for p in ['q0','q4','q7']:
                key=name+'-'+p
                # A poke can arrive halfway through the temporary override in draw_prop.
                # Span multiple refreshes to include a frame boundary.
                L+=settings(p)+['poke32 {g_profNoIrq} 0']
                L+=['run 42',
                                f'expect8 {{g_state+4}} == {level}', 'expect32 {g_debugCmd} == 0',
                                f'echo {key}', 'peek32 {g_profRaw}', 'peek32 {g_objPub+24}',
                                f'shot {raw}/{variant}-{key}.ppm']
        data.update(h.run(L,str(raw),variant+str(level),timeout=1400,**opt).sections())
    if variant=='normal':
        normal=data
        continue
    for lv,name,x,y,a in views:
        for p in ['q0','q4','q7']:
            key=name+'-'+p
            b,c=[(raw/f'{t}-{key}.ppm').read_bytes()[-115200:] for t in ('normal','all')]
            differences=sum(b[i:i+3]!=c[i:i+3] for i in range(0,len(b),3))
            rows.append([key,differences,*normal[key],*data[key]])
with open(raw.parent/'visibility.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['view','pixels_changed','render','cull','render_no_lists','cull_no_lists'])
    w.writerows(rows)
print(len(rows),'pairs,',sum(r[1]>0 for r in rows),'changed,',sum(r[1] for r in rows),'different pixels')
if any(r[1] for r in rows): raise SystemExit(1)
