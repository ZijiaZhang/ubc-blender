"""CIRS, 2260 West Mall. Four-storey UBC exterior with an open ground passage.

Retire BLD_CIRS and CIRS | Campus envelope. UBC GIS fixes the outside of the
upper wings. The architect's plan, satellite view, HRDEM and entrance rows
121, 122, 132, 250 fix the lower setbacks. All trim dimensions are estimates.
See Documentation/Research/WestStudies_CIRS.md for calibration.
"""
from math import cos, sin, pi, tau, atan2
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Mall_North import _mesh
from Maquette import Form
from WestStudies_MacMillan import Wall


VIEWS = ('CIRSWest', 'CIRSPassage')
SCANS = {
    'CIRS | ' + name: ('Architecture/' + source + '_base.jpg', list(tint))
    for source, finishes in [
        ('concrete_wall_007', {
            'Ivory': (1.65,1.66,1.67), 'Overhang': (.861,.857,.829),
            'Bluestone': (.412,.421,.437), 'Cinder': (.288,.312,.343),
            'Granite': (.575,.562,.534), 'Fresh concrete': (1.13,1.10,1.057)}),
        ('fine_grained_wood', {
            'Russet': (2.95,.887,.412), 'Weathered cedar': (2.63,.845,.433),
            'Sunward': (3.20,1.053,.523), 'Soffit': (2.63,1.59,.716)})
    ] for name, tint in finishes.items()
}


def span(a, b):
    return Wall((Vector(a), Vector(b)), 0)


