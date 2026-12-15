"""West library stair with stone side returns and glass corner guards.

Six earlier meshes are archived by the edition builder. Keep the nine front
levels, v010 mineral faces, v068 grooves, drains, rail ends and all doors.
"""
from math import sin, cos, tau
from mathutils import Vector
from Campus_Access import group, camera
from Maquette import Form
from StreetStudies_Stadium import RoadDetail
from StreetStudies_BarberApproach import COURT, TOP, Y, RISE, S

MODULE = 'BarberWrap'
VIEWS = ['BarberReturn','BarberGallery']
SCANS = {'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3),
         'IBLC | Paver':('Architecture/concrete_wall_004_base.jpg',[1.79]*3),
         'IBLC | Ashlar':('Architecture/stone_brick_wall_001_base.jpg',[2.1]*3)}
EDGE = 34.893
SHOULDER = 3.403
UP = Vector((0,0,1))


def flights(site):
    stone = site.use('IBLC | Granite',2.13)
    cap = site.use('IBLC | Paver',2.6)
    ashlar = site.use('IBLC | Ashlar',2.34)
    lead = site.use('IBLC | Lead')
    grit = [site.use('Barber approach | Grit '+str(i)) for i in range(3)]
    mass,finish = Form(),Form()
    def prism(x,X,w,W,low,high,key):
        # The bottom southern edge tapers away from the retained litter
        # basket at (33.44, -25.638). Each tread remains a single collider.
        pts = [(x,Y-w),(X,Y-W),(X,Y+w),(x,Y+w)]
        mass.add([(*p,z) for z in (low,high) for p in pts],
                 [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],key)
    for k in range(9):
        x = 26.+k*.5
        z = COURT+(k+1)*RISE
        w = 8.26-.25*k
        taper = .106 if k==0 else 0.
        prism(x,EDGE,w,w-taper,z-RISE-(.081 if k==0 else 0.),z-.079,stone)
        prism(x-.027,EDGE,w,w-taper,z-.079,z,cap)
        # The small shadow line under each nosing was part of the retired
        # metal batch. Continue its profile on both lateral flights.
        finish.box((x-.0065,Y,z-.077),(.019,2*w-.092,.014),lead)
        count = round(2*w/1.27)
        for i in range(1,count):
            v = Y-w+2*w*i/count
            finish.box((x+.223,v,z+.0004),(.496,.006,.002),lead)
        for side in (-1,1):
            def point(u,v,h):
                return Vector((u,Y+side*(w-v-taper*(u-x+.027)/(EDGE-x+.027)),z+h))
            for j in range(4):
                inset=.01+j*.0185
                a,b = x+.078,EDGE-.248
                pts = [point(u,v,.0021) for u,v in ((a,inset),(b,inset),
                       (b,inset+.0093),(a,inset+.0093))]
                if side>0:
                    pts.reverse()
                finish.add(pts,[(0,1,2,3)],site.rng.choice(grit))
            length = EDGE-x-.5
            for i in range(round(length/1.132)):
                if i==0:
                    continue
                u = x+.5+i*length/round(length/1.132)
                a,b = point(u,.089,.0005),point(u,(.242 if k<8 else 2.738)-taper,.0005)
                finish.box((a+b)*.5,(.006,(a-b).length,.002),lead)
    # The rear walk narrows to the arched doorway. Land the side stone
    # bases on projecting square shoulders at the original plinth positions.
    mass.box(((EDGE+38.867)*.5,Y,(TOP+COURT-.159)*.5),
             (38.867-EDGE,SHOULDER*2,TOP-COURT+.079),ashlar)
    mass.box(((EDGE+38.867)*.5,Y,TOP-.0205),(38.867-EDGE,2*SHOULDER,.039),cap)
    for side in (-1,1):
        mass.box((36.98,Y+side*3.391,(COURT+TOP)/2-.031),(.654,.665,TOP-COURT+.062),stone)
        mass.box((36.98,Y+side*3.391,88.19),(.458,.458,.382),stone)
        for j in range(4):
            x = EDGE+.831*j
            finish.box((x,Y+side*1.594,87.9994),(.005,3.161,.0024),lead)
    site.put('Nine fronts, lateral treads and upper bridge',mass)['collider']='mesh'
    site.put('Side grooves and split stone joints',finish)


