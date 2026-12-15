"""MacIsaac Health Building and the UBC marker. Additive, pending testing."""
from math import sin,cos,pi
from UniversityStudies_Focal import Boulevard,SCANS
from UniversityStudies_Gateway import PLAN,GROUND


def strip(f,P,z,outer,inner,depth,material):
    # Joined front, rear, inside and outside returns. A signed area
    # check keeps the front normal facing the incoming boulevard.
    ring=outer+inner[::-1]
    if sum(x*b-a*y for (x,y),(a,b) in zip(ring,ring[1:]+ring[:1]))<0.:
        outer,inner=inner,outer
    verts=[]
    faces=[]
    for i,points in enumerate(zip(outer,inner)):
        for d in (depth*.5,-depth*.5):
            for x,h in points:verts.append(P(x,d,z+h))
        a=i*4
        if i:
            b=a-4
            faces.extend(((b,a,a+1,b+1),(a+2,b+2,b+3,a+3),
                          (a,b,b+2,a+2),(b+1,a+1,a+3,b+3)))
    faces.extend(((0,1,3,2),(a+1,a,a+2,a+3)))
    f.add(verts,faces,material)


def marker(s,x,y):
    from Maquette import Form
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    steel=s.paint('Satin steel',(.599,.617,.647),.318,.881)
    plinth=s.paint('Patinated base',(.049,.043,.038),.551,.283)
    letters,base,tiles=Form(),Form(),Form()
    _,P,B,R=s.edge((x,y),(x+.139,y+.991))
    ground=s.grade(x,y)
    z=ground+.502
    B(base,-.121,-.128,z-.471,4.456,.433,.918,plinth)
    B(base,-.121,-.128,z-.013,4.474,.445,.027,coal)
    for side in (-1.,1.):
        B(base,-.121,-.128+side*.219,ground+.109,4.411,.016,.025,drip)
    # U has uninterrupted double-radius lower returns.
    theta=[pi+i*pi/38 for i in range(39)]
    outer=[(-2.787,2.038)]+[(-1.942+.845*cos(q),.834+.844*sin(q)) for q in theta]+[(-1.097,2.038)]
    inner=[(-2.343,2.038)]+[(-1.942+.401*cos(q),.836+.446*sin(q)) for q in theta]+[(-1.541,2.038)]
    strip(letters,P,z,outer,inner,.447,steel)
    # B has a smaller counter in its upper half. Weld at the straight
    # vertical return. The narrow waist band is split across the bowls.
    B(letters,-.672,0.,z+1.019,.443,.386,2.038,steel)
    for mid,rx,ry in ((1.549,.626,.489),(.53,.686,.53)):
        outer=[(-.45,mid-ry)]
        inner=[(-.45,mid-ry+.29)]
        for i in range(33):
            q=-pi*.5+i*pi/32
            outer.append((.041+rx*cos(q),mid+ry*sin(q)))
            inner.append((.007+(rx-.383)*cos(q),mid+(ry-.332)*sin(q)))
        outer.append((-.45,mid+ry))
        inner.append((-.45,mid+ry-.301))
        strip(letters,P,z,outer,inner,.447,steel)
    angles=[.291*pi+i*1.418*pi/48 for i in range(49)]
    outer=[(1.927+1.008*cos(q),1.018+1.051*sin(q)) for q in angles]
    inner=[(1.934+.582*cos(q),1.018+.674*sin(q)) for q in angles]
    strip(letters,P,z,outer,inner,.447,steel)
    s.put('Satin steel welcome letters',letters,False,.009)
    s.put('Bronze plinth',base,False,.008)
    s.proxy('Welcome letters',P(-.082,0.,ground+1.317),(5.313,.421,2.667),R)
    s.proxy('Plinth',P(0.,0.,ground+.275),(4.897,.601,.605),R)
    for i in range(17):
        for j in range(10):
            pts=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                u=(i+a-8.5)*.396+.004*(1.-2*a)
                d=(j+b-1)*.393+.004*(1.-2*b)
                xx,yy=P(u,d,0.).xy
                pts.append((xx,yy,s.grade(xx,yy)+.022))
            tiles.add(pts,[(0,2,1),(0,3,2)],pearl if j==4 else s.rng.choice((band,cast,pave,pave)))
    for u in (-2.717,-.919,.917,2.722):
        xx,yy=P(u,1.341,0.).xy
        g=s.grade(xx,yy)
        for rad,h,m in ((.128,.027,s.zinc),(.096,.033,s.opal)):
            tiles.stem((xx,yy,g-.019),(xx,yy,g+h),rad,rad,m,24)
    s.put('Marker pavers and flush lights',tiles)
    return P


