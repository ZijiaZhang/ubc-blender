"""Binning and Somerset studio forecourts, pending user testing.

Use 595, 598 for the paved paths. Keep the existing London plane, elm,
English holly and vine maple at UBC atlas spots.
"""
from math import pi,sin,cos,tau
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_Bosque import FERN,frond
from LandscapeStudies_Community import Garden
from LandscapeStudies_Crescent import UP,ALLOY,EDGE,SLAB,ZINC,apron
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Theology import BOX,hedge
from Maquette import Form

MODULE="TheatreGardens"
VIEWS=("StudioCourt","StudioGreen")
MAPLES=((-199.68,-265.24),(-211.46,-263.87),(-188.05,-256.52),(-210.49,-258.30))
WALKS=(
    ((-223.586,-267.533),(-220.742,-267.519),(-220.734,-257.438),(-223.628,-257.43)),
    ((-199.807,-267.572),(-192.921,-267.579),(-193.021,-259.715),(-196.938,-259.74),
     (-196.861,-265.177)))
CLIPPED=(
    ((-229.876,-261.104),(-224.106,-261.037),(-224.121,-257.656)),
    ((-220.059,-257.645),(-220.081,-261.034),(-215.324,-261.082)),
    ((-212.658,-260.991),(-197.638,-261.202),(-197.667,-259.702)),
    ((-187.841,-254.978),(-187.921,-241.007)))


def loops(site,origin,angle,pitch,n,material=ZINC):
    """A row of anchored steel bicycle stands. Curves follow a bent tube."""
    f=Form()
    for i in range(n):
        centre=Vector(origin)+radial(angle+pi*.5).xy*(pitch*i)
        p=site.pt(*centre,.011)
        d=radial(angle)
        pts=[p-d*.385-UP*.078,p-d*.385+UP*.657]
        for j in range(9):
            a=pi*j/16.
            pts.append(p-d*(.253+.132*cos(a))+UP*(.657+.132*sin(a)))
        for j in range(9):
            a=pi*j/16.
            pts.append(p+d*(.253+.132*sin(a))+UP*(.657+.132*cos(a)))
        pts.append(p+d*.385-UP*.078)
        rail(f,[pts[0]]+pts[2:],.028,material,8)
        for sign in (-1,1):
            q=site.pt(*(p+d*.385*sign).xy,.024)
            f.stem(q-UP*.056,q+UP*.014,.073,.072,material,12)
            for j in range(3):
                peg=q+radial(tau*j/3.)*.051
                f.stem(peg+UP*.013,peg+UP*.024,.009,.008,ALLOY,6)
    return f


def build(scene):
    site=Garden(scene,"398 | Theatre · Studio forecourts",MODULE,"Studio gardens",
                "UBCV 595 and 598, beds 2337, 2424, 2453, 11479. Public Humanities Hub photo.")
    gm.materials[BOX]=bpy.data.materials[BOX]
    gm.meters[BOX]=1.
    for i,q in enumerate(WALKS):
        site.put("Entry paving "+str(i+1),apron(q,site.pt))
    site.put("Bicycle racks",loops(site,(-198.331,-266.966),pi/2,.857,3))
    f=Form()
    g=Understory(11479)
    r=g.rng
    for i,line in enumerate(CLIPPED):
        hedge(f,g,site.pt,line,.535,.601 if i<2 else .826)
    for x0,y0,x1,y1 in ((-229.985,-260.331,-224.875,-257.639),
                        (-219.43,-260.376,-215.246,-257.58),
                        (-212.49,-260.308,-198.151,-259.679),
                        (-188.54,-253.79,-188.137,-240.643)):
        for i in range(round((x1-x0)*(y1-y0)*6.4)):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1)
            if any((x-u)**2+(y-v)**2<.282 for u,v in MAPLES):continue
            if site.hit(x,y)[1]!=6:continue
            p=site.pt(x,y,-.036)
            if i%7==0:
                for j in range(6):
                    frond(g,p,radial(i*.34+tau*j/6.),r.uniform(.421,.681),r.choice(FERN))
            elif i%3:
                g.sedge(p,r.uniform(.372,.556),.085)
            else:
                for j in range(5):g.shoot(p,r.uniform(.607,.821),.307,r.choice(FERN))
    site.put("Formal hedges",f)
    site.planting("North and south foliage",g)
    site.view(VIEWS[0],(-222.156,-266.176),(-219.171,-260.73,.751),25.492)
    site.view(VIEWS[1],(-200.914,-267.185),(-205.618,-260.577,1.076),27.72)
    return dict(cameras=list(VIEWS),retained_tree_positions=len(MAPLES),hardscape=[595,598])
