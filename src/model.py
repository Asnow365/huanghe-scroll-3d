"""One self-contained GLB, shared meshes, a downstream camera, moving figures and boats."""
from pathlib import Path
import math, json,struct
from math import sin,cos
import numpy as np
from scipy.interpolate import PchipInterpolator
from ground import H,wet
out=Path('Huanghe.glb')
folder=Path('demo/cache')
# The aim follows a smoothed watercourse at altitude. Drop into the
# river at specific moorings, retaining the true bank coordinates.
from scipy.ndimage import gaussian_filter1d
xy=gaussian_filter1d(np.load(folder/'route.npy'),39.,axis=0,mode='nearest')
# Seconds, route sample, target height, orbit radius, yaw, pitch, optional east & south
K=[
(0,0,9,146,1.21,.38,-2794,465),(8,346,10,183,1.48,.375),
(12,475,7,137,1.96,.244,-2410,464),(18,810,14,191,1.9,.47),
(45,2337,9,139,2.51,.365,-1267,908),(50,2556,11,161,2.33,.422),
(73,3813,13,157,1.74,.49),(84,4402,14,168,1.25,.44),
(89,4598,9,89,.853,.32),(93,4637,6.1,52,.56,.27,-939,124),
(98,4640,6.1,32,.415,.248,-937.4,123),(103,4741,11,132,1.2,.404),
(116,5422,5,75,1.99,.25,-654,-280),(127,5993,8,124,2.16,.42),
(141,6761,8,164,2,.54),(154,7461,12,143,1.38,.37),
(161,7815,11,146,.12,.42),(177,8742,11,139,-1.25,.41),
(181,8870,5,44,-1.688,.28,724,-342),(185,8873,4.14,32,-1.42,.247,724,-340),
(189,8977,13,135,-.76,.49),(195,9334,11,117,.16,.42),
(199,9424,2.75,32,.253,.411,643,104),(202,9425,1.6,16,.06,.256,643,104),
(207,9609,5.15,54,.36,.32,675,273),(211,9730,11,112,-.4,.43),
(215,9856,5.62,48,-1.619,.25,608,479),(219,9859,4.72,41,-1.084,.192,600,482),
(224,9943,11,131,.151,.464),(235,10554,11,167,1.34,.48),
(242,10892,8,122,2.09,.4),(247,11019,8,101,2.5,.383),
(251,11114,6.7,51,2.71,.25,1588,477),(257,11118,5.96,41,3.42,.191,1579,476),
(262,11250,8,139,2.58,.397),(279,12159,7,128,2.43,.453),
(290,12712,6,124,1.92,.34),(296,12864,3.5,79,1.63,.147,2715,-374),
(300,12910,6,122,1.31,.225)]
R=[]
for i,(t,j,h,d,a,b,*pin) in enumerate(K):
 if i:
    t0,j0,h0,d0,a0,b0,*_=K[i-1]
    if j-j0>180:
        # Survey the bends at a much finer interval than the stop list.
        for r in range(j0+58,j-40,58):
            w=(r-j0)/(j-j0)
            x,z=xy[r]
            R.append([t0+w*(t-t0),x,h0+w*(h-h0),z,d0+w*(d-d0),a0+w*(a-a0),b0+w*(b-b0)])
 x,z=pin or xy[j]
 R.append([t,x,h,z,d,a,b])
R=np.array(R)
P=PchipInterpolator(R[:,0],R[:,1:])
def trip(t):return P(t)
def quat(y,x):
 sy,cy=sin(y/2),cos(y/2);sx,cx=sin(x/2),cos(x/2)
 return [cy*sx,sy*cx,-sy*sx,cy*cx]
def camera(t):
    x,y,z,d,a,b=trip(t)
    return [x+d*sin(a)*cos(b),y+d*sin(b),z+d*cos(a)*cos(b)],quat(a,-b)
