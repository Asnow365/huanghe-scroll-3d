"""Miniature landmarks of Lanzhou, Kaifeng and Yongji. Ground Y=0, front +Z."""
from watercity import pi,sin,cos,tri,q,box,tint,beam,bulb
from towers import _floor, _hip

_DARK=0x302e2c
_STONE=0x978b77
_PALE=0xd3c39f
_WHITE=0xefe6cd
_OCHRE=0xc39555
_MOSS=0x446956
_GLASS=0x614135
_LACQUER=0xa2482d
_BOTH=(-1,1)
_C=cos(pi/8)
_S=sin(pi/8)


def _course(y,h,r,u,col,n=8,cap=False):
    """A flared masonry course. Radii measured to the corner."""
    def p(i,a,d):
        t=(i-.5)*2*pi/n
        return a*sin(t),y+d,a*cos(t)
    for i in range(n):
        a,b=p(i,r,0),p(i+1,r,0)
        c,d=p(i+1,u,h),p(i,u,h)
        q(a,b,c,d,col)
        if cap:tri((0,y+h,0),d,c,tint(col,1.045))
    return y+h


def _stairs(z,w,h,count,sides=False):
    run=.234
    for axis in range(1+int(sides)):
        for s in _BOTH:
            def p(a,b,c):return (s*(z+c),b,a) if axis else (a,b,s*(z+c))
            for j in range(count):
                d=(j+.5)*run
                dims=(run+.015,h*(count-j)/count,2*w)
                box(*p(0,0,d),*(dims if axis else dims[::-1]),tint(_STONE,1.13-.024*(j%2)))
                dims=(.052,.036,2*w)
                box(*p(0,h*(count-j)/count-.036,d+.101),
                    *(dims if axis else dims[::-1]),_PALE)
            for k in _BOTH:
                x=(w+.064)*k
                beam(p(x,h+.068,0),p(x,.1,run*count),.106,_PALE)
                for i in (0,1):
                    t=h+.193 if not i else .256
                    beam(p(x,t-.25,i*run*count),p(x,t,i*run*count),.109,_STONE)
                    bulb(*p(x,t+.04,i*run*count),.071,.095,_PALE,6)


def _platform(white):
    r=3.55 if white else 3.75
    n=32 if white else 8
    y=_course(0,.14,r,r-.11,_STONE,n)
    y=_course(y,.36,r-.11,r-.17,0xb8a98c,n)
    y=_course(y,.077,r-.17,r-.026,_STONE,n)
    y=_course(y,.105,r-.026,r-.026,_PALE,n,True)
    _stairs(r-.18 if white else _C*(r-.026),.89,y-.103,4,True)
    for i in range(4):
        t=i*pi/2
        def p(k,h):
            u=t+pi*(.125+k/16)
            a=(r-.217)*(1 if white else _C/cos((k-2)*pi/16))
            return a*sin(u),y+h,a*cos(u)
        for k in range(5):
            beam(p(k,0),p(k,.553),.071,_STONE)
            bulb(*p(k,.567),.071,.087,_PALE,5)
            if k:
                for v in (.154,.454):beam(p(k-1,v),p(k,v),.048,_PALE)
    return y


def _niche(p,w,low,top,white,door,blind):
    """Painted archivolt, dark reveal and either a shutter or a relief."""
    rim=_PALE if white else 0x95623e
    face=0x967656 if white else 0x744b37
    inside=0x51372b if door else face if blind else 0x272425
    h=top-w
    def arch(j,r,d=.026):
        a=j*pi/6
        return p(r*cos(a),h+r*sin(a),d)
    for j in range(6):
        q(arch(j,w),arch(j,1.18*w),arch(j+1,1.18*w),arch(j+1,w),
          tint(rim,.91+.09*(j%2)))
        tri(p(0,h,.026),arch(j,w),arch(j+1,w),inside)
    for s in _BOTH:
        q(p(s*w,low,.026),p(s*w*1.18,low,.026),
          p(s*w*1.18,h,.026),p(s*w,h,.026),rim)
    q(p(-w,low,.026),p(w,low,.026),p(w,h,.026),p(-w,h,.026),inside)
    if door:
        beam(p(0,low,.044),p(0,top,.044),.019,_DARK)
        for s in _BOTH:
            for a in (.24,.51,.77):
                bulb(*p(s*w*.65,low+a*(h-low),.054),.034,.034,_OCHRE,4)
    elif blind:
        # A small gilded seated figure in a brick recess.
        v=low+(h-low)*.62
        bulb(*p(0,v+w*.68,.037),w*.285,w*.36,_OCHRE,5)
        bulb(*p(0,v-.02,.039),w*.47,w*.637,_OCHRE,5)
        bulb(*p(0,v-w*.423,.039),w*.757,w*.264,_OCHRE,5)
    else:
        for s in _BOTH:
            beam(p(w*.33*s,low,.045),p(w*.33*s,top-.062,.045),.018,rim,n=3)


