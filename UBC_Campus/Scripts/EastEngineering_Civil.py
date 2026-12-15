"""CEME, 6250 Applied Science Lane. Outside faces and two covered walks.

Replace BLD_CEME_ and CEME | Campus envelope at assembly. The Engineering
Lane bridge already belongs to BrimacombeMall. The Applied Science Lane
bridge belongs here. See Documentation/Research/EastEngineering_Civil.md.
"""
from math import atan2, ceil, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from EastEngineering_Design import Face
from EastEngineering_Brimacombe import _lettering, _volume


MODULE = 'CivilMall'
UID = 'VBL10329'
VIEWS = ('CivilFront','CivilCourt','CivilEast')
SCAN = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CEME | Buff architectural precast': (SCAN,[1.348,1.297,1.238]),
    'CEME | Weathered precast': (SCAN,[1.217,1.172,1.134]),
    'CEME | Soot': (SCAN,[.565,.519,.477]),
    'CEME | Warm rain stain': (SCAN,[.964,.911,.832]),
    'CEME | Exposed walk': (SCAN,[1.258,1.242,1.248]),
}
# The parent perimeter, preserving off-axis construction and both recessed
# yards. Lower walls return inside this outline under the precast fascia.
P = [(98.7322,-607.5395),(98.7247,-601.5380),(74.1658,-601.4846),
     (74.1581,-607.5787),(-4.9259,-607.6624),(-4.9234,-610.6163),
     (-7.9427,-610.6203),(-7.9721,-628.9557),(25.8385,-628.9196),
     (25.9018,-689.2196),(39.0561,-689.2055),(39.0562,-688.9349),
     (49.6633,-688.9232),(49.6571,-682.9558),(50.7764,-682.9552),
     (50.7248,-634.1503),(86.5208,-634.1120),(86.5253,-638.2018),
     (81.2012,-638.2080),(81.2271,-663.0851),(92.5115,-663.0735),
     (92.5150,-666.1299),(103.4083,-666.1187),(103.3682,-627.7723),
     (101.5890,-627.7742),(101.5797,-619.4121),(105.1255,-619.4083),
     (105.1131,-607.5459)]


