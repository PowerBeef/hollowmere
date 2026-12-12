# SPDX-License-Identifier: MIT
"""Export a real nave checkpoint, or cold-boot it with the release ROM.
Run 'make' mode from the v1.3.1 checkout to test cross-version migration.
Use a fresh output directory. Never writes over the player's normal save.
"""
import os,sys
from pathlib import Path
sys.path.insert(0, os.path.abspath('engine/tools'))
import paths, harness as h, hm, playtest
mode=sys.argv[1]
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
save=out/'Nave.sav'
if mode=='make':
    if save.exists(): raise SystemExit('Use a fresh output directory')
    L=playtest.script(str(out))
    L=L[:L.index('echo IV start')]+hm.act(10,'SELECT')+hm.teleport(10.98,7.85,270)
    L+=['run 95','peek8 {g_state+4}','peek8 {g_state+7}','peek8 {g_state+20}','peek8 {g_cr}']
    print(h.run(L,str(out),'prepare',save=str(save)).values()[-4:])
elif mode=='resume':
    trial=out/'test.sav'
    trial.write_bytes(save.read_bytes())
    L=hm.boot()[:4]+['run 380','expect8 {g_state+4} == 3','expect8 {g_state+7} == 3',
                    'expect8 {g_state+20} == 0', 'expect8 {g_cr} == 8','expect8 {g_gameSignal} == 0',
                    f'shot {out}/resume.ppm','peek32 {g_player}','peek32 {g_player+4}','peek16 {g_player+8}',
                    'hold UP','run 184','hold L','run 23','hold UP','run 46','hold -','run 12','tap A','run 323','expect8 {g_gameSignal} == 3',f'shot {out}/altar.ppm',
                    'peek8 {g_gameSignal}','peek8 {g_cr}', 'peek8 {g_player+37}']
    print(h.run(L,str(out),'cold',rom=paths.RELEASE_ROM,save=str(trial)).values())
else:
    raise SystemExit('expected make or resume')
