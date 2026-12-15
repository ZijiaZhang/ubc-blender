"""Greenway North and South community gardens at the Farm entrance.
UBC soft landscape 8663 and 3638. Pending user testing.
"""
import bpy
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Gardens import SCANS,SOIL,PLANK,DUST,CEDAR,UP,crop,radial,ground
from LandscapeStudies_Community import Garden
from LandscapeStudies_Engineering import Understory
from Maquette import Form


MODULE="GreenwayPlots"
VIEWS=("OakwoodPlots","RossPlots")
NORTH=((167.994,-2095.232),(161.487,-2085.429),(159.035,-2084.465),
       (151.146,-2089.853),(160.408,-2103.435),(159.561,-2115.284),
       (170.72,-2116.102),(175.1,-2113.128),(164.594,-2097.856))
SOUTH=((209.844,-2155.707),(221.282,-2147.795),(212.781,-2135.249),
       (209.568,-2137.509),(208.273,-2140.898),(207.728,-2146.117),
       (205.917,-2150.635),(194.786,-2158.71),(198.066,-2163.621))


def oakwood():
    # Twenty nearly square plots in the wider and narrower bays.
    for row in range(4):
        for x in (1.772,5.317,8.962):
            yield x,-2.148-3.259*row,2.074,2.074,False
        for x in (1.572,4.942):
            yield x,-15.475-3.395*row,2.089,2.089,False
    # Narrow communal beds tucked into the two southwestern returns.
    for row in range(4):
        yield -2.445,-22.18-1.319*row,2.067,.907,True
    for x in (2.523,5.188):
        for y in (-28.554,-30.281):
            yield x,y,2.038,.918,True


def ross():
    # Outer strip parallel to the Farm driveway. The narrowing arm turns
    # the long axes to preserve a continuous path through the middle.
    for i in range(9):
        for y in (1.336,3.819):
            yield 1.916+3.042*i,y,2.879,1.407,False
    for i in range(7):
        yield 17.835+1.492*i,6.677,1.383,2.897,False
    for i in range(5):
        yield 21.28+1.443*i,10.562,1.319,2.827,False


def plots(site,name,poly,base,beds,seed):
    u=radial(.6)
    v=UP.cross(u)
    rot=u.to_track_quat("X","Z").to_matrix()
    g=Understory(seed)
    r=g.rng
    timber,soil,stakes=Form(),Form(),Form()
    for x,y,length,width,communal in beds:
        xy=Vector(base)+u.xy*x+v.xy*y
        corners=[site.pt(*(xy+u.xy*(a*.5*length)+v.xy*(b*.5*width))) for a in (-1.,1.) for b in (-1.,1.)]
        h=max(q.z for q in corners)+r.uniform(.225,.31)
        depth=h-min(q.z for q in corners)+.113
        p=Vector((*xy,h))
        soil.box(p-UP*(depth*.5),(length-.059,width-.059,depth),SOIL,rot)
        # Slightly weathered upper board, separate corner posts and a buried
        # toe. Height differences are taken up under the lower board.
        for sign in (-1.,1.):
            for d,l,other,t in ((v,width,u,length),(u,length,v,width)):
                edge=p+d*(.5*l-.019)*sign
                for z,size,finish in ((-.054,.159,PLANK),(-.134-(depth-.134)*.5,depth-.134,CEDAR)):
                    scale=(t,.038,size) if d is v else (.038,t-.077,size)
                    timber.box(edge+UP*z,scale,finish,rot)
            for end in (-1.,1.):
                corner=p+u*sign*(length*.5-.082)+v*end*(width*.5-.082)
                timber.box(corner-UP*(depth*.5-.031),(.075,.075,depth+.085),PLANK,rot)
        m=max(2,round(length/.485))
        n=max(2,round(width/.487))
        for j in range(n):
            kind=r.choice((0,2,3,3,4) if communal else (0,1,2,3,4))
            if seed==8663 and kind==1:kind=2
            for k in range(m):
                if r.random()<.146:continue
                a=length*((k+.5)/m-.5)+r.uniform(-.046,.046)
                b=width*((j+.5)/n-.5)+r.uniform(-.043,.043)
                crop(stakes,g,p+u*a+v*b,u,kind)
    site.put(name+" gravel",ground(site,(poly,),DUST,.029))
    site.put(name+" cedar edges",timber,True)
    site.put(name+" fill",soil)
    site.put(name+" climbing supports",stakes)
    site.planting(name+" summer crops",g)


def build(scene):
    site=Garden(scene,"588 | Corrections · Greenway gardens",MODULE,"Greenway crops",
                "UBCV 8663, 3638. UNA Greenway North and South plots. Row layout inferred.")
    for mat,scale in ((SOIL,1.386),(DUST,1.739),(PLANK,1.683)):
        gm.materials[mat]=bpy.data.materials[mat]
        gm.meters[mat]=scale
    plots(site,"Oakwood",NORTH,NORTH[3],oakwood(),8663)
    plots(site,"Ross",SOUTH,SOUTH[-1],ross(),3638)
    site.view(VIEWS[0],(163.543,-2119.086),(164.138,-2109.271,.508),27.23)
    site.view(VIEWS[1],(208.893,-2136.418),(213.916,-2143.211,.462),25.417)
    return dict(cameras=list(VIEWS),beds={"8663":{"individual":20,"communal":8},"3638":{"individual":30}})
