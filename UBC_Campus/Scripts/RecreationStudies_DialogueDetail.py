"""IRSC public exterior. Fine profiles on the earlier Library Garden envelope.

All coordinates use the original 1985 Learners' Walk frame and roof planes.
Retain the existing 12 architectural objects and the threshold study.
"""
from math import ceil, sin, cos, tau
from mathutils import Vector
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from Real_IRSC import _pts, _triangles, _soffit


MODULE='DialogueDetail'
VIEWS=('DialogueGlass','DialogueCladding')
SCANS=scan_table('Dialogue detail')


def height(w,u,d=.0):
    return _soffit(*w.p(d,u,0).xy)


def cedar(s):
    # Narrow shadow returns and weathered long checks on the existing boards.
    # Leave the original faces and variation in board projection readable.
    ash=[s.basic('Char grain '+str(i),(.031*t,.030*t,.029*t),.877)
         for i,t in enumerate((.33,.51,.648,1.632,2.131))]
    panels,checks=Form(),Form()
    r=s.rng
    for a,b in (((-11.04,-39.17),(-11.04,-32.74)),((-11.04,-32.74),(-13.45,-32.74)),
                ((-20.91,-39.17),(-11.04,-39.17)),((-34.09,-39.17),(-32.69,-39.17)),
                ((-38.87,-27.47),(-38.87,-29.67)),((-38.87,-29.67),(-36.47,-29.67))):
        w=Run(a,b)
        n=round(w.length/.139)
        t=w.length/n
        for j in range(n+1):
            u=t*j
            high=height(w,u,.043)-.012
            if j%2==0 or j==n:
                w.box(panels,.031,u,(84.527+high)/2,.034,.014,high-84.527,s.carbon)
                w.box(panels,.046,u+.008,(84.55+high)/2,.009,.007,high-84.55,ash[3])
                s.stats['char_returns']+=1
            if j==n:
                continue
            # Dull tapering fissures, with short light-catching edges.
            for _ in range(r.randint(6,11)):
                x=u+r.uniform(.014,t-.014)
                h=r.uniform(84.619,high-.14)
                length=min(high-h-.052,r.uniform(.054,.764))
                drift=r.uniform(-.003,.003)
                dx=r.uniform(.001,.004)
                p=w.p(.0405,x,h)
                q=w.p(.0412,x+dx,h+.281*length)
                v=w.p(.0414,x+drift,h+length)
                e=w.p(.0409,x-dx*.41,h+.641*length)
                checks.add((p,q,v,e),[(0,1,2),(2,3,0)],r.choice(ash))
            a0,b0=height(w,u,.038),height(w,u+t,.038)
            s.beam(w.p(.039,u,a0-.024),w.p(.039,u+t,b0-.024),.024,.046,s.carbon,panels)
        for d,z,dep,h,k in ((.018,84.542,.078,.074,s.carbon),(.05,84.576,.035,.024,s.metal),
                            (.041,84.506,.112,.011,s.dark)):
            w.box(panels,d,w.length/2,z,dep,w.length+.013,h,k)
    s.put(panels,'Cedar returns and bottom flashing',.001)
    s.put(checks,'Irregular surface checks')


