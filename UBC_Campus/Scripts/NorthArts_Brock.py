"""Brock Hall, VBL10331. East Mall heritage study in Garden metres."""
from math import atan2, cos, sin, pi, hypot
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Maquette import Form

MODULE, VIEW, UID = "BrockHall", "BrockFront", "VBL10331"
P = "BRCK | "
CAST = "Architecture/concrete_wall_007_base.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {P+k:(CAST,v) for k,v in {
    "Ivory stucco":[1.675,1.604,1.444], "Concrete":[1.328,1.283,1.186],
    "Grey granite":[.602,.624,.665], "Pale granite":[.885,.904,.911],
    "Rain darkened":[.447,.475,.488], "Roof bed":[.355,.326,.298],
    "Chimney brick":[1.026,.461,.342], "Paving":[1.154,1.166,1.191]}.items()}
SCANS.update({P+k:(WOOD,v) for k,v in {
    "Glazing bars":[.683,.379,.201], "Canopy":[1.39,.744,.341],
    "Shake A":[.446,.459,.451], "Shake B":[.514,.486,.455],
    "Shake C":[.396,.417,.424]}.items()})


def _outline(mesh,verts):
    # Recover the perimeter from the topological side wall, preserving both
    # circular entrances, the east bow and the clipped west window bays.
    edges = {}
    for face in mesh.polygons:
        ids = list(face.vertices)
        high = [k for k in ids if verts[k][2]>95]
        if len(high)!=2:
            continue
        a,b = high
        for i,j in ((a,b),(b,a)):
            edges.setdefault(i,[]).append(j)
    assert len(edges)==101 and all(len(k)==2 for k in edges.values())
    seq = [min(edges)]
    while len(seq)<len(edges):
        seq.append(next(k for k in edges[seq[-1]] if k not in seq))
    poly = [tuple(verts[k][:2]) for k in seq]
    def area(row):
        return .5*sum(a*d-b*c for (a,b),(c,d) in zip(row,row[1:]+row[:1]))
    if area(poly)<0:poly.reverse()
    assert abs(area(poly)-3602.91)<.15
    return poly


def _clip(points,axis,bound,side):
    out = []
    for a,b in zip(points,points[1:]+points[:1]):
        inside = side*(a[axis]-bound)>=0
        if inside:out.append(a)
        if inside != (side*(b[axis]-bound)>=0):
            t = (bound-a[axis])/(b[axis]-a[axis])
            out.append(tuple(u+t*(v-u) for u,v in zip(a,b)))
    return out


