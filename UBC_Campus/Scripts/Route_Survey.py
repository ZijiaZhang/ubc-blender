"""Map observed Street View coordinates independently of composition adjustments."""
from IKB_Survey import garden, direction, geo, np, BASE, urlencode
from Facade_Routes import read
import math, shapely as shp
NAMES={'B01':'Buchanan B · 门前','B02':'Memorial · 路口','B03':'Buchanan · 西通道',
       'H01':'Hennings · 北门','H02':'Agricultural · 路灯','H03':'Hennings · 侧门',
       'L01':'Wyman · 看台','L02':'Main Mall · 林荫道','L03':'Lasserre · 岔口'}
def project(r):
    r=r.copy()
    lat,lon,b=map(float,[r['latitude'],r['longitude'],r['heading']])
    xy=geo.project(np.array([[lon,lat]]))[0]
    x,y=garden(xy)
    assert np.linalg.norm(geo.plaza(x,y)-xy)<1e-8
    assert np.max(np.abs(np.asarray(geo.wgs84(*xy))-[lon,lat]))<1e-8
    u,v=xy
    url='https://www.google.com/maps/@?'+urlencode(dict(api=1,map_action='pano',
          viewpoint=r['latitude']+','+r['longitude'],heading=r['heading'],pitch=r['pitch'],fov=r['fov']))
    az=direction(lon,lat,b)
    a=math.radians(az-28.)
    ray=shp.LineString([xy,xy+120*np.array([math.sin(a),math.cos(a)])])
    solids=sorted((round(shp.Point(xy).distance(ray.intersection(g)),2),p['BLDG_UID']) for p,g in geo.read('buildings') if ray.intersects(g))
    closest,hit=solids[0] if solids else ('','')
    r.update(label=NAMES.get(r['id'],r['id']),garden_x=round(x,6),garden_y=round(y,6),garden_heading_deg=round(az,6),
             blender_x=round(u,6),blender_y=round(v,6),godot_x=round(u,6),godot_z=round(-v,6),
             utm_e_m=round(u+geo.ORIGIN[0],6),utm_n_m=round(v+geo.ORIGIN[1],6),
             central_ray_uid=hit,central_ray_distance_m=closest,url=url)
    return r
def run():
    rows=[project(r) for r in read('Survey_Central.csv') if r['id'] in NAMES]
    assert [r['id'] for r in rows]==list(NAMES)
    geo.table(BASE/'Route_Projection.csv',rows)
    for r in rows:print(r['id'],r['godot_x'],r['godot_z'])
if __name__=='__main__':run()
