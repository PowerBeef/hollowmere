# SPDX-License-Identifier: MIT
"""Material passes at cartridge resolution. Every operation runs at build time."""
import hashlib
from pathlib import Path
import numpy as np

ISLAND=Path(__file__).resolve().parents[1]/'assets/atelier/island.png'


def fingerprint():
    return hashlib.sha256(ISLAND.read_bytes()).hexdigest()


def metal(name):
    y,x=np.mgrid[:64,:64]
    grain=np.random.default_rng(271).normal(0,.04,(64,64))
    if name in ('opal','wardlamp','redglass'):
        dist=np.hypot((x-32)/37,(y-31)/34)
        glow=np.clip(1.6-dist,0,1)
        warm={'opal':[1.,.77,.29],'redglass':[1.,.36,.085],'wardlamp':[.44,.9,.99]}[name]
        a=glow[...,None]*warm + (1-dist.clip(0,1))[...,None]*[.55,.27,.24]
        a[:,[0,1,30,31,62,63]]=[.15,.087,.061]
        a[[0,1,2,55,56,57,58,59,60,61,62,63]]=[.25,.115,.06]
        a[[2,55]]=[.81,.56,.21]
        a[3:9]*=.4
        if name=='redglass':a[33:36]=[.23,.11,.06]
        return np.clip(a,0,1)
    if name=='divider':
        bend=x+3*np.sin(y*.087)
        a=(.83+.19*np.sin(.19*bend)+.14*np.cos(.47*bend)+grain)[...,None]*[.38,.63,.62]
        a[:8]=[.79,.81,.68]
        a[2:5,22:34]=[.11,.15,.17]
        a[[9,42,44,54,62]]*=[.38,.5,.52]
        a[46:53]*=[1.6,1.34,1.04]
        return a.clip(0,1)
    if name=='archstone':
        a=(.86+grain+.08*np.cos(x//16*1.7))[...,None]*[.41,.39,.33]
        a[:,::16]*=.26;a[:,1::16]*=1.34
        a[[0,6,49,61]]*=.35;a[[3,51,57]]*=1.4
        return a
    if name=='moss':
        a=(.74+grain+.19*np.cos(.19*x))[...,None]*[.49,.41,.30]
        a[:17]*=1.28;a[18:24]*=.52
        a[[2,13,26,51,59]]=[.84,.62,.28]
        a[[7,22,27,30,55,62]]*=.38
        a[(abs(x-32)+abs(y-40)*1.8)<13]=[.72,.47,.20]
        return a.clip(0,1)
    color={'tassel':[.92,.64,.23],'copper':[.54,.26,.13],
           'charcoal':[.145,.102,.08],'chain':[.42,.32,.18]}[name]
    a=(.68+.26*np.sin(x*.13)+.15*np.cos(y*.28)+grain)[...,None]*color
    a[[6,9,56,60]]*=1.48
    return a.clip(0,1)


def curtain_masks():
    """The folded cloth and its edges at the native 64 by 128 wall resolution."""
    y,x = np.mgrid[:128,:64]
    edge = np.minimum(x,63-x)
    waist = np.minimum(1.,np.abs((y-66)/np.where(y<66,56.,41.)))
    outer = 3.0+1.85*(1-waist**2)
    inner = 11.75+6.7*waist**1.55
    fold = (edge-outer)/(inner-outer)
    hem = 107+1.75*np.cos(fold*5*np.pi)
    fabric = (fold>=0)&(fold<=1)&(y>=9)&(y<hem)
    return fabric, fold, hem


def window(img,kind):
    """Paint back to front. The sill, rails and glazing share no foreground pass."""
    y,x = np.mgrid[:128,:64]
    edge = np.minimum(x,63-x)
    out = img.copy()
    fabric, fold, hem = curtain_masks()
    # Recess, wooden frame and raised sill.
    out[11:94,7:57] *= .30
    out[13:91,8:56] = [.27,.17,.10]
    out[14:90,10:54] = [.50,.35,.21]
    out[15:89,11:53] = [.059,.07,.091]
    # Cold night sky, pines and reflected light beyond the glass.
    sky = .36+.62*np.exp(-((y-46)/17)**2)
    sky += .12*np.cos(.36*y+.145*x+np.cos(.29*x))
    sky *= .61+.43*np.exp(-((x-23)/21)**2)
    lake = (.38+.26*np.sin(y*2.1+.6*np.sin(x*.4)))*np.exp(-((x-18)/15)**2)
    sky = np.where(y>67,lake+.12,sky)
    for cx,h in [(10,39),(16,25),(19,23),(27,20),(31,28),(35,38),(40,21),(49,34)]:
        delta = y-(67-h)
        pine = (abs(x-cx)<(.06*delta+.092*(delta%6)+.18))&(delta>0)&(y<=67)
        sky[pine] *= .25
    pane = (edge>=12)&(y>=16)&(y<88)
    out[pane] = sky[pane,None]*[.32,.87,1.10]
    bars = pane&(((x>=30)&(x<=33))|((y-16)%18<2))
    out[bars] = [.066,.089,.097]
    out[bars&((x==32)|((y-16)%18==1))] = [.39,.46,.46]
    out[94:97,6:58] *= .45
    out[88:94,5:59] = [.35,.22,.11]
    out[88:90,5:59] = [.65,.65,.53]
    out[92,5:59] = [.54,.37,.21]
    # Shadow on the recess, then uninterrupted velvet from rail to hem.
    out[(fold>1)&(fold<1.29)&(y>10)&(y<hem+1)] *= .47
    tone = [.15,.32,.31] if kind in ('tile_kitchen','paper_stripe','tile_bath','paper_floral') else [.48,.065,.092]
    pleat = .70+.26*np.cos(5*np.pi*fold)+.085*np.sin(y*.11+fold)
    pleat += .22*np.exp(-((fold-.94)/.11)**2)
    pleat *= np.clip(.78+(y-9)/30,.50,1)*np.clip((124-y)/31,.68,1)
    out[fabric] = pleat[fabric,None]*tone
    out[fabric&(fold>.92)] *= [1.39,1.56,1.28]
    out[fabric&(y>hem-3)] *= [.65,.67,.63]
    band = fabric&(y>=63)&(y<68)
    out[band] = [.69,.423,.146]
    out[band&(y==64)] = [.96,.77,.39]
    out[band&(y==67)] *= .35
    out[(edge==8)&(y>=68)&(y<74)] = [.73,.465,.20]
    out[(abs(edge-8)<=1)&(y>=73)&(y<76)] = [.75,.51,.22]
    out[6:9,2:62] = [.44,.245,.093]
    out[6,2:62] = [.87,.63,.27]
    out[(np.hypot(edge-3,y-7)<2)] = [.82,.53,.205]
    return out.clip(0,1)


def surface(kind, img, *, plain=True):
    """Material effects belong underneath joinery, drapery and wall art."""
    y,x = np.mgrid[:128,:64]
    out = img.copy()
    cool=(.56+.44*np.cos(x*.097))*np.exp(-((y-46)/56)**2)
    if kind.startswith('paper_'):
        out=out*[.94,.91,.94]
        if kind=='paper_red':out=out*[.91,.8,1.08]
    if kind in ('stone_cellar','stone_well','pipes_cellar','brick_cellar','tile_bath'):
        out=out*[.82,.99,1.08]
        pools=np.clip((y-68)/54,0,.8)*(.5+.5*np.sin(.22*x+.22*np.sin(y*.16)))
        out*=1-pools[...,None]*[.64,.31,.34]
        out+=cool[...,None]*[.001,.024,.045]
        if 'cellar' in kind:
            # Calcified joints with riveted iron straps, drainage and patina.
            out[8:16]*=.57;out[10:12]*=1.7
            out[103:116]*=[.64,.88,1.04]
            out[113:115]=[.08,.10,.105]
            out[115,::3]=[.44,.59,.54]
            if kind=='pipes_cellar':
                out[[18,69,72]]=[.37,.228,.105]
                out[[19,73]]=[.68,.46,.21]
                out[74:80]*=.53
    if kind in ('panel_oak','panel_oak_deep'):
        out=out*[1,.88,.8]+cool[...,None]*[.014,.025,.036]
        if plain:
            edge=np.minimum(x,63-x)
            out[((edge==5)|(edge==8))&(y>14)&(y<100)]=[.65,.39,.159]
            out[[16,84,116]]=[.64,.43,.2]
            diamond=np.abs(x-32)+np.abs(y-51)*.6
            out[abs(diamond-15)<1]=[.55,.33,.159]
            out[abs(diamond-13)<.78]=[.11,.059,.039]
            out[np.hypot(x-32,y-51)<3]=[.79,.46,.172]
    if kind=='chapel_wall':
        # Carved, recessed lancets in the masonry, with fluted reveals.
        edge=np.minimum(x,63-x)
        u=np.abs(x-31.5)
        curve=np.hypot(u+12,np.maximum(0,54-y))-36
        arch=np.maximum.reduce([curve,u-24.,y-93.])
        out=out*[.78,.91,1.06]
        out[arch<-3]*=.79
        out[abs(arch+3)<1.25]*=1.32
        out[abs(arch)<1.25]*=.36
        out[abs(arch-2)<.8]=[.61,.41,.21]
        out[edge==2]*=1.4
        out[edge==1]*=.47
        out[95:]*=[.85,.69,.64];out[[96,101,116]]=[.64,.402,.18]
    if kind=='attic_boards':
        out*=np.array([.90,.90,.96]);out[[12,100,110]]*=.4
        out[[14,102,112]]*=1.30
    if kind in ('tile_kitchen','tile_bath'):
        out=out*[.78,.98,1.]
        out[65:76]*=[.24,.54,.57]
        out[[63,77]]*=.31
        out[[64,76]]*=[.79,.87,.74]
    if kind=='library_shelves':out=out*[1.13,.94,.80]
    return out.clip(0,1)


def wall(name, img):
    if name.startswith('rose_') or name == 'window:chapel_wall':
        return img.copy()
    # Composites already received their material pass in walltex.backdrop.
    # Only the light in the room should fall across the finished layers.
    out = img.copy() if ':' in name else surface(name, img)
    y,x = np.mgrid[:128,:64]
    dark=.58+.46*np.minimum(1,np.minimum(y/23,(128-y)/33))
    out*=dark[...,None]

    if name.endswith(':sconce'):
        radius=np.hypot((x-32)*1.18,(y-39)*.79)
        a=np.maximum(0,1-radius/36)**2
        out+=a[...,None]*[.79,.36,.085]
        out[(radius<3.35)]=[1,.94,.62]
    return out.clip(0,1)


def flat(name,img):
    y,x=np.mgrid[:64,:64]
    out=img.copy()
    rng=np.random.default_rng(1324)
    if name in ('floor_flagstone','floor_concrete','floor_stone'):
        # Cut slabs with a polished bevel, moss in the joints, thin wet glints.
        xx=(x+16*(y//32))%32; yy=y%32
        edge=np.minimum.reduce([xx,yy,31-xx,31-yy])
        wet=.5+.23*np.sin(x*.19635+y*.0982)+.20*np.cos(y*.3927+np.cos(x*.19635))+.07*np.sin(x*.7854)
        out=out*.57+[.081,.119,.138]
        out*=rng.uniform(.95,1.04,(64,64,1))
        out[wet>.65]*=[.60,.72,.9]
        out[(wet>.64)&(wet<.69)]+=[.055,.094,.11]
        out[(xx==1)|(yy==1)]*=1.4;out[edge==0]*=.43
    if name in ('floor_parquet','floor_boards','floor_carpet'):
        out*=np.array([1.07,.94,.80])
        out*=np.where((x%16==0)|(y%32==0),.7,1)[...,None]
        if name=='floor_carpet':
            out=out*[.80,.82,1.06]+[.006,.015,.028]
    if name=='floor_choir':
        out=out*[.81,.86,.98]
        k=np.minimum(x,63-x)
        out[k<6]=[.09,.033,.05]
        out[k==5]=[.68,.41,.13]
        out[(k==3)&(y%8<2)]=[.88,.56,.22]
    if name in ('ceil_ornate','ceil_beams','ceil_vault','ceil_plaster'):
        edge=np.minimum.reduce([x,y,63-x,63-y])
        if name=='ceil_ornate':
            out[edge<4]*=.36;out[edge==4]=[.78,.58,.32]
            out[np.abs(np.hypot(x-32,y-32)-19)<1.6]*=.6
        if name=='ceil_beams':
            out[(y<6)]*=[.72,.54,.42];out[y==5]*=.38
            out[y==6]=[.47,.33,.18]
        out*=[.75,.81,.87]
    return out.clip(0,1)


def textile(name,img):
    out=img.copy()
    y,x=np.mgrid[:64,:64]
    if name in ('quilt','linen','ticking','sheet'):
        folds=np.sin(.237*x+1.25*np.cos(y*.10))+.62*np.cos(x*.41+.2*y)
        out*= (.89+.105*folds)[...,None]
        if name=='quilt':
            out=(.86+.086*folds)[...,None]*[.48,.615,.58]
            out[[5,9,49,51,57]]*=[.36,.55,.62]
            out[[11,45,54,59]]=[.78,.76,.61]
            out[:,::16]*=.78
    if name in ('velvet_green','velvet_red','seat_back_green','seat_back_red'):
        k=.72+.28*np.sin(np.pi*y/64)
        out*=k[...,None]
        out*= [1.12,.8,.85] if 'red' in name else [.7,1.,.97]
    if name=='tablecloth':
        out*=.82+.16*np.cos(x[...,None]*.098)
        for i in [2,8,55,61]:out[i]=[.5,.29,.18]
        for i in [14,46]:
            r=np.hypot(x-i,y-32)
            out[r<10]*=.54;out[r<8]=[.45,.20,.16];out[r<6]=[.78,.6,.39]
    if name in ('pew_end','pew_back','pew_lining','wood_dark','wood_oak','wood_darkv'):
        out*=np.array([1.02,.86,.76])
        if name=='pew_back':
            k=np.minimum(y,63-y)
            out[k<5]*=.35;out[k==4]=[.57,.355,.157]
            u=x%32
            out[((u==4)|(u==28))&(k>12)]*=[1.55,1.60,1.23]
            out[(np.abs(u-16)+.46*abs(y-32)<4)]=[.69,.47,.19]
    if name=='iron_bars':
        out=out*[.70,.98,.96]
        out[[3,6,36]]=[.76,.667,.45]
    if name=='altar_cloth':
        out=out*[.88,.74,.83]
        out[:,[3,6,57,60]]=[.75,.53,.21]
        out[55]=[.91,.72,.32]
        out[(y>57)&(x%4==1)]=[.83,.64,.26]
    if name in ('machine','generator','boiler_plate','fusebox'):
        out*=np.array([.86,1.05,1.04])
        out[[1,62]]*=.49
        out[np.hypot((x%16)-7,y-6)<1.7]=[.72,.49,.24]
    return out.clip(0,1)


def finish(walls,flats,props):
    return ({n:wall(n,v) for n,v in walls.items()},
            {n:flat(n,v) for n,v in flats.items()},
            {n:textile(n,v) for n,v in props.items()})


def accents(name,im,idx):
    # Resolve masks independently per mip. Use dedicated *inputs* to the light
    # LUT. These affect visible light only, never the creature's sensing grid.
    if not (name.startswith('window:') or name.endswith(':sconce') or
            name in ('opal','wardlamp','redglass')):
        return idx
    out=idx.copy()
    r,g,b=im.transpose(2,0,1)
    if name.startswith('window:') or name=='wardlamp':
        mask=(b>r*1.48)&(g>r*1.32)&(b>.21)
        if name.startswith('window:'):
            # Blue fabric must never inherit the moonlight floor of the sky.
            # Only unmixed glass texels may keep it at a distance.
            drape,_,_ = curtain_masks()
            h,w = r.shape
            mask &= ~drape.reshape(h,128//h,w,64//w).any(axis=(1,3))
        out[mask]=226+np.digitize(b[mask],[.39,.60,.82])
    else:
        mask=(r>.48)&(r>b*1.46)&(g>.19)
        if name.endswith(':sconce'):
            y,x=np.mgrid[:r.shape[0],:r.shape[1]]*(64/r.shape[1])
            mask &= np.hypot(x-32,y-39)<15
        out[mask]=230+np.digitize(r[mask]*.5+g[mask]*.5,[.56,.71,.87])
    return out


def glow(im, idx, lit):
    """A baked model's own light (art/workshop, group 'glow'), kept apart from
    the shading of what is round it: the cool lamp's four steps or the warm
    ones, by the picture's colour. As with accents, only what is seen changes."""
    out = idx.copy()
    r, g, b = im.transpose(2, 0, 1)
    cool = lit & (b > r)
    warm = lit & ~cool
    out[cool] = 226 + np.digitize(b[cool], [.55, .70, .86])
    out[warm] = 230 + np.digitize(r[warm] * .5 + g[warm] * .5, [.50, .64, .78])
    return out
