# SPDX-License-Identifier: MIT
"""Targeted adventure paths, actions around door thresholds and input settings."""
from probes import *
from math import hypot
L=at(2)+dismiss()+tp(2.25,7.35,90)+act(160)+tp(10.5,4.45,90)+act(80)+tp(13.05,5.9,270)+act(70)
d=run('thomas',L+st('key')+tp(1.5,3.5,270)+['run 70']+st('backtrack')+tp(2.2,1.1,270)+act(40)+act(30,'B')+['run 180']+st('read'))
assert all(row[2:4]==[200,24] for row in d.values())
L=at(1)+dismiss()+tp(2.9,3.35,270)+act(220)+tp(2,11.35,90)+act(220)+tp(13.4,2.45,270)+act(40)+tp(13,5,0)+act(30)
d=run('cellar',L+st('panel')+['run 180']+st('timer1')+tp(11.4,7.1,270)+act(210)+st('power')+['run 2200']+st('timer2'))
assert d['panel'][2]==d['timer1'][2]==168 and d['power'][2]==d['timer2'][2]==174
L=at(1)+dismiss()+tp(8.5,6.5,0)+act(75)+['hold UP','run 52','hold -','run 8']+fields('first','32@g_player','16@g_doors+68')
L+=tp(11.5,4.5,270)+act(75)+['hold UP','run 50','hold -','run 8']+fields('second','32@g_player+4','16@g_doors+36')
d=run('boiler',L+tp(13.4,2.45,270)+act(30)+st('pickup'))
assert d['first'][0]>9*65536 and d['second'][0]<4*65536 and d['pickup'][3:5]==[0,1]
L=at(1)+dismiss()+tp(13,5,0)
for placed in range(4):
    for bag in range(4-placed):
        L += [f'poke8 {{g_state+14}} {bag}', f'poke8 {{g_state+15}} {placed}']
        for i in range(2):
            L += act(25)+['expect8 {g_state+14} == 0',f'expect8 {{g_state+15}} == {placed+bag}']
run('panel',L+st('complete'))

def light(tag):
    return fields(tag,'16@g_doors+84','32@g_cr+4','32@g_cr+8','8@g_cr')+['peek8 0x02000245','peek8 0x02000205']
L=at(0)+tp(2.5,4.25,90)+spawn(1.5,hm.CR_SCRIPT,30)
d=run('light',L+light('closed')+act(100)+light('open')+act(100)+light('shut'))
assert d['open'][0]>=0xc000 and d['closed'][0]==d['shut'][0]==0
assert d['closed'][1:3]==d['open'][1:3]==d['shut'][1:3]
assert d['open'][-1]>d['shut'][-1] and d['closed'][-1]==d['shut'][-1]
L=at(1)+dismiss()
for k,key in enumerate(('UP','UP|RIGHT|L','R','UP|R','RIGHT|L')):
    L+=tp(7.5,3.25,90,settle=18)+['poke8 {g_settings+2} 1','hold '+key,'run 32','hold -','run 16']
    L+=fields(str(k),'32@g_player','32@g_player+4','16@g_player+8')
d=run('alternate',L)
dist=[round(hypot(x/65536-7.5,y/65536-3.25),3) for x,y,z in d.values()]
print('Movement in tiles',dist)
assert dist[2]==0 and dist[3]>dist[0] and dist[1]>dist[0]
assert all(z==16384 for x,y,z in d.values()) and d['4'][0]<7.5*65536
