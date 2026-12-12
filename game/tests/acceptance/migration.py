# SPDX-License-Identifier: MIT
"""Model every interrupted byte of the first write after a legacy import.
The slot bytes and the successful write come from the production ROM.
"""
from pathlib import Path
import os,sys,struct
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths, savecheck, harness as h
root=Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=True)
raw=bytearray(32768)
s=bytearray(180)
s[:4]=struct.pack('<I',0x484C5732)
s[4]=2
s[16:20]=struct.pack('<I',1000000)
s[-2:]=struct.pack('<H',savecheck.checksum(s[:-2]))
raw[32:212]=s

def resume(data,tag):
    p=root/(tag+'.sav')
    p.write_bytes(data)
    h.run(h.boot()[:4]+['run 650','expect8 {g_state+4} == 2','expect8 {g_gameSignal} == 0'],
        str(root),tag,rom=paths.RELEASE_ROM,save=str(p))
    return p.read_bytes()

written=resume(raw,'legacy')
assert written[32:212]==s and written[288:292]==b'3WLH'
for i in range(221):
    cut=raw.copy()
    cut[288:288+i]=written[288:288+i]
    assert cut[32:212]==s
    slot=cut[288:508]
    valid=slot[:4]==b'3WLH' and savecheck.checksum(slot[:218])==int.from_bytes(slot[218:],'little')
    assert not valid or slot==written[288:508]
    if i in (1,110,218,219,220):
        resume(cut,'cut'+str(i))
print('Original slot intact at 221 write boundaries, six cold boots passed')
