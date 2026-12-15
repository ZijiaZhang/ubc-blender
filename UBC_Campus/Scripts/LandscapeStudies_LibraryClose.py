"""July at the two library entrances. Garden-frame metres. Additive only."""
from math import sin,cos,tau,sqrt,exp,hypot
from mathutils import Vector
from LandscapeStudies_Community import Garden, SCANS, camera, UP
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk,leaf
from Street_Planters import BEDS

MODULE="LibraryPlanting"
VIEWS=("LibraryBed","LibraryShade")
LEAF=((.023,.069,.025),(.035,.105,.031),(.067,.122,.026),(.039,.092,.043))
TWIG=(.075,.079,.025)


def bloom(g,c,r):
    """Stagger the four sepals of each flower on a common half dome."""
    rng=g.rng
    offset=rng.random()*tau
    for k in range(35):
        a=k*2.39996+offset
        h=1.-k/36.
        out=radial(a)
        d=out*sqrt(1.-h*h)+UP*h
        across=UP.cross(out)
        axis=d.cross(across)
        centre=c+(d-UP*h*.22)*r*rng.uniform(.94,1.03)
        size=r*rng.uniform(.218,.314)
        tint=rng.choice(((.665,.713,.515),(.716,.768,.647),(.766,.759,.628),
                         (.584,.659,.384) if h<.36 else (.818,.82,.757)))
        for j in range(4):
            phi=a*.41+j*tau*.25
            f=(across*cos(phi)+axis*sin(phi))*size
            w=d.cross(f)*rng.uniform(.45,.68)
            mid=centre+f*.69
            g.part([centre,mid-w,centre+f+d*.004,mid+w],[(0,1,2),(0,2,3)],
                   tint,[.42,.81+.23*h,1.07,.69+.19*h])


def hydrangea(g,p,h,n):
    rng=g.rng
    for j in range(n):
        d=radial(2.399*j+rng.uniform(-.23,.23))
        reach=sqrt((j+.5)/n)
        tip=p+d*(.584*reach)+UP*h*(1.05-.26*reach**2+rng.uniform(-.07,.075))
        knee=p.lerp(tip,.48)+d*.078
        stalk(g,p,knee,.026,(.075,.045,.022))
        stalk(g,knee,tip,.015,TWIG)
        for i in range(5):
            node=knee.lerp(tip,.165*i)
            for sign in (-1,1):
                axis=radial(i*1.54+j*2.399)*sign
                leaf(g,node,axis,rng.uniform(-.083,.052),rng.uniform(.127,.223),
                     rng.uniform(.074,.129),rng.choice(LEAF))
        if j%4!=2:
            bloom(g,tip,rng.uniform(.076,.119))
    for _ in range(40):
        g.shoot(p+radial(rng.random()*tau)*rng.uniform(.043,.43),
                rng.uniform(.57,.84)*h,.231,rng.choice(LEAF))


