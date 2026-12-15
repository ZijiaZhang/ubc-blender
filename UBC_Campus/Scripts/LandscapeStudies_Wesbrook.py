"""Wesbrook Park at landscape polygon 857. Pending user testing.

Mast, tube, rope play, bouldering, balance and fitness fixtures in the
surveyed clearing. The adjacent swale follows three parts of VWF10046.
"""
from math import ceil,cos,pi,sin,tau
from random import Random
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,IRON,SCANS,rail
from LandscapeStudies_Community import Garden,RED,STONE,boulder
from LandscapeStudies_Crescent import ALLOY,ZINC,UP,EDGE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Village import WATER
from Maquette import Form


MODULE = "WesbrookGardens"
VIEWS = ("WesbrookSlide","WetlandWalk","WesbrookClimb")
ORANGE = "Wesbrook Play | Vermilion"
BLUE = "Wesbrook Play | Marine"
ROPE = "Wesbrook Play | Cable"
YELLOW = "Wesbrook Play | Yellow"
SWALES = (
    ((608.19,-2237.91),(606.46,-2237.23),(607.81,-2232.13),(608.22,-2228.61),
     (608.23,-2225.53),(609.28,-2222.65),(611.79,-2223.34),(610.42,-2225.18),
     (609.91,-2226.47),(609.02,-2235.47)),
    ((602.51,-2253.34),(603.14,-2246.21),(604.15,-2242.79),(605.85,-2238.96),
     (607.72,-2239.67),(605.57,-2245.44),(605.,-2248.54),(604.77,-2253.97)),
    ((598.03,-2272.62),(597.81,-2267.58),(602.02,-2255.62),(604.22,-2256.19),
     (602.49,-2261.69),(600.83,-2265.77),(600.42,-2268.63),(600.62,-2271.64)))


def hoop(f,p,radius,material,w=.026):
    rail(f,[p+radial(i*tau/32)*radius for i in range(33)],w,material,7)


def chute(pt,start):
    """Transport a hollow annular section along a descending curve."""
    f=Form()
    end=pt(629.264,-2241.337,.798)
    a=start+Vector((2.769,.0,.0))
    b=end-Vector((.624,3.36,.0))
    def pos(t):
        return start*(1.-t)**3+3.*a*t*(1.-t)**2+3.*b*t*t*(1.-t)+end*t**3
    sections=[]
    for k in range(46):
        t=k/45.
        q=pos(t)
        tangent=(pos(t+.0004)-pos(t-.0004)).normalized()
        side=UP.cross(tangent).normalized()
        normal=tangent.cross(side)
        def ring(r):
            return [q+r*(side*cos(j*tau/22)+normal*sin(j*tau/22)) for j in range(22)]
        sections.append((ring(.443),ring(.405)))
        if k%9==0:
            flange=ring(.459)
            rail(f,flange+[flange[0]],.027,ALLOY,8)
        if k in (14,27,42):
            low=q-normal*.408
            f.stem(pt(*low.xy,-.174),low,.094,.077,ZINC,11)
    for k,(inner,outer) in enumerate(zip(sections,sections[1:])):
        for j in range(22):
            h=(j+1)%22
            for layer in (0,1):
                pts=[inner[layer][j],inner[layer][h],outer[layer][h],outer[layer][j]]
                if layer:pts.reverse()
                f.add(pts,[(0,1,2),(0,2,3)],ZINC if layer else ALLOY)
    for pair in (sections[0],sections[-1]):
        for j in range(22):
            h=(j+1)%22
            f.add((pair[0][j],pair[0][h],pair[1][h],pair[1][j]),[(0,1,2,3)],ALLOY)
    return f


