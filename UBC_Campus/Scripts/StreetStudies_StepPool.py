"""University Boulevard terraces VWF10004 in Garden metres.

The survey fix is the pair of polygons split by route 5914. The positions
of the weirs in the down-slope polygon are estimates from site imagery.
See Documentation/Research/StreetStudies_StepPool.md.
"""
from functools import lru_cache
from math import cos, sin, tau, pi, sqrt, atan2
from random import Random

import bpy
from mathutils import Vector, Matrix
import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_SouthernWalk import SCANS

MODULE = 'StepPool'
VIEWS = ['UpperCrossing', 'LowerWeirs']
PIVOT = (42.,-280.,89.)

# Clockwise from the two sides of the footbridge in UBC's plan. The
# eastern cells are cut from the second polygon at each measured station.
SW, NW = (-12.275676,-286.318484),(8.340454,-274.442229)
SE, NE = (-6.343974,-286.260795),(13.434431,-274.377877)
WS, WN = (-14.190099,-286.315573),(-14.186631,-274.479801)
ES, EN = (91.748128,-285.996284),(91.769214,-274.260485)
STATIONS = (24.03,33.43,41.63,51.66,58.98,69.53,76.61,85.64,89.45)
LEVELS = (90.633,90.311,89.834,89.408,88.948,88.538,87.989,87.694,87.282,86.934)


def lerp(a,b,t):
    return a+(b-a)*t


def line(a,b,x):
    return lerp(a[1],b[1],(x-a[0])/(b[0]-a[0]))


