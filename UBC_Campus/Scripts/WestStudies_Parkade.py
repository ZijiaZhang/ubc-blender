"""West Parkade at 2140 Lower Mall. Exterior walls and exposed roof decks.

Retire BLD_PARW and PARW | Campus envelope, keeping SWNG and the terrain.
See Documentation/Research/WestStudies_Parkade.md for reference notes.
"""
from math import atan2, cos, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import prism, span


VIEWS = ('ParkadeNorth','ParkadeWest')
SCANS = {
    'Parkade | '+name: ('Architecture/concrete_wall_007_base.jpg',list(rgb))
    for name,rgb in [('Exposed',(.942,.877,.793)),('Aggregate',(.722,.696,.659)),
                     ('Soffit',(.494,.464,.422)),('Rain',(.526,.511,.447)),
                     ('Dark base',(.353,.338,.328)),('Repair',(1.217,1.186,1.132)),
                     ('Walking surface',(1.076,1.067,1.009)),('Salt',(.833,.814,.785))]
}
# Clockwise survey, including both sides of the narrow joint with SWNG.
POINTS = [
    (-300.717,-448.967),(-306.171,-448.966),(-306.118,-462.959),(-330.788,-462.956),
    (-330.789,-463.495),(-334.711,-463.495),(-334.711,-462.102),(-335.680,-462.102),
    (-335.681,-468.198),(-365.789,-468.194),(-365.792,-454.448),(-370.972,-454.454),
    (-370.961,-383.265),(-366.175,-383.266),(-366.259,-369.945),(-335.516,-369.949),
    (-335.517,-374.806),(-334.397,-374.806),(-334.396,-373.930),(-331.55,-373.930),
    (-331.55,-375.722),(-305.44,-375.71),(-305.445,-380.07),(-306.345,-380.239),
    (-305.732,-388.876),(-300.983,-388.874),(-300.960,-413.604)]