def main():
    objects=json.loads((folder/'objects.json').read_text())
    src=np.load(folder/'library.npz')
    array=bytearray();vias=[];attrs=[];primitives=[];nodes=[]
    def push(k,v):k.append(v);return len(k)-1
    def view(b,**kw):
        p=push(vias,dict(buffer=0,byteLength=len(b),byteOffset=len(array),**kw))
        array.extend(b);array.extend(b'\0'*(-len(array)%4))
        return p
    def accessor(v,ty,n,code=5126,**kw):
        return push(attrs,dict(bufferView=v,componentType=code,type=ty,count=n,**kw))
    def positions(p):
        v=view(p.astype('<f4').tobytes(),target=34962)
        return accessor(v,'VEC3',len(p),min=p.min(0).tolist(),max=p.max(0).tolist())
    def indices(f):
        size=f.max()>65535
        v=view(f.astype('<u4' if size else '<u2').tobytes(),target=34963)
        return accessor(v,'SCALAR',f.size,5125 if size else 5123)
    def colors(rgb):
        c=rgb.astype('f4')/255
        c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        ca=np.full((len(c),4),65535,'<u2')
        ca[:,:3]=np.rint(65535*c)
        return accessor(view(ca.tobytes(),target=34962),'VEC4',len(ca),5123,normalized=True)
    def geom(key,fs):
        xyz=fs['p'].reshape(-1,3);rgb=np.repeat(fs['color'],3,0)
        raw=np.zeros((len(xyz),16),'u1')
        raw[:,:12]=xyz.astype('<f4').view('u1').reshape(-1,12);raw[:,12:15]=rgb
        _,ix,faces=np.unique(raw.view('V16').ravel(),return_index=True,return_inverse=True)
        p=xyz[ix];c=rgb[ix]
        f=faces.reshape(-1,3)
        # Share the position/color stream across the silk lights and opaque materials.
        attributes=dict(POSITION=positions(p),COLOR_0=colors(c))
        part=[]
        for mat,mask in [(2,~np.isin(fs['id'],[11,12])),(3,fs['id']==11),(4,fs['id']==12)]:
            if np.any(mask):part.append(dict(attributes=attributes,indices=indices(f[mask]),material=mat))
        return push(primitives,dict(name=key,primitives=part))
    terrain=np.load(folder/'terrain.npz')
    f=terrain['f'];ix,idx=np.unique(f,return_inverse=True)
    idx=idx.reshape(-1,3)
    z,x=np.divmod(ix,6209)
    p=np.stack([x-3104,H[z,x],z-1632],axis=1).astype('f4')
    rgb=terrain['rgb'][z,x]
    lake=wet.ravel()[f].all(1)
    normal=np.zeros_like(p)
    diff=p[idx[:,1]]-p[idx[:,0]]
    n=np.cross(diff,p[idx[:,2]]-p[idx[:,0]])
    for i in range(3):np.add.at(normal,idx[:,i],n)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    attr=dict(POSITION=positions(p),COLOR_0=colors(rgb),NORMAL=accessor(view(normal.tobytes(),target=34962),'VEC3',len(p)))
    water_attr=dict(POSITION=attr['POSITION'])
    g=push(primitives,dict(name='墨染江山',primitives=[dict(attributes=attr,indices=indices(idx[~lake]),material=0),dict(attributes=water_attr,indices=indices(idx[lake]),material=1)]))
    root=dict(name='黄河万里图 · 九曲行',children=[],extras=dict(centre=[107.75,36.5],grid='WGS84 eqc lat_ts=36.5',axes='X east, -Z north, Y elevation, local river plane Y=0',metresPerUnit=375,theme='stylized miniature'))
    nodes.append(root);root['children'].append(push(nodes,dict(name='黄河 · 河源至海 · 今河与故道',mesh=g)))
    kinds={'building':'村舍与楼阁','tree':'松柳与寒林','boat':'舟楫与船夫','bank':'石滩、水禽与芦苇','people':'游人','set':'埠头与乡道'}
    groups={}
    for k,title in kinds.items():
        groups[k]=push(nodes,dict(name=title,children=[]))
        root['children'].append(groups[k])
    mesh={k:geom(k,src[k]) for k in src.files if k in {o[0] for o in objects}}
    print('mesh bytes',len(array),flush=True)
    anim=dict(name='九曲行 · 自西向东',channels=[],samplers=[])
    def grid(dt):
        t=np.arange(0,300+dt*.5,dt,dtype='<f4')
        return t,accessor(view(t.tobytes()),'SCALAR',len(t),min=[0],max=[300])
    def track(i,attr,clock,p):
        a=np.asarray(p,dtype='<f4')
        assert np.isfinite(a).all()
        if attr=='rotation':assert abs(np.linalg.norm(a,axis=1)-1).max()<.00001
        output=accessor(view(a.tobytes()),'VEC'+str(a.shape[1]),len(a))
        samp=push(anim['samplers'],dict(input=clock,output=output,interpolation='LINEAR'))
        anim['channels'].append(dict(sampler=samp,target=dict(node=i,path=attr)))
        nodes[i][attr]=a[0].tolist()
    t,clock=grid(.25);tv,tc=grid(.5)
    nb=npeople=0
    for j,(key,x,y,z,a,s,k) in enumerate(objects):
        v=push(nodes,dict(name=f'{key if k!="set" or not key.startswith("boat") else "towboat"}_{j:04d}',mesh=mesh[key],translation=[x,y,z],scale=[s,s,s],rotation=quat(-a,0)))
        nodes[groups[k]]['children'].append(v)
        if k=='boat':
            phase=2*np.pi*(t+5)/5+nb*2.386
            pos=np.stack([x+.52*cos(a)*np.sin(phase),y+.057*np.sin(2*phase+.3),z+.35*sin(a)*np.sin(phase)+.1*np.cos(phase)],axis=1)
            rot=[quat(-.036*cos(u)-a,-.021*sin(u-.8)) for u in phase]
            track(v,'translation',clock,pos);track(v,'rotation',clock,rot)
            nb+=1
        if key=='rotor':track(v,'rotation',clock,[[0,0,sin(math.pi*u*.05),cos(math.pi*u*.05)] for u in t])
        if k=='people':
            ph=tv*math.tau/5+npeople*4.71
            track(v,'rotation',tc,[quat(-a+.092*cos(u),.024*sin(u-.7)) for u in ph])
            npeople+=1
    camera_node=push(nodes,dict(name='沿河行舟',camera=0))
    root['children'].append(camera_node)
    t,clock=grid(.125)
    loc,rot=zip(*(camera(j) for j in t))
    track(camera_node,'translation',clock,loc);track(camera_node,'rotation',clock,rot)
    def material(name,r=.9,col=[1,1,1,1],**prop):
        return dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=0,roughnessFactor=r),**prop)
    materials=[material('青绿泥金'),material('黄河',.31,[.57,.305,.103,1]),material('漆木、布衫与枝叶'),material('纸窗',emissiveFactor=[.091,.042,.008]),material('灯笼',emissiveFactor=[.52,.087,.016])]
    notice='Adapted from Mapzen Terrain Tiles (SRTM and contributors), HydroRIVERS v1.0 (HydroSHEDS, Lehner & Grill 2013), EC JRC/Google Global Surface Water v1.4 (Pekel et al. 2016) and Natural Earth. See CREDITS.md.'
    doc=dict(asset=dict(version='2.0',generator='Huanghe | Along the Yellow River',copyright=notice),scene=0,scenes=[dict(name='黄河万里图',nodes=[0])],nodes=nodes,animations=[anim],meshes=primitives,accessors=attrs,materials=materials,bufferViews=vias,buffers=[dict(byteLength=len(array))],cameras=[dict(type='perspective',perspective=dict(yfov=2*math.atan(.5/1.56),znear=.14,zfar=12200,aspectRatio=16/7))])
    js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with out.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(array)))
        f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js)
        f.write(struct.pack('<I4s',len(array),b'BIN\0'));f.write(array)
    print('nodes',len(nodes),'bytes',out.stat().st_size,'camera',len(loc))
if __name__=='__main__':main()
