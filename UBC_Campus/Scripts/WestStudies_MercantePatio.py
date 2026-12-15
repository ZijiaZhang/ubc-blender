"""Ponderosa Commons West. Movable patio furnishings at Mercante.

Use the existing ArbutusMall storefront, canopy and terrain. Do not span the
walk on route 3772 or the stair approaches at either end. Pedestrian and
planting references here are zero-based GIS file indices.
"""
from math import cos, sin, pi, tau
from random import Random
import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span
from WestStudies_Audain import palette, SCANS


MODULE = 'MercantePatio'
VIEWS = ('MercanteTables','MercanteApproach')
UID = 'VBL10310'


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'632 | Ponderosa Commons · Mercante patio',MODULE)
    col['source'] = 'VBL10310 / VSBL10095, UBC Planning Ponderosa 2014, Google Aug 2024 NB3ReG0DQ967HBfajDZjNg'
    col['retains'] = 'ArbutusMall, UniversityWestWalk'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,seal,white,navy = palette('Mercante')
    rng = Random(10310280)
    def coat(title,rgb,rough,metal):
        name = 'Mercante | '+title
        gm.basic(name,rgb,rough,metal,name)
        return name
    iron = coat('Cast pedestal',(.038,.043,.049),.451,.619)
    rail = coat('Frame',(.088,.092,.094),.278,.522)
    basalt = coat('Charcoal tabletop',(.061,.065,.073),.347,.157)
    fabric = coat('Seat weave',(.107,.113,.127),.696,.017)
    red = coat('Scarlet canvas',(.617,.039,.054),.713,.012)
    sun = coat('Sunlit gores',(.693,.064,.078),.627,.008)
    thread = coat('Binding',(.376,.026,.044),.653,.047)
    leaf = coat('Lime glass',(.253,.568,.028),.142,.412)
    berry = coat('Magenta jamb',(.451,.019,.142),.21,.391)
    tea = coat('Glazed cup',(.759,.656,.454),.288,.077)
    cafe = coat('Espresso',(.066,.023,.013),.124,.026)
    tables,chairs,frames,linen,spokes,dishes,panels = [Form() for _ in range(7)]
    counts = dict(tables=0,chairs=0,parasols=0,colliders=0)
    def floor(x,y):
        return tin(*(world@Vector((x,y,0))).xy)
    def at(x,y):
        return Vector((x,y,floor(x,y)))
    up = Vector((0,0,1))
    def rod(f,q,z,h,r,R,m,n=12):
        f.stem(q+up*z,q+up*h,r,R,m,n)
    def block(p,size,angle=0):
        counts['colliders'] += 1
        obj = bpy.data.objects.new('Mercante | Furniture '+str(counts['colliders']),None)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = p
        obj.empty_display_size = .025
        obj.rotation_euler.z = angle
        obj['collider'] = 'box'
        obj['size_m'] = list(size)

    def seat(x,y,angle,stack=1):
        base = at(x,y)
        rot = Matrix.Rotation(angle,3,'Z')
        for level in range(stack):
            counts['chairs'] += 1
            opt = base + rot@Vector((0,.035*level,.068*level))
            def pt(a,b,h):
                return opt+rot@Vector((a,b,h))
            for s in (-1,1):
                for f in (-1,1):
                    p = pt(s*.221,f*.207,.007)
                    if not level:
                        p.z = floor(p.x,p.y)+.003
                    q = pt(s*.207,f*.166,.436)
                    frames.stem(p,q,.011,.014,rail,8)
                    frames.stem(p,p+up*.026,.015,.014,black,7)
                frames.stem(pt(s*.206,.161,.414),pt(s*.222,.253,.836),.014,.015,rail,8)
                frames.stem(pt(s*.211,-.193,.421),pt(s*.211,.173,.421),.012,.012,iron,7)
            chairs.box(pt(0,0,.441),(.439,.408,.033),fabric,rot)
            frames.stem(pt(-.205,-.203,.432),pt(.205,-.203,.432),.015,.015,iron,8)
            # A curved sling with three horizontal rolled hems. Arc and rake
            # are independent, leaving open space under each back.
            def rim(t,h):
                return pt(t*(.206+.017*(h-.47)/.362),
                          .172+.217*(h-.469)+.037*(1-t*t),h)
            for j in range(6):
                a,b = -1+j/3,-1+(j+1)/3
                pts = [rim(t,h) for t,h in ((a,.484),(b,.484),(b,.824),(a,.824))]
                chairs.add(pts,[(0,1,2),(0,2,3),(2,1,0),(3,2,0)],fabric)
                for h in (.485,.802,.827):
                    frames.stem(rim(a,h),rim(b,h),.009,.009,rail,7)
        block(base+up*(.313+.034*(stack-1)),(.437,.419,.653+.068*(stack-1)),angle)

    def parasol(x,y):
        p = at(x,y)
        counts['parasols'] += 1
        for a,b,r,R,m in ((-.039,.048,.296,.307,iron),(.048,.086,.307,.239,rail),
                            (.086,.39,.064,.044,iron),(.378,2.538,.025,.021,al),
                            (1.926,1.987,.047,.046,seal),(2.539,2.615,.039,.023,al)):
            rod(spokes,p,a,b,r,R,m,20)
        def xy(k,t,h):
            a = k*tau/8+.17
            return p+Vector((t*cos(a),t*sin(a),h))
        for i in range(8):
            centre = p+up*2.577
            ends = [xy(k,1.317,2.128) for k in (i,i+1)]
            internal = [xy(k,.551,2.451) for k in (i,i+1)]
            for j in range(3):
                def edge(t):
                    a = ends[0].lerp(ends[1],t)-up*.037*sin(pi*t)
                    b = internal[0].lerp(internal[1],t)-up*.022*sin(pi*t)
                    return a,b
                A,B = edge(j/3)
                D,C = edge((j+1)/3)
                mat = sun if i in (0,2,3,7) else red
                linen.add([centre,B,A,D,C],[(0,1,4),(1,2,3),(1,3,4),
                                            (4,1,0),(3,2,1),(4,3,1)],mat)
                linen.add([A,D,D-up*.023,A-up*.023],[(0,1,2,3),(3,2,1,0)],thread)
            spokes.stem(p+up*2.505,ends[0]-up*.015,.014,.011,al,7)
            spokes.stem(p+up*1.969,xy(i,.606,2.318),.012,.01,rail,7)
            linen.stem(centre,internal[0],.006,.006,thread,6)
            linen.stem(internal[0],ends[0],.006,.006,thread,6)

    def table(x,y,occupied):
        p = at(x,y)
        counts['tables'] += 1
        for a,b,r,R,m in ((.064,.119,.078,.061,iron),(.112,.653,.051,.044,iron),
                           (.648,.701,.051,.162,rail)):
            rod(tables,p,a,b,r,R,m,24 if r>.14 else 12)
        yaw = rng.uniform(-.097,.097)
        r = Matrix.Rotation(yaw,3,'Z')
        for j in range(4):
            direction = Vector((cos(yaw+pi/4+j*pi/2),sin(yaw+pi/4+j*pi/2),0))
            path = [p+direction*t+up*h for t,h in
                    ((.039,.112),(.093,.116),(.171,.097),(.238,.066),(.285,.021))]
            path[-1].z = floor(*path[-1].xy)+.012
            for a,b in zip(path,path[1:]):
                tables.stem(a,b,.021,.019,iron,8)
            rod(tables,path[-1],-.018,.014,.027,.025,rail,9)
        tables.box(p+up*.718,(.651,.658,.044),iron,r)
        tables.box(p+up*.748,(.693,.699,.018),basalt,r)
        block(p+up*.427,(.619,.619,.722))
        if occupied:
            # Two settings leave the centre and a clear quadrant free.
            for s in (-1,1):
                q = p+Vector((.08*s,.171*s,.757))
                for a,b,r,R,m in ((.001,.014,.061,.082,white),(.014,.018,.083,.084,white),
                                   (.018,.033,.031,.034,tea),(.033,.11,.034,.048,tea),
                                   (.11,.114,.049,.049,white),(.114,.115,.043,.043,cafe)):
                    rod(dishes,q,a,b,r,R,m,14)
                for j in range(6):
                    def handle(v):
                        return q+Vector((s*(.035+.029*sin(v)),0,.068+.026*cos(v)))
                    dishes.stem(handle(j*pi/6),handle((j+1)*pi/6),.005,.005,white,6)
            dishes.box(p+Vector((-.164,.039,.761)),(.119,.173,.007),pale[1],
                       Matrix.Rotation(.361,3,'Z'))

    # The patio lies in the notch of UBC pedestrian paving 583 south of
    # bed 2231. Leave clearance around the surveyed London plane, tree 4215.
    for i,(x,y) in enumerate(((-278.473,-299.769),(-280.361,-299.887),
                               (-282.237,-299.923),(-284.195,-299.851))):
        table(x,y,i in (0,3))
        for side in (-1,1):
            offset = rng.uniform(-.053,.067)
            seat(x+offset,y+side*.59,(pi if side<0 else 0)+rng.uniform(-.16,.16))
    seat(-281.302,-299.227,.214,6)
    seat(-281.253,-300.021,-.146,6)
    # Summer furnishings in the university's patio photograph. Floor-fixed
    # bases stand beside tables, outside the central aisle.
    parasol(-277.907,-299.158)
    parasol(-280.903,-298.742)
    # Two small pairs against the window wall, west of the active entry.
    for i,x in enumerate((-278.839,-282.163)):
        y = -303.878+i*.116
        table(x,y,i==1)
        for side in (-1,1):
            seat(x+side*.581,y+rng.uniform(-.084,.092),-side*pi/2+rng.uniform(-.094,.107))

    # Lime glass return outside the eastern jamb. The v029 glazing and
    # triple door, cedar canopy and residential lettering remain intact.
    w = span((-273.477,-304.953),(-274.131,-304.953))
    z = floor(-273.895,-304.781)
    h = 88.538
    w.box(panels,.033,w.span/2,(z+h)/2,.103,w.span,h-z,leaf)
    w.box(panels,.106,.107,(z+h)/2,.048,.116,h-z-.068,berry)
    for u in (.032,w.span-.032):
        w.box(panels,.082,u,(z+h)/2,.085,.043,h-z,rail)
    for H in (z+.065,z+2.481,h-.046):
        w.box(panels,.093,w.span/2,H,.089,w.span-.051,.059,seal)
    side = span((-274.484,-305.842),(-273.477,-304.953))
    side.box(panels,.009,side.span/2,(z+h)/2,.11,side.span,h-z,leaf)
    for u in (.081,.688):
        side.box(panels,.071,u,(z+h)/2,.072,.04,h-z,rail)
    for f,label in ((tables,'Pedestal tables'),(chairs,'Slings'),(frames,'Tubular frames'),
                    (linen,'Summer parasols'),(spokes,'Parasol hardware'),
                    (dishes,'Espresso settings'),(panels,'Lime corner')):
        obj = gm.asset(col,'Mercante | '+label,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        obj['uid_source'] = UID
    for label,x,y,X,Y,H,lens in ((VIEWS[0],-285.069,-301.649,-279.942,-299.857,1.184,24.21),
                                 (VIEWS[1],-272.223,-301.059,-281.361,-302.051,1.623,23.07)):
        camera(col,label,(x,y,floor(x,y)+1.639),(X,Y,floor(X,Y)+H),lens).parent = frame
    return dict(uid=UID,meshes=7,cameras=list(VIEWS),testing='pending',**counts)
