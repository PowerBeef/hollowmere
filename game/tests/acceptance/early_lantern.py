# SPDX-License-Identifier: MIT
"""A at the very beginning of Chapter IV. No coordinate writes in the attic."""
from probes import *
def case(t):
    return hm.boot()+dismiss()+load(3,t)+fields('before','8@g_state+4','32@g_player','32@g_player+4','32@g_cr+4','32@g_cr+8','32@g_cr+52','8@g_cr')+['tap A 2','run 15']+fields('pressed','8@g_player+37','8@g_target','32@g_cr+52','8@g_gameSignal')+['run 340']+fields('after','8@g_gameSignal','16@g_state+22')
if __name__=='__main__':
    for t in range(275,282):
        run('timing'+str(t),case(t))