def glazing(s):
    stops,sashes=Form(),Form()
    # Retain the 62 mm parent extrusions. The exposed pressure cap is the
    # narrower two-inch strip described by the envelope supplier.
    def curtain(a,b,bottom,n,vents=(),doors=(),level=None):
        w=Run(a,b)
        dx=w.length/n
        def head(u):
            return level if level is not None else height(w,u,.068)
        for i in range(n+1):
            u=i*dx
            z=head(u)-.066
            w.box(stops,.079,u,(z+bottom+.078)/2,.019,.0508,z-bottom-.078,s.metal)
            for sign in (-1,1):
                t=u+sign*.035
                if not .0<t<w.length:
                    continue
                w.box(stops,.024,t,(z+bottom+.074)/2,.015,.009,z-bottom-.074,s.carbon)
                w.box(stops,.069,u+sign*.028,(z+bottom+.085)/2,.017,.006,z-bottom-.085,s.dark)
            if i==n:
                continue
            q=u+dx
            for h,d,wide,tall,k in ((.078,.087,.023,.052,s.metal),(.124,.035,.016,.012,s.carbon)):
                s.beam(w.p(d,u,head(u)-h),w.p(d,q,head(q)-h),wide,tall,k,stops)
            if i not in doors:
                w.box(stops,.095,u+dx/2,bottom+.063,.035,dx-.012,.042,s.metal)
                w.box(stops,.061,u+dx/2,bottom+.098,.095,dx-.031,.019,s.carbon)
            if i not in vents:
                continue
            # Nested black vent reveal and the exposed cap within the old sash.
            for x in (u+.078,q-.078):
                w.box(sashes,.084,x,85.35,.061,.029,.473,s.metal)
                w.box(sashes,.051,x,85.35,.031,.046,.487,s.carbon)
            for h in (85.134,85.563):
                w.box(sashes,.089,u+dx/2,h,.061,dx-.148,.037,s.metal)
                w.box(sashes,.118,u+dx/2,h+.013,.007,dx-.152,.006,s.dark)
            w.box(sashes,.116,u+dx/2,85.075,.067,dx-.073,.027,s.metal)
            s.stats['inset_vents']+=1
        s.stats['glazed_bays']+=n
    # North elevations run east to west, so the numbered panels are reversed.
    curtain((-34.29,-24.985),(-38.87,-24.985),84.5,3,(1,))
    curtain((-25.61,-24.985),(-33.79,-24.985),84.5,5,(1,3))
    curtain((-38.87,-24.98),(-38.87,-27.47),84.5,2)
    curtain((-25.61,-27.46),(-25.61,-24.98),84.5,2)
    curtain((-30.8,-27.47),(-38.82,-27.47),80.6,6,doors=(1,2),level=84.02)
    curtain((-25.61,-27.47),(-30.8,-27.47),80.6,4,level=84.02)
    curtain((-13.45,-27.47),(-25.61,-27.47),80.6,10)
    curtain((-13.45,-32.74),(-13.45,-27.47),84.5,5,doors=(2,3))
    curtain((-32.69,-39.17),(-20.91,-39.17),84.5,8,(0,2,4,6))
    curtain((-36.47,-39.17),(-34.09,-39.17),84.5,2,doors=(0,))
    curtain((-36.47,-29.67),(-36.47,-39.17),84.5,6,doors=(3,4))
    # Pencil-thin blue-green glass ends at the projecting corners, brackets
    # behind the dark sill and short vertical joints in the cantilever skirt.
    for x,sign in ((-38.87,-1),(-25.61,1)):
        top=_soffit(x,-24.985)-.099
        stops.box((x+sign*.039,-24.943,(top+84.574)*.5),(.014,.031,top-84.574),s.edge)
        stops.box((x+sign*.059,-24.925,(top+84.563)*.5),(.022,.026,top-84.563),s.carbon)
    for a,b in (((-25.53,-24.91),(-38.98,-24.91)),((-38.98,-24.91),(-38.98,-29.70)),
                ((-25.53,-27.437),(-25.53,-24.91))):
        w=Run(a,b)
        for z,d,k in ((84.529,.019,s.metal),(84.009,.017,s.carbon)):
            w.box(stops,d,w.length/2,z,.044,w.length,.027,k)
        n=ceil(w.length/1.746)
        for i in range(1,n):
            w.box(stops,.003,w.length*i/n,84.263,.012,.009,.484,s.carbon)
    for j in range(1,9):
        stops.box((-38.98+j*13.45/9,-26.194,83.983),(.012,2.549,.013),s.carbon)
    s.put(stops,'Pressure caps and glazing beads',.001)
    s.put(sashes,'Nested vent frames',.001)


