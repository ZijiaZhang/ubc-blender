"""Site plan from the UBC locations snapshot. Run in the project Python venv.
Coordinates in the same metre frame as the packed campus. No edits to GIS data.
"""
from Geo import *
from math import atan2,cos,sin
from shapely import affinity
from scipy.spatial import cKDTree
from collections import Counter

out=ROOT/'Build'/'SiteWorks'
out.mkdir(exist_ok=True)
trees=np.array([(float(row['x']),float(row['y'])) for row in csv.DictReader((DOC/'Tree_Inventory.csv').open(encoding='utf-8-sig'))])
trunks=cKDTree(trees)
buildings=s.union_all([g for p,g in read('buildings') if p['BLDG_USAGE'] not in ('Parking','Parkade')])
paths=[g for a,g in read('routes') if a['ROAD_TYPE'] not in ['Bldg_Inside','Trail'] and g.length>.5]
path_index=s.STRtree(paths)
posts=[]
for n,(a,p) in enumerate(read('bollards'),1):
    # Source order is a reproducible key only within the recorded snapshot.
    pt=np.array(p.coords[0])
    x,y=pt
    reason=''
    if a['BOL_COND2020']=='Missing':reason='missing in 2020'
    elif a['LOCATION']=='Flag Pole plaza':reason='in north assembly'
    elif p.distance(buildings)<.24:reason='building overlap'
    elif trunks.query(pt)[0]<.52:reason='tree clearance'
    elif not EXTENT.contains(p):reason='outside'
    elif any(np.linalg.norm(pt-row['xy'])<.32 for row in posts if not row['skip']):reason='duplicate'
    line=paths[path_index.nearest(p)]
    q=line.project(p)
    d=np.array(line.interpolate(min(q+.6,line.length)).coords[0])-np.array(line.interpolate(max(0.,q-.6)).coords[0])
    posts.append(dict(ref=n,xy=pt.tolist(),kind=a['BOL_TYPE'],condition=a['BOL_COND2020'],
        sector=owner(x,y),angle=atan2(d[1],d[0]),skip=reason))
save(out/'Posts.json',posts)
print('Access', Counter(o['skip'] for o in posts))

areas=[]
for a,g in read('landscape_soft'):
    garden=a['LS_CLASS']=='Community Garden'
    if not (a['LS_CLASS']=='Crop' or garden):continue
    # Orient the rows to each individual parcel, not to the UTM axes.
    box=g.minimum_rotated_rectangle
    mid=box.centroid
    c=np.array(box.exterior.coords)
    v=np.diff(c,axis=0)
    ex=v[np.argmax(np.linalg.norm(v,axis=1))]
    angle=atan2(ex[1],ex[0])
    pad=.76 if garden else .58
    outline=g.buffer(-pad,join_style='mitre').difference(buildings.buffer(1.))
    if not outline.is_empty:
        ids=trunks.query_ball_point(mid.coords[0],box.length*.28+3.)
        if ids:outline=outline.difference(s.MultiPoint(trees[ids]).buffer(1.8))
        near=path_index.query(g,predicate='intersects')
        if len(near):outline=outline.difference(s.union_all([paths[i] for i in near]).buffer(1.45))
    local=affinity.rotate(outline,-angle,origin=mid,use_radians=True)
    if local.is_empty:continue
    x0,y0,x1,y1=local.bounds
    rows=[]
    step=2.42 if garden else 1.52
    for y in np.arange(y0+((y1-y0)%step)*.5,y1+.001,step):
        cuts=local.intersection(s.LineString([(x0-1,y),(x1+1,y)]))
        for line in parts(cuts,'LineString'):
            a0,_,a1,_=line.bounds
            spans=[]
            if garden:
                # Modelling units only. Do not infer individual tenancy or plot IDs.
                count=int((a1-a0+1.)//4.1)
                spans=[(t,t+3.1) for t in np.arange(count)*4.1+(a0+a1-count*4.1+1.)*.5]
            elif a1-a0>4:spans=[(a0+.26,a1-.26)]
            for u,v in spans:
                axis=affinity.rotate(s.LineString([(u,y),(v,y)]),angle,origin=mid,use_radians=True)
                if not g.covers(axis.buffer(.57 if garden else .45,cap_style='flat')):continue
                rows.append(np.round(axis.coords,5).tolist())
    if rows:areas.append(dict(id=a['OBJECTID'],name=a['NAME'],garden=garden,rows=rows,centre=mid.coords[0]))
save(out/'Crops.json',areas)
print('Planting',Counter(o['garden'] for o in areas),sum(len(o['rows']) for o in areas))
