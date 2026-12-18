"""A film along one continuous miniature river, from the Yellow River headwaters to the sea."""
from views import *
from math import sin,cos,pi
import math
out=Path('media')
out.mkdir(exist_ok=True)
P=Path(os.getenv('P','.'))
# Target XYZ, distance, azimuth, depression, time, day/dusk/night, celestial bearing and elevation, lens.
B={
'Source':[-2793, 10, 465, 148, 1.11, 0.38, 5.3, 0.083, 0.937, 0.071, 1.42],
'Lake':[-2410, 6, 464, 138, 1.97, 0.232, 5.3, 0.083, 1.797, 0.071, 1.42],
'Bend':[-1267, 8, 908, 136, 2.51, 0.365, 5.3, 0.083, 2.337, 0.071, 1.42],
'Lanzhou':[-938, 6.42, 124, 48, 0.42, 0.268, 5.3, 0.083, 0.247, 0.071, 1.42],
'Wheel':[-937.6, 4.61, 122.7, 21.7, 0.39, 0.219, 5.3, 0.083, 0.217, 0.071, 1.42],
'Raft':[-937.8, 1.31, 127.4, 9.9, 0.51, 0.196, 5.3, 0.083, 0.337, 0.071, 1.42],
'Sand':[-654, 5, -280, 63, 1.99, 0.242, 5.3, 0.083, 1.817, 0.071, 1.42],
'Gorge':[723, 4.29, -341, 35, -1.51, 0.267, 5.3, 0.083, -1.683, 0.071, 1.42],
'Home':[740, 6.45, -340, 15, -1.39, 0.235, 5.3, 0.083, -1.563, 0.071, 1.42],
'Hills':[716, 4, -330, 43, -0.24, 0.29, 5.3, 0.083, -0.413, 0.071, 1.42],
'Hukou':[643, 1.1, 104, 13.7, 0.11, 0.224, 5.3, 0.083, -0.063, 0.071, 1.42],
'Fall':[643, 1.3, 104, 23, 0.21, 0.445, 5.3, 0.083, 0.037, 0.071, 1.42],
'Longmen':[675, 4.8, 273, 49, 0.335, 0.302, 5.3, 0.083, 0.162, 0.071, 1.42],
'Tower':[609, 5.34, 478, 41, -1.64, 0.219, 5.3, 0.083, -1.813, 0.071, 1.42],
'Pasture':[600, 1.6, 473, 11, -2.18, 0.201, 5.3, 0.083, -2.353, 0.071, 1.42],
'Port':[1584, 6.34, 477, 47, 2.86, 0.237, 5.3, 0.083, 2.687, 0.071, 1.42],
'Iron':[1595, 6, 488, 58, 3.85, 0.255, 5.3, 0.083, 3.677, 0.071, 1.42],
'Ferry':[1578, 3.24, 470, 27, 3.62, 0.218, 5.3, 0.083, 3.447, 0.071, 1.42],
'Market':[1587, 1.69, 484, 14, 2.75, 0.184, 5.3, 0.083, 2.577, 0.071, 1.42],
'Dusk':[600, 4.6, 482, 43, -0.98, 0.155, 5.3, 0.395, -1.153, 0.108, 1.42],
'Lights':[1568, 6.4, 475, 42, 3.375, 0.134, 5.3, 0.837, 3.202, 0.108, 1.42],
'Moon':[2714, 3.07, -373, 78, 1.48, 0.121, 5.3, 0.881, 1.307, 0.108, 1.42],
'East':[2992, 2.7, 641, 80, -1.26, 0.123, 5.3, 0.236, -1.433, 0.108, 1.42],
'Old':[2694, 3.1, 860, 38, 0.35, 0.189, 5.3, 0.083, 0.177, 0.071, 1.42],
'First':[-937.7, 6.1, 122.5, 32, 0.52, 0.212, 5.3, 0.083, 0.347, 0.071, 1.42],
}
shots=[
 ('Lake',2,.093,.107,-.035,5.3),
 ('Bend',3,.116,.128,-.041,7),
 ('Lanzhou',2,.077,.145,-.025,1.8),
 ('Wheel',2,.129,.044,-.021,.35),
 ('Raft',2,-.102,-.075,.005,-.61),
 ('Gorge',3,.141,.108,-.021,2.45),
 ('Home',3,-.144,.074,-.019,-1.32),
 ('Fall',2,.073,.162,-.074,.18),
 ('Hukou',3,.114,-.163,.059,.36),
 ('Tower',3,.148,.098,-.039,1.89),
 ('Port',3,-.164,-.081,.034,-2.27),
 ('Dusk',3,-.107,.075,-.014,-1.38),
 ('Lights',3,.103,-.059,.004,1.21),
 ('Moon',2,.064,-.143,.013,3.58)]
def lens(name,t,angle,zoom,tilt,travel,u,seconds):
 p=B[name].copy()
 k=u*2-1;k=(1.16-.16*k*k)*k
 p[0]+=cos(p[4])*k*travel;p[2]-=sin(p[4])*k*travel
 p[4]+=angle*k;p[3]*=1-zoom*k;p[5]+=tilt*k;p[6]=seconds+5
 if name=='Dusk':p[7]=.23+.24*u
 if name=='Lights':p[7]=.59+.298*u
 return p
def sheet():
    d=open_city(768,336)
    sheet=Image.new('RGB',(3*416,184*len(shots)))
    t=0
    for y,sh in enumerate(shots):
        for x,u in enumerate([0,.5,1]):
            im=Image.fromarray(d(lens(*sh,u,t+u*sh[1])))
            sheet.paste(im.resize((414,181),Image.Resampling.LANCZOS),(416*x,184*y))
        t+=sh[1]
    sheet.save(P/'checks/cine.jpg',quality=94)
def gallery():
    d=open_city(2992,1309)
    for name in B:
        view=Image.fromarray(d(B[name]))
        view.resize((2560,1120),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=94,subsampling=0)
        print(name,flush=True)
def movie():
    w,h=1792,784
    d=open_city(w,h)
    cfg=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','demo/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','2','-maxrate','11800k','-bufsize','15000k','-af','volume=-1dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=黄河万里图 · 九曲行','Huanghe.mp4']
    enc=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    start=time.time();j=0
    for sh in shots:
        n=sh[1]*24
        for k in range(n):
            cam=lens(*sh,(k+.5)/n,j/24)
            if j%48==0:print(j,round(time.time()-start,2),sh[0],flush=True)
            img=d(cam,lens(*sh,(k+1)/n,(j+.5)/24))
            enc.stdin.write(img.tobytes());j+=1
    enc.stdin.close()
    assert enc.wait()==0 and j==864
    print('film',time.time()-start,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