def collector(s):
    # Formline's frontal detail shows horizontal seams on the two returns.
    # Fit the new edge sheets to the existing outward-leaning copper axes.
    cover,flashing=Form(),Form()
    tones=[s.basic('Copper wash '+str(i),rgb,.452,.655) for i,rgb in enumerate((
        (.281,.114,.059),(.256,.104,.057),(.226,.091,.047),
        (.239,.111,.068),(.261,.112,.061),(.243,.103,.052)))]
    fold=s.basic('Bright hem',(.305,.134,.066),.379,.681)
    shade=s.basic('Return patina',(.101,.065,.046),.649,.351)
    joints=[80.795+(84.19-80.795)*i/6 for i in range(6)]+[
        84.19+(86.708-84.19)*i/5 for i in range(6)]
    for sign in (-1,1):
        def edge(u,v,z):
            t=(z-80.64)/6.34
            return Vector((-34.04+sign*(.235+t*.152)+u,-24.046+t*.019-v,z))
        for j,(a,b) in enumerate(zip(joints,joints[1:])):
            lo,hi=a+.005,b-.004
            k=s.rng.choice(tones)
            # Folded rectangular lip, two cheeks and a dark inset gasket.
            for x0,y0,x1,y1 in ((.119,.897,.119,.013),(.119,.013,.109,.0),
                                 (.109,.0,-.109,.0),(-.109,.0,-.119,.013),(-.119,.013,-.119,.897)):
                part=(edge(x0,y0,lo),edge(x1,y1,lo),edge(x1,y1,hi),edge(x0,y0,hi))
                cover.add(part,[(0,1,2,3)],k)
                s.beam(edge(x0,y0+.002,b),edge(x1,y1+.002,b),.012,.011,shade,flashing)
            for side in (-1,1):
                s.beam(edge(side*.112,.005,lo),edge(side*.112,.005,hi),.009,.012,fold,flashing)
            for _ in range(s.rng.randint(2,5)):
                u=s.rng.uniform(-.102,.102)
                amount=s.rng.uniform(.031,.106)
                p0=edge(u,-.001,hi)
                p1=edge(u-.004,-.001,hi)
                p2=edge(u-.001,-.001,hi-amount)
                cover.add([p0,p1,p2],[(0,1,2),(2,1,0)],s.rng.choice(tones))
            s.stats['copper_panels']+=1
    # Vertical overlaps interrupt the long copper fascia. Existing roof folds
    # and drip profiles are untouched.
    for start,end,n in (('A','B',2),('B','C',7),('C','D',2),('D','E',2),('I','A',2),('H','I',3)):
        a,b=Vector(_pts[start]),Vector(_pts[end])
        outward=Vector((a.y-b.y,b.x-a.x,0.)).normalized()
        up=Vector((0.,0.,1.))
        along=(b-a).normalized()
        for j in range(1,n):
            p=a.lerp(b,j/n)+outward*.049
            s.beam(p-up*.002,p-up*.299,.017,.016,shade,flashing)
            s.beam(p+along*.015,p+along*.015-up*.297,.014,.013,fold,flashing)
        for j in range(3*n):
            centre=a.lerp(b,(j+.238+s.rng.random()*.51)/(3*n))+.046*outward-.009*up
            q=centre-up*s.rng.uniform(.077,.269)
            cover.add((centre-.006*along,q,centre+.005*along),[(0,1,2),(2,1,0)],s.rng.choice(tones))
    s.put(cover,'Copper collector courses')
    s.put(flashing,'Folded copper hems and seams')


def soffit(s):
    # Clip each longitudinal board joint to the original roof facets. The
    # angular opening above the collector remains clear.
    lining=Form()
    joint=s.basic('Fir joint',(.196,.097,.039),.797)
    heart=s.basic('Heartwood',(.279,.157,.074),.729)
    for xmin,xmax,ymin,ymax in ((-13.391,-8.51,-32.674,-24.491),
                              (-25.574,-13.391,-27.424,-24.482),
                              (-38.839,-25.574,-24.908,-24.478),
                              (-39.873,-36.528,-39.076,-29.722),
                              (-38.847,-25.778,-39.616,-39.23),
                              (-11.002,-9.361,-39.399,-32.777)):
        for j in range(ceil((ymax-ymin)/.142)):
            y=ymin+.047+j*.142
            if y>=ymax:
                continue
            for tri in _triangles:
                pts=[_pts[label] for label in tri]
                xs=[]
                for (a,b,c),(d,e,h) in zip(pts,pts[1:]+pts[:1]):
                    if min(b,e)<=y<max(b,e):
                        xs.append(a+(d-a)*(y-b)/(e-b))
                if len(xs)!=2:
                    continue
                x0=max(xmin,min(xs)+.004)
                x1=min(xmax,max(xs)-.004)
                if x1-x0<.073:
                    continue
                s.beam((x0,y,_soffit(x0,y)-.001),(x1,y,_soffit(x1,y)-.001),
                       .004,.004,joint,lining)
                s.stats['soffit_lengths']+=1
                for i in range(int((x1-x0)*.844)):
                    x=x0+(x1-x0)*s.rng.uniform(.041,.959)
                    v=y+s.rng.uniform(-.044,.044)
                    radius=s.rng.uniform(.006,.019)
                    # Dark knots taper in the longitudinal grain direction.
                    ring=[]
                    for k in range(8):
                        a=tau*k/8
                        q=x+1.34*radius*cos(a)
                        t=v+.782*radius*sin(a)
                        ring.append((q,t,_soffit(q,t)-.002))
                    lining.add(ring,[(7,6,5,4,3,2,1,0)],s.rng.choice((joint,heart,heart)))
    s.put(lining,'Exposed fir soffit joints')