def build(scene):
    col = group(scene,'112 | University Boulevard · Stormwater terraces',MODULE)
    col['reference'] = 'UBCV VWF10004, hardscape 692, routes 5914, 4041, 4040, 3976, 7488'
    frame = scene.objects['EPSG 32610 · Garden frame']
    matrix = frame.matrix_world.copy()
    terrain = Grade(scene)
    rng = Random(10004)
    stats = dict(water_asset='VWF10004',cameras=VIEWS,levels_m=list(LEVELS),
                 estimated_weirs_x=list(STATIONS),boards=0,chutes=0,pavers=0,
                 walk_edges=[],bulrushes=0,shrubs=0,cobbles=0)

    @lru_cache(maxsize=102400)
    def surface(x,y):
        return terrain.hit(*(matrix@Vector((x,y,0))).xy)

    def grade(x,y):
        return surface(x,y)[0]

    def asset(title,form,edge=0.,solid=False):
        ob = gm.asset(col,'Terraces | '+title,form,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        if solid:
            ob['collider'] = 'mesh'
        return ob

    def box(title,pos,size,angle=0.):
        ob = bpy.data.objects.new('Terraces | '+title,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = pos
        ob.rotation_euler.z = angle
        ob.empty_display_size = .037
        ob['collider'] = 'box'
        ob['size_m'] = size

    def use(label,pitch=1.):
        gm.materials[label] = bpy.data.materials[label]
        gm.meters[label] = pitch
        return label

    def basic(label,rgb,r=.68,m=.0):
        name = 'Terraces | '+label
        gm.basic(name,rgb,r,m,name)
        return name

    pale = use('Science | Pale aggregate',1.79)
    cast = use('Science | Patched concrete',1.97)
    slab = use('Garden | Coping',2.47)
    seam = use('Garden | Joint')
    dark = use('Street | Graphite')
    steel = use('Science | Galvanized tube')
    alloy = use('Garden | Aluminium')
    cedar = use('Garden | Cedar',1.64)
    silver = use('Science | Silvered slat',2.16)
    timber = use('Science | Aged seat',1.57)
    opal = use('Southern | Opal globe')
    paver = [use('Southern | Aggregate '+str(i),1.718+.039*i) for i in range(5)]
    foliage = [use('Science | Bent grass '+str(i)) for i in range(5)]
    mulch = use('Science | Packed earth',1.67)
    wet = basic('Damp reveal',(.037,.046,.041),.418)
    spill = basic('Spill',(.177,.254,.253),.153)
    foam = basic('Turbulence',(.537,.564,.486),.274)
    flash = basic('Water glint',(.36,.437,.438),.135)
    escutcheon = basic('Stainless weir',(.215,.227,.23),.347,.392)
    greens = [basic('Wetland '+str(i),c,.837) for i,c in enumerate(
        ((.037,.081,.016),(.107,.174,.029),(.045,.136,.023),
         (.021,.062,.029),(.077,.172,.049),(.118,.209,.032)))]
    twig = basic('Dogwood stem',(.157,.034,.014),.875)
    spent = basic('Dry culm',(.303,.206,.064),.78)
    grey = [basic('River stone '+str(i),c,.523) for i,c in enumerate(
        ((.191,.172,.131),(.133,.131,.123),(.114,.091,.069),
         (.292,.26,.209),(.245,.194,.166),(.153,.158,.159)))]
    pool = bpy.data.materials['Garden | Pond'].copy()
    pool.name = 'Terraces | Runoff'
    pool.diffuse_color = (.029,.056,.041,1.)
    bs = pool.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = pool.diffuse_color
    bs.inputs['Roughness'].default_value = .135
    next(n for n in pool.node_tree.nodes if n.type=='BUMP').inputs['Strength'].default_value = .192
    runoff = use(pool.name,2.89)
    for k,t in ((spill,.44),(flash,.673)):
        bs = gm.materials[k].node_tree.nodes.get('Principled BSDF')
        bs.inputs['Transmission Weight'].default_value = t
        bs.inputs['IOR'].default_value = 1.333

    # Lift the public apron east of the last weir across the trough in the
    # unmodified TIN. Use a second surface only where the reference shows a
    # continuous footway. It blends into existing grade before route 6217.
    def apron(x,y):
        z = grade(x,y)
        if x<=88.15 or y<=-286. or y>=-270.48 or x>=101.5:
            return z
        fade = min(1.,(x-88.15)*.67,(y+286.)*.5,(-270.48-y)*.5,(101.5-x)*.43)
        return z+max(0.,86.888-.018*(x-92.)-.0076*(y+280.)-z)*fade

    apron_mesh = Form()
    fill = []
    for xstart,y1 in ((88.15,-274.26),(91.76,-286.)):
        n = 6 if xstart<91 else 16
        xend = 91.76 if xstart<91 else 101.5
        for i in range(n):
            a,b = [lerp(xstart,xend,j/n) for j in (i,i+1)]
            for j in range(25):
                c,d = [lerp(-286.,-270.48,q/25) for q in (j,j+1)]
                c = max(c,y1)
                if c>=d-.012:
                    continue
                xy = [(a,c),(b,c),(b,d),(a,d)]
                raised = [apron(x,y)-grade(x,y) for x,y in xy]
                if max(raised)>.006:
                    fill.extend(raised)
                    apron_mesh.add([(x,y,apron(x,y)-.002) for x,y in xy],[(0,1,2,3)],cast)
    stats['max_apron_fill_m'] = round(max(fill),4)
    asset('East Mall transition',apron_mesh,solid=True)

    # Upper diagonal bridge. Vary the plan width across the two surveyed
    # polygons. A shallow apron slopes down to the northern footway.
    deck,trim = Form(),Form()
    def deck_edge(east,t):
        a,b = (SE,NE) if east else (SW,NW)
        if t>1.:
            end = (b[0]+3.52,b[1]+2.079)
            return (lerp(b[0],end[0],t-1),lerp(b[1],end[1],t-1),
                    lerp(90.724,grade(*end)+.022,t-1))
        return lerp(a[0],b[0],t),lerp(a[1],b[1],t),90.813-.089*t

    for t,u in ((0.,.24),(.24,.395),(.395,.545),(.545,.775),(.775,1.),(1.,1.5),(1.5,2.)):
        pts = [deck_edge(e,p) for p,e in ((t,0),(t,1),(u,1),(u,0))]
        deck.add(pts+[(x,y,z-.205) for x,y,z in pts],[(0,1,2,3),(7,6,5,4),
                 (4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],cast if t!=.395 else paver[4])
        if u<=1.:
            for i,j in ((0,3),(1,2)):
                a,b = Vector(pts[i]),Vector(pts[j])
                trim.stem(a,b,.024,.024,steel,10)
                trim.stem(a-Vector((0,0,.066)),b-Vector((0,0,.066)),.033,.033,dark,10)
        if .395<=t<.545:
            a,b,c,d = map(Vector,pts)
            for j in range(1,57):
                q = j/57.
                trim.stem(a.lerp(d,q),b.lerp(c,q),.006,.006,steel,6)
    asset('Route 5914 footbridge',deck,solid=True)
    asset('Steel edge and grate',trim)
    stats['bridge_profile'] = [[round(v,5) for v in
                                Vector(deck_edge(0,t)).lerp(Vector(deck_edge(1,t)),.5)]
                               for t in (0.,.25,.5,.75,1.,1.5,2.)]

    # The 2019 student pavilion was temporary. UBC still delineates the
    # small rectangular timber stage and its access in Meadow 2480.
    wood = Form()
    x0,x1,y0,y1 = -21.78,-15.77,-282.19,-276.726
    z = 91.148
    wood.box(((x0+x1)*.5,(y0+y1)*.5,z-.361),(x1-x0-.091,y1-y0-.091,.56),wet)
    for i in range(42):
        x = lerp(x0,x1,(i+.5)/42)
        wood.box((x,(y0+y1)*.5,z-.044),((x1-x0)/42-.004,y1-y0,.088),
                 rng.choice([cedar,silver,timber,timber]))
        stats['boards'] += 1
    for y in (y0,y1):
        wood.box(((x0+x1)*.5,y,z-.106),(x1-x0,.017,.187),silver)
    box('Stage top',((x0+x1)*.5,(y0+y1)*.5,z-.278),[x1-x0,y1-y0,.556])
    asset('Timber platform',wood,.003)
    # Sloped connection across the narrow neck of 2480.
    ramp = Form()
    pts = [(-23.708,-280.744),(-22.566,-281.869),(-20.636,-279.755),(-21.799,-278.634)]
    ramp.add([(x,y,grade(x,y)+.019 if i<2 else z-.004)
              for i,(x,y) in enumerate(pts)],[(0,1,2,3)],pale)
    asset('Platform access',ramp,solid=True)

    # Basin surfaces stop at the two edges of the bridge cut. Fit the rest
    # of the plane to the surveyed longitudinal lines between the weirs.
    water,panels,skates,slats,footing = [Form() for _ in range(5)]
    def sides(x):
        return line(SE,ES,x),line(NE,EN,x)
    def water_plane(points,z):
        assert surface(sum(p[0] for p in points)*.25,sum(p[1] for p in points)*.25)[1]==18
        water.add([(*p,z) for p in points],[(0,1,2,3)],runoff)
    water_plane([WS,SW,NW,WN],LEVELS[0])
    controls = [(SE,NE)]+[((x,sides(x)[0]),(x,sides(x)[1])) for x in STATIONS]+[(ES,EN)]
    for i,((a,b),(c,d)) in enumerate(zip(controls,controls[1:])):
        water_plane([a,c,d,b],LEVELS[i])
    # UV.x is the metric offset from each weir divided by the material
    # pitch. Preserve the source UV.y for Blender's procedural bump.
    me = asset('Terrace water levels',water).data
    uv = me.uv_layers.active.data
    for face in me.polygons:
        x0 = WS[0]-12. if face.index<2 else STATIONS[face.index-2]
        for j in face.loop_indices:
            x = me.vertices[me.loops[j].vertex_index].co.x+PIVOT[0]
            uv[j].uv.x = (x-x0)/gm.meters[runoff]
    me.update()

    # Concrete sitting edge and dark reveals. The terminal end of each
    # bench rises out of the falling walk. Intermittent panels are timber.
    def sitting_edge(a,b,s,h,boards):
        dx,dy = b[0]-a[0],b[1]-a[1]
        length = sqrt(dx*dx+dy*dy)
        angle = atan2(dy,dx)
        rot = Matrix.Rotation(angle,3,'Z')
        mid = Vector(((a[0]+b[0])*.5,(a[1]+b[1])*.5,0))
        def p(x,y,z):
            return mid+rot@Vector((x,y*s,z))
        width = .785 if s<0 else 1.126
        level = max(h+.097,apron(*a)+.153)
        if length>12.:
            level = max(level,h+.187)
        footing.box(p(0.,width*.34,level-.794),(length-.012,width-.134,1.326),wet,rot)
        n = max(1,round(length/1.687))
        for j in range(n):
            u = length*((j+.5)/n-.5)
            panels.box(p(u,width*.347,level-.46),(length/n-.007,width-.137,.84),
                       rng.choice([cast,slab,slab]),rot)
            panels.box(p(u,width*.343,level-.033),(length/n-.006,width,.066),pale,rot)
        for i in range(int(length/.612)):
            u = -.5*length+.31+i*.612
            skates.box(p(u,width*.782,level+.006),(.022,.139,.012),alloy,rot)
        if boards:
            n = int(length*rng.uniform(.31,.54)/.093)
            for i in range(n):
                u = .5*length-.046-i*.093
                slats.box(p(u,width*.355,level+.033),(.089,width*.964,.065),
                          rng.choice([cedar,silver,timber,timber]),rot)
            stats['boards'] += n
        box('Seat',p(0.,width*.343,level-.566),[length-.007,width,1.143],angle)
        stats['walk_edges'].append([round(a[0],3),round(b[0],3),round(level,3)])

    # Preserve the entire splayed bridge opening at both landings.
    sitting_edge(WS,(SW[0]-.205,SW[1]),-1,LEVELS[0],False)
    sitting_edge(WN,(NW[0]-.205,NW[1]),1,LEVELS[0],False)
    for i,((a,b),(c,d)) in enumerate(zip(controls,controls[1:])):
        if i==0:
            b = (b[0]+1.829,b[1])
            a = (a[0]+.183,a[1])
        sitting_edge(a,c,-1,LEVELS[i],i in (1,3,4,6,7))
        sitting_edge(b,d,1,LEVELS[i],i in (2,3,5,7))
    for x,k in ((WS[0],0),(ES[0],-1)):
        z = LEVELS[k]+.102 if k==0 else 87.191
        panels.box((x,-280.251,z-1.176),(.24,11.795,2.345),slab)
        box('End wall',(x,-280.25,z-.794),[.24,11.79,1.587])
    asset('Stepped seating',panels,.005)
    asset('Damp plinths',footing)
    asset('Stainless edge clips',skates,.002)
    asset('Slatted seats',slats,.003)

    # Stainless sheet weirs with individually cut overflows. The UBC photo
    # shows groups of narrow spillways between much wider, shallow sheets.
    metal,stain,flow,splash = Form(),Form(),Form(),Form()
    for i,x in enumerate(STATIONS):
        top,bottom = LEVELS[i:i+2]
        ylo,yhi = sides(x)
        span = yhi-ylo-.29
        metal.box((x,ylo+.145+.5*span,bottom-.364),(.046,span,.696),escutcheon)
        z = .5*(bottom+top)-.009
        h = top-bottom+.018
        metal.box((x,ylo+.145+.5*span,z),(.052,span,h),escutcheon)
        u = ylo+.145
        for j in range(17):
            y = -281.499+j*.358+rng.uniform(-.048,.048)
            w = rng.uniform(.072,.095)
            if j in (3,11):
                w = .314
            length = y-.5*w-u
            metal.box((x,u+length*.5,top+.027),(.052,length,.054),escutcheon)
            metal.box((x+.071,y,top+.002),(.133,w+.032,.008),steel)
            for s in (-1,1):
                metal.box((x+.073,y+s*(.5*w+.006),top+.015),
                          (.138,.013,.022),escutcheon)
            u = y+.5*w
            # Dark, narrow runnels where algae grow on the splash face.
            end = rng.uniform(.31,.99)
            stain.add([(x+.027,y-.42*w,top),(x+.027,y-.54*w,top-end*h),
                       (x+.027,y+.58*w,top-end*h),(x+.027,y+.38*w,top)],[(0,1,2,3)],wet)
            speed = rng.uniform(.44,.693)
            dist = sqrt((top-bottom+.033)/4.905)*speed
            profiles = []
            for k in range(10):
                t = k/9
                xk = x+.134+dist*t
                centre = y+.006*sin(5.*t+j*1.1)
                zk = top+.01-(top-bottom+.036)*t*t
                radius = w*.5*(1.-.168*t)+.006*rng.random()
                profiles.extend([(xk,centre-radius,zk),(xk+.005,centre-.015*radius,zk+.004),
                                 (xk,centre+radius,zk)])
            for k in range(9):
                for q in (0,1):
                    a = k*3+q
                    flow.add([profiles[m] for m in (a,a+3,a+4,a+1)],[(0,1,2,3)],
                             flash if (j*3+q)%7==0 else spill)
            stats['chutes'] += 1
            for _ in range(4 if w<.1 else 10):
                px = x+.123+dist+rng.uniform(-.047,.039)
                py = y+rng.uniform(-.63,.63)*w
                splash.crown((px,py,bottom+.003),
                             (rng.uniform(.024,.054),.024,rng.uniform(.018,.051)),
                             rng.choice((foam,flash)),rng,1)
        length = yhi-.145-u
        metal.box((x,u+length*.5,top+.027),(.052,length,.054),escutcheon)
    asset('Stainless weirs and notches',metal)
    asset('Splash streaks',stain)
    asset('Cascades',flow)
    asset('Ripples and bubbles',splash)

    # The terraced banks sit inside the water-feature polygons. Use the
    # same short irregular profile for the stone beach and the interspersed
    # rush clumps. Leave open views down the middle channel.
    gravel,reeds,soil,shrubs,sticks = [Form() for _ in range(5)]
    def banks(x):
        low = -282.251+.427*sin(.216*x)+.219*cos(x*.47)
        high = -276.381-.368*sin(x*.36)+.252*cos(x*.89)
        return low,high

    def inside(x,y):
        if x<WS[0]+.205 or x>ES[0]-.202:
            return False
        left = line((SW[1],SW[0]),(NW[1],NW[0]),y)
        right = line((SE[1],SE[0]),(NE[1],NE[0]),y)
        return (x<left-.47 or x>right+.47) and surface(x,y)[1]==18

    def reed(x,y,z,factor):
        n = rng.randrange(7,16)
        a = rng.uniform(0.,tau)
        for j in range(n):
            t = j/n
            a += 2.382
            dx,dy = cos(a),sin(a)
            u,v = x+dx*t*.117,y+dy*t*.117
            h = factor*(1.-.56*t)*rng.uniform(.805,1.21)
            reach = h*(.082+t**2*.81)
            radius = rng.uniform(.008,.015)
            normal = Vector((-dy,dx,0))*radius
            root = Vector((u,v,z-.064))
            mid = root+Vector((dx*reach*.241,dy*reach*.241,h*.62))
            tip = root+Vector((dx*reach,dy*reach,h))
            k = rng.choice(foliage+greens[:2]) if rng.random()>.15 else spent
            reeds.add([root-normal,root+normal,mid-normal*.81,mid+normal*.81,tip],
                      [(0,1,3,2),(2,3,4)],k)
        stats['bulrushes'] += 1

    def bush(x,y,z):
        stature = rng.uniform(.343,.79)
        tree = rng.random()<.117
        if tree:
            stature *= 1.62
        hue = rng.choice(greens[:5])
        root = Vector((x,y,z-.034))
        for j in range(8):
            a = 2.39*j
            t = j/8
            dx,dy = cos(a)*t*.666,sin(a)*t*.666
            stem = root+Vector((dx,dy,stature*(.91-.41*t)))
            sticks.stem(root,stem,.012,.006,twig if tree else wet,5)
            colour = hue if rng.random()<.66 else rng.choice(greens)
            size = rng.uniform(.222,.36)
            shrubs.crown(stem,(size*1.419,size*1.447,size*1.126),colour,rng,1)
            if j<3:
                for k in range(8):
                    point = stem+Vector((rng.uniform(-size,size),rng.uniform(-size,size),
                                         rng.uniform(.48,1.13)*size))
                    u = Vector((rng.uniform(-.153,.128),rng.uniform(-.175,.139),.082))
                    v = Vector((u.y,-u.x,.029))*.41
                    shrubs.add([point,point+u*.48+v,point+u,point+u*.48-v,
                                point+u*.48+Vector((0,0,.023))],
                               [(4,1,0),(4,2,1),(4,3,2),(4,0,3)],
                               rng.choice([colour,hue,greens[-1]]))
        stats['shrubs'] += 1

    # Short trapezoids keep each planted area away from the diagonal
    # crossing. The terrain stays untouched under these independent beds.
    for i,(start,end) in enumerate(zip((WS[0],*STATIONS),(*STATIONS,ES[0]))):
        h = LEVELS[i]
        n = round((end-start)/.458)
        for j in range(n):
            a,b = lerp(start,end,j/n),lerp(start,end,(j+1)/n)
            for south in (True,False):
                m = 9 if south else 5
                def soil_pt(x,q):
                    p = banks(x)[0 if south else 1]
                    shore = sides(x)[0 if south else 1]
                    y = lerp(p,shore,q/m)
                    if q==0:
                        top = h-.038
                    else:
                        top = max(h+.024,grade(x,y)+.028)+.067*sin(pi*q/m)
                    return (x,y,top)
                for q in range(m):
                    pts = [soil_pt(a,q),soil_pt(b,q),soil_pt(b,q+1),soil_pt(a,q+1)]
                    if not all(inside(x,y) for x,y,_ in pts):
                        continue
                    k = mulch if south else grey[1]
                    soil.add(pts,[(3,2,1,0) if south else (0,1,2,3)],k)
                    px,py,z = (sum(p[j] for p in pts)*.25 for j in range(3))
                    if south and q>1 and rng.random()<.144:
                        bush(px,py,z)
                    if (q<2 or not south) and rng.random()<(.22 if not south else .11):
                        reed(px,py,max(z,h),rng.uniform(.46,1.345))
                    if south:
                        continue
                    for k in range(3 if q<2 else 1):
                        p = Vector((px+rng.uniform(-.168,.168),py+rng.uniform(-.106,.106),z))
                        w = rng.uniform(.079,.194)
                        gravel.crown(p,(w,w*rng.uniform(.68,1.58),w*.53),
                                     rng.choice(grey),rng,1)
                        stats['cobbles'] += 1
        for j in range(round((end-start)*7.52)):
            x = rng.uniform(start+.155,end-.175)
            south = rng.random()<.673
            y = banks(x)[0 if south else 1]+rng.uniform(-.475,.797)*(.83 if south else -1.)
            if inside(x,y):
                reed(x,y,max(grade(x,y),h),rng.uniform(.626,1.438))
    # A large boulder stands by the upper crossing, visible looking east.
    gravel.crown((14.87,-281.13,90.875),(1.384,1.056,.848),grey[1],rng,1)
    asset('River rock and boulder',gravel)
    asset('Reed beds',reeds)
    asset('Native shrub groups',shrubs)
    asset('Dogwood stems',sticks)
    asset('Soil and gravel banks',soil)

    # The approximate mass and orientation of the Musqueam Post read from
    # across the square. Keep the unverified carved imagery out of this
    # blockout, including the face and any motifs. Replace as one object.
    pole = Form()
    x,y,z = 65.462,-280.15,88.519
    pole.stem((x,y,z-.399),(x,y,z+.97),.552,.539,dark,20)
    profile = ((.96,.557), (1.18,.583), (4.49,.458), (4.72,.528),
               (6.921,.496), (7.15,.384), (7.31,.549), (8.26,.533),
               (8.309,.417), (9.213,.393), (9.731,.305))
    for (a,r),(b,R) in zip(profile,profile[1:]):
        pole.stem((x,y,z+a),(x,y,z+b),r,R,cedar,24)
    block = asset('Musqueam Post massing',pole)
    block['reference'] = 'Brent Sparrow Jr., 2016. Estimated cedar silhouette only.'
    box('Post footing',(x,y,z+4.68),[.951,.951,10.06])

    # The two long paved routes continue the plaza at its exact end cuts.
    # Align each sliver to the apron surface to keep the old TIN collider.
    walk = Form()
    def unit(x,end,q,w):
        xy = [(x+.006,q+.006),(end-.006,q+.006),(end-.006,w-.006),(x+.006,w-.006)]
        if any(surface(a,b)[1]!=17 for a,b in xy):
            return
        points = [(a,b,apron(a,b)) for a,b in xy]
        mid = apron((x+end)*.5,(q+w)*.5)
        if abs(mid-.25*sum(z for _,_,z in points))>.009:
            return
        u = rng.uniform(.01,.013)
        top = [(a,b,z+u) for a,b,z in points]
        base = [(a+.003*dx,b+.003*dy,z+u-.005) for (a,b,z),(dx,dy) in
                zip(points,((-1,-1),(1,-1),(1,1),(-1,1)))]
        tone = rng.random()+.076*sin(q*1.26+.483*x)
        shade = 0 if tone<.32 else 1 if tone<.71 else 2 if tone<.934 else 3 if tone<1.02 else 4
        walk.add(top+base,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],paver[shade])
        stats['pavers'] += 1

    for west,east,low,high in ((-36.,101.5,-292.88,-287.07),(-36.,101.5,-273.31,-267.467),
                               (91.938,101.5,-287.07,-273.31)):
        n = round((high-low)/.254)
        for i in range(n):
            q,w = lerp(low,high,i/n),lerp(low,high,(i+1)/n)
            x = west
            while x<east-.001:
                end = x+(rng.uniform(.26,.788) if x==west else
                         rng.choice([.305,.457,.61,.61,.762,.762,.915]))
                if east-end<.198:
                    end = east
                unit(x,end,q,w)
                x = end
    # Short orthogonal joints appear on the approach west of the stage.
    for j in range(19):
        p,q = j/19.,(j+1)/19.
        xy = [(lerp(a[0],b[0],t),lerp(a[1],b[1],t)) for a,b,t in (
            ((-21.61,-286.969),(-35.056,-273.39),p),
            ((-17.417,-287.006),(-31.17,-273.364),p),
            ((-17.417,-287.006),(-31.17,-273.364),q),
            ((-21.61,-286.969),(-35.056,-273.39),q))]
        centre = sum((Vector(t) for t in xy),Vector((0.,0.)))*.25
        pts = [Vector(t).lerp(centre,.008) for t in xy]
        walk.add([(a,b,grade(a,b)+.015) for a,b in pts],[(0,1,2,3)],pale if j%3 else cast)
    asset('North and south footways',walk)

    # The poles are off the walking lines on the lawn edges. Banner and
    # utility hardware remain separate from the seat and road surfaces.
    lights = Form()
    for x,y in ((3.75,-267.388),(51.11,-267.384),(86.714,-267.303),
                (5.65,-292.734),(51.92,-292.61),(86.024,-292.309)):
        z = grade(x,y)
        sign = -1 if y>-280 else 1
        lights.box((x,y,z+.019),(.366,.366,.164),cast)
        lights.stem((x,y,z+.07),(x,y,z+6.392),.092,.046,dark,14)
        for h,r,R in ((.097,.153,.146),(.24,.148,.094),(5.643,.068,.065),(6.377,.069,.016)):
            lights.stem((x,y,z+h-.033),(x,y,z+h+.033),r,R,dark,14)
        for h in (2.82,4.44):
            lights.stem((x,y,z+h),(x+.789,y,z+h),.017,.017,dark,7)
        lights.box((x+.43,y,z+3.625),(.673,.017,1.582),use('Southern | Porcelain blue'))
        lights.box((x+.43,y+.013*sign,z+3.93),(.66,.011,.36),use('Southern | Glacial blue'))
        lights.stem((x,y,z+5.68),(x,y+sign*1.253,z+5.68),.048,.039,dark,10)
        for a,b,r,R,k in ((5.465,5.523,.125,.243,opal),(5.523,5.635,.333,.091,dark)):
            lights.stem((x,y+sign*1.209,z+a),(x,y+sign*1.209,z+b),r,R,k,18)
        box('Light',(x,y,z+3.1),[.18,.18,6.3])
    asset('Boulevard lights',lights)

    for name,eye,aim,lens in (
            ('UpperCrossing',(-2.385,-269.66),(6.317,-276.773,90.733),22.8),
            ('LowerWeirs',(91.85,-271.39),(76.604,-278.512,87.832),24.7)):
        assert name not in scene.objects
        camera(col,name,(*eye,apron(*eye)+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats
