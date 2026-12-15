"""One addressable, closed mass per UBC building ID. Never use total floors as above-grade count."""
from collections import defaultdict,Counter
import csv,math
from Geo import *

LMP=dict(LMP1=41,LMP2=66,LMP3=35,LMP4=29,LMP5=26,LMP6=35)
SPLITS={
 'ORCH': [(51.15,(-270,-718,-190,-698)),(51.15,(-211,-810,-194,-742)),
          (5,(-270,-698,-190,-680)),(18,(-270,-810,-211,-787))],
 'APRH': [(42.5,(799,-1086,828,-1055))],
 'IBLC': [(26.87,(51,-33,71,-1)),(24,(86,-24,102,-9)),(14,(30,-34,51,0)),
          (21,(64,43,81,64)),(20.5,(77,-45,101,12))],
 'KLIB': [(29.2789,(-146,-25,-124,-9)),(23.3,(-142,-47,-123,12))],
}
LOW={'ORCH':13.,'APRH':4.,'IBLC':17.,'KLIB':20.}
def height_rule(code,reported):
    if code in LMP: return LMP[code],'DP25013 proposed roof'
    if code=='LMPP': return 8.,'Estimate from DP25013 podium levels'
    if code=='WSW2': return 9.6,'Estimate 3 storeys x 3.2 m'
    if code=='APRH': return 42.5,'HRDEM estimate, split podium, suspect GIS height'
    if code=='ORCH': return 51.15,'DP13034 tower roof, HRDEM split estimate'
    if code=='BOT8': return 1.9,'HRDEM estimate, suspect GIS height'
    if code in SPLITS: return reported,'UBC BLDG_HEIGHT with HRDEM estimated steps'
    return reported,'UBC BLDG_HEIGHT'

def zones(code,g,h):
    if code not in SPLITS:
        yield g,h
        return
    # Partitions in the plaza frame are approximate breaks measured in the DSM.
    local=s.transform(g,lambda a:(a-TOWER)@ROT.T)
    boxes=[(level,s.box(*bounds)) for level,bounds in SPLITS[code]]
    lines=s.union_all([local.boundary]+[box.boundary for _,box in boxes])
    for poly in s.get_parts(s.polygonize(s.get_parts(lines))):
        pt=poly.representative_point()
        if not local.contains(pt): continue
        level=next((top for top,box in boxes if box.contains(pt)),LOW[code])
        yield s.transform(poly,lambda a:a@ROT+TOWER),level

def block(code,name,sector,geom,base,grade,h,colour,roof):
    verts=[];idx={};faces=[];mats=[]
    def vertex(xy,z):
        pt=(*xy,round(z,4))
        if pt not in idx:
            idx[pt]=len(verts)
            verts.append(pt)
        return idx[pt]
    def face(a,b,c,mat):
        assert a!=b and a!=c and b!=c,code
        faces.append([a,b,c]);mats.append(mat)
    # Match edges by XY and emit only exposed walls, including stepped roof risers.
    for part in parts(geom):
        borders=defaultdict(list)
        corners=defaultdict(set)
        for cell,level in zones(code,part,h):
            top=grade+level
            triangles=s.get_parts(s.constrained_delaunay_triangles(cell))
            for tri in triangles:
                pts=[tuple(np.round(xy,5)) for xy in list(tri.exterior.coords)[:3]]
                if not tri.exterior.is_ccw:pts.reverse()
                face(*(vertex(p,top) for p in pts),roof)
                face(*(vertex(p,base) for p in reversed(pts)),colour)
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    borders[tuple(sorted((a,b)))].append((a,b,top))
                    corners[a].add(top);corners[b].add(top)
        for border in borders.values():
            a,b,hi=max(border,key=lambda e:e[2])
            lo=base if len(border)==1 else min(e[2] for e in border)
            if hi==lo:continue
            # Identical corner breakpoints on the two incident wall faces avoid T-junctions.
            ha=[lo]+sorted(v for v in corners[a] if lo<v<hi)+[hi]
            hb=[lo]+sorted(v for v in corners[b] if lo<v<hi)+[hi]
            for p,q in zip(hb,hb[1:]):face(vertex(a,lo),vertex(b,p),vertex(b,q),colour)
            for p,q in zip(ha,ha[1:]):face(vertex(a,p),vertex(b,hi),vertex(a,q),colour)
    edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
    assert all(n==2 for n in edges.values()),(code,Counter(edges.values()))
    return dict(code=code,name=name,sector=sector,vertices=verts,faces=faces,materials=mats)

