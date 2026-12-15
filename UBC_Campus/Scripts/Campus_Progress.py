"""Draw a single PNG from the campus GIS layers and successful controller logs.
Run with the project venv and resvg-py 0.5.0 (or install it in .tools/cartography).
"""
from pathlib import Path
from html import escape
import csv, json, sys
from pyproj import Transformer
from shapely.geometry import shape,box,LineString
from shapely import transform, union_all
from shapely.affinity import translate

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parent/'.tools/cartography'))
import resvg_py

doc=root/'Documentation'
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def table(p):
    with (doc/p).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def write(p,fields,rows):
    with (doc/p).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split());w.writerows(rows)

project=Transformer.from_crs(4326,32610,always_xy=True)
def layer(name):
    folder='Buildings' if name=='buildings' else 'GIS'
    f=root/'References'/folder/('ubcv_'+name+'.geojson')
    for feature in read(f)['features']:
        if not feature.get('geometry'):continue
        geom=shape(feature['geometry'])
        if geom.is_empty:continue
        yield feature['properties'],translate(transform(geom,project.transform,interleaved=False),-481536,-5457152)

a,b=.88294759,.46947156
def frame(x,y):return (10.44009164+a*x-b*y,55.54872128+b*x+a*y)
def garden(x,y):
    x-=10.44009164;y-=55.54872128
    return (a*x+b*y,a*y-b*x)

def traces(rev):
    path=doc/f'Previews/v{rev:03}/Walks.json'
    if not path.exists():raise FileNotFoundError(path)
    data=read(path)
    assert data.get('errors')==[],path
    result=[]
    for label,row in data.get('walks',data).items():
        if not isinstance(row,dict) or 'return' in label or not row.get('grounded') or row.get('air_ticks',0):continue
        if 'start' in row and 'finish' in row:
            result.append(LineString([(p[0],-p[1]) for p in (row['start'],row['finish'])]))
        elif 'garden_x' in row and 'start_y' in row:
            result.append(LineString([frame(row['garden_x'],row[k]) for k in ['start_y','end_y']]))
    return result

sections={10:'IBLC IRSC CLCK KLIB',11:'BUCH HENN',12:'BART LASR CHEM ANGU DLAM',13:'OAB MATH MATX AUDI',14:'HEBB BIOL ESB KAIS',15:'AERL BETY'}
sections[16]='BARN MCLD MCML ICCS FSC LAX OBCC'
sections[17]='ESC FORW THR2 THR3'
sections[18]='EDC MCML THR1 THR2 THR3 THR4 THR5 SCRF FRWO ALSC NINE'
sections[19]='CIRS CHPH TAMK BUTO EOS RCN'
# Production builds after v019 are intentionally separate from played routes.
# A new Blender package alone cannot turn a frontage or a route green.
last_walked=19
revision=last_walked
while (root/f'Exports/Central/v{revision+1:03}/Edition.json').exists():
    revision+=1
    current=read(root/f'Exports/Central/v{revision:03}/Edition.json')
    # Follow-up work on an already detailed facade does not retire a
    # second mass. The library approach belongs to the Longhouse record.
    codes=[code for code,_ in current['masses']]
    codes.extend(current.get('updates',[]))
    if revision==39:codes.append('FNLH')
    sections[revision]=' '.join(dict.fromkeys(codes))
for arg in sys.argv[1:]:
    if not arg.startswith('--v') or int(arg[3:]) not in sections:raise ValueError(arg)
    revision=int(arg[3:])
# A reviewed frontage never promotes a whole building to verified.
fronts={code:k for k,v in sections.items() if k<=revision for code in v.split()}
active=set(fronts)
pending={k for k,v in fronts.items() if v>last_walked}
complete=set()
for rev in range(10,revision+1) if revision<=last_walked else ():
    folder=doc/f'Previews/v{rev:03}'
    assert not read(folder/'Walks.json')['errors']
    assert (folder/'Build.json').is_file()
    if rev>=16:
        captures=read(folder/'GodotAfter/Capture.json')
        assert set(captures)==set(read(folder/'Walks.json')['cameras'])
        for name in captures:
            assert all((d/(name+'.png')).is_file() for d in (folder,folder/'GodotAfter'))