def _tier(form,ring,lo,hi,side,top):
    n = len(ring)
    pts = [Vector((x,y,z)) for z in (lo,hi) for x,y in ring]
    cap = tessellate_polygon([pts[:n]])
    form.add(pts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)] +
             [(c,b,a) for a,b,c in cap],side)
    form.add(pts[n:],cap,top)


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    old = scene.objects["BLD_BRCK_BrockHall_Blockout"]
    assert old["uid"]==UID and "BRCK | Campus envelope" in scene.objects
    xf = world.inverted() @ old.matrix_world
    points = np.array([xf @ v.co for v in old.data.vertices])
    assert abs(points[:,2].max()-100.8672)<.002
    ring = _outline(old.data,points)
    col = group(scene,"119 | East Mall · Brock Hall",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC 10331, VSBL10174 and 10173, HRDEM, UBC Centennial and 2007/2025 west views"
    tin = Grade(scene)
    rng = Random(10331)
    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)
    def use(name,scale=1.):
        key = "brck_"+name
        gm.materials[key],gm.meters[key] = bpy.data.materials[name],scale
        return key
    def scan(name):
        label = P+name
        tex,tint = SCANS[label]
        m = bpy.data.materials["Garden | Cedar" if tex==WOOD else "Garden | Coping"].copy()
        m.name = label
        k = 1.655 if tex==WOOD else 2.75
        m["metres_per_tile"] = k
        node = next(n for n in m.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*tint,1.)
        return use(label,k)
    stucco,cast,stone,pale,wet,roof,brick,slab,bars,amber,*shakes = [scan(k[len(P):]) for k in SCANS]
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    black,steel,zinc,opal,soil = [use(k) for k in ("Street | Black gasket","Garden | Pewter",
                                       "Garden | Aluminium","Barber | Opal","Garden | Earth")]
    core,tiers,roofing,stonework,walls,windows,iron,details,paths,garden,annex = (Form() for _ in range(11))
    counts = dict(lights=0,shingles=0,approach_units=0)

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(P+name,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = (x,y,z)
        ob["size_m"] = [w,d,h]
        ob["collider"] = "box"
        ob.empty_display_size = .034

    def face(x,y,a):
        rot = Matrix.Rotation(a,3,"Z")
        def put(f,u,d,z,w,t,h,m):
            f.box(Vector((x,y,z))+rot@Vector((u,-d,0)),(w,t,h),m,rot)
        return put

    # A low, closed plinth supplies one exact continuous collision shell.
    # Subdivide only above it. The Annex demolished for Brock Commons is
    # outside this UID and must stay outside this generation.
    _tier(core,ring,79.35,89.724,stucco,roof)
    west = _clip(ring,0,165.46,-1)
    _tier(tiers,_clip(west,1,59.31,-1),89.724,92.607,stucco,roof)
    _tier(tiers,_clip(west,1,90.198,1),89.724,92.473,stucco,roof)
    east = _clip(ring,0,165.46,1)
    _tier(tiers,east,89.724,93.924,cast,roof)
    tiers.box((178.482,75.571,96.002),(11.22,18.71,4.166),cast)
    tiers.box((178.482,75.571,98.066),(11.304,18.77,.133),roof)
    for side in (-1,1):
        for j in range(23):
            details.box((178.482+side*5.628,75.57,94.73+j*.098),(.11,15.4,.064),steel)
    # The long hip-free roof ends in two masonry stacks. Lay individual
    # courses in each sloped plane, breaking the joint at every other row.
    ridge = 147.147
    centre = 74.76
    span = 32.382
    za,zb = 97.097,91.538
    tiers.box((147.16,centre,90.563),(17.203,span,1.694),stucco)
    for sign,half in ((-1,8.88),(1,8.92)):
        angle = atan2(za-zb,half)*sign
        rot = Matrix.Rotation(angle,3,"Y")
        run = hypot(za-zb,half)
        pivot = Vector((ridge,centre,za))
        def place(a,b,h,w,d,t,m):
            roofing.box(pivot+rot@Vector((sign*a,b,h)),(w,d,t),m,rot)
        place(run*.5,0.,-.083,run,span,.173,roof)
        for row in range(31):
            pitch = run/31
            n = 54 + row%2
            for i in range(n):
                place((row+.497)*pitch,(i+.5)*span/n-span*.5,rng.uniform(.011,.023),
                      pitch-.002,span/n-.009,.033,rng.choice(shakes))
                counts["shingles"] += 1
        x = ridge+sign*half
        iron.box((x,centre,zb-.115),(.197,span+.198,.205),steel)
        for y in (59.711,89.81):
            iron.stem((x,y,85.331),(x,y,zb-.14),.065,.065,steel,10)
    roofing.box((ridge,centre,za+.05),(.258,span+.04,.143),wet)
    for y in (59.572,89.995):
        walls.box((ridge,y,96.457),(1.045,1.291,3.157),stucco)
        for j in range(24):
            stonework.box((ridge,y,97.844+j*.105),(.937,1.168,.096),brick)
        walls.box((ridge,y,100.395),(1.112,1.305,.161),wet)

    # Original western wall. The tall frames have three transoms and dark
    # casements in the current photographs. Lay real masonry courses below.
    def window(b,u,base,w,h,cols,rows,out=.09):
        b(windows,u,out,base+h*.5,w,.068,h,black)
        for col_idx in range(cols):
            x = u-w*.5+(col_idx+.5)*w/cols
            for j in range(rows):
                b(windows,x,out+.05,base+(j+.5)*h/rows,w/cols-.073,.038,
                  h/rows-.084,rng.choice(glass))
                counts["lights"] += 1
        for i in range(cols+1):
            b(windows,u-w*.5+i*w/cols,out+.082,base+h*.5,.073,.103,h+.069,bars)
        for j in range(rows+1):
            b(windows,u,out+.092,base+j*h/rows,w+.091,.101,.098,bars)
        b(walls,u,out+.093,base-.064,w+.263,.255,.106,cast)

    b = face(138.484,centre,-pi/2)
    for i in range(7):
        u = (i-3)*4.218
        # Sloping old walls deviate from Garden axes by several cm.
        window(b,u,85.687,1.772,4.735,2,3,.16)
        for side in (-1,1):
            b(walls,u+side*.997,.181,88.032,.118,.463,4.981,stucco)
        b(walls,u,.183,90.562,2.113,.456,.228,stucco)
    for row in range(6):
        n = 36+row%2
        for j in range(n):
            b(stonework,(j+.5)*31/n-15.5,.157,84.036+row*.27,31/n-.016,
              rng.uniform(.354,.432),.255,rng.choice((stone,stone,pale,wet)))
    b(walls,0.,.264,85.535,30.979,.405,.14,cast)
    # Painted projecting bays and glazed entrances on the two end wings.
    for x,y,base in ((134.461,50.707,84.62),(134.762,55.678,84.62),
                     (135.037,93.868,84.596),(134.157,99.232,84.588)):
        f = face(x,y,-pi/2)
        w = 2.91 if y in (55.678,93.868) else 2.31
        window(f,0.,base,w,6.291,3,4)
        for hand in (-1,1):
            f(walls,(w*.5+.201)*hand,.074,base+3.36,.332,.36,7.203,stucco)
        f(walls,0.,.064,92.448,w+1.54,.339,.159,cast)
    for y in (60.443,89.091):
        z = g(137.98,y)
        f = face(138.447,y,-pi/2)
        window(f,0.,z+.28,1.549,2.393,2,2,.155)
        f(details,0.,.672,z+2.891,2.433,1.776,.196,cast)
        for step in range(3):
            f(paths,0.,.47+step*.386,z+.183-step*.095,2.174,.398,.198,stone)
    for y,sign,x0,x1 in ((47.634,-1,134.47,142.05),(45.72,-1,142.2,155.46),
                          (101.603,1,134.2,142.008),(103.805,1,142.143,161.531)):
        f = face((x0+x1)*.5,y,pi if sign==1 else 0.)
        n = round((x1-x0)/3.366)
        for i in range(n):
            for base in (85.012,88.823):
                window(f,(i+.5)*(x1-x0)/n-(x1-x0)*.5,base,1.629,2.15,2,1,.199)
        f(walls,0.,.013,92.511,x1-x0,.345,.145,cast)

    # Suspended wood trellis, photographed on the modern west elevation.
    for j in range(39):
        details.box((137.174,67.483+j*.387,88.507),(2.498,.142,.106),amber)
    for y in (67.477,71.16,74.844,78.53,82.214):
        iron.box((136.881,y,88.398),(3.211,.119,.158),steel)
        iron.stem((135.355,y,88.424),(135.807,y,91.619),.072,.073,steel)
        iron.stem((135.77,y,91.218),(138.322,y,90.139),.035,.035,steel)
    iron.box((135.409,74.877,88.453),(.163,14.974,.144),steel)

    _east(ring,face,annex,windows,details,glass,cast,steel,black,zinc)
    _entry(g,solid,paths,iron,garden,counts,slab,cast,pale,stone,black,zinc,opal,soil,rng)
    for label,form,edge in (
            ("Survey plinth",core,0.),("Flat roof tiers",tiers,0.),
            ("West roof courses",roofing,0.),("Random ashlar",stonework,.006),
            ("Stucco returns",walls,.006),("Timber window lattice",windows,0.),
            ("Ironwork and lamps",iron,0.),("Suspended trellis",details,0.),
            ("East wing bands",annex,0.),("East Mall paving",paths,0.),("Court beds",garden,0.)):
        obj = gm.asset(col,P+label,form,edge,np.mean(form.v,axis=0))
        obj.parent = frame
        if edge:obj.modifiers[0].segments = 2
        if form is core:obj["collider"]="mesh"
    x,y = 116.247,85.72
    camera(col,VIEW,(x,y,g(x,y)+1.64),(138.467,79.12,89.82),20.18).parent = frame
    return dict(uid=UID,camera=VIEW,meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),trimeshes=1,**counts)


