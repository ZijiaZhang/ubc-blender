"""Second pass at the ESC upper landing, Forward entrance and EDC edges.

Archive the v017 visual object 'Forward | Concrete approaches' in both
engines after building. No changes to that module's original mesh data,
street terrain, retired mass, door positions or stair collision surfaces.
"""
from math import atan2
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm
from Mall_Forward import SCANS as FORWARD_SCANS
from Mall_Student import SCANS as STUDENT_SCANS


MODULE = 'EngineeringEntries'
VIEWS = ('ForwardEntry', 'StudentLanding')
PAVEMENT = 'Forward | Concrete approaches'
SCANS = {**FORWARD_SCANS, **STUDENT_SCANS}


def _clip(points, axis, limit, sign):
    """Clip a planar XYZ polygon along a vertical boundary."""
    result = []
    if not points:
        return result
    a = points[-1]
    previous = (a[axis]-limit)*sign
    for b in points:
        current = (b[axis]-limit)*sign
        if (previous < 0) != (current < 0):
            t = previous/(previous-current)
            hit = a + (b-a)*t
            hit[axis] = limit
            result.append(hit)
        if current >= 0:
            result.append(b)
        previous, a = current, b
    return result


def _drape(scene, frame, ob, use):
    """Split the 226 finish panels exactly at the evaluated terrain edges."""
    inv = frame.matrix_world.inverted()
    m = inv @ ob.matrix_world
    src = np.array([m @ v.co for v in ob.data.vertices], dtype=float)
    assert len(src) == 226*8
    dg = bpy.context.evaluated_depsgraph_get()
    terrain, = [o for o in scene.objects if o.get('sector_id') == 'SEC_005_010']
    tile = terrain.evaluated_get(dg)
    matrix = np.asarray(inv @ tile.matrix_world, dtype=float)
    p = np.empty((len(tile.data.vertices),3),'f')
    tile.data.vertices.foreach_get('co',p.ravel())
    p = p @ matrix[:3,:3].T + matrix[:3,3]
    tile.data.calc_loop_triangles()
    idx = np.empty((len(tile.data.loop_triangles),3),'i')
    tile.data.loop_triangles.foreach_get('vertices',idx.ravel())
    tri = p[idx]
    lo, hi = tri[:,:,:2].min(1), tri[:,:,:2].max(1)
    mask = ((lo < src[:,:2].max(0)) & (hi > src[:,:2].min(0))).all(1)
    tri, lo, hi = tri[mask], lo[mask], hi[mask]
    top, seams = Form(), Form()
    square_m, maximum_error, splits = 0., 0., 0
    coating = [use(s.material.name,3.33 if 'Broom' in s.material.name else 3.4)
               for s in ob.material_slots]
    edge = use('Forward | Ash',2.41)
    for j, panel in enumerate(src.reshape((-1,8,3))):
        a,b = panel[:4,:2].min(0), panel[:4,:2].max(0)
        area = (b[0]-a[0])*(b[1]-a[1])
        assert area > .01
        mat = coating[ob.data.polygons[j*5].material_index]
        count, covered = 0, 0.
        for cell in tri[((lo<b)&(hi>a)).all(1)]:
            poly = list(cell)
            for axis in (0,1):
                poly = _clip(poly,axis,a[axis],1.)
                poly = _clip(poly,axis,b[axis],-1.)
            if len(poly)<3:
                continue
            points = [v+np.array((0.,0.,.0145)) for v in poly]
            faces = []
            for k in range(1,len(points)-1):
                u,v = points[k]-points[0], points[k+1]-points[0]
                size = (u[0]*v[1]-u[1]*v[0])*.5
                if abs(size) < 1.e-7:
                    continue
                faces.append((0,k,k+1) if size>0 else (0,k+1,k))
                covered += abs(size)
            if not faces:
                continue
            count += 1
            top.add(points,faces,mat)
            for s,t in zip(points,points[1:]+points[:1]):
                if np.linalg.norm(s[:2]-t[:2])<.0006:
                    continue
                if any(s[i] == t[i] and s[i] in (a[i],b[i]) for i in (0,1)):
                    dz = np.array((0.,0.,-.035))
                    seams.add([s,t,t+dz,s+dz],[(0,3,2,1)],edge)
        assert count, ('No TIN support under Forward panel',j)
        maximum_error = max(maximum_error,abs(covered-area))
        square_m += covered
        splits += count
    assert maximum_error < .00015, maximum_error
    return top, seams, dict(panels=226,terrain_fragments=splits,
                            max_panel_error_m2=round(maximum_error,9),
                            area_m2=round(square_m,4),finish_mm=14.5)


