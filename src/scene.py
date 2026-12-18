from craft import *
import craft, shutil, towers, fleet, haulers
from ground import height,H,wet,sites
from ground import DT,route,detail
import bridges,grove,skinraft,loess,waterwheel,yellowtowers,hukou
from ground import old,idx,corridor,sites
from collections import Counter
from scipy.spatial import cKDTree
folder=Path('demo/cache')
folder.mkdir(exist_ok=True,parents=True)
R.seed(717)
rng=np.random.default_rng(722)
library={};objects=[];cast=[];stops=[];anchors=[];foot=[];plants=[];docks=[]
def consume():
    space()
    fs=np.zeros(len(allFaces),DT)
    fs['p']=np.float32([f[:3] for f in allFaces])
    col=np.uint32([f[3] for f in allFaces])
    fs['color']=(col[:,None]>>[16,8,0])&255
    fs['id']=[f[4] for f in allFaces]
    allFaces.clear()
    a,b,c=fs['p'].transpose(1,0,2)
    return fs[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7]
def define(key,f,*args):
    if key not in library:
        staged=allFaces[:];allFaces.clear()
        space();f(*args);library[key]=consume();allFaces.extend(staged)
def place(key,x,y,z,a=0,s=1,kind='set'):
    objects.append((key,x,y,z,a,s,kind))
def prepare():
    for kind in ['house','hut','pavilion','tower']:
        for j in range(5):define(kind+str(j),building,kind,j)
    for kind in ['willow','round','pine','bare','bamboo']:
        for j in range(10):define(kind+str(j),grove.tree,kind,j)
    for j in range(10):define('guest'+str(j),actor,j)
    for j in range(8):define('boat'+str(j),junk,j>=4,j%4)
    for j in range(6):
        define('stone'+str(j),grove.stone,j)
        define('reed'+str(j),grove.reeds,j)
    for j in range(3):define('duck'+str(j),teal,j)

def xy(x,z,a,i,j):return x+i*cos(a)-j*sin(a),z+i*sin(a)+j*cos(a)
def clear(x,z,r,ls):
    return all((x-u)**2+(z-v)**2>(rr+r)**2 for u,v,rr in ls)
def person_at(x,y,z,a,s,j=None):
    if j is None:j=R.randrange(8)
    place('guest'+str(j),x,y,z,a,s,'people')

def support(x,z,y,s,a):
    space(x,z,a)
    for k in [-1.55,0,1.55]:
        for m in [-1.11,1.11]:
            u,v=xy(x,z,a,k*s,m*s)
            h=height(u,v)-.24*s
            beam((k*s,h,m*s),(k*s,y,m*s),.128*s,wood,n=4)
        beam((k*s,y-.159*s,-1.31*s),(k*s,y-.159*s,1.31*s),.115*s,wood)
    space()
def lodge(number,x,z,s,a,kind):
    
    best=None;score=1e4
    def search(rad,count):
        nonlocal score,best
        for i in range(count):
            d=rad*sqrt(i/count)
            u,v=xy(x,z,i*2.39996,d,0)
            if not detail(u,v) or height(u,v)<.065 or not clear(u,v,2.18*s,foot) or not clear(u,v,2.17*s,stops):continue
            heights=[height(*xy(u,v,a,dx*s,dz*s)) for dx in [-1.76,-.9,0,.9,1.76] for dz in [-1.27,0,1.27]]
            lo,hi=min(heights),max(heights)
            if lo<.04 or hi-lo>s*1.24:continue
            effort=d*.146+(hi-lo)*.94
            if effort<score:
                score=effort;best=(u,v,lo,hi)
            if effort<d*.146+.02:break
    search(11,124)
    if not best:search(16,261)
    if best is None:raise ValueError((x,z))
    x,z,lo,hi=best
    foot.append((x,z,s*2.23));y=hi+.135*s
    place(kind+str(number%5),x,y,z,a,s,'building')
    if y-lo>.69*s:support(x,z,y,s,a)
    else:
        space(x,z,a)
        box(0,lo-.24*s,0,3.58*s,y-lo+.24*s,2.57*s,0x99876a)
        space()
    return x,z

def trail(points,r):
    last=None
    for (x,z),(u,v) in zip(points,points[1:]):
        d=math.dist((x,z),(u,v))
        a=atan2(v-z,u-x)
        for t in np.linspace(0,d,max(3,int(d*4))):
            pts=[xy(x,z,a,t,k*r) for k in [-.5,.5]]
            pts=[(i,height(i,j)+.025,j) for i,j in pts]
            if min(p[1] for p in pts)<.052:last=None;continue
            if last:q(*last,*reversed(pts),0xcab998)
            last=pts
def save():
    np.savez(folder/'library.npz',**library)
    ship=0;out=folder/'land.bin'
    shutil.copyfile(folder/'t.bin',out)
    with out.open('ab') as stream:
        for key,x,y,z,a,s,k in objects:
            f=library[key].copy()
            c=cos(a);b=sin(a)
            f['p']=(f['p']@np.float32([[c,0,b],[0,1,0],[-b,0,c]]))*s+np.float32([x,y,z])
            if key=='rotor':f['g']=2
            if k=='people':
                f['g']=3+len(cast);cast.append((x,y,z,0.))
            if k=='boat':
                f['g']=1;f['uv'][:,:4]=[ship,round(x*8),round(z*10),round(a*1000)];ship+=1
            f.tofile(stream)
    np.asarray(cast,'<f4').tofile(folder/'actors.bin')
    print(Counter(i[-1] for i in objects),out.stat().st_size//56,'faces')
    (folder/'objects.json').write_text(json.dumps(objects))
    (folder/'stops.json').write_text(json.dumps([anchors,docks]))

def teal(j):
    plumage=[0x685b49,0x493f32,0xe2daca][j]
    bulb(0,.084,0,.295,.154,plumage,7,rz=.52)
    for s in (-1,1):
        bulb(-.034,.12,.095*s,.189,.092,0x393833,5,rz=.41)
    beam((.15,.14,0),(.206,.26,0),.073,plumage)
    bulb(.212,.27,0,.092,.094,0x343832 if j!=2 else plumage,6)
    bulb(.317,.25,0,.066,.025,0xc7834b,6,rz=.65)
    for i in (-1,1):tri((-.38,.21,.037*i),(-.2,.084,-.09*i),(-.16,.2,.096*i),plumage)

def stand(x,z,a,w,d,base):
    space(x,z,a)
    low=min(height(*xy(x,z,a,u*w,v*d)) for u in (-.5,0,.5) for v in (-.5,0,.5))
    box(0,low-.11,0,w,base-low+.11,d,0x867764)
    box(0,base-.16,0,w+.19,.16,d+.15,0xbbaa8a)
    for side in [-1,1]:
        for i in np.arange(-w/2+.25,w/2,.53):
            if abs(i)<1.23:continue
            box(i,base-.529,side*d/2,.497,.338,.068,tint(0x887767,un(.87,1.18)))
        for j in range(4):
            box(0,base-.102*(j+1),side*(d*.5+.124+j*.22),2.23,.102,.25,0xa79880)
    space()
def monument(j,x,z,a,k):
    w,d=[(5,5),(8.15,8.15),(8.98,7),(11.72,6.22),(17.63,5.46),(9,9),(9.2,9.2),(15.25,14),(9.6,7),(9.6,7),(9.6,7),(9.6,7)][j]
    w*=k;d*=k
    best=100
    for n in range(363):
        u,v=xy(x,z,n*2.39996,.91*sqrt(n),0)
        if not detail(u,v) or not clear(u,v,max(w,d)*.61,foot+stops):continue
        h=[height(*xy(u,v,a,b*w,c*d)) for b in [-.5,-.25,0,.25,.5] for c in [-.5,0,.5]]
        score=(max(h)-min(h))*.76+.101*sqrt(n)
        if min(h)<.05:continue
        if score<best:best=score;point=(u,v,max(h)+.224,min(h))
    if best==100:return
    x,z,y,lo=point
    if best==100:return
    name='landmark'+str(j)
    stand(x,z,a,w,d,y)
    place(name,x,y,z,a,k,'building')
    foot.append((x,z,max(w,d)*.604))
    print('tower',j,round(x,1),round(z,1),round(y,2),round(y-lo,2))
def riverline(path,i,side):
    x,z=path[i];u,v=path[i+4]-path[i-4]
    a=atan2(v,u)+(pi if side<0 else 0)
    # Face into the river, +Z local. Advance from the centre to the first dry cell.
    for r in np.arange(2.,34,.19):
        px,pz=xy(x,z,a,0,-r)
        if height(px,pz)>.078 and height(*xy(x,z,a,0,-r-1.28))>.078:
            return float(px),float(pz),a
    return None
def pier(j,x,z,a,L):
    a+=pi/2
    x,z=xy(x,z,a,-.43,0)
    h=max(height(x,z)+.105,.48)
    if h>1.35 or height(x,z)<.015 or height(*xy(x,z,a,L-.95,0))>0:return
    if not clear(x,z,1.5,foot+stops) or not detail(x,z):return
    if min(height(*xy(x,z,a,p,0)) for p in (-.5,0))<.041:return
    if any(height(*xy(x,z,a,p,0))>.002 for p in np.linspace(L*.48,L,6)):return
    j=len(docks)
    name='pier'+str(j)
    define(name,bridges.pier,L,h,j%4)
    place(name,x,0,z,a,1,'set')
    docks.append((x,z,a,L,h))
    for d in np.arange(-.3,L+.45,.5):stops.append((*xy(x,z,a,d,0),1.15))
    u,v=xy(x,z,a,L-1.12,.0)
    person_at(u,h,v,a-pi/2,.79,[1,9,3,7,5,0,4,8][j%8])
    if j%3:
        u,v=xy(x,z,a,L*.285,.04)
        person_at(u,h,v,a+pi/2,.75,3)
def settings():
    define('wheelbase',waterwheel.base)
    define('rotor',waterwheel.rotor)
    library['rotor']['p'][:,:,1]-=3.5
    for key,y in [('wheelbase',0.),('rotor',3.5)]:place(key,-937.5,y,122.5,0.,1.,'set')
    for u in [-941,-937.5,-934]:stops.append((u,122,2.02))
    stops.append((-937.5,119,2.4))
    define('cascade',hukou.cascade)
    place('cascade',643.,0.,104.,-.043,1.,'set')
    for z in range(90,114,2):stops.append((643,z,6.4))
def inns(fronts):
    for x,z,a in fronts:
        x,z=xy(x,z,a,1.48,1.49)
        y=height(x,z)
        if y<.08 or not clear(x,z,.6,foot+stops):continue
        space(x,z,a)
        beam((0,y-.2,0),(0,y+3.6,0),.056,wood,n=5)
        beam((-.42,y+3.33,0),(1.34,y+3.33,0),.046,wood)
        # Forked silk banner, with a brush-stroked 酒.
        q((.19,y+3.3,0),(1.16,y+3.3,0),(1.25,y+1.71,0),(.27,y+1.71,0),0x9c3827)
        q((.263,y+3.2,.012),(1.1,y+3.2,.012),(1.16,y+1.83,.012),(.33,y+1.83,.012),0xe3c893)
        for i,b in enumerate([2.87,2.57,2.12]):beam((.415,y+b,.04),(.489,y+b-.078,.04),.032,0x352b27)
        for b in [2.06,2.31,2.77,2.97]:beam((.6,y+b,.04),(1.008,y+b,.04),.026,0x352b27)
        for u in [.609,1.0]:beam((u,y+2.06,.04),(u,y+2.77,.04),.026,0x352b27)
        for u in [.75,.89]:beam((u,y+2.97,.04),(u-.026,y+2.453,.04),.023,0x352b27)
        space();stops.append((x,z,.7))
def village():
    # Landmarks and cave houses. Positions are nudged to dry terrain and foundations.
    for j,x,z,a,k in [(5,-948,113,-.09,.71),(7,610,481,1.96,.81),(6,1596,492,3.18,.8),
       (0,665,270,-1.45,.68),(4,662,283,-1.79,.55),(3,631,570,2.95,.58),
       (4,1575,492,3.14,.71),(3,1612,488,3.13,.59),(4,2242,675,3,.68),
       (0,2693,849,.14,.61),(3,2192,-51,3.13,.62),(4,-276,-596,1.58,.55),
       (3,-922,113,.12,.58),(0,1390,469,3.07,.55),(4,1094,452,.19,.54),
       (8,734,-338,1.62,.78),(9,731,-351,1.45,.7),(8,714,-328,-1.67,.71),
       (10,-933,114,.1,.64),(11,-961,112,.15,.73),(10,-598,-307,.18,.71),
       (11,506,-1208,.07,.74),(8,815,492,0,.69),(9,837,489,0,.66),
       (10,1582,490,3.21,.7),(11,1606,490,3.2,.73)]:
        monument(j,x,z,a,k)
    villas=[];fronts=[]
    for group,path in [([
        ('Maqu',0,1,'ch'),('Guide',1,1,'Hhc'),('Liujia',0,-1,'hc'),('Lanzhou',-27,1,'hcHh'),
        ('Lanzhou',-12,1,'Hhc'),('Lanzhou',12,1,'HhHc'),('Lanzhou',27,1,'cHhh'),
        ('Baiyin',1,1,'ch'),('Shapotou',0,-1,'HhH'),('Zhongwei',4,1,'hHh'),('Yinchuan',0,1,'HhcH'),
        ('Wuhai',0,-1,'hH'),('Hetao',0,1,'hHh'),('Baotou',0,1,'hHHcH'),('Hekou',1,-1,'hHc'),
        ('Qikou',-9,1,'hHc'),('Qikou',10,1,'hHhH'),('Qikou',1,-1,'hcH'),
        ('Longmen',-9,-1,'cHh'),('Longmen',14,1,'hHH'),('Guanque',-17,1,'hcHH'),
        ('Guanque',0,1,'chhH'),('Guanque',14,1,'cHHh'),('Tongguan',13,-1,'hHc'),
        ('Shanmen',0,1,'hcHh'),('Xiaolangdi',-6,1,'cHHh'),('Zhengzhou',0,-1,'hchH'),
        ('Kaifeng',-33,-1,'HhHH'),('Kaifeng',-17,-1,'HcHHh'),('Kaifeng',-3,-1,'HhHcH'),
        ('Kaifeng',14,-1,'cHHh'),('Kaifeng',27,-1,'HhHHh'),('Kaifeng',46,-1,'hHcH'),
        ('Kaifeng',-9,1,'hHH'),('Lankao',12,-1,'HhH'),('Jinan',-7,-1,'hHHcH'),('Jinan',13,1,'HcH'),
        ('Dongying',1,-1,'hHc'),('Delta',-28,1,'ch')],route),
        ([(210,0,-1,'hHH'),(634,0,-1,'HhcH'),(615,0,1,'hHh'),(937,3,1,'cHhH'),(1154,0,1,'HhhHc'),
        (1170,0,-1,'HcHH'),(1381,0,-1,'hhc'),(1496,0,1,'hc')],old)]:
      for index,off,side,names in group:
        i=(idx[index] if path is route else index)+off
        shore=riverline(path,i,side)
        if not shore:continue
        u,v,a=shore
        if (len(villas)%3==0 or index in ('Kaifeng','Lanzhou','Guanque',634,1154)):
            pier(len(villas),u,v,a,4.25+.45*(len(villas)%4))
        x,z=xy(u,v,a,0,-4.17)
        villas.append((x,z,a,names))
        rooms=[]
        for j,ch in enumerate(names):
            u,v=xy(x,z,a,[0,-3.95,3.97,-.4,4.14,-4.16][j],[0,-.49,-.77,-4.07,-4.47,-4.28][j])
            kind={'c':'pavilion','H':'house','h':'hut'}[ch]
            try:rooms.append(lodge(len(rooms)+len(foot),u,v,un(.69,.85),a+un(-.13,.13),kind))
            except ValueError:continue
        if rooms:fronts.append((*rooms[0],a))
        for u,v in rooms[1:]:trail([rooms[0],(u,v)],.62)
        for j in range(len(rooms)):
            for _ in range(28):
                p,q=xy(*rooms[j],a+un(-1,1),0,un(1.9,3.61))
                if height(p,q)>.091 and clear(p,q,.49,foot+stops) and detail(p,q):
                    person_at(p,height(p,q),q,a+un(-1,1),un(.66,.85),pick([7,8,9,5,4,1,3]))
                    stops.append((p,q,.52));break
    inns(fronts[::2]);return villas
def launch():
    spots=[]
    # Shallow sampans, trackers, oared passenger boats, high-sided merchantmen.
    def sail(i,x,z,a,m,s,range2=14):
        big=m>=8
        name=('ship'+str(m-8)) if big else ('boat'+str(m))
        if m>=18:name="raft"+str(m-18)
        half=(4.64 if big else 3.46)*s+.6
        width=(2.65 if m>=15 and m<=17 else 1.65)*s+.38
        for k in range(223):
            u,v=xy(x,z,k*2.4,sqrt(k/222)*range2,0)
            if height(u,v)>0 or not clear(u,v,half*.79,stops+spots):continue
            if not detail(u,v):continue
            if all(height(*xy(u,v,a,p,q))==0 for p in np.linspace(-half,half,27) for q in [-width,0,width]):break
        else:return
        place(name,u,0,v,a,s,'boat')
        spots.append((u,v,half*.88))
    for path,index,options in [(route,idx['Lanzhou'],[19,18,18,19,21,18,19]),
      (route,idx['Qikou'],[20,21,19,20]),(route,idx['Longmen'],[8,20,21,12,7]),
      (route,idx['Guanque'],[14,15,21,17,12,2,9]),(route,idx['Kaifeng'],[16,14,15,10,19,17,20,12,8,21,11,13]),
      (route,idx['Jinan'],[9,14,20,8]),(old,634,[10,9,17,20]),(old,1154,[10,20,8,11]),
      (old,1515,[13,11,8,7]),(route,12862,[8,12,9,14,4,15])]:
        for i,m in enumerate(options):
            t=round(index+8.6*(i-(len(options)-1)/2))
            x,z=path[t];dx,dz=path[t+4]-path[t-4]
            a=atan2(dz,dx)+(pi if i%3==0 else 0)
            sail(t,x,z+1.6*(-1)**i,a,m,un(.72,.94),7)
    for path,start in [(route,2850),(old,45)]:
        for j in range(start,len(path)-40,208):
            x,z=path[j];u,v=path[j+4]-path[j-4]
            if clear(x,z,13,spots):sail(j,x,z,atan2(v,u),pick([18,19,20] if j<7600 and path is route else [0,2,3,4,5,8,10,15,21]),un(.54,.73),6)
    print('afloat',len(spots));stops.extend(spots)

def trees(villas):
    from collections import defaultdict
    cells=defaultdict(list)
    def add(x,z,r):
        cells[(int(x//7),int(z//7))].append((x,z,r))
    for p in stops+foot:add(*p)
    def free(x,z,r):
        i,j=int(x//7),int(z//7)
        return all(clear(x,z,r,cells.get((k,l),())) for k in range(i-2,i+3) for l in range(j-2,j+3))
    def plant(x,z,k,s):
        if not free(x,z,s*.74) or not detail(x,z):return
        y=height(x,z)
        if y<.093:return
        place(k+str(R.randrange(10)),x,y,z,un(-3.14,3.14),s,'tree')
        add(x,z,s*.75)
    for x,z,a,c in villas:
        for i in range(49):
            u,v=xy(x,z,a,un(-13.8,13.8),un(-13,5))
            k=pick(['pine','pine','round','bamboo','bare','willow' if i%2 else 'round'])
            if abs(v-z)<2 and i%4:continue
            plant(u,v,k,un(.55,1.01))
    for x,z in [(-947,117),(-934,115),(735,-333),(610,481),(663,285),(1574,491),(1593,492),(1611,488),(2242,674),(2684,841)]:
        for k in range(15):plant(x+un(-7,7),z+un(-5,5),pick(['pine','willow','round','bare']),un(.69,.93))
    for j in range(800,len(corridor),23):
        x,z=corridor[j]
        a=un(-3.14,3.14);r=un(6.8,12)
        k=pick(['pine','pine','round','bare','willow'])
        for _ in range(R.randint(2,6)):
            u,v=xy(x,z,a,r+un(-3,3),un(-4,4))
            plant(u,v,k,un(.47,.91))
    # Actual shoreline cells, with larger angular rocks in the gorge.
    edge=np.argwhere(wet[1:-1,1:-1]&~(wet[1:-1,:-2]&wet[1:-1,2:]&wet[2:,1:-1]&wet[:-2,1:-1]))[:,::-1]-[3103,1631]
    from ground import tree
    edge=edge[tree.query(edge,distance_upper_bound=14)[0]<14]
    for i in rng.permutation(len(edge))[:3640]:
        x,z=map(float,edge[i])
        if not free(x,z,.37):continue
        if 599<x<787 and z<298:k='stone';s=un(.63,1.44)
        else:k=pick(['stone','reed']);s=un(.47,1.01)
        place(k+str(R.randrange(6)),x,-.019,z,un(-3,3),s,'bank')
        add(x,z,.38)
    for x,z in [(-942,124),(1589,473),(603,503),(2251,663),(2701,861)]:
        for j in range(12):
            u,v=x+un(-5,5),z+un(-3,3)
            if free(u,v,.45) and all(height(u+k,v+t)==0 for k in (-.5,.5) for t in (-.5,.5)):
                place('duck'+str(j%3),u,0,v,-.77+un(-.41,.43),un(.6,.87),'bank')
                add(u,v,.53)

def mount():
    for x,z,k,a in [(1587,485,'mule2',.17),(1590,484,'mule3',.09),(1584,484,'mule0',.09),
              (600,468,'calf0',.13),(603,471,'calf2',3.1),(607,470,'calf1',-.2),
              (-946,118,'mule1',.39),(722,-353,'mule2',2.16),(730,-346,'mule3',1.9),(730,-349,'mule0',1.68),
              (1582,485,'mule1',.2),(1568,485,'mule2',.2),(2253,654,'calf2',2.1)]:
        for n in range(206):
            p,q=xy(x,z,n*2.39996,.51*sqrt(n),0)
            if not clear(p,q,.99,foot+stops) or not detail(p,q):continue
            H=[height(*xy(p,q,a,i,j)) for i in (-.74,0,.74) for j in (-.19,.19)]
            if min(H)<.083 or max(H)-min(H)>.113:continue
            place(k,p,height(p,q),q,a,.78,'set');stops.append((p,q,.99));break

def main():
    prepare()
    for j in range(5):define('landmark'+str(j),towers.landmark,j)
    for j in range(10):define('ship'+str(j),fleet.ship,j)
    for j in range(4):define('mule'+str(j),haulers.mule,j)
    for j in range(3):define('calf'+str(j),haulers.calf,j)
    for j in range(3):define('landmark'+str(5+j),yellowtowers.landmark,j)
    for j in range(4):define('landmark'+str(8+j),loess.home,j)
    for j in range(4):define('raft'+str(j),skinraft.vessel,j)
    settings();villas=village();mount()
    library['shore']=consume();place('shore',0,0,0)
    launch();trees(villas);save()
if __name__=='__main__':main()
