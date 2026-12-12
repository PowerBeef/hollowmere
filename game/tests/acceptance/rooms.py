# SPDX-License-Identifier: MIT
"""Fixed room tour, using the unforced renderer in a running game.
Run from either checkout with an output path and an optional 'film' argument.
One still per scene plus RGB frames every other refresh for the movie.
Use 'details' instead of 'film' for the 2.1.1 close-ups.
"""
from pathlib import Path
import sys, os
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths, hm, harness as h
from concurrent.futures import ThreadPoolExecutor

# Pose, degrees, input. Include the stained-glass junction in both directions.
scenes = [
(0,'hall',6.40,10.32,264,'UP'), (0,'hearth',3.32,6.0,143,'RIGHT'),
(0,'gallery',.98,4.5,0,'UP'), (0,'dining',9.6,9.48,328,'LEFT'),
(0,'library',3.65,3.27,220,'RIGHT'), (0,'kitchen',7.6,3.4,300,'UP'),
(0,'study',6.36,2.63,242,'LEFT'), (0,'pantry',12.45,2.76,350,'-'),
(1,'vault',7.5,2.6,90,'UP'), (1,'passage',7.32,8.8,268,'UP'),
(1,'lift',7.36,9.31,88,'UP'), (1,'works',9.5,8.6,320,'RIGHT'),
(1,'boiler',10.0,3.54,308,'RIGHT'), (1,'spring',9.75,9.78,54,'UP'),
(1,'wine',5.28,3.47,211,'-'), (1,'slab',4.05,11.62,175,'-'),
(2,'ward',4.50,3.65,270,'UP'), (2,'beds',7.96,3.1,248,'LEFT'),
(2,'nursery',3.38,5.4,128,'UP'), (2,'landing',6.5,5.35,90,'R'),
(2,'desk',12.28,8.72,278,'UP'), (2,'hallway',.6,4.5,0,'UP'),
(2,'thomas',2.02,3.25,252,'-'),(2,'suite',11.2,8.4,210,'-'),
(3,'nave',10.98,8.33,270,'UP'),(3,'east',9.52,4.46,328,'RIGHT'),
(3,'glass',10.92,2.04,10,'-'),(3,'rear',10.96,1.74,91,'UP'),
(3,'altar',10.77,3.75,275,'UP'),(3,'attic',3.98,2.6,215,'LEFT'),
(3,'cottage',4.1,6.37,120,'UP'),(3,'west',12.64,4.44,213,'-')]
film=['hall','hearth','gallery','dining','vault','works','ward','nursery','nave','east','glass','rear','altar']
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
closeups = 'details' in sys.argv[2:]
movie = 'film' in sys.argv[2:] or closeups
if closeups:
    # End these short approaches before crossing the near plane.
    scenes = [
        (0,'clock',6.51,6.5,180,'UP'),
        (0,'curtains',2.94,5.5,180,'UP'),
        (0,'piano',1.18,9.1,0,'UP'),
        (1,'bottles',2.0,2.62,270,'UP'),
        (2,'ward',4.5,3.6,270,'UP'),
        (3,'glass',10.92,2.04,32,'LEFT'),
        (3,'altar',10.97,3.54,270,'UP')]
    film = [scene[1] for scene in scenes]
    release = dict(clock=46, curtains=39, piano=29, bottles=43, ward=45, glass=24, altar=47)

def chapter(l):
    L=h.boot()+hm.dismiss()+(h.load_level(l) if l else [])+['run 360']+hm.dismiss(35)
    L+=hm.HUD_OFF
    for lv,n,x,y,a,key in scenes:
        if l!=lv or (movie and n not in film): continue
        L+=h.teleport(x,y,a,settle=65)+hm.dismiss(36)+['expect32 {g_debugCmd} == 0',
            f'expect8 {{g_state+4}} == {l}', 'expect8 {g_gameSignal} == 0', f'echo {n}',
            'peek32 {g_player}','peek32 {g_player+4}','peek16 {g_player+8}',f'shot {out}/{n}.ppm']
        if movie:
            L += [f'audio {out}/{n}.wav']
            stop = release[n] if closeups else (74 if key=='UP' else (58 if key=='R' else 30))
            for f in range(90):
                if f==16: L+=['hold '+key]
                if f == stop: L+=['hold -']
                L+=['run 2',f'shot {out}/{film.index(n)*90+f:04d}.ppm','peek32 {g_lastFlip}']
            L+=['audio -','hold -','run 20']
    for scene,vals in h.run(L,str(out),f'chapter{l}',timeout=1200).sections():
        print(scene,*vals[:3],flush=True)

h.symbols()
with ThreadPoolExecutor(3) as ex:
    list(ex.map(chapter,range(4)))
