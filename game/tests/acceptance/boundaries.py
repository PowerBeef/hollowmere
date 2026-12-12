# SPDX-License-Identifier: MIT
"""Regression limits introduced for the 2.0 preview."""
import sys,os
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
sys.path.insert(0,os.path.abspath('engine/tools'))
import contentcheck as cc, limits, scriptc, story, textcheck


def reject(call,pattern=''):
    try:
        call()
    except limits.ContentError as exc:
        if pattern not in str(exc):
            raise
        return
    raise AssertionError('invalid content accepted')

for n in (254,255):
    order,ids=scriptc.event_table({str(i):[] for i in range(n)},[],'max')
    assert ids[order[-1]]==n
reject(lambda:scriptc.event_table({str(i):[] for i in range(256)},[],'too many'))
for t in (0,1,32767):
    cc.script([('msg','OK',t)])
for t in (32768,65535):
    reject(lambda:cc.script([('msg','OK',t)]))
reject(lambda:cc.parse(START=(-.125,1.5,'E')))
reject(lambda:cc.parse(THINGS=[dict(type='key',x=-.25,y=1.5)]))
reject(lambda:cc.build_assets.check_textures({}, {'test':cc.np.zeros((64,64,4))},{}))
reject(lambda:cc.script([('wait',30,60)]))

# A single meandering corridor, alternating which end of each row is open.
def corridor(w,h):
    return cc.parse(MAP=cc.plan(w,h,inner_row=lambda y:('-'*(w-1)+' ') if y%2 else (' '+'-'*(w-1))))
corridor(15,17)
reject(lambda:corridor(16,16),'exceeds 254')
story.LATE.append(('M_PROBE','W'*150))
with redirect_stdout(StringIO()),redirect_stderr(StringIO()):
    if textcheck.main()!=1: raise AssertionError('late overlong line was accepted')
print('Event IDs, signed subtitle ticks, fractional minima, channels, arity, 254/255-step routes and late text passed')