def _tile_course(b,r,e,top,white):
    """Eight swept roof faces with turned hip tips, tile courses and bronze bells."""
    height=(1.05 if white else .938) if top else .405
    rise=.21 if top else .106
    edge=_MOSS if white and top else 0xb9b196 if white else 0x432f29
    tile=0x53745e if white and top else 0xd3cab0 if white else 0x654335
    inner=.074 if top else r*.78
    steps=4 if top else 2
    for i in range(8):
        angle=i*pi/4
        def p(u,t,dy=0):
            a=inner+(e-inner)*t
            h=b+height*(1-t)**1.6+rise*u**4*t**2+dy
            return (a*(_C*sin(angle)+u*_S*cos(angle)),h,
                    a*(_C*cos(angle)-u*_S*sin(angle)))
        count=8 if top else 4
        for j in range(count):
            u=2*j/count-1
            v=u+2/count
            for l in range(steps):
                s=l/steps
                t=(l+1)/steps
                q(p(u,s),p(v,s),p(v,t),p(u,t),tint(tile,1.068-.073*t+.045*cos(3*j+i)))
                if j==0:beam(p(u,s),p(u,t),.039,edge,n=3)
            q(p(u,1),p(v,1),p(v,1,-.082),p(u,1,-.082),edge)
            q(p(u,1,-.082),p(v,1,-.082),p(v,0,-height-.15),p(u,0,-height-.15),
              0xa29377 if white else 0x442d28)
        x,y,z=p(-1,1)
        beam((x,y-.044,z),(x,y-.237,z),.014,_DARK,n=3)
        beam((x,y-.20,z),(x,y-.287,z),.028,0x927344,.065,5)
        bulb(x,y-.298,z,.024,.044,_OCHRE,4)
    return b+height


def _pagoda(white):
    y=_platform(white)
    levels=7 if white else 13
    r0=1.938 if white else 2.29
    stone=_WHITE if white else _GLASS
    shadow=0xbaae90 if white else 0x48352d
    band=0xd4c6aa if white else 0x86583d
    # Alternating ledges on the moulded plinth.
    y=_course(y,.157,r0+.361,r0+.351,shadow)
    y=_course(y,.097,r0+.351,r0+.206,band)
    y=_course(y,.212,r0+.206,r0+.207,stone)
    y=_course(y,.167,r0+.207,r0,band)
    for j in range(3):
        box(0,.682,(r0+.312)*_C+.076+j*.184,1.09,.152*(3-j),.197,_STONE)
    for k in range(levels):
        top=k==levels-1
        f=k/(levels-1)
        r=r0*(1-(.42 if white else .51)*f)
        h=2.404 if not k else (1.759-.578*f if white else 1.548-.432*f)
        e=r+(.602 if white else .57)-.145*f
        if top:e+=.23 if white else .117
        b=y+h
        _course(y,h,r,r,tint(stone,1-.036*(k%2)))
        _course(y,.081,r+.047,r+.047,band,cap=True)
        _course(b-.331,.072,r+.014,r+.084,shadow)
        _course(b-.259,.11,r+.084,r+.273,band)
        _course(b-.149,.152,r+.273,r+.31,stone)
        for i in range(8):
            a=i*pi/4
            def p(x,v,d=0):
                z=_C*r+d
                return x*cos(a)+z*sin(a),y+v,z*cos(a)-x*sin(a)
            door=k==0 and i%2==0
            w=r*(.201 if door else .141)
            _niche(p,w,.027 if door else h*.14,h*.71,white,door,
                   (white and not door) or (not door and (i+k)%3==1))
            corner=_S*r
            beam(p(-corner,0),p(-corner,h-.225),.068,band,n=5)
            for s in _BOTH:
                u=.73*corner*s
                # Splayed bracket arms at the edge of each bay.
                beam(p(u,h-.391),p(u,h-.131,.335),.056,shadow,.078,4)
                beam(p(u-.132,h-.207,.182),p(u+.132,h-.207,.182),.047,band,n=3)
                if not white:
                    # Raised lozenges set into the glazed brick on each pier.
                    for m in (.295,.603):
                        v=m*h
                        q(p(u,v-.085,.015),p(u-.06,v,.015),p(u,v+.085,.015),
                          p(u+.06,v,.015),0x956648)
        peak=_tile_course(b,r,e,top,white)
        if not top:
            _course(b-.056,.429,r*.932,r*.912,shadow,cap=True)
            y=b+.373
    # The White Pagoda carries a green canopy and a gilded double gourd.
    if white:
        _course(peak-.079,.19,.311,.212,_MOSS,cap=True)
        bulb(0,peak+.31,0,.229,.26,_OCHRE,10)
        bulb(0,peak+.636,0,.155,.179,0xdab567,10)
        beam((0,peak+.743,0),(0,peak+1.19,0),.072,_OCHRE,.009,8)
    else:
        beam((0,peak-.121,0),(0,peak+1.31,0),.152,0x70492e,.012,8)
        for j in range(5):
            bulb(0,peak+.052+.133*j,0,.241-.031*j,.075,_OCHRE,8)
        bulb(0,peak+.851,0,.113,.156,0x977245,8)


