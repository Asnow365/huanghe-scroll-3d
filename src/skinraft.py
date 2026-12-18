"""Huang He river craft. Local waterline at y=0, downstream along +X."""
from math import sin,cos,pi
from watercity import beam,box,bulb,q,tri,tint

__all__ = ('vessel','CREW')
CREW = (1,2,3,3)
_INK,_ELM,_TEA,_STRAW = 0x302c2a,0x60412c,0x99623a,0xcfa05b
_PAPER,_RED,_BLUE,_FACE = 0xecdfbe,0xab4331,0x3f555e,0xd7925f
_SIDES=(-1,1)


def _turn(x,y,z,profile,n=8):
    """Oval courses, with optional displacement of each centre along the keel."""
    for j,(u,h,r,b,c) in enumerate(profile):
        ring=[(x+u+r*cos(i*2*pi/n),y+h,z+b*sin(i*2*pi/n)) for i in range(n)]
        for i,p in enumerate(ring):
            if j:q(last[i-1],ring[i-1],p,last[i],c)
            else:tri((x+u,y+h,z),ring[i-1],p,c)
            if j==len(profile)-1:tri((x+u,y+h,z),p,ring[i-1],c)
        last=ring


def _hide(x,z,i,outer):
    """Stretched ochre sheepskin, tied neck forward and legs bound upwards."""
    c=(0xda984e,0xb8743d,0xd79b5a,0xc98644,0xd39654)[i%5]
    for k,(u,h,r) in enumerate(((-.615,.182,.068),(-.526,.118,.214),
           (-.28,.101,.279),(.228,.09,.29),(.478,.125,.225),(.574,.208,.083))):
        ring=[]
        for j in range(8):
            a=j*pi/4
            p=(x+u,h+r*cos(a),z+.898*r*sin(a))
            ring.append(p)
        for j,p in enumerate(ring):
            if k:
                shade=(1.09,1.06,.99,.84,.66,.68,.85,1.)[j]
                q(last[j-1],p,ring[j-1],last[j],tint(c,shade*(.85 if k==5 else 1)))
            if k in (0,5):tri((x+u,h,z),p,ring[j-1],c)
        last=ring
    neck=(x+.624,.318,z+.022)
    beam((x+.55,.197,z),neck,.077,c,.039,5)
    beam((x+.597,.267,z+.012),neck,.056,_ELM,.052,4)
    if outer:
        d=1 if z>0 else -1
        for r in _SIDES:
            a=(x+r*.339,.239,z+.136*d)
            b=(x+r*.431,.414,z+.173*d)
            beam(a,b,.079,tint(c,.91),.036,4)
            beam(b,(x+r*.475,.443,z+.162*d),.039,_ELM,.027,4)


def _frame(big):
    # Five files. The 13-skin ferry has shorter outside files.
    half=2.54 if big else 1.93
    for j in range(-2,3):
        n=4 if big else (2 if abs(j)==2 else 3)
        for i in range(n):
            _hide((i-(n-1)*.5)*1.27,j*.533,i+2*j,abs(j)==2)
        z=j*.533
        beam((-half,.39,z),(half,.39,z),.062,_ELM,n=5)
    m=6 if big else 5
    for i in range(-m,m+1):
        x=i*(half-.103)/m
        beam((x,.456,-1.283),(x,.456,1.283),.054,_TEA if i%2 else _STRAW,n=5)
        for d in _SIDES:
            z=1.066*d
            for s in _SIDES:
                beam((x-.076,.351,z+s*.082),(x+.07,.51,z-s*.079),.023,_INK,n=3)
                beam((x-.07,.51,z+s*.079),(x+.07,.51,z-s*.079),.016,_ELM,n=3)
    for j in range(-4,5):
        box(0,.49,.202*j,2*half-.164,.063,.186,(0xb08554,0xc29b68,0xac7e4d)[j%3])
    return .553


def _jar(x,y,z):
    # Glazed wine jug, painted shoulder, stoppers and loop handles.
    _turn(x,y,z,[(0,0,.124,.124,_ELM),(0,.185,.196,.196,0x604034),
        (0,.31,.186,.186,0x774834),(0,.337,.173,.173,_STRAW),
        (0,.399,.086,.086,0x935335),(0,.46,.076,.076,_INK),
        (0,.504,.094,.094,_RED)])
    for d in _SIDES:
        a=(x,y+.44,z+d*.069)
        for b in [(x,y+.429,z+d*.166),(x,y+.36,z+d*.209),(x,y+.294,z+d*.169)]:
            beam(a,b,.024,_ELM,n=4)
            a=b