def _edc_edges(ground,asset,steel,zinc,shadow,court):
    """Join the v018 apron and last shade outriggers after the Cycles check."""
    trim, groundcover = Form(), Form()
    def panels(x0,x1,y0,y1,n,m):
        for i in range(n):
            a,b = x0+(x1-x0)*i/n+.005,x0+(x1-x0)*(i+1)/n-.005
            for j in range(m):
                c,d = y0+(y1-y0)*j/m+.005,y0+(y1-y0)*(j+1)/m-.005
                points = [(x,y,ground(x,y)+.016)
                          for x in np.linspace(a,b,5) for y in np.linspace(c,d,5)]
                quads = [(k,k+5,k+6,k+1) for k in range(20) if k%5!=4]
                groundcover.add(points,quads,court)

    panels(78.726,100.173,-692.721,-691.04,18,2)
    panels(66.083,67.355,-692.185,-689.481,1,3)
    panels(67.355,70.395,-692.185,-691.186,3,1)
    # The east bank already has v018 slabs. Hide the seam at the lawn edge
    # with a line of modular stainless catch trays with recessed slots.
    x = 110.075
    for i in range(28):
        y = -687.075+(i+.5)*17.033/28
        p = Vector((x,y-.299,ground(x,y-.299)+.022))
        q = Vector((x,y+.299,ground(x,y+.299)+.022))
        R = Matrix.Rotation(atan2(q.z-p.z,q.y-p.y),3,'X')
        trim.box((p+q)*.5,(.122,(p-q).length,.013),zinc,R)
        for j in range(10):
            trim.box(p.lerp(q,(j+.5)/10)+Vector((0.,0.,.006)),(.093,.017,.005),shadow,R)

    # Close the previously unsupported diagonal stays at the two outboard
    # ends of the cedar screen. Mirror Design's face_y and shade stations.
    third = 105.3176
    R = Matrix.Rotation(atan2(-.0494,1.),3,'Z')
    for x,anchor in ((76.425,78.584),(101.973,100.561)):
        y = -691.047-.0494*(x-78.72621)-.0879*(third-95.3676)-.654
        a = Vector((x+.024,y+1.291,third-.295))
        b = Vector((x,y,third-.341))
        for p in (a,b):
            q = p+Vector((anchor-p.x,-.0494*(anchor-p.x),.0))
            trim.box((p+q)*.5,((q-p).length+.104,.098,.136),zinc,R)
            trim.box(q,(.135,.151,.177),steel,R)
        trim.box((a+b)*.5,(.068,1.349,.112),steel)
        trim.stem(b,a+Vector((anchor-x,0.,0.)),.021,.021,zinc,8)
    asset(trim,'EDC outriggers and slot drain')
    asset(groundcover,'EDC apron returns')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'Engineering | Upper terrace and north approach',MODULE)
    col['sources'] = 'UBCV VBL10044, VBL10073, VBL10064. MKPhoto-3053, 3211, 3618. Built Rain City 2017, EDC F08.'
    col['replaces_visual'] = PAVEMENT
    rng = random.Random(1004410073)
    def use(name,tile=1.):
        key = 'engineering_entries_' + name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def asset(form,label,edge=0.,solid=False):
        obj = gm.asset(col,'Entries | '+label,form,edge,np.mean(form.v,axis=0))
        obj.parent = frame
        if edge:
            obj.modifiers[0].segments = 2
        if solid:
            obj['collider'] = 'mesh'
        return obj

    def ground(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    old = scene.objects[PAVEMENT]
    top,seams,stats = _drape(scene,frame,old,use)
    asset(top,'Forward draped approaches')['replaces_visual'] = PAVEMENT
    asset(seams,'Forward saw cuts')
    bronze = use('Forward | Deep bronze')
    silt = use('Forward | Ash',2.41)
    pale = use('Forward | Sand',2.41)
    zinc = use('Learners | zinc')
    steel = use('Garden | Aluminium')
    shadow = use('Street | Black gasket')
    opal = use('Barber | Opal')
    chalk = use('ESC | Powder coated silver')
    gray = use('ESC | Pearl cladding')
    charcoal = use('ESC | Graphite fascia')
    court = use('ESC | Weathered walk',2.83)
    brick = use('Forward | Oxblood',2.41)
    main,weather,hardware = Form(), Form(), Form()
    # Reuse v017's main pair. Face North and keep the edge of the sill clear.
    xc, yfront, zfoot = -170.253,-610.939,92.69
    for x in (xc-1.087,xc,xc+1.087):
        main.box((x,yfront,zfoot+1.351),(.057,.067,2.707),bronze)
        main.box((x-.019,yfront+.039,zfoot+1.351),(.018,.022,2.704),zinc)
    for sign in (-1,1):
        x = xc+.518*sign
        for dz in (.241,2.147,2.214,2.666):
            main.box((x,yfront+.005,zfoot+dz),(.996,.074,.038),bronze)
        for k in range(3):
            main.box((x+.47*sign,yfront+.058,zfoot+.413+.673*k),(.043,.037,.116),steel)
        for k in range(7):
            main.box((x+(k-3)*.137,yfront+.012,zfoot+.151),(.009,.015,.012),silt)
        main.box((xc+.117*sign,yfront+.077,zfoot+1.057),(.034,.044,.322),steel)
        for h in (.943,1.178):
            main.box((xc+.117*sign,yfront+.038,zfoot+h),(.034,.103,.033),steel)
        for k in range(12):
            x = xc+sign*(1.154+.281*(k%3))
            main.box((x,-610.942,zfoot+.255+(k//3)*.593),(.266,.148,.573),brick)
    for h in (zfoot+2.749,zfoot+2.795):
        main.box((xc,-610.917,h),(3.514,.176,.043),silt)
    for i in range(8):
        y = -607.35-.301*i-.064
        z = 91.45+.155*(i+1)
        for j in range(2):
            main.box((xc,y-.019*j,z+.0138),(3.431,.008,.0038),silt)
        for sign in (-1,1):
            hardware.box((xc+sign*1.687,y-.059,z-.034),(.052,.225,.212),pale)
    # Small regular lift lines with irregular runoff below the canopy coping.
    for i in range(68):
        x = rng.uniform(-171.834,-168.339)
        height = .046+.404*rng.random()**3
        weather.box((x,-602.846,96.432-height/2),(rng.uniform(.004,.027),.016,height),silt)
    for k in range(5):
        weather.box((-170.079,-602.849,95.656+.167*k),(3.641,.011,.008),silt)
    for i in range(7):
        x = -171.647+.524*i
        for h in (95.691,96.274):
            weather.stem((x,-602.868,h),(x,-602.834,h),.023,.022,silt,12)
    for j in range(33):
        y = -600.292-.293*j
        z = ground(-171.72,y)
        weather.box((-171.717,y,z+.144),(.049,.282,.504),silt)
    asset(main,'Forward bronze stiles and tread grooves')
    asset(weather,'Forward canopy lift lines and runoff')

    # Match the same survey edge and entry datum as Mall_Student. The
    # landing is a small extension beside the existing east return flight.
    survey, = [o for o in scene.objects if o.name.startswith('BLD_ESC_')]
    assert survey['uid'] == 'VBL10073'
    local = world.inverted() @ survey.matrix_world
    edge = local @ survey.data.vertices[16].co - local @ survey.data.vertices[2].co
    R = Matrix.Rotation(atan2(edge.y,edge.x),3,'Z')
    entrance = Vector((9.874519,-672.443769,0.))
    def pos(x,y,z):
        return entrance + R @ Vector((x,y,z))

    def block(form,x,y,z,a,b,c,mat):
        form.box(pos(x,y,z),(a,b,c),mat,R)

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new('Entries | '+name,None)
        col.objects.link(ob)
        ob.location = pos(x,y,z)
        ob.rotation_euler = R.to_euler()
        ob.parent = frame
        ob.empty_display_size = .035
        ob['collider'] = 'box'
        ob['size_m'] = [w,d,h]

    def rod(a,b,r,m=steel):
        hardware.stem(pos(*a),pos(*b),r,r,m,10)

    landing,screen,mesh,service = Form(),Form(),Form(),Form()
    deck = 97.891
    block(landing,8.8645,.113,deck-.134,1.329,2.014,.268,court)
    asset(landing,'ESC upper landing return',solid=True)
    # Reachable from the low, red stair core. Continue the existing 2019
    # photo guard around the turn and close the missing collision at the edge.
    block(screen,8.861,-.881,deck+.566,1.304,.047,1.014,chalk)
    block(screen,8.861,-.881,deck+1.085,1.349,.064,.064,steel)
    block(screen,10.636,1.033,deck+.536,.794,.058,1.044,chalk)
    block(screen,10.636,1.033,deck+1.085,.813,.064,.064,steel)
    block(screen,10.232,1.848,deck+.514,.061,1.632,.999,gray)
    block(screen,10.232,1.848,deck+1.061,.068,1.632,.058,steel)
    solid('ESC inner guard',8.862,-.88,deck+.536,1.329,.059,1.099)
    solid('ESC turn guard',10.648,1.033,deck+.536,.821,.073,1.099)
    solid('ESC east parapet',10.232,16.932,deck+.48,.083,31.794,1.187)
    block(screen,7.424,33.46,deck+.512,5.668,.055,.993,gray)
    block(screen,7.424,33.46,deck+1.055,5.677,.074,.071,steel)
    solid('ESC north parapet',7.424,33.46,deck+.497,5.697,.071,1.187)
    rod((9.488,-2.454,deck+1.086),(11.042,-2.454,deck+1.086),.025)
    rod((11.042,-2.454,deck+1.086),(11.042,1.033,deck+1.086),.025)
    solid('ESC outer landing rail',11.038,-.71,deck+.532,.055,3.49,1.11)
    solid('ESC south landing rail',10.274,-2.456,deck+.532,1.544,.064,1.11)
    for i in range(12):
        y = -2.384+.289*i
        block(mesh,11.026,y,deck+.53,.011,.007,1.021,steel)
    for i in range(26):
        x = 9.573+.055*i
        block(mesh,x,-2.459,deck+.53,.011,.007,1.021,steel)
    for x,y in ((8.247,-.883),(9.493,-.883),(10.244,1.033),(11.028,1.033),
                (11.03,-2.451),(9.546,-2.451)):
        block(screen,x,y,deck+.536,.047,.044,1.116,steel)
        block(screen,x,y,deck+.017,.138,.126,.027,zinc)
        for sign in (-1,1):
            rod((x+sign*.046,y,deck+.03),(x+sign*.046,y,deck+.045),.009)
    # The old infill has a functional rail at its top. Add the continuation,
    # brackets and perimeter trim visible in Urban Arts MKPhoto-3053.
    rod((2.524,-.884,95.13),(2.946,-.884,95.13),.026)
    for i in range(6):
        x = 2.954+6.578*i/5
        z = 95.042+.164*(x-2.954)/.286
        block(screen,x,-.828,z,.078,.025,.099,zinc)
        rod((x,-.851,z),(x,-.928,z+.061),.013)
        block(screen,x,-2.462,z-.351,.029,.038,1.038,steel)
    # Vents and flush utility facing on the lower service wall.
    block(service,6.896,.932,95.274,.932,.066,2.219,gray)
    block(service,6.896,.892,94.231,.931,.026,.158,zinc)
    block(service,6.576,.852,95.183,.044,.141,.187,steel)
    block(service,6.583,.843,95.211,.182,.04,.03,steel)
    block(service,6.101,.189,96.335,.034,.856,.493,shadow)
    for j in range(8):
        block(service,6.131,.189,96.123+.058*j,.067,.834,.026,zinc)
    for y in (7.31,11.926,18.437):
        block(service,10.454,y,96.813,.103,1.067,.61,shadow)
        for j in range(8):
            block(service,10.537,y,96.571+.067*j,.138,1.047,.035,zinc)
        block(service,10.486,y+.823,95.614,.059,.194,.289,charcoal)
        block(service,10.519,y+.823,95.64,.021,.135,.039,chalk)
    for x in (3.421,3.693):
        block(service,x,-.878,94.419,.108,.073,.16,zinc)
        block(service,x,-.923,94.448,.064,.019,.041,opal)
    # Narrow strip between the last court course and the recessed glazing.
    for j in range(14):
        left = -10.885+1.005*j
        pts = [pos(x,y,ground(*pos(x,y,0).xy)+.018) for x,y in
               ((left+.005,-.095),(left+1.,-.095),(left+1.,.167),(left+.005,.167))]
        service.add(pts,[(0,1,2),(0,2,3)],court)
    # Cast-in anti-slip joints under the open eave and a short catch drain.
    for j in range(38):
        y = 1.62+.8*j
        block(service,7.424,y,97.88,5.494,.009,.018,zinc)
    block(service,9.899,16.93,97.885,.108,30.736,.018,shadow)
    for j in range(242):
        block(service,9.899,1.641+.127*j,97.897,.108,.016,.009,zinc)
    asset(screen,'ESC upper guard and fixing plates')
    asset(mesh,'ESC landing wire mesh')
    asset(service,'ESC service wall and terrace drainage')
    asset(hardware,'Rail brackets and shoulder details')
    _edc_edges(ground,asset,steel,zinc,shadow,court)
    camera(col,VIEWS[0],(-170.87,-603.102,ground(-170.87,-603.102)+1.64),
           (xc,yfront+.041,94.042),20.83).parent = frame
    x,y = 23.319,-681.311
    camera(col,VIEWS[1],(x,y,ground(x,y)+1.64),pos(11.031,-2.452,98.627),18.853).parent = frame
    return dict(cameras=list(VIEWS),buildings=['VBL10044','VBL10073','VBL10064'],paving=stats,
                colliders=sum('collider' in o for o in col.objects),landing_m=deck)
