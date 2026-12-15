"""Five parked share bikes on the existing Orchard Commons dock.

Garden stations follow StreetStudies_Orchard. Positions and occupancy
are estimated. See ThunderbirdHomes_OrchardBikes.md for sources.
"""
from math import atan2, cos, pi, sin, tau
import bpy
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import Grade, camera, group
import Garden_Materials as gm


MODULE = 'OrchardBikes'
VIEWS = ('OrchardDocks','OrchardBikesSide')
# One-based positions, seat offsets, crank angles, yaw and frame variation.
STATIONS = ((3,.028,1.237,.008,False),(4,-.032,2.752,-.016,True),
            (9,.001,.52,.013,False),(15,.063,3.77,-.011,False),
            (21,-.018,4.188,.017,True))
RUBBER,RED,LACQUER,FRAME,HUB,REFLECTOR,PLASTIC = (
    'ob_tyres','ob_red','ob_coat','ob_silver','ob_hub','ob_refl','ob_mould')
DARK,ALU,WHITE,AMBER = 'ob_iron','ob_rim','ob_flash','ob_amber'
ROW = -812.943
SIGN = -1.
WB = 1.074
R = .332


def palette():
    for k,label in ((DARK,'Street | Graphite'),(ALU,'Garden | Aluminium'),
                    (WHITE,'Southern | Ivory enamel'),(AMBER,'Agricultural | Ochre cap')):
        gm.materials[k] = bpy.data.materials[label]
        gm.meters[k] = 1.
    for k,label,rgb,rough,metal in (
        (RUBBER,'Tyre',(.011,.014,.017),.792,.023),
        (RED,'Skirt',(.589,.015,.022),.347,.183),
        (LACQUER,'Cast alloy',(.182,.179,.175),.345,.538),
        (FRAME,'Brushed frame',(.401,.417,.417),.311,.587),
        (HUB,'Bright alloy',(.586,.614,.629),.242,.687),
        (REFLECTOR,'Rear lens',(.712,.021,.014),.178,.169),
        (PLASTIC,'Basket',(.026,.029,.033),.511,.091)):
        gm.basic(k,rgb,rough,metal,'Orchard share | '+label)


