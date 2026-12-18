"""Two readings of the Yellow River in a single grid. Contemporary trunk and a schematic course before 1855."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.interpolate import PchipInterpolator
from PIL import Image
out=Path('demo/cache');out.mkdir(exist_ok=True,parents=True)
W,Z=3104,1632
def project(p):
 return (np.array(p)-[107.75,36.5])*[238.626497052235,-296.85197544873]
def sample(path,step):
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
 return np.stack([np.interp(np.arange(0,s[-1],step),s,c) for c in path.T],-1)
def trace():
 features=json.load(open('data/rivers.geojson'))['features']
 D={f['properties']['HYRIV_ID']:f for f in features}
 i=40515879
 p=[];n=0
 while i:
    f=D[i];v=f['geometry']['coordinates']
    if p:assert np.linalg.norm(np.subtract(v[0],p[-1]))<.01
    p.extend(v);n+=1
    i=f['properties']['NEXT_DOWN']
 print('HydroRIVERS',n,p[0],p[-1])
 # Continue just beyond the last segment onto the Bohai surface.
 p.extend([[119.23,37.784],[119.34,37.791]])
 return sample(project(p),.55)
def course(G,w,sea):
 # Periodic anchors prevent shortcuts across the great bends. Use water observed by JRC
 # at a subregional scale, weighting proximity to the network within each reach.
 g=np.rint(G+[W,Z]).astype(int)
 track=[]
 breaks=list(range(0,len(g)-1,169))+[len(g)-1]
 for l,r in zip(breaks,breaks[1:]):
    xy=g[l:r+1]
    a,b=xy.min(0)-8;c,d=xy.max(0)+9
    line=np.ones((d-b,c-a),'u1')
    line[xy[:,1]-b,xy[:,0]-a]=0
    dist=nd.distance_transform_edt(line)
    ns=np.nonzero(dist<=6.1)
    ix=np.full(dist.shape,-1,'i');ix[ns]=np.arange(len(ns[0]))
    score=.53+dist[ns]**1.8*.171+1.13*np.clip(1-w[b:d,a:c][ns]/90,0,1)**2
    score[sea[b:d,a:c][ns]]=.62+.12*dist[ns][sea[b:d,a:c][ns]]
    E=[]
    for i,j in [(0,1),(1,1),(1,0),(1,-1)]:
        src,dst=np.arange(len(score)),ix[ns[0]+i,ns[1]+j]
        src,dst=src[dst>=0],dst[dst>=0]
        E.append((src,dst,(score[src]+score[dst])*np.hypot(i,j)))
    A,B,C=map(np.concatenate,zip(*E))
    graph=csr_matrix((C,(A,B)),shape=(len(score),len(score)))
    start,end=ix[xy[[0,-1],1]-b,xy[[0,-1],0]-a]
    _,prev=dijkstra(graph,directed=False,indices=start,return_predecessors=True)
    q=[end]
    while q[-1]!=start:
        q.append(prev[q[-1]])
        assert q[-1]>=0
    track.extend([(ns[1][k]+a,ns[0][k]+b) for k in q[:0:-1]])
 x,z=np.array(track).T
 print('low occurrence <32%',((w[z,x]<32)&~sea[z,x]).sum(),'of',len(x))
 return sample(nd.gaussian_filter1d(np.stack([x-W,z-Z],-1).astype('f'),1.15,axis=0,mode='nearest'),1.)
def closest(q,p):return int(np.argmin(np.sum((q-project(p))**2,1)))
def earlier(q):
 # A drawn interpretation of the former southern reach, not modern observations.
 j=closest(q,[114.807,34.95])
 points=project([(114.86,34.89),(115.04,34.82),(115.18,34.67),(115.33,34.62),(115.63,34.53),
 (115.78,34.51),(116.01,34.48),(116.18,34.43),(116.33,34.45),(116.59,34.41),(116.83,34.37),
 (117.03,34.34),(117.18,34.27),(117.33,34.26),(117.46,34.31),(117.7,34.30),(117.92,34.21),
 (118.13,34.13),(118.28,33.967),(118.38,33.91),(118.58,33.83),(118.69,33.74),(118.94,33.66),
 (119.05,33.60),(119.24,33.64),(119.4,33.71),(119.55,33.80),(119.79,33.93),(119.89,34.08),(120.08,34.22),(120.35,34.36),(120.62,34.4)])
 p=np.vstack([q[j],points])
 s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 a=PchipInterpolator(s,p)(np.arange(0,s[-1],.5))
 return j,sample(a,1.)
def widen(wet,q,rad):
 x,z=np.rint(q+[W,Z]).astype('i').T
 for r in np.unique(rad.astype(int)):
    a,b=np.where(np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r)
    mask=rad.astype(int)==r
    wet[z[mask,None]+a-r,x[mask,None]+b-r]=True
marks=dict(Source=(96.036,34.935),Zhaling=(97.25,34.9),Eling=(97.7,34.9),Maqu=(102.08,33.96),First=(102.47,33.42),Guide=(101.45,36.07),Liujia=(103.32,35.94),Lanzhou=(103.82,36.07),Baiyin=(104.68,36.89),Shapotou=(105,37.49),Zhongwei=(105.19,37.51),Yinchuan=(106.39,38.52),Wuhai=(106.81,39.65),Hetao=(107.42,40.64),Baotou=(109.86,40.52),Hekou=(111.15,40.27),Qikou=(110.78,37.64),Hukou=(110.45,36.15),Longmen=(110.59,35.59),Guanque=(110.27,34.86),Tongguan=(110.31,34.61),Shanmen=(111.22,34.8),Xiaolangdi=(112.37,34.92),Zhengzhou=(113.53,34.92),Kaifeng=(114.36,34.86),Lankao=(114.807,34.95),Jinan=(116.97,36.71),Dongying=(118.6,37.64),Delta=(119.14,37.77))
if __name__=='__main__':
 w=np.asarray(Image.open('data/w.tif'));sea=np.asarray(Image.open('data/sea.tif')).astype(bool)
 assert w.shape==(3265,6209)
 q=course(trace(),w,sea)
 j,old=earlier(q)
 print('samples',len(q),len(old),'divergence',j,q[j])
 wet=(w>=48)|sea
 print('base',wet.sum())
 I=np.arange(len(q))
 idx={k:closest(q,p) for k,p in marks.items()}
 R=np.interp(I,[0,idx['Guide'],idx['Lanzhou'],idx['Hekou'],idx['Hukou'],idx['Longmen'],idx['Tongguan'],idx['Kaifeng'],len(q)-180,len(q)],[2.6,3.8,5.4,4.4,3.9,4.6,6,6.7,6.5,14.])
 R+=.82*np.sin(I*.065)**2
 for name,amp in [('Lanzhou',3.4),('Qikou',2.2),('Guanque',2.7),('Kaifeng',3.3)]:
    R+=amp*np.exp(-((I-idx[name])/35.)**2)
 R+=1.8*np.exp(-((I-idx["Hukou"])/19.)**4)
 widen(wet,q,R);widen(wet,old,5.2+1.15*np.sin(np.arange(len(old))*.047)**2)
 print('art',wet.sum())
 for k,i in idx.items():print(k,i,q[i].round(1),q[min(i+7,len(q)-1)].round(1)-q[max(i-7,0)].round(1))
 for k,p in dict(Xuzhou=(117.18,34.27),Suqian=(118.28,33.97),Huaian=(119.05,33.6),Sea=(120.29,34.34)).items():
    i=closest(old,p);print(k,i,old[i].round(1),old[i+7].round(1)-old[i-7].round(1))
 for name,value in [('route',q),('old',old),('wet',wet),('ancient',np.vstack([q[idx['Longmen']:j],old]))]:np.save(out/(name+'.npy'),value)
 (out/'marks.json').write_text(json.dumps(idx))
