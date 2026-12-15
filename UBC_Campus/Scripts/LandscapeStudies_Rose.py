"""Formal summer beds above Rose Garden Parkade. Pending user testing.

A measured centreline separates the four parterres. Keep 296.1 clear
except within bed 3490. No subsurface parkade geometry is replaced.
"""
from math import ceil,pi,sin,cos,tau
from mathutils import Vector,Matrix
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,park_bench,rail
from LandscapeStudies_College import inside,blossom
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,EDGE,SLAB,ZINC,edges,apron
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Lower import trail
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Theology import BOX,LEAVES,hedge
from Maquette import Form

MODULE="RoseGardens"
VIEWS=("RoseArbour","RoseVista")
BED="Crescent | Rose loam"
WIRE="Crescent | Garden green"
MID=Vector((-74.302,296.148))
# UBCV survey, unprojected into the Garden frame.
BEDS=(
    ((-79.81,294.87),(-79.92,295.26),(-93.19,295.05),(-93.76,293.50),(-94.34,292.87),
     (-95.85,292.48),(-95.85,281.41),(-87.82,281.45),(-85.49,282.30),(-81.8,283.3),
     (-78.65,283.82),(-75.43,284.07),(-75.39,290.77),(-76.11,291.23),(-76.81,292.45),
     (-78.14,292.5),(-78.22,293.85),(-79.35,294.31)),
    ((-55.70,294.54),(-55.71,294.97),(-69.01,295.23),(-69.72,294.45),(-70.78,293.70),
     (-70.87,292.48),(-72.09,292.39),(-72.67,291.37),(-73.49,290.70),(-73.47,284.01),
     (-68.91,283.54),(-65.58,282.87),(-61.23,281.38),(-53.17,281.34),(-53.15,292.83),
     (-54.84,293.48),(-55.31,293.85)),
    ((-75.47,301.62),(-75.50,305.80),(-77.25,305.23),(-78.33,304.51),(-79.85,302.89),
     (-81.17,302.76),(-81.20,304.39),(-82.52,304.66),(-83.61,305.40),(-84.33,306.50),
     (-84.58,307.76),(-90.16,307.75),(-90.43,306.42),(-91.15,305.36),(-92.2,304.65),
     (-93.46,304.38),(-95.71,304.48),(-95.71,299.74),(-95.02,299.53),(-93.98,298.9),
     (-93.2,297.13),(-80.09,297.06),(-79.06,298.26),(-78.22,298.4),(-78.08,299.86),
     (-76.91,299.8),(-76.51,300.81),(-75.93,301.43)),
    ((-58.71,307.93),(-64.29,307.94),(-64.56,306.62),(-65.3,305.53),(-66.34,304.83),
     (-67.18,304.53),(-67.66,304.54),(-67.69,302.91),(-68.85,302.89),(-70.17,304.27),
     (-71.33,305.09),(-73.39,305.84),(-73.35,301.62),(-72.44,301.02),(-72.,300.33),
     (-71.91,299.86),(-70.64,299.76),(-70.56,298.7),(-69.59,298.06),(-68.86,297.19),
     (-64.73,297.11),(-55.68,297.49),(-54.7,299.29),(-53.78,299.68),(-52.89,299.8),
     (-52.82,304.65),(-55.39,304.58),(-56.73,305.02),(-57.58,305.56),(-58.23,306.48)))
PALETTE=((.631,.045,.077),(.741,.237,.139),(.762,.581,.268),(.829,.702,.536),
         (.633,.177,.361),(.759,.366,.41),(.461,.011,.022),(.58,.081,.27),
         (.813,.411,.044),(.761,.614,.108),(.713,.396,.493),(.807,.689,.624),
         (.635,.312,.393),(.683,.132,.079))


def bloom(g,p,shade,scale):
    """Lighter folded corollas between the specimen blooms nearest the path."""
    direction=g.rng.uniform(0.,tau)
    for i in range(8):
        v=radial(direction+i*2.399)
        size=scale*(1.-i*.061)
        w=UP.cross(v)*size*.619
        point=p+v*size+UP*size*(.428+.153*i)
        g.part((p,point-w,point+v*size*.17,point+w),[(0,1,2),(0,2,3)],
               shade,[.512,.793,1.126,.973])
    g.leaves+=8


def specimen(g,p,shade,height,close):
    r=g.rng
    colour=r.choice(LEAVES)
    for i in range(3):
        azimuth=i*tau/3+r.uniform(.0,.86)
        tip=p+radial(azimuth)*r.uniform(.065,.274)+UP*height*r.uniform(.803,1.171)
        g.shoot(p,.931*height,.243,colour)
        stalk(g,p,tip,.009,(.074,.137,.039))
        if close and not i:blossom(g,tip,r.uniform(.063,.091),shade)
        else:bloom(g,tip,shade,r.uniform(.049,.096))