def tower(pt):
    f=Form()
    mast=pt(622.57,-2247.113)
    deck=mast+UP*3.364
    peak=mast+UP*6.632
    f.stem(mast-UP*.39,peak,.142,.089,ZINC,16)
    f.stem(peak,peak+UP*.138,.154,.121,ORANGE,14)
    f.stem(deck-UP*.149,deck,1.356,1.356,BLUE,24)
    for i in range(8):
        direction=radial(i*tau/8.)
        q=deck+direction*1.318
        high=q+UP*2.07
        f.stem(q-UP*.068,high,.043,.043,BLUE,10)
        f.stem(high,peak,.019,.019,ROPE,7)
        f.stem(q,mast+UP*1.91,.044,.044,ZINC,8)
        if i in (1,3,5,7):
            foot=mast+direction*4.44
            foot=pt(*foot.xy)
            f.stem(foot-UP*.219,peak,.019,.019,ROPE,7)
            f.stem(foot-UP*.21,foot+UP*.157,.092,.079,IRON,9)
        for j in range(12):
            if j<6 and i in (0,4,7):continue
            h=.144+j*.162
            rail(f,[deck+radial((i+k/4)*tau/8.)*1.318+UP*h for k in range(5)],.015,ROPE,6)
        for j in range(1,6):
            if i in (0,4,7):continue
            p=deck+radial((i+j/6.)*tau/8.)*1.318
            f.stem(p,p+UP*2.05,.012,.012,ROPE,5)
    hoop(f,deck+UP*2.068,1.318,ORANGE,.04)
    # Broad low net rises into the western side of the round platform.
    def mesh(u,v):
        a=deck+Vector((-1.26,u*.677-.42,.0))
        b=pt(617.27,-2247.521+u*1.633,.124)
        return a.lerp(b,v)-UP*(.284*sin(pi*v))
    for i in range(9):
        rail(f,[mesh(i/4.-1.,j/15) for j in range(16)],.021 if i%8==0 else .013,ROPE)
    for j in range(16):
        rail(f,[mesh(i/4.-1.,j/15) for i in range(9)],.013,ROPE)
    return f,chute(pt,deck+Vector((1.222,.0,.472)))


def turntables(pt):
    f=Form()
    p=pt(613.994,-2242.318)
    f.stem(p-UP*.158,p+UP*3.184,.088,.066,ZINC,10)
    f.stem(p+UP*.198,p+UP*.304,1.517,1.517,BLUE,36)
    f.stem(p+UP*3.154,p+UP*3.255,.104,.086,ORANGE,10)
    for j in range(13):
        d=radial(j*tau/13)
        rail(f,[p+d*1.404+UP*.31,p+d*1.473+UP*.744,p+d*.06+UP*3.16],.017,ROPE)
    for j in range(10):
        hoop(f,p+UP*(.74+.239*j),1.472-.141*j,ROPE,.014)
    for x,y in ((611.746,-2247.127),(615.332,-2249.411)):
        p=pt(x,y)
        q=p+Vector((.25,-.08,.651))
        rail(f,[p-UP*.09,p+UP*.346,q],.05,ZINC)
        f.stem(q,q+UP*.149,.191,.297,RED,20)
        hoop(f,q+UP*.153,.282,RED,.027)
    for i in range(11):
        x=611.51+i*1.173
        y=-2251.158-.228*i+.467*sin(i*.893)
        p=pt(x,y)
        h=.326+.142*sin(.763*i)
        f.stem(p-UP*.142,p+UP*h,.2,.18,CEDAR,14)
        f.stem(p+UP*h,p+UP*(h+.027),.184,.171,EDGE,14)
    return f


def fitness(pt):
    f=Form()
    r=Random(4857)
    # Curved holds on both faces of three slightly offset wall panels.
    for i in range(3):
        p=pt(642.614, -2245.423+1.462*i)
        height=(2.14,2.448,1.967)[i]
        f.box(p+UP*(height-.16)*.5,(.251,1.429,height+.16),STONE)
        for j in (-1,1):
            for k in range(13):
                q=p+Vector((.136*j,r.uniform(-.526,.538),.259+(k+.24)*(height-.39)/13))
                f.crown(q,(.066,r.uniform(.053,.129),.083),r.choice((BLUE,YELLOW,RED,ORANGE)),r,1)
                f.stem(q+Vector((.029*j,0.,0.)),q+Vector((.079*j,0.,0.)),.008,.008,IRON,6)
    for i,(x,y,w,h) in enumerate(((635.7,-2242.63,1.722,2.367),(638.52,-2240.61,1.884,1.055),
                                 (638.52,-2239.86,1.884,1.055))):
        a,b=pt(x-w/2,y,h),pt(x+w/2,y,h)
        for p in (a,b):
            f.stem(p-UP*(h+.212),p+UP*.058,.068,.058,ORANGE,10)
            f.stem(p,p+UP*.079,.071,.071,IRON,9)
            if not i:
                q=p-UP*1.25
                f.stem(q,q+Vector((.0,.567,0.)),.031,.03,IRON)
        f.stem(a,b,.027,.027,IRON,8)
    # Short overhead trolley and its starting platform.
    a=pt(633.887,-2247.66,2.513)
    b=pt(640.179,-2247.207,2.73)
    for p in (a,b):
        for s in (-1,1):
            q=p+Vector((0.,s*.438,0.))
            f.stem(pt(*q.xy,-.171),q,.058,.058,ORANGE,10)
            f.stem(q,p,.044,.044,ZINC,9)
    f.box((a+b)*.5,((a-b).length,.109,.137),ZINC,(b-a).to_track_quat('X','Z').to_matrix())
    p=a.lerp(b,.711)
    f.box(p,(.239,.168,.189),IRON)
    f.stem(p,p-UP*.62,.019,.019,ROPE)
    f.stem(p-UP*.62-Vector((.0,.192,.0)),p-UP*.62+Vector((.0,.192,.0)),.029,.029,RED)
    f.box(b-UP*1.894,(1.113,1.04,.116),BLUE)
    for i in range(3):
        p=b+Vector((.451,0.,-2.121-i*.209))
        f.stem(p+Vector((0.,-.393,0.)),p+Vector((0.,.393,0.)),.022,.022,ZINC)
    return f


