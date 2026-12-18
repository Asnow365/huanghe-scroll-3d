"""Hukou. Local flow is +Z. Use the caller's watercity transform."""
from math import sin,cos,sqrt,pi
from random import Random
from watercity import tri,q,tint

__all__=('cascade',)
_SEDIMENT=0xc2904c
_FROTH=0xf6e8cb


def _smooth(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)


def _surface(u,t):
    # One continuous sheet. t = -1 is the approach, 0 the crest,
    # 1 the toe of the cataract and 2 the end of the tailwater.
    a=u*u
    crest=-1.22+1.46*a+1.49*(1-sqrt(max(0,1-a)))
    flute=.031*sin(41*u)+.022*sin(76*u+1.6)+.048*cos(12*u)
    crest+=flute*.81
    h=1.75+flute*.66
    throw=.915-.34*a+flute
    if t<0:
        z=crest+t*(14+crest)
        x=u*(2.58+1.78*_smooth(-t))
        y=h*_smooth((z+14)/11.7)
        y+=min(1,(14+z)*.7)*(.027*sin(8*x+5*z)+.018*cos(15*x-3*z))*min(1,-t*15)
        return x,y,z
    if t<=1:
        x=u*(2.58-.52*a*t**1.38)
        z=crest+throw*t+.038*sin(19*u+6*t)*sin(pi*t)
        y=h*(1-t*t)+.106*t+.038*sin(17*u+4*t)*sin(pi*t)
        return x,y,z
    k=t-1
    z=crest+throw+k*(11.4-crest-throw)
    x=u*(2.58-.52*a+2.48*_smooth((z-2.4)/9))
    y=(1-k)*(.106+(1-k)*min(1,k*24)*(.049*sin(11*x+7*z)+.033*cos(9*z-14*x)))
    return x,y,z


def _river(rng):
    ts=[-1,-.87,-.72,-.59,-.47,-.35,-.25,-.17,-.11,-.068,-.033,-.014,
        0,.16,.31,.46,.61,.75,.88,1,1.026,1.054,1.09,1.134,1.19,1.25,
        1.315,1.39,1.48,1.59,1.71,1.84,2]
    for i in range(85):
        u=i/42-1
        row=[_surface(u,t) for t in ts]
        if i:
            grain=.96+.054*cos(26*u)+.054*sin(59*u)
            for j,t in enumerate(ts[1:]):
                if t<=0:
                    col=tint(_SEDIMENT,1.01+.061*sin(u*11+t*9)+rng.uniform(-.03,.02))
                elif t<=1:
                    col=tint(0xd5a252,grain+.07*t+.026*cos(18*t+53*u))
                else:
                    col=tint(0xc69859,1.01+.12*(2-t)+rng.uniform(-.05,.05))
                q(prev[j],prev[j+1],row[j+1],row[j],col,6)
        prev=row

    # Slender aerated seams follow the acceleration over the lip.
    for i in range(108):
        u=rng.uniform(-.985,.985)
        if i<72:
            start=rng.uniform(-.097,.51)
            stop=min(1.066,start+rng.uniform(.24,.94))
            w=rng.uniform(.003,.014)
        else:
            start=rng.uniform(-.8,-.1)
            stop=start+rng.uniform(.02,.091)
            w=rng.uniform(.003,.008)
        shade=rng.choice((0xf9e6bc,0xeac681,0xefd49a,0xffedc7))
        for j in range(8):
            a=j/7
            t=start+(stop-start)*a
            thick=w*(.09+sin(pi*a))*(1+.2*sin(55*u+j))
            flow=min(1,max(0,4*t))
            x,y,z=_surface(u+.004*sin(8*a+30*u),t)
            y+=.024-.013*flow
            z+=flow*.029
            c,d=(x-thick*2.2,y,z),(x+thick*2.2,y,z)
            if j:q(l,c,d,r,shade,7)
            l,r=c,d


