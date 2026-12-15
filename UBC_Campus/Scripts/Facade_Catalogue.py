"""Build a local browser for the four campus-grid sides and independent field notes."""
from Facade_Routes import *
from Route_Survey import project
from pathlib import Path
import json
def side_hit(pt,geom):
    def choices():
        for part in g.parts(geom):
            ring=np.asarray(s.geometry.polygon.orient(part,sign=1).exterior.coords)
            for u,v in zip(ring,ring[1:]):
                dx,dy=(v-u)[:2]
                if math.hypot(dx,dy)<.1:continue
                yield s.LineString([u,v]).distance(pt),DIRS[round((math.degrees(math.atan2(dy,-dx))+28)/90)%4]
    return min(choices())[1]
def assemble():
    outlines={a['BLDG_UID']:b for a,b in g.read('buildings')}
    blocks={r['uid']:dict(uid=r['uid'],name=r['name'],code=r['code'],area=r['neighbourhood'],xy=[float(r[k]) for k in ['x_m','y_m']],
                 shape=[np.asarray(part.exterior.coords)[:,:2].round(1).tolist() for part in g.parts(outlines[r['uid']].simplify(.45))],
                 faces=[],notes=[]) for r in read('Building_Inventory.csv')}
    ctx=json.loads((g.ROOT/'Exports/Central/v011/Backdrop/Backdrop.json').read_text(encoding='utf-8'))
    bays={r['label'].split(' | ')[0] for r in ctx['geometry']}
    scope={'IBLC':'历史西立面、入口及玻璃翼楼','IRSC':'折板屋顶、花园立面和阶梯','CLCK':'塔身、格栅与钟面',
        'KLIB':'图书馆玻璃外皮与窗格','BUCH':'B 座南门及西通道外侧，未打通','HENN':'北侧门廊及五级台阶'}
    for b in blocks.values():
        code=b['code']
        b['model']='partial' if code in scope else 'bays' if code in bays else 'mass'
        b['scope']=scope.get(code,'远景窗带为估算，入口与其他细节待建' if code in bays else '建筑轮廓和高度，外立面待建')
    pts=[];seen=set();uidset=set()
    for file in sorted(DOC.glob('Survey_*.csv')):
        for row in read(file.name):
            assert row['id'] and row['note'] and row['pano']
            assert row['id'] not in uidset and row['pano'] not in seen, (file,row)
            uidset.add(row['id']);seen.add(row['pano'])
            r=project(row)
            uid=r['uid']
            r['side']='';r['basis']='vicinity'
            if uid:
                geo=outlines[uid]
                pos=np.array([r['blender_x'],r['blender_y']])
                r['basis']='visual_only'
                if r['central_ray_uid']==uid and r['central_ray_distance_m']>0:
                    angle=math.radians(float(r['garden_heading_deg'])-28)
                    delta=np.array([math.sin(angle),math.cos(angle)])*r['central_ray_distance_m']
                    r['side']=side_hit(s.Point(pos+delta),geo)
                    r['basis']='visual_and_plan'
                blocks[uid]['notes'].append(r['id'])
            pts.append(r)
    g.table(DOC/'Campus_Observations.csv',pts)
    faces=read('Facade_Routes.csv')
    for r in faces:
        uid=r['uid'];d=r['side']
        evidence=[o['id'] for o in pts if o['uid']==uid and o['side']==d]
        r['model']=blocks[uid]['model']
        r['scope']=blocks[uid]['scope']
        r['exterior_approved']='No'
        r['observations']=' '.join(evidence)
        r['review']='matched' if evidence else 'unconfirmed'
        if r['x']:
            assert (DOC/'Previews/v011/Perimeter'/(r['camera']+'.jpg')).is_file()
        assert (DOC/'Previews/v011/Orbit'/(r['camera']+'.jpg')).is_file()
        blocks[uid]['faces'].append(dict(d=d,key=r['camera'],status=r['status'],xy=[float(r['x']),float(r['y'])] if r['x'] else None,
            aim=[float(r['aim_x']),float(r['aim_y'])] if r['x'] else None,station=r['station'],shared=r['shared'],road=r['road'],url=r['url'],obs=evidence))
    assert all(len(b['faces'])==4 for b in blocks.values())
    g.table(DOC/'Facade_Review.csv',faces)
    inventory={b['uid']:b for b in read('Building_Inventory.csv')}
    pending=[]
    for uid,b in blocks.items():
        if b['model']!='mass':continue
        found=[o for o in pts if o['uid']==uid and o['side']]
        if not found:continue
        inv=inventory[uid]
        seen_sides=[d for d in DIRS if any(o['side']==d for o in found)]
        pending.append(dict(uid=uid,code=b['code'],name=b['name'],district=b['area'],model='mass',
              reviewed_sides=' '.join(seen_sides),unconfirmed_sides=' '.join(d for d in DIRS if d not in seen_sides),
              references=' '.join(o['id'] for o in found),dates=' '.join(o['date'] for o in found),
              n_sides=len(seen_sides),area_m2=float(inv['area_m2']),sector=inv['sector'],
              catalogue='Campus_Exterior.html#'+uid,notes=' / '.join(o['id']+' '+o['note'] for o in found)))
    pending.sort(key=lambda r:(-r['n_sides'],-r['area_m2'],r['code']))
    g.table(DOC/'Exterior_Pending.csv',pending)
    summary=dict(buildings=len(blocks),directions=len(faces),stations=len(set(r['station'] for r in faces if r['station'])),
        status=dict(collections.Counter(r['status'] for r in faces)),observations=len(pts),
        basis=dict(collections.Counter(o['basis'] for o in pts)),buildings_named=sum(bool(b['notes']) for b in blocks.values()),
        pending_with_reference=len(pending),matched_sides=sum(bool(r['observations']) for r in faces),
        matched_buildings=sum(any(f['obs'] for f in b['faces']) for b in blocks.values()),
        modelling=dict(collections.Counter(b['model'] for b in blocks.values())),
        districts=dict(collections.Counter(b['area'] for b in blocks.values())))
    print(summary)
    g.save(DOC/'Previews/v011/Coverage.json',summary)
    template=Path(__file__).with_name('Facade_Catalogue.html').read_text(encoding='utf-8')
    page=template.replace('/*DATA*/',json.dumps([list(blocks.values()),pts,summary],ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    (DOC/'Campus_Exterior.html').write_text(page,encoding='utf-8')
if __name__=='__main__':assemble()
