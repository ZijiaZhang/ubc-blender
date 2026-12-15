"""Brimacombe, 2355 East Mall. One GIS parent, two very different buildings.

Retire BLD_BRIM_ and BRIM | Campus envelope on assembly. The overhead
walkway also reaches the outside wall of CEME on Engineering Lane.
See Documentation/Research/EastEngineering_Brimacombe.md.
"""
from math import atan2, ceil, cos, hypot, pi, sin
from random import Random

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_North import _mesh
from EastEngineering_Design import Face
import Garden_Materials as gm


UID = 'VBL10066'
MODULE = 'BrimacombeMall'
VIEWS = ('BrimacombeFront','BrimacombeWest','EngineeringBridge')
SCAN = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'BRIM | Sandblasted': (SCAN,[1.402,1.39,1.366]),
    'BRIM | White slip': (SCAN,[2.325,2.387,2.631]),
    'BRIM | Portland grey': (SCAN,[1.176,1.219,1.321]),
    'BRIM | Darkened concrete': (SCAN,[.814,.81,.75]),
    'BRIM | Concrete paver': (SCAN,[1.193,1.254,1.285]),
}
# UBCV building exterior ring in Garden metres, counterclockwise from
# the point where the main entrance chamfer meets the long east facade.
P = [(110.8040,-715.7276),(108.9712,-704.6754),(99.0758,-704.6906),
     (99.0768,-708.6246),(92.1399,-708.6249),(92.1368,-704.8411),
     (55.1677,-704.8500),(55.1661,-706.6416),(51.9208,-706.6413),
     (51.9192,-705.0284),(41.1166,-705.2102),(38.7731,-705.5226),
     (36.2324,-706.0823),(31.8819,-707.9041),(31.5962,-711.0924),
     (32.7137,-711.0738),(32.7149,-713.7499),(31.2640,-713.7522),
     (31.3051,-758.5234),(39.8879,-758.5827),(39.8403,-765.4990),
     (52.4866,-765.5395),(52.5120,-752.3918),(62.0023,-752.4332),
     (62.0875,-732.9324),(92.1186,-733.0816),(92.1193,-729.2187),
     (93.6860,-729.2137),(93.6829,-747.5293),(90.3608,-747.5219),
     (90.3310,-762.6273),(99.3599,-762.6197),(110.8297,-757.9853)]


def _edge(i):
    a,b = P[i],P[(i+1)%len(P)]
    return Face(*a,atan2(b[1]-a[1],b[0]-a[0])),hypot(b[0]-a[0],b[1]-a[1])


def _volume(form,ring,z0,z1,mat):
    pts = [Vector((x,y,0)) for x,y in ring]
    n = len(pts)
    assert sum(p.x*q.y-q.x*p.y for p,q in zip(pts,pts[1:]+pts[:1]))>0
    cap = tessellate_polygon([pts])
    assert len(cap)==n-2
    faces = [tuple(reversed(t)) for t in cap]+[tuple(j+n for j in t) for t in cap]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    form.add([(x,y,z) for z in (z0,z1) for x,y in ring],faces,mat)


def _lettering(col,form,face,label,u,d,z,width,mat):
    font = bpy.data.curves.new('Quantum Matter entrance','FONT')
    font.body = label
    font.align_x = font.align_y = 'CENTER'
    font.resolution_u = 3
    font.extrude = .016
    tmp = bpy.data.objects.new('Letterforms',font)
    col.objects.link(tmp)
    try:
        mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    finally:
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(font)
    factor = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
    mesh.calc_loop_triangles()
    pts = [face.point(u+v.co.x*factor,d+v.co.z*factor,z+v.co.y*factor) for v in mesh.vertices]
    form.add(pts,[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-9],mat)
    bpy.data.meshes.remove(mesh)


