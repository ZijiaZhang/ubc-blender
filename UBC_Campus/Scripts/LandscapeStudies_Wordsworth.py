"""Webber Lane water garden. Pending user testing.

Low slope at VWF10082 allows a continuous waterline. The south-west
corner of Wordsworth and the pedestrian greenway remain open.
"""
from math import pi,sin,cos,tau
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,rail
from LandscapeStudies_College import blossom
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE,SLAB
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import reed,FLASH
from LandscapeStudies_Village import WATER
from Maquette import Form


MODULE="WordsworthGardens"
VIEWS=("WordsworthGreen","WordsworthLane")
NORTH=Vector((316.441,-2010.32))
SOUTH=Vector((327.172,-2043.89))
DARK="Webber | Basalt"
TIPS=((.041,.123,.044),(.092,.174,.051),(.047,.121,.058))


def water_assets():
    for name in (STONE,FLASH):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.395


def pad(g,p,direction,size,bloom):
    n=13
    r=g.rng
    ring=[p]
    for j in range(n):
        angle=direction+tau*j/n
        rise=sin(j*4.371)*size*.046
        ring.append(p+radial(angle)*size+UP*rise)
    g.part(ring,[(0,j,j+1) for j in range(1,n)],r.choice(TIPS),[.433]+[r.uniform(.918,1.226) for _ in range(n)])
    if bloom:blossom(g,p+UP*.026,.083,(.789,.684,.587),True)


def build(scene):
    site=Garden(scene,"418 | Wordsworth · Water garden",MODULE,"Webber garden",
                "VWF10082, UBCV 13884 and Hapa Wordsworth 2022 landscape ground plan.")
    water_assets()
    gm.basic(DARK,(.065,.082,.078),.712,.0,DARK)
    g=Understory(10082)
    r=g.rng
    f,surface,stones=Form(),Form(),Form()
    axis=(SOUTH-NORTH).normalized().to_3d()
    side=UP.cross(axis)
    rot=axis.to_track_quat('X','Z').to_matrix()
    n=47
    def place(t,w,z=81.759):
        return Vector((*NORTH.lerp(SOUTH,t),z))+side*w
    for i in range(n):
        a,b=i/n,(i+1)/n
        p=place(a,-1.303)
        q=place(b,-1.303)
        surface.add((p,q,place(b,1.303),place(a,1.303)),[(0,1,2),(0,2,3)],WATER)
        for s in (-1,1):
            mid=place((a+b)*.5,1.252*s)
            f.box(mid-UP*.185,((q-p).length-.004,.116,.489),DARK,rot)
            f.box(mid+UP*.099,((q-p).length-.005,.146,.078),EDGE,rot)
            for j in range(6):
                w=1.335+r.uniform(.086,.739 if s==1 else 1.926)
                point=place(r.uniform(a,b),w*s)
                ground=site.pt(*point.xy,-.022)
                if site.hit(*point.xy)[1]!=6:continue
                if j==0:
                    boulder(stones,r,ground,r.uniform(.177,.339),STONE)
                elif j==1:
                    reed(g,ground,r.uniform(.45,.816))
                else:
                    g.sedge(ground,r.uniform(.219,.459),.157)
        if i in (4,8,17,28,29,36,44):
            mid=place((a+b)*.5,r.choice((-.621,.621)),81.777)
            for j in range(8):
                p=mid+radial(j*2.399)*r.uniform(.072,.492)
                pad(g,p,r.uniform(.0,tau),r.uniform(.064,.116),j==1)
            rail(surface,[mid+radial(i*.048)*.519 for i in range(22)],.004,FLASH,4)
    for t in (0.,1.):
        mid=place(t,.0)
        f.box(mid-UP*.153,(.137,2.613,.472),DARK,rot)
        f.box(mid+UP*.104,(.157,2.66,.081),SLAB,rot)
    site.put("Jointed rim",f,True)
    site.put("Reflecting strip",surface)
    site.put("Margin boulders",stones)
    site.planting("Rushes and pads",g)
    site.view(VIEWS[0],(321.775,-2011.116),(319.016,-2018.271,.086),24.65)
    site.view(VIEWS[1],(331.472,-2044.806),(325.104,-2037.982,.35),25.273)
    return dict(cameras=list(VIEWS),water="VWF10082",soft=13884)
