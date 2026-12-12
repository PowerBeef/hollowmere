# SPDX-License-Identifier: MIT
"""Run from the root of a built Hollowmere checkout.
Only temporary test cartridges are created. The game writes their contents.
"""
import os, sys, tempfile, hashlib, json
from pathlib import Path
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths, harness, hm, playtest, savecheck
from hm import teleport as tp, act, dismiss, load_level as load, spawn
OUT=Path(tempfile.mkdtemp(prefix='hm-review-'))
def run(name, lines, **kw):
    data=dict(harness.run(lines,str(OUT),name,**kw).sections())
    print(name,json.dumps(data),flush=True)
    return data
def at(i):
    return hm.boot()+dismiss()+(load(i) if i else [])+['run 320']
def fields(label,*args):
    return ['echo '+label]+['peek'+k.replace('@',' {').replace('}','')+'}' for k in args]
def st(label):
    return fields(label,'8@g_state+4','8@g_state+7','8@g_state+6','16@g_state+12','8@g_state+14','8@g_state+15','8@g_gameSignal','32@g_state+8','8@g_state+20')
