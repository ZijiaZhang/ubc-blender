"""CEME north apron. Five original bicycles, in metres in the Garden frame."""
from math import atan2, cos, pi, sin, tau
from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior


MODULE = 'CivilBikes'
VIEWS = ('CivilCycles','CivilHedge')
UID = 'VBL10329'
SCANS = {}


# x, y, heading relative to the lane, wheelbase, outer radius, tyre section,
# seat height, bar height, pedal angle and style. Staggering the front wheels
# gives opposing handlebars room alongside the shorter, lower saddles.
ROW = (
    (39.46,-596.984,178.,.985,.319,.019,.812,.932,28.,'mixte'),
    (39.54,-597.475, -3.,1.087,.35,.027,.934,.976,142.,'trail'),
    (39.62,-597.966,181.,1.058,.345,.02,.894,1.026,80.,'commuter'),
    (39.56,-598.457,  2.,1.004,.339,.014,.94,.892,193.,'road'),
    (39.49,-598.948,178.,1.023,.337,.017,.873,.995,113.,'town'),
)


def build(scene):
    e = Exterior(scene,'634 | Applied Science Lane · cycles outside CEME',MODULE,UID,'CEBI',
                 'Civil and Mechanical Engineering 6250. Google 8sk0Mp8t16OWnm81CEH6Ww October 2018, UBC planting bed 2030 and driveway 134.',SCANS)
    paint = [e.paint(n,c,.298,.423) for n,c in (
        ('Lagoon',(.022,.316,.381)),('Night blue',(.013,.053,.132)),
        ('Pacific',(.019,.221,.335)),('Crimson',(.459,.019,.025)),
        ('Graphite',(.037,.043,.054)))]
    side = e.paint('Tyre wall',(.028,.031,.034),.702,.011)
    tread = e.paint('Tread and grips',(.013,.015,.017),.786,.021)
    leather = e.paint('Synthetic saddles',(.02,.015,.014),.439,.073)
    silver = e.paint('Brushed rims',(.518,.547,.573),.31,.758)
    wire = e.paint('Spokes',(.309,.331,.343),.317,.683)
    chain = e.paint('Oiled chain',(.076,.071,.061),.396,.567)
    amber = e.paint('Amber pedal reflectors',(.717,.245,.014),.274,.202)
    ruby = e.paint('Tail reflector',(.547,.012,.011),.216,.239)
    tyres = e.form('Tyres rims and mudguards')
    spokes = e.form('Crossed spokes and hubs')
    tubes = e.form('Forks frames and stays')
    gears = e.form('Cassettes chainsets and links')
    cockpit = e.form('Levers cables and grips')
    extras = e.form('Seats stands and carriers')

    def bike(data,colour):
        x,y,yaw,L,R,t,H,B,phi,kind = data
        flat = Matrix.Rotation(yaw*pi/180,3,'Z')
        offset = flat @ Vector((L*.5,0.,0.))
        low = e.ground(x-offset.x,y-offset.y)
        high = e.ground(x+offset.x,y+offset.y)
        pitch = atan2(high-low,L)
        # Contact line between the two tyres sets pitch. A small shared
        # lean toward the greenery makes room for the near-side stands.
        lean = .052 if yaw<90. else -.052
        turn = flat @ Matrix.Rotation(-pitch,3,'Y') @ Matrix.Rotation(lean,3,'X')
        centre = Vector((x,y,(low+high)*.5+.002))
        def q(u,v,h):
            return centre + turn @ Vector((u-L*.5,v,h))
        def rod(form,a,b,r,m,n=7,end=None):
            form.stem(q(*a),q(*b),r,r if end is None else end,m,n)
        def arc(form,pts,r,m,n=6):
            for a,b in zip(pts,pts[1:]): rod(form,a,b,r,m,n)
        def box(form,p,size,m): form.box(q(*p),size,m,turn)
        def ring(form,p,r,w,d,mat,N=40,K=6,angles=None):
            # Elliptical section swept around the axle. Retain a separate
            # machined rim, continuous round tyre and thin brake track.
            points,faces = [],[]
            x0,v0,z0 = p
            a,b = angles or (0.,tau)
            for i in range(N+int(angles is not None)):
                theta = a+(b-a)*i/N
                for j in range(K):
                    rr = r+w*cos(tau*j/K)
                    points.append(q(x0+rr*cos(theta),v0+d*sin(tau*j/K),z0+rr*sin(theta)))
                    if i<N:
                        k = ((i+1)%N if angles is None else i+1)*K
                        h = (j+1)%K
                        faces.append((i*K+j,i*K+h,k+h,k+j))
            form.add(points,faces,mat)

        for k,u in enumerate((0.,L)):
            axle = (u,0.,R)
            rim = R-2*t-.008
            ring(tyres,axle,R-t,t,t,side,48,10)
            ring(tyres,axle,R-.005,.006,.663*t,tread,48)
            ring(tyres,axle,rim,.012,.013 if kind!='trail' else .016,silver,44,8)
            rod(spokes,(u,-.083,R),(u,.083,R),.016,e.steel,10)
            for s in (-1,1):
                v = s*(.032 if u==0. and s<0 else .043)
                rod(spokes,(u,v-.004,R),(u,v+.004,R),.029,silver,12)
                rod(spokes,(u,s*.074,R),(u,s*.081,R),.013,wire,6)
                for j in range(12):
                    a = tau*(j+.25*(1+s))/12
                    b = a+(-.81 if j%2 else .81)
                    rod(spokes,(u+.026*cos(b),v,R+.026*sin(b)),
                        (u+(rim-.008)*cos(a),0.,R+(rim-.008)*sin(a)),.00156,wire,4)
                if kind=='trail':
                    for i in range(26):
                        a = tau*(i+.19*s)/26
                        rod(tyres,(u+(R-.01)*cos(a),.014*s,R+(R-.01)*sin(a)),
                            (u+(R-.004)*cos(a),.012*s,R+(R-.004)*sin(a)),.006,tread,5)
            a = phi*.021+k*1.8
            rod(spokes,(u+rim*cos(a),0.,R+rim*sin(a)),
                (u+(rim-.035)*cos(a),0.,R+(rim-.035)*sin(a)),.004,tread)
            if kind in ('commuter','town'):
                angles = (.923,3.043) if k else (.411,3.241)
                ring(tyres,axle,R+.027,.006,.03,e.steel,26,6,angles)
                for s in (-1,1):
                    v = s*.039
                    rod(tyres,(u,v,R),(u-.333,v,R+.145),.003,wire,5)
        thick = kind=='trail'
        seat = (.274,0.,H-.154)
        crank = (.422,0.,.294 if thick else .282)
        head = (L-.151,0.,B-.122)
        fork = (L-.105,0.,B-.282)
        rod(tubes,crank,seat,.018,colour,9)
        rod(tubes,crank,fork,.029 if thick else .022,colour,10,end=.021)
        rod(tubes,fork,head,.024,colour,9)
        if kind=='mixte':
            arc(tubes,[crank,(.533,0.,.403),(.718,0.,.544),head],.015,colour)
        else:
            start = (.345,0.,.514) if kind=='town' else seat
            rod(tubes,start,(head[0]+.009,0.,head[2]-.034),.016 if not thick else .021,colour,9)
        for s in (-1,1):
            rear = (0.,s*.066,R)
            rod(tubes,rear,seat,.011,colour)
            rod(tubes,rear,(crank[0],s*.022,crank[2]),.013,colour)
            crown = (fork[0],s*.048,fork[2]-.022)
            rod(tubes,fork,crown,.017,colour)
            toe = (L,s*.062,R)
            if thick:
                slider = (L-.046,s*.059,R+.169)
                rod(tubes,crown,slider,.014,silver)
                rod(tubes,slider,toe,.021,e.steel)
            else:
                rod(tubes,crown,toe,.016,colour,8,end=.01)
        rod(tubes,crank,(crank[0]+.115,0.,crank[2]+.094),.023,silver,9)
        rod(tubes,seat,(.239,0.,H-.029),.014,wire,9)
        rod(tubes,seat,(.27,0.,seat[2]+.016),.021,e.steel,9)

        # Open five-arm chainring, stepped cassette, two return idlers and
        # tangential chain runs. The chain sits outside the right seatstay.
        cx,_,cz = crank
        v = -.079
        F = .094 if kind=='road' else .083
        rod(gears,(cx,-.097,cz),(cx,.097,cz),.021,wire,10)
        for j,r in enumerate((.069,.058,.048,.039)):
            rod(gears,(0.,-.041-.01*j,R),(0.,-.047-.01*j,R),r,e.steel,14)
        rod(gears,(0.,-.076,R),(0.,-.082,R),.044,wire,16)
        ring(gears,(cx,v,cz),F-.005,.007,.004,silver,28)
        for j in range(5):
            a = tau*j/5
            end = (cx+(F-.008)*cos(a),v,cz+(F-.008)*sin(a))
            rod(gears,(cx,v,cz),end,.009,e.steel)
            rod(gears,end,(end[0],v-.009,end[2]),.005,silver,6)
        ring(gears,(cx,v,cz),F+.003,.004,.004,chain,17,5,(-1.71,1.48))
        ring(gears,(0.,v,R),.047,.004,.004,chain,14,5,(1.48,3.62))
        arc(gears,[(0.,v,R+.047),(cx+.008,v,cz+F+.003)],.0042,chain)
        arc(gears,[(-.041,v,R-.021),(-.018,v,R-.094),(.053,v,R-.15),
                   (cx-.011,v,cz-F-.003)],.0042,chain)
        for u,h in ((.001,R-.083),(.056,R-.132)):
            rod(gears,(u,v+.005,h),(u,v-.005,h),.019,e.steel,10)
        arc(gears,[(.0,-.092,R),(.001,-.092,R-.083),(.056,-.092,R-.132)],.009,wire)
        for s in (-1,1):
            a = pi*phi/180
            end = (cx+.165*s*cos(a),.096*s,cz+.165*s*sin(a))
            rod(gears,(cx,.096*s,cz),end,.013,silver,7,end=.01)
            rod(gears,end,(end[0],.168*s,end[2]),.008,e.steel)
            box(gears,(end[0],.142*s,end[2]),(.079,.083,.019),tread)
            for k in (-1,1):
                box(gears,(end[0]+k*.04,.143*s,end[2]),(.004,.057,.01),amber)

        # Closed saddle loft. The back shoulders taper to a narrow nose.
        points,faces = [],[]
        sections = ((.125,.036,.008),(.147,.074,.009),(.194,.082,.003),
                    (.248,.059,0.),(.301,.028,.001),(.362,.021,.004),(.378,.011,0.))
        for k,(u,w,dz) in enumerate(sections):
            for j in range(8):
                a = tau*j/8
                points.append(q(u,w*cos(a),H+dz+.023*sin(a)))
                if k:
                    a0 = (k-1)*8
                    b0 = a0+8
                    jj = (j+1)%8
                    faces.append((a0+j,a0+jj,b0+jj,b0+j))
        extras.add(points,faces+[tuple(reversed(range(8))),tuple(range(48,56))],leather)
        for s in (-1,1):
            rod(extras,(.185,.013*s,H-.018),(.296,.013*s,H-.018),.005,wire,5)
        box(extras,(.197,0.,H-.081),(.027,.067,.036),ruby)
        rod(extras,(.241,0.,H-.081),(.192,0.,H-.081),.012,e.steel)
        if kind in ('commuter','town'):
            top = 2*R+.089
            for s in (-1,1):
                for dx in (-.154,.089):
                    rod(extras,(0.,s*.074,R),(dx,s*.076,top),.006,wire)
                rod(extras,(-.209,s*.076,top),(.229,s*.048,top),.007,e.steel)
            for j in range(7):
                a = -.207+j*.055
                w = .076-.003*j
                rod(extras,(a,-w,top),(a,w,top),.005,e.steel,6)
            box(extras,(-.209,0.,top-.024),(.021,.106,.049),ruby)

        # Flat, swept city and dropped bars have different bends and
        # brake positions. Both cables wrap back towards the headset.
        neck = (head[0]-.018,0.,B-.029)
        stem = (head[0]+.055,0.,B)
        rod(cockpit,head,neck,.014,silver,8)
        rod(cockpit,neck,stem,.017,e.steel)
        bar = stem[0]
        for s in (-1,1):
            if kind=='road':
                arc(cockpit,[stem,(bar,.161*s,B),(bar+.091,.2*s,B-.011)],.012,e.steel)
                path = [(bar+.091+.059*sin(i*pi/9),.201*s,B-.07+.059*cos(i*pi/9)) for i in range(10)]
                arc(cockpit,path+[(bar-.025,.211*s,B-.13)],.014,tread)
                lever = (bar+.102,.2*s,B+.012)
                rod(cockpit,path[0],lever,.02,tread)
                rod(cockpit,lever,(bar+.165,.202*s,B-.106),.008,silver)
            else:
                sweep = .119 if kind in ('commuter','town','mixte') else .031
                reach = .299 if thick else .263
                lever = (bar-.029,s*.153,B+.038)
                tip = (bar-sweep,s*reach,B+.045)
                arc(cockpit,[stem,(bar,.084*s,B+.027),lever,tip],.011,silver,8)
                rod(cockpit,lever,tip,.016,tread,9)
                rod(cockpit,lever,(tip[0]+.078,tip[1]-.027*s,tip[2]-.044),.006,wire,6)
            line = []
            for j in range(11):
                k = j/10
                line.append((lever[0]*(1-k)+k*fork[0]+.157*sin(pi*k),
                             lever[1]*(1-k)+s*.021*k,
                             lever[2]*(1-k)+fork[2]*k-.032*sin(pi*k)))
            arc(cockpit,line,.0029,tread,5)
        if kind=='mixte':
            box(cockpit,(bar+.027,0.,B+.012),(.066,.052,.046),tread)
            box(cockpit,(bar+.062,0.,B+.012),(.008,.041,.032),e.white)

        foot = q(.212,-.191 if lean>0 else .191,0.)
        foot.z = e.ground(foot.x,foot.y)+.007
        extras.stem(q(.305,0.,.304),foot,.009,.006,e.steel,7)
        extras.stem(foot,foot+Vector((0.,0.,.024)),.013,.008,tread,8)
        # Keep the single contact proxy on the bicycle itself, clear of
        # the mapped entrance route. Do not bridge the gaps into the walk.
        e.box('Cycle '+kind,q(L*.5,0.,.453),(L+2*R,.302,.92),turn)

    for data,c in zip(ROW,paint):
        bike(data,c)
    e.stats['parked_bikes'] = len(ROW)
    e.stats['frame_types'] = [item[-1] for item in ROW]
    h = e.ground(39.56,-597.73)
    return e.finish(((VIEWS[0],38.248,-595.148,(39.525,-597.484,h+.616),34.),
                     (VIEWS[1],35.322,-596.303,(39.53,-598.014,h+.723),36.)))
