# SPDX-License-Identifier: MIT
"""Hollowmere 3.0. All sources are synthesized at cartridge build time.

A 'take' is a physical sound plus its room response. For a long loop we
compose through the cut, then fold the release and room tail over the head.
The chip spends one voice on the resulting ensemble, leaving the stereo
field and most of the mixer free for things in the world.
"""
import numpy as np
from scipy.signal import oaconvolve
from synth import SR, secs, tt, sine, hp, lp, bp, reson, normalize, fade_edges
from music import HARMONY, BAR, CALL, ANSWER, fragment

# Preserve the script operands of every legacy slot. Append new sources only.
BANK = """step0 step1 step2 cstep0 cstep1 cbreath cscream jumpscare
door_open door_close door_locked locker_open locker_close pickup paper click
heartbeat ui_move ui_select ui_back amb_ward amb_basement amb_chapel rain
drip thunder whisper musicbox piano stinger braam generator fuse static
pbreath stairs bang glass bell chain slam wind_gust distant_scream lantern
creak musicbox_phrase phone_ring clock_strike match fire fire_out
amb_house overture crossing pursuit motor harmonium count credits afterimage
key battery cartridge latch
stone0 stone1 stone2 tile0 tile1 tile2 carpet0 carpet1 carpet2 water0 water1 water2
parquet0 parquet1 parquet2 choir0 choir1 choir2 concrete0 concrete1 concrete2
card0 card1 card2 card3""".split()
LOOPS = set("cbreath pbreath amb_house amb_ward amb_basement amb_chapel rain static fire overture crossing pursuit motor credits".split())
SURFACES = {
    # heel body, second resonance, friction band, time between heel and toe, room size
    'step': (148, 289, 1720, .082, .30),
    'stone': (111, 516, 2630, .068, .68),
    'tile': (192, 936, 3650, .055, .52),
    'carpet': (103, 203, 750, .093, .12),
    'water': (94, 245, 1990, .108, .79),
    'parquet': (181, 391, 2110, .073, .38),
    'choir': (119, 311, 1440, .088, 1.16),
    'concrete': (128, 474, 1370, .059, .61),
}


def hz(note):
    return 440 * 2**((note - 69)/12)


def put(dst, at, src, gain=1):
    i = secs(at)
    n = min(len(src), len(dst)-i)
    if n > 0:
        dst[i:i+n] += src[:n]*gain


def shape(t, a, z):
    return np.minimum(1, t/a) * np.minimum(1, (t[-1]-t)/z)


def air(r, length, low, high):
    x = bp(r.normal(size=secs(length)), low, high)
    return x / (x.std()+1e-9)


def puff(r, length, low, high, rise=.003, decay=.07):
    t = tt(secs(length))
    return air(r,length,low,high) * shape(t,rise,.012)*np.exp(-t/decay)


def modes(f, tau, ratios=(1, 2.01, 3.03), attack=.002):
    t = tt(secs(min(5*tau, 6)))
    x = np.zeros_like(t)
    for j, ratio in enumerate(ratios):
        if f*ratio < .44*SR:
            x += np.sin(2*np.pi*f*ratio*t)*np.exp(-t*(1+.29*j)/tau)/(1+.59*j)
    return x*shape(t,attack,.05)


def room(x, size, wet):
    """Damped irregular early reflections and a diffuse late field."""
    r = np.random.default_rng(503 + int(1000*size))
    t = tt(secs(1.7*size))
    ir = lp(r.normal(size=len(t)), 2700)*np.exp(-t/(size*.284))*shape(t,.033*size,.05)
    ir /= np.linalg.norm(ir)
    for delay, gain in ((.012,.42),(.029,-.32),(.047,.29),(.081,-.19)):
        ir[secs(delay*size)] += gain
    y = oaconvolve(x, ir)*wet
    y[:len(x)] += x
    return y


def master(x, size=0, wet=.23, loop=False, peak=.91):
    if size:
        y = room(x,size,wet)
    else:
        y = x
    y = lp(hp(y,39),5350,4)
    if loop:
        # Several bars can ring over the downbeat. Keep period sample exact.
        n = len(x)
        y = np.pad(y, (0, (-len(y)) % n)).reshape(-1,n).sum(axis=0)
        # Match the discontinuity while preserving texture either side of it.
        k = secs(.018)
        y[:k] += (y[-1]-y[0]) * np.linspace(1,0,k)**3
    else:
        fade_edges(y, .0009, .043)
    y -= y.mean()
    y = np.tanh(normalize(y,1.57))
    return normalize(y,peak), 0 if loop else None