class Share:
    def __init__(self,ground,slot,lift,phase,yaw,electric,wheels,body):
        self.wheels,self.f = wheels,body
        self.lift,self.phase,self.electric = lift,phase,electric
        self.paint = LACQUER if electric else FRAME
        x = -239.097+(slot-1)*.672
        # Keep the existing solid receiver. The front wheel rests on
        # the metal strip beside it, captured by a short side bracket.
        self.turn = yaw+(pi if SIGN<0 else 0.)
        heading = Matrix.Rotation(self.turn,3,'Z')
        z = ground(x,ROW)+.1025
        self.front = Vector((x+.231,ROW,z+R))
        back = self.front+heading@Vector((0.,WB,0.))
        # The dated paving is narrower here than the current bike line.
        # Narrow support strips are confined to occupied bays.
        for j in range(4):
            l,r = .217+j*.268,.217+(j+1)*.268
            vertices = []
            for h in (-.017,.024):
                for u,v in ((-.083,l),(.083,l),(.083,r),(-.083,r)):
                    q = self.front+heading@Vector((u,v,0.))
                    vertices.append((q.x,q.y,ground(q.x,q.y)+h))
            body.add(vertices,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),
                               (2,3,7,6),(3,0,4,7)],DARK)
        rear_z = ground(back.x,back.y)+.024
        # Pitch the entire bicycle between the plate and paving. Spokes,
        # tyres and frame stay rigid. Local y increases towards the saddle.
        slope = atan2(rear_z-z,WB)
        self.rot = heading@Matrix.Rotation(slope,3,'X')
        socket = Vector((x,ROW,z+.687))
        stop = self.p(0.,.097,.787)
        body.stem(socket,stop,.034,.031,DARK,8)
        body.stem(stop,self.p(0.,.117,.84),.047,.042,FRAME,8)
        self.wheel(0.,True)
        self.wheel(WB,False)
        self.chassis()
        self.basket()
        self.rear_guard()

    def p(self,x,y,z):
        return self.front+self.rot@Vector((x,y,z-R))

    def rod(self,a,b,r,k,n=7,taper=None):
        self.f.stem(self.p(*a),self.p(*b),r,taper if taper else r,k,n)

    def box(self,at,size,k):
        self.f.box(self.p(*at),size,k,self.rot)

    def wheel(self,y,front):
        # Continuous shared-vertex rings instead of a cylinder per rim chord.
        def ring(profile,key):
            pts,faces = [],[]
            count = len(profile)
            for i in range(28):
                a = i*tau/28.
                for j,(u,r) in enumerate(profile):
                    pts.append(self.p(u,y+r*cos(a),R+r*sin(a)))
                    p = i*count+j
                    q = i*count+(j+1)%count
                    faces.append((p,(p+count)%(28*count),(q+count)%(28*count),q))
            self.wheels.add(pts,faces,key)
        ring(((-.019,.295),(-.023,.311),(-.016,.328),(0.,R),
              (.016,.328),(.023,.311),(.019,.295)),RUBBER)
        ring(((-.014,.278),(-.017,.298),(.017,.298),(.014,.278)),HUB)
        hub = .057 if front and self.electric else .038
        self.wheels.stem(self.p(-.055,y,R),self.p(.055,y,R),hub,hub,FRAME,12)
        for i in range(16):
            a = tau*i/16.
            s = (-1 if i%2 else 1)
            q = self.p(0.,y+.282*cos(a),R+.282*sin(a))
            v = self.p(s*.031,y+hub*.76*cos(a+s*.887),R+hub*.76*sin(a+s*.887))
            self.wheels.stem(v,q,.00182,.00182,ALU,3)
        if not front:
            self.box((0.,y+.203,R-.117),(.013,.032,.075),AMBER)

    def chassis(self):
        k = self.paint
        bb = (0.,.636,.306)
        seat = (0.,.783,.705)
        head = (0.,.092,.704)
        # Low step with a continuous down tube and silver or graphite castings.
        for a,b,r,t in ((bb,(0.,.425,.346),.067,.052),
                        ((0.,.425,.346),(0.,.319,.404),.052,.058),
                        ((0.,.319,.404),head,.058,.066),
                        (head,(0.,.139,.865),.065,.049),
                        (bb,seat,.049,.031)):
            self.rod(a,b,r,k,9,t)
        self.rod((0.,.24,.508),(0.,.143,.637),.067,RED,9)
        self.rod((0.,.139,.837),(0.,.153,1.023),.033,HUB)
        for s in (-1,1):
            axle = (s*.059,WB,R)
            self.rod((s*.051,0.,R),(s*.044,.055,.616),.015,k,7,.022)
            self.rod((s*.044,.055,.616),head,.022,k)
            self.rod(axle,(s*.061,.625,.319),.022,k)
            self.rod(axle,(s*.032,.793,.697),.016,k)
            self.rod((s*.058,WB,R),(s*.075,WB,R),.023,HUB)
            self.rod((s*.054,0.,R),(s*.064,0.,R),.018,HUB)
        # Seatpost, clamp and swept saddle. Raised shoulder at back.
        lift = self.lift
        self.rod(seat,(0.,.846,.916+lift),.023,HUB)
        self.rod((0.,.777,.688),(0.,.79,.721),.037,PLASTIC,9)
        self.rod((0.,.821,.883+lift),(0.,.868,.918+lift),.037,DARK)
        profiles = ((.684,.022,.918),(.781,.038,.927),(.853,.078,.928),
                    (.909,.091,.939),(.947,.064,.953))
        pts,faces = [],[]
        for j,(v,w,h) in enumerate(profiles):
            for u,d in ((-w*.72,-.024),(-w,.004),(-w*.76,.023),
                        (w*.76,.023),(w,.004),(w*.72,-.024)):
                pts.append(self.p(u,v,h+lift+d))
            if j:
                for i in range(6):
                    a,b = 6*j+i,6*j+(i+1)%6
                    faces.append((a-6,b-6,b,a))
        faces.extend([(5,4,3,2,1,0),(24,25,26,27,28,29)])
        self.f.add(pts,faces,PLASTIC)
        # Offset pedals and protected drive housing.
        self.rod((-.092,.636,.306),(.094,.636,.306),.082,k,12)
        self.rod((.081,.633,.306),(.081,WB,R),.069,RED,8,.052)
        for sign in (-1,1):
            y = .636+.142*sign*cos(self.phase)
            z = .306+.142*sign*sin(self.phase)
            self.rod((.094*sign,.636,.306),(.094*sign,y,z),.016,DARK,6,.012)
            self.box((.139*sign,y,z),(.092,.075,.026),PLASTIC)
            self.box((.139*sign,y+.038,z),(.059,.005,.015),AMBER)
        # Swept silver handlebar, brake levers and rubber grips.
        self.box((0.,.153,1.035),(.128,.094,.058),DARK)
        self.box((0.,.156,1.066),(.089,.072,.008),PLASTIC)
        for s in (-1,1):
            self.rod((0.,.15,1.044),(s*.153,.163,1.075),.014,HUB)
            self.rod((s*.153,.163,1.075),(s*.28,.214,1.07),.019,RUBBER)
            self.rod((s*.146,.159,1.073),(s*.182,.121,1.052),.011,DARK)
            self.rod((s*.182,.121,1.052),(s*.249,.144,1.039),.007,HUB,6)
            self.rod((s*.146,.156,1.066),(s*.14,.056,.849),.004,PLASTIC,5)
        self.rod((0.,.047,.756),(0.,-.054,.756),.04,PLASTIC,10)
        self.rod((0.,-.055,.756),(0.,-.067,.756),.034,WHITE,10)

    def basket(self):
        # Tapered open basket with broad red graphic panels.
        self.box((0.,-.051,.87),(.253,.193,.022),PLASTIC)
        for side in (-1,1):
            a = side*.124
            b = side*.166
            self.rod((a,-.144,.867),(b,-.184,1.099),.016,PLASTIC)
            self.rod((a,.041,.868),(b,.068,1.019),.015,PLASTIC)
            self.rod((b,-.184,1.099),(b,.068,1.019),.016,PLASTIC)
            self.rod((a,.041,.868),(0.,.125,.855),.017,DARK)
            self.f.add([self.p(a,-.144,.866),self.p(a,.041,.866),
                        self.p(b,.068,1.022),self.p(b,-.184,1.103)],
                       [(0,1,2,3) if side==1 else (3,2,1,0)],RED)
            self.rod((side*.139,.011,.935),(side*.145,-.109,.967),.008,WHITE,6)
        self.rod((-.166,-.184,1.099),(.166,-.184,1.099),.015,PLASTIC)
        self.rod((-.165,.068,1.019),(.165,.068,1.019),.014,PLASTIC)
        self.f.add([self.p(-.124,-.144,.866),self.p(.124,-.144,.866),
                    self.p(.165,-.184,1.098),self.p(-.165,-.184,1.098)],
                   [(0,1,2,3)],RED)
        self.rod((-.098,-.159,.925),(.098,-.159,.925),.013,PLASTIC,6)
        for u in (-.054,.054):
            self.rod((u,-.195,1.056),(u,-.169,.942),.006,DARK,5)
        for u in (-.102,-.066,-.033,0.,.033,.066,.102):
            self.rod((u,.04,.868),(u,.066,1.018),.005,DARK,5)

    def rear_guard(self):
        # Arched wheel skirt with a narrow painted lip and red rear lens.
        rim,inner,top = [],[],[]
        for i in range(15):
            a = .512+(pi-.512)*i/14.
            t = i/14.
            for side in (-1,1):
                x = side*.049
                out = self.p(x,WB+.372*cos(a),R+.372*sin(a))
                edge = self.p(x,WB+.353*cos(a),R+.353*sin(a))
                # A rear cutaway gives the characteristic crescent profile.
                y = WB+.353*cos(a)+.064*sin(t*pi)
                z = R+.353*sin(a)-.013-.193*sin(t*pi)
                rim.extend((out,edge))
                inner.extend((edge,self.p(x,y,z)))
                top.append(out)
        faces = []
        for i in range(14):
            k = i*4
            faces.extend(((k,k+1,k+5,k+4),(k+2,k+6,k+7,k+3)))
        self.f.add(rim,faces,self.paint)
        self.f.add(inner,faces,RED)
        self.f.add(top,[(j,j+2,j+3,j+1) for j in range(0,28,2)],self.paint)
        self.box((0.,WB+.322,R+.182),(.086,.042,.063),PLASTIC)
        self.box((0.,WB+.347,R+.182),(.063,.014,.037),REFLECTOR)
        for s in (-1,1):
            self.rod((s*.052,.959,.599),(s*.052,1.093,.621),.008,WHITE,6)
            self.rod((s*.049,1.197,.623),(s*.049,1.245,.652),.007,WHITE,6)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    col = group(scene,'635 | Orchard Commons · occupied bike-share docks',MODULE)
    col['sources'] = ('OrchardWalk, UBC hardscape 859 and route 884, '
                      'August 2024 UZVWu3cBzU2GBVBidREAiQ, UBC Planning and Mobi.')
    col['occupancy'] = 'Five of 23 positions. Inferred temporary occupancy.'
    grade = Grade(scene)
    def ground(x,y):
        return grade(*(frame.matrix_world@Vector((x,y,0.))).xy)
    palette()
    wheels,body = Form(),Form()
    for spec in STATIONS:
        bike = Share(ground,*spec,wheels,body)
        ob = bpy.data.objects.new('Orchard | Parked cycle '+str(spec[0]),None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = bike.p(0.,.791,.514)
        ob.rotation_euler.z = bike.turn
        ob.empty_display_size = .046
        ob['collider'] = 'box'
        ob['size_m'] = [.306,1.192,.943]
    for f,title in ((wheels,'Wheelsets'),(body,'Baskets and low frames')):
        obj = gm.asset(col,'Orchard | '+title,f,0.,(-231.428,-813.454,87.41))
        obj.parent = frame
        obj['status'] = 'Inferred bike-share occupancy. Pending user testing.'
    for name,eye,aim,h,lens in (
        (VIEWS[0],(-241.771,-811.266),(-235.804,-813.277),.701,31.423),
        (VIEWS[1],(-228.036,-815.379),(-229.485,-813.625),.623,21.213)):
        camera(col,name,(*eye,ground(*eye)+1.648),
               (*aim,ground(*aim)+h),lens).parent = frame
    bpy.context.view_layer.update()
    return dict(cameras=list(VIEWS),walks=[],bicycles=len(STATIONS),
                slots=[s[0] for s in STATIONS],inferred=True,meshes=2)