paths=[line for rev in range(10,min(last_walked,revision)+1) if rev!=12 for line in traces(rev)]
network=union_all(paths)
inv=table('Building_Inventory.csv')
by_uid={x['uid']:x for x in inv}
buildings={p['BLDG_UID']:g for p,g in layer('buildings')}
assert len(buildings)==len(inv)==449 and set(buildings)==set(by_uid)
codes={r['code']:buildings[r['uid']] for r in inv}
assert set(fronts)<=codes.keys()
land=next(layer('legal_boundary'))[1]
roads=list(layer('roads_simple'))
paving=list(layer('landscape_hard'))
sectors=table('Sector_Inventory.csv')
street=set()
for v in [6,14]+([16] if revision>=16 else [])+([19] if revision>=19 else [])+[v for v in range(20,(max(revision,33) if revision>=28 else revision)+1) if (root/f'Exports/Central/v{v:03}/Ground/index.json').exists()]:
    street.update(k for k in read(root/f'Exports/Central/v{v:03}/Ground/index.json')['files'] if k.startswith('SEC_'))
progress=[]
for s in sectors:
    x,y=float(s['x']),float(s['y'])
    cell=box(x,y,x+256,y+256)
    rows=[r for r in inv if r['sector']==s['sector']]
    done=[r['code'] for r in rows if r['code'] in fronts]
    todo=[r['code'] for r in rows if r['code'] not in fronts]
    extent=round(land.intersection(cell).area)
    length=network.intersection(cell).length
    phase=('partial' if done or length else 'street terrain' if s['sector'] in street else 'review' if extent>0 or rows else 'context')
    progress.append([s['sector'],int(x),int(y),extent,phase,int(s['sector'] in street),len(rows),' '.join(done),' '.join(todo),round(length,2),' '.join(c for c in done if c in pending)])
assert sum(r[6] for r in progress)==449
write('Sector_Progress.csv','sector x y legal_area_m2 coverage street_loaded buildings_by_anchor detailed_frontage remaining_frontage tested_ground_m pending_user_test',progress)
def activity(code):
    if revision>=68 and code in pending:return 'pending user test'
    if code=='IBLC':return 'verified west entrance'
    if code in ('IRSC','CLCK','KLIB'):return 'verified garden frontage'
    if code in pending:return 'pending user test'
    return 'partial' if code in active else 'pending'

def record(v):
    return f'Previews/v{v:03}/'+('Build.json' if v>last_walked else '')

def building(row):
    code=row['code']
    visits=[v for v,items in sections.items() if v<=revision and code in items.split()]
    return (row['uid'],code,row['sector'],row['name'],activity(code),
            record(visits[-1]) if visits else '', 'verified' if code in complete else 'open',
            ' '.join(record(v) for v in visits[:-1]),'yes' if code in pending else '')

write('Building_Progress.csv',
      'uid code sector name focus_exterior evidence full_exterior earlier_evidence pending_user_test',
      [building(r) for r in inv])
