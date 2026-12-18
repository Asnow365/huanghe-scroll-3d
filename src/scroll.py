"""Project the former southern course on one handscroll and the entire terrain north up.
The atlas keeps geographic positions. The scroll bends the orthographic projection
to follow the water. The renderer projects every vertex using the same global axis.
"""
from views import *
from math import sin,cos,pi
from scipy.ndimage import gaussian_filter1d
def axis(a):
    x,z=np.load('demo/cache/ancient.npy').T
    u=np.rint(x*cos(a)-z*sin(a)).astype('i')+4096
    v=-x*sin(a)-z*cos(a)
    mid=np.zeros(8193)
    count=np.zeros(8193)
    np.add.at(mid,u,v);np.add.at(count,u,1)
    on=np.where(count>0)[0]
    q=np.interp(np.arange(8193),on,mid[on]/count[on])
    q=gaussian_filter1d(q,40,mode='nearest').astype('f')
    print('survey',min(u)-4096,max(u)-4096,q.min(),q.max(),max(abs(q[u]-v)),np.abs(np.diff(q)).max(),flush=True)
    q.tofile('demo/cache/river-axis.bin')
def scroll(preview=False,atlas=False):
    if atlas:
        a=0.;pitch=pi/2;start=-3104
        width,height=6208,3264
        size=.25 if preview else 1.5
        d=700.;n=776 if preview else 582
        name='Atlas';y=0
    else:
        a=-.64;pitch=.603;start=620
        axis(a)
        width,height=2304,160
        size=2 if preview else 20
        d=3200.;n=768 if preview else 1920
        name='Scroll';y=7
    w=int(width*size);h=int(height*size)
    pad=max(24,round(size*5))
    draw=open_city(n+pad*2,h)
    full=Image.new('RGB',(w,h))
    for i in range(0,w,n):
        u=start+(i+n/2)/size
        cam=[u*cos(a),y,-u*sin(a),d,a,pitch,6,.067,-1.12,.17,d/height,1]
        im=Image.fromarray(draw(cam))
        full.paste(im.crop((pad,0,pad+n,h)),(i,0))
        print(i,flush=True)
    if preview:
        full.save('checks/'+name+'.jpg',quality=94)
    else:
        full.save('Huanghe-'+name+'.jpg',quality=93,subsampling=0)
        full.resize((2328,1224) if atlas else (6912,480),Image.Resampling.LANCZOS).save('media/'+name+'.jpg',quality=94)
if __name__=='__main__':scroll('preview' in sys.argv,'atlas' in sys.argv)
