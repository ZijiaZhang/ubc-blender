"""Register modular exterior studies to the original, unmodified campus mesh.

Only main and secondary entrance points that meet an actual exterior edge
are accepted. The surface layout is an estimate, never a status change to the
building inventory or a substitute for elevation drawings.
"""
from pathlib import Path
import csv, json, math, collections, sys
sys.dont_write_bytecode=True
import Geo as g
import numpy as np
import shapely as s
ROOT=g.ROOT
OUT=ROOT/'Build'/'Elevations'
CORE={'IBLC','CLCK','IRSC','RSCU','KLIB','HENN','BUTO','BUCH','LASR','OAB','BART','AUDI','MATH','MATX','DLAM','CHEM','SBUS','MUSC','ANGU'}
SPECIAL={'PARR':'subsurface','ULOT':'parking lot','NITO':'garden enclosure','RESP':'pond','ENV3':'depressed structure','STAD':'open grandstand','YURT':'tent','BOT8':'alpine shelter'}
def table(name):
    with (g.DOC/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def family(b):
    k=b['code'];use=b['usage']
    if k in 'FRM3 FRM4 FRM5 BONR BON1 BON2'.split():return 'greenhouse'
    if k in 'CHAN MOA FRWO THUN AQUA MGYM TENN RCN SRC'.split() or use=='Athletics':return 'hall'
    if k in 'THR1 BARN OBCC ESB FSC RITS WCOM CIRS'.split():return 'wood'
    if k in 'ALUM ALSC ARTC LIFE NEST KAIS MCLD ICCS PHRM CEML BETY EDC MSL CBH CSB BROC WPRO MBAH'.split():return 'curtain'
    if use=='Parking':return 'deck'
    if use in ('Housing','StudentHousing') or k.startswith(('APR','VNR','WGR','TPR','MAR','FAR','THR')):return 'residence'
    if use=='Operations' or k.startswith(('FRM','ENV','BOT','TRF')) or k in ['CEC','MSUB','BRDF','PUMP']:return 'plant'
    if float(b['model_height_m'])<7.5:return 'low'
    if k in ('IRC','LSC','KENN','WLIB','BRIM','CHBE','FORW','PHYS','ANSO','SCRF','BIOL','PPAV','WMAX','BRCK','HEBB'):return 'ribbon'
    return 'campus'
def edges(src,dem):
    # Use each directed horizontal top edge of the *wall*, retaining its own
    # roof height. Remove risers behind a second roof and internal diagonals.
    vs=src['vertices'];facets=src['faces'];edges={}
    for tri in facets:
        a,b,c=(vs[i] for i in tri)
        if abs(a[2]-b[2])<.001 and abs(b[2]-c[2])<.001:continue
        for i,j,k in [(a,b,c),(b,c,a),(c,a,b)]:
            if abs(i[2]-j[2])>.001 or i[2]<k[2]+.05:continue
            length=math.dist(i[:2],j[:2])
            if length<.64:continue
            e=dict(a=j[:2],b=i[:2],top=j[2],base=k[2],length=round(length,4),gates=[])
            edges[tuple(sorted((tuple(i[:2]),tuple(j[:2]))))]=e
    pts=[p for e in edges.values() for p in (e['a'],e['b'])]
    if not pts:return []
    elevations=dem.sample(np.asarray(pts))
    for n,e in enumerate(edges.values()):
        e['ground']=[round(float(z),3) for z in elevations[n*2:n*2+2]]
        e['side']='NESW'[round((math.degrees(math.atan2(e['b'][1]-e['a'][1],e['a'][0]-e['b'][0]))+28.)/90.)%4]
    return list(edges.values())
def run():
    OUT.mkdir(exist_ok=True)
    dem=g.Heights()
    materials=collections.defaultdict(list)
    for r in table('Campus_Observations.csv'):
        if r['basis']=='visual_and_plan':
            materials[r['uid']].append([r['id'],r['side'],r['note']])
    central={r['uid'] for r in json.loads((ROOT/'Exports/Central/v006/Ground/index.json').read_text(encoding='utf-8'))['files']['Context'].values()}
    byuid=collections.defaultdict(list)
    for p,pt in g.read('building_entraces'):
        kind=p['ENTRANCE_TYPE']
        if p['STATUS']=='Current' and kind not in ('Exit','Tertiary') and pt.geom_type=='Point':
            byuid[p['BLDG_UID']].append((pt,kind,int(p['NUM_DOORS'] or 1)))
    allbuildings=json.loads((g.BUILD/'buildings.json').read_text(encoding='utf-8'))
    footprints={a['BLDG_UID']:p for a,p in g.read('buildings')}
    bx=s.STRtree(list(footprints.values()))
    result={};passover={};gates=[]
    for src in allbuildings:
        b=src['attributes'];uid=b['uid'];k=b['code']
        if k in CORE:passover[k]='preserve authored';continue
        if b['construction']!='Complete':passover[k]='construction status';continue
        if k in SPECIAL:passover[k]=SPECIAL[k];continue
        listing=edges(src,dem)
        if not listing:passover[k]='no continuous exterior';continue
        sites=[];verts=[]
        for e in listing:
            delta=np.subtract(e['b'],e['a']);n=np.array([delta[1],-delta[0]])/np.linalg.norm(delta)
            mid=np.add(e['a'],e['b'])*.5
            sites.append(mid+.20*n)
            verts.append(e['a'])
        obstructions=set(bx.query(s.points(np.asarray(sites)),predicate='within')[0].tolist())
        listing=[e for i,e in enumerate(listing) if i not in obstructions and e['top']>min(e['ground'])+.75]
        if not listing:passover[k]='shared or buried face';continue
        lines=[s.LineString([e['a'],e['b']]) for e in listing]
        for p,kind,count in sorted(byuid[uid],key=lambda x:x[1]):
            idx=min(range(len(lines)),key=lambda i:lines[i].distance(p))
            line=lines[idx];e=listing[idx];offset=line.distance(p);along=line.project(p)
            leaves=max(1,min(5,count))
            width=1.02*leaves+.38
            if offset>1.7 or min(along,line.length-along)<width*.5+.08:continue
            if any(abs(o['at']-along)<(width+o['width'])*.5+.24 for o in e['gates']):continue
            t=line.interpolate(along);z=dem.z(t.x,t.y)
            if e['top']-z<2.82 or e['base']>z+.35:continue
            ent=dict(at=round(along,4),width=round(width,4),z=round(z,4),kind=kind,leaves=leaves)
            e['gates'].append(ent)
            gates.append(dict(uid=uid,code=k,side=e['side'],source_x=round(p.x,4),source_y=round(p.y,4),x=round(t.x,4),y=round(t.y,4),shift=round(offset,4),**ent))
        result[k]=dict(uid=uid,kind=family(b),grade=b['grade_m'],height=b['model_height_m'],sector=b['sector'],
                 central=uid in central,edges=listing,notes=materials[uid])
    assert len(result)+len(passover)==449
    g.save(OUT/'Plan.json',dict(sites=result,skipped=passover))
    g.table(OUT/'Doorways.csv',gates)
    print('Selected',len(result),'of which in Street',sum(t['central'] for t in result.values()),'edges',sum(len(t['edges']) for t in result.values()),'doors',len(gates),collections.Counter(e['kind'] for e in result.values()))
    print('Preserved or omitted',list(passover))
if __name__=='__main__':run()
