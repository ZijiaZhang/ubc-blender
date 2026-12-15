"""Chan Centre for the Performing Arts. Pending user testing.

The survey is expressed in the Garden frame. The large oval above the
plinth follows the roof pixels of the 1 m DSM, distinct from the footprint.
"""
from math import atan2, cos, hypot, pi, radians, sin, tan, tau
from random import Random

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, UID = "ChanCentre", "VBL10282"
VIEWS = ("ChanFront","ChanWest")
TAG = "CHAN | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Concert concrete":[1.296,1.275,1.217],"Pale cast":[1.576,1.52,1.374],
    "Warm board mark":[1.451,1.38,1.26], "Shaded return":[.911,.904,.839],
    "Runoff":[.631,.604,.558],"Plinth":[.52,.536,.527],
    "Roof gravel":[.393,.414,.422],"Trim":[1.061,1.025,.955]}.items()}
SCANS.update({TAG+"Granite":(GRIT,[.844,.827,.774]),
              TAG+"Paving":(GRIT,[1.176,1.12,1.054])})


# UBC CHAN, outside edge of the ground floor, 100 distinct stations.
RING = (
    (69.9067, 288.8441), (59.9775, 315.8745), (51.6011, 318.5819), (51.6428, 319.9981),
    (33.4524, 324.7797), (32.9254, 322.1356), (32.2739, 322.0222), (31.2629, 321.9164),
    (29.9043, 321.5063), (29.2767, 321.1332), (28.2878, 320.6771), (27.4635, 320.1108),
    (26.5735, 319.2464), (25.6338, 318.0926), (25.0670, 316.8412), (24.4673, 315.1724),
    (24.3781, 313.8607), (24.3746, 312.4185), (24.6183, 310.9854), (25.1770, 309.6589),
    (25.6755, 308.5432), (26.5462, 307.6012), (27.8477, 306.3916), (27.9299, 305.4577),
    (22.8185, 303.6939), (18.7797, 301.5104), (13.9146, 298.7017), (9.9803, 295.3708),
    (7.3669, 292.9074), (5.2292, 290.4888), (3.1678, 287.5598), (2.8350, 287.0595),
    (1.6632, 285.3007), (0.9306, 283.6482), (0.1589, 281.8795), (-0.6397, 278.3775),
    (-0.8794, 276.6996), (-0.8519, 276.0655), (-7.1108, 275.7476), (-7.0463, 274.8186),
    (-7.7998, 274.9565), (-9.0961, 275.0682), (-10.8626, 274.7536), (-11.8703, 274.4389),
    (-13.1586, 273.8860), (-14.3151, 273.0977), (-15.8699, 271.5154), (-16.6384, 270.2852),
    (-17.0947, 268.9819), (-17.4146, 267.8903), (-17.5665, 266.8634), (-17.5586, 265.5363),
    (-17.4065, 264.3739), (-17.0761, 263.3148), (-16.6077, 262.2061), (-15.9993, 261.1736),
    (-15.3874, 260.3284), (-14.6913, 259.7035), (-13.7214, 258.9205), (-12.6110, 258.2995),
    (-11.4914, 257.8469), (-10.3355, 257.6139), (-9.2575, 257.5561), (-8.0784, 257.5306),
    (-6.8622, 257.7752), (-5.8144, 258.0992), (-4.5550, 258.7105), (-3.4743, 259.3500),
    (-1.9053, 261.0890), (-1.7856, 261.0457), (-1.4704, 260.3583), (3.3830, 264.1269),
    (4.6016, 262.8424), (6.1661, 261.6438), (7.7384, 260.5029), (11.2591, 266.0402),
    (14.7420, 263.3887), (17.2559, 262.5594), (19.8676, 262.0757), (22.5879, 261.8412),
    (25.2328, 261.7396), (27.9345, 261.9090), (30.4468, 262.2075), (33.1705, 262.6654),
    (35.6135, 263.2533), (38.2517, 264.0466), (40.6648, 264.8894), (43.2100, 266.0549),
    (45.5782, 267.2862), (47.7623, 268.8080), (49.9057, 270.3831), (51.7650, 272.2803),
    (53.4876, 274.4913), (55.0242, 276.8636), (56.0130, 279.2260), (56.6167, 281.4923),
    (62.3106, 281.4972), (65.4575, 264.4562), (75.7156, 265.4643), (75.4474, 289.3173),
)


