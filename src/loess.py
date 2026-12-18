"""Loess plateau courtyards, in the caller's frame. Entrances face +Z."""
import random
from math import sin, cos, pi, sqrt
from watercity import q,tri,box,beam,bulb,tint

DARK=0x382e28
WOOD=0x614432
CEDAR=0x876044
RED=0xa4402b
PAPER=0xe7d0a1
EARTH=0xc49c69
DUST=0xd3b17f
ROCK=0x887664
SLATE=0x495050
EDGES=0x313839

def _panel(x,y,z,w,h,c,m=0):
    a,b=x-w/2,x+w/2
    q((a,y,z),(b,y,z),(b,y+h,z),(a,y+h,z),c,m)

def _land(r):
    ends=[(-4.8,-3.05),(-4.24,-3.39),(4.38,-3.39),(4.8,-3.13),
          (4.8,2.86),(4.38,3.31),(-4.36,3.31),(-4.8,2.89)]
    for i,(x,z) in enumerate(ends):
        u,v=ends[i-1]
        tri((0,0,.2),(x,0,z),(u,0,v),tint(DUST,r.uniform(.96,1.02)))
        tri((0,-1.35,0),(u,-1.35,v),(x,-1.35,z),ROCK)
        for a,b,c in [(0,-.14,EARTH),(-.14,-1.35,ROCK)]:
            q((x,a,z),(x,b,z),(u,b,v),(u,a,v),tint(c,r.uniform(.94,1.05)))
    for row in range(3):
        x=-4.36
        while x<4.32:
            w=min(4.36-x,r.uniform(.53,1.03))
            _panel(x+w/2,-1.33+row*.39,3.324,w*.975,.366,tint(ROCK,r.uniform(.94,1.25)))
            x+=w
    for i in range(27):
        x=r.uniform(-4.21,4.21)
        z=r.uniform(.64,3.1)
        tri((x,.006,z),(x+r.uniform(.1,.4),.006,z+.04),(x+.13,.006,z+.09),tint(DUST,r.uniform(.81,.93)))

def _screen(x,y,z,w,h,n=6):
    _panel(x,y,z,w,h,DARK)
    _panel(x,y+.058,z+.01,w-.105,h-.115,PAPER,11)
    for i in range(1,n):
        _panel(x+w*(i/n-.5),y,z+.024,.046 if i%3 else .075,h,WOOD)
    for f in (.21,.5,.79):
        _panel(x,y+f*h-.02,z+.03,w,.044,WOOD)

def _door(x,z,w,h,pair=True):
    box(x,0,z,w+.17,h+.1,.118,DARK)
    for i in range(8):
        _panel(x+w*((i+.5)/8-.5),.054,z+.069,w*.117,h-.054,tint(WOOD,1+.115*cos(i*4.1)))
    if pair:
        _panel(x,.05,z+.081,.032,h-.05,DARK)
    else:
        _screen(x,h*.52,z+.082,w-.115,h*.43,4)
    for d in (-1,1):
        _panel(x+d*(w*.5+.047),.42,z+.079,.094,h-.54,RED)
        for i in range(7):
            a=x+d*(w*.5+.047)
            b=.5+i*(h-.67)/7
            tri((a-.034,b,z+.087),(a+.029,b+.015,z+.087),(a-.01,b+.098,z+.087),0xecc47b)
        if pair or d==1:
            bulb(x+(d*.094 if pair else w*.33),.88,z+.097,.056,.073,0xb18c4f,5)
    _panel(x,h-.017,z+.084,w*.72,.098,RED)
    box(x,.002,z+.098,w+.31,.079,.34,0x978478)