def struck(r, note, kind):
    f = hz(note)
    if kind == 'comb':
        x = modes(f,.49,(1,2.02,3.996,5.45,8.13),.0015)
        put(x,.003,modes(f*1.003,.53,(1,2.01)),.36)
        put(x,0,puff(r,.04,980,4100,.001,.006),.28)
    elif kind == 'piano':
        x = modes(f,1.07,(1,2.001,3.01,4.023,5.05),.008)
        put(x,.003,modes(f*.9978,.96,(1,2.002,3.015)),.69)
        put(x,0,puff(r,.21,97,530,.004,.032),.26)
    else:
        x = modes(f,1.6,(1,2,3,4),.38)
        put(x,.01,modes(f*1.004,1.4,(1,2)),.69)
    return normalize(x)


def bow(r, note, length, colour=0):
    """Three independent strings, staggered portamento and rosin."""
    f = hz(note)
    t = tt(secs(length))
    vibrato = .0028*np.sin(t*31.3+2*np.sin(2.6*t)+r.random()*6)
    x = np.zeros_like(t)
    for j, drift in enumerate((-.0031,0,.0038)):
        ph = 2*np.pi*np.cumsum(f*(1+drift+vibrato-.018*np.exp(-t*12)*(1-j)))/SR
        for k, strength in enumerate((1,.47,.29,.14,.07,.036),1):
            x += np.sin(ph*k+.7*j)*strength*(1+colour*k*.19)
    x += .095*air(r,length,620,2180)
    return normalize(x * shape(t,length*.35,length*.43) * (.89+.11*np.cos(4*t)))


def bubbles(r,count,length,low=390):
    x = np.zeros(secs(length))
    for _ in range(count):
        f = r.uniform(low,low*3)
        t = tt(secs(.104))
        drop = sine(f*(1-.42*np.exp(-t*135)),len(t))*np.exp(-t*51)*shape(t,.001,.01)
        put(x,r.uniform(0,length-.11),drop,r.uniform(.09,.66))
    return x


def foot(r, surface):
    f, ring, band, offset, size = SURFACES[surface]
    x = np.zeros(secs(.42))
    for at, gain in ((.009,1), (offset+r.uniform(-.012,.012),.54)):
        tone = r.uniform(.91,1.09)
        put(x,at,modes(f*tone,.049,(1,1.46,2.19)),gain)
        put(x,at,modes(ring*tone,.034,(1,1.92,3.81)),.39*gain)
        put(x,at,puff(r,.18,440,band+550,.002,.022),gain*(.12 if surface=='carpet' else .39))
        put(x,at+.026,puff(r,.21,210,band,.039,.065),.28*gain)
    if surface == 'water':
        put(x,.012,bubbles(r,28,.34),.88)
        put(x,.019,puff(r,.32,680,3900,.023,.098),.46)
    if surface in ('step','parquet','choir'):
        put(x,.094,modes(r.uniform(375,475),.062,(1,1.95),.032),.18)
    return master(x,size,.29 if surface!='carpet' else .11)


def weather(r,length,kind):
    t = tt(secs(length))
    x = .22*air(r,length,56,158)*(.67+.26*np.cos(1.19*t)+.07*np.sin(5*t))
    x += .086*air(r,length,173,360)*(.65+.35*np.cos(.84*t+.71))
    if kind in ('rain','amb_house','crossing'):
        x += .075*air(r,length,1290,4600)*(.74+.24*np.sin(1.45*t))
        for _ in range(int(length*19)):
            put(x,r.uniform(0,length),puff(r,.046,870,3400,.001,.008),r.uniform(.03,.24))
        for a in np.arange(.8,length,6.7):
            put(x,a,puff(r,3,90,710,1.2,.96),.49)
            put(x,a+.48,bubbles(r,16,1.7,312),.13)
    elif kind=='amb_basement':
        for f in (73.42,146.9,218,311):
            x += .09*air(r,length,f-2,f+2)*(.52+.48*np.sin(t*.53+f))
        for a in (2,11,12.3,24,37,45.4,54):
            put(x,a,bubbles(r,9,1.16,521),.77)
            put(x,a+.1,modes(146.8,.66,(1,2.1,4.6),.044),.29)
    elif kind=='amb_ward':
        x += .095*air(r,length,415,425)*(.51+.49*np.sin(.71*t))
        for a in (4,17,28,29.6,41,55):
            put(x,a,puff(r,2.1,380,2320,.78,.58),.43)
            put(x,a+.2,modes(291,.52,(1,2.04),.22),.24)
    elif kind=='amb_chapel':
        for f in (146.8,219.7,293.7,438):
            x += .105*air(r,length,f-.65,f+.65)*(.53+.47*np.sin(t*.43+f))
        x += .047*air(r,length,880,1980)*(.5+.5*np.cos(.39*t))
    return x*shape(t,.35,.41)