def volume(form,ring,lo,hi,side,cap):
    n = len(ring)
    base = [Vector((x,y,lo)) for x,y in ring]
    top = [Vector((x,y,hi)) for x,y in ring]
    triangles = tessellate_polygon([base])
    form.add(base+top,[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)]+
             [(c,b,a) for a,b,c in triangles],side)
    form.add(top,triangles,cap)


def panel(form,a,b,c,d,key):
    form.add((a,b,c,d),[(0,1,2),(0,2,3)],key)


def face(x,y,angle):
    m = Matrix.Rotation(angle,3,"Z")
    def block(form,u,d,z,w,t,h,key):
        form.box(Vector((x,y,z))+m @ Vector((u,-d,0)),(w,t,h),key,m)
    return block


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"174 | Crescent Road · Chan Centre",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC CHAN, UBC door inventory, HRDEM, Chan Centre level 1 plan and media kit"
    col["status"] = "Pending user testing"
    rng = Random(10282)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "chan_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        tex,tint = SCANS[label]
        tile = 2.989 if tex==CAST else 2.245
        mat = bpy.data.materials["Garden | Coping" if tex==CAST else "Garden | Grit"].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*tint,1.)
        return use(label,tile)

    def paint(name,rgb,rough=.47,metal=.16):
        key = "chan_"+name
        gm.basic(key,rgb,rough,metal,TAG+name)
        return key

    cast,ivory,warm,shade,wet,base,roof,edge,granite,slab = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,opal = map(use,("Garden | Pewter","Garden | Aluminium",
                                    "Street | Black gasket","Barber | Opal"))
    alloy = [paint("Silver "+str(i),tone,.345,.658) for i,tone in enumerate(
        ((.393,.439,.462),(.451,.489,.509),(.488,.508,.529),
         (.533,.551,.552),(.378,.431,.452),(.457,.486,.478)))]
    smoke = paint("Smoked glass",(.105,.187,.182),.218,.395)
    sea = paint("Pale glass",(.345,.636,.647),.258,.486)
    slate = paint("Dark seams",(.067,.084,.094),.328,.648)
    brass = paint("Anodized frame",(.116,.088,.063),.389,.547)
    leaves = [paint("Creeper "+str(i),c,.641,.0) for i,c in enumerate(
        ((.03,.069,.008),(.064,.108,.015),(.048,.128,.019),
         (.092,.146,.023),(.134,.175,.037),(.185,.206,.052)))]
    core,hall,tiles,crown,lobby,portal,cap,canopy,doors,steps,trim,ivy,sign = (Form() for _ in range(13))
    count = dict(diamonds=0,canopy_ribs=0,doorways=0,leaves=0,treads=0)

    # The secondary Theatre and stage/service wing have separate roof
    # heights. The hall does not continue over the curved lobby or stairs.
    def inward(i):
        (a,b),(c,d) = RING[i-1],RING[i+1]
        w = hypot(c-a,d-b)
        return ((b-d)/w,(c-a)/w)

    def ledge(i,z):
        x,y = RING[i]
        u,v = inward(i)
        t = (88.517-z)*tan(radians(10))
        return Vector((x+t*u,y+t*v,z))

    lower = list(RING)
    for i in range(23,38):
        lower[i] = tuple(ledge(i,79.53).xy)
    # The main glass doors are a chord of the western rotunda.
    del lower[48:54]
    volume(core,lower,76.884,88.471,cast,roof)
    volume(cap,list(RING[:48])+list(RING[54:]),88.492,88.827,edge,roof)
    volume(core,list(RING[3:24])+[(39.777,301.824),(51.116,304.314)],88.483,94.116,warm,roof)
    volume(core,list(RING[96:])+[(65.042,288.712)],88.63,91.209,shade,roof)
    for k in (0,1,2,3,4,95,96,97,98,99):
        a,b = RING[k]
        c,d = RING[(k+1)%100]
        length = hypot(c-a,d-b)
        h = 88.832 if k in (0,1,2,95,99) else 94.128 if k<5 else 91.219
        f = face((a+c)/2,(b+d)/2,atan2(d-b,c-a))
        f(trim,0,.043,h,length+.05,.197,.131,zinc)
        for t in np.arange(1.32,length,2.07):
            f(trim,t-length*.5,.011,(79.+h)*.5,.019,.041,h-79.,shade)
        for z in np.arange(81.16,h-.32,1.194):
            f(trim,0,.014,z,length,.021,.015,shade)

    # Inclined glass following the edge of Dorothy Somerset Grove.
    for i in range(23,37):
        a,b = ledge(i,79.7),ledge(i+1,79.7)
        c,d = ledge(i+1,88.475),ledge(i,88.475)
        n = max(1,round((d-c).length/1.61))
        for j in range(n):
            p,s = a.lerp(b,j/n),d.lerp(c,j/n)
            q,r = a.lerp(b,(j+1)/n),d.lerp(c,(j+1)/n)
            for k in range(3):
                panel(lobby,p.lerp(s,k/3),q.lerp(r,k/3),q.lerp(r,(k+1)/3),
                      p.lerp(s,(k+1)/3),rng.choice(glass))
                trim.stem(p.lerp(s,k/3),q.lerp(r,k/3),.031,.031,slate,6)
            trim.stem(p,s,.043,.043,slate,8)
        lobby.stem(d,c,.134,.134,slate,10)
        if i%2:
            v = Vector((*inward(i),0.))
            x,y = (a-v*1.245).xy
            trim.stem((x,y,g(x,y)-.085),d-v*.046,.116,.072,steel,12)
            trim.stem((x,y,g(x,y)+.317),a.lerp(d,.437),.046,.046,zinc,8)

    # A roof fit to the contiguous 104.26–105.92 m DSM return. Separate
    # the silver diamond field from the dark substrate behind each joint.
    cx,cy = 30.722,282.041
    def oval(t,z,offset=0.):
        p,q = (25.555+offset)*cos(t),(17.068+offset)*sin(t)
        return Vector((cx+.9415*p-.3371*q,cy+.3371*p+.9415*q,z))

    volume(hall,[tuple(oval(i*tau/180,0.).xy) for i in range(180)],
           80.652,102.764,slate,roof)
    volume(hall,[tuple(oval(i*tau/180,0.,-.12).xy) for i in range(180)],
           102.734,104.804,ivory,roof)
    # Constant arc spacing rather than equal angles on the eccentric roof.
    fine = np.linspace(0,tau,1201)
    lengths = np.cumsum([0.]+[(oval(a,0.)-oval(b,0.)).length for a,b in zip(fine,fine[1:])])
    def ring(u,z,offset):
        return oval(float(np.interp(u%1.*lengths[-1],lengths,fine)),z,offset)
    n = 89
    low,high = 84.009,102.661
    dh = (high-low)/18
    for j in range(19):
        for i in range(n):
            u,z = (i+.5*(j%2))/n,low+j*dh
            v = .495/n
            t = .988*dh
            gap = .044
            points = [ring(u-v,z,gap),ring(u,z-t,gap),ring(u+v,z,gap),ring(u,z+t,gap)]
            if j in (0,18):
                points.pop(1 if j==0 else 3)
            key = rng.choice(alloy)
            p = ring(u,z,.079)
            if j in (0,18):
                tiles.add(points,[(0,1,2)],key)
            else:
                tiles.add(points+[p],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],key)
            count["diamonds"] += 1

    # Cantilevered light shelf on discrete brackets and an upper concrete
    # parapet. The curved soffit carries a dark inner drainage channel.
    for i in range(156):
        a,b = i/156,(i+1)/156
        for z,o,h,q,key in ((102.628,.06,102.733,.119,slate),
                             (103.339,-.103,103.405,1.016,sea),
                             (103.405,1.016,103.517,1.016,sea),
                             (103.517,1.016,103.45,-.103,sea),
                             (104.738,-.084,104.917,-.084,zinc),
                             (104.917,-.084,104.918,-.349,zinc)):
            panel(crown,ring(a,z,o),ring(b,z,o),ring(b,h,q),ring(a,h,q),key)
        if i%2==0:
            for z,o,h,q,r in ((102.624,.008,103.408,.952,.062),
                              (103.075,-.125,103.417,1.086,.049),
                              (103.411,-.133,103.475,1.126,.046)):
                crown.stem(ring(a,z,o),ring(a,h,q),r,r*.721,steel,8)
            count["canopy_ribs"] += 1
        if i%13==0:
            crown.stem(ring(a,88.679,.075),ring(a,102.688,.075),.041,.041,zinc,8)

    # Round box-office drum above the chordal bank of three entrance
    # doors. Keep the board joints and staining separate from the glazing.
    rx,ry,rr = -8.8752,266.2534,8.7408
    def drum(t,z,r=rr):
        return Vector((rx+r*cos(t),ry+r*sin(t),z))

    volume(portal,[tuple(drum(i*tau/128,0.).xy) for i in range(128)],
           87.784,92.165,cast,roof)
    for i in range(96):
        a,b = i*tau/96,(i+1)*tau/96
        for lo,hi,key in ((87.786,90.238,cast),(90.262,91.866,shade),
                          (91.866,92.128,wet),(92.128,92.192,steel)):
            r = rr+.036
            panel(portal,drum(a,lo,r),drum(b,lo,r),drum(b,hi,r),drum(a,hi,r),key)
        if i%4==0:
            trim.stem(drum(a,87.773,rr+.037),drum(a,92.145,rr+.037),.013,.013,edge,6)
        v = a+rng.random()*(b-a)
        p = drum(v,92.139,rr+.049)
        q = drum(v,92.089-rng.random()**2*1.587,rr+.049)
        trim.stem(p,q,.043,.005,wet,5)
    for i in range(10):
        a = pi-.483+i*.0966
        b = a+.0966
        panel(lobby,drum(a,84.076),drum(b,84.076),drum(b,87.814),drum(a,87.814),
              rng.choice(glass))
        trim.stem(drum(a,84.014),drum(a,87.836),.036,.036,brass,8)
        canopy.stem(drum(a,87.792),drum(b,87.792),.051,.051,brass,8)
    for i in range(9):
        a = pi+(i-4)*.122
        p = Vector((-16.632,ry-8.731*sin(a-pi),84.136))
        q = Vector((-19.887,ry-9.709*sin(a-pi),84.402))
        canopy.stem(p,q,.093,.054,slate,8)
        canopy.stem(p-Vector((0,0,.186)),q,.066,.052,slate,8)
        if i<8:
            b = a+.122
            r = Vector((-19.887,ry-9.709*sin(b-pi),84.402))
            s = Vector((-16.632,ry-8.731*sin(b-pi),84.136))
            panel(canopy,p,q,r,s,smoke)
            panel(canopy,s,r,q,p,smoke)
            canopy.stem(q,r,.057,.057,steel,8)

    def entrance(x,y,angle,n=1,width=1.25,main=False):
        z = g(x+.36*sin(angle),y-.36*cos(angle))+.034
        b = face(x,y,angle)
        b(doors,0,.057,z+1.404,width+.151,.124,2.858,black)
        b(doors,0,.146,z+2.502,width-.038,.055,.518,glass[4])
        for i in range(n):
            pitch = width/n
            u = pitch*(i+.5)-width*.5
            b(doors,u,.152,z+1.218,pitch-.113,.051,2.027,glass[1 if main else 3])
            b(doors,u,.187,z+.117,pitch-.091,.071,.173,zinc)
            b(doors,u,.194,z+2.152,.287,.0842,.067,steel)
            for h in (.893,1.216):
                b(doors,u+pitch*.35,.221,z+h,.034,.209,.036,zinc)
            b(doors,u+pitch*.35,.309,z+1.034,.033,.034,.441,zinc)
            count["doorways"] += 1
        for i in range(n+1):
            b(doors,width*(i/n-.5),.164,z+1.413,.087,.145,2.816,zinc if main else steel)
        for h in (.038,2.228,2.851):
            b(doors,0,.171,z+h,width+.132,.151,.083,zinc if main else steel)
        b(doors,0,.218,z+.019,width+.17,.262,.038,edge)
        return z

    z = entrance(-16.632,ry,-pi/2,3,3.419,True)
    main = face(-16.632,ry,-pi/2)
    for side in (-1,1):
        for i in range(3):
            main(doors,side*(2.095+i*.762),.139,z+1.411,.743,.128,2.766,rng.choice(glass))
            main(doors,side*(2.468+i*.763),.196,z+1.411,.063,.116,2.812,zinc)
        main(doors,side*2.867,.198,z+2.244,2.27,.076,.046,zinc)
    for x,y,angle,n,w in ((1.412,262.596,.662,1,1.136),(64.813,301.927,1.923,1,1.273),
                          (58.874,281.494,0.,1,1.312),(75.588,285.962,pi*.5,1,1.228),
                          (55.778,317.232,2.828,1,1.24),(31.73,321.986,3.304,1,1.172),
                          (23.663,302.168,-2.793,3,3.375),(-3.319,275.94,-3.098,1,1.173)):
        entrance(x,y,angle,n,w)

    # Main street lettering on the leading edge of the suspended canopy.
    curve = bpy.data.curves.new("Chan canopy pattern","FONT")
    curve.body = "CHAN CENTRE FOR THE PERFORMING ARTS"
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = .291
    curve.space_character = 1.437
    curve.resolution_u = 3
    label = bpy.data.objects.new("Letter source",curve)
    col.objects.link(label)
    drawn = label.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pattern = drawn.to_mesh()
    try:
        extent = max(abs(v.co.x) for v in pattern.vertices)
        sign.add([(-19.968,ry-4.434*v.co.x/extent,84.579+v.co.y) for v in pattern.vertices],
                 [f.vertices[:] for f in pattern.loop_triangles if f.area>1e-7],opal)
    finally:
        drawn.to_mesh_clear()
        bpy.data.objects.remove(label,do_unlink=True)
        bpy.data.curves.remove(curve)

    # Loose runs of ivy descend the southeastern quadrant of the drum.
    for i in range(84):
        a = 3.689+i*.0161
        top = 90.384+1.066*sin(i*.092)+rng.uniform(-.632,.611)
        start = 84.368+.837*cos(a*4)
        for j in range(59):
            z = rng.uniform(start,top)
            t = a+.041*sin(z*.963+i*.081)+rng.uniform(-.019,.019)
            rad = rr+rng.uniform(.081,.234)
            p = drum(t,z,rad)
            w = rng.uniform(.063,.146)
            q = Vector((-sin(t),cos(t),0.))*w
            u = Vector((0,0,1.31*w))
            center = p+Vector((cos(t),sin(t),0.))*w*.56
            ivy.add([p-q,p-u,p+q,p+u,center],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
                    rng.choice(leaves))
            count["leaves"] += 1

    # The western stair is split around the landing west of the circular
    # planting island. The terrain remains continuous below the nosings.
    for x,w,start,end,n in ((-31.99,7.306,254.345,256.871,9),(-31.99,7.306,257.23,260.977,8)):
        for k in range(n):
            a,b = start+(end-start)*k/n,start+(end-start)*(k+1)/n
            p,q = x-w/2,x+w/2
            for j in range(6):
                u,v = p+j*w/6,p+(j+1)*w/6-.008
                z1,z2 = g(u,a)+.019,g(v,a)+.019
                row = [(u,a,z1),(v,a,z2),(v,b,z2),(u,b,z1)]
                steps.add(row+[(xx,yy,zz-.312) for xx,yy,zz in row],
                          [(0,1,2),(0,2,3),(1,5,6,2),(2,6,7,3),(3,7,4,0)],slab)
                steps.stem((u,b,z1-.022),(v,b,z2-.022),.015,.015,granite,6)
            count["treads"] += 1
        for dx in (-3.48,-.141,.141,3.48):
            u = x+dx
            old = None
            for y in np.linspace(start-.041,end+.046,4):
                z = g(u,y)
                p = Vector((u,y,z+.975))
                trim.stem((u,y,z-.039),p,.026,.026,steel,8)
                if old is not None:trim.stem(old,p,.031,.031,zinc,8)
                old = p
    for j in range(7):
        for i in range(16):
            x,y = -32.276+i*.766,264.819+j*.597
            if x> -25.84 and y>267.452+(x+25.84)*.227:continue
            a,b = x+.757,y+.59
            points = [(u,v,g(u,v)+.016) for u,v in ((x,y),(a,y),(a,b),(x,b))]
            steps.add(points,[(0,1,2),(0,2,3)],slab if rng.random()>.069 else granite)
    for x,y in ((-27.81,260.22),(-36.368,256.97),(-20.541,263.573)):
        z = g(x,y)
        trim.stem((x,y,z-.107),(x,y,z+3.442),.081,.043,slate,12)
        trim.stem((x,y,z+3.419),(x,y,z+3.521),.069,.136,steel,12)
        trim.crown((x,y,z+3.663),(.19,.19,.198),opal,rng,2)

    for title,form,edge in (("Street and stage",core,0.),("Concert hall",hall,0.),
            ("Folded scales",tiles,0.),("Light shelf",crown,0.),("Somerset glass",lobby,0.),
            ("Box office drum",portal,0.),("Lobby roof",cap,0.),("Canopy",canopy,0.),
            ("Public doors",doors,.004),("Arrival",steps,0.),("Details",trim,0.),
            ("Creeper",ivy,0.),("Lettering",sign,0.)):
        obj = gm.asset(col,TAG+title,form,edge,np.mean(form.v,axis=0))
        obj.parent = frame
        if edge:obj.modifiers[0].segments = 2
        if form in (core,hall):obj["collider"]="mesh"
    for key,x,y,aim,lens in ((VIEWS[0],-3.81,240.026,(16.769,266.626,94.548),26.3),
                              (VIEWS[1],-35.699,266.451,(-14.61,266.218,86.238),26.125)):
        camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent = frame
    return dict(uid=UID,cameras=list(VIEWS),meshes=sum(o.type=="MESH" for o in col.objects),
                trimeshes=2,**count)
