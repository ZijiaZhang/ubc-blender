"""Offline recalculation of the closed, hipped housing roof profiles.

Uses the same phase-one perimeter records as the existing exterior modules.
Needs numpy, Shapely 2.1+, py_straight_skeleton 0.1.0 and mapbox_earcut.
"""
from collections import Counter
from pathlib import Path
import json
import mapbox_earcut
import numpy as np
from py_straight_skeleton import compute_skeleton
import shapely as sh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CODES = ('APR1', 'APR3', 'APR5', 'APR6', 'CLEM')
# Existing Garden frame in the v071 assembly. The support rings are the
# same wall coordinates that were used in ThunderbirdHomes_{Tennis,Melfa,Logan}.
ROT = np.array([[.882947564125061, -.4694715738296509],
                [.4694715738296509, .882947564125061]])
ORIGIN = np.array([10.440092086791992,55.54872131347656])


def rings(record):
    pts = np.array(record['vertices'])
    edges = {a:b for a,b,c in record['faces'] if pts[a,2] == pts[b,2] < pts[c,2]}
    while edges:
        j = next(iter(edges))
        loop=[]
        while j in edges:
            loop.append(j)
            j=edges.pop(j)
        yield sh.Polygon((pts[loop,:2]-ORIGIN) @ ROT)


def triangulate(indices, xy):
    ii=list(indices)
    if ii[0]==ii[-1]:
        ii.pop()
    coords=xy[ii]
    turns=np.array([len(ii)],np.uint32)
    tri=mapbox_earcut.triangulate_float64(coords,turns).reshape(-1,3)
    if len(tri)!=len(ii)-2:
        raise ValueError('Bad face')
    result=np.array(ii)[tri]
    return result.tolist()


def profile(p):
    p=sh.orient_polygons(p)
    if not p.is_valid or len(p.interiors):
        raise ValueError('Check perimeter')
    rim=np.asarray(p.exterior.coords[:-1])
    centre=rim.mean(axis=0)
    sk=compute_skeleton((rim-centre).tolist(),[])
    pts=np.array([(s.position.x,s.position.y,s.time) for s in sk.nodes])
    pts[:,:2]+=centre
    pts[:,2]/=pts[:,2].max()
    m=len(rim)
    assert np.allclose(rim,pts[:m,:2])
    pts=np.round(pts,5)
    xy=pts[:,:2]
    top=[t for face in sk.get_faces() for t in triangulate(face,xy)]
    under=[t[::-1] for t in triangulate(range(m),xy)]
    surf=sh.polygons(xy[np.asarray(top)])
    if (np.min(sh.area(surf))<.000003 or
            abs(np.sum(sh.area(surf))-p.area)>.02 or
            abs(sh.union_all(surf).area-p.area)>.02):
        raise ValueError(('Coverage check',float(np.min(sh.area(surf))),float(np.sum(sh.area(surf))-p.area),sh.union_all(surf).area-p.area))
    check=Counter((i,j) for tri in top+under for i,j in zip(tri,tri[1:]+tri[:1]))
    if any(n!=1 or check[j,i]!=1 for (i,j),n in check.items()):
        raise ValueError('Winding or shared edge')
    return dict(rim=m,verts=pts.tolist(),top=top,under=under)


def build():
    src=ROOT/'Build/Phase1/buildings.json'
    homes={r['code']:list(rings(r)) for r in json.loads(src.read_text(encoding='utf8'))
           if r['code'] in CODES}
    supports={(k,i):g for k in homes for i,g in enumerate(homes[k])}
    plans={k:[] for k in CODES}
    finished={}
    for key,g in supports.items():
        code,i=key
        clearance=1.00 if code=='CLEM' else .62
        near=[finished.get(k,b) for k,b in supports.items() if k!=key and b.distance(g)<4]
        # Minor bays share the main eave. A cap never extends across a
        # touching wing's wall. Reserve half a centimetre at party lines.
        forbidden=sh.union_all(near).buffer(.005,join_style='mitre')
        if not g.is_valid:raise ValueError(key)
        for tol in (.12,.085,.155,.05,.22,.035,.25,.015):
            try:
                hood=g.buffer(clearance+.59+tol,join_style='mitre',mitre_limit=1.65)
                hood=hood.buffer(-.59-tol,join_style='mitre').simplify(tol)
                candidate=hood.difference(forbidden)
                zone=max(sh.get_parts(candidate),key=lambda t:t.area)
                zone=sh.set_precision(zone,.001).simplify(.006)
                if not forbidden.is_empty and zone.intersection(forbidden).area>.012:
                    continue
                if (g-zone).area>.35:continue
                data=profile(zone)
            except Exception as exc:
                print('retry',key,tol,str(exc)[:100])
                continue
            break
        else:raise ValueError(key)
        finished[key]=zone
        plans[code].append(data)
        print(code,i,'wall',round(g.area,1),'new',round(zone.area,1),'loss',round((g-zone).area,3),
              'verts',len(data['verts']),'peak time',round(sh.maximum_inscribed_circle(zone,tolerance=.01).length,2))
    for i,a in enumerate(finished.values()):
        for b in list(finished.values())[i+1:]:
            assert a.intersection(b).area<.001
    out=HERE/'HousingPlans.json'
    out.write_text(json.dumps(plans,separators=(',',':'))+'\n',encoding='utf8')


if __name__=='__main__':
    build()
