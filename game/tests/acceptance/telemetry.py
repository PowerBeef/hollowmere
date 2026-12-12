# SPDX-License-Identifier: MIT
"""Measure timed frames and verify the affine visible band in separate live runs.
From a built checkout: python3 game/tests/acceptance/telemetry.py OUTDIR
"""
from pathlib import Path
import csv,struct,sys,os,hashlib
sys.path.insert(0,os.path.abspath('engine/tools'))
import paths, harness as h, hm

root=Path(sys.argv[1]).resolve()
root.mkdir(exist_ok=True, parents=True)
record=struct.Struct('<IIIIHHBBBBI')
limit=64
all_frames=[]
for n,x,y,d,button,count in [('aisle',10.98,8.35,270,'UP',206),('side',10.98,4.47,305,'R',70),
                            ('turn',10.85,6.25,270,'RIGHT',164),('chase',10.98,6.5,270,'DOWN',134)]:
    L=h.boot()+h.dismiss()+h.load_level(3)+['run 320']+h.dismiss()+hm.HUD_OFF+h.teleport(x,y,d,settle=92)
    if n=='chase': L+=hm.spawn(4.5,hm.CR_CHASE,6)
    L+=['echo start','peek32 {g_historySeq}', 'expect8 {g_state+4} == 3', 'expect32 {g_debugCmd} == 0', 'hold '+button]
    for k in range(0,count,8):
        tag=f'{n}{k}'
        L += [f'run {min(8,count-k)}','echo '+tag, 'peek32 {g_historySeq}', 'peek8 {g_cr}', 'peek8 {g_gameSignal}',
              'peek8 {s_cur}','peek32 {g_frame}', 'peek16 {g_crFrame}']
        for var,size in [('g_history',limit*record.size),('s_refY',8),('s_m',16),('s_hdma',2),
                         ('s_line',2*161*8),('g_state',220),('g_player',38),('s_fx3d',2)]:
            L += [f'dump {{{var}}} {size} {root}/{tag}-{var}']
    data=dict(h.run(L,str(root),n).sections())
    prev=data['start'][0]
    frames=[]
    for k in range(0,count,8):
        tag=f'{n}{k}'
        def read(var):
            return (root/f'{tag}-{var}').read_bytes()
        seq,actor,signal,c,tick,sprite=data[tag]
        assert signal==0 and c<=1 and read('s_fx3d')[c] and seq-prev<=limit
        pa,pb,pc,pd=struct.unpack_from('<hhhh',read('s_m'),c*8)
        base=struct.unpack_from('<i',read('s_refY'),4*c)[0]
        band=read('s_line') if read('s_hdma')[c] else None
        # Extremes suffice because the affine Y step across a line is linear.
        for row in range(18,134):
            y0=struct.unpack_from('<i',band,(c*161+row)*8+4)[0] if band else base+pd*row
            for col in (0,239):
                assert 10<=((y0+pc*col)>>8)<138,(tag,row,col,y0,pc)
        state=hashlib.sha256(read('g_state')+read('g_player')).hexdigest()[:16]
        buf=read('g_history')
        for i in range(prev,seq):
            sample=record.unpack_from(buf,(i%limit)*record.size)
            assert sample[5]>=3 and 0<=sample[6]<=8 and 0<=sample[7]<=8
            frames.append((n,i,*sample,tick,actor,sprite,state))
        prev=seq
    all_frames+=frames
    print(n,len(frames),'flips,',sum(f[7]>3 for f in frames),'late,',sum(f[7] for f in frames),'refreshes,',
          len(set(f[-2] for f in frames if f[-2]>=360)),'distinct intermediate sprites')
with open(root/'trace.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('scene sequence flip update draw irq_ema heading interval drawn next hud hint pose_hash sample_tick sample_actor sample_sprite sample_hash'.split())
    w.writerows(all_frames)
