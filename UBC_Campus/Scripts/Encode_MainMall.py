"""Encode the v012 Main Mall tour after MainMallFilm.gd completes.

Use the local ffmpeg and ffprobe. Only replace the preview after a full
decode and checks of the stream parameters and all six shot ranges.
"""
import json
import subprocess as sp
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'Build/MainMallFilm'
DEST = ROOT / 'Documentation/Previews/v012'
SHOTS = ['ArtsFront', 'ArtsPath', 'ChemFront', 'ChemPath', 'BizFront', 'BizPath']


def validate_capture():
    info = json.loads((RAW / 'Capture.json').read_text(encoding='utf-8'))
    if not info.get('complete'):
        raise RuntimeError('MainMallFilm.gd did not complete')
    shots = info['shots']
    if ([shot['view'] for shot in shots] != SHOTS
            or [shot['first'] for shot in shots] != list(range(0, 600, 100))
            or any(shot['frames'] != 100 for shot in shots)
            or (info['frames'], info['fps']) != (600, 30)
            or (info['width'], info['height']) not in [(1920, 1080), (1280, 720)]):
        raise ValueError('Camera order, frame count, rate or dimensions changed')
    for index in range(info['frames']):
        frame = RAW / f'{index:04d}.jpg'
        if not frame.is_file() or not frame.stat().st_size:
            raise FileNotFoundError(frame)
    return info


def ffmpeg(*args):
    sp.run(['ffmpeg', '-loglevel', 'error', '-xerror', '-nostdin', '-y', *args], check=True)


def main():
    info = validate_capture()
    count, fps = info['frames'], info['fps']
    temp = RAW / 'MainMall.encoding.mp4'
    filters = ('scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,'
               f'format=yuv420p,fade=in:0:10,fade=out:{count-16}:15')
    ffmpeg('-framerate', str(fps), '-start_number', '0', '-i', RAW / '%04d.jpg',
           '-frames:v', str(count), '-vf', filters, '-c:v', 'libx264', '-crf', '16',
           '-preset', 'fast', '-colorspace', 'bt709', '-color_primaries', 'bt709',
           '-color_trc', 'bt709', '-force_key_frames', 'expr:gte(n,n_forced*100)',
           '-movflags', '+faststart', '-an', temp)
    ffmpeg('-i', temp, '-f', 'null', '-')
    report = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_name,width,height,r_frame_rate,nb_frames,duration,pix_fmt',
        '-of', 'json', temp]))
    video, = report['streams']
    if (video['codec_name'] != 'h264' or video['pix_fmt'] != 'yuv420p'
            or Fraction(video['r_frame_rate']) != fps or int(video['nb_frames']) != count
            or abs(float(video['duration']) - count / fps) > .001
            or (video['width'], video['height']) != (info['width'], info['height'])):
        raise ValueError(report)
    report.update(shots=info['shots'], lighting=info['lighting'])
    # Two samples per cut, in sequence. Review frames from the encoded output.
    ffmpeg('-i', temp, '-vf', "select='eq(mod(n,50),24)',scale=320:180,tile=4x3",
           '-frames:v', '1', '-q:v', '2', RAW / 'frames.jpg')
    meta = RAW / 'Film.json'
    meta.write_text(json.dumps(report, indent=2), encoding='utf-8')
    DEST.mkdir(exist_ok=True, parents=True)
    temp.replace(DEST / 'MainMall.mp4')
    meta.replace(DEST / 'Film.json')
    print(DEST / 'MainMall.mp4', video)


if __name__ == '__main__':
    main()