def edge(i):
    a,b = P[i], P[(i+1)%len(P)]
    return Face(*a,atan2(b[1]-a[1],b[0]-a[0])),hypot(b[1]-a[1],b[0]-a[0])


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    old, = [o for o in scene.objects if o.name.startswith('BLD_CEME_')]
    assert old['uid']==UID and scene.unit_settings.scale_length==1.
    assert (scene['Easting'],scene['Northing'])==(481536,5457152)
    m = world.inverted() @ old.matrix_world
    vertices = [m @ v.co for v in old.data.vertices]
    err = max(min((v.xy-Vector(p)).length for v in vertices) for p in P)
    roof = max(v.z for v in vertices)
    assert len(vertices)==56 and err<.002 and abs(roof-111.3707)<.002
    col = group(scene,'Engineering | Civil and Mechanical',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBCV VBL10329, route 591/712/7166, HRDEM 1m, ESC DP A201 and A202, 2018–24 Street View'
    stats = dict(uid=UID,ring_error_m=round(err,6),roof_m=round(roof,4),doors={},
                 ribbon_bays=0,slabs=0,cameras=list(VIEWS))
    rng = Random(10329)
    tin = Grade(scene)
    def ground(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def mesh(label,form,solid=False):
        ob = gm.asset(col,'CEME | '+label,form,0.,np.mean(form.v,axis=0))
        ob.parent = frame
        if solid:
            ob['collider'] = 'mesh'
        return ob

    def stop(label,centre,size,R=None):
        ob = bpy.data.objects.new('CEME | '+label,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = centre
        if R is not None:
            ob.rotation_euler = R.to_euler()
        ob.empty_display_size = .052
        ob['collider'] = 'box'
        ob['size_m'] = size

    def use(tag,scale=1.):
        key = 'civil_'+tag
        gm.materials[key] = bpy.data.materials[tag]
        gm.meters[key] = scale
        return key

    def paint(name,rgb,rough=.423,metal=.298):
        key = 'civil_'+name
        gm.basic(key,rgb,rough,metal,'CEME | '+name)
        return key

    for tag,(_,tint) in SCANS.items():
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        mix = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and
                   n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*tint,1.)
    buff,oldcast,soot,damp,walk = [use(n,3.445) for n in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    zinc = use('Learners | zinc')
    white = use('IBLC | Porcelain')
    alum = use('Garden | Aluminium')
    black = use('Street | Black gasket')
    slate = use('Garden | Slate')
    lamps = use('Barber | Opal')
    plaque = paint('UBC plaque',(.008,.032,.113),.364,.168)
    enamel = paint('Workshop red',(.392,.045,.035),.48,.247)
    umber = paint('Anodised bronze',(.068,.047,.037),.412,.473)
    warm = paint('Taupe',(.324,.275,.216),.592,.184)
    rust = paint('Pipe rust',(.218,.073,.023),.765,.115)
    rainscreen = paint('Light zinc',(.472,.495,.502),.389,.503)
    blue = paint('Recycling blue',(.019,.115,.387),.689,.023)
    body,panels,frames,panes,clear,marks,roofs,mep = (Form() for _ in range(8))
    doors,labels,trim,skyway,steel,steps,flags,street,planting = (Form() for _ in range(9))
    def slab(form,x0,x1,y0,y1,z0,z1,mat):
        assert x0<x1 and y0<y1 and z0<z1
        form.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),mat)

    def pipe(form,a,b,r,mat,n=8):
        form.stem(a,b,r,r,mat,n)

    def pane(f,u,d,z,w,h,mat,unshaded=False):
        form = clear if unshaded else panes
        form.add([f.point(u+a*w/2,d,z+b*h/2) for a,b in
                  ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],mat)

    # A T-shaped two-storey reinforced frame. Neither roof volume fills
    # the occupied entry recess. The eastern, single-height labs are lower.
    westwrap = [(27.115,-628.934),(26.978,-689.103),(39.052,-689.106),
                (39.053,-688.342),(48.632,-688.321),(48.631,-682.897),
                (50.71,-682.914),(50.669,-628.713)]
    _volume(body,westwrap,92.317,98.047,oldcast)
    _volume(body,P[8:16]+[(50.732,-628.719)],98.038,103.208,oldcast)
    span = [P[3],(40.1,-607.615),(40.1,-609.063),(36.289,-609.064),
            (36.289,-607.619)]+P[4:8]+[(103.364,-628.846)]+P[23:]
    _volume(body,span,92.001,98.057,oldcast)
    _volume(body,P[3:8]+[(103.365,-628.846)]+P[23:],98.051,103.143,oldcast)
    _volume(body,P[:4],92.003,100.209,buff)
    _volume(body,[(50.693,-628.847)]+P[15:17]+[(86.511,-628.791)],92.043,99.247,buff)
    _volume(body,[(86.519,-628.797)]+P[17:23]+[(103.369,-628.768)],92.043,100.132,oldcast)

    def stain(f,u,d,top,h,width):
        for _ in range(rng.randint(2,6)):
            height = h*rng.uniform(.076,.863)**2
            f.put(marks,u+rng.uniform(-width,width),d,top-height/2,
                  rng.uniform(.005,.026),.009,height,damp)
    def courses(f,L,bottom,top,n,depth=.174,offset=.127):
        step = L/n
        for i in range(n):
            u = step*(i+.5)
            mat = oldcast if rng.random()<.212 else buff
            f.put(panels,u,offset-depth*.5,(bottom+top)*.5,step-.014,depth,top-bottom,mat)
            f.put(marks,u-step*.5,offset-.017,(bottom+top)*.5,.017,.043,top-bottom,soot)
            if i%3 or rng.random()<.5:
                stain(f,u-step*.5+.068,offset+.002,top,top-bottom,.049)
            for sign in (-1,1):
                x = u+sign*(step*.5-.276)
                if i%4==0 and top-bottom>1.15:
                    pipe(marks,f.point(x,offset-.003,top-.242),f.point(x,offset+.008,top-.242),.02,damp)
    def ribbon(f,a,b,z,h,count,colour=umber,d=.045,clearance=False):
        # Continuous bronze framing set back from the precast panel edges.
        pitch = (b-a)/count
        f.put(frames,(a+b)/2,d-.009,z+h/2,b-a,.024,h,black)
        for i in range(count):
            left = a+pitch*i
            mid = left+pitch*(.258 if i%2==0 else .742)
            for x,y in ((left,mid),(mid,left+pitch)):
                pane(f,(x+y)/2,d+.024,z+h/2,y-x-.034,h-.064,
                     glass[rng.choice((0,0,1,2,3,4))],clearance)
            for x in (left,mid):
                f.put(frames,x,d+.064,z+h/2,.049,.092,h,colour)
                f.put(frames,x+.011,d+.112,z+h/2,.009,.014,h-.019,zinc)
            if not clearance and i%4==1:
                x = (left+mid)/2 if i%2==0 else (mid+left+pitch)/2
                f.put(frames,x,d+.076,z+.436,pitch*.248,.072,.038,colour)
                f.put(trim,x+.061,d+.109,z+.411,.12,.032,.021,alum)
            stats['ribbon_bays'] += 1
        f.put(frames,b,d+.069,z+h/2,.049,.092,h,colour)
        for height in (z,z+h):
            f.put(frames,(a+b)*.5,d+.051,height,b-a+.066,.164,.055,colour)
        f.put(frames,(a+b)*.5,d+.084,z-.051,b-a+.071,.234,.057,zinc)

    def elevation(i,count,rows,fascia=103.09,low=94.046):
        f,L = edge(i)
        courses(f,L,97.113,99.246,count,.294,.225)
        courses(f,L,100.699,fascia,count,.298,.257)
        ribbon(f,.114,L-.106,99.245,1.454,count*2)
        f.put(panels,L*.5,.103,97.111,L+.036,.537,.156,oldcast)
        f.put(trim,L*.5,.18,fascia,L+.147,.474,.093,metal)
        f.put(marks,L*.5,.251,fascia-.174,L,.019,.027,damp)
        step = L/count
        for j in rows:
            a = j*step+.114
            b = (j+1)*step-.112
            ribbon(f,a,b,low+.487,1.409,2)
            f.put(panels,(a+b)/2,.034,low+.187,b-a,.124,.574,damp)
        for j in range(count):
            if i in (3,7,9,14):
                u = (j+.5)*step
                f.put(marks,u,.013,low+.246,step-.058,.024,.019,damp)
                f.put(marks,j*step,.007,low+1.302,.018,.021,3.258,damp)
    metal = rainscreen
    elevation(3,26,(1,4,7,15,18,21,24),low=93.802)
    elevation(7,11,(0,1,3,4,5,7,8,9),low=94.013)
    elevation(8,20,(),103.251)
    elevation(14,16,(1,4,7,10,12,13),103.255)
    elevation(26,4,(2,),103.174,93.612)
    elevation(27,2,(),103.185,93.606)
    # Lower recess and blockwork beneath the return facing the ESC stair.
    west,L = edge(8)
    for i in range(12):
        u = 5.335+i*4.812
        if u<L-.612:
            west.put(panels,u,-.934,95.532,.381,.312,4.963,buff)
            for j in range(6):
                west.put(marks,u,-.768,94.018+j*.543,.376,.017,.01,damp)
    for j in range(15):
        west.put(marks,L/2,-1.047,94.141+j*.205,L-.163,.025,.012,damp)
    # The northern extension and much lower East Mall workshop have
    # large unbroken panel fields and only isolated clerestory bands.
    for i,n,z in ((1,8,100.278),(2,2,100.278),(0,2,100.278),(15,12,99.321),
                  (18,8,100.197),(19,4,100.197),(21,4,100.197),(22,12,100.197)):
        f,L = edge(i)
        for a,b in ((94.179,97.242),(97.262,z)):
            courses(f,L,a,b,n,.126,.081)
        f.put(trim,L/2,.061,z,L+.038,.23,.104,zinc)
        if i in (1,15,18):
            ribbon(f,.322,L-.322,z-2.22,1.106,n*2,d=.111)
        if i==22:
            ribbon(f,21.942,25.605,96.31,1.164,2,d=.113)
    # Precast south end and the paired high windows next to the BRIM link.
    south,L = edge(9)
    courses(south,L,94.54,103.193,4,.245,.187)
    ribbon(south,.494,1.628,99.132,1.413,1,d=.206)
    f,L = edge(11)
    for i in range(3):
        f.put(panels,L*.5*i,.257,98.731,.394,.945,9.014,buff)
        f.put(trim,L*.5*i+.227,.615,98.731,.093,.096,9.071,rust)
    for j in range(2):
        ribbon(f,j*L/2+.298,(j+1)*L/2-.298,98.544,3.758,2,white)
    f.put(panels,L*.5,.109,102.739,L,.325,.802,buff)
    for j in range(6):
        f.put(trim,L*.5,.732,98.512+.166*j,L,.041,.034,alum)
    for j in range(9):
        f.put(trim,L*j/8,.711,98.974,.046,.046,1.218,zinc)

    def vent(f,u,d,z,w,h,n):
        f.put(mep,u,d,z,w,.056,h,slate)
        for j in range(n):
            f.put(mep,u,d+.059,z+(j+.5-n*.5)*h/n,w-.023,.135,h/n*.494,zinc)
        for sign in (-1,1):
            f.put(mep,u+sign*(w-.054)/2,d+.055,z,.058,.136,h+.053,metal)
    def entrance(idx,x,y,angle,count=1,finish=None,top=None):
        f = Face(x,y,angle)
        z = ground(x,y)+.028 if top is None else top
        stats['doors'][str(idx)] = [round(float(v),4) for v in (x,y,z)]
        colour = finish or umber
        w,h = 1.037,2.283
        for i in range(count):
            u = (i-(count-1)*.5)*w
            f.put(doors,u,.047,z+h/2,w-.013,.108,h,colour)
            if not finish:
                pane(f,u,.117,z+1.223,w-.186,1.972,glass[0],True)
                f.put(frames,u,.142,z+1.087,w-.149,.079,.062,alum)
            for sign in (-1,1):
                f.put(frames,u+sign*.473,.114,z+h/2,.084,.094,h+.019,colour)
                f.put(frames,u,.12,z+h/2+sign*(h-.1)/2,w,.107,.102,colour)
            v = u+(.365 if i==0 else -.365)
            for dz in (.813,1.274):
                pipe(trim,f.point(v,.106,z+dz),f.point(v,.258,z+dz),.017,alum)
            pipe(trim,f.point(v,.264,z+.782),f.point(v,.264,z+1.311),.023,alum,10)
            f.put(trim,u,.136,z+.138,w-.127,.053,.172,metal)
            for k in range(3):
                f.put(trim,u+(-.494 if i==0 else .494),.164,z+.36+.717*k,.032,.064,.123,zinc)
        f.put(frames,0.,.099,z+2.334,w*count+.214,.158,.123,metal)
        f.put(trim,w*count*.5+.166,.136,z+1.174,.116,.133,.236,zinc)
        f.put(trim,w*count*.5+.166,.208,z+1.22,.069,.021,.043,black)
        return f,z

    front,z = entrance(430,38.2664,-608.9751,pi,2)
    ribbon(front,-1.527,1.801,z+2.411,.51,3,umber,.084,True)
    front.put(panels,.09,.059,z+3.122,3.632,.289,.457,buff)
    for u in (-1.311,1.433):
        pane(front,u,.109,z+1.223,.424,2.265,glass[0],True)
        front.put(frames,u+.19,.147,z+1.196,.05,.087,2.379,umber)
    front.put(labels,0.,1.624,97.592,3.398,.075,.583,plaque)
    _lettering(col,labels,front,'CIVIL AND MECHANICAL',0.,1.674,97.701,2.348,white)
    _lettering(col,labels,front,'ENGINEERING',0.,1.674,97.445,1.437,white)
    front.put(labels,-1.483,1.659,97.588,.312,.036,.404,white)
    front.put(labels,-1.483,1.684,97.586,.241,.023,.315,plaque)
    _lettering(col,labels,front,'UBC',-1.483,1.701,97.592,.217,white)
    front.put(labels,-.401,1.606,98.688,.911,.054,.324,slate)
    _lettering(col,labels,front,'6250',-.401,1.645,98.694,.591,white)
    entrance(1194,32.281,-607.626,pi,1,warm)
    entrance(1195,56.223,-607.59,pi,1,warm)
    entrance(1196,98.758,-602.711,pi/2,1,warm)
    entrance(373,27.057,-632.531,-pi/2,2)
    entrance(372,40.1257,-688.401,0.,1,warm)
    entrance(1152,48.677,-683.811,pi/2,2,warm)
    east,z = entrance(563,101.59,-621.035,pi/2,1,enamel)
    entrance(947,101.62,-626.074,pi/2,1,enamel)
    entrance(1150,91.641,-663.193,0.,1,enamel)
    east.put(labels,.0,.202,z+2.811,1.605,.079,.398,plaque)
    _lettering(col,labels,east,'CEME',.0,.254,z+2.817,.663,white)
    for u in (-.697,.695):
        east.put(trim,u,.142,z+1.239,.126,.211,2.49,buff)
    # The low north grilles and workshop intake banks stand forward of
    # the panel joint. East openings do not repeat the office ribbon.
    for i in (6,10,16,19,22):
        vent(edge(3)[0],(i+.5)*79.084/26,.049,94.749,2.647,.947,12)
    for u in (5.941,11.947,27.914,31.441):
        vent(edge(22)[0],u,.132,98.96,2.019,1.056,11)
    for u in (11.39,29.31,48.43,52.191):
        vent(west,u,-.996,95.111,2.213,1.181,15)
    for x in (34.25,39.24):
        trim.box((x,-608.09,97.905),(.181,.542,.087),zinc)
        trim.box((x,-607.927,97.852),(.168,.397,.048),lamps)
    # Applied Science Lane. The truss runs over the entrance toward CEML.
    # Glass and braces stay above the actual public walking surface.
    skyway.box((35.731,-596.917,100.869),(2.998,21.659,3.673),slate)
    for x,y,a in ((37.235,-607.68,pi/2),(34.225,-586.154,-pi/2)):
        f = Face(x,y,a)
        for i in range(16):
            u = 1.342*i
            pane(f,u+.671,.072,101.092,1.307,2.811,glass[i%4],True)
            f.put(frames,u,.115,101.097,.066,.106,2.988,alum)
        for i in range(8):
            z0,z1 = (99.686,102.502) if i%2 else (102.502,99.686)
            a,b = f.point(i*2.685,.162,z0),f.point((i+1)*2.685,.162,z1)
            axis = f.R @ Matrix.Rotation(atan2(z0-z1,2.685),3,'Y')
            steel.box((a+b)*.5,((b-a).length,.126,.161),rainscreen,axis)
            f.put(steel,i*2.685,.194,z0,.348,.039,.184,metal)
            for v in (-.104,.104):
                pipe(steel,f.point(i*2.685+v,.19,z0),f.point(i*2.685+v,.247,z0),.021,zinc)
        for h,d,mat in ((99.304,.717,rainscreen),(99.683,.056,zinc),
                        (102.647,.289,rainscreen),(102.814,.068,metal)):
            f.put(steel,10.747,.105,h,21.552,.317,d,mat)
    for i in range(108):
        steel.box((35.728,-607.646+i*.2,99.017),(3.084,.071,.154),metal)
    for x in (34.223,37.234):
        steel.box((x,-596.898,98.991),(.181,21.585,.192),zinc)

    # Roofs are adjusted to the local 1 m DSM. Keep the parent surveyed
    # maximum on one rooftop flue only, above the southern plant enclosure.
    for x0,x1,y0,y1,h in ((-4.958,74.232,-628.985,-607.665,103.196),
                          (74.232,101.604,-628.885,-607.611,103.196),
                          (101.582,105.169,-619.39,-607.519,103.174),
                          (25.882,50.701,-689.008,-628.908,103.331),
                          (74.24,98.691,-607.653,-601.539,100.281),
                          (81.266,103.384,-663.082,-638.215,100.205)):
        slab(roofs,x0,x1,y0,y1,h-.12,h+.015,slate)
        for x in (x0,x1):
            roofs.box((x,(y0+y1)/2,h+.047),(.113,y1-y0,.193),rainscreen)
        for y in (y0,y1):
            roofs.box(((x0+x1)/2,y,h+.043),(x1-x0,.129,.19),rainscreen)
        for j in range(1,ceil((x1-x0)/3.27)):
            roofs.box((x0+j*3.27,(y0+y1)*.5,h+.026),(.033,y1-y0,.023),metal)
    for x0,x1,y0,y1,h,bottom in ((28.76,52.394,-622.43,-610.036,107.162,103.136),
                                (39.245,47.382,-670.55,-656.84,107.954,103.16),
                                (91.118,96.344,-656.51,-640.132,103.921,100.131)):
        slab(roofs,x0,x1,y0,y1,bottom,h,buff)
        slab(roofs,x0-.13,x1+.13,y0-.13,y1+.13,h,h+.144,rainscreen)
        for x,a,y in ((x0,-pi/2,y1),(x1,pi/2,y0)):
            f = Face(x,y,a)
            vent(f,3.393,.05,h-1.271,4.524,1.761,23)
            for i in range(ceil((y1-y0)/.25)):
                u = .11+.25*i
                if u<1.103 or u>5.724:
                    f.put(mep,u,.027,(h+bottom)/2,.03,.067,h-bottom,metal)
    for i in range(3):
        p = (41.155+i*.789,-659.771)
        h = roof-i*.249
        pipe(mep,(*p,107.87),(*p,h-.073),.247,metal,14)
        pipe(mep,(*p,h-.139),(*p,h),.298,alum,14)
        pipe(mep,(*p,h),(*p,h+.002),.216,black,14)
    for j in range(7):
        x = 27.241+j*.278
        mep.box((x,-648.417,103.684),(.193,36.921,.198),alum)
        for u in range(10):
            mep.box((x,-665.069+u*3.791,103.631),(.212,.094,.513),metal)

    # Paving outline 555. A pair of shallow steps fits the west side of
    # the raised approach. The east half is a separate continuous incline.
    def paving(x0,x1,y0,y1,n,m):
        for i in range(n):
            for j in range(m):
                dx,dy = (x1-x0)/n,(y1-y0)/m
                xx = np.linspace(x0+dx*i+.005,x0+dx*(i+1)-.005,4)
                yy = np.linspace(y0+dy*j+.005,y0+dy*(j+1)-.005,4)
                pts = [(x,y,ground(x,y)+.017) for x in xx for y in yy]
                flags.add(pts,[(k,k+4,k+5,k+1) for k in range(12) if k%4<3],
                          walk if rng.random()<.855 else oldcast)
                stats['slabs'] += 1

    def grade_ramp(label,a,b,width):
        p,q = Vector(a),Vector(b)
        d = q-p
        R = Matrix.Rotation(atan2(d.y,d.x),3,'Z') @ Matrix.Rotation(-atan2(d.z,d.xy.length),3,'Y')
        stop(label,(p+q)*.5+R@Vector((0.,0.,-.076)),(d.length,width,.152),R)
    def handrail(a,b):
        p,q = Vector(a),Vector(b)
        d = q-p
        R = Matrix.Rotation(atan2(d.y,d.x),3,'Z') @ Matrix.Rotation(-atan2(d.z,d.xy.length),3,'Y')
        stop('Rail',(p+q)*.5+Vector((0.,0.,.417)),(d.length+.039,.051,.934),R)
        for s in (p,q):
            pipe(steel,s-Vector((0.,0.,.07)),s+Vector((0.,0.,.911)),.026,zinc,10)
            pipe(steel,s-Vector((0.,0.,.01)),s+Vector((0.,0.,.043)),.081,metal,12)
        for h,r in ((.921,.025),(.529,.017)):
            pipe(steel,p+Vector((0.,0.,h)),q+Vector((0.,0.,h)),r,alum,10)

    paving(34.316,37.914,-600.321,-599.364,3,1)
    paving(34.316,37.914,-603.321,-602.493,3,1)
    paving(29.782,60.933,-605.373,-603.328,25,2)
    paving(30.029,40.326,-607.631,-605.373,9,2)
    paving(36.286,40.074,-608.913,-607.631,3,1)
    paving(101.642,111.736,-621.964,-620.012,8,2)
    paving(111.736,113.848,-666.123,-601.756,2,52)
    paving(39.11,48.623,-690.419,-688.376,8,2)
    # Left and right as seen from the approach in the 2018 panorama.
    y0,y1 = -600.321,-602.493
    for j in range(2):
        h = 93.829+j*.103
        y = y0+(y1-y0)*(j+.5)/2
        steps.box((35.204,y,h-.183),(1.756,1.089,.366),walk)
        for i in range(3):
            steps.box((35.204,y+.514-.025*i,h+.003),(1.727,.014,.007),damp)
    grade_ramp('North stair',(35.204,y0,93.712),(35.204,y1,93.927),1.763)
    grade_ramp('North ramp',(37.012,y0,93.658),(37.012,y1,93.896),1.801)
    paving(36.125,37.914,y1,y0,1,2)
    for x in (34.367,36.106):
        handrail((x,y0+.119,93.724),(x,y1-.041,93.928))
    for y in (-621.944,-620.092):
        handrail((106.21,y,ground(106.21,y)+.015),(109.29,y,ground(109.29,y)+.021))
    # Bins stand between the two north doors. Keep the centre of route
    # 591 clear, including the short offset toward the double doors.
    for i in range(5):
        x,y = 33.324+.624*i,-607.043
        z = ground(x,y)
        street.box((x,y,z+.503),(.545,.602,.835),blue)
        street.box((x,y,z+.962),(.593,.624,.095),plaque)
        street.box((x,y+.131,z+1.012),(.387,.192,.017),black)
        street.box((x,y+.308,z+.668),(.302,.028,.194),white)
        for sign in (-1,1):
            pipe(street,(x+sign*.21,y-.143,z+.097),(x+sign*.282,y-.143,z+.097),.103,slate,10)
        stop('Recycling bin',(x,y,z+.51),(.555,.594,1.016))
    for x,y in ((34.789,-604.919),(51.061,-604.392),(108.081,-621.628)):
        z = ground(x,y)
        street.box((x,y,z+.016),(.391,.426,.023),slate)
        for i in range(8):
            street.box((x-.168+.048*i,y,z+.031),(.023,.419,.014),metal)
    # Small groundcover in mapped beds 2013 and 2016. Leave live tree
    # positions to the campus survey and maintain the cross-lane approach.
    leaf = paint('Salal',(.038,.089,.021),.782,.021)
    new = paint('Young leaf',(.127,.198,.056),.797,.01)
    for i in range(236):
        if i<177:
            x,y = rng.uniform(41.753,55.783),rng.uniform(-607.276,-605.763)
        else:
            x,y = rng.uniform(31.544,34.062),rng.uniform(-602.758,-599.718)
        z = ground(x,y)
        start = Vector((x,y,z+.031))
        end = Vector((x,y,z+rng.uniform(.153,.506)))
        pipe(planting,start,end,.006,damp,5)
        for j in range(10):
            r = Matrix.Rotation(j*2.399,3,'Z')
            base = start.lerp(end,.271+.073*j)
            v = r@Vector((rng.uniform(.088,.224),0.,rng.uniform(-.012,.161)))
            w = r@Vector((0.,rng.uniform(.031,.056),.019))
            planting.add([base,base+v*.46-w,base+v,base+v*.46+w],[(0,1,2),(0,2,3)],
                         new if j>=8 and i%3 else leaf)

    mesh('Stepped survey wings',body,True)
    mesh('Applied Science Lane bridge',skyway,True)
    mesh('Precast and weathered fascia',panels)
    mesh('Pressure plates and flashing',frames)
    mesh('Ribbon glazing',panes)
    mesh('Entry and bridge glazing',clear)
    mesh('Panel joints and streaks',marks)
    mesh('Low roofs and parapets',roofs)
    mesh('Air banks and standing seams',mep)
    mesh('Entrance solids',doors,True)
    mesh('Signage and raised numerals',labels)
    mesh('Lower court fixtures',trim)
    mesh('Bridge truss and handrails',steel)
    mesh('Two shallow risers',steps)
    mesh('Approach flags',flags)
    mesh('Bins and drainage',street)
    mesh('Applied Science planting',planting)
    for label,x,y,aim,lens in (
            (VIEWS[0],34.7963,-594.1456,(38.057,-607.622,97.582),22.381),
            (VIEWS[1],22.841,-677.954,(26.23,-660.36,98.876),20.693),
            (VIEWS[2],120.7219,-624.3922,(101.717,-621.147,97.018),25.324)):
        camera(col,label,(x,y,ground(x,y)+1.64),aim,lens).parent = frame
    stats['colliders'] = sum('collider' in o for o in col.objects)
    return stats