def health(s):
    from Maquette import Form
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    seals,ceramic,landing,guards=Form(),Form(),Form(),Form()
    shadow=s.paint('Shadow gasket',(.045,.047,.044),.439,.052)
    weather=s.paint('Rain-stained tile',(.442,.433,.422),.713,.042)
    for i in (6,9):
        L,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        dx=(L-.461)/12
        # Small V-joints and ceramic course changes on either side
        # of each already-built reveal. Keep all glass unobstructed.
        for bay in range(12):
            c=.231+dx*(bay+.5)
            for k,(lo,hi) in enumerate(((95.634,103.456),(104.034,107.663),(108.257,111.893),
                                         (112.486,116.121),(116.734,121.361))):
                wide=(bay>=6) if k<2 else (bay<6)
                opening=dx*(.692 if wide else .424)
                for side in (-1.,1.):
                    x=c+side*(dx+opening)*.25
                    width=(dx-opening)*.5-.018
                    for row in range(1,8 if k==0 else 4):
                        z=lo+row*(hi-lo)/(8 if k==0 else 4)
                        B(ceramic,x,.311,z,width,.009,.013,band)
                    B(ceramic,x,.311,(lo+hi)*.5,.013,.014,hi-lo,mortar)
                    B(seals,c+side*(opening*.5-.084),.158,(lo+hi)*.5,.025,.013,hi-lo-.154,shadow)
                    if k==0 or bay%3==0:
                        w=width*.153
                        ceramic.add([P(x-w,.311,hi-.054),P(x+w,.311,hi-.054),
                                     P(x+w*.184,.311,hi-s.rng.uniform(.104,.327))],[(2,1,0)],weather)
        if i==6:
            for q in range(11):
                B(guards,(q+.5)*L/11,-.577,122.563,.044,.054,.991,s.zinc)
            B(guards,L*.5,-.577,123.049,L,.069,.059,s.zinc)
        for q in range(24):
            B(landing,(q+.5)*L/24,-1.012,95.25,.031,1.727,.031,teak)
    for i in (3,4,5,6,7):
        L,P,B,R=s.edge(GROUND[i],GROUND[(i+1)%len(GROUND)])
        n=max(1,round(L/1.436))
        for j in range(n):
            c=(j+.5)*L/n
            g=s.grade(*P(c,.267,0.).xy)
            for k in range(3):
                B(seals,c,.149,g+1.432+k*.073,L/n-.103,.009,.018,pearl)
            B(seals,c,.173,g+.151,L/n-.046,.052,.047,drip)
    for x,y,dx,dy in ((426.2,-338.28,1.,0.),(451.86,-295.73,0.,1.),(401.04,-297.2,0.,-1.)):
        _,P,B,R=s.edge((x,y),(x+dx,y+dy))
        g=s.grade(x,y)+.026
        for side in (-1.,1.):
            B(landing,side*.567,.405,g+.173,1.047,.033,.174,s.zinc)
            B(landing,side*.567,.405,g+2.27,1.055,.031,.047,shadow)
            B(landing,side*.567,.41,g+1.326,1.018,.021,.034,pearl)
            for z in (.291,1.248,2.173):
                B(landing,side*1.078,.452,g+z,.054,.049,.113,s.al)
        B(landing,0.,.401,g+.029,2.285,.211,.047,s.zinc)
    s.put('Ceramic seams and runoff',ceramic)
    s.put('Perimeter gaskets and glazing stripes',seals)
    s.put('Entry trim and soffit boards',landing)
    s.put('Roof guard rails',guards)


def build(scene):
    s=Boulevard(scene,'Gateway approach','468 | University Boulevard · UBC marker',
                'GatewayDetailMall','VBL10442',(0.,0.),(1.,0.))
    s.col['sources']='UBC hardscape 370, lawn 4300, trees 1695 and 7661, Perkins&Will facade detail and 2026 imagery'
    s.col['status']='Additive, pending testing'
    health(s)
    P=marker(s,444.822,-374.116)
    g=s.grade(444.822,-374.116)
    s.view('GatewayDetailEntry',453.338,-377.092,P(-.118,0.,g+1.418),32)
    s.view('GatewayDetailCourt',438.447,-353.988,(426.227,-338.816,95.118),23)
    return s.finish()
