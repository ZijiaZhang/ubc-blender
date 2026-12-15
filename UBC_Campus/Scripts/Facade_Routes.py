"""Campus perimeter scout. Physical exterior faces, not a panorama availability claim."""
import sys, math, csv, collections
sys.dont_write_bytecode=True
import Geo as g
import numpy as np
from scipy.spatial import cKDTree
import shapely as s
from IKB_Survey import GEOD
DOC=g.DOC
DIRS='NESW'
def read(name):
    with (DOC/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def run():
    buildings=read('Building_Inventory.csv')
    poly={p['BLDG_UID']:a for p,a in g.read('buildings')}
    assert set(poly)=={r['uid'] for r in buildings}
    bx=s.STRtree(list(poly.values()))
    # Sample the real route network once. Quantized keys only deduplicate vertices.
    spots={}
    for i,(p,line) in enumerate(g.read('routes')):
        if p['PEDESTRIAN_ACCESS']!='Y' or p['ROAD_TYPE'] in ('Street_Crossing','Crosswalk','Driveway') or p['STAIRS']=='Y':continue
        for part in g.parts(line,'LineString'):
            for q in np.array(part.segmentize(6.).coords)[:,:2]:
                spots.setdefault(tuple(np.rint(q*2)),(q,i,p['NAME'] or p['ROAD_TYPE']))
    pts=np.array([x[0] for x in spots.values()])
    routes=[x[1:] for x in spots.values()]
    ok=np.ones(len(pts),bool)
    ok[bx.query(s.points(pts),predicate='dwithin',distance=1.6)[0]]=False
    pts=pts[ok];routes=[r for i,r in enumerate(routes) if ok[i]]
    kd=cKDTree(pts)
    choices=collections.defaultdict(dict)
    gaps={};fallback={}
    for b in buildings:
        uid=b['uid'];geom=poly[uid];faces=collections.defaultdict(list)
        for part in g.parts(geom):
            ring=np.array(s.geometry.polygon.orient(part,sign=1.).exterior.coords)[:,:2]
            for v,w in zip(ring,ring[1:]):
                dx,dy=w-v;length=math.hypot(dx,dy)
                if length<.45:continue
                n=np.array([dy,-dx])/length
                # UBC grid. Its north is rotated west 28 degrees from UTM north.
                j=round((math.degrees(math.atan2(*n))+28)/90)%4
                for t in ((.5,) if length<11 else (.5,.22,.78)):
                    faces[DIRS[j]].append((length*(1 if t==.5 else .8),v*(1-t)+w*t,n))
        for d in DIRS:
            k=uid+'_'+d
            axis=np.array([g.ROT[1],g.ROT[0],-g.ROT[1],-g.ROT[0]])[DIRS.index(d)]
            span=s.get_coordinates(geom)@axis
            lo,hi=span.min(),span.max()
            def outside(mid):return float((mid@axis-lo)/max(.1,hi-lo))
            group=sorted(faces[d],key=lambda t:-t[0]*(.4+outside(t[1])))[:14]
            gaps[k]='no_face' if not group else 'blocked'
            if not group:continue
            # Favor projecting faces and continuous frontage.
            a=[];h=[];nodes=[];quality=[];targets=[]
            for length,mid,n in group:
                ids=kd.query_ball_point(mid,69)
                if not ids:continue
                delta=pts[ids]-mid;dist=np.linalg.norm(delta,axis=1)
                cos=(delta@n)/np.maximum(dist,.1)
                use=(dist>=4)&(cos>.60)&((delta@axis)>.26*dist)
                if not np.any(use):continue
                idx=np.array(ids)[use]
                a.extend(pts[idx]);h.extend([mid+n*.085]*len(idx))
                nodes.extend(idx);targets.extend([mid]*len(idx))
                quality.extend(2.*cos[use]+2.65*outside(mid)+.72*min(1,length/group[0][0])-.036*np.abs(dist[use]-max(12.,min(31.,float(b['model_height_m'])))))
            if a:
                blocked=bx.query(s.linestrings(np.stack((a,h),axis=1)),predicate='intersects')[0]
                visible=np.ones(len(a),bool);visible[blocked]=False
                for j in np.flatnonzero(visible):
                    i=nodes[j]
                    if i not in choices[k] or choices[k][i][0]<quality[j]:
                        choices[k][i]=(quality[j],targets[j])
            if not choices[k]:
                # Off-network cameras are simulation-only and may stand in a garden.
                for length,mid,n in group:
                    for dist in (15,9,5,3):
                        p=mid+n*dist
                        if bx.query(s.LineString([p,mid+n*.085]),predicate='intersects').size:continue
                        if bx.query(s.Point(p),predicate='dwithin',distance=1.1).size:continue
                        fallback[k]=(p,mid);break
                    if k in fallback:break
    # Sparse multiple cover. A physical station may serve distinct headings.
    from heapq import heapify,heappush,heappop
    matches=collections.defaultdict(set)
    for k,items in choices.items():
        if not items:continue
        top=max(q[0] for q in items.values())
        for i,(q,_) in items.items():
            if q>=top-.82:matches[i].add(k)
    todo=set(k for k,v in choices.items() if v)
    def score(i):
        return sum(1.+.07*choices[k][i][0] for k in sorted(matches[i]&todo))
    h=[(-score(i),i) for i in matches];heapify(h)
    assigned={};sequence=0
    while todo:
        q,i=heappop(h);new=-score(i)
        if new>q+.000001:heappush(h,(new,i));continue
        take=matches[i]&todo
        if not take:continue
        sequence+=1
        for k in sorted(take):assigned[k]=(i,'P%04d'%sequence,len(take))
        todo-=take
    terrain=g.Heights()
    rows=[]
    for b in buildings:
        uid=b['uid']
        for d in DIRS:
            k=uid+'_'+d
            info=dict(camera=k,uid=uid,side=d,code=b['code'],name=b['name'],district=b['neighbourhood'],status=gaps[k],
                    station='',shared='',route_id='',road='',latitude='',longitude='',heading='',pitch='',fov=84,x='',y='',eye_z='',aim_x='',aim_y='',aim_z='',distance_m='',url='')
            if k in assigned:
                i,name,total=assigned[k]
                p=pts[i];t=choices[k][i][1]
                info.update(station=name,shared=total,route_id=routes[i][0],road=routes[i][1],status='route')
            elif k in fallback:
                p,t=fallback[k];info.update(status='model_only')
            else:
                rows.append(info);continue
            x,y=p;lon,lat=g.wgs84(*p);dist=float(np.linalg.norm(t-p))
            heading=GEOD.inv(lon,lat,*g.wgs84(*t))[0]%360.
            z=terrain.z(x,y)+1.62
            top=float(b['grade_m'])+min(float(b['model_height_m'])*.32,dist*.34+1.6,8.75)
            top=min(z+dist*.42,max(z-dist*.22,top))
            pitch=math.degrees(math.atan2(top-z,dist))
            info.update(latitude=round(lat,8),longitude=round(lon,8),heading=round(heading,3),pitch=round(pitch,3),x=round(x,4),y=round(y,4),
                        eye_z=round(z,4),aim_x=round(t[0],4),aim_y=round(t[1],4),aim_z=round(top,4),distance_m=round(dist,2))
            if k in assigned:info['url']=f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat:.8f},{lon:.8f}&heading={heading:.2f}&pitch={pitch:.2f}&fov=84'
            rows.append(info)
    assert len(rows)==len(poly)*4==len({r['camera'] for r in rows})
    g.table(DOC/'Facade_Routes.csv',rows)
    print(sequence,collections.Counter(r['status'] for r in rows))
    print('Largest shared viewpoints')
    for r in sorted((r for r in rows if r['station']),key=lambda r:-int(r['shared']))[:4]:print(r['station'],r['name'],r['shared'])
if __name__=='__main__':run()