def beds(site):
    rim=Form()
    total=0
    for idx,poly in enumerate(BEDS):
        g=Understory(4861+idx)
        r=g.rng
        for a,b in edges(poly):
            a,b=Vector(a),Vector(b)
            n=max(1,ceil((b-a).length/.614))
            for j in range(n):
                p,q=(site.pt(*a.lerp(b,t),.017) for t in (j/n,(j+1)/n))
                rim.box((p+q)*.5,((q-p).length-.003,.113,.145),EDGE,(q-p).to_track_quat('X','Z').to_matrix())
        x0=min(x for x,y in poly)
        y0=min(y for x,y in poly)
        for i in range(29):
            for j in range(19):
                x=x0+(i+r.uniform(.39,.618))*.742
                y=y0+(j+r.uniform(.394,.657))*.746
                if not all(inside(poly,x+a,y+b) for a,b in ((.22,0.),(-.22,0.),(.0,.22),(.0,-.22))):continue
                if x0+2.742<x<x0+3.338 or (x0+5.67<x<x0+15.439 and 3.294<y-y0<4.561):continue
                tint=PALETTE[(i//7+idx*4+(j//8)*2)%len(PALETTE)]
                close=abs(y-296.17)<2.774 or abs(x+74.42)<2.716
                specimen(g,site.pt(x,y,-.036),tint,r.uniform(.574,.979),close)
                total+=1
        site.planting("Rose quadrant "+str(idx+1),g)
    site.put("Stone bed outlines",rim)
    return total


def rondel(site):
    g=Understory(3490)
    f=Form()
    ring=[MID+radial(i*tau/56).xy*2.341 for i in range(57)]
    hedge(f,g,site.pt,ring,.392,.389)
    for j in range(44):
        t=j/44
        uv=MID+radial(j*2.399).xy*1.86*t**.5
        specimen(g,site.pt(*uv,-.024),PALETTE[(j//13)%3],1.156-t*.345,True)
    site.put("Central clipped ring",f)
    site.planting("Central rose mound",g)


def arbor(site):
    f=Form()
    g=Understory(3494)
    r=g.rng
    def arch(t,y):
        return Vector((-74.421+2.42*cos(pi*t),y,84.528+1.367*sin(pi*t)))
    for y in (306.822,308.851,310.873):
        for side in (0,1):
            top=arch(side,y)
            base=site.pt(*top.xy,-.081)
            f.box((base+top)*.5,(.355,.353,top.z-base.z),EDGE)
            f.box(base+UP*.254,(.474,.474,.539),SLAB)
            f.box(top,(.492,.491,.161),SLAB)
            for k in range(11):
                q=base.lerp(top,(k+.211)/11.)+radial(k*.972)*.232
                g.shoot(q,.39,.21,r.choice(LEAVES))
                if k%3==0:bloom(g,q+UP*.159,PALETTE[4],.069)
        for rise in (0.,.207):
            rail(f,[arch(i/44.,y)+UP*rise for i in range(45)],.036,WIRE)
        for i in range(1,21):
            p=arch(i/21,y)
            f.stem(p,p+UP*.207,.011,.011,WIRE,6)
    for i in range(17):
        a,b=arch(i/16.,306.496),arch(i/16.,311.203)
        f.stem(a+UP*.207,b+UP*.207,.029,.029,WIRE,7)
        for j in range(12):
            p=a.lerp(b,(j+.414)/12)+UP*.199
            g.shoot(p,r.uniform(.144,.366),.245,r.choice(LEAVES))
            if not j%3:bloom(g,p+UP*.168,PALETTE[4 if i%2 else 10],.076)
    site.put("Vista arch and piers",f,True)
    site.planting("Climbing roses",g)


def build(scene):
    site=Garden(scene,"388 | Crescent · Summer rose garden",MODULE,"Rose garden",
                "UBCV parterres 3481, 3490–93 and the Koerner University Centre photo record.")
    gm.materials[BOX]=bpy.data.materials[BOX]
    gm.meters[BOX]=1.
    gm.basic(WIRE,(.051,.084,.046),.612,.462,WIRE)
    plants=beds(site)
    rondel(site)
    arbor(site)
    for i,(a,b) in enumerate((((-95.104,296.043),(-78.934,296.104)),
                              ((-69.301,296.104),(-53.573,296.154)),
                              ((-74.426,284.275),(-74.402,291.602)),
                              ((-74.409,300.66),(-74.421,310.897)))):
        site.put("Cross axis "+str(i+1),trail(site,[a,b],1.574,SLAB,EDGE))
    for i,(x,y) in enumerate(((-87.217,309.846),(-61.78,309.86))):
        site.put("Bench "+str(i+1),park_bench(site.pt,x,y,0.),True)
    site.view(VIEWS[0],(-74.407,302.674),(-74.409,308.292,1.676),21.83)
    site.view(VIEWS[1],(-74.447,285.788),(-74.236,297.28,1.038),26.753)
    return dict(cameras=list(VIEWS),rose_groups=plants+44,quadrants=[3481,3491,3492,3493])
