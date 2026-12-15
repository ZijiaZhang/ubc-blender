"""UBC Robert H. Lee Alumni Centre. South arcade and west café terrace.

Keep the complete AlumniMall exterior. Replace only Alumni | Raised lettering,
taking the north letters directly from the v021 mesh before archiving it.
Garden coordinates and approach datum follow UniversityStudies_Alumni.
"""
from math import pi
from random import Random
import bpy
from mathutils import Matrix, Vector
import numpy as np
import Garden_Materials as gm
from Maquette import Form
from Campus_Access import Grade, camera, group
from WestStudies_CIRS import span
from WestStudies_Audain import palette, SCANS
from UniversityStudies_Alumni import RING, DOORS


MODULE = 'AlumniDetail'
VIEWS = ('AlumniStreet','AlumniArcade')
DATUM = 86.641
WEST = (144.571,-273.338)
KNEE = (155.499,-273.331)
EAST = (186.187,-281.538)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'614 | Alumni Centre · University Boulevard arcade',MODULE)
    col['source'] = 'VBL10256, DP10033, UBC Studios CIHM0ogKEICAgIDa_fyZwwE Jul 2019, KPMB + HCMA'
    col['replaces'] = 'Alumni | Raised lettering'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,seal,white,navy = palette('LeeArcade')
    def use(key,size=1.):
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = size
        return key
    powder = use('Alumni | Powder coated')
    rubber = use('Alumni | Black neoprene')
    cedar = use('Alumni | Cedar lining',2.38)
    zinc = use('Garden | Pewter')
    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)
    name,head,base,trim,arcade,terrace,legs,solid = [Form() for i in range(8)]
    main = span(KNEE,EAST)
    line = span(RING[6],RING[7])
    lane = span(WEST,KNEE)
    c = (Vector(DOORS[525])-main.start).dot(main.axis)
    s = (Vector(DOORS[525])-line.start).dot(line.axis)

    # The north sign survives vertex-for-vertex. In the south the existing
    # fascia remains as a cedar lintel behind the new suspended letters.
    old = scene.objects['Alumni | Raised lettering']
    to_local = world.inverted() @ old.matrix_world
    pts = [to_local@v.co for v in old.data.vertices]
    south = [p for p in pts if p.y < -265.]
    mx = main.rot.inverted()
    local = [mx@(p-main.p(.226,c,DATUM+2.943)) for p in south]
    low,high = min(v.z for v in local),max(v.z for v in local)
    for p,v in zip(south,local):
        p[:] = line.p(.044+v.x,s+v.y,89.554+.366*(v.z-low)/(high-low))
    name.add(pts,[tuple(f.vertices) for f in old.data.polygons],powder)
    for dz in (89.626,89.846):
        line.box(head,-.022,s,dz,.073,6.472,.026,seal)
    for j in range(7):
        line.box(head,-.029,s-3.082+j*1.027,89.873,.052,.032,.427,zinc)

    # Tie in with the cedar lining, original insulated units and gaskets.
    # The outside pressure plates are intentionally thin, with a projecting
    # white hem below the first upper panel and vent slots along the return.
    for a,b,n in ((4,5,14),(5,6,11),(6,7,22),(7,8,8)):
        wall = span(RING[a],RING[b])
        for j in range(n):
            pitch = wall.span/n
            u = (j+.5)*pitch
            wall.box(arcade,-.044,u,90.031,.136,pitch-.007,.047,cedar)
            wall.box(arcade,.039,u,90.036,.033,pitch-.007,.076,powder)
            wall.box(arcade,-.141,u,90.034,.047,pitch-.005,.043,rubber)
            for offset in (-.362,.362):
                arcade.stem(wall.p(.055,u+offset,90.035),wall.p(.062,u+offset,90.035),
                            .009,.009,zinc,6)
            for dz in (.126,1.604,4.675,7.746,10.183):
                wall.box(arcade,.093,u,90.095+dz,.018,pitch-.031,.012,zinc)

    # The insulated unit remains in the v021 asset. Seal its lower edge to
    # the terrace, then pick out the screw caps at each existing joint.
    west = span((144.559,-255.814),WEST)
    return_wall = span(EAST,(186.186,-271.833))
    for w,n in [(west,12),(lane,7),(main,21),(return_wall,6)]:
        pitch = w.span/n
        for j in range(n):
            u = pitch*(j+.5)
            w.box(base,.107,u,90.009,.096,pitch-.018,.031,rubber)
            w.box(trim,.141,u,89.977,.063,pitch-.022,.036,zinc)
            w.box(base,.118,u,86.698,.054,pitch-.027,.029,rubber)
            w.box(base,.161,u,86.683,.037,pitch-.031,.018,powder)
            for z in (86.757,88.217,89.906):
                trim.stem(w.p(.127,j*pitch,z),w.p(.134,j*pitch,z),.009,.008,zinc,7)
        for j in range(1,n):
            u = j*pitch
            for du in (-.026,.026):
                w.box(trim,.097,u+du,88.352,.031,.013,3.259,rubber)
    # Use the same doors, hinges and hardware centreline. The north entrance
    # is out of scope. Retain its original sign and all collision shapes.
    for w,row,count in ((west,263,2),(main,525,4)):
        center = (Vector(DOORS[row])-w.start).dot(w.axis)
        for j in range(count):
            u = center+(j+.5-count/2)*1.027
            side = 1 if j%2==0 else -1
            for du in (-.472,.472):
                w.box(trim,.281,u+du,DATUM+1.335,.053,.021,2.26,rubber)
            w.box(trim,.252,u,DATUM+2.594,.166,1.019,.037,zinc)
            w.box(trim,.267,u,DATUM+2.408,.044,.919,.027,rubber)
            for h in (.342,1.305,2.224):
                v = u-.478*side
                trim.stem(w.p(.331,v,DATUM+h-.064),w.p(.331,v,DATUM+h+.064),.016,.016,al,10)
            v = u+.377*side
            for h in (.822,1.222):
                trim.stem(w.p(.249,v,DATUM+h),w.p(.316,v,DATUM+h),.041,.037,al,12)
            w.box(trim,.277,u,DATUM+.024,.249,1.016,.042,zinc)
            for offset in (.324,.362,.39):
                w.box(trim,offset,u,DATUM+.046,.015,1.01,.008,al)
            w.box(trim,.287,u-.259*side,DATUM+2.36,.071,.358,.062,al)

    # Continuous terrace under the café. Sides of the table face
    # the glass so the aisle is left on the side of the planted strip.
    rng = Random(10256)
    def chair(center,angle):
        rot = Matrix.Rotation(angle,3,'Z')
        def q(x,y,z):
            return center+rot@Vector((x,y,z))
        def tube(a,b,r=.012,m=zinc):
            legs.stem(q(*a),q(*b),r,r,m,7)
        solid.box(q(0,0,.436),(.456,.412,.042),seal,rot)
        for i in range(7):
            terrace.box(q(0,-.174+i*.058,.463),(.447,.055,.016),cap,rot)
        back = rot@Matrix.Rotation(-.183,3,'X')
        for i in range(9):
            h = .492+i*.039
            terrace.box(q(0,.187+(h-.461)*.185,h),(.447,.024,.035),cap,back)
        for side in (-1,1):
            x = side*.218
            tube((x,-.212,.004),(x,-.176,.439),.014)
            tube((x,.218,.004),(x,.176,.439),.014)
            tube((x,.175,.434),(x,.263,.838),.014)
            tube((x,-.188,.407),(x,.181,.407))
        tube((-.218,.263,.838),(.218,.263,.838),.015)
        # A broad backed chair stop at the lean, clear of the terrace aisle.
        solid.box(q(0,.219,.646),(.421,.032,.361),seal,back)

    cap = use('Alumni | Grey block',2.38)
    for i,u in enumerate((2.684,4.916,7.162,9.383,11.632)):
        p = lane.p(.974+(i==4)*.202,u,DATUM)
        rot = Matrix.Rotation(rng.uniform(-.039,.039),3,'Z')
        def t(x,y,z):
            return p+rot@Vector((x,y,z))
        solid.box(t(0,0,.729),(.673,.679,.044),seal,rot)
        terrace.box(t(0,0,.757),(.681,.687,.017),rubber,rot)
        for a in (-.267,.267):
            for b in (-.263,.263):
                legs.stem(t(a,b,.005),t(a,b,.717),.017,.017,zinc,7)
                legs.stem(t(a,b,0),t(a,b,.032),.024,.024,rubber,7)
        for side in (-1,1):
            chair(t(side*.601,rng.uniform(-.079,.079),0),-side*pi/2+rng.uniform(-.131,.131))
        if i in (0,2):
            for side in (-1,1):
                x,y = side*.183,side*.116
                for z,h,r,R,m in [(.766,.779,.082,.089,powder),(.779,.891,.032,.047,pale[1]),
                                  (.892,.896,.049,.048,powder),(.897,.898,.041,.041,black)]:
                    terrace.stem(t(x,y,z),t(x,y,h),r,R,m,14)

    # Narrow joint lines in the cast apron and a drainage grille
    # at the lower terrace edge. No changes to stair or inclined path collision.
    for i in range(9):
        x = 146.104+i*1.071
        terrace.box((x,-274.972,DATUM+.003),(.011,2.733,.005),grey)
    for i in range(8):
        x = 146.639+i*1.071
        terrace.box((x,-276.29,DATUM+.005),(1.062,.093,.009),seal)
        for j in range(23):
            terrace.box((x+(j-11)*.046,-276.29,DATUM+.011),(.031,.097,.007),zinc)

    for f,title in ((name,'Suspended name'),(head,'Letter hangers'),(base,'Sill and head flashings'),
                    (trim,'Vestibule and cover plates'),(arcade,'Glazing hems'),(terrace,'Cafe terrace'),
                    (legs,'Dining frames'),(solid,'Cafe tables and chairs')):
        obj = gm.asset(col,'Lee arcade | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        obj['uid_source'] = 'VBL10256'
        if f is solid:
            obj['collider'] = 'mesh'
    camera(col,VIEWS[0],(158.717,-292.431,grade(158.717,-292.431)+1.671),
           (163.941,-277.417,91.259),24.817).parent = frame
    camera(col,VIEWS[1],(145.883,-275.728,DATUM+1.623),
           (153.227,-274.336,88.052),23.856).parent = frame
    return dict(uid='VBL10256',testing='pending',meshes=8,colliders=1,cameras=list(VIEWS),
                letter_center=list(line.p(.044,s,89.737)),cafe_tables=5,cafe_chairs=10)
