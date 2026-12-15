"""Campus & Community Planning at 2210 West Mall. Exterior only.

Retire BLD_CCP and CCP | Campus envelope. The northern wing has a real
interior opening in the UBC exterior polygon. Preserve the void through
roof, walls and collision. See WestStudies_Planning.md for limitations.
"""
from math import atan2, cos, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Mall_North import _mesh
from Maquette import Form
from WestStudies_CIRS import prism, span


VIEWS = ('PlanningLane','PlanningWest')
SCANS = {
    'Planning | '+name: ('Architecture/concrete_wall_007_base.jpg',list(rgb))
    for name,rgb in [('White stucco',(2.024,2.137,2.288)),('Base course',(.538,.566,.585)),
                     ('Warm grey',(.947,.893,.811)),('Edge',(.563,.511,.443)),
                     ('Pale grey',(1.213,1.176,1.117)),('Ageing',(.79,.736,.673)),
                     ('Sill',(1.302,1.388,1.515)),('Gravel',(.43,.433,.437))]
}
ANCHORS = [
    [(-227.398,-468.506),(-235.342,-468.517),(-235.34,-470.437),(-237.593,-470.44),
     (-237.596,-468.603),(-245.069,-468.613),(-245.042,-487.094),(-237.558,-487.083),
     (-237.558,-486.769),(-235.629,-486.767),(-235.629,-486.977),(-221.581,-487.029),
     (-221.589,-480.55),(-225.271,-480.556),(-225.272,-479.012),(-227.383,-479.015)],
    [(-237.526,-473.387),(-235.257,-473.439),(-235.4,-479.603),(-237.265,-479.56),
     (-237.328,-482.311),(-237.732,-482.302)],
    [(-242.387,-514.969),(-221.019,-514.907),(-221.035,-493.994),(-245.541,-493.969),
     (-245.519,-513.296),(-244.415,-513.295),(-244.415,-513.493),(-242.388,-513.492)]]
DOORS = {
    130: (-235.22807,-494.16682),155: (-225.86778,-481.11225),
    271: (-244.30109,-509.32364),661: (-241.90358,-486.9379),
    1030: (-236.55693,-486.76790)}


