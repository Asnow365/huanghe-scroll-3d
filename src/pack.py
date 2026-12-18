import json,base64,ctypes as c,os,struct,gzip,io
from pathlib import Path
from model import trip
import numpy as np
from PIL import Image
def shade():
    img=np.empty((4096,4096),'u2')
    lib=c.CDLL(os.getenv('SHADE_LIB','./paint.so'))
    lib.startCity(24,24)
    lib.storeShade.argtypes=[c.c_void_p]
    lib.storeShade(img.ctypes.data)
    np.save('demo/shade.npy',img)
if __name__=="__main__" and not Path('demo/shade.npy').exists():shade()
def b64(a):return base64.b64encode(a).decode()
def ancient():
    # Follow the painted route upstream. Slow down to enter the old towns.
    from scipy.ndimage import gaussian_filter1d
    from scipy.interpolate import PchipInterpolator
    route=np.load('demo/cache/ancient.npy')[::-1]
    K=np.array([
      (0,0,8,126,-1.14,.291),(7.47,81,3.4,80,-1.26,.143),(13,121,11,135,-.48,.401),
      (28,305,10,141,.19,.372),(37,430,9,114,.33,.353),
      (42.4,460,4,45,.35,.22),(49,514,9,132,1.12,.39),(62.49,677,9,118,1.51,.365),
      (90.32,980,8,105,1.83,.349),(116,1259,10,126,1.61,.4),
      (148.76,1614,9,144,1.93,.405),(157,1708,8,103,2.72,.342),
      (161.01,1747,6,47,3.11,.228),(164,1751,6.1,46,3.44,.21),(170,1832,8,133,2.54,.4),
      (206,2221,12,136,1.73,.349),(245.07,2659,10,119,1.15,.346),
      (269.22,2921,8,153,.71,.421),(276.96,3005,7,79,-.11,.292),
      (284,3078,12,133,.12,.39),(295,3212,10,114,.12,.41),(300,3255,5,57,.38,.305)])
    coords=gaussian_filter1d(route,12,axis=0,mode='nearest')
    index,y,d,a,b=PchipInterpolator(K[:,0],K[:,1:])(np.arange(0,300.01,.25)).T
    x,z=PchipInterpolator(np.arange(len(route)),coords)(index).T
    return np.stack([x,y,z,d,a,b],-1)
def pack():
    tpl=Path('src/tour.html').read_text()
    raw=Path('Huanghe.glb').read_bytes()
    doc=json.loads(raw[20:20+struct.unpack('<I',raw[12:16])[0]])
    sh=np.load('demo/shade.npy')
    # Quantize shadows for this display-only layer. PNG is independent of terrain geometry.
    rgb=np.zeros((4096,4096,3),'u1')
    rgb[:,:,0]=sh>>8;rgb[:,:,1]=sh&248
    png=io.BytesIO();Image.fromarray(rgb).save(png,format='PNG',compress_level=3)
    p=Path('media/First.jpg')
    img=Image.open(p);img.thumbnail((1500,800));poster=io.BytesIO();img.save(poster,format='JPEG',quality=90)
    data=dict(OLD=json.dumps(np.round(ancient(),5).tolist(),separators=(",",":")),POSTER=b64(poster.getvalue()),CREDITS=doc['asset']['copyright'],TRIP=json.dumps(np.round(trip(np.arange(0,300.01,.25)),5).tolist(),separators=(',',':')),SHADE=b64(png.getvalue()),MODEL=b64(gzip.compress(raw,4,mtime=0)))
    for k,v in data.items():
        assert '@'+k+'@' in tpl
        tpl=tpl.replace('@'+k+'@',v)
    Path('Huanghe.html').write_text(tpl)
    print('standalone viewer',len(tpl))
if __name__=='__main__' and os.getenv('SKIP_PACK')!='1':pack()
