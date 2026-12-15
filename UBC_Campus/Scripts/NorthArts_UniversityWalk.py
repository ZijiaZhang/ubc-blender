"""Public edge of the café terrace at UBC Bookstore, v069. Pending user testing.
UBC Studios July 2019, landscape 2562, tree 1114. NorthArts_UniversityWalk.md.
"""
from math import sin, cos, atan2, pi, tau, hypot
from mathutils import Matrix, Vector
from NorthArts_Architecture import assembly, surfaces
from NorthArts_Detail import lettering


MODULE = "UniversityWalk"
VIEWS = ("UniversityWalkEast","UniversityWalkWest")
TAG = "UB walk | "
SCANS = surfaces(TAG,1.003)
UIDS = ("VBL10065",)


def build(scene):
    m = assembly(scene,TAG,MODULE,"618 | University Boulevard · Bookstore lawn corner",
                 "UBC lawn 2562, London plane 1114, café, UBC Studios July 2019 at three stations.",
                 UIDS,SCANS)
    iron,black,steel,silver = m.iron,m.black,m.steel,m.zinc
    bent = m.paint("Bent plate",(.112,.12,.132),.428,.472)
    slate = m.paint("Cabinet enamel",(.084,.091,.11),.532,.291)
    green = m.paint("Emerald",(.011,.247,.111),.43,.093)
    red = m.paint("Rear lens",(.454,.014,.009),.271,.031)
    chrome = m.paint("Polished rim",(.499,.54,.563),.241,.763)
    rubber = m.paint("Tyre",(.017,.016,.015),.862,0.)
    pale = m.paint("Ivory enamel",(.644,.644,.591),.341,.127)
    leather = m.paint("Saddle",(.034,.026,.024),.681,0.)
    oil = m.paint("Hub grease",(.078,.059,.045),.417,.428)
    g = m.g
    body,hardware,rack = m.core,m.trim,m.rail

    # Preserve the entire soft landscape panel, root point and 904 path.
    # The L-shaped retainer has a near-level cap on each straight run.
    def edge(x0,y0,x1,y1,pieces,wide):
        length = hypot(x1-x0,y1-y0)
        angle = atan2(y1-y0,x1-x0)
        p = m.face((x0+x1)/2,(y0+y1)/2,angle)
        top = (g(x0,y0)+g(x1,y1))*.5+.506
        for i in range(pieces):
            w = length/pieces
            u = (i-(pieces-1)*.5)*w
            p(body,u,0.,top-.451,w-.005,wide,.879,m.cast)
            p(m.cladding,u,0.,top-.024,w-.004,wide+.006,.049,m.edge)
            for s in (-1,1):
                for a in (-1,1):
                    hole = u+a*(w*.5-.157)
                    hardware.stem(p.point(hole,s*(wide*.5-.002),top-.291),
                                  p.point(hole,s*(wide*.5+.003),top-.291),.017,.017,m.base,10)
        return top

    edge(74.459,-298.003,87.422,-297.996,7,.125)
    edge(87.502,-298.049,87.501,-292.632,3,.149)

    # Three adjacent service doors face East Mall. Openings consist of two
    # round throats and a wide, downward-facing rectangular refuse flap.
    y0 = -297.073
    x0 = 87.987
    z0 = g(x0,y0)+.022
    def cylinder(p,u,d,z,r,thick,mat,n=16):
        hardware.stem(p.point(u,d,z),p.point(u,d+thick,z),r,r,mat,n)
    for k,(tone,label) in enumerate(((green,"Organics"),(silver,"Recycling"),(iron,"Garbage"))):
        y = y0+(k-1)*.652
        p = m.face(x0,y,pi*.5)
        p(body,0,0,z0+.59,.642,.684,1.162,slate)
        p(hardware,0,0,z0+.029,.61,.638,.083,black)
        p(hardware,0,0,z0+1.18,.648,.693,.039,bent)
        p(hardware,0,.344,z0+.431,.609,.026,.753,bent)
        for s in (-1,1):
            p(hardware,s*.309,.364,z0+.588,.024,.029,1.107,steel)
            for h in (.16,.756):
                p(hardware,s*.292,.378,z0+h,.031,.042,.091,silver)
                cylinder(p,s*.292,.398,z0+h,.008,.007,iron,8)
            p(hardware,s*.282,.353,z0+1.068,.033,.032,.182,iron)
            cylinder(p,s*.279,.374,z0+1.102,.017,.012,silver)
        # Rounded narrow punched slots backed by dark metal.
        for i in range(4):
            for j in range(5-(i%2)):
                u = .109*(j-2+.5*(i%2))
                z = z0+.159+i*.165
                p(hardware,u,.359,z,.026,.008,.101,black)
                for a in (-1,1):
                    cylinder(p,u,.355,z+.05*a,.013,.009,black,8)
        if k!=1:
            side = m.face(x0,y+(k-1)*.322,pi if k else 0.)
            for i in range(5):
                for j in range(5-(i%2)):
                    side(hardware,.115*(j-2+.5*(i%2)),.004,z0+.163+i*.169,.026,.009,.122,black)
            side(hardware,0,.007,z0+1.048,.648,.014,.168,tone)
        for z,h in ((.847,.161),(1.059,.183)):
            p(hardware,0,.365,z0+z,.514,.023,h,tone)
        if k==2:
            p(hardware,0,.381,z0+1.063,.302,.017,.134,black)
            p(hardware,0,.397,z0+.992,.339,.055,.021,steel)
            cylinder(p,-.166,.377,z0+.844,.058,.007,red,20)
            p(hardware,-.166,.387,z0+.845,.076,.01,.019,pale)
        else:
            cylinder(p,0,.378,z0+1.059,.079,.005,steel,24)
            cylinder(p,0,.383,z0+1.059,.069,.004,black,24)
        lettering(hardware,p,.051 if k==2 else 0.,.379,z0+.846,label,.054,pale if k!=1 else iron)

    # Two silver staple hoops, the one nearest the boulevard left open.
    for y in (-294.844,-293.911):
        x = 88.523
        z = g(x,y)+.006
        for d in (-.298,.298):
            body.stem((x+d,y,z-.073),(x+d,y,z+.51),.028,.028,silver,12)
            rack.stem((x+d,y,z-.043),(x+d,y,z+.029),.071,.071,steel,14)
            for j in range(3):
                u = x+d+.052*cos(j*tau/3)
                v = y+.052*sin(j*tau/3)
                rack.stem((u,v,z+.026),(u,v,z+.042),.009,.009,chrome,6)
        def point(i):
            return x+.298*cos(i*pi/18),y,z+.51+.298*sin(i*pi/18)
        for i in range(18):
            body.stem(point(i),point(i+1),.028,.028,silver,10)

    def bicycle(x,y,a,paint,winter):
        # The two tyre contact points control the pitch of the frame.
        wheelbase = 1.078 if winter else 1.025
        rot = Matrix.Rotation(a,3,"Z")
        front = rot@Vector((wheelbase,0.,0.))
        rear_z = g(x,y)+.012
        slope = (g(x+front.x,y+front.y)+.012-rear_z)/wheelbase
        def q(u,v,w):
            return Vector((x,y,rear_z+u*slope))+rot@Vector((u,v,w))
        def rod(start,end,r,key,solid=False,n=8):
            (body if solid else rack).stem(q(*start),q(*end),r,r,key,n)
        def circle(cx,cy,cz,r,tube,key,steps=36,sides=7):
            pts = []
            faces = []
            for i in range(steps):
                ang = tau*i/steps
                for j in range(sides):
                    t = tau*j/sides
                    radius = r+tube*cos(t)
                    pts.append(q(cx+radius*cos(ang),cy+tube*sin(t),cz+radius*sin(ang)))
                    u,v = i*sides,((i+1)%steps)*sides
                    a1 = (j+1)%sides
                    faces.append((u+j,u+a1,v+a1,v+j))
            rack.add(pts,faces,key)
        radius = .342 if winter else .336
        for u in (0.,wheelbase):
            r = .022 if winter else .017
            circle(u,0,radius,radius-r,r,rubber,48,9)
            circle(u,0,radius,radius-2*r-.009,.012,chrome,42)
            rod((u,-.09,radius),(u,.09,radius),.0195,steel)
            for s in (-1,1):
                rod((u,.044*s,radius),(u,.063*s,radius),.037,chrome)
                for i in range(14):
                    theta = (i+(s+1)*.25)*tau/14
                    d = radius-2*r-.013
                    rod((u+.033*cos(theta+.71*s),s*.048,radius+.033*sin(theta+.71*s)),
                        (u+d*cos(theta),0.,radius+d*sin(theta)),.00179,steel,n=5)
            if winter:
                for i in range(14):
                    def fender(j):
                        t = .415+j*.201
                        return (u+(radius+.02)*cos(t),0,radius+(radius+.02)*sin(t))
                    rod(fender(i),fender(i+1),.014,iron)

        crank = (.407,0,.282)
        seat = (.275,0,.797 if winter else .755)
        head = (wheelbase-.137,0,.748)
        fork = (wheelbase-.094,0,.591)
        rod(crank,seat,.019,paint,True)
        rod(crank,fork,.024,paint,True)
        rod(fork,head,.024,paint,True)
        rod(seat,head,.018,paint,True)
        for s in (-1,1):
            rear = (0.,s*.068,radius)
            rod(rear,seat,.011,paint)
            rod(rear,crank,.014,paint)
            rod(fork,(wheelbase,s*.068,radius),.015,chrome if winter else paint)
            rod((.407,.038*s,.282),(.407,.089*s,.282),.023,steel)
            rod((.407,.089*s,.282),(.407+.134*s,.089*s,.282-.085*s),.013,chrome)
            rack.box(q(.407+s*.134,.143*s,.282-.085*s),(.089,.093,.022),black,rot)
        rod((0,-.063,radius),(0,-.084,radius),.065,oil)
        circle(.407,-.063,.282,.092,.008,steel,26)
        for j in range(5):
            t = tau*j/5
            rod((.407,-.063,.282),(.407+.089*cos(t),-.063,.282+.089*sin(t)),.01,steel)
        for s in (-1,1):
            rod((0,-.066,radius+s*.065),(.407,-.066,.282+s*.092),.005,oil)
        rod(seat,(.239,0,.916),.015,chrome)
        for j in range(7):
            u = .145+j*.035
            rack.box(q(u,0,.931+.007*cos(1.19*j)),(.039,.142-.017*j,.041),leather,rot)
        rod((.239,0,.842),(.193,0,.842),.025,black)
        rod((.184,0,.842),(.195,0,.842),.031,red)
        stem = (wheelbase-.092,0,1.011 if winter else .932)
        rod(head,(wheelbase-.18,0,stem[2]-.06),.017,steel)
        rod((wheelbase-.18,0,stem[2]-.06),stem,.017,chrome)
        for s in (-1,1):
            tip = (stem[0]-.067,s*.295,stem[2]+.035)
            rod(stem,tip,.012,chrome)
            rod((stem[0]-.043,s*.201,stem[2]+.025),tip,.016,rubber)
            rod((stem[0]-.041,s*.185,stem[2]+.024),(stem[0]+.02,s*.249,stem[2]-.018),.007,steel)
            previous = (stem[0]-.026,s*.163,stem[2]+.022)
            for j in range(1,10):
                t = j/9
                end = (stem[0]+.11*sin(pi*t)-.029*(1-t),s*(.163-.139*t),
                       stem[2]*(1-t)+t*.681+.067*sin(pi*t))
                rod(previous,end,.0036,black,n=5)
                previous = end
        # A short dark U-lock links the top rail to the hoop.
        v = -.166 if winter else .15
        for i in range(12):
            def lock(j):
                t = j*tau/12
                return (.516,v+.204*cos(t),.776+.093*sin(t))
            rod(lock(i),lock(i+1),.008,black)

    bicycle(89.115,-294.586,pi+.048,pale,True)
    bicycle(89.218,-295.224,pi-.153,iron,False)

    # Shallow cast access plates and the small square drain on the public
    # approach. Match individual ribs to the local TIN slope.
    for x,y,r in ((89.585,-297.497,.244),(90.089,-304.327,.233)):
        z = g(x,y)+(.029 if y < -298.09 else .014)
        normal = Vector((2*(g(x-.25,y)-g(x+.25,y)),2*(g(x,y-.25)-g(x,y+.25)),1.)).normalized()
        rot = normal.to_track_quat('Z','Y').to_matrix()
        p = Vector((x,y,z))
        for a,b,w,mat in ((-.047,0,r,iron),(0,.004,r-.013,oil),(.004,.007,r-.023,bent)):
            rack.stem(p+a*normal,p+b*normal,w,w,mat,32)
        for i in range(-6,7):
            width = 2*((r-.047)**2-(i*.028)**2)**.5
            rack.box(p+rot@Vector((0,i*.028,.008)),(width,.009,.003),steel,rot)
    x,y = 88.264,-298.665
    z = g(x,y)+.028
    rack.box((x,y,z-.017),(.223,.226,.034),black)
    for j in range(8):
        rack.box((x-.096+j*.0274,y,z+.002),(.013,.221,.005),steel)

    stats = m.publish(((VIEWS[0],95.048,-291.888,(87.981,-297.08,87.701),25.5),
                       (VIEWS[1],79.079,-290.203,(88.353,-294.43,87.738),24.0)))
    stats.update(bicycles=2,sorting_units=3,hoops=2,landscape=2562)
    return stats
