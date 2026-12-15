"""Waterfall beside Xwi7xwa Library. Pending user testing.

VWF10011 is outside the 11.922 m court cut. Keep the cut and approach intact.
"""
from math import sin,cos,tau
from mathutils import Vector
from LandscapeStudies_Acadia import SCANS,rail,CEDAR
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Gateways import fern
from LandscapeStudies_MainMall import BARK
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import FLASH
from LandscapeStudies_Village import WATER
from LandscapeStudies_Wordsworth import water_assets
from Maquette import Form
import bpy
import Garden_Materials as gm


MODULE="CourtyardGardens"
VIEWS=("CourtGreen","CourtWalk")
HIGH=Vector((-278.425,-74.165))
LOW=Vector((-276.630,-70.645))
DIRECTION=(LOW-HIGH).normalized().to_3d()
ACROSS=UP.cross(DIRECTION)


def driftwood(f,a,b,radius,r):
    d=(b-a).normalized()
    f.stem(a,b,radius,radius*.77,BARK,15)
    f.stem(a-d*.007,a,radius*.82,radius*.82,CEDAR,11)
    for i in range(4):
        joint=b.lerp(a,r.uniform(.0,.28))
        q=joint+d*r.uniform(.17,.369)+radial(i*1.53)*r.uniform(.12,.369)+UP*r.uniform(-.11,.129)
        f.stem(joint,q,.042,.018,BARK,8)
        f.stem(q,q+d*r.uniform(.081,.18)+UP*.067,.018,.004,BARK,6)


def build(scene):
    site=Garden(scene,"498 | Courtyards · Xwi7xwa waterfall",MODULE,"Longhouse water",
                "UBCV VWF10011. Xwi7xwa Library design notes and UBC Reports.")
    water_assets()
    gm.materials[BARK]=bpy.data.materials[BARK]
    gm.meters[BARK]=1.4
    f,rock,logs=Form(),Form(),Form()
    g=Understory(10011)
    r=g.rng
    def pt(t,u,h=.0):
        return site.pt(*(HIGH.lerp(LOW,t)+ACROSS.xy*u),h)
    # The diagonal fall crosses a second slope. Set each sill to the high
    # bank and turn the low side down into the supporting original terrain.
    n=7
    sill=[max(pt(j/n,.36*k).z for k in (-1,0,1))+.134 for j in range(n+1)]
    def row(t,height):
        return [Vector((*pt(t,(u-6)*.067).xy,height+.004*sin(u*1.907+t))) for u in range(13)]
    for j in range(n):
        a,b=j/n,(j+1)/n
        h=sill[j]
        low=sill[j+1]
        for side in (-1.,1.):
            # Exposed stones vary in size with the local difference in grade.
            for i in range(4):
                t=a+(b-a)*r.random()
                p=pt(t,side*r.uniform(.403,.567))
                m=max(1,int((h-p.z)/.238)+1)
                for k in range(m):
                    q=p.lerp(Vector((*p.xy,h-.081)),(k+1)/m)
                    boulder(rock,r,q,r.uniform(.211,.337),r.choice((STONE,EDGE,STONE)))
        rows=[row(a,h),row(b-.031,h-.019)]
        rows.extend(row(b-.031+.031*k/6.,(h-.019)*(1.-(k/6.)**2)+low*(k/6.)**2)
                    for k in range(1,7))
        for first,last in zip(rows,rows[1:]):
            for u in range(12):
                f.add((first[u],last[u],last[u+1],first[u+1]),[(0,1,2),(0,2,3)],WATER)
            for k in (0,12):
                x,y=first[k],last[k]
                f.add((x,y,y-UP*1.246,x-UP*1.246),[(0,1,2,3)],STONE)
        for i in range(10):
            u=r.randint(1,11)
            path=[v[u]+UP*.006 for v in rows[1:]]
            rail(f,path,r.uniform(.002,.006),FLASH,4)
            q=path[-1]+radial(i*.663)*r.uniform(.012,.083)
            f.stem(q,q+UP*r.uniform(.011,.094),.007,.003,FLASH,4)
    for t,i in ((.0,0),(1.,-1)):
        a,b=row(t,sill[i])[::12]
        f.add((a,b,b-UP*1.24,a-UP*1.24),[(0,1,2,3)],STONE)
    driftwood(logs,pt(.063,-.606,.242),pt(.548,-.731,.33),.149,r)
    driftwood(logs,pt(.481,.501,.374),pt(.949,.542,.317),.129,r)
    for j in range(69):
        p=pt(r.uniform(.077,1.235),-r.uniform(.759,2.544),-.033)
        if site.hit(*p.xy)[1]==6:fern(g,p,r.uniform(.31,.66),r.randint(4,7))
    site.put("Cascade and foam",f)
    site.put("Glacial stone steps",rock)
    site.put("Driftwood",logs)
    site.planting("Sword fern verge",g)
    site.view(VIEWS[0],(-279.693,-70.744),(-277.667,-72.617,.729),23.94)
    site.view(VIEWS[1],(-278.068,-68.493),(-277.327,-71.747,.611),23.72)
    return dict(cameras=list(VIEWS),water="VWF10011")
