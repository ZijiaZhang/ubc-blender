"""Roy Barnett Recital Hall entrance and Memorial Road approach.

UBC School of Music, VBL10101. Garden metres. See NorthArts_Music.md
for the extent of the photo evidence and the two roof height samples.
"""
from math import cos, sin, pi, tau
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Maquette import Form

MODULE = "MusicMall"
VIEW = "MusicFront"
UID = "VBL10101"
PREFIX = "MUSC | "
W, E, S, N = -210.271, -180.619, 92.459, 139.653
X, Y = (W+E)*.5, (S+N)*.5
PORTAL = -188.709
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
CAST = "Architecture/concrete_wall_007_base.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {
    PREFIX+"Pebble A": (GRIT, [1.28,1.067,.867]),
    PREFIX+"Pebble B": (GRIT, [1.243,1.032,.854]),
    PREFIX+"Pebble C": (GRIT, [1.315,1.093,.925]),
    PREFIX+"Precast": (CAST, [1.253,1.216,1.168]),
    PREFIX+"Chiselled ribs": (CAST, [.897,.888,.845]),
    PREFIX+"Staining": (CAST, [.622,.618,.602]),
    PREFIX+"Paving": (GRIT, [1.022,1.003,.974]),
    PREFIX+"Inlay": (CAST, [.377,.283,.246]),
    PREFIX+"Seat oak": (WOOD, [1.623,.935,.48]),
}


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    old = scene.objects["BLD_MUSC_MusicBuilding_Blockout"]
    assert old["uid"] == UID and scene.objects["MUSC | Distant bay study"]["window_bays"] == 230
    xf = world.inverted() @ old.matrix_world
    rim = np.array([xf @ v.co for v in old.data.vertices if (xf @ v.co).z > 100])
    assert len(rim)==4 and abs(rim[0,2]-106.961)<.002
    assert max(np.linalg.norm(rim[:,:2]-(x,y),axis=1).min() for x in (W,E) for y in (S,N))<.10
    col = group(scene, "105 | Memorial Road · Music Building", MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC MUSC, doors 707 and 1314 to 1319, HRDEM 1m, Built Rain City, Modtraveler"
    tin = Grade(scene)
    rng = Random(10101)
    count = dict(slits=0, exits=0, ribs=0, pavers=0, treads=0, seats=0)

    def grade(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "musc_" + name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(name):
        label = PREFIX+name
        image,rgb = SCANS[label]
        original,tile = {CAST:("Coping",2.53),GRIT:("Grit",2.4),WOOD:("Cedar",1.65)}[image]
        mat = bpy.data.materials["Garden | "+original].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    def paint(label,rgb,metal=.12,rough=.5):
        key = "musc_" + label
        gm.basic(key,rgb,rough,metal,PREFIX+label)
        return key

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(PREFIX+name,None)
        col.objects.link(ob)
        ob.location = (x,y,z)
        ob.parent = frame
        ob.empty_display_size = .03
        ob["collider"] = "box"
        ob["size_m"] = [w,d,h]

    pebble = [scan("Pebble "+tag) for tag in "ABC"]
    cast, rib, stain, slab, brick, oak = [
        scan(k) for k in ("Precast","Chiselled ribs","Staining","Paving","Inlay","Seat oak")]
    steel, zinc, gasket, soil = [use(k) for k in (
        "Garden | Pewter","Garden | Aluminium","Street | Black gasket","Garden | Earth")]
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    enamel = paint("Graphite",(.031,.047,.051),.54,.371)
    roof = paint("Membrane",(.153,.151,.141),0.,.84)
    opal = paint("Opal",(.675,.693,.697),.08,.34)
    bronze = paint("Tinted aluminium",(.077,.067,.06),.463,.302)
    blue = paint("Recital hall blue",(.033,.061,.146),.063,.402)
    leaf = paint("Fern",(.071,.151,.042),0.,.62)
    tip = paint("New growth",(.182,.257,.076),0.,.55)
    blind = [paint("Blind "+str(j),tone,.16,.44) for j,tone in enumerate(
        [(.209,.223,.206),(.125,.135,.134),(.284,.306,.299)])]
    core, wall, details, panes, reveals, grotto, foyer, signs, pavement, site, herbs = (
        Form() for _ in range(11))

    # The south wall steps back under the overhanging upper floors. Model
    # the upper band between windows and hold the backing clear of glass.
    depth = .813
    width,length = E-W,N-S
    ydoor = S+depth
    base = 85.854
    lid = 90.56
    core.box((X,(ydoor+N)/2,(80.64+lid)/2),(width-.12,N-ydoor,lid-80.64),rib)
    solid("Base",X,(ydoor+N)/2,(80.64+lid)/2,width-.12,N-ydoor,lid-80.64)
    solid("Foyer screen",X,S+.603,87.718,width-1.667,.442,3.917)
    core.box((X,Y,(lid+99.22)/2),(width-.99,length-.99,99.22-lid),stain)
    solid("Upper floors",X,Y,(lid+99.35)/2,width,length,99.35-lid)
    core.box((X,Y,90.716),(width-.04,length-.04,.314),cast)
    core.box((X,Y,99.248),(width,length,.18),roof)

    def face(x,y,angle):
        rot = Matrix.Rotation(angle,3,"Z")
        def block(form,u,d,z,w,t,h,key):
            pos = Vector((x,y,z))+rot @ Vector((u,-d,0.))
            form.box(pos,(w,t,h),key,rot)
        return block

    # South elevation traced in ratios from Chris Miller's frontal view.
    # Other returns share the construction, with approximate slit intervals.
    holes = (-14.232,-8.502,-7.733,-1.967,1.967,7.733,8.502,14.232)
    flanks = (-22.889,-16.962,-16.213,-10.14,-9.37,-3.29,-2.52,
              2.52,3.29,9.37,10.14,16.213,16.962,22.889)
    for axis, b, span, slits in (
            ("S",face(X,S,0),width,holes), ("N",face(X,N,pi),width,holes),
            ("W",face(W,Y,-pi/2),length,flanks), ("E",face(E,Y,pi/2),length,flanks)):
        front = axis=="S"
        for lo,hi in ((lid,91.458),(94.601,95.07),(98.38,99.255)):
            for i,j in ([(-width*.5,-1.378),(1.378,width*.5)] if front else [(-span*.5,span*.5)]):
                b(wall,(i+j)/2,-.294,(lo+hi)/2,j-i,.576,hi-lo,cast)
                for u in np.arange(i+2.26,j,2.26):
                    b(details,u,-.002,(lo+hi)/2,.012,.014,hi-lo,stain)
        b(wall,0.,-.03,99.306,span+.062,.29,.147,zinc)
        b(details,0.,.047,99.227,span,.077,.018,stain)
        for lo,hi in ((91.458,94.601),(95.07,98.38)):
            z = (lo+hi)*.5
            openings = [(u-.222,u+.222) for u in slits]
            if front: openings.append((-1.378,1.378))
            prev = -span*.5
            for start,end in sorted(openings)+[(span*.5,span*.5)]:
                w = start-prev
                # Return the corner piers only to the adjacent jamb. A
                # full backing depth here would occlude the end slits.
                thick = .311 if prev==-span*.5 or start==span*.5 else .581
                b(wall,(start+prev)*.5,-.0135-thick*.5,z,w,thick,hi-lo,cast)
                if w>1.:
                    # Small gaps reveal the shadowed backing between panels.
                    sections = max(1,round(w/2.25))
                    for i in range(sections):
                        u = prev+w*(i+.5)/sections
                        b(wall,u,.004,z,w/sections-.016,.057,hi-lo-.019,rng.choice(pebble))
                prev = end
            for u in slits:
                count["slits"] += 1
                b(reveals,u,-.289,z,.442,.103,hi-lo,gasket)
                b(panes,u,-.219,z,.412,.017,hi-lo-.075,rng.choice(glass))
                b(reveals,u,-.094,lo+.023,.469,.261,.034,zinc)
                for side in (-1,1):
                    b(reveals,u+side*.206,-.189,z,.028,.065,hi-lo,steel)
                b(reveals,u,-.173,lo+.733,.426,.085,.034,zinc)
                if rng.random()<.63:
                    stop = rng.uniform(lo+.49,hi-.35)
                    b(panes,u,-.198,(stop+hi-.046)*.5,.378,.008,hi-.046-stop,rng.choice(blind))
                    b(reveals,u,-.182,stop,.38,.012,.022,steel)
                for k in (-.175,.175):
                    h = rng.uniform(.035,.235)
                    b(details,u+k,-.003,lo-h*.5,.022,.018,h,stain)
        if not front:
            n = round(span/1.19)
            for i in range(n):
                b(grotto,(i+.5)*span/n-span*.5,-.034,85.66,span/n-.012,.09,9.785,
                  rng.choice((rib,rib,rib,stain)))
                for j in range(8):
                    u = (i+(j+.51)/8)*span/n-span*.5
                    b(details,u,.021,85.66,.037,.045,9.76,rib)

    # The surface model resolves a single raised recital volume near the
    # southwest edge of the main roof. Keep the lower perimeter exposed.
    high = 104.135
    mx,my,mw,md = -200.927,110.48,16.54,23.827
    core.box((mx,my,101.69),(mw,md,4.81),cast)
    core.box((mx,my,104.078),(mw+.012,md+.012,.114),roof)
    for b,span in ((face(mx,my-md/2,0),mw),(face(mx,my+md/2,pi),mw),
                   (face(mx-mw/2,my,-pi/2),md),(face(mx+mw/2,my,pi/2),md)):
        n = round(span/2.5)
        for i in range(n):
            u = (i+.5)*span/n-span*.5
            b(wall,u,.017,101.263,span/n-.017,.055,3.778,rng.choice(pebble))
            b(details,u+span/(n*2),.011,103.578,.012,.026,.84,stain)
        b(details,0.,.019,high-.036,span+.093,.215,.148,zinc)

    # Project six UBC secondary entrances onto their facing walls, using
    # local grade at each one. The north frontage changes by over 3 m.
    for axis,x,y,angle in (("W",W,101.475,-pi/2),("E",E,99.479,pi/2),
                            *(("N",x,N,pi) for x in (-182.415,-184.805,-195.264,-200.8))):
        b = face(x,y,angle)
        h = grade(x+.081*sin(angle),y-.081*cos(angle))
        b(foyer,0.,.067,h+1.086,1.174,.096,2.251,enamel)
        b(foyer,0.,.125,h+1.058,1.017,.055,2.127,bronze)
        b(panes,0.,.158,h+1.586,.35,.018,.72,rng.choice(glass))
        b(foyer,.364,.193,h+.985,.163,.069,.039,zinc)
        b(foyer,0.,.099,h+2.168,1.175,.201,.076,zinc)
        count["exits"] += 1

    # Centre stair glazing, projecting rough-faced fins and foyer screen.
    b = face(X,S,0.)
    b(panes,0.,-.391,92.54,2.773,.049,12.934,glass[2])
    for u in (-.766,-.229,.229,.766):
        b(foyer,u,-.271,92.447,.072,.279,12.803,cast)
    for z in (89.951,93.071,96.18):
        b(foyer,0.,-.27,z,2.58,.273,.192,steel)
    b(foyer,0.,-.11,98.96,2.775,.616,.375,cast)
    for u in (-.766,.766):
        b(grotto,u,.153,92.609,.232,.695,13.668,rib)
        b(foyer,u,.128,99.431,.255,.777,.104,zinc)
        solid("Centre fin",X+u,S-.153,92.609,.232,.695,13.668)
        for i in range(5):
            b(details,u+(i-2)*.044,.518,92.61,.027,.065,13.604,cast)
        for z in (90.56,94.621,98.481):
            b(details,u,.521,z,.226,.076,.032,stain)
    b(grotto,0.,-.427,90.095,width-.217,.777,.863,rib)
    for lo,hi in ((W+.864,X-1.461),(X+1.461,PORTAL-.923),(PORTAL+.923,E-.864)):
        b(panes,(lo+hi)*.5-X,-depth+.033,87.72,hi-lo,.032,3.911,glass[1])
        n = round((hi-lo)/.449)
        for i in range(n+1):
            u = lo-X+(hi-lo)*i/n
            b(foyer,u,-.583,87.72,.066,.417,3.936,rib)
            b(details,u,-.369,87.72,.061,.019,3.932,cast)
            count["ribs"] += 1
    for u in (-width*.5+.464,-1.535,1.535,width*.5-.464):
        z = grade(X+u,S)
        b(grotto,u,-.472,(lid+z-.37)*.5,.578,.979,lid-z+.37,rib)
        solid("Portico pier",X+u,S+.472,(lid+z-.37)*.5,.578,.979,lid-z+.37)
        for j in range(13):
            b(details,u+(j-6)*.043,.023,(lid+z-.37)*.5,.02,.058,lid-z+.37,cast)

    # Door pair and historic blue hall board. Keep the two small signs
    # attached to the rough jamb and to the lintel, clear of the approach.
    b = face(PORTAL,ydoor,0.)
    b(foyer,0.,.14,base+1.904,1.922,.237,3.851,steel)
    for hand in (-1,1):
        u = hand*.449
        b(foyer,u,.279,base+1.065,.883,.071,2.119,zinc)
        b(panes,u,.322,base+1.135,.747,.026,1.867,glass[3])
        b(foyer,hand*.146,.387,base+.997,.188,.099,.047,steel)
        b(foyer,hand*.25,.406,base+.996,.031,.068,.267,zinc)
        b(foyer,hand*.354,.349,base+1.49,.162,.018,.218,bronze)
    b(signs,0.,.327,base+2.985,1.821,.061,1.466,blue)
    b(signs,1.98,.613,89.997,1.255,.045,.275,enamel)
    _letters(col,signs,zinc,"6361",PORTAL+1.787,ydoor-.641,89.997,.181)
    for text,z,size in (("UBC School of Music",89.11,.139),("Roy Barnett",88.809,.199),
                        ("Recital Hall",88.573,.199)):
        _letters(col,signs,opal,text,PORTAL,ydoor-.364,z,size)
    signs.box((X-.296,S-.614,86.765),(1.578,.116,.918),blue)
    _letters(col,signs,opal,"Music Building",X-.296,S-.678,86.939,.178)
    _letters(col,signs,opal,"School of Music",X-.296,S-.678,86.635,.107)
    _letters(col,signs,opal,"Roy Barnett Recital Hall",X-.296,S-.678,86.493,.086)
    for u in (-.92,.256):
        site.box((X+u,S-.6,86.169),(.098,.109,.942),zinc)
    solid("Music board",X-.296,S-.614,86.606,1.578,.158,1.275)
    _apron(pavement,site,herbs,grade,solid,rng,count,slab,brick,cast,rib,steel,
           zinc,enamel,oak,soil,leaf,tip,opal)
    for name, form, radius in (
            ("Main and upper roof",core,.008),("Aggregate panels",wall,.004),
            ("Relief and runoff",details,0.),("Glass and blinds",panes,0.),
            ("Sills and jambs",reveals,0.),("Bush hammered podium",grotto,0.),
            ("Fins and double doors",foyer,.003),("Recital hall signs",signs,0.),
            ("Inlaid Memorial paving",pavement,0.),("Memorial seats and rails",site,0.),
            ("Flowering planters",herbs,0.)):
        obj = gm.asset(col,PREFIX+name,form,radius,np.mean(form.v,axis=0))
        obj.parent = frame
        if radius:
            obj.modifiers[0].segments = 2
    x,y = -192.302,75.311
    camera(col,VIEW,(x,y,grade(x,y)+1.64),(-194.35,92.46,91.276),19.62).parent = frame
    return dict(uid=UID,camera=VIEW,meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)


def _letters(col,form,mat,text,x,y,z,size):
    curve = bpy.data.curves.new("Music building sign","FONT")
    curve.body = text
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.resolution_u = 3
    obj = bpy.data.objects.new("Sign pattern",curve)
    col.objects.link(obj)
    rendered = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = rendered.to_mesh()
    try:
        verts = [(x+v.co.x,y,z+v.co.y) for v in mesh.vertices]
        tris = [f.vertices[:] for f in mesh.loop_triangles if f.area>1.e-7]
        assert len(tris)>12
        form.add(verts,tris,mat)
    finally:
        rendered.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(curve)


def _apron(paving,site,herbs,g,solid,rng,count,slab,brick,cast,rib,steel,
           zinc,enamel,oak,soil,leaf,tip,opal):
    """Follow hardscape 692. Keep the lower plane trees, clear the mapped
    accessible route and leave continuous terrain as support at the nosings."""
    def paving_unit(a,b,c,d,material,step=False):
        lift = rng.uniform(.014,.018)
        pts = [(x,y,g(b if step else x,y)+lift)
               for x,y in ((a,c),(b,c),(b,d),(a,d))]
        drop = .225 if step else .078
        paving.add(pts+[(x,y,z-drop) for x,y,z in pts],
                   [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],material)
        count["pavers"] += 1

    # Aggregate slabs with frost joints and a contrasting inlaid grid.
    dx,dy = 3.233,3.057
    for i in range(8):
        for j in range(6):
            x = -197.46+i*dx
            y = 92.452-(j+1)*dy
            xx,yy = x+dx,y+dy
            if i==7 and j in (1,2,4,5):
                xx = -172.086
            for a in range(3):
                for b in range(3):
                    w,d = (xx-x-.154)/3,(dy-.154)/3
                    left,start = x+.151+w*a,y+.151+d*b
                    paving_unit(left,left+w-.009,start,start+d-.009,slab)
            paving_unit(x+.003,x+.141,y+.004,yy-.007,brick)
            paving_unit(x+.146,xx-.005,y+.004,y+.141,brick)
    for j in range(12):
        y = 92.461+j*.848
        for i in range(10):
            x = E+i*.857
            paving_unit(x,x+.849,y,y+.84,slab if i%4 else brick)

    # Memorial Road descends westward to the plane-tree beds. Split each
    # tread along the crossfall to keep the terrain crown below the stone.
    for i in range(24):
        a = -208.966+i*.47925
        b = a+.47725
        for j in range(4):
            y = 79.092+j*.8115
            yy = y+.81
            paving_unit(a,b,y,yy,rib if i in (0,23) else slab,True)
            z,u = g(b,y)+.017,g(b,yy)+.017
            site.add([(a+.028,y,z),(a+.071,y,z),(a+.071,yy,u),(a+.028,yy,u)],
                     [(0,1,2),(0,2,3)],steel)
        count["treads"] += 1
    for y in (79.039,82.386):
        last = None
        points = np.linspace(-208.96,-197.476,11)
        for x in points:
            z = g(x,y)
            rail = (x,y,z+.892)
            site.stem((x,y,z-.09),rail,.026,.026,steel,10)
            site.stem((x,y,z-.042),(x,y,z+.059),.067,.067,enamel,12)
            if last:
                site.stem(last,rail,.031,.031,zinc,10)
            last = rail
        solid("Memorial handrail",-203.218,y,85.027,11.545,.087,3.286)

    # Existing surveyed trees remain untouched. Surround the stem wells
    # on the lower terrace and leave the stair and east-west route open.
    for x,y,w,d in ((-210.406,74.32,2.764,3.36),(-210.405,80.711,2.743,3.349),
                    (-210.401,87.002,2.77,3.35)):
        z = g(x,y)+.121
        for sign in (-1,1):
            site.box((x+sign*w*.5,y,z),(.143,d,.438),cast)
            site.box((x,y+sign*d*.5,z),(w+.142,.143,.438),cast)
        site.box((x,y,z-.024),(w-.102,d-.152,.244),soil)
        solid("Plane bed",x,y,z,w+.153,d+.153,.44)

    def seat(x,y,facing):
        z = g(x,y)
        for i in range(5):
            site.box((x,y+(i-2)*.096,z+.452),(1.832,.082,.056),oak)
        for i in range(3):
            site.box((x,y+facing*(.215+i*.033),z+.588+i*.121),(1.832,.053,.108),oak)
        for hand in (-1,1):
            u = x+hand*.772
            for v in (y-.187,y+.187):
                site.stem((u,v,z-.043),(u,y,z+.414),.03,.034,enamel)
                site.box((u,v,z+.012),(.147,.095,.029),steel)
            site.stem((u,y-facing*.201,z+.418),(u,y+facing*.201,z+.418),.024,.024,enamel)
            site.stem((u,y+facing*.193,z+.419),(u,y+facing*.297,z+.865),.029,.029,enamel)
            arc = [(u,y+.248*cos(t),z+.463+.231*sin(t)) for t in np.linspace(0.,pi,13)]
            for a,b in zip(arc,arc[1:]):
                site.stem(a,b,.022,.022,enamel)
        solid("Oak seat",x,y,z+.422,1.857,.604,.905)
        count["seats"] += 1

    seat(-185.174,92.297,1)
    for i in range(3):
        seat(-184.627+i*3.118,86.534,-1 if i==1 else 1)
    for x,y,r in ((-193.195,91.62,.556),(-191.947,91.517,.748),(-190.622,91.561,.415)):
        z = g(x,y)
        h = r*1.201
        top = (x,y,z+h)
        site.stem((x,y,z-.008),top,r*.474,r,rib,24)
        site.stem((x,y,z+h), (x,y,z+h+.018),r*.907,r*.897,soil,24)
        solid("Cast pot",x,y,z+h*.5,1.84*r,1.84*r,h)
        for i in range(round(331*r)):
            a = rng.uniform(0.,tau)
            radius = rng.random()**.5*r*.756
            centre = Vector((x+radius*cos(a),y+radius*sin(a),z+h))
            v = Vector((cos(a)*.159,sin(a)*.159,rng.uniform(.162,.389)))
            spread = Vector((sin(a)*.043,-cos(a)*.043,.013))
            mid = centre+v*.612
            herbs.add([centre,mid-spread,centre+v,mid+spread],[(0,1,2),(0,2,3)],
                      leaf if i%3 else tip)
            if i%12==0:
                herbs.crown(centre+v,(.045,.039,.033),opal,rng,1)

    # Covered connection visible in the southeast approach photograph.
    # The planted Lasserre court begins at X -172.02 east of this canopy.
    site.box((-174.081,99.394,88.619),(4.001,19.54,.215),enamel)
    site.box((-174.081,99.394,88.742),(4.051,19.576,.065),rib)
    for x in (-175.61,-172.55):
        for i in range(5):
            y = 90.188+i*4.487
            z = g(x,y)
            site.box((x,y,(88.54+z)/2),(.283,.294,88.642-z),cast)
            site.box((x,y,88.362),(.34,.341,.322),rib)
            solid("Covered walk",x,y,(88.54+z)/2,.283,.294,88.642-z)
    for i in range(28):
        y = 89.875+i*.706
        site.box((-174.081,y,88.456),(3.905,.084,.132),cast)