def _east(ring,face,annex,panes,details,glass,cast,steel,black,zinc):
    # Trace the real fillets as short chords. Restrict undetailed returns
    # to the measured shell. No reconstruction of the demolished Annex.
    for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]):
        a,b = (x+u)*.5,(v+y)*.5
        if a<165.462:
            continue
        span = hypot(u-x,v-y)
        if span<.091:
            continue
        f = face(a,b,atan2(v-y,u-x))
        f(annex,0.,.011,93.911,span+.012,.225,.164,zinc)
        if 173.9<a<178.5 and (b<52.3 or b>97.8):
            f(panes,0.,.049,86.733,span+.002,.079,3.664,glass[2])
            f(annex,-span*.5,.093,86.739,.045,.082,3.658,steel)
            f(annex,0.,.227,88.554,span+.063,.675,.135,cast)
            continue
        if span<.46:continue
        n = max(1,round(span/2.894))
        for z in (86.81,90.821):
            f(annex,0.,.054,z,span,.141,2.216,black)
            for j in range(n):
                d = span*(j+.5)/n-span*.5
                f(panes,d,.134,z,span/n-.051,.043,2.094,glass[(j+2)%5])
                f(annex,d-span/(2*n),.162,z,.073,.126,2.404,zinc)
                if span/n>2.:
                    f(annex,d,.162,z,.05,.101,2.343,steel)
            f(annex,0.,.184,z+.306,span,.075,.058,steel)
            f(annex,0.,.117,z-1.161,span,.284,.141,cast)
    for x,y,sign in ((176.762,50.695,1),(176.59,98.81,-1)):
        f = face(x,y,0 if sign==1 else pi)
        for hand in (-1,1):
            d = hand*.472
            f(annex,d,.235,86.132,.943,.15,2.403,zinc)
            f(panes,d,.319,86.16,.81,.028,2.181,glass[1])
            f(details,hand*.144,.397,86.018,.035,.102,.511,steel)
        f(annex,0.,.592,88.48,3.096,1.845,.164,cast)