def wetland(site):
    water,stone=Form(),Form()
    g=Understory(10046)
    r=g.rng
    # Rasterize recorded shoreline pairs at short intervals along each
    # reach, leaving the paths in the gaps between the polygons.
    for poly in SWALES:
        edges=list(zip(poly,poly[1:]+poly[:1]))
        ys=sorted(set(v for _,v in poly))
        for lo,hi in zip(ys,ys[1:]):
            n=ceil((hi-lo)/.314)
            for j in range(n):
                a=lo+j*(hi-lo)/n
                b=lo+(j+1)*(hi-lo)/n
                mid=(a+b)*.5
                def limits(y):
                    return sorted(x+(u-x)*(y-z)/(v-z) for (x,z),(u,v) in edges if min(z,v)<mid<max(z,v))
                low,high=limits(a),limits(b)
                for i in range(0,len(low)-1,2):
                    pts=[]
                    for y,row in ((a,low),(b,high)):
                        pts.extend(site.pt(row[i]*(1-k/6)+row[i+1]*k/6,y,.031)
                                   for k in range(7))
                    faces=[]
                    for k in range(6):
                        if low[i+1]-low[i]>.001:faces.append((k,k+1,k+8))
                        if high[i+1]-high[i]>.001:faces.append((k,k+8,k+7))
                    if faces:water.add(pts,faces,WATER)
                    for sign,point in ((-1,pts[0]),(1,pts[6])):
                        p=site.pt(point.x+sign*r.uniform(.12,.31),point.y,-.026)
                        if r.random()<.276:boulder(stone,r,p,r.uniform(.123,.274),STONE)
                        else:g.sedge(p,r.uniform(.234,.722),.163)
    site.put("Swale",water)
    site.put("Swale margins",stone)
    site.planting("Rushes",g)


def build(scene):
    site=Garden(scene,"278 | Wesbrook · East park",MODULE,"Wesbrook park",
                "UBCV 857 and three VWF10046 swale reaches. October 2026 park documentation.")
    for tag in (RED,STONE):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.77
    for tag,tint in ((ORANGE,(.699,.117,.018)),(BLUE,(.032,.091,.164)),
                     (YELLOW,(.838,.537,.049)),(ROPE,(.126,.046,.025))):
        gm.basic(tag,tint,.614 if tag==ROPE else .391,.0 if tag==ROPE else .213,tag)
    framework,tube=tower(site.pt)
    site.put("Tower and net",framework,True)
    site.put("Tube slide",tube,True)
    site.put("Stepping and spinning",turntables(site.pt),True)
    site.put("Fitness zone",fitness(site.pt),True)
    wetland(site)
    site.view(VIEWS[0],(625.276,-2234.483),(622.81,-2246.945,2.566),22.63)
    site.view(VIEWS[1],(601.604,-2241.719),(607.331,-2241.602,.56),23.96)
    site.view(VIEWS[2],(646.862,-2242.72),(640.053,-2242.552,1.252),21.3)
    return dict(cameras=list(VIEWS),swale_reaches=3,climbing_panels=3,log_steps=11)
