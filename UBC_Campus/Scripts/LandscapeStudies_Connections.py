"""East and south beds of the AMS Student Nest. Pending user testing."""
from math import sin,cos,tau
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS
from LandscapeStudies_College import inside
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,EDGE,strip
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Gateways import fern
from LandscapeStudies_Nest import radial,stalk,leaf
from LandscapeStudies_Shore import edges
from Maquette import Form


MODULE="ConnectionGardens"
VIEWS=("ConnectionsGreen","ConnectionsWalk")
BEDS={
    2661:((224.89,-282.12),(224.88,-275.45),(216.49,-275.43),(216.53,-285.44),(223.31,-287.6)),
    2675:((237.72,-272.04),(237.52,-271.47),(236.80,-271.11),(232.20,-271.15),(232.20,-276.81),
          (233.40,-276.69),(234.65,-276.25),(235.84,-275.55),(236.54,-274.83),(237.64,-272.68)),
    2714:((243.00,-238.78),(242.78,-237.47),(238.35,-231.66),(236.58,-231.66),(236.58,-238.76))}
SALAL=((.017,.073,.033),(.053,.135,.037),(.019,.067,.024))
HYDRANGEA=((.748,.689,.486),(.688,.712,.531),(.538,.601,.273))


def panicle(g,p):
    r=g.rng
    for j in range(26):
        t=j/26
        d=radial(j*2.39996)
        u=p+d*((1.-t)*.068+.014)+UP*(t*.148)
        w=UP.cross(d)
        RGB=r.choice(HYDRANGEA)
        for k in range(4):
            a=tau*k/4.
            v=(w*cos(a)+UP*sin(a))*.015
            side=d.cross(v)*.623
            m=u+v*.667+d*.004
            g.part([u,m-side,m+side,u+v],[(0,1,2),(1,3,2)],RGB,[.54,.87,1.03,1.173])


def shrub(g,p,bloom):
    r=g.rng
    for j in range(6):
        d=radial(j*2.4)
        tip=p+UP*r.uniform(.293,.59)+d*r.uniform(.122,.254)
        if bloom:tip+=UP*.243
        stalk(g,p,tip,.012,(.071,.056,.022))
        for k in range(8):
            q=p.lerp(tip,(k+2.)/10.)
            az=j*1.773+k*2.4
            leaf(g,q,radial(az),r.uniform(.012,.074),r.uniform(.103,.198),.083,r.choice(SALAL))
        if bloom and j%2==1:
            base=tip+UP*.062
            stalk(g,tip,base+UP*.093,.006,(.104,.143,.036))
            panicle(g,base)


def build(scene):
    site=Garden(scene,"518 | Connections · Nest gardens",MODULE,"Nest entry gardens",
                "UBCV beds 2661, 2675, 2714. MacInnes Field public realm planting schedule.")
    for key,poly in BEDS.items():
        g=Understory(key)
        r=g.rng
        margin=Form()
        for a,b in edges(poly):
            strip(site.pt,a,b,.094,margin,EDGE,.032)
        # A low shade layer fills the space between the larger planted groups.
        xs,ys=zip(*poly)
        y=min(ys)+.223
        row=0
        while y<max(ys):
            x=min(xs)+.237+.221*(row%2)
            while x<max(xs):
                q=Vector((x+r.uniform(-.037,.037),y+r.uniform(-.037,.037)))
                if all(inside(poly,*(q+radial(k*tau/5.).xy*.273)) for k in range(5)):
                    p=site.pt(*q,-.033)
                    if key==2661 and 224.39<p.x:pass
                    elif sin(.98*x)+cos(1.654*y)>.974:
                        if row%2==1:fern(g,p,r.uniform(.43,.734),6)
                        else:g.sedge(p,r.uniform(.138,.267),.127)
                    else:shrub(g,p,row%3==0 and sin(x*3.71)>.33)
                x+=.47
            y+=.416
            row+=1
        site.put("Margin "+str(key),margin)
        site.planting("Fern and salal "+str(key),g)
    site.view(VIEWS[0],(228.643,-278.748),(222.335,-279.63,.573),24.78)
    site.view(VIEWS[1],(234.453,-232.251),(239.595,-235.722,.538),24.41)
    return dict(cameras=list(VIEWS),beds=list(BEDS))
