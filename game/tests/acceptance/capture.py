# SPDX-License-Identifier: MIT
"""Record matching gameplay segments from any built Hollowmere checkout.
Usage from that checkout: python3 path/to/capture.py ABSOLUTE_OUTPUT
Shots are unscaled. Frames advance by two LCD refreshes per sample.
Chapter loading, placement, actor selection and UI suppression use the test
ROM. During each recorded take the game runs normally under button input.
"""
import sys, os
from pathlib import Path
sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness as h, hm

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
# level, label, starting pose, button and refresh count, mode
scenes = [
 (0,'hall',(6.30,10.2,285),[('-',32),('UP',60),('RIGHT',28),('-',60)],'empty'),
 (0,'door',(2.5,4.25,90),[('-',28),('A',6),('-',84),('UP',42),('-',20)],'empty'),
 (1,'passage',(7.5,2.6,90),[('-',20),('UP',146),('-',14)],'empty'),
 (2,'ward',(4.54,3.68,248),[('-',22),('RIGHT',16),('-',40),('UP',46),('LEFT',16),('-',40)],'empty'),
 (3,'nave',(10.97,8.38,270),[('-',44),('UP',204),('-',52)],'empty'),
 (3,'pews',(10.97,4.48,305),[('-',30),('R',66),('-',20),('L',82),('-',42)],'empty'),
 (3,'reverse',(10.98,1.76,90),[('-',30),('UP',110),('-',40)],'empty'),
 (3,'chase',(10.98,6.50,270),[('DOWN',64),('-',56)],'chase'),
 (3,'prayer',(10.9,6.95,270),[('-',26),('UP',154),('-',60)],'prayer')]
frame=0
for lv in range(4):
    script=h.boot()+(h.load_level(lv) if lv else [])+['run 360']
    for level,n,pose,actions,kind in scenes:
        if level!=lv: continue
        if kind=='prayer':
            script+=h.load_level(3)+['run 280','tap SELECT','run 24']
        else: script+=h.dismiss(12)
        script+=hm.HUD_OFF+h.teleport(*pose,settle=104)
        if kind=='chase':
            script+=hm.spawn(4.5,hm.CR_CHASE,settle=6)
        script+=['echo '+n,f'expect8 {{g_state+4}} == {lv}','expect32 {g_debugCmd} == 0',
                 'peek32 {g_player}','peek32 {g_player+4}','peek16 {g_player+8}','peek8 {g_cr}',f'audio {out}/{n}.wav']
        print(n,frame,flush=True)
        for button,N in actions:
            script.append('hold '+button)
            for _ in range(N//2):
                script+=['run 2', f'shot {out}/{frame:04d}.ppm', 'peek32 {g_lastFlip}', 'peek16 {g_crFrame}']
                frame+=1
        script += ['hold -','audio -','peek8 {g_gameSignal}','peek32 {g_player}','peek32 {g_player+4}','run 12']
    for n,d in h.run(script,str(out),f'take{lv}',timeout=1200).sections():
        print(n,d[:4],d[-3:],'new angles',sum(v>=360 for v in d[5:-3:2]),flush=True)
print('frames',frame)
