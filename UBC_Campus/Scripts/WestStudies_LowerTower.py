"""2145 Lower Mall. Planned construction, DP25013 Building 2, exterior only.

The GIS record describes an unoccupied site under construction. A101, A114,
A201, A202, A206, A211, A301 and A302 are design references, not as-built
evidence. Keep LMPP separate along the north and west sides of the podium.
"""
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism


VIEWS = ('LowerTowerEast','LowerTowerApproach')
STATUS = 'Planned construction | DP25013 design | UnderConstruction | Unoccupied'
POINTS = [(-394.478,-363.655),(-394.408,-399.158),(-410.648,-399.250),(-410.588,-363.607)]
SCANS = {
    'Lower tower | '+name: ('Architecture/'+source+'_base.jpg',list(rgb))
    for source,palette in [
        ('concrete_wall_007',{'Cream':(1.61,1.396,1.209),'Sand':(1.52,1.262,1.068),
                              'Pearl':(1.566,1.351,1.171),'Piers':(1.682,1.527,1.388),
                              'Plinth':(.666,.629,.621),'Cap':(.72,.712,.748),
                              'Paving':(1.18,1.157,1.125)}),
        ('fine_grained_wood',{'Soffit':(3.023,1.752,.824)})]
    for name,rgb in palette.items()}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    shell, = [o for o in scene.objects if o.name.startswith('BLD_LMP2_')]
    assert shell['uid']=='VBL10466'
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Lower Mall Tower 2','LowerTowerMall')
    col['source'] = 'UBC VBL10466 and DP25013, Ryder Architecture and 3XN, April 2025'
    col['construction_status'] = STATUS
    p = [Vector(q) for q in POINTS]
    east,south,west,north = [span(p[(j+1)%4],p[j]) for j in range(4)]
    rng = random.Random(10466)
    hull,screen,cladding,fascia,glass,metal,podium,entry,apron = [Form() for _ in range(9)]
    base,amenity,third,roof = 79.8,83.8,86.8,145.8
    metrics = dict(residential_windows=0,paired_panels=0,flutes=0)
    doors = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def use(label,tile=1.):
        key = 'lowertower_'+label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = tile
        return key

    def tint(label):
        name = 'Lower tower | '+label
        file,rgb = SCANS[name]
        wood = 'wood' in file
        m = bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
        m.name = name
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(name,2.192 if wood else 3.466)

    def finish(label,rgb,rough=.361,metalness=.216):
        key = 'lowertower_'+label
        gm.basic(key,rgb,rough,metalness,'Lower tower | '+label)
        return key

    terracotta = [tint(n) for n in ('Cream','Sand','Pearl')]
    pier,plinth,cap,pave,timber = [tint(n) for n in ('Piers','Plinth','Cap','Paving','Soffit')]
    black = use('IBLC | Shadow')
    aluminium = use('Garden | Aluminium')
    glass_set = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    bronze = finish('Bronze',(.086,.064,.056),.351,.545)
    enamel = finish('Taupe',(.196,.163,.141),.303,.442)
    stone = finish('Stone',(.503,.472,.453),.465,.184)
    reveal = finish('Shade',(.126,.105,.093))
    reed = finish('Reeding',(.406,.335,.244),.535,.085)
    pearl = finish('Screen',(.626,.618,.602),.418,.35)
    frost = finish('Satin glass',(.221,.226,.257),.221,.271)
    dark_glass = finish('Shop glass',(.115,.122,.126),.203,.322)
    # One unbroken shell. The visible 7 m street frame wraps onto South Street.
    prism(hull,p[::-1],78.11,roof,black)
    prism(screen,p[::-1],roof,roof+.055,cap)
    for w in (east,south,west,north):
        w.box(screen,.026,w.span/2,roof+.208,.19,w.span,.427,pier)
        w.box(screen,.036,w.span/2,roof+.446,.23,w.span,.052,aluminium)

    # Mechanical screen sits 3 m back from each end and 2 m back along the
    # sides. Two small offset projections follow A114's jogged roof outline.
    x0,x1 = -408.619,-396.467
    y0,y1 = -396.197,-366.636
    top = [(x0,y0),(x1,y0),(x1,-391.47),(-394.535,-391.47),
           (-394.535,-387.51),(x1,-387.51),(x1,y1),(x0,y1),
           (x0,-375.88),(-410.508,-375.88),(-410.508,-390.91),(x0,-390.91)]
    prism(screen,top,roof+.048,roof+3.94,pearl)
    prism(screen,top,roof+3.94,roof+4,stone)
    for a,b in zip(top,top[1:]+top[:1]):
        w = span(a,b)
        n = max(1,round(w.span/1.103))
        for k in range(n):
            w.box(screen,.009,k*w.span/n,roof+2,.023,.022,3.847,stone)
        w.box(screen,.035,w.span/2,roof+3.965,.091,w.span,.068,aluminium)
        if w.span>10:
            w.box(screen,.021,w.span*.5,roof+1.94,.076,5.419,2.08,black)
            for j in range(22):
                w.box(screen,.092,w.span*.5,roof+.948+j*.094,.127,5.47,.047,stone)

    # A202. Six narrow rooms, a wider bay over the lobby, then two standard
    # bays. Glass swaps halves every two floors. Each half has two lights
    # separated by a bronze slab cover, with narrow operable side panels.
    pitch = [3.806]*6+[4.763,3.795,4.086]

    def stations(w,widths):
        return [w.span*sum(widths[:k])/sum(widths) for k in range(len(widths)+1)]

    for face,w in enumerate((east,south,west,north)):
        widths = [pitch,[4]*4,pitch[::-1],[4]*4][face]
        limits = stations(w,widths)
        for k in range(10):
            z = third+5.8*k
            joint = z+2.9
            end = roof+.386 if k==9 else z+5.8
            first = k%2==0
            for a,b in zip(limits,limits[1:]):
                half = (a+b)/2
                l,r = (a,half) if first else (half,b)
                m,n = (half,b) if first else (a,half)
                wide = r-l
                centre = (l+r)/2
                # Deep, vertically fluted panels run beyond the paired windows.
                # The bevel on each shallow reed catches light at a grazing angle.
                panel = rng.choice(terracotta)
                low = z if not k else z-.382
                edge = end if k==9 else end+.382
                w.box(cladding,.137,(m+n)/2,(low+edge)/2,.31,n-m-.027,edge-low-.021,panel)
                ribs = round((n-m)/.143)
                for j in range(ribs):
                    v = m+(j+.5)*(n-m)/ribs
                    pts = [w.p(d,u,h) for h in (low+.034,edge-.034)
                           for d,u in ((.292,v-.015),(.307,v),(.292,v+.015))]
                    cladding.add(pts,[(0,1,4,3),(1,2,5,4)],reed)
                metrics['flutes'] += ribs
                metrics['paired_panels'] += 1
                zlo = z+.45
                zhi = end-(1.042 if k==9 else .45)
                w.box(fascia,.042,centre,joint,.127,wide,.941,enamel)
                w.box(fascia,.131,centre,zlo-.043,.286,wide,.087,bronze)
                w.box(fascia,.139,centre,zhi+.042,.303,wide,.084,reveal)
                if k==9:
                    w.box(fascia,.132,centre,(zhi+end)/2,.297,wide,end-zhi,panel)
                if k==0:
                    w.box(fascia,.117,centre,z+.201,.269,wide,.402,panel)
                for lo,hi in ((zlo,joint-.47),(joint+.47,zhi)):
                    seam = l+.562 if first else r-.562
                    pane = rng.choice(glass_set)
                    w.sheet(glass,.048,l+.02,r-.02,lo,hi,pane)
                    for u in (l+.028,seam,r-.028):
                        w.box(metal,.082,u,(lo+hi)/2,.107,.054,hi-lo,bronze)
                    for h in (lo+.031,hi-.031):
                        w.box(metal,.084,centre,h,.111,wide,.063,bronze)
                    w.box(metal,.093,l+.277 if first else r-.277,lo+.552,
                          .102,.557,.047,bronze)
                    metrics['residential_windows'] += 1

    def door(w,u,width,count,label):
        p0 = w.p(.2,u,base)
        z = max(base,grade(p0.x,p0.y)+.025)
        doors[label] = [round(c,3) for c in (p0.x,p0.y,z)]
        for i in range(count):
            a = u-width/2+i*width/count
            b = a+width/count
            w.sheet(entry,.188,a,b,z,z+2.48,rng.choice(glass_set))
            for y in (a+.031,b-.031):
                w.box(entry,.206,y,z+1.24,.084,.062,2.48,aluminium)
            for h in (.122,1.026,2.43):
                w.box(entry,.207,(a+b)/2,z+h,.083,b-a-.102,
                      .238 if h<.2 else .101,bronze)
            pull = b-.114 if i==0 else a+.114
            for h in (.896,1.436):
                w.box(entry,.277,pull,z+h,.136,.031,.031,aluminium)
            entry.stem(w.p(.338,pull,z+.823),w.p(.338,pull,z+1.512),
                       .018,.018,aluminium,8)
        w.box(entry,.243,u,z+2.515,.264,width+.167,.124,bronze)
        w.box(entry,.232,u,z+.006,.374,width+.073,.036,aluminium)
        w.box(entry,.243,u+width/2+.132,z+1.17,.057,.107,.194,black)
        w.box(entry,.277,u+width/2+.132,z+1.197,.018,.072,.018,pearl)

    def post(w,u):
        w.box(podium,.281,u,83.035,.655,.34,7.018,pier)
        w.box(podium,.278,u,79.8,.682,.38,.466,plinth)
        w.box(podium,.446,u,86.32,.343,.388,.566,pier)

    east_bays = stations(east,pitch)
    for u in east_bays:
        post(east,u)
    for i,(a,b) in enumerate(zip(east_bays,east_bays[1:])):
        c = (a+b)/2
        width = b-a-.295
        east.box(podium,.257,c,86.607,.718,b-a,.386,pier)
        east.box(podium,.278,c,amenity,.576,width,.398,enamel)
        east.box(podium,.148,c,base-.124,.329,width,.547,plinth)
        for lo,hi in ((base,amenity-.172),(amenity+.18,86.413)):
            for u,v in ((a+.131,c),(c,b-.131)):
                east.sheet(glass,.096,u,v,lo,hi,rng.choice((dark_glass,frost,glass_set[2])))
            for u in (a+.204,c,b-.204):
                if lo==base and i==6 and u==c:
                    continue
                east.box(podium,.126,u,(lo+hi)/2,.119,.077,hi-lo,bronze)
            for h in (lo+.056,hi-.059):
                east.box(podium,.133,c,h,.137,width,.119,bronze)
        for j in range(9):
            east.box(entry,.186+.048*j,c,86.384,.042,width-.064,.078,timber)
        if i in (6,8):
            east.box(entry,.443,c,86.272,.083,width-.168,.073,aluminium)
            east.box(entry,.443,c,86.235,.037,width-.198,.036,pearl)
            if i==6:
                door(east,c,1.915,2,'Residence')
                east.box(entry,.128,c,82.991,.117,.08,.997,bronze)
            else:
                door(east,c-.798,.924,1,'Stair')
    north.box(podium,.067,1.153,83.1,.163,2.34,6.938,enamel)
    north.sheet(glass,.162,.11,2.267,base,86.36,frost)
    north.box(podium,.213,1.19,amenity,.418,2.324,.281,bronze)
    north.box(podium,.194,1.187,86.603,.509,2.378,.386,pier)
    post(north,2.294)

    # A206. One loading shutter lies inside this footprint. The adjacent
    # oversized industrial opening belongs to LMPP's separate service wing.
    ends = stations(south,[5.508,5.18,5.312])
    for u in ends[:-1]:
        post(south,u)
    for i,(a,b) in enumerate(zip(ends,ends[1:])):
        c = (a+b)/2
        south.box(podium,.199,c,86.554,.668,b-a,.492,pier)
        south.box(podium,.058,c,83.038,.13,b-a-.193,6.776,stone)
        if i==0:
            south.box(entry,.151,c,82.944,.071,b-a-.963,6.199,reveal)
            for k in range(44):
                south.box(entry,.208,c,79.909+.136*k,.109,b-a-1.063,.123,stone)
            for u in (a+.489,b-.489):
                south.box(entry,.267,u,82.954,.156,.182,6.164,aluminium)
        else:
            south.box(entry,.134,c,83.051,.038,.04,6.54,enamel)
            if i==1:
                south.box(entry,.167,a+1.326,81.326,.071,1.782,3.024,bronze)
                for k in range(22):
                    south.box(entry,.221,a+1.326,79.948+.134*k,.073,1.676,.117,stone)
    # Keep the local apron on the inherited grade. Do not extend the superseded
    # entrance path through the new tower footprint.
    for j in range(59):
        a,b = j*east.span/59,(j+1)*east.span/59
        for k in range(4):
            verts = []
            for d,u in ((.317+.645*k,a+.005),(.95+.645*k,a+.005),
                        (.95+.645*k,b-.005),(.317+.645*k,b-.005)):
                q = east.p(d,u,0)
                verts.append((q.x,q.y,grade(q.x,q.y)+.028))
            apron.add(verts,[(0,1,2),(0,2,3)],pave)

    for f,title in [(hull,'Shell'),(screen,'Mechanical screen'),(cladding,'Fluted pairs'),
                    (fascia,'Spandrels'),(glass,'Glazing'),(metal,'Casements'),
                    (podium,'Colonnade'),(entry,'Entrances and loading'),(apron,'Walk')]:
        obj = gm.asset(col,'Planned LMP2 | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        obj['construction_status'] = STATUS
        if f is hull:
            obj['collider'] = 'mesh'
    for name,x,y,target,lens in [
        (VIEWS[0],-374.253,-414.047,(-399.31,-382.762,104.885),15.86),
        (VIEWS[1],-383.284,-367.294,(-394.114,-374.529,86.287),20.06)]:
        camera(col,name,(x,y,grade(x,y)+1.642),target,lens).parent = frame
    return dict(uid='VBL10466',construction_status=STATUS,testing='pending',floors=22,
                roof_m=roof,screen_m=roof+4,cameras=list(VIEWS),design_doors=doors,
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
