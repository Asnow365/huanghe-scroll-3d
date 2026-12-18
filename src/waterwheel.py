"""Lanzhou lifting wheel. The river runs along +X, the bank lies toward -Z.
Build in the caller's space. The pivot of rotor() is (0, 3.5, 0).
"""
from math import pi, cos, sin
from watercity import beam, box, q, tri, tint

__all__ = ("wheel", "rotor", "base")
_N = 24
_D = 2*pi/_N
_H = 3.5
_DARK, _WET, _OAK, _ELM = 0x392f26, 0x503b2c, 0x765139, 0x986c44
_PEAR, _HEMP, _IRON = 0xb38453, 0xc1a373, 0x423e35


def _join(a, b, hue, ends=True):
    """Join two four-sided sections, with end grain and a shaded underside."""
    for i, k in enumerate((.84, 1.02, 1.08, .98)):
        j=(i+1)%4
        q(a[i],a[j],b[j],b[i],tint(hue,k))
    if ends:
        q(*a[::-1],tint(hue,.78))
        q(*b,tint(hue,1.16))


def _frame(angle):
    c,s=cos(angle),sin(angle)
    def point(r,t,z):
        return c*r-s*t, _H+s*r+c*t, z
    return point


def _bar(p, start, end, width, depth, hue, taper=1):
    # Sections follow a spoke, with a slight outward splay in Z.
    def section(r,t,z,w):
        a,b=width*w*.5,depth*w*.5
        return (p(r,t-a,z-b),p(r,t+a,z-b),p(r,t+a,z+b),p(r,t-a,z+b))
    _join(section(*start,1),section(*end,taper),hue)


def _shaft(theta):
    # One turned log through both bearings. The broad tenon beds are iron bound.
    profile=[(0,.48,_OAK),(.26,.485,_WET),(.29,.535,_ELM),
             (.48,.535,_IRON),(.545,.542,_PEAR),(.565,.494,_OAK),
             (.59,.326,_WET),(.67,.288,_IRON),(.73,.288,_ELM),
             (.75,.167,_OAK),(1.442,.167,_IRON),(1.454,.197,_IRON),
             (1.51,.197,_PEAR),(1.55,.16,0)]
    for side in (-1,1):
        for i in range(12):
            p=_frame(theta+i*2*_D)
            u=_frame(theta+(i+side)*2*_D)
            for (z,r,hue),(zz,rr,_) in zip(profile,profile[1:]):
                q(p(r,0,side*z),u(r,0,side*z),u(rr,0,side*zz),
                  p(rr,0,side*zz),tint(hue,.95+.082*sin(2.7*i)))
            tri((0,_H,side*1.55),p(.16,0,side*1.55),u(.16,0,side*1.55),_PEAR)
        _bar(_frame(theta+.42),(-.108,0,1.558*side),(.108,0,1.558*side),
             .059,.033,_WET)


def _bucket(p,hue):
    # Axial scoop. At the bottom the flared mouth dips below the surface.
    # As the wheel crests it tips out over the bankward side of the rim.
    def section(f,w,h):
        r,t,z=3.89-.295*f,.167+.402*f,.49-1.46*f
        return [p(r+a*w,t+b*h,z) for a,b in
                ((1,-.64),(.66,-1),(-.66,-1),(-1,-.64),(-1,1),(1,1))]
    heel=section(0,.116,.109)
    lip=section(1,.167,.151)
    hollow=section(1,.139,.122)
    bottom=section(.055,.091,.086)
    for j,k in enumerate((.76,.87,.78,1.,1.11,.92)):
        i=j-1
        q(heel[i],heel[j],lip[j],lip[i],tint(hue,k))
        q(lip[i],lip[j],hollow[j],hollow[i],_HEMP)
        q(hollow[i],hollow[j],bottom[j],bottom[i],tint(_WET,k))
    for j in range(1,5):
        tri(heel[0],heel[j+1],heel[j],_OAK)
        tri(bottom[0],bottom[j],bottom[j+1],_DARK)
    # Dark hoops, just proud of the staves.
    for f in (.16,.883):
        a,b=[section(g,.122+.051*g,.115+.042*g) for g in (f,f+.043)]
        for i in range(6):
            q(a[i-1],a[i],b[i],b[i-1],_WET)


def _web(p,s,d,col):
    # Keep the square section in the wheel's own frame through all angles.
    x,y=3.388*cos(_D)-2.72,d*3.388*sin(_D)
    k=.028/(x*x+y*y)**.5
    def cross(r,t,z):
        return [p(r-a*y*k,t+a*x*k,s*z+b*.026) for a,b in
                ((-1,-1),(1,-1),(1,1),(-1,1))]
    _join(cross(2.72,0,.487),cross(2.72+x,y,.456),col,False)