def _portal(x,w,j,k):
    # Deep arched reveal cut into the bank. Wedge stones flank a limewashed rim.
    a=1.09 if not j else 1.29
    h=1.79 if not j else 1.94
    b=a+.214
    z=-.545
    def p(t,r,d):
        return x+r*cos(t),h+r*sin(t),d
    for d in (-1,1):
        _panel(x+d*(w+b)/2,0,0,w-b,3.6,EARTH)
        _panel(x+d*b/2,h+b,0,b,3.6-h-b,EARTH)
        u=x+d*a
        q((u,0,z),(u,0,0),(u,h,0),(u,h,z),0x70523d)
        for i in range(8):
            box(x+d*(a+b)/2,i*h/8,.026,b-a,h/8-.009,.089,
                tint(0xae9270 if j else 0x938270,1+.11*sin(i*2.4)))
        box(x+d*(a+.1),.005,.046,.276,.27,.155,ROCK)
    _panel(x,0,z,2*a,h,DARK)
    # Arched paper transom, radial mullions and two concentric wooden hoops.
    for i in range(16):
        t=i*pi/16
        v=t+pi/16
        e,f=p(t,b,0),p(v,b,0)
        if i in (7,8):
            tri(e,f,((e if i==7 else f)[0],h+b,0),EARTH)
        else:
            q(e,f,(f[0],h+b,0),(e[0],h+b,0),EARTH)
        q(p(t,a,z),p(v,a,z),p(v,a,.084),p(t,a,.084),0x674836)
        q(p(t,b,0),p(v,b,0),p(v,b,.084),p(t,b,.084),ROCK)
        q(p(t,a,.084),p(v,a,.084),p(v,b,.084),p(t,b,.084),
          tint(0xb99a74 if j else 0x97836b,1+.12*sin(4.7*i)))
        q(p(t,a,.085),p(v,a,.085),p(v,a+.048,.085),p(t,a+.048,.085),0xe8cd99)
        tri((x,h,z),p(t,a,z),p(v,a,z),PAPER,11)
        for rr in (a,.55):
            q(p(t,rr,z+.018),p(v,rr,z+.018),p(v,rr-.074,z+.018),p(t,rr-.074,z+.018),WOOD)
        if i%2==1:
            beam((x,h,z+.036),p(t,a,z+.036),.027,WOOD,n=3)
    box(x,h-.032,z+.033,2*a,.106,.096,WOOD)
    if k==1 or j:
        # Both doors of the paired caves open toward the centre of the yard.
        side=-1 if j and k==0 else 1
        _door(x-side*(a-.54),z+.028,.866,h-.119,False)
        _screen(x+side*.484,.568,z+.013,2*a-1.117,h-.622)
        _panel(x+side*.484,0,z+.013,2*a-1.117,.537,0xa47e57)
    else:
        _screen(x,.509,z+.013,2*a-.119,h-.553,10)
        _panel(x,0,z+.013,2*a-.09,.48,0xab865f)
    box(x,0,-.136,2*a+.027,.051,.986,ROCK)
    box(x,3.53,.061,2*w,.077,.155,0x74583f)

def _cliff(r,j):
    n=2 if j else 3
    w=4.26/n
    for k in range(n):
        _portal((2*k+1-n)*w,w,j,k)
    # Irregular eroded shoulders rise toward the rear of the terrace.
    last=None
    for i in range(27):
        u=i/13-1
        x=u*4.26
        y=4.52+.37*sin(u*4+j*2)-.39*u**4+r.uniform(-.218,.18)
        ridge=(x,y,r.uniform(-.57,-.15))
        top=(x*.967,y+.32+r.uniform(0,.45),-1.77)
        back=(x*.99,y-.25,-3.18)
        row=[(x,3.6,0),ridge,top,back,(x,0,-3.19)]
        if last:
            for k in range(4):
                q(last[k],row[k],row[k+1],last[k+1],
                  tint((EARTH,DUST,0xb49765,0xad875e)[k],r.uniform(.9,1.08)))
            if i%3:
                for a in range(4):
                    t=r.uniform(.26,.74)
                    p=tuple(s*t+v*(1-t) for s,v in zip(last[1],ridge))
                    tri(p,(p[0]+.029,p[1],p[2]),(p[0]+r.uniform(-.15,.15),p[1]+r.uniform(.16,.43),p[2]+.073),0x827335)
        if i in (0,26):
            for k in range(4):
                tri((x,0,0),row[k],row[k+1],0xb79265)
            for k in range(4):
                bulb(x,1.34,-.4-k*.714,r.uniform(.233,.463),r.uniform(1.73,2.55),tint(EARTH,r.uniform(.85,1.03)),6,rz=1.67)
        last=row
    x=2.43 if j else -2.97
    box(x,3.68,-1.48,.44,2.04,.426,0x947459)
    box(x,5.652,-1.48,.525,.123,.56,ROCK)
    box(x,5.776,-1.48,.359,.023,.409,DARK)

def _mill(x,z):
    for y,h,a,c in [(.01,.532,.333,ROCK),(.53,.112,.56,0xb19977),(.64,.214,.452,0x807667)]:
        beam((x,y,z),(x,y+h,z),a,c,n=16)
        for i in range(16):
            t=i*pi/8
            v=t+pi/8
            tri((x,y+h,z),(x+a*cos(v),y+h,z+a*sin(v)),(x+a*cos(t),y+h,z+a*sin(t)),tint(c,1.14))
    beam((x,.82,z),(x,.927,z),.105,DARK,n=8)
    beam((x+.27,.74,z),(x+.74,.74,z+.06),.05,WOOD)
    beam((x+.7,.68,z+.06),(x+.72,1.22,z+.07),.046,CEDAR)