def _boil(rng):
    # Breaking whitewater and torn foam rafts spread out into the gorge.
    for i in range(265):
        u=rng.uniform(-.96,.96)
        k=rng.random()**3*.796
        x,y,z=_surface(u,1+k)
        reach=(1-k)**1.1
        h=rng.uniform(.074,.36)*reach
        w=rng.uniform(.04,.203)
        length=rng.uniform(.24,.74)+k*.98
        drift=-.14*u+rng.uniform(-.11,.11)
        hue=rng.choice((0xfff2d6,0xf3e1c1,0xfbf1d9,0xe9d2a9))
        for j in range(5):
            a=j*.25
            spread=w*(.06+sin(pi*a)**.63)
            xx=x+drift*a+.044*sin(j*2+i)
            zz=z+length*(a-.23)
            yy=y+h*sin(pi*a)**1.5
            l=(xx-spread,yy-.016,zz)
            r=(xx+spread,yy+.022,zz-.04)
            m=(xx,yy+h*.43,zz+.055)
            if j:
                q(L,l,m,M,hue,7)
                q(M,m,r,R,tint(hue,.946),7)
            L,M,R=l,m,r
    # Backlit drops lifted by the hydraulic jump, never billboard spheres.
    for i in range(345):
        u=rng.uniform(-.94,.94)
        x,y,z=_surface(u,1+rng.uniform(0,.084))
        a=rng.random()
        y+=.11+rng.uniform(.19,.9)*4*a*(1-a)
        z+=a*.45
        r=rng.uniform(.009,.033)
        b=(x-.042*u,y+r*(3-5*a),z+2*r)
        p=(x-r,y,z)
        v=(x+r,y,z)
        w=(x,y-r,z-r)
        tri(p,v,b,_FROTH,7)
        tri(v,w,b,_FROTH,7)
        tri(w,p,b,_FROTH,7)


def _edge(z):
    return (4.08-1.72*_smooth((z+13.7)/15)-.61*_smooth((z-1.12)/1.5)
            +2.64*_smooth((z-2.8)/8.2))


def _bed(z):
    return .13+1.82*_smooth((z+14)/11.4)*(1-_smooth((z-1.1)/8.8))


def _slab(rng,x,y,z,w,h,d):
    # Spalled sandstone with a dark basal joint and a worn chamfer.
    n=6
    hue=rng.choice((0xa7805f,0x946648,0x81604b,0xaf865f,0xb39371))
    cuts=[(w*cos(pi*i/3+.22)*rng.uniform(.79,1.18),
           d*sin(pi*i/3+.22)*rng.uniform(.84,1.16)) for i in range(n)]
    for f,scale,k in ((0,.91,0),(.21,1,.59),(.86,.97,.87),(1,.82,1.05)):
        row=[(x+dx*scale,y+h*f+.047*dx,z+dz*scale) for dx,dz in cuts]
        if f:
            for j in range(n):
                q(prev[j-1],row[j-1],row[j],prev[j],tint(hue,k))
        prev=row
    for j in range(1,n-1):
        tri(row[0],row[j+1],row[j],tint(hue,1.16))


def _bank(s,rng):
    # Beds project different distances over the undercut toe of the wall.
    levels=((.04,-.15,0x584132),(.08,.16,0x644534),(-.067,.19,0x715137),
            (-.09,.33,0x896045),(.02,.38,0x997057),(.1,.415,0x614938),
            (-.025,.45,0x6b4c38),(-.061,.63,0x8a694f),(.095,.665,0x997151),
            (.12,.724,0x644e40),(.012,.77,0x795844),(.054,.934,0x986c4b),
            (.153,1,0xb1855e))
    for i in range(45):
        z=-14+i*.6
        if 0<i<44:z+=rng.uniform(-.148,.148)
        w=_edge(z)+.078*sin(3*z+s)+rng.uniform(-.08,.08)
        height=_bed(z)*(.99+.023*sin(z*2+s)+rng.uniform(-.03,.041))
        row=[]
        for a,b,_ in levels:
            row.append((s*(w+a+rng.uniform(-.03,.03)),b*(height+.12)-.12,z))
        row.extend(((s*(w+.54),height+.053,z),
                    (s*(w+.77),height+.069,z),
                    (s*5.65,height*.79,z),(s*rng.uniform(6.04,6.36),-.12,z)))
        if i:
            for j in range(len(row)-1):
                col=levels[j+1][2] if j+1<len(levels) else (0xad875f,0xb79774,0x9f7e62,0x83644e)[j-12]
                panel=[prev[j],row[j],row[j+1],prev[j+1]]
                q(*(panel if s>0 else panel[::-1]),tint(col,rng.uniform(.9,1.09)))
        prev=row
    for i in range(35):
        z=rng.uniform(-12.9,10.9)
        x=_edge(z)
        h=_bed(z)
        if i<24:
            _slab(rng,s*(x+rng.uniform(.24,1.25)),h-.152,z,
                  rng.uniform(.28,.75),rng.uniform(.19,.39),rng.uniform(.26,.78))
        else:
            _slab(rng,s*(x+.083),-.075,z,rng.uniform(.28,.61),
                  rng.uniform(.24,.65),rng.uniform(.24,.78))


def cascade():
    """Append the full miniature. m=6 turbid flow, m=7 aerated water."""
    rng=Random(363615)
    _river(rng)
    _boil(rng)
    for s in (-1,1):
        _bank(s,rng)