def connections(s):
    f=Form()
    up=Vector((0.,0.,1.))
    for x,y,dx,dy in ((-11.98,-26.91,.62,.68),(-37.27,-38.10,-.71,-.72)):
        f.box((x,y,84.586),(.335,.326,.021),s.carbon)
        f.box((x,y,84.605),(.311,.306,.032),s.rail)
        f.box((x,y,84.734),(.313,.324,.041),s.metal)
        for side in (-1,1):
            f.stem((x+.143*side,y,84.664),(x+.158*side,y,84.664),.041,.041,s.metal,12)
            f.stem((x+.157*side,y,84.664),(x+.166*side,y,84.664),.024,.024,s.rail,6)
        for sign in (-1,1):
            xx,yy=x+dx,y+sign*dy
            z=_soffit(xx,yy)
            foot=Vector((x,y,84.68))
            head=Vector((xx,yy,z+.035))
            axis=(head-foot).normalized()
            # Match the parent post's local section for the narrow steel keys.
            u=up.cross(axis).normalized()
            v=axis.cross(u).normalized()
            for side in (-1,1):
                for a,b in ((.124,.313),((head-foot).length-.374,(head-foot).length-.069)):
                    p=foot+v*(side*.124)
                    s.beam(p+axis*a,p+axis*b,.019,.014,s.metal,f)
            for t in (-.361,.293):
                x1,x2=xx+t-.044,xx+t+.044
                f.stem((x1,yy,_soffit(x1,yy)-.026),(x2,yy,_soffit(x2,yy)-.026),
                       .012,.012,s.rail,8)
            s.beam((xx-.415,yy,_soffit(xx-.415,yy)-.017),
                   (xx+.404,yy,_soffit(xx+.404,yy)-.017),.189,.041,s.metal,f)
            f.box((xx,yy,z-.063),(.205,.211,.124),s.metal)
            s.stats['post_heads']+=1
    s.put(f,'Steel shoes and post head plates',.001)


def entry_reveal(s):
    # The two slim edge returns darken the recess alongside the retained
    # transom, address, hardware, accessible call stand and entrance leaf.
    w=Run((-13.45,-32.74),(-13.45,-27.47))
    for u,t in ((.091,-1),(5.179,1)):
        z=height(w,u,.066)-.115
        w.box(s.trim,.019,u,(84.521+z)/2,.207,.029,z-84.521,s.metal)
        w.box(s.trim,.056,u+t*.023,(84.552+z)/2,.144,.012,z-84.552,s.carbon)
    for u in (2.111,3.162,4.212):
        for z in (84.879,86.386):
            w.box(s.trim,.112,u,z,.05,.069,.047,s.metal)
            w.box(s.trim,.136,u,z,.017,.056,.032,s.rail)
    # Lettering immediately to the side of the existing number, as photographed.
    w.box(s.trim,.168,3.751,86.889,.081,.398,.209,s.carbon)
    s.sign(w,3.751,86.925,.214,.304,"Learners'",s.pearl)
    s.sign(w,3.682,86.847,.214,.163,'Walk',s.pearl)


def build(scene):
    s=Addition(scene,'Dialogue detail','VBL10109',609,'Library Garden · Dialogue Centre joinery',MODULE,
               'UBC DP16001, UBC Studios July 2019 and August 2021, CRL Series 2202, Formline exterior details',
               (-24.631,-29.718,84.524))
    s.metal=s.basic('Anodised bronze',(.022,.024,.023),.307,.466)
    s.carbon=s.basic('Shadow lines',(.006,.007,.006),.793)
    s.edge=s.basic('Insulated glass edge',(.056,.121,.124),.174,.319)
    s.stats.update(char_returns=0,inset_vents=0,glazed_bays=0,copper_panels=0,
                   soffit_lengths=0,post_heads=0)
    cedar(s)
    glazing(s)
    entry_reveal(s)
    collector(s)
    soffit(s)
    connections(s)
    s.eye('DialogueGlass',-36.494,-21.964,(-33.963,-25.231,84.402),20.032,z=80.586)
    s.eye('DialogueCladding',-8.468,-31.694,(-12.852,-30.837,86.149),21.152,z=84.501)
    return s.finish()