def build(scene):
    assert scene.unit_settings.scale_length==1.
    assert (scene['Easting'],scene['Northing'])==(481536,5457152)
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    block, = [o for o in scene.objects if o.name.startswith('BLD_BRIM_')]
    assert block['uid']==UID
    local = world.inverted() @ block.matrix_world
    survey = [local @ v.co for v in block.data.vertices]
    residual = max(min((v.xy-Vector(p)).length for v in survey) for p in P)
    roof = max(v.z for v in survey)
    assert len(survey)==2*len(P) and residual<.002 and abs(roof-121.8317)<.002
    col = group(scene,'Engineering | AMPEL and Quantum Matter',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'VSBL10083, VSBL10093, DP14001, PUBLIC, F06, HRDEM 1 m'
    rng = Random(10066)
    tin = Grade(scene)
    stats = dict(uid=UID,roof_m=round(roof,4),footprint_error_m=round(residual,6),
                 cameras=list(VIEWS),doors={},punched_bays=0,cast_bays=0,headers=0)
    def ground(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def mesh(label,form,solid=False):
        ob = gm.asset(col,'BRIM | '+label,form,0.,np.mean(form.v,axis=0))
        ob.parent = frame
        if solid:
            ob['collider'] = 'mesh'
        return ob

    def box(label,centre,size,R=None):
        ob = bpy.data.objects.new('BRIM | '+label,None)
        col.objects.link(ob)
        ob.location = centre
        if R is not None:
            ob.rotation_euler = R.to_euler()
        ob.empty_display_size = .044
        ob['collider'] = 'box'
        ob['size_m'] = size
        ob.parent = frame

    def use(name,scale=1.):
        key = 'brim_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = scale
        return key

    def paint(tag,rgb,rough=.44,metal=.31):
        key = 'brim_'+tag
        gm.basic(key,rgb,rough,metal,'BRIM | '+tag)
        return key

    for tag,(_,tint) in SCANS.items():
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = tag
        mul = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and
                   n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mul.inputs[2].default_value = (*tint,1.)
    cast,white,mortar,wash,paving = [use(tag,3.414 if 'Sand' in tag else 2.56) for tag in SCANS]
    panes = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    black = use('Street | Black gasket')
    slate = use('Garden | Slate')
    alum = use('Garden | Aluminium')
    zinc = use('Learners | zinc')
    light = use('Barber | Opal')
    pearl = use('IBLC | Porcelain')
    metal = paint('Pewter',(.321,.346,.355),.397,.621)
    dark = paint('Graphite zinc',(.026,.036,.044),.375,.535)
    aqua = paint('Green frit',(.227,.338,.323),.287,.342)
    iron = paint('Iron oxidation',(.183,.059,.025),.753,.152)
    trim = paint('Light grey enamel',(.589,.612,.603),.353,.264)
    warm = paint('Amber',(.88,.626,.225),.315,.021)
    signal = paint('Reflective yellow',(.81,.767,.016),.377,.264)
    leaves = paint('Boxwood',(.051,.096,.026),.844,.0)
    leaflight = paint('New growth',(.118,.179,.047),.817,.0)
    mass,walls,trimwork,joinery,glazing,doors,signs,brick = (Form() for _ in range(8))
    cornice,roofing,gear,land,street,plants,portal,clear = (Form() for _ in range(8))
    def bar(form,p,q,r,m,sides=8):
        form.stem(p,q,r,r,m,sides)

    def glass(face,u,d,z,w,h,material,unshaded=False):
        # Front face only, with measured relief to the jamb. Preserve a
        # single quad per pane for Window_Parallax's non-overlapping UVs.
        pane = clear if unshaded else glazing
        pane.add([face.point(u+a*w/2,d,z+b*h/2) for a,b in
                  ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],material)

    def door(idx,face,u,d,w=1.037,h=2.314,finish=None):
        p = face.point(u,d,0.)
        z = ground(*p.xy)+.025
        stats['doors'][str(idx)] = [round(v,4) for v in (*p.xy,z)]
        face.put(doors,u,d-.026,z+h/2,w,.09,h,finish or dark)
        if not finish:
            glass(face,u,d+.041,z+h*.526,w-.163,h-.316,panes[0],True)
        for sign in (-1,1):
            face.put(joinery,u+sign*(w-.08)/2,d+.031,z+h/2,.081,.113,h+.031,alum)
            face.put(joinery,u,d+.039,z+h/2+sign*(h-.103)/2,w,.122,.104,metal)
        face.put(joinery,u,d+.039,z+.141,w-.12,.083,.111,alum)
        v = u+w*.312
        for dz in (.95,1.284):
            bar(joinery,face.point(v,d+.041,z+dz),face.point(v,d+.177,z+dz),.017,zinc)
        bar(joinery,face.point(v,d+.181,z+.863),face.point(v,d+.181,z+1.377),.021,alum,12)
        for i in range(3):
            face.put(joinery,u-w*.491,d+.072,z+.276+.808*i,.041,.069,.102,zinc)
        face.put(joinery,u+w*.66,d+.051,z+1.209,.111,.103,.236,dark)
        face.put(joinery,u+w*.66,d+.108,z+1.266,.069,.015,.016,pearl)
        return z

    def openings(length,cuts,z):
        gaps = sorted((a,b) for a,b,c,d in cuts if c<=z<d)
        start = 0.
        for a,b in gaps:
            assert a>=start-.0001 and b<=length+.0001, (length,a,b,start)
            if a>start+.0001:
                yield start,a
            start = b
        if start<length-.0001:
            yield start,length

    def aperture(u,z,w=3.412,h=2.631):
        return u-.5*w,u+.5*w,z,z+h

    def facade(face,length,z0,z1,cuts,style):
        # Cut out the wall in bands, exposing actual head, jamb and sill
        # surfaces. The backing extrusion stays behind all glass.
        levels = sorted({z0,z1}|{h for a,b,c,d in cuts for h in (c,d)})
        assert levels[0]==z0 and levels[-1]==z1
        for lo,hi in zip(levels,levels[1:]):
            for a,b in openings(length,cuts,(lo+hi)/2):
                face.put(walls,(a+b)*.5,-.153,(lo+hi)*.5,b-a,.306,hi-lo,style)
        for a,b,c,d in cuts:
            stats['punched_bays'] += 1
            u,z,w,h = (a+b)/2,(c+d)/2,b-a,d-c
            n = 2 if w>2.45 else 1
            for k in range(n):
                glass(face,a+(k+.5)*w/n,-.146,z,w/n-.071,h-.104,panes[rng.choice((0,0,1,2,3,4))])
            for k in range(n+1):
                face.put(joinery,a+k*w/n,-.134,z,.093,.131,h+.012,dark)
                face.put(joinery,a+k*w/n-.021,-.064,z,.022,.021,h,metal)
            for t in (c,d):
                face.put(joinery,u,-.086,t,w,.212,.073,dark)
            face.put(joinery,u,-.023,c-.031,w+.058,.259,.029,metal)
            if style==dark:
                for i in range(n):
                    face.put(joinery,a+w*(i+.5)/n,-.116,c+.72,w/n,.096,.04,zinc)
        if style==dark:
            for j in range(ceil(length/.311)):
                t = .123+j*.311
                for lo,hi in zip(levels,levels[1:]):
                    if t<length and any(a<t<b for a,b in openings(length,cuts,(lo+hi)/2)):
                        face.put(trimwork,t,.024,(lo+hi)/2,.029,.061,hi-lo,slate)
            return
        # Bed joints from the visible courses, plus sparse black headers.
        # The projecting headers at the entrance cast individual shadows.
        corner = abs(face.origin.y-P[0][1])<.001
        for i,z in enumerate(np.arange(z0+.051,z1,.091)):
            for a,b in openings(length,cuts,z):
                pts = [face.point(u,.0017,zz) for u,zz in
                       ((a,z),(b,z),(b,z+.0057),(a,z+.0057))]
                brick.add(pts,[(0,1,2,3)],mortar)
                if corner and i%2==0:
                    u0 = .143+.161*((i//2)%2)
                    for k in range(ceil((a-u0+.142)/.332),ceil((b-u0-.14)/.332)):
                        u = u0+k*.332
                        # Omit the hidden rear face of each protruding brick.
                        pts = [face.point(u+x,q,z+h) for q in (-.004,.059) for x,h in
                               ((-.127,0.),(.127,0.),(.127,.077),(-.127,.077))]
                        brick.add(pts,[(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2)],white)
                        stats['headers'] += 1
                elif not corner and i%9==0:
                    for k in range(ceil((a-.107)/1.271),ceil((b-.402)/1.271)):
                        u = .253+k*1.271
                        colour = slate if (k+(i//9))%2 else mortar
                        pts = [face.point(x,.004,h) for x,h in
                               ((u-.139,z),(u+.139,z),(u+.139,z+.074),(u-.139,z+.074))]
                        brick.add(pts,[(0,1,2,3)],colour)
                        stats['headers'] += 1
        face.put(cornice,length/2,.017,z1-.067,length+.108,.191,.153,dark)

    # Quantum Matter Institute. Built photos take precedence over the
    # applicant's original ground floor glazing and entry canopy pattern.
    entry,length = _edge(0)
    east,E = _edge(32)
    north,N = _edge(1)
    def ep(u,d):
        return tuple(entry.point(u,d,0.).xy)
    # Offset the chamfer backing a further half metre beneath the overhang.
    qmi = [(99.321,-704.972),(99.32,-708.625),(94.619,-708.625),
           (94.801,-729.184),(93.959,-729.211),(93.96,-747.806),
           (90.622,-747.796),(90.601,-762.354),(99.31,-762.349),(110.568,-757.81)]
    _volume(mass,[ep(0,-.807),ep(length,-.807)]+qmi,93.405,99.19,dark)
    _volume(mass,[ep(0,-.273),ep(length,-.273)]+qmi,99.19,114.622,white)
    pitch = 4.031
    sills = [96.811+j*pitch for j in range(4)]
    facade(east,E,94.839,114.696,
           [aperture(5.53+i*6.408,z) for i in range(6) for z in sills],white)
    facade(entry,length,99.186,114.696,[aperture(1.901,z+.031,3.617,1.754) for z in sills[1:]],white)
    facade(north,N,99.185,114.696,
           [aperture(u,z,w,2.514 if j==2 else 2.069)
            for j,z in enumerate(sills[1:]) for u,w in ((2.678,3.351),(7.727,2.193))],white)
    north.put(walls,N*.5,-.127,96.694,N,.27,5.04,dark)
    for k in range(8):
        glass(north,(k+.5)*N/8,.031,97.382,N/8-.029,3.568,panes[k%3],True)
        north.put(joinery,k*N/8,.054,97.382,.043,.071,3.587,metal)
    for i in (2,28,30,31):
        f,L = _edge(i)
        if i==31:
            cuts = [aperture(2.18,105.46,1.26,3.36),aperture(6.03,103.151,1.664,2.539),
                    aperture(8.042,95.645,5.72,7.27),aperture(10.1,105.464,1.512,3.419)]
        elif i==30:
            cuts = [aperture(6.702,108.514,1.434,3.406)]
        else:cuts = []
        facade(f,L,93.918,114.68,cuts,white if i!=28 else dark)
    w,L = _edge(29)
    facade(w,L,94.13,117.302,[aperture(10.061,z,2.471 if k else 3.531,2.653 if k else 3.718)
                              for k,z in enumerate(sills)],white)
    w,L = _edge(27)
    facade(w,L,94.231,112.143,[aperture(u,z,1.31,1.78) for z in sills
                               for u in (1.39,4.181,7.667,10.172,13.354,16.176)],dark)
    # High sloping penthouse with standing seams, braced steel screen,
    # service risers and grouped exhausts seen from the interior court.
    r = Matrix.Rotation(.183,3,'Y')
    roofing.box((100.61,-734.74,115.883),(11.711,49.746,.247),trim,r)
    roofing.box((100.61,-734.74,114.253),(11.476,49.606,2.965),metal,r)
    roofing.box((96.696,-751.714,115.129),(12.554,21.484,3.127),white,r)
    for i in range(78):
        u = -758.941+i*.631
        roofing.box((100.651,u,116.042),(11.445,.047,.082),alum,r)
    for i in range(13):
        y = -757.1+i*3.917
        gear.box((94.258,y,115.47),(.111,.091,3.674),zinc)
        if i<12:
            bar(gear,(94.258,y,113.727),(94.258,y+3.917,117.234),.039,zinc)
    gear.box((94.251,-733.611,117.273),(.128,47.068,.117),metal)
    for i in (0,2,4,5,7):
        for j in range(4):
            x,y = 99.138+j*.835,-752.91+i*5.276
            bar(gear,(x,y,115.269),(x,y,118.423),.264,trim,12)
            bar(gear,(x,y,118.307),(x,y,118.453),.304,alum,12)
            bar(gear,(x,y,118.453),(x,y,118.456),.235,black,12)
    door(220,_edge(31)[0],7.411,-.044,1.093)
    # Glazed recess set out from entrance 371. Each jamb is returned to
    # the brick plane. The white lettering is Blender geometry in the pack.
    aim = Vector((109.2181,-709.7651,0.))
    local_aim = entry.R.transposed() @ (aim-entry.origin)
    u,d = local_aim.x,-local_aim.y
    stats['recess_m'] = round(-d,4)
    cut = [0.,(u-.593)/3,2*(u-.593)/3,u-.593,u+.593,
           u+.593+(length-u-.593)/3,u+.593+2*(length-u-.593)/3,length]
    for i,(a,b) in enumerate(zip(cut,cut[1:])):
        low = 97.945 if i==3 else 95.391
        glass(entry,(a+b)*.5,d,(low+99.186)*.5,b-a-.022,99.186-low,panes[0 if i<3 else 2],True)
        entry.put(joinery,a,d+.016,97.235,.041,.074,3.901,metal)
        if i!=3:
            entry.put(walls,(a+b)*.5,d-.115,96.663,b-a,.194,5.063,dark)
    for endpoint in (0.,length):
        entry.put(walls,endpoint,d*.5,97.109,.153,-d+.056,4.199,dark)
    z = door(371,entry,u,d,1.179)
    _lettering(col,signs,entry,'2355',u-3.389,d+.045,z+2.561,.495,pearl)
    _lettering(col,signs,entry,'East Mall',u-2.809,d+.045,z+2.561,.509,pearl)
    _lettering(col,signs,entry,'THE BRIMACOMBE BUILDING',u-3.131,d+.045,z+2.298,2.435,pearl)
    entry.put(portal,length*.5,.982,99.097,length+.059,3.334,.328,dark)
    for i in range(19):
        entry.put(trimwork,length*.5,-.527+i*.172,98.926,length+.029,.165,.031,slate)
    for i in range(6):
        p = entry.point(.942+i*1.858,.465,98.932)
        bar(trimwork,p,p-Vector((0.,0.,.038)),.058,light,12)
    for side in (-1,1):
        entry.put(trimwork,length*.5+side*length*.498,.98,99.154,.034,3.358,.434,black)
    entry.put(trimwork,length*.5,2.645,99.164,length+.119,.064,.428,black)

    # AMPEL's four-storey north elevation has a curved clerestory roof.
    _volume(mass,P[5:7]+[(55.17,-729.483),(59.31,-732.927)]+P[25:28]+
            [(94.802,-729.184),(94.618,-708.625),P[4]],93.948,113.302,cast)
    _volume(mass,P[7:18]+[(31.267,-716.941),(41.99,-716.941),
                          (41.99,-719.245),(55.166,-719.245)],93.561,113.284,cast)
    _volume(mass,[(31.266,-716.935)]+P[18:20]+[(39.84,-752.36)]+P[22:25]+
            [(55.179,-732.924),(55.179,-716.935)],93.618,100.936,cast)
    _volume(mass,[(39.851,-716.947),P[20],P[21],(52.513,-716.947)],93.535,107.066,cast)
    def shell(x0,x1,y0,y1,eave,rise):
        # Extrude a rolling steel section across two perpendicular wings.
        # The low chord is sealed by a separate set-back plant volume.
        for j in range(24):
            p,q = j/24,(j+1)/24
            a,b = y0+p*(y1-y0),y0+q*(y1-y0)
            h,k = eave+rise*sin(pi*p),eave+rise*sin(pi*q)
            angle = Matrix.Rotation(atan2(k-h,b-a),3,'X')
            point = ((x0+x1)/2,(a+b)/2,(h+k)/2)
            roofing.box(point,(x1-x0,hypot(b-a,k-h)+.006,.127),metal,angle)
            for side in (x0,x1):
                trimwork.box((side,point[1],point[2]),(.127,hypot(b-a,k-h)+.013,.239),trim,angle)
            roofing.box(((x0+x1)/2,a,h+.071),(x1-x0,.051,.063),alum)
            for x in (x0+.281,x1-.281):
                pts = [(x,a,eave-.218),(x,b,eave-.218),(x,b,k),(x,a,h)]
                roofing.add(pts,[(0,1,2,3) if x>x0+1 else (0,3,2,1)],zinc)
    shell(54.966,94.421,-733.433,-704.119,114.679,4.49)
    shell(31.663,55.827,-716.743,-705.733,113.686,2.298)
    for x,y,z,dx,dy,dz in ((74.697,-718.908,113.816,38.854,27.593,1.86),
                          (43.564,-711.692,113.275,22.273,9.619,.919),
                          (46.204,-742.105,107.429,10.163,45.50,.923)):
        roofing.box((x,y,z),(dx,dy,dz),zinc)
    for j in range(22):
        x0 = 39.548+j*.605
        x1 = x0+.605
        z0 = 107.215+1.211*sin(pi*j/22)
        z1 = 107.215+1.211*sin(pi*(j+1)/22)
        angle = Matrix.Rotation(atan2(z0-z1,.605),3,'Y')
        roofing.box(((x0+x1)/2,-742.213,(z0+z1)/2),(hypot(.605,z1-z0)+.008,47.137,.18),metal,angle)
        roofing.box((x0,-742.213,z0+.101),(.044,47.137,.04),alum)
    for x in (62.05,85.37):
        for i in range(4):
            gear.box((x+(i%2)*.841,-716.177-(i//2)*.892,(118.412+roof)/2),(.697,.731,roof-118.412),trim)
    # The west service stacks are paired in galvanized braced frames.
    for y in (-728.478,-735.535):
        gear.box((45.674,y,109.492),(4.492,3.921,3.106),metal)
        for sign in (-1,1):
            for x in (43.242,48.17):
                bar(gear,(x,y+2.231*sign,106.861),(x,y+2.231*sign,113.451),.084,alum)
                bar(gear,(x,y+2.231*sign,107.445),(x,y-2.231*sign,113.356),.061,zinc)
                bar(gear,(x,y+2.231*sign,113.376),(x,y-2.231*sign,113.376),.081,alum)
            bar(gear,(43.242,y+2.231*sign,113.376),(48.17,y+2.231*sign,113.376),.081,alum)
        for i in range(6):
            x = 44.302+1.257*(i%3)
            yy = y+(i//3-.5)*1.607
            bar(gear,(x,yy,110.042),(x,yy,113.401),.486,pearl,14)
            bar(gear,(x,yy,113.316),(x,yy,113.472),.508,metal,14)

    def pour(face,u,z,width,height):
        # Form-liner courses, ties, joint staining and late patch pours.
        for i in range(ceil(height/1.228)):
            a = z+i*1.228
            face.put(trimwork,u,.012,a,width,.029,.016,wash)
            if a+.546<z+height:
                for sign in (-1,1):
                    v = u+sign*.241
                    bar(trimwork,face.point(v,.003,a+.533),face.point(v,.019,a+.533),.024,wash)
                    if rng.random()<.27:
                        face.put(trimwork,v,.012,a+.434,.011,.009,.131,wash)
    def sconce(face,u,d,z):
        face.put(trimwork,u,d,z,.184,.087,.362,zinc)
        for i in range(7):
            dz = (i-3)*.048
            r = .145-.0089*(i-3)**2
            bar(trimwork,face.point(u,d+.065,z+dz-.023),face.point(u,d+.065,z+dz+.023),
                r,metal if i in (0,3,6) else warm,10)
    def old_bay(face,u,w,z,canopy=False,west=False):
        stats['cast_bays'] += 1
        a = u-w/2
        # Wide panes alternating with narrow operable lights. AMPEL's
        # west band has one narrow light immediately south of the centre.
        sizes = (0.,.238,.496,.653,1.) if west else (0.,.326,.499,.824,1.)
        for k,(left,right) in enumerate(zip(sizes,sizes[1:])):
            lo,hi = a+w*left,a+w*right
            v = (lo+hi)*.5
            width = hi-lo
            face.put(joinery,v,.079,z+.422,width-.017,.105,.793,aqua)
            face.put(joinery,v,.075,z+3.511,width-.022,.101,.671,aqua)
            glass(face,v,.097,z+2.007,width-.022,2.278,panes[rng.choice((0,1,1,3,4))])
            split = k==2 if west else k in (1,3)
            if split:
                face.put(joinery,v,.166,z+1.521,width,.099,.057,zinc)
                for end in (-1,1):
                    face.put(joinery,v+end*(width-.071)*.5,.184,z+1.194,.043,.078,.692,metal)
                face.put(joinery,v,.199,z+.879,width,.089,.049,metal)
        for fraction in sizes:
            face.put(joinery,a+w*fraction,.161,z+1.937,.063,.11,3.867,alum)
        for dz in (.043,.833,3.154,3.866):
            face.put(joinery,u,.142,z+dz,w,.148,.063,trim)
        face.put(joinery,u,.109,z+3.959,w,.234,.166,metal)
        if canopy:
            face.put(trimwork,u,.911,z+3.725,w+.18,2.041,.127,metal)
            face.put(trimwork,u,1.927,z+3.769,w+.196,.099,.139,trim)
            for sign in (-1,1):
                v = u+sign*(w-.086)*.5
                for dz in (3.646,3.783):
                    face.put(trimwork,v,1.131,z+dz,.125,2.214,.038,alum)
                face.put(trimwork,v,1.131,z+3.711,.039,2.216,.124,zinc)
                bar(trimwork,face.point(v,2.023,z+3.833),face.point(v,.145,z+5.809),.025,zinc)
                face.put(trimwork,v,1.921,z+3.711,.04,.176,.132,iron)
            for j in range(ceil(w/.161)):
                face.put(trimwork,a+j*.161,.967,z+3.641,.048,1.892,.053,zinc)
    # Four stacked bands, pale square columns and hanging sunshades.
    for edge,number in ((5,6),(9,2),(24,5)):
        f,L = _edge(edge)
        n = L/number
        for i in range(number+1):
            v = max(.346,min(L-.346,i*n))
            f.put(walls,v,.118,104.103,.68,.444,18.911,cast)
            sconce(f,v,.352,98.009)
            for j in range(4):
                f.put(trimwork,v,.351,96.663+4.033*j,.694,.024,.016,wash)
            if i==number:continue
            for j in range(4):
                z = 95.449+j*4.033
                old_bay(f,n*(i+.5),n-(1.262 if i in (0,number-1) else .792),z,j==0)
                if edge==24 and j:
                    f.put(trimwork,n*(i+.5),.743,z+3.633,n-.22,1.46,.097,metal)
        f.put(walls,L*.5,.048,112.497,L,.134,1.817,cast)
        f.put(cornice,L*.5,.417,113.411,L+.181,.974,.158,alum)
    for edge in (10,11,12,13):
        f,L = _edge(edge)
        for i in range(4):
            old_bay(f,L/2,L-.36,95.436+4.033*i)
        f.put(cornice,L/2,.267,113.297,L+.101,.728,.139,zinc)
    for idx,x in ((1135,71.5341),(1136,65.579),(1137,62.85)):
        door(idx,_edge(24)[0],x-62.0875,.217,1.064,finish=metal)
    door(1138,_edge(23)[0],7.935,.041,finish=metal)
    door(1139,_edge(23)[0],1.611,.041,finish=alum)
    door(1140,_edge(22)[0],.618,.062,finish=trim)
    # West low wing beside the narrow Engineering Road walkway. Its
    # clerestory and exhaust stations are separate, much farther back.
    west,L = _edge(17)
    for i in range(7):
        u = 3.374+i*6.411
        west.put(walls,u,.045,97.83,.948,.078,6.325,cast)
        inset = Face(*west.point(u,.087,0.).xy,atan2(P[18][1]-P[17][1],P[18][0]-P[17][0]))
        pour(inset,0.,94.796,.945,6.053)
        sconce(west,u,.096,97.926)
        if i<6:
            old_bay(west,u+3.206,5.411,95.317,west=True)
    old_bay(west,43.503,2.317,95.317,west=True)
    for u in (1.347,2.416):
        west.put(trimwork,u,.087,98.268,.023,.053,4.835,wash)
    for z,H,mat in ((99.918,1.187,trim),(100.541,.161,slate),(100.852,.417,alum)):
        west.put(cornice,L/2,.201,z,L,.458,H,mat)
    for j in range(15):
        west.put(trimwork,1.461+2.963*j,.438,99.925,.017,.04,1.164,zinc)
    door(1141,west,36.499,.205,finish=trim)
    door(1142,west,10.8,.201,finish=trim)
    door(1143,west,2.934,.048,finish=metal)
    for i in range(9):
        f = Face(39.846,-719.473,-pi/2)
        old_bay(f,2.532+i*5.007,4.43,101.428)
        f.put(trimwork,i*5.007+2.532,.641,105.312,4.681,1.306,.093,zinc)
    # Active industrial guard on the roof, then the lower terrace rail.
    for z,d in ((101.011,-.18),(94.769,1.368)):
        for k in range(29):
            u = 3.829+k*1.433
            low = ground(*west.point(u,d,0.).xy) if z<95 else z
            west.put(trimwork,u,d,low+.493,.046,.051,1.096,metal)
            if k==28:continue
            high = ground(*west.point(u+1.433,d,0.).xy) if z<95 else z
            for j in range(6):
                h = .124+j*.182
                bar(trimwork,west.point(u,d,low+h),west.point(u+1.433,d,high+h),
                    .025 if j==5 else .009,zinc,6)
    box('Engineering Road rail',west.point(23.891,1.368,95.19),[40.193,.056,1.267],west.R)
    # Engineering Lane skybridge. Both supports sit off the driving lane.
    # A short return turns into CEME a little west of the span centre.
    portal.box((53.511,-697.316,101.842),(3.194,18.748,3.313),slate)
    portal.box((52.368,-686.558,101.86),(5.523,3.217,3.358),metal)
    for y in (-701.258,-693.736):
        for x in (52.213,54.787):
            portal.box((x,y,97.69),(.416,.595,5.416),cast)
            portal.box((x,y,100.068),(.596,.822,.386),cast)
            bar(trimwork,(x+.282,y,94.685),(x+.282,y,100.433),.052,iron,10)
    for x,y,angle,w,n in ((55.108,-706.624,pi/2,21.669,16),
                          (51.915,-688.079,-pi/2,18.518,14),
                          (55.112,-684.938,pi,5.529,4),
                          (49.609,-688.169,0.,2.311,2)):
        f = Face(x,y,angle)
        for i in range(n):
            length = w/n
            u = (i+.5)*length
            glass(f,u,.079,102.012,length-.045,2.491,panes[(i//2)%5],True)
            f.put(joinery,u-length*.5,.128,102.013,.069,.104,2.642,alum)
            if i%3==1:
                f.put(joinery,u+.134,.139,102.013,.043,.112,2.588,metal)
        for z,h,mat in ((100.338,.794,trim),(100.739,.074,zinc),(103.429,.364,alum)):
            f.put(joinery,w/2,.131,z,w+.257,.324,h,mat)
    for i in range(124):
        trimwork.box((53.519,-706.446+i*.15,100.132),(3.135,.073,.133),metal)
    for i in range(26):
        trimwork.box((49.709+i*.199,-686.549,100.126),(.097,3.263,.139),zinc)

    # TIN-hugging unit paving at the apron, and narrow concrete flags on
    # the surveyed north and west paths. Retain the walkable terrain layer.
    def path(x0,x1,y0,y1,n,m):
        for i in range(n):
            for j in range(m):
                x = x0+(x1-x0)*i/n+.004
                y = y0+(y1-y0)*j/m+.004
                dx,dy = (x1-x0)/n-.008,(y1-y0)/m-.008
                pts = [(a,b,ground(a,b)+.015) for a in np.linspace(x,x+dx,3)
                       for b in np.linspace(y,y+dy,3)]
                land.add(pts,[(k,k+3,k+4,k+1) for k in (0,1,3,4)],paving if rng.random()<.91 else mortar)
    path(109.17,116.936,-715.739,-704.68,16,23)
    path(110.788,114.342,-757.978,-715.739,3,34)
    path(114.342,116.921,-726.912,-715.739,5,23)
    path(99.078,109.17,-704.68,-701.94,9,2)
    path(55.177,99.078,-704.842,-701.941,36,2)
    path(29.789,31.294,-758.49,-717.09,1,34)
    # Seven U-racks parallel to the frontage on the curb side of the walk.
    for i in range(7):
        x,y = 115.799,-725.791+i*1.233
        z = ground(x,y)
        for sign in (-1,1):
            v = (x+sign*.391,y,z)
            bar(street,v,(v[0],y,z+.503),.027,zinc)
            bar(street,(v[0],y,z-.04),(v[0],y,z+.043),.09,metal,10)
        pts = [(x+.391*cos(t),y,z+.503+.391*sin(t)) for t in np.linspace(0.,pi,11)]
        for a,b in zip(pts,pts[1:]):
            bar(street,a,b,.027,zinc)
        box('Rack',(x,y,z+.428),[.833,.057,.889])
    for y in (-717.288,-712.233):
        x = 116.685
        z = ground(x,y)
        for a,b,mat in ((-.09,.722,metal),(.722,1.149,signal),(1.149,1.173,zinc)):
            bar(street,(x,y,z+a),(x,y,z+b),.149,mat,18)
        box('Apron post',(x,y,z+.564),[.298,.298,1.183])
    x,y = 116.462,-710.275
    z = ground(x,y)
    for a,b,r,mat in ((-.05,.106,.326,metal),(.106,.316,.229,zinc),(.316,1.306,.145,metal),
                      (1.306,5.25,.081,zinc),(5.25,5.339,.184,metal),(5.576,5.621,.347,trim)):
        bar(street,(x,y,z+a),(x,y,z+b),r,mat,16)
    street.stem((x,y,z+5.288),(x,y,z+5.579),.135,.342,light,20)
    street.stem((x,y,z+5.617),(x,y,z+5.779),.347,.158,trim,20)
    box('Lantern',(x,y,z+2.658),[.227,.227,5.386])
    # Light catches on the outer branch tips. Generate a small cluster of
    # independently folded leaves instead of repeating one crown outline.
    foliage,tri,colours = [],[],[]
    shoots = Random(11975)
    def sprigs(x,y,z,r,h):
        c = Vector((x,y,z))
        for _ in range(11):
            a = shoots.random()*2*pi
            axis = Vector((cos(a),sin(a),0.))
            up = Vector((0.,0.,1.))
            cross = Vector((-axis.y,axis.x,.13))
            tint = np.array(shoots.choice(((.045,.079,.012),(.096,.138,.039),(.122,.177,.047))))
            p = c+axis*r*shoots.uniform(.53,1.)+up*h*shoots.uniform(-.31,.64)
            for side in (-1.,1.,0.):
                w = (axis*.039*side+cross*.026)*shoots.uniform(.67,1.12)
                d = (axis*.133-cross*.087*side+up*shoots.uniform(.08,.181))*shoots.uniform(.73,1.12)
                k = len(foliage)
                mid = p+d*.489+up*.033
                foliage.extend((p,mid-w,p+d,mid+w))
                tri.extend(((k,k+1,k+2),(k,k+2,k+3)))
                colours.extend((tint*.366,tint*.821,tint*1.35,tint*.944))
    for y in np.arange(-756.932,-726.941,.51):
        for x in (114.983,116.058):
            p = (x+rng.uniform(-.194,.194),y+rng.uniform(-.184,.184))
            z = ground(*p)
            h = rng.uniform(.531,.926)
            bar(street,(*p,z-.039),(*p,z+h*.651),.032,wash,6)
            plants.crown((*p,z+.61*h),(.353,.342,.371*h),leaves,rng,1)
            plants.crown((*p,z+.794*h),(.262,.219,.243*h),leaflight if rng.random()<.32 else leaves,rng,1)
            sprigs(*p,z+.703*h,.35,h*.334)
    # West planting bed 1840 and the narrow garden against the north walk.
    for i in range(105):
        x = rng.uniform(28.386,29.49)
        y = rng.uniform(-758.74,-717.36)
        z = ground(x,y)
        plants.crown((x,y,z+.19),(.263,.273,.26),leaves if i%5 else leaflight,rng,1)
        sprigs(x,y,z+.24,.26,.219)
    for i in range(117):
        x = rng.uniform(55.148,110.435)
        y = rng.uniform(-701.674,-701.128)
        z = ground(x,y)
        plants.crown((x,y,z+.31),(.377,.33,.443),leaves if i%4 else leaflight,rng,1)
        sprigs(x,y,z+.399,.368,.343)
    tips = _mesh(col,frame,'BRIM leaves',np.asarray(foliage),np.asarray(tri,'i'),
                 'Wells | Summer foliage',{'Patina':np.asarray(colours)})
    tips.name = tips.data.name = 'BRIM | Verge shoots'
    tips['ground_source'] = 'GIS 11974, 11975 and 1840'

    mesh('Split roofline and court volumes',mass,True)
    mesh('QMI window returns and AMPEL piers',walls,True)
    mesh('Engineering Lane span and east canopy',portal,True)
    mesh('Entrance solids',doors,True)
    mesh('Paired lights and curtain glazing',glazing)
    mesh('Door and bridge glazing',clear)
    mesh('Mortar lines and header bond',brick)
    mesh('Silver pressure plates and frames',joinery)
    mesh('Shades connectors and gallery rails',trimwork)
    mesh('Raised address lettering',signs)
    mesh('Parapet edges and sills',cornice)
    mesh('Rolled clerestories and seams',roofing)
    mesh('Mechanical screen and exhaust frames',gear)
    mesh('East Mall and terrace flags',land)
    mesh('Lantern racks and bollards',street)
    mesh('Engineering Lane hedges',plants)
    for label,x,y,target,lens in (
            (VIEWS[0],127.092,-699.051,(109.662,-711.951,101.914),23.406),
            (VIEWS[1],22.88,-714.987,(31.264,-719.254,99.286),21.628),
            (VIEWS[2],63.4516,-697.214,(53.214,-699.537,101.486),19.216)):
        camera(col,label,(x,y,ground(x,y)+1.64),target,lens).parent = frame
    stats['colliders'] = sum('collider' in o for o in col.objects)
    return stats