def prism(form, pts, z0, z1, mat):
    """Closed counterclockwise shell for concave Godot collision."""
    n = len(pts)
    assert sum(a[0]*b[1] - a[1]*b[0] for a,b in zip(pts, pts[1:]+pts[:1])) > 0
    sides = [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    form.add([(x,y,z) for z in (z0,z1) for x,y in pts],
             [tuple(reversed(range(n))), tuple(range(n,2*n)), *sides], mat)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shell = next(o for o in scene.objects if o.name.startswith('BLD_CIRS_'))
    assert shell['uid'] == 'VBL10162'
    local = world.inverted() @ shell.matrix_world
    surveyed = [local@v.co for v in shell.data.vertices if (local@v.co).z > 100.]
    assert len(surveyed) == 19 and abs(surveyed[0].z-110.4143) < .002
    # Garden coordinates of UBC upper outline in counterclockwise order.
    # The two east exit recesses have additional depth on the ground floor.
    anchors = [(-221.159,-528.623),(-221.168,-517.841),(-255.336,-517.891),
               (-258.619,-528.548),(-258.260,-528.650),(-267.447,-558.445),
               (-221.208,-558.322),(-221.201,-547.564),(-221.758,-547.566),
               (-221.757,-545.223),(-221.129,-545.221),(-221.129,-544.226),
               (-220.765,-539.914),(-220.765,-535.652),(-220.849,-534.407),
               (-221.004,-533.345),(-221.328,-530.837),(-221.641,-530.832),
               (-221.642,-528.628)]
    p = [min(surveyed, key=lambda v: (v.xy-Vector(q)).length).xy for q in anchors]
    fit = max((v-Vector(q)).length for v,q in zip(p,anchors))
    assert fit < .002 and len(set(map(tuple,p))) == 19
    col = group(scene, 'West | CIRS and Sustainability Street', 'CIRSMall')
    col['source_uid'] = 'VBL10162'
    col['source'] = 'UBC GIS, Perkins + Will section and plan, PWL site photos, Google panos, HRDEM'
    tin = Grade(scene)
    rng = random.Random(10162)
    main, cap, panes, bands, profiles, frames = [Form() for _ in range(6)]
    vines, wire, grounds, props, slab = [Form() for _ in range(5)]
    leaves = ([], [], [])
    metrics = dict(awning_lights=0, solar_shades=0, glass_bays=0, paving=0, hoops=0)
    door_data = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def put(f, title, collision=False):
        o = gm.asset(col, 'CIRS | '+title, f, origin=np.mean(f.v,axis=0))
        o.parent = frame
        if collision:
            o['collider'] = 'mesh'
        return o

    def box(label, pos, size, rot=None):
        o = bpy.data.objects.new('CIRS | '+label, None)
        col.objects.link(o)
        o.parent = frame
        o.location = pos
        o.empty_display_size = .027
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name, tile=1.):
        key = 'cirs_' + name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        tag = 'CIRS | '+name
        path, rgb = SCANS[tag]
        wood = 'wood' in path
        mat = bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
        mat.name = tag
        blend = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                     and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        blend.inputs[2].default_value = (*rgb,1)
        return use(tag, 3.8 if wood else 3.1)

    def finish(name, rgb, rough, metallic):
        key = 'cirs_'+name
        gm.basic(key, rgb, rough, metallic, 'CIRS | '+name)
        return key

    terracotta = [tint(n) for n in ('Russet','Weathered cedar','Sunward')]
    ivory, rim, wood = [tint(n) for n in ('Ivory','Overhang','Soffit')]
    paving = [tint(n) for n in ('Bluestone','Cinder','Granite')]
    pavement = tint('Fresh concrete')
    metal = use('Garden | Aluminium')
    graphite = use('Garden | Slate')
    zinc = use('Learners | zinc')
    gasket = use('IBLC | Shadow')
    opal = use('Barber | Opal')
    glass = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    silver = finish('Anodised silver',(.44,.47,.49),.32,.58)
    pv = finish('Blue-black PV',(.024,.046,.073),.218,.47)
    lettering = finish('Frit',(.623,.701,.693),.29,.062)
    moss = finish('Roof planting',(.043,.073,.021),.861,0.)
    stem = finish('Old vine',(.048,.043,.019),.84,.015)

    # HRDEM records a wide low terrace between the two high wings. The UBC
    # profile runs through the middle of that planted, barrel-vaulted roof.
    soffit = 89.735
    north_z, south_z, bridge_z = 104.218, 104.917, 105.596
    north = p[:4]+[p[4]]
    south = [p[5],p[6],p[7],(-264.091,-547.655)]
    bridge = [south[-1],(-251.19,-547.613),(-249.74,-528.64),p[4]]
    for outline, z in ((north,north_z),(south,south_z),(bridge,bridge_z)):
        prism(main, outline, soffit,z-.097,graphite)
        prism(cap, outline,z-.104,z,ivory)
    # The part of the stair cores rising above the horizontal bands.
    for x,y in [(-224.07,-523.116),(-224.155,-552.86)]:
        main.box((x,y,98.35),(5.548,9.91,19.50),ivory)
        cap.box((x,y,108.154),(5.67,10.03,.123),rim)

    # The closed exterior is built around the through-route, with a separate
    # glazed southwest volume, as shown in the Perkins + Will ground plan.
    atrium_a=(-258.42,-528.299)
    atrium_b=(-253.735,-546.674)
    atrium_c=(-249.385,-558.265)
    ground = [p[0],p[1],p[2],atrium_a,atrium_b,atrium_c,p[6],p[7],
              (-222.323,-547.57),(-222.323,-545.222)]+p[10:17]+[
                  (-222.337,-530.826),(-222.337,-528.628)]
    cafe = [(-267.149,-558.273),(-254.728,-558.232),
            (-257.931,-548.313),(-264.121,-548.313)]
    prism(main, ground,83.04,soffit+.013,graphite)
    prism(main, cafe,83.04,soffit+.013,gasket)
    terrace = [(-251.19,-547.611),p[7],*p[8:],p[0],(-249.74,-528.64)]
    prism(main, terrace, soffit,93.78, rim)
    # Inset roof planting, seen between the two red office elevations.
    def vault(x,y):
        return 93.992 + 1.248 * (1.-((x+235.3)/14.)**2) + .129*cos((y+538.)*.31)
    for i in range(25):
        x0, x1 = -249.39 + 1.095*i, -249.39 + 1.095*(i+1)
        for j in range(11):
            y0,y1 = -547.48 + 1.701*j, -547.48+1.701*(j+1)
            slab.add([(x,y,vault(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],
                     [(0,1,2,3)],moss)
            for y in [y0,y1]:
                if j == 0 and y == y0 or j == 10 and y == y1:
                    slab.add([(x0,y,93.74),(x1,y,93.74),(x1,y,vault(x1,y)),(x0,y,vault(x0,y))],
                             [(0,1,2,3) if j==0 else (3,2,1,0)],moss)
            if i in (0,24):
                x = x0 if i == 0 else x1
                slab.add([(x,y0,93.74),(x,y1,93.74),(x,y1,vault(x,y1)),(x,y0,vault(x,y0))],
                         [(3,2,1,0) if i==0 else (0,1,2,3)],moss)

    def bay(w,a,b,lo,hi,opening=False,solar=False):
        u = (a+b)*.5
        width, height = b-a, hi-lo
        metrics['glass_bays'] += 1
        w.box(panes,.079,u,(lo+hi)*.5,.066,width-.011,height, rng.choice(glass))
        for y in ((a,b) if abs(b-w.span)<.001 else (a,)):
            w.box(frames,.148,y,(lo+hi)*.5,.112,.043,height+.048,silver)
        for z in (lo,hi):
            w.box(frames,.139,u,z,.098,width,.061,silver)
        bar = hi - min(1.04,height*.279)
        w.box(frames,.15,u,bar,.124,width,.046,silver)
        if opening:
            metrics['awning_lights'] += 1
            r = w.rot @ Matrix.Rotation(.212,3,'Y')
            p0 = w.p(.18,u,bar-.052)
            def detail(x,y,z,size,m):
                frames.box(p0+r@Vector((x,y,z)),size,m,r)
            detail(0,0,-.307,(.051,width-.096,.621),glass[1])
            for sign in (-1,1):
                detail(.028,sign*(width*.5-.064),-.303,(.057,.042,.634),silver)
            detail(.028,0,-.611,(.059,width-.073,.054),silver)
        if solar:
            metrics['solar_shades'] += 1
            h = bar+.131
            w.box(profiles,.592,u,h,.879,width-.016,.045,pv)
            for j in range(5):
                w.box(profiles,.214+j*.199,u,h+.025,.008,width-.03,.007,zinc)
            w.box(profiles,1.031,u,h,.041,width,.074,metal)
            profiles.stem(w.p(.164,a,h-.326),w.p(.994,a,h-.033),.021,.017,zinc,7)
            w.box(profiles,.59,a,h-.023,.91,.047,.062,zinc)

    def ribbon(w,z,solar=False,corner=False,inner=False):
        # Separately jointed, deep red horizontal rainscreen panels. The
        # openings have a small gap to the cover boards and upper drip edge.
        n = max(3, round(w.span/1.467))
        gap = (z-90.348)/3
        for row in range(3):
            lo,hi = 90.42+row*gap+1.174,90.42+(row+1)*gap-.581
            for j in range(n):
                a,b = j*w.span/n,(j+1)*w.span/n
                if corner and j == 0:
                    w.box(profiles,.099,(a+b)/2,(lo+hi)/2,.244,b-a,hi-lo,terracotta[1])
                else:
                    bay(w,a,b,lo,hi,(j+2*row)%4==1,solar)
        for row in range(4):
            h0 = soffit if row==0 else 90.42+row*gap-.581
            h1 = z if row==3 else 90.42+row*gap+1.174
            if inner and row==0:
                continue
            rows = 3 if not row else 2
            n_panels = max(1, round(w.span/2.881))
            for k in range(rows):
                for j in range(n_panels):
                    y = (j+.5)*w.span/n_panels
                    h = h0+(k+.5)*(h1-h0)/rows
                    tone = rng.choices(terracotta,[5,2,1])[0]
                    w.box(bands,.105,y,h,.221,w.span/n_panels-.015,(h1-h0)/rows-.016,tone)
            w.box(frames,.193,w.span*.5,h1,.094,w.span,.025,zinc)
            w.box(frames,.207,w.span*.5,h0+.019,.069,w.span,.047,graphite)

    ribbon(span(p[5],(-226.91,-558.337)),south_z,True)
    ribbon(span(south[-1],p[5]),south_z,True,True)
    ribbon(span((-226.94,-517.849),(-250.47,-517.884)),north_z)
    ribbon(span((-249.74,-528.64),(-226.78,-528.624)),north_z,True,inner=True)
    ribbon(span((-226.93,-547.568),(-251.19,-547.613)),south_z,inner=True)
    ribbon(span(bridge[1],bridge[2]),bridge_z,inner=True)

    def blank(w,z,slits=False):
        # Pale stair towers and thermal breaks around slit windows.
        lo = 83.7
        w.box(bands,.037,w.span*.5,(lo+z)*.5,.114,w.span+.014,z-lo,ivory)
        w.box(frames,.028,w.span*.5,z,.244,w.span+.111,.098,silver)
        n = max(1, round(w.span/1.69))
        for j in range(1,n):
            w.box(frames,.096,w.span*j/n,(lo+z)*.5,.011,.012,z-lo,rim)
        for level in range(4):
            h = 87.50+4.735*level
            w.box(frames,.096,w.span*.5,h-.451,.011,w.span,.018,rim)
            if slits:
                length = min(5.86,w.span-.073)
                w.box(profiles,.117,length*.5,h,.071,length,.539,graphite)
                for j in range(4):
                    w.box(panes,.154,(j+.5)*length/4,h,.032,length/4-.026,.453,glass[1])
                w.box(frames,.127,length*.5,h-.293,.167,length+.018,.047,metal)

    blank(span(p[2],p[3]),north_z,True)
    blank(span((-250.47,-517.884),p[2]),north_z,True)
    blank(span(p[0],p[1]),108.10,True)
    blank(span(p[1],(-226.94,-517.849)),108.10)
    blank(span((-226.91,-558.337),p[6]),108.10)
    blank(span(p[6],p[7]),108.10,True)
    for a,b in zip(p[10:16],p[11:17]):
        w = span(a,b)
        w.box(bands,.049,w.span*.5,90.11,.132,w.span+.035,7.627,rim)
        for j in range(11):
            w.box(frames,.121,w.span*.5,88.38+j*.513,.024,w.span+.024,.018,graphite)
        w.box(frames,.068,w.span*.5,93.905,.355,w.span+.064,.145,silver)

    def glazing(w,n):
        for j in range(n):
            a,b = w.span*j/n,w.span*(j+1)/n
            bay(w,a,b,84.405,soffit-.026)
            w.box(frames,.16,(a+b)*.5,87.53,.106,b-a,.071,silver)
        for h in (84.679,85.12):
            w.box(profiles,.116,w.span*.5,h,.206,w.span,.127,zinc)

    west = span(atrium_a,atrium_b)
    glazing(west,13)
    glazing(span(atrium_b,atrium_c),8)
    glazing(span(atrium_c,(-226.91,-558.337)),16)
    glazing(span((-226.94,-517.849),(-250.47,-517.884)),16)
    for j,n in enumerate((9,7,4,7)):
        glazing(span(cafe[j],cafe[(j+1)%4]),n)
    # Original etched fish and ripples on the solar lab glazing.
    lab = span(cafe[0],cafe[1])
    for j in range(25):
        u = .36+j*.473
        h = 87.08+.27*sin(j*.516)+rng.uniform(-.097,.098)
        m = rng.uniform(.7,1.56)
        pts = [lab.p(.124,u+y*m,h+z*m) for y,z in
               [(-.13,.07),(-.13,-.07),(-.055,0),(.042,-.054),(.151,0),(.042,.054)]]
        frames.add(pts,[(0,1,2),(2,3,4,5)],lettering)
        if j%3==1:
            frames.stem(lab.p(.128,u-.115,h-.116),lab.p(.128,u+.13,h-.116),
                        .007,.005,lettering,5)
    # East service stairs on the two GIS aprons beside the lower green roof.
    exits = [(132,(-222.25438,-529.63245)),(250,(-222.22773,-546.53991))]
    for number, (x,y) in exits:
        left = number==132
        doorwall = span(ground[-2],ground[-1]) if left else span(ground[8],ground[9])
        doorwall.box(profiles,.034,doorwall.span*.5,89.96,.147,doorwall.span,8.194,ivory)
        _door(doorwall, number, (x,y), grade, door_data, profiles, frames, metal, silver, glass, box)
    for number,xy in [(121,(-258.33528,-528.50298)),(122,(-253.87708,-546.11863))]:
        _door(west, number, xy, grade, door_data, profiles, frames, metal, silver, glass, box)

    # Ground-level open arcade. Direction follows the UBC ramp 1023/1021.
    def axis(y):
        return -255.48-.3395*(y+546.54)

    for i in range(152):
        y = -558.16+i*.194
        x0 = -267.4466+.3083*(y+558.4454)
        x1 = axis(y)+2.731
        if x1-x0 > .099:
            bands.box(((x1+x0)*.5,y,soffit-.066),(x1-x0,.187,.133),wood)
    for x,y in [(-263.78,-547.096),(-258.519,-531.708),(-254.618,-544.401)]:
        z = grade(x,y)
        profiles.box((x,y,(z+soffit)*.5),(.367,.397,soffit-z+.086),rim)
        profiles.box((x,y,z+.184),(.386,.422,.404),ivory)
        box('Square column',(x,y,(z+soffit)*.5),(.384,.417,soffit-z+.129))
    for i in range(11):
        y = -530.71-i*2.483
        props.stem((axis(y),y,soffit-.167),(axis(y),y,soffit-.127),.097,.089,opal,12)

    # Western metal shade mesh, free-standing ribs and climbing vines.
    screen = span(p[4],south[-1])
    for level in range(3):
        lo = 90.29+level*4.87
        for j in range(13):
            bay(screen,j*screen.span/13,(j+1)*screen.span/13,lo,lo+4.088)
        screen.box(profiles,.136,screen.span/2,lo-.315,.398,screen.span,.631,rim)
    screen.box(profiles,.156,screen.span/2,105.119,.381,screen.span,.965,graphite)
    for j in range(15):
        u = j*screen.span/14
        screen.box(profiles,1.05,u,97.876,.143,.079,15.326,silver)
        for h in (90.38,95.04,100.09,105.37):
            screen.box(profiles,.594,u,h,1.005,.082,.091,silver)
            wire.stem(screen.p(.16,u,h-.402),screen.p(1.079,u,h),.032,.023,metal)
    for j in range(144):
        screen.box(wire,.974,(j+.5)*screen.span/144,97.86,.013,.011,15.091,zinc)
    for j in range(131):
        screen.box(wire,.987,screen.span*.5,90.335+j*.115,.016,screen.span,.012,silver)
    _foliage(rng, screen, vines, leaves, stem, vault, grade)
    _site(rng, grade, grounds, props, axis, paving, pavement, zinc, metal, graphite, metrics, box)

    put(main,'Cores and open passage',True)['replaces_uid']='VBL10162'
    for form, label in [(cap,'Reflective roof planes'),(slab,'Vaulted green roof'),
                        (profiles,'PV shades, portals and reveals'),(panes,'Glazing'),
                        (bands,'Cedar spandrels, stair walls and soffit'),
                        (frames,'Frames and operable lights'),(vines,'Old vine stems'),
                        (wire,'West Mall wire screen'),(grounds,'Paving and thresholds'),
                        (props,'Bicycle hoops, rails and soffit lamps')]:
        put(form,label)
    verts, faces, rgb = leaves
    o = _mesh(col, frame, 'CIRS foliage',np.asarray(verts),np.asarray(faces,'i'),
              'Wells | Summer foliage',{'Patina':np.asarray(rgb)})
    o.name = o.data.name = 'CIRS | Planted screen, roof and beds'
    o['ground_source'] = 'CIRS HRDEM and UBC beds 1842, 1852, 1827, 11385'
    for name, x,y,aim,lens in [
        (VIEWS[0],-282.6613,-548.4866,(-261.77,-541.084,92.855),18.86),
        (VIEWS[1],-250.487,-561.661,(-252.632,-548.783,88.902),20.32),
    ]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent=frame
    return dict(uid='VBL10162',cameras=list(VIEWS),peak_m=108.2155, outline_fit_m=round(fit,6),
                upper_shell_vertices=len(p),door_stations=door_data,leaves=len(verts)//4,
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)


def _door(w, number, xy, grade, records, surround, frames, metal, silver, panes, collider):
    west = number in (121,122)
    width = 1.813 if west else 1.123
    d = .252 if west else .116
    p = Vector(xy)
    u = min(w.span-width*.5-.076,max(width*.5+.076,(p-w.start).dot(w.axis)))
    pos = w.p(d,u,0).xy
    z = grade(*w.p(d+.152,u,0).xy)+.014
    error=(pos-p).length
    assert error < 1.04,(number,error)
    records[str(number)] = dict(xyz_m=[round(q,5) for q in (*pos,z)], offset_m=round(error,5))
    w.box(surround,d-.071,u,z+1.456,.144,width+.12,2.952,silver)
    n = 2 if west else 1
    for j in range(n):
        a = u+width*((j+.5)/n-.5)
        w.box(frames,d+.012,a,z+1.241,.053,width/n-.118,2.209,panes[1])
        w.box(frames,d+.067,a,z+1.032,.075,width/n-.035,.088,silver)
        w.box(frames,d+.018,a,z+.101,.091,width/n-.038,.173,metal)
        v = a+(width*.5/n-.145)*(1 if j==0 else -1)
        for h in (.84,1.413):
            frames.stem(w.p(d+.028,v,z+h),w.p(d+.168,v,z+h),.017,.017,metal)
        frames.stem(w.p(d+.169,v,z+.785),w.p(d+.169,v,z+1.48),.023,.023,metal)
    w.box(frames,d+.021,u,z+2.661,.067,width-.089,.398,panes[2])
    w.box(frames,d+.022,u,z+.004,.275,width+.228,.038,metal)
    collider('Door '+str(number), w.p(d*.5,u,z+1.457), (d+.147,width+.104,2.991), w.rot)


def _site(rng, grade, grounds, props, axis, paving, concrete, zinc, metal, dark, metrics, box):
    def panel(pts, m, lift=.014):
        v = [(x,y,grade(x,y)+lift) for x,y in pts]
        grounds.add(v+[(x,y,z-.034) for x,y,z in v],
                    [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m)
        metrics['paving'] += 1

    # Saw-cut dark paving follows routes 1023 and 1021 through the raised wing.
    for i in range(114):
        a = -563.413+i*.307
        b = a+.297
        for j in range(13):
            left,right = (j-6.5)*.312+.004,(j-5.5)*.312-.004
            panel([(axis(y)+q,y) for y,q in ((a,left),(a,right),(b,right),(b,left))],
                  rng.choices(paving,[6,2,1])[0])
    for i in range(24):
        x = -264.439+i*.318
        for j in range(8):
            y = -548.102+j*.316
            panel([(x,y),(x+.308,y),(x+.308,y+.306),(x,y+.306)],rng.choice(paving),.018)
    for y0,y1 in [(-547.541,-545.273),(-530.737,-528.672),(-524.294,-522.735),(-553.115,-551.698)]:
        for i in range(5):
            x = -221.579+i*.946
            panel([(x,y0),(x+.935,y0),(x+.935,y1),(x,y1)],concrete)

    # Low risers between West Mall and the raised pedestrian landing. The TIN
    # supplies the adjoining path. Use a single sloped collision box on the flight.
    start,end,y = -265.477,-264.613,-546.794
    bottom = grade(start,y)
    top = bottom+.219
    for j in range(2):
        h = bottom+(j+1)*.1095
        x = start+(j+.5)*.432
        grounds.box((x,y,h-.171),(.433,2.561,.342),concrete)
        grounds.box((x-.19,y,h-.012),(.072,2.571,.036),paving[2])
    rot = Matrix.Rotation(-atan2(top-bottom,end-start),3,'Y')
    p = Vector(((start+end)/2,y,(top+bottom)/2))+rot@Vector((0,0,-.064))
    box('Entry steps',p,(np.hypot(end-start,top-bottom),2.561,.128),rot)
    centre = ((end-261.553)*.5,y,top-.122)
    size = (-261.553-end,2.561,.244)
    grounds.box(centre,size,concrete)
    box('Entry landing',centre,size)
    x0,x1 = -261.553,-258.563
    z1 = grade(x1,y)+.017
    rot = Matrix.Rotation(-atan2(z1-top,x1-x0),3,'Y')
    p = Vector(((x0+x1)*.5,y,(top+z1)*.5))+rot@Vector((0,0,-.086))
    dims = (np.hypot(z1-top,x1-x0),2.561,.172)
    grounds.box(p,dims,concrete,rot)
    box('Approach to covered walk',p,dims,rot)
    for sign in (-1,1):
        v = y+1.357*sign
        for x,h in [(start,bottom),(end,top),(-262.92,top)]:
            props.stem((x,v,h-.16),(x,v,h+.93),.031,.029,zinc,10)
        props.stem((start,v,bottom+.927),(end,v,top+.927),.031,.031,metal,10)
        props.stem((end,v,top+.927),(-262.92,v,top+.927),.031,.031,metal,10)
        box('Stair handrail',(-264.19,v,top+.376),(2.634,.082,1.206))

    # Separate, galvanised inverted-U bicycle stands below the west screen.
    for j in range(12):
        y = -533.896-.836*j
        x = axis(y)-1.527
        z = grade(x,y)
        r = .363
        pts = [(x-r,y,z-.097)]
        pts += [(x-r*cos(pi*k/10),y,z+.537+r*sin(pi*k/10)) for k in range(11)]
        pts.append((x+r,y,z-.097))
        for a,b in zip(pts,pts[1:]):
            props.stem(a,b,.027,.027,metal,9)
        for off in (-r,r):
            props.stem((x+off,y,z-.153),(x+off,y,z+.064),.069,.069,dark,12)
        box('Cycle hoop',(x,y,z+.407),(.801,.074,1.066))
        metrics['hoops'] += 1


def _foliage(rng, screen, vines, leaves, wood, vault, grade):
    verts, faces, rgb = leaves

    def leaf(q,theta,length,color,vertical=False):
        if vertical:
            a = screen.rot @ Vector((.248,cos(theta),sin(theta)))
            b = screen.rot @ Vector((.084,-sin(theta),cos(theta)))
        else:
            a = Vector((cos(theta),sin(theta),rng.uniform(-.176,.599)))
            b = Vector((-sin(theta),cos(theta),.167))
        a *= length
        b *= length*.32
        i = len(verts)
        verts.extend([q,q+a*.472-b,q+a,q+a*.472+b])
        faces.extend([(i,i+1,i+2),(i,i+2,i+3)])
        rgb.extend([color*.608,color*.84,color*1.253,color])

    for j in range(89):
        u = rng.uniform(.16,screen.span-.16)
        phase = rng.random()*tau
        height = rng.uniform(5.6,14.48)
        prev = None
        for k in range(19):
            t = k/18
            z = 90.466+t*height
            v = u+.172*sin(phase+8*t)+.093*sin(12*t-1.3*phase)
            q = screen.p(1.049+.038*cos(t*21+phase),v,z)
            if prev is not None:
                vines.stem(prev,q,.012,.008,wood,5)
            if k:
                for _ in range(8):
                    p = q.lerp(prev,rng.random())
                    tone = np.array(rng.choice([(.062,.129,.019),(.113,.189,.042),(.047,.106,.027)]))
                    leaf(p,rng.random()*tau,rng.uniform(.118,.298),tone*rng.uniform(.72,1.29),True)
            prev = q

    for count, x0,x1,y0,y1,roof in [
        (474,-248.8,-222.77,-546.96,-529.29,True),
        (39,-265.98,-254.38,-562.17,-560.16,False),
        (33,-247.14,-238.92,-561.21,-560.15,False),
        (21,-236.44,-230.03,-561.12,-559.88,False),
        (17,-265.225,-260.142,-545.26,-543.77,False),
    ]:
        for _ in range(count):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            h = vault(x,y) if roof else grade(x,y)
            root = Vector((x,y,h-.056))
            high = rng.uniform(.281,1.185)
            tone = np.array(rng.choice([(.033,.077,.019),(.086,.144,.026),(.045,.147,.036)]))
            for j in range(4):
                theta = j*2.399+high*3
                q = root+Vector((.209*cos(theta),.209*sin(theta),high*rng.uniform(.41,1.12)))
                vines.stem(root,q,.014,.007,wood,5)
                for k in range(9):
                    leaf(root.lerp(q,.4+k*.078), theta+2.4*k, rng.uniform(.117,.331),tone*rng.uniform(.77,1.48))