def rails(site):
    nickel = site.use('IBLC | Nickel')
    pewter = site.use('IBLC | Pewter')
    steel = site.use('Arrival | Stainless')
    seal = site.use('Arrival | Seal')
    jade = site.use('Arrival | Ground edge')
    glass = site.use('Arrival | Laminated glass')
    rods,panes,fittings = Form(),Form(),Form()
    for side in (-1,1):
        # Match the original centre line and the v068 vertical terminations.
        def centre(u,h):
            return Vector((26.+.5*u,Y+side*2.11,COURT+RISE*(1.+u)+h))
        for j in range(0,9,2):
            a = centre(j+.075,-.025)
            rods.stem(a,centre(j+.075,.899),.029,.029,nickel,16)
            rods.stem(a,a+UP*.076,.071,.071,pewter,20)
        a,b = centre(0,.898),centre(8,.898)
        for p,q in ((a,b),(a-Vector((.31,0,0)),a),(b,b+Vector((.47,0,0)))):
            rods.stem(p,q,.031,.031,nickel,20)
        for x,z in ((25.69,a.z),(30.47,b.z)):
            p=Vector((x,Y+side*2.11,z))
            rods.stem(p-UP*.176,p,.03,.03,nickel,16)

        def glass_run(a,b,n,panels,grip):
            # The shoe, top cap and optional offset handgrip all follow
            # the same grade, including the return around the outer corner.
            tangent = (b-a).normalized()
            for i in range(panels):
                l = a.lerp(b,i/panels)+tangent*.005
                r = a.lerp(b,(i+1)/panels)-tangent*.005
                face = [l+UP*.069,r+UP*.069,r+UP*1.021,l+UP*1.021]
                if (r-l).cross(UP).dot(n)<0:
                    face.reverse()
                panes.add([p+n*q for q in (-.007,.007) for p in face],
                          [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],glass)
                for p in (l,r):
                    fittings.stem(p+UP*.069,p+UP*1.02,.004,.004,jade,6)
                if grip:
                    for t in (.124,.876):
                        p = l.lerp(r,t)+UP*.817
                        q = p+n*.114
                        fittings.stem(p-n*.024,p+n*.023,.029,.029,steel,12)
                        fittings.stem(p-n*.028,p-n*.024,.012,.012,seal,8)
                        fittings.stem(p,q,.009,.009,steel,8)
                        fittings.stem(q,q+UP*.06,.011,.011,steel,8)
            for h,off,rad,mat in ((1.027,0,.025,nickel),(.042,0,.037,pewter),
                                  (.877,.114,.023,steel)):
                if off and not grip:
                    continue
                rods.stem(a+UP*h+n*off,b+UP*h+n*off,rad,rad,mat,16)

        def p(x,v,z):
            return Vector((x,Y+side*v,z))
        face=Vector((-1,0,0))
        inside=Vector((0,-side,0))
        X=EDGE-.085
        toe = p(X,8.135,COURT+RISE)
        head = p(X,6.238,TOP)
        turn = p(X,SHOULDER-.068,TOP)
        # A continuous sloping shoe closes the triangle-shaped spaces
        # under the glass at the outer corners of the stair nosings.
        c,d = toe+UP*.027,head+UP*.027
        pt = [v+face*w for w in (-.041,.041) for v in (c-UP*.259,d-UP*.259,d,c)]
        rods.add(pt,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)] if side>0
                 else [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],pewter)
        glass_run(toe,head,face,3,True)
        glass_run(head,turn,face,3,True)
        glass_run(turn,p(36.665,SHOULDER-.068,TOP),inside,2,False)
        glass_run(p(37.285,SHOULDER-.068,TOP),p(38.401,SHOULDER-.068,TOP),inside,1,False)
        for h,r,off in ((1.027,.025,0),(.877,.023,.114)):
            q = toe+UP*h+face*off
            rods.stem(q,q-inside*.267,r,r,steel,14)
    site.put('Steel middle posts and corner grips',rods)['collider']='mesh'
    guard = site.put('Side panels and landing returns',panes)
    guard.visible_shadow = False
    guard['collider']='mesh'
    site.put('Glass edges and compression fittings',fittings)


def lights(site):
    # Two 36.98 m posts survive at the original stone shoes and line up with
    # Barber_Arrival's scrolls and octagonal lantern rings. No third or fourth
    # standard out at the stair head. Keep the pendant core within BarberFine.
    f = Form()
    iron,pewter,lens = (site.use('IBLC | '+k) for k in ('Lead','Pewter','Sconce'))
    for side in (-1,1):
        x,y = 36.98,Y+3.391*side
        for z,r,R,h,k in ((.38,.155,.105,.209,iron),(.589,.083,.069,1.423,iron),
                          (2.01,.085,.23,.158,pewter),(2.168,.208,.241,.441,lens),
                          (2.609,.29,.044,.217,iron),(2.826,.047,.019,.113,pewter)):
            f.stem((x,y,TOP+z),(x,y,TOP+z+h),r,R,k,8)
        for j in range(4):
            dx,dy=.218*sin(tau*j/4),.218*cos(tau*j/4)
            f.stem((x+dx,y+dy,90.15),(x+dx,y+dy,90.644),.019,.019,iron,10)
        site.block('Stone lantern pedestal',(x,y,88.672),(.569,.569,.681))
        site.lamps.append([x,y])
    f.stem((38.51,Y,91.09),(38.51,Y,91.376),.136,.166,lens,8)
    f.stem((38.51,Y,91.376),(38.51,Y,91.503),.219,.032,iron,8)
    # GardenLights recognises this phrase and builds light centroids from
    # the three IBLC Sconce volumes, including the original pendant.
    site.put('rails and lanterns',f)['collider']='mesh'


def build(scene):
    col=group(scene,'619 | IKB · Wraparound west steps',MODULE)
    col['reference']='UBC Studios July 2019 west and southwest. Philipp Niemeyer September 2022 landing.'
    site=RoadDetail(scene,col,(31.,Y,87.9),'Barber wrap | ',6843)
    flights(site)
    rails(site)
    lights(site)
    for name,eye,look,lens,source in (
            ('BarberReturn',(24.635,-24.686,88.04),(32.98,-21.419,87.771),24.815,S),
            ('BarberGallery',(31.23,-17.507,89.64),(34.725,-23.038,88.341),22.348,
             'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2673528%2C-123.2532006&heading=92&pitch=-12&fov=85')):
        ob=camera(col,name,eye,look,lens)
        ob.parent=site.frame
        ob['reference']=source
    return dict(cameras=VIEWS,lamps=site.lamps,risers=9,lanterns=2,
                meshes=sum(ob.type=='MESH' for ob in col.objects),
                colliders=sum('collider' in ob for ob in col.objects))
