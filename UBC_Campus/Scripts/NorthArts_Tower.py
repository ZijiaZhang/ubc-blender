"""Buchanan Tower, VBL10324. Replacement exterior in Garden metres.

Assembly retires BLD_BUTO_BuchananTower_Blockout and BUTO | Distant bay
study. See Documentation/Research/NorthArts_Tower.md for the survey, photos
and limits of this study.
"""
from math import sin, cos, pi, tau
from random import Random

import bpy
import numpy as np
from mathutils import Vector, Matrix

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

MODULE = "BuchananTower"
VIEW = "TowerFront"
UID = "VBL10324"
PREFIX = "BUTO | "
SCANS = {PREFIX + key: ("Architecture/concrete_wall_007_base.jpg", rgb)
         for key, rgb in {
             "Cast": [1.155, 1.129, 1.055],
             "Carbonated": [1.039, 1.031, .967],
             "Bleached": [1.227, 1.215, 1.162],
             "Runoff": [.794, .781, .736],
             "Plaza": [1.092, 1.068, 1.029],
             "Plaza band": [.663, .67, .653],
         }.items()}


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    prior = scene.objects["BLD_BUTO_BuchananTower_Blockout"]
    assert prior["uid"] == UID and scene.objects["BUTO | Distant bay study"]["window_bays"] == 572
    xf = world.inverted() @ prior.matrix_world
    rim = [xf @ v.co for v in prior.data.vertices if (xf @ v.co).z > 130]
    assert len(rim) == 20 and abs(max(v.x for v in rim)-95.499) < .003
    top = rim[0].z
    assert abs(top-131.958) < .002
    col = group(scene, "87 | East Mall · Buchanan Tower", MODULE)
    col["source_uid"] = UID
    col["sources"] = "UBCV BUTO, entrances 533/733/241, HRDEM 1 m, Arts 1973/2019, R12"
    rng = Random(10324)
    tin = Grade(scene)
    counts = dict(bays=0, shades=0, screens=0, pavers=0)

    def grade(x, y):
        return tin(*(world @ Vector((x, y, 0))).xy)

    def use(label, tile=1.):
        key = "buto_" + label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = tile
        return key

    def scan(name):
        material = bpy.data.materials["Garden | Coping"].copy()
        tag = PREFIX + name
        material.name = tag
        material["metres_per_tile"] = 3.015
        mix = next(n for n in material.node_tree.nodes if n.type == "MIX_RGB"
                   and n.blend_type == "MULTIPLY" and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*SCANS[tag][1], 1.)
        return use(tag, 3.015)

    def paint(name, rgb, rough, metallic):
        key = PREFIX + name
        gm.basic(key, rgb, rough, metallic, key)
        return key

    cast, old, pale, drip, slab, band = [
        scan(k) for k in ("Cast", "Carbonated", "Bleached", "Runoff", "Plaza", "Plaza band")]
    zinc, frameblack, steel, soil = [use(k) for k in (
        "Garden | Aluminium", "Street | Black gasket", "Garden | Pewter", "Garden | Earth")]
    glass = [use("Street | Reflected daylight " + str(i)) for i in range(5)]
    sunshade = paint("Grey blind", (.192, .213, .211), .39, .212)
    smoke = paint("Smoke blind", (.089, .099, .094), .419, .175)
    anodized = paint("Bronze anodized frame", (.047, .042, .035), .37, .518)
    roof = paint("Membrane", (.14, .145, .136), .81, 0.)
    body, facade, joints, glasswork, panels, louvers, equipment, paving, planters = (Form() for _ in range(9))

    def collision(name, x, y, z, dx, dy, dz):
        ob = bpy.data.objects.new(PREFIX + name, None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = (x, y, z)
        ob.empty_display_size = .04
        ob["collider"] = "box"
        ob["size_m"] = [dx, dy, dz]

    def mass(name, west, east, south, north, high, short=False):
        """Back the window openings, leaving room within the survey for deep
        splayed reveals. Retain a single solid proxy across the entire wall."""
        x, y = (west+east)*.5, (south+north)*.5
        dx, dy = east-west, north-south
        collision(name, x, y, (high+82.34)*.5, dx, dy, high-82.34)
        body.box((x, y, (125.66+82.34)*.5), (dx-1.244 if short else dx,
                  dy if short else dy-1.244, 125.66-82.34), old)
        body.box((x,y,(high+125.66)*.5), (dx,dy,high-125.66), cast)
        body.box((x,y,high+.008), (dx-.179,dy-.179,.062), roof)
        for sign in (-1,1):
            body.box((x, y+sign*(dy/2-.015), high+.043), (dx+.055,.141,.115), old)
            body.box((x+sign*(dx/2-.015), y, high+.043), (.141,dy-.177,.115), old)

    # Lower wings follow the HRDEM roof terraces. The mechanical level
    # in the narrower centre retains the UBC survey height.
    mass("East Mall spine", 55.195, 95.495, 109.494, 119.391, top, True)
    mass("North offices", 58.568, 92.462, 120.710, 126.172, 126.15)
    mass("South offices", 58.458, 92.316, 102.943, 108.531, 126.07)
    for y, h, a, b, x0, x1 in ((120.051, 126.13, 119.386, 120.714, 59.672, 91.246),
                               (109.012, 126.06, 108.528, 109.496, 59.494, 91.418)):
        body.box(((x0+x1)/2,y,(h+82.41)*.5), (x1-x0,b-a,h-82.41), drip)
        collision("Connector", (x0+x1)/2, y, (h+82.41)*.5, x1-x0, b-a, h-82.41)

    # Each window unit has four inclined returns, a sloping concrete sill,
    # an aluminium drip and a deep single sealed pane. Joined front courses
    # surround the holes instead of adding glass decals to the outside.
    def elevation(x, y, angle, width, n, portal=None):
        R = Matrix.Rotation(angle, 3, "Z")
        O = Vector((x,y,0.))

        def at(d,u,z):
            return O+R @ Vector((d,u,z))

        def box(f,d,u,z,t,w,h,k):
            f.box(at(d,u,z), (t,w,h), k, R)

        # d=0 follows the outer plane, u follows the wall.
        pitch = (width-.290)/n
        upper = 125.661
        base = 88.067
        floor = (upper-base)/11
        # Edge jambs close the offset to the backing mass. Keep the
        # window centres open to a recessed glass face.
        for sign in (-1,1):
            box(facade,-.303,sign*(width/2-.092),103.903,.642,.183,43.515,cast)
        for level in range(11):
            z0 = base+level*floor
            mid = z0+floor*.486
            recess = .528
            hh = 1.049
            hw = pitch*.383
            for j in range(n):
                u = (j-(n-1)*.5)*pitch
                surface = rng.choice((cast,cast,cast,cast,old,pale))
                # Outside, opening, then window perimeter, in viewer CCW order.
                outer = [(-pitch/2+.003, z0+.006), (pitch/2-.003,z0+.006),
                         (pitch/2-.003,z0+floor-.006), (-pitch/2+.003,z0+floor-.006)]
                def frame_loop(d, w, bottom, high):
                    return [at(d,u+du,z) for du,z in (
                        (-w,bottom),(w,bottom),(w,high),(-w,high))]
                front = [at(.001,u+du,z) for du,z in outer]
                aperture = frame_loop(.001,hw,mid-hh,mid+hh)
                seal = frame_loop(-recess,hw-.091,mid-hh+.267,mid+hh-.063)
                ring = [(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
                facade.add(front+aperture, ring, surface)
                facade.add(aperture+seal, ring, old)
                sill = mid-hh+.267
                head = mid+hh-.063
                box(glasswork,-.559,u,(sill+head)*.5,.064,2*hw-.15,head-sill+.042,anodized)
                box(glasswork,-.514,u,(sill+head)*.5,.037,2*hw-.308,head-sill-.138,
                    rng.choices(glass, weights=[3,3,1,4,1])[0])
                box(glasswork,-.479,u,sill+.031,.118,2*hw-.195,.052,steel)
                if rng.random()<.527:
                    length = rng.choice((.307,.581,.764,1.006,1.441))+rng.uniform(-.112,.087)
                    box(glasswork,-.484,u,head-.075-length/2,.014,2*hw-.329,length,
                        rng.choice((sunshade,smoke,smoke)))
                    box(glasswork,-.476,u,head-.073-length,.026,2*hw-.318,.021,steel)
                    counts["shades"] += 1
                for sign in (-1,1):
                    # Wash from both corners of the sill, uneven in length.
                    h = rng.uniform(.064,.39)
                    box(joints,.003,u+sign*(hw-.043),mid-hh-h*.5,.005,
                        rng.uniform(.029,.091),h,rng.choice((drip,old,old)))
                counts["bays"] += 1
            box(joints,-.012,0,z0,.019,width-.355,.017,drip)
        # Narrow deck edge and lintel over the entrance screen.
        box(body,-.247,0,87.823,.529,width,.486,cast)
        box(joints,-.096,0,87.594,.234,width-.167,.067,drip)
        lower = grade(x,y)

        def entry(center, width, leaves):
            sill = grade(*at(0,center,0).xy)
            box(panels,-.137,center,(sill+87.578)/2,.165,width,87.578-sill,frameblack)
            box(panels,-.009,center,sill+.014,.206,width,.027,zinc)
            for k in range(leaves):
                w = (width-.11)/leaves
                u = center+w*(k-(leaves-1)/2)
                box(glasswork,-.031,u,sill+1.157,.057,w-.089,1.952,glass[0])
                box(panels,-.007,u,sill+.132,.05,w-.028,.206,anodized)
                box(panels,.014,u,sill+1.04,.045,w-.034,.036,zinc)
                handle = u+(.379 if not k else -.379)
                box(panels,.068,handle,sill+1.045,.034,.034,.414,zinc)
                for offset in (.877,1.213):
                    box(panels,.021,handle,sill+offset,.106,.029,.026,steel)
            box(glasswork,-.035,center,(sill+2.31+87.519)/2,.05,width-.168,87.519-sill-2.31,glass[3])
            box(panels,.005,center,sill+2.232,.096,width,.087,anodized)

        def shade(a,b,open_grid=True):
            width = b-a
            u = (a+b)*.5
            h = 87.61-lower
            z = lower+h*.5
            box(panels,-.442,u,z-.158,.162,width,h+.35,frameblack)
            n = max(1,round(width/1.36))
            for j in range(n):
                m = a+width*(j+.5)/n
                box(glasswork,-.35,m,z,.036,width/n-.061,h-.178,glass[3])
                box(panels,-.316,m,z-.279,.065,width/n-.041,.055,anodized)
            if not open_grid:
                return
            n = max(2,round(width/.447))
            for j in range(n+1):
                box(louvers,-.147,a+width*j/n,z-.089,.171,.044,h+.197,zinc)
            for j in range(15):
                box(louvers,-.078,u,lower+.139+j*(h-.206)/14,.134,width,.046,steel if j%4==0 else zinc)
            counts["screens"] += 1

        if portal is not None:
            entry(portal,2.151,2)
            shade(-width/2+.122,portal-1.075)
            shade(portal+1.075,width/2-.122)
        else:
            shade(-6.674,6.674,False)
            if angle > 0:
                service = x-84.276
                shade(-width/2+.163,service-.591)
                shade(service+.591,-6.674)
                entry(service,1.172,1)
            else:
                shade(-width/2+.163,-6.674)
            shade(6.674,width/2-.163)
            for u in (-6.674,0,6.674):
                box(body,-.26,u,(lower+87.36)/2,.562,.591,87.92-lower,cast)

    elevation(95.495,114.422,0.,9.844,3,113.7762-114.422)
    elevation(55.195,114.525,pi,9.812,3,114.525-114.8405)
    elevation(75.515,126.172,pi/2,33.894,11)
    elevation(75.387,102.943,-pi/2,33.858,11)

    # Mechanical penthouse louvres visible in the 1973 and 2019 Arts
    # photographs. Its horizontal seams continue onto the solid ends.
    for sign in (-1,1):
        x = 95.495 if sign == 1 else 55.195
        equipment.box((x+sign*.033,114.45,128.870), (.104,7.862,3.087), frameblack)
        for j in range(34):
            equipment.box((x+sign*.143,114.45,127.382+j*.09), (.214,7.836,.046), steel)
        for i in range(6):
            equipment.box((x+sign*.191,111.147+i*1.311,128.87),(.128,.057,3.081),anodized)
        y = 119.391 if sign==1 else 109.494
        for x,w in ((61.427,3.42),(75.51,1.046),(88.92,3.799)):
            equipment.box((x,y+sign*.031,128.622),(w,.106,1.889),frameblack)
            for j in range(18):
                equipment.box((x,y+sign*.102,127.759+j*.102),(w,.114,.053),steel)
        for x in (58.568,92.462,58.458,92.316):
            if (x in (58.568,92.462)) != (sign==1):
                continue
            dx = -.008 if x<70 else .008
            yy = 123.441 if sign==1 else 105.737
            for level in range(12):
                joints.box((x+dx, yy, 87.996+level*3.401), (.023,5.501,.021),drip)
    for x,y,h in ((70.14,112.15,2.73),(77.58,113.45,4.22),(81.78,115.15,2.28)):
        equipment.stem((x,y,top),(x,y,top+h),.042,.024,zinc,8)
        equipment.box((x,y,top+.185),(.382,.37,.302),steel)

    _court(grade, collision, paving, planters, col, frame, rng, counts, slab, band, cast, soil, drip)
    for name, form, bevel in (
            ("Cast wings",body,.009), ("Tapered reveals",facade,0), ("Lift joints and runoff",joints,0),
            ("Bronze windows",glasswork,0), ("Street glazing frames",panels,.003),
            ("Perforated screens",louvers,0), ("Penthouse",equipment,0),
            ("Alternating court",paving,0), ("Washed rims",planters,0)):
        o = gm.asset(col,PREFIX+name,form,bevel,np.mean(form.v,axis=0))
        o.parent = frame
        if bevel:
            o.modifiers[0].segments = 2
    x,y = 106.789,104.543
    camera(col,VIEW,(x,y,grade(x,y)+1.64),(95.49,113.773,88.721),20.76).parent = frame
    return dict(uid=UID,camera=VIEW,meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),**counts)


def _court(ground, solid, paving, planters, col, frame, rng, counts, slab, band, cast, soil, wet):
    """Keep the survey TIN for collision and lay relief within hardscape
    692. The two round beds follow GIS 11907 and 11908. Avoid planting
    another tree at their centres without a current survey point."""
    rounds = [(101.27,97.155,1.433),(99.809,128.186,1.506)]
    for a,b,c,d,n,m in (
            (95.514,108.252,96.114,130.922,12,32),
            (92.501,95.514,96.114,109.499,3,12),
            (92.501,95.514,119.36,126.149,3,6),
            (58.457,92.501,96.114,102.927,32,6),
            (46.062,55.172,101.42,126.845,9,24),
            (55.172,58.441,101.42,109.607,3,8),
            (55.172,58.543,119.437,126.845,3,7),
            (58.579,83.079,126.193,130.922,23,5)):
        dx,dy = (b-a)/n,(d-c)/m
        for i in range(n):
            for j in range(m):
                x,y = a+dx*i+.005,c+dy*j+.005
                xx,yy = x+dx-.01,y+dy-.01
                if any(max(0,x-u,u-xx)**2+max(0,y-v,v-yy)**2 < r*r for u,v,r in rounds):
                    continue
                z = rng.uniform(.014,.017)
                pts = [(u,v,ground(u,v)+z) for u,v in ((x,y),(xx,y),(xx,yy),(x,yy))]
                material = band if j%6==0 else rng.choice((slab,slab,slab,cast))
                paving.add(pts+[(u,v,h-.061) for u,v,h in pts],
                           [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],material)
                counts["pavers"] += 1

    v, f, colors = [], [], []

    def shoot(x,y,z,scale):
        az = rng.random()*tau
        height = scale*rng.uniform(.21,.548)
        p = Vector((x,y,z))
        tip = Vector((.061*cos(az), .061*sin(az), height))
        tone = np.array(rng.choice(((.045,.076,.014),(.069,.119,.032),(.113,.152,.046))))
        for i in range(5):
            t = az+i*2.42
            base = p+tip*(i*.205)
            end = base+Vector((cos(t)*.115,sin(t)*.115,height*.24))
            center = (base+end)*.5
            w = Vector((-sin(t)*.042,cos(t)*.042,.017))
            idx = len(v)
            v.extend((base,center-w,end,center+w))
            f.extend(((idx,idx+1,idx+2),(idx,idx+2,idx+3)))
            colors.extend((tone*.31,tone*.69,tone*1.32,tone))

    for x,y,radius in rounds:
        z = ground(x,y)
        for i in range(26):
            a = (i+.5)*tau/26
            R = Matrix.Rotation(a,3,"Z")
            pos = Vector((x,y,z))
            w = (radius-.11)*tau/26
            p = pos+R @ Vector((radius-.101,0,.108))
            planters.box(p,(.197,w-.004,.405),wet,R)
            planters.box(p+Vector((0,0,.218)),(.227,w-.003,.123),cast,R)
        planters.stem((x,y,z-.014),(x,y,z+.289),radius-.144,radius-.146,soil,36)
        ob = bpy.data.objects.new(PREFIX+"Circular bed",None)
        col.objects.link(ob)
        ob.location = (x,y,z-.094)
        ob.parent = frame
        ob.empty_display_size = .038
        ob["collider"] = "cylinder"
        ob["offset_m"] = [0.,0.,.242]
        ob["height_m"] = .484
        ob["radius_m"] = radius+.02
        for _ in range(577):
            a = rng.random()*tau
            r = rng.random()**.5*(radius-.189)
            shoot(x+cos(a)*r,y+sin(a)*r,z+.278,.936)

    # Keep a passage between the two stretches of the north bed for
    # mapped tertiary entrance 241 even though the GIS bed is continuous.
    for a,b in ((83.155,83.592),(85.014,94.615)):
        n = max(1,round((b-a)/1.101))
        for j in range(n):
            x = a+(j+.5)*(b-a)/n
            z = ground(x,127.32)
            w = (b-a)/n
            planters.box((x,127.32,z+.062),(w-.009,2.139,.297),soil)
            planters.box((x,128.4,z+.032),(w-.009,.146,.297),wet)
            planters.box((x,128.4,z+.206),(w-.008,.171,.095),cast)
            solid("North planting",x,127.346,z+.041,w,2.281,.398)
            for _ in range(round(w*134)):
                shoot(x+rng.uniform(-.48,.48)*w,rng.uniform(126.3,128.261),z+.208,1.06)
    obj = _mesh(col,frame,"East Mall understory",np.asarray(v),np.asarray(f,"i"),
                "Wells | Summer foliage",{"Patina":np.asarray(colors)})
    obj.name = obj.data.name = PREFIX+"Plaza planting"
    obj["ground_source"] = "SEC_005_013 and landscape_soft 11905, 11907, 11908"