# Authored Garden-frame faces from Real_Barber, Real_IRSC,
# Koerner_Glass and Real_CLCK. Wings and rear elevations remain open.
reviewed_runs={
 'IBLC': [[(38.96,-32.87),(38.96,-29.82),(36.814,-29.82),(36.814,-24.64),
    (38.96,-24.64),(38.96,-23.215),(38.61,-23.215),(38.61,-10.945),
    (38.96,-10.945),(38.96,-9.52),(36.814,-9.52),(36.814,-4.34),(38.96,-4.34),(38.96,-1.29)]],
 'IRSC': [[(-38.87,-24.985),(-25.61,-24.985),(-25.61,-27.47),(-13.45,-27.47),(-13.45,-32.74)]],
 'KLIB': [[(-121.020,-52.540),(-121.020,-34.000),(-117.754,-23.200)],
          [(-117.884,-10.800),(-121.15,0),(-121.15,13.480)]],
 'CLCK': [[(-2.23,-2.23),(2.23,-2.23),(2.23,2.23),(-2.23,2.23),(-2.23,-2.23)]]
}
# These four Garden facades changed in v068 and v069. Keep their old
# evidence in the inventory without carrying forward the visual sign-off.
if revision>=68:
    reviewed_runs={k:runs for k,runs in reviewed_runs.items() if k not in pending}
if revision<=last_walked:assert 'BarberFine' in read(doc/'Previews/v010/Validation.json')['modules']
W,H=2160,1550
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">']
add=svg.append
ink='#153b43';sub='#536970';jade='#00955c';dark='#006440';orange='#e08c29'
def rect(x,y,w,h,f,r=0,extra=''):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" {extra}/>')
def text(x,y,t,size=22,f=ink,weight=400,align='start',font='Microsoft YaHei'):
    add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{f}" font-weight="{weight}" text-anchor="{align}">{escape(str(t))}</text>')
def line(x,y,u,v,c,w=1.5):
    add(f'<path d="M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}" fill="none" stroke="{c}" stroke-width="{w}"/>')
def parts(g):
    if g.geom_type in ['Polygon','LineString','LinearRing']:yield g
    elif hasattr(g,'geoms'):
        for k in g.geoms:yield from parts(k)
def geo(g,fill,edge='none',width=0,props=''):
    paths=[]
    for part in parts(g):
        poly=part.geom_type=='Polygon'
        for path in ([part.exterior,*part.interiors] if poly else [part]):
            pts=[project2(*q[:2]) for q in path.coords]
            paths.append('M'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+('Z' if poly else ''))
    if paths:add(f'<path d="{"".join(paths)}" fill="{fill}" fill-rule="evenodd" stroke="{edge}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {props}/>')
rect(0,0,W,H,'#f4f5f0')
text(66,66,'UBC    /    VANCOUVER     +     POINT GREY',22,dark,700,font='Arial')
text(62,143,'校园外景进度',62,ink,700)
text(483,142,f'v{revision:03}',31,sub,400,font='Arial')
if pending:text(593,140,f'{len(pending)} \u680b\u5f85\u6d4b\u8bd5',24,'#93530f')
text(2088,67,'2026.12.13     /     PHASE 02',22,sub,700,'end','Arial')
legend=[(jade,'已核验立面'),(orange,'外景制作中'),('#aebac0','待细化楼栋')]
for j,(color,label) in enumerate(reversed(legend)):
    x=2088-230*(j+1)
    rect(x,118,23,23,color,4);text(x+36,140,label,23)
