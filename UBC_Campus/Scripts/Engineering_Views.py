"""Project v014 Blender camera rays to WGS84, without snapping the model."""
import csv
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from pyproj import Geod, Transformer

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'Documentation/Previews/v014'
SRC = ROOT / 'Exports/Central/v014'


def project(source=SRC):
    to_geo = Transformer.from_crs(32610, 4326, always_xy=True)
    back = Transformer.from_crs(4326, 32610, always_xy=True)
    earth = Geod(ellps='WGS84')
    for key in json.loads((source/'Modules.json').read_text()):
        data = json.loads((source/key/(key+'.json')).read_text(encoding='utf8'))
        for view, ((x, h, z), (dx, up, dz), lens) in data['cameras'].items():
            e, n = 481536+x, 5457152-z
            lon, lat = to_geo.transform(e, n)
            ahead = to_geo.transform(e+dx*30, n-dz*30)
            bearing = earth.inv(lon, lat, *ahead)[0] % 360
            pitch = math.degrees(math.atan2(up, math.hypot(dx, dz)))
            fov = 2 * math.degrees(math.atan(18/lens))
            assert math.dist(back.transform(round(lon, 8), round(lat, 8)), (e, n)) < .001
            if view == 'KaiserPath':
                assert math.dist((lon, lat), (-123.2508451, 49.2621886)) < .000002
                assert abs(bearing-72.9) < .05
            query = dict(api=1, map_action='pano', viewpoint=f'{lat:.8f},{lon:.8f}',
                         heading=f'{bearing:.3f}', pitch=f'{pitch:.3f}', fov=f'{fov:.3f}')
            yield [view, key, round(x,4), round(h,4), round(z,4), round(e,4), round(n,4),
                   round(lat,8), round(lon,8), round(bearing,3), round(pitch,3), round(fov,3),
                   'F04' if view == 'KaiserPath' else 'model camera',
                   'https://www.google.com/maps/@?' + urlencode(query)]


if __name__ == '__main__':
    rows = list(project())
    assert len(rows) == len({r[0] for r in rows}) == 8
    with (SHOTS/'Sightlines.csv').open('w', encoding='utf8', newline='') as f:
        out = csv.writer(f)
        out.writerow('view module godot_x godot_y godot_z easting northing lat lon true_heading_deg pitch_deg hfov_deg origin nearest_pano_search'.split())
        out.writerows(rows)
