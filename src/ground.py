"""Continuous, conforming terrain. 375 m horizontal unit, with artistic relief exaggeration."""
import json
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from PIL import Image
from scipy.spatial import cKDTree
DT=np.dtype([('p','<f4',(3,3)),('color','u1',3),('id','u1'),('uv','<i2',6),('g','<f4')])
W,Z=3104,1632
raw=np.asarray(Image.open('data/d.tif'),np.float32)
route=np.load('demo/cache/route.npy')
wet=np.load('demo/cache/wet.npy')
old=np.load('demo/cache/old.npy')
corridor=np.vstack([route,old])
tree=cKDTree(corridor)
idx=json.load(open('demo/cache/marks.json'))
sites=[tuple(map(round,route[i])) for i in idx.values()]+[(2250,662),(2512,751),(2696,861),(2985,643),(1609,478),(1563,472),(-909,131),(-960,122),(600,523),(665,280),(706,-329),(642,126)]
def terrain():
 # Approximate local stage from the lower envelope of sampled bed elevations.
 # Flatten the river reference for planar reflections, blending into adjacent uplands.
 path=np.rint(corridor+[W,Z]).astype('i')
 stage=raw[path[:,1],path[:,0]]
 level=nd.gaussian_filter1d(nd.percentile_filter(stage,17,25,mode='nearest'),7,mode='nearest')
 level[len(route):]=np.linspace(level[idx['Lankao']],0,len(old))
 z,x=np.mgrid[-Z:Z+1:8,-W:W+1:8]
 distance,index=tree.query(np.stack((x,z),2))
 base=nd.gaussian_filter(level[index],3.8)
 def expand(a):
    return nd.zoom(a,((2*Z+1)/a.shape[0],(2*W+1)/a.shape[1]),order=1)
 # In the far field use the lower envelope of each massif.
 basin=nd.gaussian_filter(nd.minimum_filter(raw[::8,::8],25),6)
 d=np.clip((distance-23)/138,0.,1.)
 base=expand((base*(1-d)+basin*d).astype('f'))
 diff=raw-base
 h=np.maximum(0,diff)
 h=h/89+np.sqrt(h)*.089
 # Preserve low eastern alluvial relief and a visible littoral.
 distance=nd.distance_transform_cdt(~wet,metric='chessboard').astype('f')
 h=.122+h*(.22+.78*np.minimum(1.,distance*.175))
 h[wet]=0
 return h.astype('f')
H=terrain()
def detail(x,z):
 return any((x-i)**2+(z-j)**2<34**2 for i,j in sites) or tree.query([x,z])[0]<15
def grid():
 # Sixteen-post tiles, progressively denser at shore, settlements and on the massif.
 # Neighbours share every boundary vertex, even across level changes.
 tz,tx=np.mgrid[-1632:1632:16,-3104:3104:16]+8
 def fold(a,fn):
    return fn(a[:-1,:-1].reshape(204,16,388,16),axis=(1,3))
 high=fold(H,np.max)
 shore=nd.maximum_filter(fold(wet,np.max),3)&(~nd.minimum_filter(fold(wet,np.min),3))
 distance=tree.query(np.stack((tx,tz),-1))[0]
 near=distance<25.2
 for x,z in sites:near|=(np.hypot(tx-x,tz-z)<46)
 mid=(distance<48)&((tx<-740)|(high>1.45))
 stride=np.where(near,1,np.where(mid|((distance<43)&shore),2,np.where((distance<114)|(shore&(distance<158)),4,np.where((high>9)|(distance<242)|shore,8,16))))
 ts=[]
 def ind(i,j):return (i+1632)*6209+j+3104
 for step in (1,2,4,8,16):
    mask=stride==step
    sides=[np.minimum(stride,np.roll(stride,n,axis=m)) for n,m in [(1,1),(-1,0),(-1,1),(1,0)]]
    diff=np.any([b<stride for b in sides],0)
    row=tz[mask&~diff]-8;col=tx[mask&~diff]-8
    a=ind(row,col)[:,None]+np.array([i*6209+j for i in range(0,16,step) for j in range(0,16,step)])
    a=a.ravel()
    ts.append(np.stack((a,a+6209*step,a+6210*step,a,a+6210*step,a+step),1).reshape(-1,3))
    border=[]
    for i,j in np.argwhere(mask&diff):
        pitch=[int(s[i,j]) for s in sides]
        orig=int(ind(tz[i,j]-8,tx[i,j]-8))
        for u in range(0,16,step):
            for v in range(0,16,step):
                a=orig+u*6209+v
                r=[pitch[0] if v==0 else step,pitch[1] if u+step==16 else step,pitch[2] if v+step==16 else step,pitch[3] if u==0 else step]
                poly=[a+q*6209 for q in range(0,step,r[0])]
                poly +=[a+step*6209+q for q in range(0,step,r[1])]
                poly +=[a+step*6210-q*6209 for q in range(0,step,r[2])]
                poly +=[a+step-q for q in range(0,step,r[3])]
                if len(poly)==4:border.extend([(poly[0],poly[1],poly[2]),(poly[0],poly[2],poly[3])])
                else:border.extend([(a+3105*step,b,poly[(n+1)%len(poly)]) for n,b in enumerate(poly)])
    if border:ts.append(np.asarray(border))
    print('terrain stride',step,mask.sum(),flush=True)
 return np.concatenate(ts).astype('i4')