def _bale(x,y,z,c):
    _turn(x,y,z,[(0,.001,.331,.247,_ELM),(0,.132,.407,.31,c),
        (0,.31,.397,.311,tint(c,.94)),(0,.403,.325,.245,c)],8)
    for d in _SIDES:
        u=x+d*.151
        a=(u,y+.026,z-.221)
        for h,w in ((.148,-.279),(.401,-.244),(.418,0),(.401,.244),(.148,.279),(.026,.221)):
            b=(u,y+h,z+w)
            beam(a,b,.022,_ELM,n=3)
            a=b


def _person(x,y,z,d,j,seated=False):
    """The lower hand draws a paddle back, the far arm presses its grip."""
    c=(_BLUE,0xab6441,0xe5d3ab,0x625247,0x778378,_RED)[j]
    k=-.306 if seated else 0
    a=.048 if seated else (.168 if j%2 else .104)
    def p(u,v,b):return x+u,y+v+k,z+d*b
    for s in _SIDES:
        knee=(x+(.308 if seated else .063+s*.16),y+.334,z+d*s*.128)
        heel=(x+(.353 if seated else s*.25),y+.066,z+d*s*.163)
        beam(p(0,.588,s*.103),knee,.113,_BLUE if j==2 else _INK,.083,5)
        beam(knee,heel,.089,_INK,.053,5)
        bulb(heel[0]+.046,y+.054,heel[2],.119,.06,_ELM,5,rz=.57)
    if seated:box(x-.01,y,z,.406,.237,.449,_TEA)
    _turn(x,y+k,z,[(-.034,.47,.171,.214,_INK),(-.032,.526,.169,.207,tint(c,.72)),
        (0,.677,.116,.162,c),(0,.737,.121,.163,_RED if j!=5 else _BLUE),
        (a,.975,.139,.207,c),(a,1.042,.104,.147,c),(a,1.126,.073,.084,_FACE)])
    for s in _SIDES:
        beam(p(a+.053,1.05,.092*s),p(a+.144,.919,0),.018,_PAPER,n=3)
        tri(p(-.04,.502,.201*s),p(.055,.513,.191*s),p(.013,.678,.159*s),tint(c,.69))
    beam(p(a+.139,.929,0),p(a*.39+.073,.752,-.12),.018,_PAPER,.009,4)
    # Wind lifts two loose ends of the wrapped sash behind the paddler.
    if not seated:
        for s in _SIDES:
            r=-.099*s
            q(p(-.103,.725,r),p(-.109,.674,r),p(-.305,.595,r-.036),
              p(-.286,.653,r-.036),_RED)
            tri(p(-.305,.595,r-.036),p(-.286,.653,r-.036),
                p(-.484,.566+s*.086,r+.026),0x9b342a)
    h=a+.042
    _turn(x,y+k,z,[(h+.02,1.05,.069,.067,_FACE),(h,1.147,.148,.127,_FACE),
         (h,1.236,.154,.139,0xe5ac78),(h-.02,1.306,.148,.145,_INK),
         (h-.041,1.356,.067,.076,_INK)])
    for s in _SIDES:
        beam(p(h+.139,1.188,.042*s),p(h+.115,1.198,.085*s),.011,_INK,n=3)
        bulb(*p(h-.003,1.17,.122*s),.029,.038,_FACE,4)
    beam(p(h+.147,1.18,0),p(h+.167,1.143,0),.014,_FACE,.024,4)
    beam(p(h+.13,1.126,-.042),p(h+.13,1.122,.043),.009,_INK,n=3)
    if j in (0,3):
        for s in _SIDES:
            beam(p(h+.14,1.144,0),p(h+.114,1.107,s*.072),.014,_INK,.007,3)
        beam(p(h+.112,1.102,0),p(h+.15,1.003,.006),.049,0x4d4238,.007,5)
    if j in (1,3):
        # Wide plaited hat with dark piping.
        _turn(x,y+k,z,[(h,1.26,.311,.322,_ELM),(h,1.289,.333,.343,_ELM),
            (h,1.416,.127,.139,_STRAW),(h,1.461,.033,.04,_TEA)],12)
    elif j==5:
        bulb(*p(h-.143,1.292,0),.111,.126,_INK,6)
        beam(p(h-.121,1.314,-.18),p(h-.154,1.354,.17),.017,_STRAW)
        bulb(*p(h-.154,1.354,.17),.056,.051,_RED,5)
    else:
        # A white towel tied high on the forehead, with two loose ends.
        _turn(x,y+k,z,[(h,1.223,.166,.15,0xbbaa89),(h-.018,1.309,.177,.169,_PAPER),
              (h-.043,1.357,.123,.141,0xdac9a6),(h-.03,1.392,.09,.101,_PAPER)])
        for s in _SIDES:
            beam(p(h+.064,1.332,0),p(h+.12,1.422+s*.024,s*.12),.044,_PAPER,.03,5)
    if not seated:
        grip=p(a+.299,1.206,.086)
        tip=(x+(.055 if j%2 else .913),-.214,1.537*d)
        def along(t):return tuple(u+(v-u)*t for u,v in zip(grip,tip))
        beam(along(-.045),along(.96),.032,_TEA,.044,5)
        beam(along(.721),tip,.054,_ELM,.048,5)
        beam(along(.691),along(.719),.05,_RED,n=5)
        beam(along(.654),along(.685),.05,_STRAW,n=5)
        for s in _SIDES:
            def edge(t,w):
                u,v,l=along(t)
                return u+s*w,v,l
            tri(along(.716),edge(.775,.086),along(.775),_TEA)
            q(along(.775),edge(.775,.086),edge(.944,.128),along(.944),_TEA if s==1 else _ELM)
            q(edge(.944,.128),along(.944),tip,edge(1,.142),_INK)
    for s in _SIDES:
        if seated and j==3 and s==1:
            # The passenger holds down his broad brim in the wind.
            hand=p(h+.252,1.276,.159)
            elbow=p(h+.131,1.025,.393)
        elif seated:
            hand=p(.329,.762,.042*s)
            elbow=p(.069,.748,.243*s)
        elif s<0:
            hand=grip
            elbow=p(a+.119,1.174,-.306)
        else:
            hand=along(.225)
            elbow=p(a+.086,.758,.313)
        sleeve=tuple(.72*v+.28*u for u,v in zip(elbow,hand))
        beam(p(a,.973,s*.158),elbow,.091,c,.085,5)
        beam(elbow,sleeve,.091,c,.085,5)
        beam(sleeve,hand,.067,_FACE,.046,5)
        bulb(*hand,.065,.068,_FACE,5)
    if seated:
        # Small wicker hamper clasped to the knees.
        _turn(x+.342,y+k,z,[(0,.442,.137,.151,_ELM),(0,.518,.191,.198,_STRAW),
              (0,.665,.212,.222,0xb5844c),(0,.691,.221,.235,_ELM),
              (0,.719,.165,.169,_STRAW)],8)
        for i in range(8):
            u,v=cos(i*pi/4),sin(i*pi/4)
            beam(p(.342+.194*u,.506,.2*v),p(.342+.221*u,.681,.234*v),.011,_ELM,n=3)
        for s in _SIDES:
            beam(p(.342,.693,.185*s),p(.342,.789,.043*s),.016,_ELM,n=3)