def _corn(r,x,z):
    for d in (-1,1):
        for s in (-1,1):
            beam((x+d*.892,0,z+s*.33),(x+d*.81,1.92,z-s*.038),.05,CEDAR)
    beam((x-1.031,1.746,z),(x+1.032,1.768,z),.056,WOOD)
    for i in range(10):
        u=x+(i-4.5)*.164
        v=z+r.uniform(-.044,.044)
        beam((u,1.76,z),(u,1.433,v),.026,0x997844)
        for k in range(2+i%2):
            bulb(u,1.51-k*.296,v,.09,.192,r.choice([0xe3a031,0xd98924,0xe2b645]),4)
        tri((u-.033,1.661,v),(u+.021,1.68,v),(u+.113,1.238,v+.129),0xf3ce86)

def _tree(r,x,z,d):
    a=(x,.883,z+.046)
    b=(x+d*.192,1.61,z)
    beam((x,0,z),a,.138,DARK,.116,6)
    beam(a,b,.12,WOOD,.092,5)
    for i in range(6):
        t=i*2.402
        u=(b[0]+.48*cos(t),1.92+.154*i,z+.409*sin(t))
        beam(b,u,.086,WOOD,.047)
        for s in (-1,1):
            v=(u[0]+.43*cos(t+s*.724),u[1]+r.uniform(.26,.67),u[2]+.515*sin(t+s*.724))
            beam(u,v,.048,DARK,.016)
            if (i+s)%3:
                bulb(*v,.349,.218,r.choice([0x8e7437,0x776b39,0xa05f2b]),6)
            for k in range(2):
                f=.52+.421*k
                p=tuple(m*(1-f)+n*f for m,n in zip(u,v))
                end=(p[0]+s*.075,p[1]-.145,p[2]+.061)
                beam(p,end,.014,WOOD,n=3)
                bulb(*end,.098,.096,0xd55725 if k else 0xc64a25,5)

def _roof(x,z,y,w,d,h,n,lean=False):
    """Weathered grey tiles in parallel runs, raised seams and exposed rafter tails."""
    a=x-w/2
    b=x+w/2
    ridge=z-d/2 if lean else z
    for side in ((1,) if lean else (-1,1)):
        def tile(i,t):
            u=i/n
            return (a+w*u,y+h*(1-t)**1.19+.076*(2*u-1)**8,
                    ridge+(z+side*d/2-ridge)*t)
        def under(p):
            return p[0],p[1]-.11,p[2]
        for i in range(n):
            for k in range(3):
                s=k/3
                t=(k+1)/3
                p,u,v,r=tile(i,s),tile(i+1,s),tile(i+1,t),tile(i,t)
                q(p,r,v,u,tint(SLATE,1+.082*sin(i*4.3+k*.5)-k*.037))
                if i==0 or i==n-1:
                    g,f=(p,r) if i==0 else (u,v)
                    q(g,f,under(f),under(g),EDGES)
                    beam(g,f,.059,EDGES)
                elif i%2==0:
                    beam(p,r,.033,0x656762,n=3)
            q(r,v,under(v),under(r),EDGES)
            if i%2:
                beam(under(tile(i,.79)),under(tile(i,1)),.059,WOOD)
                bulb(r[0],r[1]-.018,r[2],.063,.066,0x676960,4,rz=.79)
        q(under(tile(0,.69)),under(tile(n,.69)),under(tile(n,1)),under(tile(0,1)),WOOD)
        beam(under(tile(0,.923)),under(tile(n,.923)),.061,WOOD)
    box(x,y+h-.026,ridge,w+.07,.149,.184,EDGES)
    box(x,y+h+.11,ridge,w+.16,.066,.218,0x626660)
    for s in (-1,1):
        box(x+s*(w/2-.1),y+h+.164,ridge,.234,.141,.245,SLATE)

