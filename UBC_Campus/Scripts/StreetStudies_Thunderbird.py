"""Thunderbird Boulevard at Main Mall. Increment over v016 SouthernWalk.

Garden metres. See Documentation/Research/StreetStudies_Thunderbird.md for
survey boundaries, imagery observations and design estimates. The original
crosswalk panels, markings, bollards and continuous terrain remain in place.
"""
from functools import lru_cache
from math import ceil, sin, cos, tau
from random import Random

import bpy
from mathutils import Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_SouthernWalk import SCANS
import Garden_Materials as gm

MODULE = 'ThunderbirdKerbs'
VIEWS = ['BoulevardEdge', 'WestLawnSteps']

# UBCV landscape_hard 197 clipped at the pedestrian openings in polygons
# 502 and 458 and at both driveways. Gaps stay free for the marked crossings.
NORTH = (
    ((-110.348,-968.103),(-90.852,-969.553)),
    ((-82.475,-970.175),(-72.137,-970.944)),
    ((-64.395,-971.521),(-53.668,-972.318),(-44.850,-972.300)))
SOUTH = (
    ((-110.902,-977.674),(-109.911,-977.450),(-108.900,-977.336),
     (-107.666,-977.444),(-106.878,-977.886),(-106.182,-978.510),
     (-105.743,-979.299),(-105.374,-980.243),(-99.464,-980.711)),
    ((-95.552,-981.021),(-94.656,-981.092),(-94.022,-980.777),
     (-93.641,-980.308),(-93.039,-979.689),(-92.263,-979.007),
     (-91.496,-978.742),(-90.840,-978.709)),
    ((-82.997,-979.228),(-72.122,-979.953)),
    ((-64.710,-980.448),(-60.893,-980.702),(-60.198,-981.150),
     (-59.275,-981.861),(-58.641,-982.415),(-57.867,-982.992),
     (-57.236,-983.308),(-56.416,-983.422),(-44.850,-983.585)))