def _hull(covered):
    """Flat bottom, raked ends, heavy rubbing wale and a low loading gap."""
    a,b=(3.91,1.201) if covered else (3.43,1.083)
    paint=_BLUE if covered else _RED
    def side(t,d):
        # Stern wider than stem. Only the end decks rise.
        bend=max(0,(abs(t)-.625)/.375)**2
        x,r=a*t,d*b*(1-(.446+.123*t)*t**4)
        y=.428+bend*(.331+.123*t)
        return [(x,y+.106,r),(x,y,r*.992),(x*.998,y-.068,r*.979),
                (x*.981,.125+bend*.139,r*.923),
                (x*.938,-.261+.173*bend,r*.711)]
    for i in range(17):
        t=i/8-1
        L,R=side(t,-1),side(t,1)
        if i:
            q(l[1],L[1],R[1],r[1],(0xb18254,0xb98a5c,0xb68b5d)[i%3])
            q(l[4],r[4],R[4],L[4],_INK)
            for old,new in ((l,L),(r,R)):
                for k,c in enumerate((_ELM,paint,0x865634,0x543b2a)):
                    q(old[k],old[k+1],new[k+1],new[k],tint(c,.96+.04*(i%2)))
                beam(old[0],new[0],.067,_INK,n=4)
                beam(old[2],new[2],.022,_STRAW,n=3)
            if abs(t)<.815:
                # A transverse seam at the head of each plank.
                beam(L[1],R[1],.009,_ELM,n=3)
        if i in (0,16):
            for k in range(4):
                q(L[k],L[k+1],R[k+1],R[k],(_INK,paint,_ELM,_INK)[k])
            beam(L[0],R[0],.081,_INK,n=5)
            for d in _SIDES:
                u,v,w=side(t,d)[0]
                beam((u,v-.214,w),(u+.078*t,v+.207,w),.077,_ELM,.059,5)
                beam((u+.063*t,v+.114,w),(u+.084*t,v+.207,w),.078,paint,n=5)
        l,r=L,R
    for d in _SIDES:
        for start,end,count in ((-.433,.413,6),(.725,.965,2)):
            for i in range(count+1):
                x,y,z=side(start+(end-start)*i/count,d)[0]
                post=x,y+.24,z
                beam((x,y-.063,z),post,.04,_ELM,n=4)
                if i:beam(p,post,.039,_TEA,n=4)
                p=post
        # A pair of rope fenders hung below the rail.
        for t in (-.41,.391):
            x,y,z=side(t,d)[0]
            beam((x,y+.231,z),(x,y-.12,z+.098*d),.021,_TEA,n=3)
            bulb(x,y-.181,z+.109*d,.111,.196,0xaf8254,6)
            for v in (-.073,.025):
                beam((x,y-.181+v,z+.109*d),(x,y-.147+v,z+.109*d),.112,_ELM,n=6)
    # Suspended tiller on the broad aft transom.
    beam((-a-.062,-.272,0),(-a+.098,1.023,0),.064,_INK,n=5)
    q((-a-.061,-.252,0),(-a+.02,.397,0),(-a-.164,.29,0),(-a-.166,-.254,0),_ELM)
    beam((-a+.092,.97,0),(-a+.994,.898,.249),.056,_ELM,.034,5)
    return .428


def _shade():
    """Reed mat shelter on steamed willow hoops and open side posts."""
    def roof(t,x):
        return x,1.375+.834*sin(pi*t)**.79,.999*cos(pi*t)
    for i in range(12):
        t,u=i/12,(i+1)/12
        for j in range(4):
            x=-1.515+j*.648
            q(roof(t,x),roof(u,x),roof(u,x+.648),roof(t,x+.648),
               tint(0xc8a36c,1-.027*(i%3)-.024*(j%2)))
        for j in range(5):
            x=-1.515+j*.648
            beam(roof(t,x),roof(u,x),.033,_ELM if j%2==0 else _TEA,n=3)
        for j in (0,1):
            s=t+j/24
            beam(roof(s,-1.54),roof(s,1.098),.013,0xb1884b,n=3)
    for d in _SIDES:
        beam((-1.581,1.372,d), (1.151,1.372,d),.051,_ELM,n=4)
        for x in (-1.515,-.219,1.077):
            beam((x,.428,d),(x,1.393,d),.049,_ELM,n=5)
            beam((x,1.03,d),(x+.268*(1 if x<0 else -1),1.369,d),.031,_TEA)
        # Partially furled blinds at the aft bay, tied to each side rail.
        for j in range(5):
            beam((-1.481,1.354-.045*j,d),(-.251,1.354-.045*j,d),.031,_STRAW,n=4)
        for x in (-1.332,-.422):
            beam((x,1.399,d*1.014),(x,1.127,d*1.014),.023,_ELM)
    beam(roof(.5,-1.612),roof(.5,1.176),.041,_ELM,n=4)


def _standard(x,y,z,high):
    """Swinging paper lantern and wind-blown double-tailed signal pennant."""
    top=y+(2.393 if high else 1.782)
    beam((x,y,z),(x,top,z),.048,_ELM,.024,5)
    bulb(x,top,z,.052,.062,_STRAW,5)
    beam((x-.146,top-.526,z),(x+.423,top-.526,z),.027,_ELM,n=4)
    beam((x,top-.805,z),(x+.242,top-.526,z),.022,_ELM,n=3)
    u,v=x+.338,top-.823
    beam((u,v-.272,z),(u,top-.526,z),.013,_INK,n=3)
    bulb(u,v,z,.139,.189,0xe39554,8,12)
    for d in _SIDES:
        beam((u,v+d*.141,z),(u,v+d*.18,z),.091,_RED,n=6)
    beam((u,v-.181,z),(u,v-.332,z),.029,_RED,.012,4)
    def fly(t,s):
        return (x-1.164*t,top-.392+.314*s+.058*sin(2*pi*t)-.127*t,
                z+.117*sin(2.4*pi*t))
    for i in range(8):
        a,b=i/8,(i+1)/8
        q(fly(a,0),fly(a,.84),fly(b,.84),fly(b,0),_RED if i%2 else 0xb6462d)
        q(fly(a,.84),fly(a,1),fly(b,1),fly(b,.84),_STRAW)
    tri(fly(1,0),fly(1,.425),fly(1.28,-.17),_RED)
    tri(fly(1,.425),fly(1,1),fly(1.34,1.107),_RED)


def _rope(x,y,z):
    for i in range(37):
        a=i*pi/6
        r=.075+i*.0046
        p=(x+r*cos(a),y+.026,z+r*sin(a))
        if i:beam(last,p,.023,_TEA,n=3)
        last=p
    beam(last,(x+.283,y+.024,z+.209),.023,_TEA,n=3)


def _spare(y):
    """Spare oar bound lengthwise to the willow lattice of a small raft."""
    z=-.866
    beam((-1.717,y+.046,z),(1.664,y+.046,z),.039,_TEA,.048,5)
    for d in _SIDES:
        q((.903,y+.046,z),(1.119,y+.046,z+.122*d),
          (1.738,y+.046,z+.161*d),(1.738,y+.046,z),_ELM if d<0 else _TEA)
    for x in (-1.094,.732):
        for u in (x-.032,x+.032):
            for s in _SIDES:
                beam((u,y+.104,z),(u,y-.071,z+.119*s),.018,_INK,n=3)


def _lashes(y):
    """Diagonal hemp stays keeping the top bale fixed on the large raft."""
    for d in _SIDES:
        for s in _SIDES:
            a=(-.13,y+.843,.069)
            for x,h,z in ((.208,.838,.174),(.396,.592,.343),
                         (.662,.433,.615),(.806,.029,.918),(.806,-.11,1.07)):
                b=(-.13+s*x,y+h,d*z+.069*(h/.843))
                beam(a,b,.017,_ELM,n=3)
                a=b
    bulb(-.13,y+.84,.069,.058,.033,_TEA,6)


def _carry(x,y,z):
    """Lidded lacquer chest with metal corners and a hasp."""
    box(x,y,z,.652,.322,.409,0x853d2b)
    box(x,y+.322,z,.686,.077,.436,_ELM)
    for d in _SIDES:
        box(x+d*.229,y+.007,z,.049,.408,.457,_INK)
        box(x,y+.242,z+d*.211,.11,.123,.034,_STRAW)
        bulb(x,y+.281,z+d*.234,.034,.036,_INK,5)


def vessel(j):
    """Append a 13-skin raft, freight raft, open crossing or covered ferry."""
    j=int(j)%4
    if j<2:
        y=_frame(j==1)
        if j==0:
            _person(-1.094,y,.73,1,0)
            _jar(-1.33,y,-.42)
            _bale(.293,y,-.31,_PAPER)
            _bale(.977,y,.249,0xb5854b)
            _rope(1.292,y,-.367)
            _spare(y)
        else:
            _person(-1.709,y,.731,1,1)
            _person(1.381,y,-.731,-1,2)
            _jar(-1.89,y,-.491)
            for d in _SIDES:
                _bale(-.536,y,d*.366,_PAPER)
                _bale(.316,y,d*.366,_STRAW)
            _bale(-.135,y+.412,.069,_BLUE)
            _lashes(y)
    else:
        y=_hull(j==3)
        _person(-2.063,y,.813,1,0 if j==2 else 1)
        if j==2:
            _standard(1.845,y,-.672,True)
            _person(-.871,y,-.485,-1,3,True)
            _person(.173,y,.399,1,5,True)
            _jar(-1.623,y,-.547)
            _bale(1.373,y,.377,0xbd9565)
            _bale(1.042,y,-.33,_PAPER)
            _carry(-.866,y,.515)
            _rope(1.93,y,-.042)
        else:
            _person(1.902,y,-.921,-1,2)
            _person(.157,y,.45,1,5,True)
            _shade()
            _standard(1.815,y,.807,True)
            _jar(.488,y,-.487)
            _bale(-.916,y,.392,_STRAW)
            _bale(-.869,y,-.391,_PAPER)
            _carry(-.128,y,-.449)
            _rope(2.095,y,.212)