line(2088-230*len(legend)-245,130,2088-230*len(legend)-202,130,dark,6)
text(2088-230*len(legend)-185,140,'已实走路线',23)
line(66,180,2094,180,'#c5cfc9')
for idx,(x0,wd,title,summary) in enumerate([(66,924,'全校总览','校园边界及建筑轮廓'),(1020,1074,'Main Mall','沿主轴由北向南')]):
    text(x0,240,title,34,ink,700)
    text(x0+wd,238,summary,22,sub,400,'end')
    y0=267;ht=1120
    scale=.299 if not idx else .832
    def project2(x,y):
        if idx:
            u,v=garden(x,y)
            return (x0+wd*.5+(u+79)*scale,y0+(238-v)*scale)
        return (x0+wd*.5+(x-665)*scale,y0+(815-y)*scale)
    add(f'<clipPath id="frame{idx}"><rect x="{x0}" y="{y0}" width="{wd}" height="{ht}" rx="16"/></clipPath>')
    add(f'<g clip-path="url(#frame{idx})">')
    rect(x0,y0,wd,ht,'#e6eae3' if not idx else '#ecede5')
    if not idx:
        # The legal outline is rendered independently of the neighbourhoods.
        geo(land,'#faf9f1','#94a7a0',1.6)
        for _,g in layer('neighbourhoods'):geo(g.intersection(land),'#efefe6','#e2e3db',1.)
    for p,g in paving:
        if idx and (g.bounds[0]>710 or g.bounds[3]<-1050 or g.bounds[1]>450 or g.bounds[2]<-420):continue
        geo(g.simplify(.42),'#fff' if idx else '#f0eee4')
    for p,g in roads:
        g=g.intersection(land.buffer(65)) if not idx else g
        geo(g,'none','#ced6d0' if not idx else '#d5dbd4',3.3 if not idx else 9.)
        geo(g,'none','#fffef8',1.6 if not idx else 6.)
    if idx:
        for _,g in layer('landscape_soft'):
            if g.bounds[0]>730 or g.bounds[3]<-1050 or g.bounds[1]>430 or g.bounds[2]<-500:continue
            geo(g.simplify(.45),'#e5e9dd')
    for uid,g in buildings.items():
        code=by_uid[uid]['code']
        if code in fronts or code in active:continue
        geo(g.simplify(.35),'#b9c4c5' if idx else '#aab9bd','#f7f8f5',.8 if idx else .42)
    for code in sorted(set(fronts)|active):
        done=code in complete
        geo(codes[code],jade if done else orange,dark if done else '#b46413',1.3 if idx else .6)
    for p in paths:
        geo(p,'none','#fff',7 if idx else 4)
        geo(p,'none',dark,3.8 if idx else 2.3)
    for code,runs in reviewed_runs.items():
        for run in runs:
            span=LineString([frame(*p) for p in run])
            geo(span,'none','#fff',10 if idx else 5)
            geo(span,'none',jade,7 if idx else 3.5)
    if not idx:
        from shapely.geometry import Polygon
        extent=Polygon([frame(x,y) for x,y in ((-240,230),(122,230),(122,-1055),(-240,-1055))])
        geo(extent,'none',ink,2.5,'stroke-dasharray="9,5"')
        sx,sy=project2(*frame(122,120))
        line(sx,sy,sx+55,sy-33,ink)
        text(sx+61,sy-24,'Main Mall',24,ink,700,font='Arial')
        for k,gx,gy,x,y in [
            ('West Mall',-282,72,-520,266),('Stadium',666,-1346,132,-1490),
            ('Wesbrook',1520,-1700,1782,-1512),('UBC Farm',989,-1701,549,-2044)]:
            u,v=project2(x,y)
            ex,ey=project2(gx,gy)
            line(u,v,ex,ey,'#768e90',1.4)
            add(f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="3" fill="#768e90"/>')
            rect(u-76,v-22,152,33,'#faf9f1',7,'opacity=".96"')
            text(u,v+2,k,20,sub,700,'middle','Arial')
        text(x0+59,y0+692,'Point Grey',30,'#7f9591',700,font='Arial')
        text(x0+59,y0+727,'Vancouver  ·  BC',21,sub,font='Arial')
    else:
        for label,y in [('University Boulevard',-289),('Agronomy Road',-822),('Thunderbird Blvd',-974)]:
            yy=y0+(238-y)*scale
            rect(x0+58,yy-14,226,28,'#eef1ee',4)
            text(x0+70,yy+6,label,16,sub,700,font='Arial')
            line(x0+286,yy,x0+470,yy,'#91a4a7',1.3)
        def tag(code,label,gy,side):
            p=codes[code].representative_point()
            px,py=project2(p.x,p.y)
            gx=x0+wd*.5;dy=y0+(238-gy)*scale
            tx=gx+side*270
            color=dark if code in reviewed_runs or code in complete else '#93530f' if code in active else sub
            end=gx+side*245
            line(px,py,end,dy,color,1.7)
            line(end,dy,tx,dy,color,1.7)
            add(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4.2" fill="white" stroke="{color}" stroke-width="2"/>')
            left=tx-235 if side<0 else tx
            rect(left,dy-18,235,36,'#fdfdf9',6,'opacity=".96"')
            text(tx+side*10,dy+7,label,21,color,700,'end' if side<0 else 'start','Microsoft YaHei' if code=='IBLC' else 'Arial')
        for code,name,gy in [('FRWO','Wood Theatre',207),('BART','Belkin',157),('LASR','Lasserre',106),('AUDI','Old Auditorium',53),('KLIB','Koerner Library',-12),('MATH','Mathematics',-73),('DLAM','David Lam',-136),('ANGU','Henry Angus',-211),('SCRF','Scarfe',-346),('ESB','Earth Sciences',-462),('FORW','Frank Forward',-565),('BARN','The Barn',-625),('MCML','MacMillan',-711),('LAX','Landscape Annex',-779),('THR3','Selkirk',-914),('OBCC','Old Barn',-1019)]:tag(code,name,gy,-1)
        for code,name,gy in [('BUCH','Buchanan',160),('CLCK','Clock Tower',36),('IBLC','IKB · 西门待复核' if revision>=68 else 'IKB · 西门已核验',-21),('IRSC','Dialogue Centre',-76),('HENN','Hennings',-132),('HEBB','Hebb',-187),('CHEM','Chemistry',-244),('BIOL','Biological Sciences',-356),('AERL','AERL',-432),('BETY','Beaty Museum',-505),('KAIS','Fred Kaiser',-581),('ESC','Engineering Centre',-635),('MCLD','MacLeod',-695),('ICCS','ICCS',-772),('FSC','Forest Sciences',-853),('THR2','Monashee',-941),('NINE','Nine on the Park',-998)]:tag(code,name,gy,1)
    sx=x0+wd-63;sy=y0+59
    add(f'<circle cx="{sx}" cy="{sy}" r="40" fill="#fafaf6" opacity=".94"/>')
    add(f'<g transform="translate({sx} {sy}) rotate({28 if idx else 0})"><path fill="{ink}" d="M0 -13 L12 23 L0 14 L-12 23Z"/>')
    text(0,-17,'N',15,ink,700,'middle','Arial')
    add('</g>')
    n=100 if idx else 500;sx=x0+wd-198 if idx else x0+38;sy=y0+ht-40
    rect(sx-18,sy-35,n*scale+96,57,'#fdfdf9',9,'opacity=".94"')
    line(sx,sy,sx+n*scale,sy,ink,5)
    for pos in (sx,sx+n*scale):line(pos,sy,pos,sy-10,ink,3)
    text(sx+n*scale+13,sy+3,f'{n} m',17,ink,700,font='Arial')
    add('</g>')
text(66,1451,'深绿线表示旧版实走路线。橙色楼栋的精修外景和新台阶仍待复核。' if revision>=68 else '浅绿线标出图书馆花园已核验的立面，深绿线为实走路线。橙色楼栋仍有立面待核实。',24,ink)
text(66,1501,'数据来源  UBC Vancouver GIS    /    EPSG 32610    ·    Blender 4.5    /    Godot 4.8',19,sub)
text(2094,1453,f'{len(active)} 栋制作中   /   {len(complete)} 栋已核验',31,ink,700,'end')
text(2094,1502,f'楼表共 {len(inv)} 栋    ·    地形 {len(sectors)} 块',20,sub,400,'end')
add('</svg>')
png=resvg_py.svg_to_bytes(svg_string=''.join(svg),width=W,height=H)
out=doc/'Campus_Progress.png'
out.write_bytes(png)
print(revision,len(inv),len(fronts),len(paths),len(png),land.bounds)