def generate(dem):
    data=[]; inventory=[]
    official={r['BLDG_UID']:r for r in csv.DictReader((REF/'Buildings'/'official.csv').open(encoding='utf-8-sig'))}
    boundary=read('legal_boundary')[0][1]
    for p,raw in sorted(read('buildings'),key=lambda a:a[0]['BLDG_CODE']):
        code=p['BLDG_CODE']; uid=p['BLDG_UID']; name=p['NAME']
        assert EXTENT.covers(raw)
        # Use actual projected vertices. Only coalesce sub-centimetre redundancies.
        g=s.set_precision(raw,.001).simplify(.01)
        x,y=raw.centroid.coords[0]
        sect=owner(x,y); lon,lat=wgs84(x,y)
        pts=dem.cells(g)
        ring=s.get_coordinates(g.segmentize(2))
        samples=dem.sample(ring)
        ground=dem.sample(pts) if len(pts) else samples
        grade=float(np.median(ground))
        base=float(min(samples.min(),ground.min()))-.8
        if code=='CLCK':grade=dem.z(x,y)
        delta=dem.sample(pts,True)-ground if len(pts) else None
        h,source=height_rule(code,p['BLDG_HEIGHT'])
        assert h and h>0
        status=p['CONSTR_STATUS']
        usage=p['BLDG_USAGE']
        shade={'StudentHousing':'Housing','Housing':'Sandstone','Operations':'Steel','Athletics':'Slate',
               'Parking':'Steel','Services':'Ivory','Commons':'Ivory','Research':'Cloud'}.get(usage,'Stone')
        shade={'IBLC':'Masonry','KLIB':'Glass','CLCK':'Ivory'}.get(code,shade)
        obj=block(code,name,sect,g,base,grade,h,shade if status=='Complete' else 'Proposed',
                  'Roof' if status=='Complete' else 'PlannedRoof')
        review=official[uid]['REVIEW'] or ''
        if code in SPLITS or code=='CLCK':review+=' | verify roof profile'
        if status!='Complete':review+=' | planned envelope only'
        record=dict(uid=uid,code=code,name=name,usage=usage,sector=sect,stage='Blockout complete',
           construction=status,address=p.get('PRIMARY_ADDRESS'),neighbourhood=p['NEIGHBOURHOOD'],
           footprint_source='UBC locations 885732d / '+uid,edited=p['LAST_EDITED_DATE'],
           parts=len(list(parts(raw))),area_m2=round(raw.area,2),in_boundary_pct=round(100*raw.intersection(boundary).area/raw.area,2),
           x_m=round(x,4),y_m=round(y,4),longitude=round(lon,8),latitude=round(lat,8),
           grade_m=round(grade,4),reported_height_m=p['BLDG_HEIGHT'],model_height_m=h,height_source=source,
           total_floors_incl_basement=p['MAX_FLOORS'],surface_p90_m=round(float(np.percentile(delta,90)),2) if len(pts) else None,
           triangles=len(obj['faces']),entrance_points=official[uid]['CURRENT_ENTRANCE_POINTS'],review=review.strip(' |'),
           exterior_approved='No')
        obj['attributes']=record
        data.append(obj);inventory.append(record)
    assert len(data)==len(official)==len(set(r['code'] for r in data))
    table(DOC/'Building_Inventory.csv',inventory)
    save(BUILD/'buildings.json',data)
    print(len(data),'buildings',sum(len(a['faces']) for a in data),'triangles',Counter(a['height_source'] for a in inventory))

if __name__=='__main__':
    generate(Heights())
