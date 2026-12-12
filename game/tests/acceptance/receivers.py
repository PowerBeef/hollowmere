# SPDX-License-Identifier: MIT
"""Live and frozen comparisons of the cosmetic and authoritative light grids."""
import os,sys,hashlib
from pathlib import Path
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths,harness as h,hm,relief

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
keys = relief.bake()
assert keys == Path(paths.GEN,'bin/shadow_fields.bin').read_bytes()
print('Receiver data',len(keys),hashlib.sha256(keys).hexdigest())
for i,(lv,x,y,d,spawn) in enumerate([(1,7.5,3,90,0),(2,4.5,3.5,270,1.0),(3,10.98,7.2,270,3.0)]):
    L=hm.boot()+hm.dismiss()+hm.load_level(lv)+['run 320']+hm.dismiss(20)+hm.teleport(x,y,d,settle=44)
    if spawn: L+=hm.spawn(spawn,hm.CR_SCRIPT,settle=48)
    L+=['poke32 {g_dbgFreeze} 4000','run 60', f'expect8 {{g_state+4}} == {lv}', 'expect32 {g_debugCmd} == 0']
    for k in range(2):
        L += ['run 24', f'dump 0x02000000 8192 {out}/{i}-{k}.bin']
    h.run(L,str(out),f'strip{i}')
    a,b = [(out/f'{i}-{k}.bin').read_bytes() for k in range(2)]
    assert a==b, f'Instability in frozen scene {i}'
    logic,visual = a[:4096],a[4096:]
    diff = [(k,p,q) for k,(p,q) in enumerate(zip(logic,visual)) if p!=q]
    assert diff and all((p^q)<32 for _,p,q in diff)
    if lv==1: assert all(12<=k%64<18 and 4<=k//64<22 and q>p for k,p,q in diff)
    if spawn: assert any(p>q for k,p,q in diff)
    print(f'Chapter {lv+1} changed {len(diff)} flat samples, {sum(p>q for k,p,q in diff)} dimmed, no material changes')
