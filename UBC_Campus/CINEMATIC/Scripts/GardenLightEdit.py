"""Finish the three Eevee passes. All pixels come from Blender's numbered PNGs."""
from pathlib import Path
import os,sys,time,json,subprocess as sp
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Cache/modules'))
import cv2,numpy as np
cv2.setNumThreads(4)
version='GardenLight_Survey' if '--survey' in sys.argv else 'GardenLight'
if '--transit' in sys.argv:version='GardenLight_Transit'
if '--main-mall' in sys.argv:version='GardenLight_MainMall'
if '--modular' in sys.argv:version='GardenLight_Modular'
Q=P/'Edit'/version
D=P/'Delivery'
src=P/'Frames'/version
tmp=Q/'Shutter'
tmp.mkdir(parents=True,exist_ok=True)
D.mkdir(parents=True,exist_ok=True)
main=D/(version+'.mp4')
small=D/(version+'_Small.mp4')
W,H=1152,648
Y,X=np.mgrid[0:H,0:W].astype('f')
ff=['ffmpeg','-v','error','-y']
enc=['-pix_fmt','yuv420p','-c:v','libx264','-threads','8','-preset','medium']
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def picture(n):
    path=src/f'{n:04d}.png'
    end=time.time()+720
    while time.time()<end:
        if path.exists() and path.stat().st_size>0:
            with path.open('rb') as f:
                f.seek(-8,2)
                if f.read(4)==b'IEND':
                    im=cv2.imread(str(path))
                    if im is not None and im.shape==(H,W,3):return im
        time.sleep(.6)
    raise RuntimeError(path)
def luminance(im):
    return cv2.cvtColor(cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
def shutter(im,vec):
    # Integrate a short exposure along local screen motion, never across cuts.
    v=cv2.GaussianBlur(vec,(9,9),2.2)
    v*=np.minimum(1,19./np.maximum(.01,np.linalg.norm(v,axis=2)))[:,:,None]
    if np.percentile(np.abs(v),95)<.29:return im
    vx,vy=cv2.split(cv2.resize(v,(W,H)))
    acc=im.astype('uint16')
    for t in (-.63,-.42,-.21,.21,.42,.63):
        acc+=cv2.remap(im,X+vx*t,Y+vy*t,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    return ((acc+3)//7).astype('uint8')
def process():
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    for first,last in [(1,216),(217,360),(361,576)]:
        cur=picture(first);a=luminance(cur)
        for n in range(first,last+1):
            if n<last:
                nxt=picture(n+1);b=luminance(nxt)
                vec=dis.calc(a,b,None)
            path=tmp/f'{n:04d}.png'
            if not path.exists():
                res=shutter(cur,vec)
                assert cv2.imwrite(str(path),res,[cv2.IMWRITE_PNG_COMPRESSION,1])
            cur,a=nxt,b
            if n%48==0:print('shutter',n,flush=True)
def load(n):
    im=cv2.imread(str(tmp/f'{n:04d}.png'))
    assert im is not None,n
    return im
def slide(im,dx,dy):
    return cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,dy]]),(W,H),borderMode=cv2.BORDER_REFLECT_101)
def blend(a,b,w):
    return np.clip(np.sqrt((1-w)*np.square(a.astype('f'))+w*np.square(b.astype('f')))+.5,0,255).astype('uint8')
def timeline():
    for n in range(1,577):
        im=load(n)
        if 213<=n<=220:
            t=(n-212)/9
            a=slide(load(min(216,n)),-108*max(0,n-216),8*max(0,n-216))
            b=slide(load(max(217,n)),108*max(0,217-n),-8*max(0,217-n))
            w=smooth((t-.5)*1.52+.5+.46*(X/W-.5))[:,:,None]
            blur=np.sin(np.pi*t)**2
            im=cv2.GaussianBlur(blend(a,b,w),(0,0),54*blur,sigmaY=5*blur)
        elif 352<=n<=366:
            t=smooth((n-351)/16)
            im=blend(load(min(n,360)),load(max(n,361)),t)
        yield im
if '--finish' not in sys.argv:process()
print("finishing",flush=True)
with sp.Popen(ff+['-f','rawvideo','-video_size','1152x648','-pixel_format','bgr24','-framerate','24','-i','-','-i',str(P/'Audio/CornerFlight/Mix.wav'),'-map','0:v','-map','1:a','-t','24','-vf','fade=in:s=0:n=4,fade=out:s=564:n=11']+enc+['-crf','14','-c:a','aac','-b:a','224k','-movflags','+faststart',str(main)],stdin=sp.PIPE) as proc:
    for i,im in enumerate(timeline()):
        proc.stdin.write(im)
        if i%120==0:print('frame',i,flush=True)
    assert i==575
    proc.stdin.close()
    assert proc.wait()==0
cmd=ff+['-i',str(main),'-vf','scale=832:468:flags=lanczos']+enc+['-b:v','740k','-passlogfile',str(Q/'share')]
sp.run(cmd+['-pass','1','-an','-f','null',os.devnull],check=True)
sp.run(cmd+['-pass','2','-c:a','aac','-b:a','112k','-movflags','+faststart',str(small)],check=True)
for f in [main,small]:
    sp.run(ff+['-xerror','-i',str(f),'-f','null','-'],check=True)
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,codec_name,channels,duration,nb_frames,r_frame_rate','-of','json',str(f)]))['streams']
    print(f.name,f.stat().st_size,meta)
    assert int(meta[0]['nb_frames'])==576 and meta[0]['r_frame_rate']=='24/1' and abs(float(meta[1]['duration'])-24)<.022
sp.run(ff+['-i',str(main),'-vf','fps=1,scale=224:126,tile=4x6','-frames:v','1',str(Q/'BlendConform.jpg')],check=True)
