"""Resolve court polygons and the surrounding aprons against the preserved campus TIN.

Run from the project virtual environment before Campus_Courts.build in Blender.
Source polygon names describe historical use. Current play features are interpreted
separately from the outlines, notably on the former tennis surface at Vanier.
"""
from Geo import ROOT, read, owner, save
from functools import lru_cache
import numpy as np
import shapely as shp


@lru_cache(None)
def mesh(code):
    with np.load(ROOT/'Build'/'Campus'/(code+'.npz')) as d:
        return d['xyz'][d['tri'][d['mat']==16]].astype('d')


def main():
    records=[]
    for p,g in read('landscape_hard'):
        if p.get('LS_CLASS')!='Court' or not any(k in p['NAME'] for k in ('Basketball','Tennis')):
            continue
        assert g.geom_type=='Polygon' and g.is_valid
        i=p['OBJECTID']
        kind='apron' if len(g.interiors) else 'tennis' if 'Tennis' in p['NAME'] else 'basketball'
        sector=owner(*g.centroid.coords[0])
        rectangle=shp.get_coordinates(g.minimum_rotated_rectangle)[:4]
        centre=rectangle.mean(0)
        # The court axes are derived independently for each surveyed polygon.
        edges=np.roll(rectangle,-1,axis=0)-rectangle
        lengths=np.linalg.norm(edges,axis=1)
        north=edges[lengths.argmax()]/lengths.max()
        if north[1]<0:north=-north
        east=np.array([north[1],-north[0]])
        base=np.array([east,north])
        tris=mesh(sector)
        inside=shp.contains_xy(g,*tris[:,:,:2].mean(axis=1).T)
        corners=tris[inside]
        cover=shp.coverage_union_all(shp.polygons(corners[:,:,:2]))
        # These are pre-cut class 16 faces. Keep each triangle whole, even at
        # sub-mm rounding differences between the GIS and the float32 TIN.
        error=cover.symmetric_difference(g).area
        assert error<.13,(i,error)
        idx,rev=np.unique(corners.reshape(-1,3),return_inverse=True,axis=0)
        idx[:,:2]=(idx[:,:2]-centre)@base.T
        ring=(shp.get_coordinates(g.exterior)[:-1]-centre)@base.T
        central=bool(np.max(abs(rectangle))<256.)
        rec=dict(id=i,site=p['NAME'],sector=sector,kind=kind,central=central,
                 centre=centre.tolist(),xy=base.tolist(),bounds=ring.tolist(),
                 size=[float(lengths.min()),float(lengths.max())],area=round(g.area,4),
                 difference=round(error,5),vertices=idx.round(6).tolist(),
                 triangles=rev.reshape(-1,3).tolist())
        records.append(rec)
    records.sort(key=lambda r:r['id'])
    assert len(records)==12 and [r['id'] for r in records if r['central']]==[850]
    path=ROOT/'Build'/'CourtSurvey.json'
    save(path,records)
    print(path,len(records),sum(r['area'] for r in records),max(r['difference'] for r in records))


if __name__=='__main__':main()