def chips(g,p):
    rng=g.rng
    d=radial(rng.random()*tau)*rng.uniform(.017,.059)
    w=UP.cross(d)*rng.uniform(.15,.41)
    g.part([p-d-w,p+d*.77-w,p+d+w*.35,p-d*.63+w,p+d*.15+UP*rng.uniform(.007,.024)],
           [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
           rng.choice(((.071,.039,.022),(.044,.024,.011),(.119,.052,.021),
                       (.084,.047,.033),(.136,.085,.047))),[.45,.73,.69,.86,1.31])


def barber(site):
    g=Understory(605068)
    rng=g.rng
    # Keep the existing two red maples. Separate flower clusters from the
    # shorter foreground turf and leave clear space below the sill windows.
    for x,y,h,n in ((36.31,-30.44,1.34,12),(37.34,-30.89,1.19,7),
                    (35.76,-2.89,1.13,9),(36.88,-2.53,1.25,8)):
        hydrangea(g,Vector((x,y,86.378)),h,n)
    site.planting("White hydrangeas below the maples",g)

    g=Understory(605119)
    rng=g.rng
    for x,y,h in ((35.99,-25.42,1.33),(37.83,-3.66,.93)):
        for j in range(140):
            a=j*2.399
            f=sqrt(rng.random())
            p=Vector((x+.46*f*cos(a),y+.58*f*sin(a),86.375))
            g.shoot(p,h*(1.-.256*f*f),.132,rng.choice(LEAF))
    for x0,x1,y0,y1 in ((35.19,36.59,-29.45,-24.71),(35.25,38.49,-31.52,-29.68),
                         (34.36,38.53,-4.29,-1.82)):
        for _ in range(round((x1-x0)*(y1-y0)*20)):
            p=Vector((rng.uniform(x0,x1),rng.uniform(y0,y1),86.401))
            chips(g,p)
            if rng.random()<.38:
                g.sedge(p-UP*.019,rng.uniform(.179,.391),.084)
    site.planting("Stair evergreens and arching grass",g)

    # Buck Fountain. Low and irregular ends, reveal for the central marker.
    g=Understory(6052791)
    rng=g.rng
    for i in range(48):
        y=-22.99+i*.229
        edge=21.415-.018*(y+17.6)
        rows=3 if -19.86<y<-15.22 else 7
        for j in range(rows):
            x=edge-j*.333+rng.uniform(-.067,.067)
            if abs(y+17.61)<.51 and j<3: continue
            p=Vector((x,y+rng.uniform(-.088,.088),86.38))
            h=.41+.048*sin(y*3+x)+rng.uniform(-.047,.057)
            for _ in range(3):
                g.shoot(p,h,.172,rng.choice(LEAF))
            chips(g,p+UP*.021)
    site.planting("Buck Fountain shrub border",g)


def oak_soil(site):
    # Same analytical bed surface as Street_Planters._wells. Work exclusively
    # in the open half of the front pair, preserving the bare soil character.
    for oid,x,y,r,z,tx,ty in BEDS:
        if oid not in (3780,595):continue
        g=Understory(605000+oid)
        rng=g.rng
        def at(a,b):
            dz=(.021*cos(a*2.04+b*1.7)*sin(a*2.3-b*1.38)
                +.031*exp(-((a-(tx-x))**2+(b-(ty-y))**2)/1.32)
                +.006*sin(a*9.8+b*12.2)*cos(b*11.6-a*9.)
                -.022*exp((hypot(a,b)-(r-.175))*8.))
            return Vector((x+a,y+b,z+dz))
        for _ in range(1350):
            angle=rng.uniform(-1.53,1.48)
            dist=rng.uniform(.57,r-.315)
            a,b=dist*cos(angle),dist*sin(angle)
            if hypot(x+a-tx,y+b-ty)<.67:continue
            chips(g,at(a,b)-UP*.003)
        # Broken fine ridges sinking back into the loam between wood chips.
        for k in range(8):
            a=-1.56+k*.401+rng.uniform(-.12,.12)
            side=UP.cross(radial(a))
            length=rng.uniform(1.12,2.86)
            for i in range(27):
                t=i/26.
                q=radial(a)*(.194+t*length)+side*(.121*sin(t*7)*t)
                p=at(tx-x+q.x,ty-y+q.y)
                w=(1.03-t)**1.5
                left=p-side*.123*w-UP*.021
                crown=p+UP*(.086*w-.014+.016*sin(t*15))
                right=p+side*.086*w-UP*.02
                if i:
                    g.part([*prev,left,crown,right],[(0,3,1),(1,3,4),(1,4,2),(2,4,5)],
                           (.077,.047,.026),[.33,1.04,.57,.28,1.15,.39])
                prev=(left,crown,right)
        site.planting("Koerner oak flare "+str(oid),g)


def build(scene):
    site=Garden(scene,"605 | Library Garden · July borders",MODULE,"Library borders",
                "UBCV 11909, 11910, 2791, 11526 and 11524. July 2019 and September 2022.")
    barber(site)
    oak_soil(site)
    camera(site.col,VIEWS[0],Vector((29.09,-26.68,88.049)),
           Vector((35.82,-29.46,87.32)),29.4).parent=site.frame
    camera(site.col,VIEWS[1],Vector((-87.96,-2.94,91.01)),
           Vector((-94.64,2.37,90.12)),29.2).parent=site.frame
    return dict(cameras=list(VIEWS),beds=[11909,11910,2791,11526,11524])