def _compound(r,j):
    d=-1 if j==2 else 1
    lean=j==3
    x=d*.19
    w=7.38 if lean else 8.01
    h=2.59
    rise=1.06 if lean else .837
    front=.045
    rear=-2.924
    z=(front+rear)/2
    wall=0xc9a675 if lean else 0xb89165
    # Rammed-earth gables support a single sloped roof or a gabled roof.
    box(x,0,z,w,h+.024,front-rear,wall)
    box(x,0,z,w+.076,.296,front-rear+.082,ROCK)
    # Close the wall above each lintel beneath the projecting rafters.
    def eave(v):
        return h+rise*(1-v)**1.19
    for edge in (front,rear):
        t=(edge-z)/3.7+.5 if lean else abs(edge-z)/1.85
        box(x,h+.023,edge+(-.065 if edge==front else .065),w,
            max(.005,eave(t)-h-.045),.13,wall)
    for s in (-1,1):
        u=x+s*w/2
        for k in range(3):
            span=(front-rear)/3.7
            margin=(1-span)/2 if lean else 0
            t=margin+span*k/3
            f=margin+span*(k+1)/3
            for side in ((1,) if lean else (-1,1)):
                def verge(v,base=False):
                    dz=z-1.85+3.7*v if lean else z+side*1.85*v
                    return u+s*.004,(h+.021 if base else eave(v)),dz
                q(verge(t),verge(f),verge(f,True),verge(t,True),wall)
        for k in range(8):
            y=.38+.245*k
            a=front-r.uniform(.03,.53)
            b=rear+r.uniform(.02,.52)
            tri((u+s*.021,y,a),(u+s*.021,y,b),(u+s*.021,y+.034,(a+b)/2),
                tint(wall,.866))
    _roof(x,z,h,w+.68,3.7,rise,28 if not lean else 34,lean)
    for i in (-3,-1,1,3):
        u=x+i*(w/6-.028)
        box(u,.144,.089,.135,h-.16,.156,WOOD)
        box(u,0,.089,.227,.214,.242,ROCK)
        for sign in (-1,1):
            beam((u,1.977,.119),(u+sign*.299,2.418,.146),.066,WOOD)
    box(x,h-.265,.094,w,.185,.197,WOOD)
    _door(x,.122,1.403,2.128)
    for s in (-1,1):
        u=x+s*w/3
        _screen(u,.747,.079,1.78,1.257,9)
        box(u,.658,.112,1.89,.103,.162,WOOD)
        for i in (-1,1):
            box(u+i*.896,.728,.112,.083,1.294,.102,WOOD)
        box(u,1.986,.118,1.856,.098,.126,WOOD)
        for _ in range(8):
            v=r.uniform(-.94,.94)+u
            y=r.uniform(.331,.631)
            tri((v,y,.059),(v+.114,y+.022,.059),(v+.337,y-.011,.059),tint(wall,.874))
    box(x,0,.234,1.974,.112,.554,0xa89172)
    # Smoke flue. A few bricks stand proud at the rim.
    u=x+d*2.67
    box(u,2.56,-2.29,.421,1.717,.406,0x937155)
    for k in range(4):
        box(u,3.723+.134*k,-2.29,.442,.022,.429,0x73543e)
    box(u,4.265,-2.29,.521,.135,.492,ROCK)
    box(u,4.402,-2.29,.36,.017,.341,DARK)
    # Courtyard wall broken by a set-back timber gate.
    gate=-2.07*d if lean else -1.97*d
    height=.815 if lean else .673
    for s in (-1,1):
        x1,x2=s*4.462,gate+s*.874
        c=.5*(x1+x2)
        width=abs(x2-x1)
        for a,b,wx,wz in ((s*4.402,.635,.237,4.803),(c,2.92,width,.235)):
            box(a,0,b,wx,height,wz,EARTH)
            box(a,height,b,wx+.064,.079,wz+.058,0x9f8465)
        u=gate+s*.832
        box(u,.032,2.825,.231,2.145,.363,0x795040)
        box(u,0,2.825,.32,.306,.431,ROCK)
        box(u,1.925,2.825,.305,.146,.466,WOOD)
        bulb(u+s*.274,1.796,3.056,.116,.166,RED,6,12)
        beam((u+s*.274,2.152,3.056),(u+s*.274,1.929,3.056),.019,WOOD)
        beam((u+s*.274,1.663,3.056),(u+s*.274,1.516,3.056),.027,RED)
    box(gate,2.017,2.83,2.136,.141,.381,DARK)
    box(gate,.003,2.935,1.579,.089,.54,0xb29f84)
    _roof(gate,2.796,2.213,2.464,1.152,.38,10)
    # One leaf is ajar, leaving a view of the sheltered yard.
    u=gate-d*.719
    def doorpoint(f,y):
        return u+d*f*.36,y,2.824-f*.582
    for i in range(5):
        a=i*.2;b=a+.193
        q(doorpoint(a,.073),doorpoint(b,.073),doorpoint(b,1.96),doorpoint(a,1.96),tint(WOOD,1+.05*i))
    for y in (.39,1.579):
        beam(doorpoint(.01,y),doorpoint(.99,y),.052,CEDAR)
    return 1 if gate<0 else -1

def _logs(r,x,z):
    for row in range(4):
        for i in range(6-row):
            u=x+(i-(5-row)*.5)*.206
            y=.107+.18*row
            v=z+r.uniform(-.096,.118)
            a=.09+r.uniform(-.013,.017)
            beam((u,y,v-.694),(u,y,v),a,r.choice([WOOD,CEDAR,0x48372d]),n=6)
            for k in range(6):
                t=(k+.5)*pi/3
                f=t+pi/3
                tri((u,y,v),(u-a*cos(t),y-a*sin(t),v),(u-a*cos(f),y-a*sin(f),v),0xc0915a)
    for s in (-1,1):
        beam((x+s*.625,0,z-.219),(x+s*.703,.923,z-.268),.046,WOOD)

def _squash(x,z):
    for u,v,a,c in ((x,z,.248,0xcc7329),(x+.31,z+.293,.171,0xdb902e),
                    (x-.367,z+.195,.185,0x9b822f),(x-.315,z-.29,.149,0xb36825)):
        for i in range(6):
            t=i*pi/3
            bulb(u+cos(t)*a*.51,a*.774,v+sin(t)*a*.51,a*.564,a*.753,tint(c,1+.087*sin(i*2)),4)
        beam((u,a,v),(u+.042,a*1.842,v+.018),.046,0x625632,.029)

def _pot(x,z,s):
    # Dark-glazed storage jar, including the rolled lip and shaded interior.
    profile=[(-.007,.155),(.298,.259),(.432,.252),(.537,.148),
             (.562,.171),(.589,.17),(.589,.122),(.455,.1)]
    for i in range(9):
        a=i*2*pi/9
        b=(i+1)*2*pi/9
        def point(k,t):
            y,r=profile[k]
            return (x+s*r*cos(t),s*y,z+s*r*sin(t))
        for k,c in enumerate((0x604238,0x775242,0x87624e,0x4b3930,0x604434,0x9d7658,0x3b2c24)):
            q(point(k,a),point(k,b),point(k+1,b),point(k+1,a),tint(c,1+.09*cos(a)))
        tri(point(-1,a),point(-1,b),(x,.431*s,z),DARK)

def _ladder(x):
    def p(f,d):
        return (x+d*(.291-.026*f),.01+3.024*f,1.242-f*.983)
    for s in (-1,1):
        beam(p(0,s),p(1,s),.045,WOOD)
    for i in range(9):
        f=(i+1)*.1
        beam(p(f,-1),p(f,1),.035,CEDAR)

def _peppers(x,y,z):
    beam((x,y,z-.162),(x,y,z+.04),.028,WOOD)
    beam((x,y,z),(x,y-.784,z),.018,0xc69656)
    for i in range(12):
        s=(-1)**i
        h=y-.052*i-.069
        beam((x,h,z),(x+.102*s,h-.166,z+.063),.055,
             (0xb43820,0xcf572b,0x9e321d)[i%3],.008,n=5)

def home(j):
    """Two cave-house variants followed by a gabled house and a shed-roof house."""
    if j not in (0,1,2,3):
        raise ValueError('Expected a courtyard number from 0 to 3')
    r=random.Random(9578+j)
    _land(r)
    if j<2:
        d=1 if j else -1
        _cliff(r,j)
        _tree(r,d*3.25,1.732,-d)
        _mill(-d*1.164,2.382)
        _corn(r,-d*3.194,1.336)
        _peppers(-d*(4.019 if j else 1.418),2.16,.157)
        _pot(.249 if j else -1.356,.688,1.14)
        _pot(.594 if j else -1.763,1.056,.765)
        if j:
            _squash(d*3.23,2.51)
            _pot(-.399,.676,1.24)
    else:
        d=_compound(r,j)
        _logs(r,-d*3.382,1.447)
        _squash(-d*2.835,1.934)
        _corn(r,d*2.78,1.219)
        if j==3:
            _ladder(-1.269)
            _pot(1.488,.663,1.182)
            _pot(1.544,1.176,.791)
            _peppers(3.831,2.267,.224)