def _terrace():
    """Raised stone court with two axial stairs, pier panels and corner rails."""
    a,b,h=7.26,5.055,1.33
    box(0,0,0,2*a+.196,.226,2*b+.196,0x837868)
    box(0,.226,0,2*a,.868,2*b,_STONE)
    box(0,1.094,0,2*a+.141,.081,2*b+.141,0xb2a289)
    box(0,1.175,0,2*a+.281,.155,2*b+.281,_PALE)
    _stairs(b+.029,1.447,h-.167,7)
    for axis in (0,1):
        w,d=(b,a) if axis else (a,b)
        for s in _BOTH:
            def p(x,y,z=0):return (s*(d+z),y,x) if axis else (x,y,s*(d+z))
            for t in _BOTH:
                end=0 if axis else 1.622
                count=5
                for i in range(count):
                    l=t*(end+(w-end)*i/count)
                    r=t*(end+(w-end)*(i+1)/count)
                    x=(l+r)*.5
                    for v,rad in [(.12,.04),(.49,.054)]:
                        beam(p(l,h+v),p(r,h+v),rad,_PALE)
                    for f in (.245,.755):
                        u=l*(1-f)+r*f
                        beam(p(u,h+.12),p(u,h+.49),.037,0xad9d81)
                    if i or not axis or t>0:
                        beam(p(l,h),p(l,h+.591),.079,_PALE)
                        bulb(*p(l,h+.634),.072,.082,0xc3b08a,5)
                    # Chamfered colour border of the recessed stone panels.
                    for u,z,col in ((.068,.014,0x82776a),(.113,.031,0xb5a78d)):
                        xl=l+t*u
                        xr=r-t*u
                        q(p(xl,.296+u,z),p(xr,.296+u,z),p(xr,1.024-u,z),p(xl,1.024-u,z),col)
                if not axis:
                    beam(p(w*t,h),p(w*t,h+.597),.092,_PALE)
                    bulb(*p(w*t,h+.645),.088,.098,0xc3b08a,6)
    return h


def _frieze(a,b,y,n,m,small=False):
    """Mineral blue and malachite lintels, gilt lozenges and forked brackets."""
    for axis in (0,1):
        w,d,count=(b,a,m) if axis else (a,b,n)
        for s in _BOTH:
            def p(x,v,z):return ((d+z)*s,y+v,x) if axis else (x,y+v,(d+z)*s)
            for v,h,col in [(-.148,.082,0x2d554f),(-.271,.041,0x426776),(-.243,.012,_OCHRE)]:
                beam(p(-w-.155,v,.119),p(w+.155,v,.119),h,col)
            for j in range(count):
                l=w*(2*j/count-1)
                r=w*(2*(j+1)/count-1)
                x=.5*(l+r)
                q(p(x-.146,-.149,.18),p(x,-.199,.18),
                  p(x+.146,-.149,.18),p(x,-.097,.18),_OCHRE)
                for t in _BOTH:
                    v=x+t*(r-l)*.414
                    beam(p(v,-.326,.124),p(v-.176*t,-.115,.33),.057,_MOSS,.072,4)
                    if not small:
                        beam(p(v,-.235,.219),p(v-.258*t,-.23,.238),.041,_OCHRE)
                        beam(p(v,-.208,.219),p(v,-.063,.552),.056,_LACQUER,.046)
                if small:
                    beam(p(l,-.748,.03),p(l,-.189,.03),.091,_LACQUER,n=6)
                    for v in (.12,.29,.46,.63,.8):
                        u=l+(r-l)*v
                        beam(p(u,-.688,.019),p(u,-.283,.019),.033,0x9d6444)