def ensemble(r, name):
    # Whole bars aligned with the sequencer, even over many title loops.
    bpm_scale = dict(overture=138,credits=159,amb_house=154,amb_basement=143,
                     amb_ward=162,amb_chapel=170,crossing=160)
    bar = bpm_scale[name]*224/SR
    n = bpm_scale[name]*224*24
    x = np.zeros(n)
    if name not in ('overture','credits'):
        x += weather(r,n/SR,name)*.92
    def lay(beat, source, gain):
        i = secs(beat*bar) % n
        count = min(n-i,len(source))
        x[i:i+count] += gain*source[:count]
        x[:len(source)-count] += gain*source[count:]
    if name in ('overture','credits','crossing'):
        for i,(low,mid,high) in enumerate(HARMONY):
            if name=='crossing' and i%4:
                continue
            lay(i,bow(r,low,bar*1.4),.58)
            lay(i+.08,bow(r,mid,bar*1.27),.34)
            if i%4!=3:
                lay(i+.19,bow(r,high,bar*1.15),.23)
            if name!='crossing':
                lay(i,struck(r,low+12,'piano'),.48)
                lay(i+.5,struck(r,high,'piano'),.22)
            if name=='credits' and i%2==0:
                melody = CALL if i%4==0 else ANSWER
                for k,note in enumerate(melody):
                    lay(i+k/3,struck(r,note-12,'piano'),.52-.07*k)
                    lay(i+k/3,bow(r,note-12,bar*.8),.46)
    else:
        # No box notes competing with directional clues. The music has
        # stopped in II: a bending pipe instead of a literal tune.
        cues = {
            'amb_house': [(0,38),(2,45),(5,41),(9,40),(13,34),(17,33),(20,38)],
            'amb_basement': [(3,39),(8,33),(13,38),(19,39)],
            'amb_ward': [(1,50),(3,53),(4,52),(8,46),(12,45),(15,51),(17,50),(21,45)],
            'amb_chapel': [(0,38),(3,45),(7,46),(11,34),(13,41),(17,40),(20,38)],
        }
        for i, note in cues[name]:
            if name=='amb_basement':
                lay(i,modes(hz(note),1.56,(1,2.1,4.55),.5),.26)
            else:
                lay(i,bow(r,note,bar*2.34),.47)
                lay(i+.29,bow(r,note+7,bar*1.59),.21)
            if name=='amb_ward':
                lay(i+.44,struck(r,note+12,'piano')[::-1],.225)
    return master(x,1.62 if name=='amb_chapel' else 1.08,.37,True)


