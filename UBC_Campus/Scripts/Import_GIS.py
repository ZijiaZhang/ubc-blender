"""Phase 1 rebuild or verify the local Point Grey GIS cache. See Documentation/Progress.md."""
import argparse
from collections import defaultdict
from Geo import *

def audit(d):
    boundary=read('legal_boundary')[0][1]
    coords=s.get_coordinates(boundary.segmentize(6))
    save(BUILD/'boundary.json',np.column_stack([coords,d.sample(coords)+.45]).round(4).tolist())
    records=json.loads((BUILD/'buildings.json').read_text(encoding='utf8'))
    points={b['code']:np.array([b['attributes']['x_m'],b['attributes']['y_m']]) for b in records}
    checks={}
    for i,j in [('CLCK','KLIB'),('CLCK','IBLC'),('KLIB','IBLC')]:
        v=points[j]-points[i]
        checks[i+' to '+j]=dict(distance_m=round(float(np.linalg.norm(v)),3),grid_bearing_deg=round(float(np.degrees(np.arctan2(*v))%360),3))
    assert abs(checks['KLIB to IBLC']['distance_m']-202.95)<.02
    assert EXTENT.covers(boundary)
    assert abs(boundary.area-4017184)<5
    samples=project(np.asarray([wgs84(*q) for q in points.values()]))
    err=float(np.linalg.norm(samples-np.array(list(points.values())),axis=1).max())
    assert err<.001
    # Audit every oriented triangle and compare seam vertices in all three coordinates.
    sides={};joins=0;mins=[];maxs=[];area=0;total=0
    for key,x,y in tiles():
        with np.load(BUILD/(key+'.npz')) as data:
            v=data['xyz'];t=data['tri']
        assert np.isfinite(v).all()
        a,b,c=v[t,:2].astype(float).transpose(1,0,2)
        cross=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
        assert (cross>0).all() and abs(cross.sum()/2-TILE**2)<.01,key
        area+=cross.sum()/2;total+=len(t)
        mins.append(float(v[:,2].min()));maxs.append(float(v[:,2].max()))
        for axis,origin in enumerate((x,y)):
            for dist in (0,TILE):
                edge=(x+dist*(1-axis),y+dist*axis,axis)
                pts=set(map(tuple,v[v[:,axis]==origin+dist]))
                if edge in sides:
                    assert sides[edge]==pts,(key,edge)
                    joins+=1
                sides[edge]=pts
    assert joins==2*len(IX)*len(IY)-len(IX)-len(IY)
    summary=dict(epsg=32610,origin_easting_m=ORIGIN[0],origin_northing_m=ORIGIN[1],
        vertical='CGVD2013',origin_lon_lat=wgs84(0,0),bounds=EXTENT.bounds,
        campus_area_m2=boundary.area,terrain_area_m2=area,sector_m=TILE,seam_pairs_checked=joins,
        terrain_z=[min(mins),max(maxs)],terrain_triangles=total,projection_round_trip_m=err,landmarks=checks)
    save(DOC/'Georeference.json',summary)
    print(json.dumps(summary,indent=1))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check-only',action='store_true')
    opt=p.parse_args()
    d=Heights()
    if not opt.check_only:
        import Generate_Buildings,Generate_Roads,Scatter_Vegetation
        save(BUILD/'palette.json',json.loads(Path(__file__).with_name('palette.json').read_text()))
        Generate_Roads.generate(d)
        Generate_Buildings.generate(d)
        Scatter_Vegetation.generate(d)
    audit(d)
