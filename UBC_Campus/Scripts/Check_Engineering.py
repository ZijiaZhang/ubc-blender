"""Verify the independent Blender exports, Godot captures, terrain and movie."""
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'Documentation/Previews/v014'
STREAM = ROOT / 'Exports/Central/v014'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def png(path):
    with path.open('rb') as f:
        assert f.read(8) == b'\x89PNG\r\n\x1a\n'
        f.seek(16)
        return struct.unpack('>II', f.read(8))


def turf():
    path = ROOT / 'Godot/World/Street/SouthTurf.bin'
    with path.open('rb') as f:
        magic, cell, count, stride = struct.unpack('<4sIII', f.read(16))
        assert (magic, cell, stride) == (b'UBG5', 8, 48)
        keys = set()
        offset = 16 + 20 * count
        for _ in range(count):
            x, z, start, n, lo, hi = struct.unpack('<hhIIff', f.read(20))
            assert (x, z) not in keys and -32 <= x < 64 and 0 <= z < 96
            assert x >= 32 or z >= 32
            keys.add((x, z))
            assert n > 0 and start == offset and lo <= hi
            offset += n * stride
        assert offset == path.stat().st_size
        return count, (offset - 16 - 20*count)//stride


def check():
    before = read(OUT/'GodotBefore/Capture.json')
    after = read(OUT/'GodotAfter/Capture.json')
    assert before == after and len(after) == 8
    stations = {}
    for name in read(STREAM/'Modules.json'):
        folder = STREAM / name
        model = read(folder/(name+'.json'))
        report = read(folder/'Validation.json')
        assert not report['errors'] and report['totals']['triangles'] == model['triangles']
        with (folder/(name+'.bin')).open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == model['sha256'] == report['sha256']
        stations.update(model['cameras'])
    assert stations.keys() == after.keys()
    for key, (eye, axis, lens) in stations.items():
        info = after[key]
        assert math.dist(info['pose']['origin_m'], eye) < .001
        assert math.dist(info['pose']['z'], [-v for v in axis]) < .0001
        assert abs(math.degrees(2*math.atan(18/lens))-info['fov_deg']) < .001
        file = key+'.png'
        assert png(OUT/file) == (1560, 886)
        a, b = OUT/'GodotBefore'/file, OUT/'GodotAfter'/file
        assert png(a) == png(b) == (1920, 1090)
        assert a.read_bytes() != b.read_bytes()
    walks = read(OUT/'Walks.json')
    old = read(OUT/'Walks_v013_recheck.json')
    assert not walks['errors'] and not old['errors']
    assert len(old['cameras']) == 12 and len(walks['walks']) == 22
    assert all(row['air_ticks'] == 0 and row['grounded'] for row in walks['walks'].values())
    assert len(walks['crossings']) == 4 and walks['seam_metadata']['joins'] == 11
    film = read(OUT/'Film.json')
    assert film['complete'] and {s['view'] for s in film['shots']} == set(stations)
    media = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
        '-show_entries', 'stream=width,height,avg_frame_rate,nb_read_frames',
        '-of', 'json', str(OUT/'SouthMall.mp4')]))['streams'][0]
    assert int(media['nb_read_frames']) == film['frames'] == 800
    assert media['avg_frame_rate'] == '30/1' and (media['width'], media['height']) == (1920,1080)
    print('v014 OK', len(stations), 'aligned stations,', round(walks['walked_m'], 3),
          'm walked, turf cells and clumps', turf(), 'frames', film['frames'])


if __name__ == '__main__':
    check()