def pursuit(r):
    x = np.zeros(32*33*224)
    for i in range(32):
        f = (38,38,39,33,38,38,34,33)[i//4]
        at = (i+.02*(i%2))*33*224/SR
        put(x,at,bow(r,f+(12 if i%4 in (1,2) else 0),.51,1),.63)
        put(x,at,modes(hz(f),.14,(1,2,3,6),.01),.83 if i%4==0 else .39)
        if i%4==2:
            put(x,at+.27,puff(r,.29,320,1320,.045,.087),.39)
    for i,note in enumerate((62,65,64,63,62,57)):
        put(x,1.1+2.19*i,bow(r,note,2.79,1),.54)
    return master(x,.76,.32,True)


def throat(r, kind):
    """Filtered glottal pulses and turbulent air. Breath, words and screams
    share a vocal tract. A subharmonic arrives late in the Sister's voice.
    """
    if kind in ('count','whisper'):
        n = secs(3.63 if kind=='count' else 1.61)
        x = np.zeros(n)
        # w -> uh -> nasal, stop + rounded oo, unvoiced th -> r -> ee.
        for j,(at, a, b, c, d) in enumerate((
                (.11,305,680,714,1210), (1.12,504,1370,306,812),
                (2.27,430,1240,330,2460))):
            if kind=='whisper' and j>0:
                break
            t = tt(secs(.63))
            f = 191 - 31*t - 8*j + 2*np.sin(t*30)
            ph = 2*np.pi*np.cumsum(f)/SR
            src = r.normal(size=len(t))
            if kind=='count':
                src += sum(.39*np.sin(k*ph)/k**.48 for k in range(1,18))
            def vowel(f1,f2):
                return reson(src,f1,5) + .55*reson(src,f2,8) + .19*reson(src,3050,12)
            w = np.clip((t-.065)*7,0,1)
            v = ((1-w)*vowel(a,b)+w*vowel(c,d))*shape(t,.1,.24)
            if not j:
                v = v*(1-np.clip((t-.28)*6,0,1)) + .58*reson(src,288,4)*np.sin(np.pi*np.clip((t-.31)/.29,0,1))
            if j==1:
                put(x,at-.041,puff(r,.124,2950,5530,.002,.022),.18)
            if j==2:
                put(x,at-.19,puff(r,.23,1900,4880,.082,.16),.069)
            put(x,at,v)
        if kind=='whisper':
            put(x,.58,puff(r,.93,1040,3460,.33,.41),.19)
        else:
            put(x,2.96,lp(x[:secs(.58)][::-1],860),.27)
        return master(x,1.08,.42)
    if kind in ('pbreath','cbreath'):
        player = kind=='pbreath'
        cycle = 1.26 if player else 3.34
        x = np.zeros(secs(3*cycle))
        for i in range(3):
            for ex in (0,1):
                length = (.39 if not ex else .48)*cycle
                t = tt(secs(length))
                freq = (884 if ex else 1450) if player else (388 if ex else 748)
                v = air(r,length,freq*.64,freq*1.42)*.19
                v += air(r,length,2110,3390)*.057
                if not player:
                    v += .17*sine(166-28*t+4*np.sin(35*t),len(t))
                    v *= .72+.21*np.cos(29*t)+.07*np.sin(54*t)
                put(x,(i+.46*ex)*cycle,v*shape(t,length*.42,length*.53),[1,.73,.91][i])
        return master(x,.26 if player else .8,.19,True,.64)
    length = 2.46
    t = tt(secs(length))
    f = np.interp(t,[0,.06,.25,.49,1,1.8,length],[151,321,618,541,484,231,123])
    f *= 1+.041*np.sin(38*t)+.009*np.sin(119*t)
    ph = np.cumsum(2*np.pi*f/SR)
    src = sum(np.sin(k*ph)/k**.65 for k in range(1,9))
    src += .45*np.sin(.501*ph)*np.minimum(1,t*3)+.42*air(r,length,444,3510)
    v = (.27*src+reson(src,830,3)+reson(src,1300,4)+reson(src,2710,6))*shape(t,.046,1.64)
    if kind=='distant_scream':
        return master(lp(v,1240),1.65,.86,peak=.73)
    if kind=='jumpscare':
        v = np.tanh(v*2.6)
        put(v,0,modes(73,.29,(1,1.46,2.93)),1.3)
        put(v,.012,puff(r,.34,98,3100,.005,.065),.87)
    return master(v,.74,.31,peak=.88)


def mechanism(r,name):
    """Small impacts layered at the times of physical contact."""
    metal = (1,1.48,2.63,4.27,5.91)
    wood = (1,1.6,2.04,3.31)
    x = np.zeros(secs(1.27))
    def hit(at,f,gain=1,hard=False,decay=.055):
        put(x,at,modes(f,decay,metal if hard else wood),gain)
        put(x,at,puff(r,.12,577,4780 if hard else 1730,.001,.016),gain*.38)
    if name in ('door_open','creak','locker_open'):
        locker = name=='locker_open'
        if name!='creak':
            hit(.005,495,.68,True)
            hit(.059,181,.9)
        t = tt(secs(.85))
        f = (483 if locker else 318 if name=='creak' else 227)
        f = f*(1+.34*np.sin(t*4)+.052*np.sin(t*36)+.031*np.sin(t*97))
        hinge = (sine(f,len(t))+.5*sine(2.01*f,len(t))+.3*air(r,.85,390,1440))
        hinge *= (.61+.37*np.sin(71*t+np.sin(42*t)))*shape(t,.2,.42)
        put(x,.11,hinge,.69)
        hit(.81,358 if locker else 118,.39,locker)
    elif name in ('door_close','locker_close','slam','bang','door_locked'):
        hard = name in ('locker_close','door_locked')
        hit(.023,246 if hard else 109,1,hard,.097)
        hit(.082,453 if hard else 176,.49,True)
        hit(.115,785,.27,True)
        if name in ('slam','bang'):
            hit(.007,63,1.65,False,.17)
            put(x,.01,puff(r,.72,75,825,.004,.12),1.07)
            hit(.269 if name=='slam' else .51,355,.4,True,.18)
        if name=='door_locked':
            hit(.198,355,.64,True)
            hit(.236,569,.51,True)
    elif name in ('chain','glass','key','pickup'):
        count = dict(chain=15,glass=29,key=5,pickup=3)[name]
        for i in range(count):
            at = .01+i*r.uniform(.032,.058)*(1 if name!='glass' else .63)
            f = r.choice([811,958,1322,1560]) if name!='glass' else r.uniform(1040,3530)
            hit(at,f*(.51 if name=='chain' else 1),.81**(i*.38),True,.14)
        if name=='glass':
            put(x,0,puff(r,.52,950,5100,.003,.091),1.14)
        if name in ('key','pickup'):
            put(x,.092,modes(hz(86 if name=='key' else 81),.34),.77)
    elif name=='paper':
        for at,d in ((0,.026),(.09,.072),(.21,.046),(.36,.023)):
            put(x,at,puff(r,.28,620,4100,d,d*1.66),1)
            hit(at+.005,r.uniform(179,273),.22)
    elif name=='match':
        put(x,0,puff(r,.18,860,3800,.088,.056),1)
        put(x,.113,puff(r,.38,205,3420,.023,.137),.83)
        hit(.116,237,.49)
    else:
        # Body, contact, rebound, latch. Small UI sounds end quickly.
        f, pitch, wait, length = {
            'battery':(178,407,.156,.36), 'cartridge':(435,721,.08,.28),
            'click':(423,966,.022,.144), 'latch':(278,570,.12,.42),
            'fuse':(218,1211,.063,.32), 'lantern':(313,1190,.31,.82),
            'ui_move':(660,1318,.009,.058), 'ui_back':(588,440,.056,.178),
            'ui_select':(588,880,.048,.225),
        }[name]
        hit(.001,f,.76,False,.015)
        hit(wait,pitch,.64,True,.034)
        if name=='battery':
            hit(.073,196,.52)
        if name=='fuse':
            put(x,.064,puff(r,.16,1670,5400,.002,.04),.61)
        if name=='lantern':
            put(x,.07,modes(587,.3,metal),.47)
        return master(x[:secs(length)],peak=.69 if name.startswith('ui') else .94)
    return master(x,.8 if name in ('slam','bang','chain','glass','creak') else .31,.31)


def render(name):
    r = np.random.default_rng(3107+13*BANK.index(name))
    if name[:-1] in SURFACES:
        return foot(r,name[:-1])
    if name in ('overture','crossing','credits') or name.startswith('amb_'):
        return ensemble(r,name)
    if name=='pursuit':
        return pursuit(r)
    if name in ('whisper','count','cbreath','pbreath','cscream','jumpscare','distant_scream'):
        return throat(r,name)
    if name in ('piano','musicbox','harmonium'):
        instr = dict(musicbox='comb', piano='piano', harmonium='organ')[name]
        return master(struck(r,72,instr),.65,.21)
    if name in ('musicbox_phrase','afterimage'):
        x = np.zeros(secs(14 if name=='musicbox_phrase' else 7))
        notes = fragment()[0]
        if name=='afterimage':
            notes = [(22+i*49,n,210) for i,n in enumerate(CALL)]
        for t, key, vel in notes:
            at = t*224/SR
            put(x,at,struck(r,key,'comb'),vel/255)
            if at>.023:
                put(x,at-.023,modes(184,.018),.062)
        if name=='musicbox_phrase':
            put(x,11.81,modes(179,.053),.12)
            put(x,11.93,modes(236,.031),.11)
        return master(x,.93,.27)
    if name=='rain':
        return master(weather(r,16,name),loop=True)
    if name in ('generator','motor'):
        start = name=='generator'
        t = tt(secs(3.4 if start else 11.5))
        f = 49.1+.41*np.sin(t*4)+.12*np.sin(28*t)
        if start:
            f *= np.interp(t,[0,.22,.61,.78,1.16,1.5,1.93,3.4],[.2,.79,.41,.9,.51,1.15,1,1])
        ph = np.cumsum(f*2*np.pi/SR)
        x = sum(np.sin(ph*k)/k**.73 for k in (1,2,3,5,7,12))
        x += .31*air(r,t.size/SR,108,960)*np.maximum(0,np.sin(ph*.5))
        if start:
            x *= shape(t,.14,1.14)
            put(x,0,modes(177,.094),1.8)
        return master(x,.62,.29,not start)
    if name in ('fire','static'):
        x = air(r,9.1,83,598) * .25
        x += air(r,9.1,992,4516)*(.36 if name=='static' else .058)
        for _ in range(160):
            put(x,r.uniform(0,9),puff(r,.067,793,3641,.001,.006),r.uniform(.05,1.1))
        return master(x,loop=True)
    if name in ('fire_out','thunder','wind_gust'):
        length = dict(fire_out=1.4,thunder=6.2,wind_gust=4.14)[name]
        x = puff(r,length,54,361,.07,length*.31)
        if name=='fire_out':
            x += puff(r,length,463,3718,.089,.36)
        if name=='thunder':
            for at in (0,.19,.62,1.28,2.61):
                put(x,at,puff(r,2.42,42,165,.018,.71),1.73/(1+at))
        if name=='wind_gust':
            x += air(r,length,479,519)*.52
            x *= shape(tt(len(x)),1.72,1.29)
        return master(x,.94,.37)
    if name in ('cstep0','cstep1','stairs','drip'):
        if name=='drip':
            return master(bubbles(r,4,.49,837),1.03,.49)
        x = np.zeros(secs(1.51 if name=='stairs' else .66))
        for at in ([.01,.43,.84,1.2] if name=='stairs' else [.009]):
            put(x,at,modes(r.uniform(76,101),.086,(1,1.49,2.33)),1)
            put(x,at,puff(r,.26,392,2420,.006,.034),.49)
            put(x,at+.075,puff(r,.39,152,1090,.101,.14),.36)
            if name!='stairs':
                put(x,at+.086,bubbles(r,17,.43),.37)
                put(x,at+.27,modes(439 if name=='cstep1' else 274,.07),.23)
        return master(x,.55,.38)
    if name=='heartbeat':
        x = np.zeros(secs(.228))
        put(x,.003,modes(79,.047,(1,1.91,2.93),.011),1)
        put(x,.103,modes(104,.032,(1,1.83),.007),.66)
        return master(x,peak=.82)
    if name in ('clock_strike','bell','phone_ring'):
        f = dict(clock_strike=293.66,bell=146.83,phone_ring=881)[name]
        x = np.zeros(secs(2.34 if name!='bell' else 5))
        phone = name=='phone_ring'
        for i in range(13 if phone else 1):
            at = .057*i+(i>6)*.37
            put(x,at,modes(f*(1+.117*(i%2)),.09 if phone else 1.17,(1,1.2,2.008,2.73,4.09)),1)
            put(x,at+.007,modes(f*1.004,.11 if phone else .84,(1,1.51,2.03)),.81)
        return master(x,.42 if phone else 1.25,.38)
    if name.startswith('card') or name in ('braam','stinger'):
        notes = dict(card0=(62,65,64),card1=(38,39,33),card2=(77,76,74),
                     card3=(51,50,45),braam=(38,33,39),stinger=(75,76,81))[name]
        x = np.zeros(secs(2.22))
        for i,key in enumerate(notes):
            at = i*(.036 if name in ('braam','stinger') else .323)
            put(x,at,struck(r,key,'comb' if name=='card2' else 'piano'),.84)
            put(x,at,bow(r,key-12,1.53,.7),.48)
        return master(x,.97,.4)
    return mechanism(r,name)


SOUNDS = {name: (lambda key=name: render(key), name in LOOPS) for name in BANK}