# Thin unit borders on the curved grass islands. Ends avoid the former
# square-grid slabs at y=-965.77 and the existing brick thresholds.
CORNERS = (
    ((-94.279,-966.053),(-93.328,-966.212),(-92.673,-966.513),
     (-91.560,-967.729),(-91.195,-968.461),(-90.810,-969.475)),
    ((-82.500,-970.107),(-82.476,-968.798),(-82.256,-967.741),
     (-81.615,-966.716),(-80.571,-966.007),(-79.381,-965.907),
     (-74.812,-966.014),(-73.667,-966.258),(-72.844,-966.786),
     (-72.249,-967.526),(-71.915,-968.415),(-71.873,-969.336),
     (-71.902,-970.465)),
    ((-64.410,-971.396),(-63.837,-969.995),(-63.132,-969.170),
     (-58.437,-968.772),(-44.850,-968.425)))


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    matrix = frame.matrix_world.copy()
    inverse = matrix.inverted()
    grade = Grade(scene)
    rng = Random(180916)
    col = group(scene,'89 | Main Mall · Thunderbird crossings',MODULE)
    col['reference'] = 'UBCV hardscape 197, 458, 502, Main Mall route 5435'
    counts = dict(kerb_m=0., slabs=0, brick_units=0, inlay_units=0,
                  corner_units=0, yellow_bands=[], stair_tops=[], cameras=VIEWS)
    posts = {ob['access_ref']: ob for ob in scene.objects if 'access_ref' in ob}

    @lru_cache(maxsize=80000)
    def hit(x,y):
        return grade.hit(*(matrix @ Vector((x,y,0))).xy)

    def point(p,offset=0.):
        return Vector((*p,hit(*p)[0]+offset))

    def add(title,f,bevel=0.,solid=False):
        assert f.f,title
        ob = gm.asset(col,'Thunderbird | '+title,f,bevel,(-78.,-975.,92.))
        ob.parent = frame
        if bevel:
            ob.modifiers[0].segments = 2
        if solid:
            ob['collider'] = 'mesh'
        return ob

    def volume(title,center,size):
        ob = bpy.data.objects.new('Thunderbird | '+title,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = center
        ob.empty_display_size = .04
        ob['collider'] = 'box'
        ob['size_m'] = size

    def use(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def finish(k,c,r=.7,m=.0):
        name = 'Thunderbird | '+k
        gm.basic(name,c,r,m,name)
        return name

    cast = use('Science | Pale aggregate',1.71)
    patch = use('Science | Patched concrete',1.56)
    tile = [use('Southern | Aggregate '+str(i),1.76+.037*i) for i in range(5)]
    clay = use('Southern | Fire clay')
    rust = finish('Russet brick',(.206,.075,.039),.88)
    buff = finish('Fired salmon',(.327,.126,.079),.87)
    blue = use('Southern | Telephone blue')
    enamel = use('Southern | Ivory enamel')
    amber = use('Southern | Reflective yellow')
    paint = finish('Oxidized yellow',(.47,.34,.083),.81)
    tar = finish('Bitumen',(.033,.032,.034),.49)
    metal = use('Science | Galvanized tube')
    iron = use('Science | Iron')
    graphite = use('Street | Graphite')
    earth = use('Science | Packed earth')
    field = [use('Science | Bent grass '+str(i)) for i in range(5)]
    joint = use('Garden | Joint')
    curb,cobble,paving,bricks,inlay,markings,repairs = [Form() for _ in range(7)]

    def divisions(trace,span,side=1):
        # Common mitres on all rows, including the concave parking returns.
        nodes = list(map(Vector,trace))
        edges = [b-a for a,b in zip(nodes,nodes[1:])]
        normals = [Vector((-d.y,d.x)).normalized()*side for d in edges]
        mitres = [normals[0]]
        for a,b in zip(normals,normals[1:]):
            mitres.append((a+b)/(1.+a.dot(b)))
        mitres.append(normals[-1])
        total = sum(d.length for d in edges)
        s = 0.
        for i,d in enumerate(edges):
            n = max(1,round(d.length/span))
            for j in range(n):
                ends = []
                for t in ((j+.004)/n,(j+.996)/n):
                    u = s+t*d.length
                    ends.append((nodes[i]+d*t,mitres[i].lerp(mitres[i+1],t),min(u,total-u)))
                yield ends
            s += d.length

    # The gutter sits over the road surface. Each station samples the
    # terrain under the edge, avoiding planar sections through the grade.
    for side,traces in ((1,NORTH),(-1,SOUTH)):
        for trace in traces:
            for ends in divisions(trace,1.16,side):
                a,b = ends
                counts['kerb_m'] += (a[0]-b[0]).length
                material = rng.choice([cast,patch,patch,tile[0]])
                rain = rng.choice([tile[1],tile[2],tile[2],tile[3]])
                # u across the road edge, height at flush and raised ends.
                profile = [(-.35,-.029,-.029),(-.35,.004,.005),
                           (-.334,.008,.009),(-.021,.008,.013),
                           (-.014,.007,.017),(-.003,.011,.082),
                           (.009,.014,.097),(.026,.015,.103),
                           (.147,.015,.101),(.159,.012,.089),(.163,-.034,-.034)]
                strip = []
                for p,n,distance in ends:
                    blend = min(1.,distance/1.08)
                    z = hit(*(p-n*.052))[0]
                    for u,h,H in profile:
                        q = p+n*u
                        h0 = hit(*q)[0] if u<-.016 else z
                        strip.append((*q,h0+h+(H-h)*blend))
                k = len(profile)
                for j in range(k-1):
                    quad = [strip[j],strip[j+k],strip[j+k+1],strip[j+1]]
                    curb.add(quad[::side],[(0,1,2,3)],
                             rain if j<3 else tile[4] if j==3 else material)
                # Return the exposed ends through the soil, leaving a narrow
                # saw joint. Only cap the upstand to avoid a concave n-gon.
                for start,sign in ((0,-side),(k,side)):
                    part = strip[start+4:start+k]
                    part.append((*part[0][:2],part[-1][2]))
                    curb.add(part[::sign],[tuple(range(len(part)))],material)
    counts['kerb_m'] = round(counts['kerb_m'],3)
    add('Cast kerbs and channel',curb,solid=True)

    def unit(f,xy,k,h=.011):
        pts = [point(p,h) for p in xy]
        centre = sum(pts,Vector())*.25
        if abs(centre.z-hit(centre.x,centre.y)[0]-h)>.008:
            return False
        lip = []
        for i,p in enumerate(pts):
            u = (p-pts[i-1]).normalized()+(p-pts[(i+1)%4]).normalized()
            lip.append(p+u*.0026-Vector((0.,0.,.006)))
        f.add(pts+lip,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
        return True

    for trace in CORNERS:
        for (p,m,_),(q,n,_) in divisions(trace,.192):
            # Keep the unit on the concrete side of each grass boundary.
            p,q = p.lerp(q,.024),q.lerp(p,.024)
            for j in range(2):
                a = .013+j*.103
                b = a+.094
                xy = [p+m*a,q+n*a,q+n*b,p+m*b]
                if max(u.y for u in xy)<-965.787 and all(hit(*u)[1]==17 for u in xy):
                    counts['corner_units'] += unit(cobble,xy,rng.choice(tile[1:]))

    def rect(x,y,w,d,slope=0.):
        return [(x+u*w,y+v*d+u*w*slope)
                for u,v in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]

    # Stay between the existing v016 dark transverse panels. Each slot is
    # bounded in the same slanted coordinate system as those earlier units.
    for x,y in ((-87.730,-969.763),(-69.005,-970.951)):
        for lo,hi in ((1.69,3.089),(3.851,5.251),(6.013,7.41)):
            for j in range(6):
                length = (hi-lo)/6
                off = lo+(j+.5)*length
                for i in range(20):
                    dx = (i-9.5)*.262
                    xy = rect(x+dx,y-.079*dx-off,.251,length-.010,-.079)
                    if all(hit(*p)[1]==13 for p in xy):
                        counts['inlay_units'] += unit(inlay,xy,
                            rng.choice([tile[1],tile[2],tile[3],tile[2],tile[2]]))

    # South threshold basketweave. Areas south of the two crossing mouths
    # remain open for the greenway and the approach to the Old Barn.
    for x,y in ((-86.95,-979.004),(-68.37,-980.252)):
        for i in range(28):
            for j in range(2):
                across = (i+j)%2
                for s in (-1,1):
                    u = (i-13.5)*.208 + s*.052*across
                    v = .045+(j+.5)*.208+s*.052*(1-across)
                    w,d = (.097,.201) if across else (.201,.097)
                    xy = rect(x+u,y-.0667*u-v,w,d,-.0667)
                    if all(hit(*p)[1]==17 for p in xy):
                        counts['brick_units'] += unit(bricks,xy,
                            rng.choice([rust,clay,clay,buff,clay]),.014)

    # Oblique slab runs on the south walk and the four crosswalk aprons.
    def slabs(x0,x1,y0,y1,cols,rows,slope):
        w = (x1-x0)/cols
        d = (y1-y0)/rows
        for i in range(cols):
            for j in range(rows):
                x = x0+(i+.5)*w
                y = y0+(j+.5)*d+slope*(x-x0)
                xy = rect(x,y,w-.012,d-.012,slope)
                if all(hit(*p)[1]==17 for p in xy):
                    counts['slabs'] += unit(paving,xy,rng.choice([cast,patch,patch,tile[0]]))

    slabs(-90.55,-83.06,-969.00,-966.29,6,3,-.065)
    slabs(-71.60,-65.03,-970.45,-966.30,6,4,-.069)
    slabs(-90.55,-83.18,-982.59,-979.35,6,3,-.065)
    slabs(-71.61,-65.22,-983.89,-980.57,6,3,-.065)
    # Stop short of the Old Barn approach at the corner of the two grids.
    slabs(-109.9,-45.,-982.897,-981.27,55,2,-.069)
    slabs(-109.9,-98.55,-965.92,-963.5,10,2,.0)
    slabs(-60.75,-45.2,-968.31,-966.12,13,2,.006)
    add('Broomed sidewalk panels',paving)
    add('Granite border courses',cobble)
    add('Basketweave thresholds',bricks)
    add('Crosswalk infill',inlay)

    # The worn centre line follows roads_simple between the measured route
    # junctions. Broken edges, spalls and patches remain flat on the TIN.
    def axis(x):
        return -973.76-.08065*(x+85.78)

    for x0,x1 in ((-107.2,-91.95),(-84.17,-72.56),(-64.46,-48.8)):
        n = ceil((x1-x0)/.117)
        for i in range(n):
            a = x0+(x1-x0)*i/n
            b = x0+(x1-x0)*(i+1)/n
            for j in range(4):
                if rng.random() < (.18 if j in (0,3) else .048):
                    continue
                start = a+rng.uniform(0.,.004)
                stop = b-rng.uniform(0.,.004)
                lo = -.05+j*.025
                hi = lo+.025
                pts = [(u,axis(u)+d) for u,d in
                       ((start,lo),(stop,lo),(stop,hi),(start,hi))]
                markings.add([point(p,.006) for p in pts],[(0,1,2,3)],
                             amber if rng.random()<.48 else paint)
    for i in range(5):
        x = -65.212
        y = axis(x)+.532+.709*i
        markings.add([point(p,.006) for p in ((x,y-.227),(x+.607,y-.047),(x,y+.227))],
                     [(0,1,2)],enamel)
    for x in (-102.8,-95.26,-81.62,-76.45,-61.79,-54.09):
        a = axis(x)-rng.uniform(2.31,3.68)
        phase = rng.uniform(0,tau)
        prev = None
        for i in range(59):
            u = x+.22*sin(.127*i+phase)+rng.uniform(-.041,.041)
            v = a+i*.116
            w = rng.uniform(.009,.024)
            pair = [point((u+side*w,v),.003) for side in (-1,1)]
            if prev and all(hit(p.x,p.y)[1]==13 for p in pair+prev):
                repairs.add(prev+pair,[(0,1,3,2)],tar)
            prev = pair
    add('Worn centre stripe and yield markings',markings)
    add('Sealed asphalt cracks',repairs)

    # The existing survey bollards are shared objects with independent
    # placement. Fit the sleeves around them in object space. Do not scale,
    # edit or re-export the earlier post meshes.
    collars,tufts,phone,gear = [Form() for _ in range(4)]
    for ref in (161,162,163,164,165,166,168,169,170,171,198,199):
        transform = inverse @ posts[ref].matrix_world
        x,y,z = transform.translation
        if ref in (163,166,170,199):
            counts['yellow_bands'].append(ref)
            for base,H,width,mat in ((.628,.137,.105,amber),(.617,.012,.108,iron),
                                    (.765,.014,.108,iron),(.677,.014,.107,enamel)):
                collars.box(transform @ Vector((0.,0.,base+H*.5)),
                            (width,width,H),mat,transform.to_3x3())
        # Turf islands surround the base plates, with exposed soil in the
        # centre. Narrow the square toward the north-side brick threshold.
        w = .168 if y>-975. else .217
        xy = rect(x,y,2*w,2*w,-.066)
        tufts.add([point(p,.018) for p in xy],[(0,1,2,3)],earth)
        for _ in range(124):
            u,v = rng.uniform(-w,w),rng.uniform(-w,w)
            if u*u+v*v<.112**2:
                continue
            c = point((x+u,y+v),.015)
            r = rng.uniform(.005,.011)
            a = rng.uniform(0,tau)
            d = Vector((cos(a)*r,sin(a)*r,0.))
            h = rng.uniform(.023,.066)
            tip = c+Vector((d.y*2.6,-d.x*2.6,h))
            m = c.lerp(tip,.59)+Vector((0,0,h*.166))
            tufts.add([c-d,c+d,m+d*.57,m-d*.57,tip],[(0,1,2,3),(3,2,4)],rng.choice(field))
    add('Yellow safety sleeves',collars,.0007)
    add('Grass around bollard sockets',tufts)

    # South-side blue phone. No inferred station number. A metal fascia,
    # punched grille, red button, rain hood and aerial are separate parts.
    x,y = -66.103,-983.227
    z = hit(x,y)[0]
    counts['phone'] = [x,y,round(z,4)]
    phone.box((x,y,z+1.124),(.351,.315,2.326),blue)
    phone.box((x,y,z+2.303),(.351,.315,.086),blue)
    add('Emergency phone shell',phone,.025)
    for h,w,d,H,mat in ((.038,.429,.373,.135,graphite),(.121,.374,.336,.051,metal),
                        (2.341,.363,.331,.025,graphite),(2.361,.309,.277,.022,metal)):
        gear.box((x,y,z+h),(w,d,H),mat)
    for h,r,R,H,mat in ((2.37,.097,.095,.029,graphite),(2.399,.085,.079,.104,blue),
                        (2.503,.079,.062,.017,blue),(2.520,.062,.035,.016,blue)):
        gear.stem((x,y,z+h),(x,y,z+h+H),r,R,mat,20)
    gear.stem((x+.129,y-.083,z+2.36),(x+.119,y-.087,z+2.789),.008,.003,iron,8)
    gear.box((x,y+.159,z+1.316),(.249,.021,.443),iron)
    gear.box((x,y+.172,z+1.316),(.211,.012,.407),metal)
    gear.box((x,y+.198,z+1.551),(.269,.096,.013),graphite)
    for i in range(7):
        for j in range(4):
            u = x+(i-3)*.021
            h = z+1.38+j*.018
            gear.stem((u,y+.178,h),(u,y+.181,h),.005,.005,iron,7)
    for r,p,q,k in ((.047,.178,.191,iron),(.034,.190,.208,use('Southern | Rust red'))):
        gear.stem((x,y+p,z+1.231),(x,y+q,z+1.231),r,r,k,20)
    # Simple lettering built from strokes on the exterior panel.
    glyphs = {
        'H':((0,0,0,1),(1,0,1,1),(0,.5,1,.5)),
        'E':((0,0,0,1),(0,1,1,1),(0,.5,.8,.5),(0,0,1,0)),
        'L':((0,0,0,1),(0,0,1,0)),
        'P':((0,0,0,1),(0,1,1,1),(1,.5,1,1),(0,.5,1,.5))}
    for i,key in enumerate('HELP'):
        for u,v,a,b in glyphs[key]:
            gear.box((x+.117-i*.064-.021*(u+a),y+.158,z+1.721+.041*(v+b)),
                     (.011+.042*abs(a-u),.004,.011+.082*abs(b-v)),enamel)
    add('Phone grille and beacon',gear)
    volume('Blue phone',(x,y,z+1.155),[.36,.34,2.405])

    # Jim Taylor Park gate. The hardscape narrows to 4.4 m here. The
    # existing post (#160) belongs to the outlying Blender collection only.
    # Link it into Street in the same way as the twelve crossing posts.
    post = posts[160]
    assert not any(c.get('godot_module') for c in post.users_collection)
    col.objects.link(post)
    counts['access_refs'] = [160]
    gate,stone,fix,growth = [Form() for _ in range(4)]
    wood = use('Garden | Cedar',2.18)
    silver = use('Science | Silvered slat')
    mat = use('Garden | Coping',1.44)
    moss = finish('Vine shadow',(.033,.073,.019),.65)
    olive = finish('Vine sunlight',(.076,.139,.032),.64)
    centres = (-71.194,-66.036)
    mid = sum(centres)*.5
    y = -988.409
    lintel = 94.847
    for x in centres:
        base = hit(x,y)[0]-.146
        rise = (lintel-base-.14)/14
        gate.box((x,y,(base+lintel)*.5),(.645,.645,lintel-base),tile[4])
        for i in range(14):
            h = base+(i+.5)*rise
            for s in (-1,1):
                for side in (0,1):
                    inset = .074 if (side+i)%2 else .0
                    width = .70-inset
                    split = rng.uniform(.31,.69)*width if inset else width
                    for start,end in ((0.,split),(split,width)):
                        if end<=start:
                            continue
                        u = (start+end-width)*.5
                        thickness = rng.uniform(.036,.041)
                        v = s*(.35-thickness*.5)
                        span = end-start-.009
                        pos = (x+v,y+u,h) if side else (x+u,y+v,h)
                        size = (thickness,span) if side else (span,thickness)
                        stone.box(pos,(*size,rise-.008),rng.choice([mat,mat,tile[1],tile[0],patch]))
        gate.box((x,y,lintel-.086),(.785,.785,.097),mat)
        gate.box((x,y,lintel-.023),(.727,.727,.044),tile[0])
        volume('Ashlar pier',(x,y,(base+lintel)*.5),[.702,.702,lintel-base])
        for s in (-1,1):
            for q in (-1,1):
                fix.box((x+s*.141,y+q*.147,lintel+.143),(.042,.057,.29),iron)
                for h in (.074,.211):
                    fix.stem((x+s*.141,y+q*.17,lintel+h),
                             (x+s*.141,y+q*.194,lintel+h),.019,.019,metal,6)
    for side in (-1,1):
        gate.box((mid,y+side*.222,lintel+.152),(6.632,.153,.301),silver)
        gate.box((mid,y+side*.207,lintel+.554),(6.818,.079,.115),wood)
    for i in range(16):
        x = mid+(i-7.5)*.402
        gate.box((x,y,lintel+.393),(.127,1.632,.186),silver)
        for side in (-1,1):
            fix.box((x,y+side*.816,lintel+.392),(.114,.006,.175),wood)
        if 4<i<11:
            continue
        for _ in range(rng.randrange(4,9)):
            a = Vector((x+rng.uniform(-.194,.194),y+rng.uniform(-.69,.69),lintel+.592))
            b = a+Vector((rng.uniform(-.211,.211),rng.uniform(-.39,.39),rng.uniform(-.481,.1)))
            growth.stem(a,b,.006,.003,wood,5)
            for j in range(10):
                p = a.lerp(b,j/10)
                d = Vector((rng.uniform(-.063,.063),rng.uniform(-.081,.081),rng.uniform(-.035,.025)))
                w = Vector((-d.y,d.x,.025))*.54
                growth.add([p,p+d*.42+w,p+d,p+d*.43-w,p+d*.44+Vector((0,0,.011))],
                           [(4,1,0),(4,2,1),(4,3,2),(4,0,3)],rng.choice([moss,olive]))
    add('Park trellis and caps',gate,.005)
    add('Ashlar running bond',stone,.002)
    add('Climbing vines',growth)
    for x in (-70.436,-67.016):
        y = -986.87
        z = hit(x,y)[0]
        for low,high,r,R,k in ((-.062,.047,.101,.103,graphite),(.047,.711,.065,.065,metal),
                               (.711,.747,.068,.068,iron),(.747,.782,.068,.048,metal)):
            fix.stem((x,y,z+low),(x,y,z+high),r,R,k,16)
        volume('Gate bollard',(x,y,z+.37),[.132,.132,.83])
    add('Gate straps and side posts',fix)

    # West lawn. UBC route 5435 records stairs on this branch. The east
    # leg (5913) stays a continuous slope. Set each tread high enough over
    # the actual crossfall to clear the earlier 12 mm surface relief.
    steps,edges,rails = Form(),Form(),Form()
    x0 = -99.934
    width = 3.168
    y0 = -956.09
    run = .773
    levels = [hit(x0,y0)[0]]
    for i in range(9):
        y = y0+i*run
        zs = [hit(x0+width*j/12,y+run)[0] for j in range(-6,7)]
        h = max(zs)+.023
        rise = h-levels[-1]
        assert .092<rise<.204,(i,rise)
        levels.append(h)
        lower = h-.329
        steps.box((x0,y+.5*run,(h+lower)*.5),(width,run,h-lower),patch if i%4 else cast)
        edges.box((x0,y+.024,h+.0015),(width-.011,.043,.003),tile[3])
        for j in range(2):
            edges.box((x0,y+.057+j*.017,h+.0015),(width-.009,.006,.003),joint)
        for side in (-1,1):
            edges.box((x0+side*.529,y+.5*run,h+.0015),(.007,run-.025,.003),tile[3])
        counts['stair_tops'].append([x0,round(y+run*.5,4),round(h,4)])
    counts['stair_rise_m'] = round(levels[-1]-levels[0],4)
    counts['max_riser_m'] = round(max(b-a for a,b in zip(levels,levels[1:])),4)
    add('West lawn stair flight',steps,solid=True)
    add('Stair nosings and joints',edges)
    for side in (-1,1):
        x = x0+side*(width*.5-.101)
        chain = []
        for i in range(0,9,2):
            y = y0+i*run+.164
            h = levels[i+1]
            p = Vector((x,y,h+.926))
            rails.stem((x,y,h-.081),p,.023,.023,graphite,12)
            rails.stem((x,y,h),(x,y,h+.018),.074,.071,iron,16)
            for dx in (-.039,.039):
                for dy in (-.035,.035):
                    rails.stem((x+dx,y+dy,h+.016),(x+dx,y+dy,h+.031),.009,.009,metal,6)
            chain.append(p)
        for a,b in zip(chain,chain[1:]):
            rails.stem(a,b,.026,.026,graphite,12)
        for a,s in ((chain[0],-1),(chain[-1],1)):
            b = a+Vector((0,s*.378,0))
            c = b+Vector((0,s*.056,-.052))
            d = c+Vector((0,0,-.118))
            for start,end in ((a,b),(b,c),(c,d),(d,a-Vector((0,0,.170)))):
                rails.stem(start,end,.026,.026,graphite,12)
        volume('West handrail',(x,y0+4.0*run+.164,(levels[-1]+levels[1])*.5+.412),
               [.064,8*run+.91,levels[-1]-levels[1]+1.164])
    add('Dark handrails and footplates',rails)

    for name,eye,aim,lens in (
        ('BoulevardEdge',(-60.938,-973.90),(-71.194,-988.409,93.084),24.0),
        ('WestLawnSteps',(-99.076,-961.78),(-100.45,-951.425,92.673),25.4)):
        assert name not in scene.objects
        camera(col,name,point(eye,1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    counts['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    counts['colliders'] = sum('collider' in ob for ob in col.objects)
    return counts