def dye():
 # Tinted paper, warm flat washes and directional dry-brush marks.
 rng=np.random.default_rng(1712)
 def sample(s):return nd.gaussian_filter(rng.standard_normal(H.shape,dtype='f'),s)*s*3.5
 h=nd.gaussian_filter(H,1.23)
 dz,dx=np.gradient(h)
 shade=np.clip(dx*.67-dz*.44,-.49,.33)
 k=sample(4.1)
 erode=(h-nd.gaussian_filter(h,6.2))
 roughness=np.sqrt(dx**2+dz**2)
 slope=np.clip(roughness*2.4,0,1)
 p=np.clip((h-.16)*.53,0,1)
 tone=179-14*sample(1.43)-11*k+51*shade-24*slope+12*erode-22*p
 # Dots gather in branching ridge bands. Uninked dry slopes catch the light.
 moss=np.clip(1.61*(sample(.72)+.66*k-1.18),0,1)*np.clip(.21+p,0,1)
 tone=np.clip(tone-67*moss,54,228)
 # Accents of malachite climbing to azurite on the summits.
 tone+=12
 jade=np.clip((h-.63)*.48+.19*k+.19*slope,0,1)
 blue=np.clip((h-4.1)*.21+.16*k,0,1)
 rock=np.clip((roughness-.55)*.72,0,.55)*np.clip(k+.5,0,1)
 rgb=np.empty((*H.shape,3),'f')
 rgb[:,:,0]=tone*(1.114-.61*jade-.132*blue+.39*rock)
 rgb[:,:,1]=tone*(.975+.089*jade-.259*blue-.08*rock)
 rgb[:,:,2]=tone*(.692+.124*jade+.093*blue-.148*rock)
 # Wind-bleached ridgelines above the plateau.
 snow=np.clip((raw-4640)/380-.19*k,0,.9)
 for j,c in enumerate((226.,229.,216.)):rgb[:,:,j]+=(c-rgb[:,:,j])*snow
 rgb[wet]=[145,139,125]
 rgb[wet&nd.maximum_filter(~wet,3)]=[129,124,109]
 return np.clip(rgb,0,255).astype('u1')
def build():
 p=Path('demo/cache');p.mkdir(exist_ok=True,parents=True)
 f=grid()
 rgb=dye()
 v=np.unique(f)
 print(len(v),'vertices',len(f),'faces')
 # The only free boundary is the 2328 x 1224 km perimeter.
 edge=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
 key=np.min(edge,axis=1).astype('i8')*H.size+np.max(edge,axis=1)
 e,c=np.unique(key,return_counts=True)
 assert c.max()==2
 edge=e[c==1]
 x,z=edge//H.size,edge%H.size
 assert np.all(((x%6209==z%6209)&np.isin(x%6209,[0,6208]))|((x//6209==z//6209)&np.isin(x//6209,[0,3264])))
 assert len(v)-len(e)+len(f)==1
 print('boundary edges',len(edge),'Euler 1, conforming')
 np.savez(p/'terrain.npz',f=f,rgb=rgb)
 with (p/'t.bin').open('wb') as stream:
    for m in range(0,len(f),150000):
        ind=f[m:m+150000]
        batch=np.zeros(len(ind),DT)
        z,x=np.divmod(ind,6209)
        batch['p']=np.stack((x-3104,H[z,x],z-1632),axis=-1)
        g=rgb[z,x]
        batch['uv'].view('u1').reshape(-1,12)[:,:9]=g.reshape(-1,9)
        batch['color']=g.mean(1)
        water=wet[z,x].all(1)
        batch['id']=np.where(water,2,5)
        batch.tofile(stream)
def height(x,z):
 x+=3104;z+=1632
 i=int(z);j=int(x);a=x-j;b=z-i
 return float(H[i,j])*(1-max(a,b))+float(H[i+1,j+1])*min(a,b)+float(H[i,j+1])*max(0,a-b)+float(H[i+1,j])*max(0,b-a)
if __name__=='__main__':build()