def court(f,outer,inner,z0,z1,mat):
    """Triangulate the two caps around a clockwise courtyard boundary."""
    rings = [[Vector((*v,0)) for v in ring] for ring in (outer,inner)]
    pts = rings[0]+rings[1]
    n = len(pts)
    ts = tessellate_polygon(rings)
    assert len(ts)==n
    faces = []
    for i,j,k in ts:
        if (pts[j]-pts[i]).cross(pts[k]-pts[i]).z<0:
            j,k = k,j
        faces.extend([(k,j,i),(i+n,j+n,k+n)])
    for i0,i1 in [(0,len(outer)),(len(outer),n)]:
        for i in range(i0,i1):
            j = i+1 if i+1<i1 else i0
            faces.append((i,j,j+n,i+n))
    f.add([(v.x,v.y,z) for z in (z0,z1) for v in pts],faces,mat)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shell, = [o for o in scene.objects if o.name.startswith('BLD_CCP_')]
    assert shell['uid']=='VBL10332'
    local = world.inverted() @ shell.matrix_world
    samples = [(local@v.co).xy for v in shell.data.vertices if abs((local@v.co).z-95.807)<.002]
    assert len(samples)==30
    north,hole,south = [[min(samples,key=lambda v:(v-Vector(q)).length) for q in ring] for ring in ANCHORS]
    fit = max((v-Vector(q)).length for v,q in zip(north+hole+south,sum(ANCHORS,[])))
    assert fit<.002 and len(set(map(tuple,north+hole+south)))==30
    col = group(scene,'West | Campus and Community Planning','PlanningMall')
    col['source'] = 'UBC VBL10332 VSBL10142 VSBL10146, UBC Facilities, Maps August 2024 and HRDEM'
    tin = Grade(scene)
    rng = random.Random(10332)
    main,roofs,trim,glass,rails,canopy,paving,props,greenery = [Form() for _ in range(9)]
    metrics = dict(lights=0,paving=0,downpipes=0,hedge_runs=0)
    doors = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def solid(label,p,size,rot=None):
        o = bpy.data.objects.new('Planning | '+label,None)
        col.objects.link(o)
        o.parent = frame
        o.location = p
        o.empty_display_size = .03
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name,m=1.):
        key = 'planning_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = m
        return key

    def tint(name):
        label = 'Planning | '+name
        _,rgb = SCANS[label]
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(label,2.758)

    def finish(name,rgb,rough=.429,metal=.022):
        key = 'planning_'+name
        gm.basic(key,rgb,rough,metal,'Planning | '+name)
        return key

    stucco,plinth,warm,edge,cool,aged,sill,gravel = [tint(n) for n in
        ('White stucco','Base course','Warm grey','Edge','Pale grey','Ageing','Sill','Gravel')]
    metal = use('Garden | Aluminium')
    dark = use('Garden | Slate')
    black = use('IBLC | Shadow')
    panes = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    teal = finish('Blue green',(.054,.191,.188),.351,.248)
    white = finish('Painted frames',(.691,.724,.748),.34,.093)
    cobalt = finish('Blue plaque',(.007,.024,.093),.305)
    foil = finish('Convex mirror',(.314,.381,.457),.17,.827)
    leaf = [finish('Boxwood '+str(i),rgb,.82) for i,rgb in enumerate(
        [(.03,.074,.019),(.049,.118,.025),(.069,.128,.025),(.127,.181,.031)])]

    def edge_wall(r,i):
        return span(r[i],r[(i+1)%len(r)])

    def recess(w,num,d,width):
        u = (Vector(DOORS[num])-w.start).dot(w.axis)
        return [w.p(t,u+v,0).xy for t,v in [(0,-width),(-d,-width),(-d,width),(0,width)]]

    # CCP 1 is the southern wing. Its north and west thresholds are inset
    # from the roof polygon by 0.19 m and 1.22 m respectively.
    sw = edge_wall(south,3)
    sn = edge_wall(south,2)
    main_entry = recess(sn,130,.282,1.495)
    service = recess(sw,271,1.308,1.04)
    lower_s = [*south[:3],*main_entry,south[3],*service,*south[4:]]
    prism(main,lower_s,84.811,90.551,stucco)
    prism(main,south,90.551,94.175,stucco)
    prism(roofs,south,94.175,94.268,gravel)
    # CCP 2 has a separate small courtyard, a north notch and two south exits.
    nw = edge_wall(north,5)
    ns = edge_wall(north,6)
    office = recess(ns,661,.239,1.219)
    rear = [(-225.271,-481.198),(-226.627,-481.198),(-226.627,-479.012)]
    lower_n = [*north[:7],*office,*north[7:14],*rear,north[15]]
    court(main,lower_n,hole,84.809,90.065,stucco)
    court(main,north,hole,90.065,93.139,stucco)
    court(roofs,north,hole,93.139,93.232,gravel)

    def grid(w,l,r,lo,hi,n=3,upper=False,band=False):
        mid,z = (l+r)*.5,(lo+hi)*.5
        w.box(trim,.034,mid,z,.092,r-l+.136,hi-lo+.118,black)
        for i in range(n):
            a,b = l+(r-l)*i/n,l+(r-l)*(i+1)/n
            split = lo+(hi-lo)*(.636 if upper else .281)
            w.sheet(glass,.089,a,b,lo,split,rng.choice(panes[:3]))
            w.sheet(glass,.089,a,b,split,hi,rng.choice(panes[:4]))
            metrics['lights'] += 2
        for i in range(n+1):
            heavy = i in (0,n) or band and i%3==0
            w.box(trim,.119,l+(r-l)*i/n,z,.156 if heavy else .083,
                  .064 if heavy else .032,hi-lo+.055,white if band else dark)
        for t in (lo,split,hi):
            w.box(trim,.121,mid,t,.122,r-l+.046,.046,white if band else dark)
        w.box(trim,.117,mid,lo-.068,.338,r-l+.261,.096,sill if band else teal)
        w.box(trim,.232,mid,lo-.102,.119,r-l+.287,.059,white if band else teal)
        w.box(trim,.098,mid,hi+.061,.176,r-l+.159,.075,white)

    def door(w,num,width,glazed=False):
        ref = Vector(DOORS[num])
        u = (ref-w.start).dot(w.axis)
        assert width*.5+.022 < u < w.span-width*.5-.022,(num,u,w.span)
        xy = w.p(.091,u,0).xy
        z = grade(*w.p(.231,u,0).xy)+.016
        doors[str(num)] = [round(v,4) for v in (*xy,z,(ref-xy).length)]
        w.box(trim,.052,u,z+1.177,.121,width+.221,2.379,black)
        w.sheet(glass,.118,u-width*.5,u+width*.5,z+.074,z+2.202,panes[0] if glazed else teal)
        for v in (u-width*.5,u+width*.5):
            w.box(trim,.128,v,z+1.139,.173,.079,2.267,metal)
        for v,t in [(.124,.157),(2.237,.084),(.918,.071)]:
            w.box(trim,.134,u,z+v,.159,width-.06,t,metal)
        w.box(rails,.191,u,z+.027,.237,width+.196,.048,metal)
        x = u+.357
        for t in (.763,1.302):
            props.stem(w.p(.209,x,z+t),w.p(.294,x,z+t),.016,.016,metal,8)
        props.stem(w.p(.294,x,z+.736),w.p(.294,x,z+1.332),.018,.018,metal,10)
        if glazed:
            for side in (-1,1):
                x = u+side*(width*.5+.231)
                w.box(glass,.109,x,z+1.194,.055,.359,2.153,panes[2])
                w.box(trim,.157,x+side*.183,z+1.21,.126,.053,2.194,metal)
            w.box(props,.133,u,z+2.578,.121,.859,.313,cobalt)

    door(span(*main_entry[1:3]),130,1.113,True)
    door(span(*office[1:3]),661,1.094,True)
    door(span(*service[1:3]),271,1.016)
    door(span(*rear[:2]),155,.951)
    door(edge_wall(north,8),1030,.981)

    # West Mall views distinguish the broad two-light punched windows on the
    # older northern building from CCP 1's continuous high ribbon.
    for i in range(5):
        v = nw.span*(i+.5)/5
        grid(nw,v-1.141,v+1.141,90.73,92.563,2,True)
        grid(nw,v-1.09,v+1.09,87.842,89.604,2)
    grid(sw,.479,sw.span-.548,91.201,93.548,21,True,True)
    grid(sw,.514,13.946,87.772,89.872,15,False,True)
    grid(sw,16.655,18.763,87.772,89.872,2,False,True)
    sw.box(canopy,.258,sw.span*.5,90.526,.629,sw.span+.32,.188,white)
    sw.box(canopy,.537,sw.span*.5,90.569,.092,sw.span+.386,.113,teal)
    for w in [edge_wall(north,j) for j in (0,4,6,10,15)]:
        n = max(1,round(w.span/3.587))
        for i in range(n):
            v = (i+.5)*w.span/n
            grid(w,v-1.102,v+1.102,90.76,92.565,2,True)
            if w.start!=ns.start:
                grid(w,v-1.024,v+1.024,88.823,90.147,2)
    for w in (sn,edge_wall(south,0),edge_wall(south,1)):
        cols = round((w.span-1.075)/1.039)
        grid(w,.538,w.span-.538,91.258,93.423,cols,True,True)
        for k in range(5):
            u = w.span*(k+.5)/5
            if w is sn and abs(u-(Vector(DOORS[130])-w.start).dot(w.axis))<3.176:
                continue
            grid(w,u-1.516,u+1.516,88.827,90.295,3,False,True)
    for ring,top in [(south,94.244),(north,93.223),(hole,93.222)]:
        for j in range(len(ring)):
            w = edge_wall(ring,j)
            w.box(roofs,.048,w.span*.5,top,.296,w.span+.066,.197,white)
            if w.span<4:
                continue
            if ring is south:
                w.box(canopy,.148,w.span*.5,top-.098,.464,w.span+.111,.091,dark)
            for u in (() if ring is hole else (.242,)):
                z = grade(*w.p(.113,u,0).xy)
                rails.stem(w.p(.126,u,z+.047),w.p(.126,u,top),.045,.045,metal,11)
                for t in np.arange(z+.282,top-.41,1.67):
                    w.box(rails,.089,u,t,.104,.139,.029,dark)
                    rails.stem(w.p(.126,u,t),w.p(.126,u,t+.029),.051,.051,metal,10)
                metrics['downpipes'] += 1
            if ring is not hole:
                for i in range(max(1,round(w.span/1.854))):
                    n = max(1,round(w.span/1.854))
                    u = w.span*(i+.5)/n
                    if any((w.p(0,u,0).xy-Vector(q)).length<2.54 for q in DOORS.values()):
                        continue
                    z = grade(*w.p(.085,u,0).xy)
                    w.box(trim,.021,u,z-.263,.089,w.span/n-.011,1.038,plinth)

    # A dark overhead connector crosses the paver lane between 661 and 130.
    # Keep daylight and the lower walk clear below it. Its width is estimated.
    x,y = -241.981,-490.531
    canopy.box((x,y,90.029),(2.587,6.974,.219),dark)
    canopy.box((x,y,89.912),(2.492,6.901,.068),white)
    for v in (x-1.249,x+1.249):
        canopy.box((v,y,90.089),(.159,6.917,.285),teal)
        for t in (-492.176,-488.821):
            z = grade(v,t)
            canopy.box((v,t,(z+89.923)*.5),(.13,.121,90.046-z),dark)
            solid('Canopy post',(v,t,(z+89.947)*.5),(.144,.14,90.126-z))
    for t in (-492.831,-491.16,-489.493,-487.977):
        props.box((x,t,89.864),(.681,.142,.064),metal)
        props.box((x,t,89.833),(.614,.108,.029),white)

    def field(l,r,a,b,n,m,brick=True):
        dx,dy = (r-l)/n,(b-a)/m
        for j in range(m):
            left = l-(dx*.5 if brick and j%2 else 0)
            while left < r-.014:
                x0,x1 = max(l,left)+.0031,min(r,left+dx)-.0031
                y0,y1 = a+j*dy+.0031,a+(j+1)*dy-.0031
                pts = [(x,y,grade(x,y)+.016) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
                paving.add(pts+[(x,y,z-.066) for x,y,z in pts],
                           [(0,1,2,3),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],
                           rng.choice([cool,warm,aged,warm,cool,edge]) if brick else warm)
                metrics['paving'] += 1
                left += dx

    # Hard landscape 738 follows a wide lane on the west, a T at the two
    # entrances and a narrower access from the east between beds 2312/2366.
    field(-256.48,-245.06,-494.036,-489.351,34,23)
    field(-245.06,-240.216,-493.961,-487.109,14,32)
    field(-240.216,-232.38,-491.976,-486.983,24,25)
    field(-235.248,-232.38,-493.974,-491.976,9,10)
    field(-232.38,-221.558,-491.441,-489.655,31,9)
    field(-221.557,-219.274,-489.443,-479.495,4,13,False)
    # Interpolate an actual walkable top from the terrain to the upper
    # doorway along route 6888, respecting the grade on either end.
    start,stop,tail = -240.216,-238.722,-235.248
    center = -492.969
    z0 = grade(start,center)-.007
    z1 = grade(tail,center)+.012
    width = 1.956
    for i in range(4):
        x = start+(stop-start)*(i+.5)/4
        z = z0+(z1-z0)*(i+1)/4
        paving.box((x,center,z-.331),((stop-start)/4+.003,width,.662),sill)
        paving.box((x-(stop-start)/8+.027,center,z-.022),(.078,width+.009,.042),edge)
    incline = Matrix.Rotation(-atan2(z1-z0,stop-start),3,'Y')
    mid = Vector(((start+stop)*.5,center,(z1+z0)*.5))+incline@Vector((0,0,-.122))
    solid('Four risers',mid,(((stop-start)**2+(z1-z0)**2)**.5+.024,width,.244),incline)
    mid = ((stop+tail)*.5,center,z1-.287)
    solid('Door landing',mid,(tail-stop,width,.574))
    paving.box(mid,(tail-stop,width,.574),warm)
    for j in range(9):
        x = stop+(tail-stop)*(j+.5)/9
        for i in range(8):
            paving.box((x,center+width*((i+.5)/8-.5),z1-.006),
                       ((tail-stop)/9-.006,width/8-.006,.038),rng.choice([warm,aged,cool]))
            metrics['paving'] += 1
    for sign in (1,-1):
        y = center+sign*.916
        x2 = tail-.797
        for x,z in [(start,z0),(stop,z1),(x2,z1)]:
            rails.stem((x,y,z-.176),(x,y,z+.952),.026,.026,metal,10)
            rails.stem((x,y,z+.024),(x,y,z+.048),.066,.066,metal,10)
        for dz in (.512,.963):
            rails.stem((start,y,z0+dz),(stop,y,z1+dz),.026,.026,metal,10)
            rails.stem((stop,y,z1+dz),(x2,y,z1+dz),.026,.026,metal,10)
        solid('Stair rail',((start+x2)*.5,y,z1+.141),(x2-start,.072,1.643))

    # The mapped east ramp 1380 folds back on itself in the narrow gap.
    # Only the central and outer rails run the full length of a flight.
    for x,y0,y1 in [(-220.668,-487.123,-480.444),(-219.612,-485.375,-480.45),
                    (-221.471,-488.891,-480.451)]:
        for ya,yb in zip(np.linspace(y0,y1,7),np.linspace(y0,y1,7)[1:]):
            za,zb = grade(x,ya),grade(x,yb)
            rails.stem((x,ya,za-.115),(x,ya,za+.936),.019,.019,metal,9)
            for dz in (.131,.61,.944):
                rails.stem((x,ya,za+dz),(x,yb,zb+dz),.021,.021,metal,9)
            solid('Ramp rail',(x,.5*(ya+yb),.5*(za+zb)+.419),(.059,yb-ya,1.181))
        z = grade(x,y1)
        rails.stem((x,y1,z-.057),(x,y1,z+.957),.022,.022,metal,9)

    # West Mall monument and convex mirror at the south edge of the walk.
    xx,yy = -254.49,-495.078
    z = grade(xx,yy)
    sign = span((xx,yy+.786),(xx,yy-.786))
    sign.box(props,0,.786,z+1.078,.184,1.568,1.824,cobalt)
    sign.box(props,0,.786,z+.131,.26,1.702,.294,plinth)
    solid('Monument',(xx,yy,z+.963),(.204,1.583,2.002))
    for body,v,t,width in [('UBC',.398,1.717,.454),('Campus and',.73,1.272,1.253),
                           ('Community',.738,1.031,1.256),('Planning',.623,.784,.973),
                           ('2210 West Mall',.669,.447,1.031)]:
        font = bpy.data.curves.new('Planning temporary','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.extrude = .012
        font.resolution_u = 4
        obj = bpy.data.objects.new('Temporary address',font)
        col.objects.link(obj)
        try:
            me = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width/(max(p.co.x for p in me.vertices)-min(p.co.x for p in me.vertices))
        pts = [(p.co.z*scale,p.co.x*scale,p.co.y*scale) for p in me.vertices]
        faces = [tuple(f.vertices) for f in me.loop_triangles if f.area*scale**2>1.e-11]
        me.clear_geometry()
        me.from_pydata(pts,[],faces)
        me.update()
        me.materials.append(gm.materials[white])
        o = bpy.data.objects.new('Planning | '+body,me)
        col.objects.link(o)
        o.parent = frame
        o.location = sign.p(.102,v,z+t)
        o.rotation_euler = sign.rot.to_euler()
    x,y = -255.478,-494.56
    z = grade(x,y)
    props.stem((x,y,z-.121),(x,y,z+3.577),.059,.046,dark,11)
    props.stem((x,y,z+3.493),(x,y+.376,z+3.533),.032,.032,dark,9)
    props.stem((x,y+.379,z+3.536),(x,y+.379,z+3.381),.083,.229,dark,13)
    props.stem((x,y+.379,z+3.389),(x,y+.379,z+3.298),.187,.139,white,13)
    props.stem((x,y,z+2.517),(x-.104,y+.146,z+2.469),.351,.357,dark,24)
    props.stem((x-.103,y+.143,z+2.471),(x-.119,y+.161,z+2.463),.325,.319,foil,24)
    solid('Lamp',(x,y,z+1.656),(.136,.136,3.541))

    # Preserve all mapped trunks. The hedge surface is a flattened crown
    # with a ragged fringe and small independent folded leaves at its skin.
    verts,faces,rgb = [],[],[]
    for x0,x1,y0,y1,h in [(-251.46,-245.169,-488.764,-487.676,1.509),
                          (-250.013,-245.918,-495.21,-494.642,1.391),
                          (-250.057,-249.212,-504.213,-495.636,1.416),
                          (-231.936,-222.435,-488.048,-487.374,.747),
                          (-231.819,-222.296,-493.512,-492.645,.627)]:
        wide = x1-x0>y1-y0
        length = max(x1-x0,y1-y0)
        count = round(length/.179)
        radius = min(.523,min(x1-x0,y1-y0)*.551)
        cross = Vector((0,1,0) if wide else (-1,0,0))
        up = Vector((0,0,1))
        def flatten(x):
            return (1 if x>=0 else -1)*abs(x)**.486
        rings = []
        for j in range(count+1):
            t = j/count
            x = x0+length*t if wide else (x0+x1)*.5
            y = (y0+y1)*.5 if wide else y0+length*t
            z = grade(x,y)
            root = Vector((x,y,z+h*.482))
            shape = 1.-.016*sin(j*.827)+rng.uniform(-.017,.016)
            ring = []
            for k in range(20):
                a = k*tau/20
                offset = cross*radius*flatten(cos(a))+up*h*.526*flatten(sin(a))
                ring.append(root+offset*shape*rng.uniform(.951,1.036))
            rings.append(ring)
        greenery.add(rings[0],[tuple(reversed(range(20)))],leaf[0])
        greenery.add(rings[-1],[tuple(range(20))],leaf[0])
        for left,right in zip(rings,rings[1:]):
            for k in range(20):
                l,r = k,(k+1)%20
                corners = [left[l],left[r],right[r],right[l]]
                greenery.add(corners,[(0,1,2),(0,2,3)],rng.choice(leaf[:2]))
                a = (k+.5)*tau/20
                normal = cross*cos(a)+up*sin(a)
                if normal.z<-.551:
                    continue
                for _ in range(11):
                    t = rng.random()
                    q = left[l].lerp(left[r],t).lerp(right[l].lerp(right[r],t),rng.random())
                    q += normal*rng.uniform(-.009,.043)
                    angle = rng.random()*tau
                    d = Vector((cos(angle),sin(angle),rng.uniform(-.79,.999)))+normal*.897
                    blade = d.normalized()*rng.uniform(.052,.156)
                    side = blade.cross(up).normalized()*blade.length*rng.uniform(.199,.392)
                    i = len(verts)
                    verts += [q,q+blade*.446-side,q+blade,q+blade*.629+side]
                    faces += [(i,i+1,i+2),(i,i+2,i+3)]
                    hue = np.array(rng.choice([(.035,.091,.017),(.068,.147,.024),(.105,.178,.036)]))
                    hue *= rng.uniform(.68,1.18)*(1+.256*normal.z)
                    rgb.extend([hue*.539,hue*.886,hue*1.222,hue])
        metrics['hedge_runs'] += 1
        solid('Hedge',((x0+x1)*.5,(y0+y1)*.5,grade((x0+x1)*.5,(y0+y1)*.5)+h*.476),
              (x1-x0,y1-y0,h))

    for f,title in [(main,'Office volumes'),(roofs,'Roofs'),(trim,'Stucco and sills'),
                    (glass,'Window bands'),(rails,'Handrails and drains'),
                    (canopy,'Canopy and fascias'),(paving,'Walk and stairs'),
                    (props,'Sign light and mirror'),(greenery,'West hedges')]:
        o = gm.asset(col,'Planning | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f is main:
            o['collider'] = 'mesh'
    o = _mesh(col,frame,'Planning foliage',np.asarray(verts),np.asarray(faces,'i'),
              'Wells | Summer foliage',{'Patina':np.asarray(rgb)})
    o.name = o.data.name = 'Planning | Hedge leaves'
    o['ground_source'] = 'CCP UBC beds 2238, 2312, 2366 and 2429'
    metrics['hedge_leaves'] = len(verts)//4
    for name,x,y,target,lens in [
        (VIEWS[0],-252.973,-492.73,(-242.878,-490.928,89.879),18.879),
        (VIEWS[1],-264.836,-497.737,(-245.22,-495.177,89.252),19.142)]:
        camera(col,name,(x,y,grade(x,y)+1.642),target,lens).parent = frame
    assert set(map(int,doors))==set(DOORS)
    return dict(uid='VBL10332',sections=['VSBL10142','VSBL10146'],cameras=list(VIEWS),
                outline_fit_m=round(fit,6),doors=doors,stair_rise_m=round(z1-z0,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
