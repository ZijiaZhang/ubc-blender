"""DP25013 planned amenity podium, Dining Court and South Street loading.

LMPP's western survey edge is the colonnade. Set the glazed enclosure back
inside this line, leave the arcade open, and retain the three adjoining IDs.
"""
from math import cos, sin, pi
import random

import bpy
from mathutils import Vector, Matrix
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_LowerTower import SCANS, STATUS


VIEWS = ('LowerPodiumNorth','LowerPodiumLane')
POINTS = [(-426.018,-336.092),(-396.868,-336.047),(-396.836,-363.665),
          (-410.588,-363.607),(-410.648,-399.250),(-428.083,-399.289),
          (-427.990,-383.092),(-425.755,-383.101)]


def finishes(prefix):
    """Use the tower's material library, including the same wood and concrete scans."""
    def use(name,tile=1.):
        key = prefix+'_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tower(name):
        label = 'Lower tower | '+name
        tile = 1.
        if label in SCANS:
            tile = 2.192 if 'wood' in SCANS[label][0] else 3.466
        return use(label,tile)

    colours = [tower(k) for k in ('Piers','Plinth','Cap','Paving','Soffit',
               'Bronze','Taupe','Stone','Screen','Satin glass','Shop glass')]
    return (*colours,use('Garden | Aluminium'),use('IBLC | Shadow'),
            [use('Street | Reflected daylight '+str(j)) for j in range(5)])


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    shell, = [o for o in scene.objects if o.name.startswith('BLD_LMPP_')]
    assert shell['uid']=='VBL10469'
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Lower Mall amenities','LowerPodiumMall')
    col['source'] = 'UBC VBL10469, DP25013 A101, A102, A114, A202, A206 and A211'
    col['construction_status'] = STATUS
    p = [Vector(v) for v in POINTS]
    east,south,west = [span(p[(i+1)%8],p[i]) for i in (1,4,7)]
    hull,cap,plant,glazing,frames,posts,entry,soffit,loading,paving,cafe = [
        Form() for _ in range(11)]
    pier,plinth,roof,pave,timber,bronze,taupe,stone,pearl,frost,dark,al,shadow,sky = (
        finishes('lowerpodium'))
    rng = random.Random(10469)
    doors = {}
    metrics = dict(glass_lights=0,columns=0,tables=0,chairs=0)

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    # Set out the west wall behind the line of freestanding columns. The
    # single-storey staff room fills the short step next to Building 3.
    inset = 2.982
    q = p.copy()
    q[0] = west.p(-inset,0,0).xy
    q[7] = west.p(-inset,west.span,0).xy
    staff = span(q[7],q[6])
    back = span(q[0],q[7])
    load_start = (q[7]-q[6]).length
    high = south.p(0,load_start,0).xy
    core = q[:5]+[high,q[7]]
    prism(hull,core[::-1],78.231,86.475,shadow)
    prism(hull,[q[5],high,q[7],q[6]],78.231,83.556,shadow)
    prism(cap,[q[5],high,q[7],q[6]],83.556,83.948,roof)
    prism(cap,[p[0],p[7],q[7],high,p[4],p[3],p[2],p[1]],86.441,86.963,roof)
    for w in (east,west,span(q[7],high)):
        w.box(cap,.042,w.span/2,86.768,.181,w.span,.513,pier)
        w.box(cap,.045,w.span/2,87.06,.242,w.span,.073,al)
    staff.box(cap,.023,staff.span/2,83.711,.173,staff.span,.481,pier)
    staff.box(cap,.032,staff.span/2,83.978,.235,staff.span,.079,al)
    blind = span(q[7],high)
    for j in range(9):
        blind.box(frames,.061,blind.span*(j+.5)/9,85.204,.139,blind.span/9-.027,2.555,stone)
    # A114 gives the low equipment block immediately beside the high-rise.
    # Smaller boxes and the visible inlet grilles are an elevation estimate.
    for x,y,a,b,h in [(-407.913,-358.91,5.42,9.169,2.737),
                      (-416.081,-341.84,2.626,2.657,2.28),
                      (-416.081,-353.54,2.626,2.657,2.28),
                      (-415.811,-375.075,3.61,2.97,1.244)]:
        plant.box((x,y,86.964+h/2),(a,b,h),pearl)
        plant.box((x,y,86.986+h),(a+.128,b+.128,.09),al)
        for side in (-1,1):
            plant.box((x+side*a/2,y,86.953+h/2),(.093,b*.77,h*.724),shadow)
            for k in range(12):
                plant.box((x+side*(a/2+.055),y,86.963+h*(.17+k*.06)),
                          (.109,b*.775,h*.028),stone)

    def column(w,u,depth=.024):
        w.box(posts,depth,u,83.031,.456,.366,6.979,pier)
        w.box(posts,depth,u,79.797,.474,.397,.592,plinth)
        w.box(posts,depth,u,86.273,.538,.442,.402,pier)
        metrics['columns'] += 1

    def entrance(w,u,name):
        pos = w.p(.197,u,0)
        z = max(79.8,grade(pos.x,pos.y)+.034)
        doors[name] = [round(v,3) for v in (pos.x,pos.y,z)]
        for side in (-1,1):
            c = u+side*.487
            w.sheet(entry,.192,c-.473,c+.473,z,z+2.533,dark)
            for j in (-.446,.446):
                w.box(entry,.203,c+j,z+1.261,.102,.068,2.514,bronze)
            for offset,h in ((.095,.189),(1.046,.056),(2.48,.111)):
                w.box(entry,.214,c,z+offset,.106,.926,h,bronze)
            for offset in (.876,1.439):
                w.box(entry,.278,u+side*.136,z+offset,.131,.032,.033,al)
            entry.stem(w.p(.33,u+side*.136,z+.788),w.p(.33,u+side*.136,z+1.523),
                       .018,.018,al,8)
        w.box(entry,.219,u,z+2.594,.265,2.108,.139,bronze)
        w.box(entry,.225,u,z+.011,.396,2.067,.034,al)
        w.box(entry,.191,u+1.127,z+1.17,.077,.139,.266,taupe)
        w.box(entry,.237,u+1.127,z+1.185,.034,.071,.091,shadow)

    def lights(w,l,r,count,top=True,door=None):
        x = (l+r)/2
        width = r-l
        w.box(frames,.104,x,79.704,.229,width,.665,plinth)
        w.box(frames,.113,x,83.795,.222,width,.319,taupe)
        rows = [(80.019,83.646)]
        if top:
            rows.append((83.931,86.45))
        for lo,hi in rows:
            for k in range(count):
                a,b = l+width*k/count,l+width*(k+1)/count
                mat = rng.choice([frost,dark,sky[1],sky[2],sky[3]])
                w.sheet(glazing,.069,a,b,lo,hi,mat)
                metrics['glass_lights'] += 1
            for j in range(count+1):
                u = l+j*width/count
                lower = 82.599 if door and lo<83 and abs(u-x)<.984 else lo
                w.box(frames,.09,u,(lower+hi)*.5,.137,.082,hi-lower,bronze)
            for h in (lo+.046,hi-.048):
                w.box(frames,.098,x,h,.162,width,.099,bronze)
        if door:
            entrance(w,x,door)

    # Five tripartite bays on Lower Mall, facing the 22-storey tower's porch.
    for i in range(6):
        column(east,i*east.span/5,.245)
        if i<5:
            a,b = east.span*i/5,east.span*(i+1)/5
            lights(east,a+.111,b-.111,3)
            east.box(posts,.197,(a+b)/2,86.436,.582,b-a,.105,pier)
            for t in range(9):
                east.box(soffit,.104+t*.046,(a+b)/2,86.369,.037,b-a-.271,.057,timber)

    # Arcade faces the dining court. Last solid bay screens the service end.
    divs = [0,5.19,11.201,17.225,23.213,28.59,32.592,36.448,41.257,west.span]
    for i,u in enumerate(divs):
        column(west,u,-.126)
        if i==len(divs)-1:
            continue
        b = divs[i+1]
        c = (u+b)*.5
        width = b-u
        west.box(posts,-inset/2,u,86.323,inset+.176,.256,.358,pier)
        west.box(posts,-.171,c,86.366,.501,width,.256,pier)
        for k in range(27):
            west.box(soffit,-inset+.092+k*.102,c,86.382,.088,width-.183,.168,timber)
        for k in (-.869,.869):
            west.box(soffit,-1.543,c+k,86.284,.203,.202,.04,bronze)
            west.box(soffit,-1.543,c+k,86.255,.126,.126,.035,pearl)
        if i<8:
            name = {2:'Dining patio',7:'Shared amenities'}.get(i)
            lights(back,u+.046,b-.046,3 if i<5 else 2,door=name)
        else:
            for j in range(3):
                back.box(frames,.089,u+width*(j+.5)/3,83.091,.221,width/3-.022,6.803,stone)
    lights(staff,.05,staff.span-.048,2,False)
    lights(south,.026,load_start-.094,2,False)
    south.box(cap,.086,load_start/2,83.736,.339,load_start,.425,pier)
    # South Street loading bay. Leave the two smaller apertures on LMP2 alone.
    a,b = load_start,south.span
    c = (a+b)/2
    south.box(loading,.186,c,86.565,.628,b-a,.727,pier)
    south.box(loading,.145,c,83.047,.217,b-a-.61,6.261,taupe)
    for u in (a+.104,b-.167):
        column(south,u,.237)
    for i in range(47):
        south.box(loading,.229,c,79.913+i*.132,.157,b-a-.992,.118,stone)
    for u in (a+.465,b-.465):
        south.box(loading,.298,u,83.045,.239,.156,6.221,al)
    for j in range(5):
        south.box(loading,.423,a+1.06+j*(b-a-2.12)/4,86.112,.163,.445,.139,bronze)
        south.box(loading,.513,a+1.06+j*(b-a-2.12)/4,86.091,.032,.287,.079,pearl)

    # A114 indicates four outdoor cafe groups alongside the covered route.
    # Keep all chairs to the court side of the posts. No interior furnishings.
    for u in (10.129,13.339,19.412,26.466):
        centre = west.p(1.453,u,0)
        x,y = centre.xy
        z = grade(x,y)+.042
        cafe.stem((x,y,z),(x,y,z+.038),.273,.271,bronze,16)
        cafe.stem((x,y,z),(x,y,z+.707),.049,.047,bronze,12)
        cafe.stem((x,y,z+.695),(x,y,z+.752),.418,.407,timber,24)
        metrics['tables'] += 1
        for j in range(4):
            angle = (j+.5)*pi/2+rng.uniform(-.094,.094)
            X,Y = x+cos(angle)*.757,y+sin(angle)*.757
            A = Matrix.Rotation(angle,3,'Z')
            origin = Vector((X,Y,grade(X,Y)+.036))
            for t in (-.174,.174):
                for v in (-.164,.164):
                    cafe.box(origin+A@Vector((t,v,.212)),(.032,.032,.427),bronze,A)
                cafe.box(origin+A@Vector((.194,t,.598)),(.034,.031,.361),bronze,A)
            for i in range(5):
                cafe.box(origin+A@Vector((i*.082-.164,0,.439)),(.075,.421,.034),timber,A)
            for i in range(3):
                cafe.box(origin+A@Vector((.208,0,.603+i*.076)),(.038,.425,.062),timber,A)
            metrics['chairs'] += 1

    for i in range(72):
        u,v = i*west.span/72,(i+1)*west.span/72
        for j in range(9):
            d = -2.893+j*.65
            vs = []
            for a,b in ((d,u+.005),(d+.637,u+.005),(d+.637,v-.005),(d,v-.005)):
                pt = west.p(a,b,0)
                vs.append((pt.x,pt.y,grade(pt.x,pt.y)+.03))
            paving.add(vs,[(0,1,2),(0,2,3)],pave)

    for f,title in [(hull,'Glass enclosure'),(posts,'Colonnade'),(cap,'Flat roofs'),
                    (plant,'Air plant'),(glazing,'Windows'),(frames,'Frames'),(entry,'Doors'),
                    (soffit,'Timber soffits'),(loading,'Delivery shutter'),
                    (paving,'Arcade path'),(cafe,'Cafe terrace')]:
        ob = gm.asset(col,'Planned LMPP | '+title,f,origin=np.mean(f.v,axis=0))
        ob.parent = frame
        ob['construction_status'] = STATUS
        if f in (hull,posts):
            ob['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-434.843,-343.327,(-425.008,-357.892,83.636),21.765),
        (VIEWS[1],-424.728,-411.242,(-416.797,-399.332,83.973),23.448)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10469',construction_status=STATUS,testing='pending',
                levels=2,cameras=list(VIEWS),design_doors=doors,
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
