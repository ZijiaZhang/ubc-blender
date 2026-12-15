"""Encode the six-shot inspection from Godot, verify complete H.264 decode."""
import json, subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
raw=root/'Build/RouteFilm'
folder=root/'Documentation/Previews/v011'
dest=folder/'Routes.mp4'
temp=raw/'encode.mp4'
assert all((raw/f'{i:04}.jpg').is_file() for i in range(720))
sp.run(['ffmpeg','-loglevel','error','-nostdin','-y','-framerate','30','-i',str(raw/'%04d.jpg'),
        '-frames:v','720','-vf','scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fade=in:0:12,fade=out:705:15',
        '-c:v','libx264','-crf','16','-preset','fast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-movflags','+faststart','-an',str(temp)],check=True)
sp.run(['ffmpeg','-loglevel','error','-xerror','-i',str(temp),'-f','null','-'],check=True)
detail=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration','-of','json',str(temp)]))
item=detail['streams'][0]
assert item['nb_frames']=='720' and float(item['duration'])==24. and item['width']==1920 and item['height']==1080
print(detail)
temp.replace(dest)
(folder/'Film.json').write_text(json.dumps(detail,indent=2))
sp.run(['ffmpeg','-loglevel','error','-y','-i',str(dest),'-vf',"select='eq(mod(n,60),29)',scale=264:148,tile=4x3",'-frames:v','1',str(raw/'frames.jpg')],check=True)