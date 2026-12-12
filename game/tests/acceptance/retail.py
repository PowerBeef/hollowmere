# SPDX-License-Identifier: MIT
"""Release-ROM controls from a game-generated Chapter III attic-key save.
The setup uses the dev playthrough. After the cold boot we only read memory
and send buttons, in mGBA vblanks. Run from a built checkout."""
from probes import *
def setup():
    base=OUT/'original3.sav'
    L=playtest.script(str(OUT))
    run('route3',L[:L.index('echo III attic key')]+st('desk'),save=str(base))
    return base.read_bytes()
def walk(t):
    L=hm.boot()[:4]+['run 530']
    def log(label):
        L.extend(fields(label,'32@g_player','32@g_player+4','16@g_player+8','8@g_state+4','16@g_state+12','8@g_target','8@g_gameSignal','8@g_cr','8@g_player+37','32@g_cr+52'))
    def press(key,frames):
        L.extend(['hold '+key,'run '+str(frames),'hold -','run 10'])
    log('desk')
    press('DOWN',92)
    press('LEFT',35)
    log('towards_door')
    L+=act(75)
    press('UP',120)
    log('bedroom')
    press('RIGHT',35)
    # Control sampling is batched per flip. Aim down the middle of the
    # corridor in this build before taking the long westward walk.
    press('UP',139)
    log('hall')
    press('LEFT',33)
    # Walk well inside the stair door's interaction range even if a
    # longer draw shifts the final movement batch by a few refreshes.
    press('UP',404)
    log('far')
    L+=['tap A','run '+str(t)]
    log('before')
    L+=['tap A 2','run 15']
    log('pressed')
    L+=['run 480']
    log('after')
    return L
def replay(s,t):
    cart=OUT/f'resume-{t}.sav'
    cart.write_bytes(s)
    L=walk(t)
    assert not any(x.startswith('poke') for x in L)
    d=run('retail'+str(t),L,rom=paths.RELEASE_ROM,save=str(cart))
    b=cart.read_bytes()
    headers=[b[o:o+4].hex() for o in (32,288)]
    print('slot magic after',t,headers,flush=True)
    return d,headers
if __name__=='__main__':
    s=setup()
    for t in (360,367):replay(s,t)
