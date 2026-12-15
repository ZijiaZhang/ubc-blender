"""Encode the four rendered camera takes without frame interpolation."""
from pathlib import Path
from shutil import which
import subprocess, json, hashlib,struct
from ast import parse,Assign,literal_eval
root=Path(__file__).resolve().parents[1]
frames=root/'Build/MallFilm'
out=root/'Documentation/Previews/v007'
out.mkdir(exist_ok=True,parents=True)
dest=out/'Main_Mall.mp4'
shots=next(literal_eval(a.value) for a in parse((root/'Scripts/Mall_Film.py').read_text('utf8')).body if isinstance(a,Assign) and getattr(a.targets[0],'id','')=='SHOTS')
args=[which('ffmpeg'),'-nostdin','-hide_banner','-loglevel','error','-y']
seen=set()
for name,count,lens,a,b in shots:
    d=frames/name
    assert len(list(d.glob('f_*.png')))==count,name
    for k in range(1,count+1):
        data=(d/('f_%04d.png'%k)).read_bytes()
        assert data[-8:-4]==b'IEND' and struct.unpack('>II',data[16:24])==(1280,720)
        seen.add(hashlib.sha256(data).hexdigest())
    args+=['-framerate','24','-start_number','1','-i',str(d/'f_%04d.png')]
total=sum(s[1] for s in shots)
assert total==len(seen)==408
graph=''.join('[%d:v]'%i for i in range(len(shots)))+'concat=n=4:v=1:a=0,fade=in:s=0:n=6,fade=out:s=396:n=11,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[film]'
args+=['-filter_complex',graph,'-map','[film]','-an','-c:v','libx264','-preset','slow','-threads','8','-crf','15','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart','-metadata','title=UBC Vancouver | Main Mall and Library Garden',str(dest)]
subprocess.run(args,check=True)
probe=subprocess.check_output([which('ffprobe'),'-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,avg_frame_rate,codec_name,nb_read_frames,duration,pix_fmt','-of','json',str(dest)])
stream=json.loads(probe)['streams'][0]
assert int(stream['nb_read_frames'])==408 and float(stream['duration'])==17 and stream['avg_frame_rate']=='24/1'
subprocess.run([which('ffmpeg'),'-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
result=dict(file=dest.name,from_blender='v006',shots=shots,video=stream,bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),distinct_source_pngs=len(seen))
(out/'Movie.json').write_text(json.dumps(result,indent=2))
print(stream,dest.stat().st_size)