def _entry(g,solid,paths,iron,garden,counts,slab,cast,pale,stone,black,zinc,opal,soil,rng):
    for a,b,c,d,n,m in ((125.046,127.366,54.071,97.481,2,36),
                        (127.377,138.062,63.927,65.833,9,2),
                        (127.377,137.991,85.312,87.895,9,2),
                        (131.106,132.677,65.839,85.309,2,16),
                        (136.457,138.228,61.541,63.924,2,2),
                        (136.457,138.228,65.84,85.309,2,16),
                        (174.621,179.947,43.788,50.246,5,6)):
        for i in range(n):
            for j in range(m):
                x,y = a+i*(b-a)/n,c+j*(d-c)/m
                xx,yy = x+(b-a)/n-.011,y+(d-c)/m-.011
                pts = [(u,v,g(u,v)+.017) for u,v in ((x,y),(xx,y),(xx,yy),(x,yy))]
                paths.add(pts+[(u,v,z-.077) for u,v,z in pts],
                          [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                          cast if j%5==3 else slab)
                counts["approach_units"] += 1
    # Heights and rock distribution estimated from the modern west views.
    # Leave trunks to the survey. Keep the narrow path between the beds.
    for a,b,c,d in ((127.58,131.049,67.12,85.16),(132.746,136.38,65.961,85.217)):
        for i in range(21):
            y = c+(i+.5)*(d-c)/21
            for x in (a,b):
                z = g(x,y)
                garden.box((x,y,z+.046),(.098,(d-c)/21-.015,.23),stone)
            z = g((a+b)/2,y)
            garden.box(((a+b)*.5,y,z+.012),(b-a-.054,(d-c)/21+.002,.12),soil)
        for j in range(32):
            x,y = rng.uniform(a+.47,b-.47),rng.uniform(c+.51,d-.51)
            r = rng.uniform(.114,.468)
            garden.crown((x,y,g(x,y)+.121),(r,r*.73,r*.606),rng.choice((stone,stone,pale)),rng,1)
    for x,y in ((128.007,68.714),(128.032,81.331)):
        z = g(x,y)
        iron.stem((x,y,z-.086),(x,y,z+3.568),.068,.048,black,12)
        iron.stem((x,y,z-.051),(x,y,z+.378),.117,.078,black,14)
        for j in range(12):
            t,u = (j-6)*pi/12,(j-5)*pi/12
            iron.stem((x,y,z+3.647+.253*sin(t)),(x,y,z+3.647+.253*sin(u)),
                      max(.003,.253*cos(t)),max(.003,.253*cos(u)),opal,16)
        iron.stem((x,y,z+3.625),(x,y,z+3.67),.263,.263,zinc,16)
        solid("Globe post",x,y,z+1.83,.154,.154,3.75)