def rotor(theta=0):
    """Append the moving wheel and shaft at angle theta in radians about +Z."""
    _shaft(theta)
    for i in range(_N):
        p,u=_frame(theta+i*_D),_frame(theta+(i+1)*_D)
        grain=.985+.08*sin(3.68*i)
        for s in (-1,1):
            # Matched spokes mortised into two rims, tied by diagonal braces.
            _bar(p,(.46,0,s*.379),(3.55,0,s*.537),.103,.124,
                 tint(_ELM,grain),.79)
            for r,w,z,d,col in ((2.73,.076,.569,.077,_OAK),
                                (3.382,.141,.542,.122,_ELM)):
                def cut(v):
                    return [v(r+a*w,0,s*z+b*d) for a,b in
                            ((.5,-.5),(-.5,-.5),(-.5,.5),(.5,.5))]
                _join(cut(p),cut(u),tint(col,grain),False)
            _web(p,s,1,_OAK)
            _web(u,s,-1,_ELM)
            # Pegs, straw bindings, and straps on the three paddle planks.
            _bar(p,(2.665,0,s*.565),(2.789,0,s*.565),.117,.113,_HEMP)
            _bar(p,(3.319,0,s*.611),(3.443,0,s*.611),.122,.063,_WET)
            _bar(p,(3.357,0,s*.647),(3.411,0,s*.647),.061,.036,_PEAR)
            _bar(p,(3.396,-.063,s*.538),(4.062,-.063,s*.538),.077,.088,_WET)
            # Saddles take the incline of the scoops across the blade.
            reach=.34 if s<0 else .109
            _bar(p,(3.523,reach*.5,s*.446),(3.967,reach*.5,s*.446),
                 reach,.084,_OAK)
        for j,col in enumerate((_OAK,_ELM,_PEAR)):
            r=3.438+j*.221
            _bar(p,(r,0,0),(r+.22,0,0),.089,1.307,tint(col,grain))
        def pin(z):
            return [p(3.342+a,b,z) for a,b in
                    ((-.048,-.048),(.048,-.048),(.048,.048),(-.048,.048))]
        _join(pin(-.641),pin(.641),_OAK,False)
        _bucket(p,tint(_PEAR,grain))


def _stand(z):
    """Braced timber trestle and a split bearing on a broad crosshead."""
    s=1 if z>0 else -1
    for d in (-1,1):
        x=d*1.59
        box(x,-.55,z,.315,1.33,.315,_WET)
        box(x,.597,z,.337,.107,.337,_HEMP)
        box(x,.77,z,.319,.047,.319,_ELM)
        beam((x,.393,z),(.155*d,3.167,z),.171,_OAK,.134)
        beam((x,.43,z+s*.127),(.284*d,1.69,z+s*.127),.089,_ELM)
        beam((.933*d,1.72,z),(-.37*d,3.147,z),.074,_OAK)
        for y,xx in ((.443,x),(1.71,.913*d),(3.154,.18*d)):
            box(xx,y-.052,z+.148*s,.115,.104,.099,_PEAR)
    box(0,.336,z,3.85,.177,.332,_OAK)
    box(0,1.646,z,2.33,.12,.263,_ELM)
    box(0,3.061,z,1.288,.181,.358,_WET)
    box(0,3.242,z,.855,.091,.32,_ELM)
    for d in (-1,1):
        box(d*.264,3.333,z,.189,.339,.308,_OAK)
        box(d*.264,3.585,z,.201,.042,.32,_HEMP)
    box(0,3.672,z,.833,.107,.343,_ELM)
    for d in (-1,1):
        box(d*.275,3.779,z,.083,.052,.103,_WET)


def _flume():
    # A collector beneath the line of the scoop mouths, open at its centre.
    box(0,6.056,-1.141,3.67,.08,.797,_OAK)
    box(0,6.141,-1.123,3.494,.014,.609,0xa99667)
    box(0,6.13,-.774,3.67,.183,.057,_PEAR)
    for s in (-1,1):
        box(1.052*s,6.13,-1.501,1.565,.189,.079,_ELM)
        box(1.798*s,6.136,-1.14,.073,.179,.671,_ELM)
        x=1.471*s
        box(x,-.39,-1.44,.177,6.374,.174,_OAK)
        box(x,5.922,-1.138,.177,.134,.822,_WET)
        beam((x,5.107,-1.44),(x,5.951,-.849),.069,_ELM)
        beam((x,3.92,-1.44),(.12*s,6.092,-1.44),.073,_OAK)
        for y in (3.125,5.812):
            box(x,y,-1.44,.186,.097,.19,_HEMP)
    box(0,3.071,-1.44,3.304,.139,.173,_OAK)
    # Sloping plank chute delivering to higher terraces inland.
    def level(z):
        return 6.125+.114*(z+1.45)
    for z0,z1 in ((-5.4,-3.46),(-3.46,-1.468)):
        def end(z,x,y,w,h):
            b=level(z)+y
            return [(x-w,b,z),(x+w,b,z),(x+w,b+h,z),(x-w,b+h,z)]
        for x,y,w,h,col in ((0,-.079,.316,.08,_OAK),
                            (-.252,-.175,.052,.098,_WET),(.252,-.175,.052,.098,_WET),
                            (-.294,0,.036,.189,_PEAR),(.294,0,.036,.189,_ELM),
                            (0,.022,.255,.012,0xa99667)):
            _join(end(z0,x,y,w,h),end(z1,x,y,w,h),col)
    for z in (-1.831,-3.46,-5.087):
        y=level(z)-.306
        box(0,y,z,1.135,.138,.163,_OAK)
        for s in (-1,1):
            beam((s*.592,-.32,z),(s*.38,y,z),.115,_OAK,.099)
            box(s*.389,y-.119,z,.175,.101,.173,_HEMP)
            beam((s*.484,y-2.214,z),(-s*.37,y,z),.054,_ELM)
            beam((s*.421,y-1.335,z),(s*.29,y+.144,z+.637),.061,_OAK)
        box(0,y-2.235,z,1.204,.096,.141,_ELM)


def base():
    """Append stationary supports and the elevated bank-side channel."""
    _stand(-1.253)
    _stand(1.253)
    _flume()


def wheel(theta=0):
    """Append a complete wheel, positive rotation for a current along +X."""
    rotor(theta)
    base()
