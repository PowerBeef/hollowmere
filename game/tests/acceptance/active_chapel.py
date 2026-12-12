# SPDX-License-Identifier: MIT
"""Active scene on both branches. Player teleport and enemy dismissal are dev commands.
The governor and IRQs run normally. No world freeze, no pause.
"""
from chapel import k
import csv
h=k.h
L=h.boot()+h.dismiss()+h.load_level(3)+['run 320']+h.dismiss()+['run 60']
for lv,n,x,y,a in k.VIEWS:
    L+=h.teleport(x,y,a,settle=24)+h.dismiss()+['run 180','echo '+n]
    L+=['run 1','peek32 {g_lastFlip}','peek8 {g_quality}','peek8 {g_state+4}','peek8 {g_gameSignal}','peek8 {g_cr}','peek8 {g_flashOn}']*241
    L+=[f'shot {k.raw}/{n}-live.ppm']+k.io(n+'-pose')
d=dict(h.run(L,str(k.raw),'live',timeout=1400).sections())
with open(k.out/'live.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['pose','vblank','interval','q_next','flash'])
    for lv,n,x,y,a in k.VIEWS:
        k.check(lv,x,y,a,d[n+'-pose'][8:])
        rows=d[n]
        assert len(rows)==241*6
        for i in range(6,len(rows),6):
            assert rows[i+2:i+5]==[3,0,0],(n,i,rows[i+2:i+5])
            if rows[i]!=rows[i-6]:w.writerow([n,i//6,rows[i]-rows[i-6],rows[i+1],rows[i+5]])