def _tablet(v,d):
    """The three characters 鹳雀楼, drawn as small gilt strokes on lacquer."""
    box(0,v-.674,d+.205,1.486,.552,.102,_OCHRE)
    box(0,v-.642,d+.251,1.418,.488,.039,0x263831)
    strokes=(
        (((0,2),(9,2)),((3,0),(3,3)),((7,0),(7,3)),
         ((1,4),(4,4),(4,7),(1,7),(1,4)),((6,4),(9,4),(9,7),(6,7),(6,4)),
         ((3,8),(0,12)),((2,10),(2,16)),((6,8),(6.5,9)),
         ((2,9.5),(9,9.5)),((2,11.5),(9,11.5)),((2,13.5),(9,13.5)),
         ((2,15.5),(9,15.5)),((6,9.5),(6,15.5)),
         ((13,0),(12,2)),((10.5,2),(15,2),(14.7,7),(13,6.6)),
         ((12,3.5),(13,5.1)),((10.5,2),(10.5,9),(16,9),(15.4,15.8),(13.6,15)),
         ((9.5,12.4),(14,12.4))),
        (((4,1),(1,4.7)),((7,0),(7,4),(5.7,3.6)),((11,1),(15,4)),
         ((12,2.8),(8,5.4),(.2,8)),((5.6,6.4),(1,12)),((4,9),(4,16)),
         ((9,5.7),(10,7)),((5,8),(15,8)),((4,10.4),(14,10.4)),
         ((4,12.8),(14,12.8)),((4,15.2),(15.5,15.2)),((9,8),(9,15.2))),
        (((0,4.6),(5.6,4.6)),((3,0),(3,16)),((3,5),(0,11)),((3,6),(5.4,9)),
         ((6,4),(15.8,4)),((10.6,0),(10.6,8)),((7,1),(8.4,2.8)),
         ((14.4,1),(13,2.8)),((10.4,4.2),(8.5,6.2),(6,7.4)),
         ((11,4.2),(13.2,6.1),(15.9,7.2)),((5.6,10),(15.9,10)),
         ((10,8.1),(7.6,12.1),(12,13.8),(15.3,15.9)),
         ((13.8,10),(12.6,12.8),(10,14.7),(5.7,16))))
    for j,character in enumerate(strokes):
        def p(u,t):return (j-1)*.462+(u-8)*.0233,v-.196-.025*t,d+.278
        for stroke in character:
            for a,b in zip(stroke,stroke[1:]):
                x,y,z=p(*a)
                r,t,z=p(*b)
                k=.0113/((x-r)**2+(y-t)**2)**.5
                dx,dy=(y-t)*k,(r-x)*k
                q((x+dx,y+dy,z),(x-dx,y-dy,z),(r-dx,t-dy,z),(r+dx,t+dy,z),0xe1b967)


def _guanque():
    y=_terrace()
    # Three visible gallery levels, each capped with a double sweep of eaves.
    for j,(a,b,h,n,m) in enumerate(((5.94,4.192,2.782,7,5),(5.21,3.71,2.618,7,5),(4.41,3.154,2.454,5,3))):
        _floor(a,b,y,h,n,m,j>0)
        v=y+h
        _frieze(a,b,v,n,m)
        _hip(v,a+1.244,b+1.136,1.164,.496,'hip',0)
        # The dark band between the lower and upper eaves carries vertical slats.
        c,d=a-.455,b-.437
        box(0,v-.117,0,c*2,1.231,d*2,0x5c3930)
        u=v+1.046
        _frieze(c,d,u,n,m,True)
        top=j==2
        peak=_hip(u,a+.796,b+.721,2.342 if top else 1.177,
                  .494 if top else .454,'hip',int(top))
        if top:
            _tablet(v,b)
            for s in _BOTH:
                x=(a+.796)*.494*s
                bulb(x,peak+.218,0,.083,.122,_OCHRE,6)
                for t in _BOTH:
                    # Small gilded figures following each of the four hip ridges.
                    for f in (.697,.779,.86):
                        xx=(a+.796)*(.494+.506*f)
                        zz=(b+.721)*f
                        yy=u+2.342*(1-f)**1.72+.299*(.32*(1-f)+f**1.68)
                        bulb(s*xx,yy+.064,t*zz,.066,.109,0xac8553,5)
        else:
            box(0,u-.076,0,2*a-1.71,.701,2*b-1.19,_LACQUER)
            y=u+.824


def landmark(j):
    """0 Lanzhou White Pagoda, 1 Kaifeng Iron Pagoda, 2 Guanque Tower."""
    if j==2:_guanque()
    elif j in (0,1):_pagoda(j==0)
    else:raise ValueError('Unknown Yellow River landmark')