ENTRIES = {
    208: (-329.64987,-462.91146),403: (-354.89153,-371.81428),
    514: (-338.40304,-371.19258),545: (-366.60185,-459.09198),
    577: (-366.01615,-377.60624),578: (-306.17867,-378.42746),
    579: (-306.05084,-459.65971)}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shell, = [o for o in scene.objects if o.name.startswith('BLD_PARW_')]
    assert shell['uid']=='VBL10284'
    # Retain the four short offsets at the headhouses even when a collinear
    # point is absent in the simplified legacy proxy.
    p = [Vector(xy) for xy in POINTS]
    col = group(scene,'West | Lower Mall and West Parkade','ParkadeMall')
    col['source'] = 'UBC VBL10284, routes 2878 2879 5755, HRDEM, Timeslider, Ubyssey and Maps'
    tin = Grade(scene)
    rng = random.Random(10284)
    body,fascia,recess,rails,soffits,roof,sashes,lights,metal,signs,ground,plants = [
        Form() for _ in range(12)]
    metrics = dict(bays=0,columns=0,parking_stripes=0,roof_lights=0,curb_blocks=0)
    entries = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def collider(name,pt,size,rot=None):
        o = bpy.data.objects.new('Parkade | '+name,None)
        col.objects.link(o)
        o.parent = frame
        o.location = pt
        o.empty_display_size = .034
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def wall(j):
        return span(p[(j+1)%len(p)],p[j])

    def use(name,tile=1.):
        key = 'parkade_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        tag = 'Parkade | '+name
        _,rgb = SCANS[tag]
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        mix = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                   and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*rgb,1)
        return use(tag,3.047)

    def finish(name,rgb,rough=.401,metal=.109):
        key = 'parkade_'+name
        gm.basic(key,rgb,rough,metal,'Parkade | '+name)
        return key

    cast,aggregate,covered,rain,base,repair,pave,salt = [tint(n) for n in
        ('Exposed','Aggregate','Soffit','Rain','Dark base','Repair','Walking surface','Salt')]
    shadow = use('IBLC | Shadow')
    silver = use('Garden | Aluminium')
    slate = use('Garden | Slate')
    glass = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    navy = finish('Rail blue',(.022,.068,.162),.356,.341)
    blue = finish('Wayfinding',(.017,.064,.229),.323,.142)
    yellow = finish('Traffic yellow',(.732,.469,.018),.539,.014)
    chalk = finish('Faded line',(.606,.58,.511),.72,.01)
    white = finish('Porcelain',(.782,.803,.809),.336)
    dark = finish('Shadow recess',(.013,.014,.019),.81,.017)
    orange = finish('Safety orange',(.715,.137,.021),.542)
    brown = finish('Oxide',(.176,.072,.048),.68,.218)
    glow = finish('Fluorescent cover',(.692,.701,.595),.362,.092)

    def beam(f,a,b,size,mat):
        a,b = Vector(a),Vector(b)
        f.box((a+b)*.5,(size,size,(b-a).length),mat,(b-a).to_track_quat('Z','Y').to_matrix())

    # The campus inventory numbers the alternating halves 1 to 12. The
    # exterior sees six concrete edges on either side of the central ridge.
    west,east = 96.155,97.781
    pitch = 3.194
    half_w = p[7:17]
    half_e = p[:8]+p[16:]
    prism(roof,half_w[::-1],west-.306,west,aggregate)
    prism(roof,half_e[::-1],east-.311,east,aggregate)
    seam = span(p[7],p[16])
    seam.box(fascia,.05,seam.span*.5,97.012,.245,seam.span,1.969,cast)
    # Dark, closed rear planes give the exterior openings depth, keeping the
    # model outside the garage. Keep the parking driveways shallow recesses.
    west_back = [(-336.302,-466.761),(-364.641,-466.761),(-364.629,-453.322),
                 (-369.764,-453.317),(-369.754,-384.398),(-364.922,-384.416),
                 (-364.914,-371.918),(-336.302,-371.918)]
    east_back = [(-301.814,-447.761),(-307.206,-447.761),(-307.197,-461.868),
                 (-336.643,-461.868),(-336.643,-376.841),(-306.662,-376.841),
                 (-306.858,-390.03),(-302.091,-390.036),(-302.072,-413.592)]
    for outline,z in ((west_back,west),(east_back,east)):
        prism(body,outline[::-1],78.218,z-.301,dark)
    # Surveyed west edge and selected shorter returns. No rail or flashing
    # may project into the very narrow joint with the neighbouring SWNG wing.
    def guard(w,a,b,z,d=-.182,levels=3):
        for j in range(levels):
            t = z+.613+.222*j
            w.box(rails,d,(a+b)*.5,t,.064,b-a,.056,navy)
        n = max(1,round((b-a)/2.287))
        for i in range(n+1):
            t = a+i*(b-a)/n
            w.box(rails,d,t,z+.754,.057,.053,.721,navy)
            w.box(rails,d,t,z+.403,.145,.149,.048,slate)

    def deck_wall(idx,n,top,skip=(),joint=False):
        w = wall(idx)
        bottom = top-5*pitch
        bay = w.span/n
        for i in range(n):
            a,b = i*bay,(i+1)*bay
            u = (a+b)*.5
            z0 = grade(*w.p(.046,u,0).xy)
            if i not in skip:
                w.box(fascia,-.46,u,(bottom+78.422)*.5,1.069,bay+.012,bottom-78.422+.174,base)
                collider('Plinth',w.p(-.398,u,(bottom+78.423)*.5),(.891,bay,bottom-78.423+.26),w.rot)
            for j in range(6):
                if i in skip and j==0:
                    continue
                z = bottom+pitch*j
                mat = rng.choice([cast,cast,aggregate,salt])
                w.box(fascia,-.148,u,z-.137,.381,bay-.016,1.087,mat)
                w.box(fascia,-.069,u,z+.418,.233,bay-.011,.054,cast)
                w.box(soffits,-.691,u,z-.238,1.418,bay+.013,.211,covered)
                if not joint:
                    guard(w,a+.052,b-.052,z)
                    # Irregular dirt at slab joints, and form-tie impressions.
                    for side in (a+.148,b-.152):
                        for v in (-.201,.247):
                            metal.stem(w.p(.041,side,z+v),w.p(.048,side,z+v),.021,.021,base,8)
                    for k in range(5):
                        y = rng.uniform(a+.014,b-.021)
                        depth = rng.uniform(.114,.52)
                        w.sheet(fascia,.046,y,y+rng.uniform(.017,.082),z+.367-depth,z+.367,rain)
                if j<5:
                    # Alternating beam shadows and narrow light strips are
                    # visible through the dark exterior opening.
                    w.box(recess,-.743,u,z+pitch-.519,1.132,.397,.437,covered)
                    w.box(recess,-.971,u,z+1.545,.139,bay-.038,2.585,shadow)
                    if (i+j)%3!=1:
                        w.box(lights,-.682,u+.712,z+pitch-.466,.095,1.148,.084,glow)
                metrics['bays'] += 1
            if i not in skip and not joint:
                collider('Perimeter guard',w.p(-.159,u,max(bottom,z0)+.481),(.267,bay,1.229),w.rot)
        for j in range(n+1):
            u = min(w.span-.193,max(.193,j*bay))
            d = -.335 if joint else -.218
            w.box(fascia,d,u,(top+78.482)*.5,.546,.524,top-78.482+.241,cast)
            w.box(fascia,d,u,bottom+.221,.664,.618,.947,aggregate)
            for k in range(1,6):
                z = bottom+k*pitch
                w.box(fascia,d,u,z-.769,.576,1.231,.31,cast)
                w.box(fascia,d,u,z-.965,.562,.888,.112,aggregate)
            collider('Pier',w.p(d,u,(top+78.488)*.5),(.555,.51,top-78.488),w.rot)
            metrics['columns'] += 1
        w.box(roof,-.056,w.span*.5,top+.468,.219,w.span,.072,repair)

    # West and east faces, with openings at the mapped corner stairs.
    deck_wall(11,10,west)
    deck_wall(10,1,west)
    deck_wall(12,1,west)
    deck_wall(9,2,west,(0,))
    deck_wall(13,2,west,(1,))
    deck_wall(1,2,east,(0,))
    deck_wall(2,4,east,(0,))
    deck_wall(20,4,east)
    deck_wall(23,1,east)
    deck_wall(25,4,east)
    deck_wall(26,5,east,joint=True)
    for idx in (0,7,15,21,24):
        w = wall(idx)
        top = west if idx in (7,15) else east
        for j in range(1,6):
            z = top-(5-j)*pitch
            w.box(fascia,-.092,w.span*.5,z+.024,.284,w.span+.009,.698,cast)
            guard(w,.042,w.span-.042,z)

    def letters(w,label,d,u,z,width,mat):
        font = bpy.data.curves.new('Temporary parking lettering','FONT')
        font.body = label
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 4
        font.extrude = .014
        obj = bpy.data.objects.new('Temporary parking label',font)
        col.objects.link(obj)
        try:
            mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        coords = [(v.co.z*scale,v.co.x*scale,v.co.y*scale) for v in mesh.vertices]
        triangles = [tuple(f.vertices) for f in mesh.loop_triangles if f.area*scale**2>1.e-11]
        mesh.clear_geometry()
        mesh.from_pydata(coords,[],triangles)
        mesh.update()
        mesh.materials.append(gm.materials[mat])
        sign = bpy.data.objects.new('Parkade | '+label.replace(chr(34),' in'),mesh)
        col.objects.link(sign)
        sign.parent = frame
        sign.location = w.p(d,u,z)
        sign.rotation_euler = w.rot.to_euler()

    def panel(w,l,r,lo,hi,n,m,d=.115):
        w.box(recess,d-.031,(l+r)*.5,(lo+hi)*.5,.076,r-l+.084,hi-lo+.086,shadow)
        for j in range(n):
            for k in range(m):
                w.sheet(sashes,d+.024,l+(r-l)*j/n,l+(r-l)*(j+1)/n,
                        lo+(hi-lo)*k/m,lo+(hi-lo)*(k+1)/m,rng.choice(glass[:3]))
        for j in range(n+1):
            w.box(metal,d+.062,l+j*(r-l)/n,(lo+hi)*.5,.137,.062,hi-lo+.066,navy)
        for j in range(m+1):
            w.box(metal,d+.067,(l+r)*.5,lo+j*(hi-lo)/m,.137,r-l+.096,.062,navy)

    # End ramps read as shallow diagonals at both ends of the west stack.
    # Retain the gap over the driveway, whose median is hardscape 326.
    for index in (8,14):
        w = wall(index)
        for j in range(1 if index==14 else 0,6):
            l,r = .026,w.span-.026
            rise = .811 if j!=5 else 1.578
            z0 = west-(5-j)*pitch-(rise if index==8 else 0)
            z1 = z0+(rise if index==8 else -rise)
            # North drive clearance fills the underside of the first level.
            if index==14 and j==1:
                z0 = z1 = west-4*pitch+.131
            tilt = w.rot@Matrix.Rotation(atan2(z1-z0,r-l),3,'X')
            length = ((r-l)**2+(z1-z0)**2)**.5
            z = (z0+z1)*.5
            fascia.box(w.p(-.181,w.span*.5,z+.063),(.417,length,.711),cast,tilt)
            soffits.box(w.p(-.707,w.span*.5,z-.231),(1.594,length,.198),covered,tilt)
            for off in (.555,.806,1.048):
                rails.box(w.p(-.116,w.span*.5,z+off),(.073,length,.067),navy,tilt)
            for t in np.linspace(.011,.988,23):
                w.box(rails,-.122,w.span*t,z0+(z1-z0)*t+.746,.071,.066,.758,navy)
            for k in range(5):
                u = w.span*(k+.5)/5
                w.box(lights,-.713,u,z0+(z1-z0)*u/w.span-.476,.137,1.433,.063,glow)
            metrics['bays'] += 1
        for u in np.linspace(.289,w.span-.289,5):
            bottom = 78.029 if index==8 else 83.361
            w.box(fascia,-.261,u,(bottom+west)*.5,.624,.579,west-bottom+.149,cast)
        if index==8:
            collider('South edge',w.p(-.298,w.span*.5,86.376),(.579,w.span,14.618),w.rot)

    # Painted portal and island. Main row 403 explicitly has zero doors.
    front = wall(14)
    for x in (-365.961,-354.226,-349.904,-339.867,-335.803):
        v = (Vector((x,-369.948))-front.start).dot(front.axis)
        front.box(fascia,-.279,v,81.421,.757,.427,4.193,cast)
        front.box(fascia,-.287,v,80.321,.834,.532,.896,aggregate)
        collider('Entrance column',front.p(-.272,v,81.903),(.761,.451,4.248),front.rot)
    for x in (-359.412,-344.894):
        z = grade(x,-367.864)
        for i in range(3):
            y = -369.276+i*1.977
            pos = grade(x,y)
            ground.box((x,y,pos+.042),(.647,1.932,.092),yellow)
        signs.stem((x,-365.792,z-.076),(x,-365.792,z+1.298),.028,.028,orange,8)
        signs.box((x,-365.792,z+1.197),(.235,.039,.235),orange,Matrix.Rotation(.786,3,'Y'))
        collider('Lane divider',(x,-365.792,z+.547),(.152,.157,1.232))
        for side in ((-1,1) if x<-355 else (0,)):
            v = x+side*2.353
            signs.box((v,-367.842,z+2.111),(3.558,.094,.153),yellow)
            for t in (-1.47,-1.11,.994,1.354):
                signs.box((v+t,-367.783,z+2.113),(.211,.024,.151),slate)
            clearance = span((v+1,-367.775),(v-1,-367.775))
            letters(clearance,"6' 8"+chr(34),.011,1,z+2.114,.334,slate)
            for off in (-1.47,1.47):
                metal.stem((v+off,-367.842,z+2.165),(v+off,-367.842,83.308),.012,.012,silver,6)
    entries['403'] = [*ENTRIES[403],round(grade(*ENTRIES[403]),3),'Driveway']
    cx,cy = -352.055,-367.903
    z = grade(cx,cy)+.191
    body.box((cx,cy,z+1.445),(3.428,4.113,2.86),navy)
    fascia.box((cx,cy,z+.101),(3.623,4.266,.217),aggregate)
    fascia.box((cx,cy,z+2.908),(3.863,4.496,.151),blue)
    for w in [span((cx+1.717,cy+2.057),(cx-1.717,cy+2.057)),
              span((cx-1.717,cy+2.057),(cx-1.717,cy-2.057)),
              span((cx+1.717,cy-2.057),(cx+1.717,cy+2.057))]:
        panel(w,.083,w.span-.083,z+.823,z+2.744,4,2,.052)
        for u in np.linspace(.086,w.span-.086,10):
            w.box(metal,.018,u,z+.546,.046,.019,.59,blue)
    # Blue steel Warren truss spanning the entrance above the island.
    for y in (-365.568,-368.394):
        for z in (83.093,84.311):
            metal.box((-352.072,y,z),(22.431,.142,.173),navy)
        for i in range(16):
            x = -363.284+i*1.401
            a,b = (83.093,84.311) if i%2 else (84.311,83.093)
            beam(metal,(x,y,a),(x+1.401,y,b),.077,navy)
            metal.box((x,y,83.698),(.063,.067,1.199),navy)
    metal.box((-352.072,-366.978,84.435),(22.746,3.174,.145),blue)
    for u in (-362.627,-354.077,-349.903,-341.684):
        metal.box((u,-367.726,83.919),(.133,4.387,.143),navy)
    # Side portals and stair discharges. Points 514 and 545 have no door
    # count. Use shaded openings rather than fabricated glazed pairs.
    for idx,num in [(2,208),(14,514),(9,545),(13,577),(21,578),(1,579)]:
        w = wall(idx)
        q = Vector(ENTRIES[num])
        v = (q-w.start).dot(w.axis)
        d = (w.rot.inverted()@(q-w.start).to_3d()).x
        d = min(.781,max(-1.274,d))
        z = grade(*w.p(d+.184,v,0).xy)+.028
        entries[str(num)] = [round(t,4) for t in (*w.p(d,v,0).xy,z)]
        width = 1.428 if num in (208,578) else 1.832
        w.box(recess,d-.081,v,z+1.189,.122,width+.184,2.452,shadow)
        for side in (-1,1):
            u = v+side*(width*.5+.045)
            depth = max(.279,abs(d)+.128)
            w.box(fascia,d*.5,u,z+1.203,depth,.199,2.506,cast)
        w.box(metal,d+.039,v,z+2.451,.318,width+.512,.158,navy)
        w.box(signs,d+.118,v,z+2.629,.123,.78,.251,blue)
        if num in (208,578):
            panel(w,v-.581,v+.581,z+.093,z+2.266,1,2,d+.001)
            metal.stem(w.p(d+.232,v+.442,z+.802),w.p(d+.232,v+.442,z+1.292),.024,.024,silver,9)
        collider('Exit plane',w.p(d-.081,v,z+1.134),(.151,width+.089,2.328),w.rot)

    # Exterior stair/elevator headhouses coincide with the two offsets in
    # the central seam. HRDEM gives local peaks well above the parking decks.
    for x,y,dx,dy,top,sign in [(-332.975,-378.026,2.824,8.152,101.125,1),
                               (-332.749,-459.233,3.899,8.487,100.55,-1)]:
        body.box((x,y,(top+79.008)*.5),(dx,dy,top-79.008),cast)
        roof.box((x,y,top+.075),(dx+.267,dy+.263,.169),aggregate)
        roof.box((x,y,top+.181),(dx+.381,dy+.347,.079),salt)
        end_y = y+dy*.5*sign
        w = span((x+dx*.5*sign,end_y),(x-dx*.5*sign,end_y))
        panel(w,.221,w.span-.212,83.151,top-.619,3,13,.059)
        for j in range(6):
            z = east-j*pitch
            w.box(fascia,.087,w.span*.5,z,.265,w.span,.37,base)
        for side in (-1,1):
            for i in range(4):
                roof.box((x+side*dx*.5,y-dy*.5+(i+.5)*dy/4,top-1.022),
                         (.069,.072,1.979),aggregate)

    # South walk along the service building. The sloping glazed canopy is
    # supported by a lighter version of the exposed north truss.
    for x in (-331.368,-327.671):
        y = -465.204
        z = grade(x,y)
        metal.box((x,y,(z+85.642)*.5),(.154,.151,85.739-z),navy)
        metal.box((x,y,z+.061),(.328,.344,.189),aggregate)
        collider('South canopy pier',(x,y,(z+85.51)*.5),(.188,.188,85.691-z))
        beam(metal,(x,y,84.591),(x,y-1.029,85.529),.092,navy)
    for y in (-463.171,-466.158):
        for z in (85.006,85.616):
            metal.box((-329.56,y,z),(6.202,.078,.079),navy)
        for i in range(10):
            x = -332.651+.619*i
            a,b = (85.039,85.606) if i%2 else (85.606,85.039)
            beam(metal,(x,y,a),(x+.619,y,b),.049,navy)
    for j in range(7):
        x = -332.241+.906*j
        sashes.box((x,-464.577,85.928),(.897,3.431,.036),glass[3],Matrix.Rotation(.117,3,'X'))
        beam(metal,(x-.453,-466.27,85.754),(x-.453,-462.887,86.151),.068,navy)
    x,y = -327.021,-466.159
    z = grade(x,y)
    signs.box((x,y,z+1.276),(.294,.267,2.516),blue)
    signs.box((x,y,z+2.497),(.312,.283,.219),white)
    signs.box((x,y-.153,z+1.203),(.169,.058,.334),silver)
    collider('Help post',(x,y,z+1.259),(.293,.301,2.597))

    # Stay on the exposed roof. No lower decks, cars, ramps or interiors
    # are furnished behind the lined external openings.
    for lo,hi,z in [(-370.616,-336.354,west),(-334.907,-301.536,east)]:
        for x in (lo+2.949,hi-2.94):
            for i in range(25):
                y = -451.108+i*2.641
                if x>-305.82 and (y<-448.208 or y>-389.321):
                    continue
                roof.box((x,y,z+.014),(5.323,.094,.022),chalk)
                metrics['parking_stripes'] += 1
                if i<24:
                    stop = x+(1.827 if x>(lo+hi)*.5 else -1.827)
                    roof.box((stop,y+1.316,z+.061),(.166,1.764,.127),salt)
            for j in range(6):
                roof.box((x,-447.721+j*10.56,z+.013),(.072,7.853,.021),chalk)
        for i in range(12):
            x = lo+1.445+i*(hi-lo-2.834)/11
            roof.box((x,-419.337,z+.008),(.017,61.23,.014),base)
        for j in range(7):
            roof.box(((lo+hi)*.5,-448.741+j*9.761,z+.007),(hi-lo-.18,.014,.013),base)
        for x in (lo+5.921,hi-6.044):
            for y in (-442.671,-418.967,-394.198):
                lights.stem((x,y,z-.071),(x,y,z+.461),.228,.217,aggregate,12)
                lights.stem((x,y,z+.433),(x,y,z+4.318),.082,.056,navy,10)
                lights.box((x,y,z+4.353),(1.092,.081,.117),navy)
                for side in (-1,1):
                    lights.box((x+side*.488,y,z+4.339),(.342,.463,.133),slate)
                    lights.box((x+side*.488,y,z+4.255),(.301,.427,.062),glow)
                metrics['roof_lights'] += 1

    # North wayfinding sign, blue truss and booth derived from the exterior
    # photo by Jasmine Foong. The changeable lower poster is left blank.
    sx,sy = -352.458,-362.446
    z = grade(sx,sy)
    w = span((sx+.774,sy),(sx-.774,sy))
    w.box(signs,0,.774,z+1.724,.174,1.546,3.006,blue)
    w.box(signs,.092,.774,z+2.313,.027,1.531,.442,white)
    w.box(signs,.101,.774,z+1.312,.031,1.477,1.471,white)
    w.box(signs,0,.774,z+.172,.283,1.613,.329,aggregate)
    for d0,d1,r,mat in [(-.154,.089,.443,silver),(.088,.125,.43,yellow),(.124,.151,.406,blue)]:
        signs.stem(w.p(d0,.774,z+3.485),w.p(d1,.774,z+3.485),r,r,mat,48)
    for label,d,v,t,width,mat in [('P',.161,.774,3.485,.374,white),
                                  ('UBC',.098,.329,2.829,.454,white),
                                  ('Parking',.098,1.011,2.829,.81,yellow),
                                  ('West Parkade',.111,.774,2.394,1.207,blue),
                                  ('2140 Lower Mall',.111,.774,2.199,.816,blue),
                                  ('parking.ubc.ca',.096,.774,.422,1.139,white)]:
        letters(w,label,d,v,z+t,width,mat)
    collider('Parking pylon',(sx,sy,z+1.721),(1.571,.192,3.456))
    for x in (-354.032,-350.104):
        y = -364.281
        z = grade(x,y)
        metal.stem((x,y,z-.116),(x,y,z+4.462),.077,.068,brown,10)
        lights.box((x,y,z+4.535),(.428,.675,.169),slate)
        lights.box((x,y,z+4.434),(.367,.526,.054),glow)
        collider('Island light',(x,y,z+2.189),(.152,.152,4.512))

    def field(x0,x1,y0,y1,n,m):
        for j in range(n):
            a,b = x0+(x1-x0)*j/n+.005,x0+(x1-x0)*(j+1)/n-.005
            for i in range(m):
                c,d = y0+(y1-y0)*i/m+.005,y0+(y1-y0)*(i+1)/m-.005
                ground.add([(x,y,grade(x,y)+.018) for x,y in ((a,c),(b,c),(b,d),(a,d))],
                           [(0,1,2,3)],rng.choice([pave,pave,salt,aggregate]))
    field(-354.227,-349.916,-369.952,-363.579,4,6)
    field(-339.536,-337.792,-369.948,-362.594,2,7)
    field(-373.342,-366.253,-378.632,-376.499,6,2)
    field(-373.419,-365.823,-460.136,-458.12,6,2)
    field(-330.571,-328.878,-470.164,-462.996,2,6)
    field(-305.937,-299.899,-460.619,-458.596,5,2)
    field(-305.377,-294.568,-379.424,-377.52,9,2)
    for x in (-354.294,-349.848):
        for y in np.arange(-369.344,-363.419,1.094):
            z = grade(x,y)
            ground.box((x,y,z+.032),(.198,1.084,.185),yellow)
            metrics['curb_blocks'] += 1
    # Shrubs around the north gates and along the southern service path.
    # The measured west-side tree line remains unaltered.
    green = [finish('Hedge '+str(j),rgb,.853,.002) for j,rgb in enumerate(
        [(.03,.069,.014),(.063,.122,.017),(.097,.169,.023),(.112,.216,.039)])]
    metrics['shrubs'] = 0
    for x0,x1,y0,y1,n in [(-372.692,-366.659,-375.827,-367.374,73),
                          (-372.302,-371.312,-453.059,-383.972,172),
                          (-337.111,-333.621,-368.973,-363.633,32),
                          (-320.924,-306.445,-464.591,-463.551,35),
                          (-344.567,-336.112,-469.343,-468.536,28)]:
        for _ in range(n):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            z = grade(x,y)
            h = rng.uniform(.422,.964)
            plants.crown((x,y,z+.417*h),(.421,.459,.548*h),rng.choice(green[:2]),rng,1)
            for j in range(38):
                a = tau*rng.random()
                q = Vector((x+.359*cos(a),y+.37*sin(a),z+h*rng.uniform(.191,.865)))
                for angle in (a-.594,a+.594):
                    blade = Vector((cos(angle),sin(angle),rng.uniform(.259,1.286)))*rng.uniform(.067,.231)
                    side = Vector((-blade.y,blade.x,.011))*.284
                    plants.add([q,q+blade*.512-side,q+blade,q+blade*.61+side],[(0,1,2),(0,2,3)],
                               rng.choice(green))
            metrics['shrubs'] += 1

    for f,name in [(body,'Recessed exterior'),(fascia,'Exposed deck edges'),
                   (recess,'Shadow lines'),(rails,'Blue guards'),(soffits,'Slab soffits'),
                   (roof,'Open roof decks'),(sashes,'Glass'),(lights,'Light fittings'),
                   (metal,'Blue truss and metalwork'),(signs,'Wayfinding'),
                   (ground,'Lower Mall path'),(plants,'North and south beds')]:
        o = gm.asset(col,'Parkade | '+name,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f is body:
            o['collider'] = 'mesh'
    for name,x,y,target,lens in [
        (VIEWS[0],-359.647,-351.113,(-351.497,-369.689,85.571),19.122),
        (VIEWS[1],-385.992,-449.558,(-370.849,-429.594,86.695),18.443)]:
        camera(col,name,(x,y,grade(x,y)+1.642),target,lens).parent = frame
    return dict(uid='VBL10284',cameras=list(VIEWS),entries=entries,source_points=len(p),
                deck_heights_m=[west,east],meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
