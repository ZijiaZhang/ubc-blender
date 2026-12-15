"""Arts Student Centre at 1860 East Mall. Pending user testing."""
from math import cos, pi, sin, tau, radians
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE, VIEW, UID = "ArtsCentre", "ArtsCentreFront", "VBL10426"
TAG = "ARTC | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+"Exposed edge":(CAST,[1.117,1.102,1.015]),
         TAG+"Roof":(CAST,[.432,.448,.465]), TAG+"Plinth":(GRIT,[.604,.618,.636]),
         TAG+"Soffit":(WOOD,[1.746,1.079,.451])}


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"194 | East Mall · Arts Student Centre",MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBC ARTC, door 699, UBC hardscape 697, Leckie DP19030-1, UBC Properties Trust"
    col["status"] = "Pending user testing"
    rng = Random(10426)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "artc_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        image,rgb = SCANS[label]
        original,tile = {CAST:("Coping",2.523),GRIT:("Grit",2.4),WOOD:("Cedar",1.65)}[image]
        mat = bpy.data.materials["Garden | "+original].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(TAG+name,None)
        col.objects.link(ob)
        ob.location = (x,y,z)
        ob.parent = frame
        ob.empty_display_size = .03
        ob["collider"] = "box"
        ob["size_m"] = [w,d,h]

    edge,membrane,grit,ash = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,white,soil = map(use,("Garden | Pewter","Garden | Aluminium",
                                         "Street | Black gasket","Barber | Opal","Garden | Earth"))

    def paint(name,rgb,rough,metal):
        key = "artc_"+name
        gm.basic(key,rgb,rough,metal,TAG+name)
        return key

    iron = paint("Charcoal",(.036,.037,.041),.317,.578)
    blue = paint("Blue black",(.041,.047,.059),.361,.613)
    fin = paint("Anodized",(.072,.069,.074),.317,.633)
    bronze = paint("Bronze edge",(.142,.104,.074),.334,.61)
    deck = paint("Glass rail",(.126,.157,.182),.174,.442)
    warm = paint("Ceiling",(.482,.317,.159),.49,.06)
    body,facade,blades,soffit,windows,terrace,roof,door,site = [Form() for _ in range(9)]
    cx,cy = 140.7392,169.3838
    count = dict(louvres=0,opening_lights=0,skylights=0,columns=0)
    def point(a,r,z):
        return Vector((cx+r*cos(a),cy+r*sin(a),z))

    def radial(form,a,r,z,w,d,h,key,turn=0.):
        form.box(point(a,r,z),(d,w,h),key,Matrix.Rotation(a+turn,3,"Z"))

    def skin(form,a,b,r,lo,hi,key):
        form.add([point(a,r,lo),point(b,r,lo),point(b,r,hi),point(a,r,hi)],[(0,1,2,3)],key)

    def flat(form,a,b,r,s,z,key,under=False):
        face = (3,2,1,0) if under else (0,1,2,3)
        form.add([point(a,r,z),point(a,s,z),point(b,s,z),point(b,r,z)],[face],key)

    def ring(form,r,z,radius,key,n=96):
        for i in range(n):
            form.stem(point(tau*i/n,r,z),point(tau*(i+1)/n,r,z),radius,radius,key,7)

    # A101 at the entrance. The glazed meeting room and the eastern stair
    # follow the outer perimeter. The arc to the south is pulled inward.
    for j in range(112):
        a,b = tau*j/112,tau*(j+1)/112
        full = 39<=j<59 or j>=101 or j<6
        r = 10.178 if full else (8.46 if 84<=j<101 else 7.411)
        skin(body,a,b,r-.042,82.047,86.438,iron)
        skin(windows,a+.002,b-.002,r,83.473,86.35,rng.choice(glass))
        if j%2==0:
            radial(windows,a,r+.014,84.888,.058,.111,2.95,iron)
        skin(windows,a,b,r+.024,85.625,85.706,iron)
        skin(windows,a,b,r+.024,83.298,83.614,grit)
        next_full = 39<=((j+1)%112)<59 or ((j+1)%112)>=101 or ((j+1)%112)<6
        next_r = 10.178 if next_full else (8.46 if 84<=(j+1)%112<101 else 7.411)
        if r!=next_r:
            body.add([point(b,r,82.047),point(b,next_r,82.047),point(b,next_r,86.438),
                      point(b,r,86.438)],[(0,1,2,3),(3,2,1,0)],iron)
        # Timber soffit with distinct planks at street level.
        flat(soffit,a,b,6.916,10.447,86.443,ash,True)
        if j%2==0:
            soffit.stem(point(a,7.05,86.438),point(a,10.417,86.438),.012,.012,warm,6)
        if j%4==0:
            x,y = point(a,10.217,0.).xy
            z = g(x,y)
            radial(facade,a,10.217,(86.45+z)*.5,.104,.149,86.65-z,iron)
            solid("Column",x,y,(86.45+z)*.5,.116,.116,86.65-z)
            count["columns"] += 1
            radial(soffit,a,9.717,86.421,.104,.107,.023,white)

    # UBC door 699, slightly west of the main stair. The entrance is
    # sheltered under the fins and set into the sweep of the glass.
    a = radians(193.88)
    x,y = point(a,10.017,0.).xy
    z = g(x,y)+.027
    for v in (-1,1):
        t = a+v*.055
        radial(door,t,10.223,z+1.21,1.072,.113,2.422,black)
        radial(door,t,10.287,z+1.246,.941,.041,2.197,glass[2])
        radial(door,t,10.315,z+.085,1.012,.038,.144,steel)
        radial(door,t,10.316,z+2.24,.264,.048,.058,zinc)
        radial(door,a+v*.016,10.385,z+1.136,.034,.039,.714,zinc)
        for h in (.856,1.401):
            radial(door,a+v*.016,10.342,z+h,.031,.117,.03,zinc)
    radial(door,a,10.349,z+.016,2.349,.346,.054,zinc)
    radial(door,a,10.339,z+2.416,2.451,.233,.074,iron)

    # Elevation A201. A recessed balcony occupies part of the lower
    # annulus. The middle and upper arrays are phased independently.
    for j in range(96):
        a,b = tau*j/96,tau*(j+1)/96
        m = (a+b)/2
        recess = 64<=j<79
        for k,(lo,hi,head,sill) in enumerate(((86.45,90.2,90.17,87.3),(90.2,95.2,93.7,91.))):
            if recess and not k:
                skin(body,a,b,7.914,86.45,90.2,iron)
                skin(terrace,a+.003,b-.003,7.969,87.268,90.147,rng.choice(glass))
                skin(terrace,a,b,10.362,86.46,87.294,iron)
                skin(terrace,a+.003,b-.003,10.314,87.295,88.355,deck)
                terrace.stem(point(a,10.317,88.394),point(b,10.317,88.394),.029,.029,steel,8)
                flat(terrace,a,b,7.88,10.46,87.302,edge)
                flat(terrace,a,b,7.88,10.46,90.194,ash,True)
                if j%2==0:
                    radial(terrace,a,10.382,88.797,.079,.081,2.968,iron)
                    radial(terrace,a,7.995,88.765,.047,.128,2.885,iron)
                continue
            skin(body,a,b,10.237,lo,hi,black)
            light = ((j in (3,4,11,14,15,28,37,44,46,49,53,55,59,81,85,86,92)) if not k else
                     (j in (0,1,3,9,18,24,28,29,34,39,43,48,51,58,60,64,70,74,78,80,83,85,89,90,92)))
            key = rng.choice((iron,iron,blue))
            if light:
                skin(windows,a+.007,b-.007,10.268,sill,head,rng.choice(glass))
                skin(facade,a,b,10.339,lo,sill,key)
                skin(facade,a,b,10.339,head,hi,key)
                for zz in (sill,head,head-1.166):
                    radial(windows,m,10.317,zz,.679,.094,.046,black)
                count["opening_lights"] += 1
            else:
                skin(facade,a+.001,b-.001,10.339,lo,hi,key)
                radial(facade,m,10.345,(hi+lo)*.5,.017,.014,hi-lo,blue)
            radial(blades,a,10.527,(lo+hi)*.5,.048,.482,hi-lo-.018,fin,.351 if k else -.319)
            radial(blades,a,10.753,(lo+hi)*.5,.024,.041,hi-lo-.036,bronze)
            count["louvres"] += 1
        flat(roof,a,b,5.441,10.364,94.501,membrane)
        skin(roof,a,b,10.19,94.496,95.197,iron)
        flat(roof,a,b,10.176,10.426,95.203,steel)


    # Circular monitor, diagonal rooflights and light perimeter guard.
    roof.stem((cx,cy,94.453),(cx,cy,96.011),5.548,5.548,iron,96)
    roof.stem((cx,cy,96.011),(cx,cy,96.937),5.756,5.756,blue,96)
    roof.stem((cx,cy,96.936),(cx,cy,96.997),5.809,5.809,membrane,96)
    for j in range(48):
        a,b = j*tau/48,(j+1)*tau/48
        skin(roof,a+.004,b-.004,5.586,94.551,96.033,glass[j%4])
        radial(roof,a,5.633,95.32,.064,.129,1.531,iron)
        if 15<=j<41 and j%2:
            pt = point(a,7.538,95.084)
            orient = Matrix.Rotation(a,3,"Z") @ Matrix.Rotation(.36,3,"Y")
            roof.box(pt,(2.368,1.167,.133),iron,orient)
            roof.box(pt+Vector((0.,0.,.091)),(2.213,1.024,.056),glass[4],orient)
            radial(roof,a,6.532,95.016,1.134,.069,.947,steel)
            count["skylights"] += 1
        if j%2==0:
            radial(roof,a,9.911,95.114,.044,.044,1.217,steel)
    ring(roof,9.911,95.701,.029,steel)
    ring(facade,10.458,86.469,.038,iron)
    ring(facade,10.483,90.194,.042,black)

    # Perimeter paving, with a wider opening for the entrance.
    for j in range(96):
        a,b = tau*j/96,tau*(j+1)/96
        for u in range(3):
            r=10.514+u*.621
            pts=[]
            for angle,s in ((a,r),(a,r+.61),(b-.0007,r+.61),(b-.0007,r)):
                x,y=point(angle,s,0.).xy
                pts.append((x,y,g(x,y)+.013))
            site.add(pts,[(0,1,2),(0,2,3)],edge if u!=1 else grit)
    for y in (163.57,165.84,168.083,170.391):
        x=125.511
        z=g(x,y)
        for dy in (-.387,.387):
            site.stem((x,y+dy,z-.056),(x,y+dy,z+.761),.033,.033,steel,10)
        site.stem((x,y-.387,z+.761),(x,y+.387,z+.761),.032,.032,steel,10)
    for title,form,bevel in (("Drum",body,0.),("Dark folded panels",facade,0.),
            ("Sun fins",blades,.003),("Timber ceiling",soffit,0.),("Reflections",windows,0.),
            ("Recessed deck",terrace,0.),("Roof monitor",roof,.002),
            ("Doors",door,.003),("East Mall approach",site,0.)):
        ob = gm.asset(col,TAG+title,form,bevel,np.mean(form.v,axis=0))
        ob.parent = frame
        if bevel:ob.modifiers[0].segments=2
        if form is body:ob["collider"]="mesh"
    x,y = 131.382,146.874
    camera(col,VIEW,(x,y,g(x,y)+1.64),(cx,cy,89.392),24.67).parent=frame
    return dict(uid=UID,cameras=[VIEW],meshes=sum(o.type=="MESH" for o in col.objects),trimeshes=1,
                boxes=sum(o.get("collider")=="box" for o in col.objects),**count)
