# SPDX-License-Identifier: MIT
"""Read actual completed flips, in a live run with IRQs and governor on."""
from hm_detail import *
from concurrent.futures import ThreadPoolExecutor
def run(lv,turn):
    L=h.boot()+h.dismiss()+(h.load_level(lv) if lv else [])+h.dismiss()
    for level,n,x,y,a in VIEWS:
        if level!=lv:continue
        L+=h.teleport(x,y,a)+['poke32 {g_govOff} 0']+h.dismiss()+['run 120']+h.dismiss()+['echo '+n]
        L+=['hold LEFT' if turn else 'hold -']
        L+=['run 1','peek32 {g_lastFlip}','peek32 {g_vblanks}','peek8 {g_quality}','peek8 {g_state+4}','peek32 {g_debugCmd}','peek8 {g_gameSignal}']*361
        L+=['hold -','run 15']
    outp=[]
    for n,v in h.run(L,str(raw),f'cad{lv}-{turn}',timeout=1200).sections():
        assert len(v)==361*6,(n,len(v))
        last=None
        for ix in range(0,len(v),6):
            flip,vb,q,level,cmd,sig=v[ix:ix+6]
            assert (level,cmd,sig)==(lv,0,0),(lv,n,level,cmd,sig)
            if last is None:first=vb
            elif flip!=last:outp.append([lv,n,'turn' if turn else 'still',vb-first,flip-last,q])
            last=flip
    return outp
if __name__=='__main__':
    h.symbols()
    with ThreadPoolExecutor(4) as ex:
        entries=list(ex.map(lambda i:run(i%4,i//4),range(8)))
    with open(out/'cadence.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('level view motion vblank interval quality_at_observation'.split())
        for run in entries:w.writerows(run)
