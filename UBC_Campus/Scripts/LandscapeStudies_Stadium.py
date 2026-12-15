"""Thunderbird Stadium Upper Plaza and eastern landscape islands.

The registered field and building belong to StadiumMall. See the matching
research note for the survey rows and estimated portions. Pending user testing.
"""
from functools import lru_cache
from math import ceil,cos,sin
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Bosque import GROUND
from LandscapeStudies_Shore import edges,intersection
from LandscapeStudies_Totem import CAST,FIELD,PALE,WET,SCANS
from Mall_North import _mesh
from Maquette import Form


MODULE = "StadiumGround"
VIEWS = ("UpperPlaza","RoundLawn","StadiumIsland")
WHITE = "Upper Plaza | Worn thermoplastic"
FADE = "Upper Plaza | Abraded stripe"
UP = Vector((0.,0.,1.))
# Common circular fit through the boundaries of both pedestrian strips.
ARC = (-186.629331,-1544.9572)
RADIUS = 143.3993
PATHS = {
    336:((-43.324,-1555.659),(-42.982,-1547.564),(-43.986,-1547.561),(-44.155,-1552.97),
         (-44.494,-1558.133),(-45.033,-1563.515),(-45.761,-1568.874),(-46.634,-1573.972),
         (-48.371,-1582.013),(-49.662,-1586.879),(-48.857,-1587.516),(-47.371,-1581.863),
         (-46.052,-1575.935),(-44.966,-1569.96),(-44.113,-1563.946)),
    338:((-46.496,-1511.718),(-47.836,-1510.896),(-46.333,-1517.677),(-44.979,-1526.054),
         (-44.112,-1534.492),(-43.738,-1542.966),(-42.807,-1542.967),(-43.119,-1535.016),
         (-43.879,-1527.093),(-45.083,-1519.222)),
}
ROUTE = ((-70.826,-1482.139),(-66.913,-1492.451),(-62.627,-1504.833),
         (-60.351,-1515.258),(-58.975,-1524.148),(-57.97,-1535.578),(-57.864,-1546.373),
         (-58.605,-1558.808),(-59.346,-1565.37),(-60.669,-1572.937),(-63.209,-1583.521),
         (-65.641,-1591.047))
BEDS = {
    545:((-48.857,-1587.516),(-49.662,-1586.879),(-50.476,-1589.946),(-50.366,-1590.995),
         (-49.847,-1591.966),(-48.995,-1592.664),(-47.942,-1592.98),(-47.118,-1592.936),
         (-46.384,-1592.673),(-45.719,-1592.186),(-45.248,-1591.565)),
    586:((-24.987,-1570.136),(-25.467,-1569.462),(-26.806,-1569.742),(-27.547,-1574.78),
         (-28.492,-1579.637),(-29.751,-1585.531),(-30.828,-1589.533),(-36.344,-1590.766),
         (-37.107,-1591.218),(-37.649,-1591.9),(-37.903,-1592.658),(-33.142,-1592.116),
         (-29.345,-1591.047),(-26.162,-1589.832),(-25.587,-1589.446),(-25.494,-1588.623),
         (-28.013,-1585.956),(-25.749,-1574.761)),
    618:((-23.144,-1544.903),(-24.574,-1544.067),(-24.878,-1544.649),(-25.025,-1551.939),
         (-25.473,-1559.815),(-26.192,-1567.075),(-25.711,-1567.38),(-24.368,-1566.578),
         (-23.885,-1561.064),(-23.292,-1551.983)),
    631:((-54.415,-1510.532),(-56.035,-1506.481),(-60.02,-1504.939),(-56.404,-1525.138),
         (-52.84,-1523.145),(-51.759,-1522.35),(-52.42,-1517.27)),
    632:((-23.811,-1529.215),(-24.679,-1522.742),(-25.903,-1522.147),(-26.395,-1522.792),
         (-26.388,-1523.699),(-24.865,-1541.369),(-24.096,-1541.861),(-23.38,-1542.175),
         (-23.026,-1541.626)),
    635:((-39.88,-1512.292),(-39.563,-1510.895),(-42.027,-1510.939),(-44.114,-1510.747),
         (-48.17,-1509.391),(-47.836,-1510.896),(-46.593,-1511.672),(-39.986,-1514.134)),
    660:((-35.993,-1488.222),(-36.837,-1487.715),(-38.651,-1486.961),(-40.577,-1486.575),
         (-41.557,-1486.525),(-43.509,-1486.715),(-45.384,-1487.282),(-47.111,-1488.206),
         (-47.898,-1488.79),(-49.281,-1490.177),(-50.366,-1491.809),(-50.783,-1492.697),
         (-51.347,-1494.576),(-51.534,-1496.53),(-51.483,-1497.512),(-51.095,-1499.439),
         (-50.761,-1500.365),(-49.832,-1502.099),(-48.583,-1503.619),(-47.063,-1504.867),
         (-45.332,-1505.796),(-43.453,-1506.369),(-41.501,-1506.564),(-39.548,-1506.375),
         (-38.052,-1505.911),(-36.787,-1505.388),(-35.73,-1504.706),(-34.363,-1503.493),
         (-33.384,-1502.171),(-32.564,-1500.583),(-31.929,-1498.969),(-31.665,-1497.21),
         (-31.695,-1495.497),(-32.075,-1493.995),(-33.014,-1491.468),(-33.638,-1490.488),
         (-34.474,-1489.47)),
    10521:((-25.395,-1498.511),(-27.293,-1496.355),(-27.704,-1499.738),(-28.842,-1503.027),
           (-29.947,-1504.952),(-31.413,-1506.51),(-34.776,-1509.368),(-34.575,-1511.431),
           (-29.128,-1506.999),(-26.81,-1519.522),(-25.203,-1520.112),(-24.843,-1519.493),
           (-27.762,-1505.584),(-27.148,-1505.227),(-21.008,-1507.694),(-21.941,-1504.181),
           (-23.449,-1501.192)),
}


def section(form,a,b,k):
    n=len(a)
    form.add(a+b,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],k)


def kerbs(hit,report):
    form=Form()
    for key,ring in BEDS.items():
        indices=[Vector((*p,0.)) for p in ring]
        def normal(i):
            a,b,c=indices[i-1],indices[i],indices[(i+1)%len(indices)]
            before=(b-a).normalized()
            after=(c-b).normalized()
            return UP.cross((before+after).normalized())
        for index,(a,b) in enumerate(edges(indices)):
            u,v=normal(index),normal((index+1)%len(indices))
            n=max(1,round((b-a).length/1.31))
            for j in range(n):
                previous=None
                for t in (.004,.33,.67,.996):
                    s=(j+t)/n
                    p=a.lerp(b,s)
                    p.z=hit(*p.xy)[0]
                    left=u.lerp(v,s).normalized()
                    ring=[p+left*d+UP*h for d,h in ((-.087,-.067),(.087,-.067),(.087,.109),
                          (.062,.134),(-.062,.134),(-.087,.109))]
                    if previous is not None:
                        section(form,previous,ring,CAST if (index+j)%7 else PALE)
                    if t==.004:
                        form.add(ring,[(5,4,3,2,1,0)],WET)
                    elif t==.996:
                        form.add(ring,[(0,1,2,3,4,5)],WET)
                    previous=ring
                report["kerbstones"]+=1
    return form


def walks(hit,report):
    out=Form()
    rng=Random(336)
    def slab(p,q,r,s):
        points=[(x,y,hit(x,y)[0]+.017) for x,y in (p,q,r,s)]
        out.add(points+[(x,y,z-.044) for x,y,z in points],
                [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                rng.choice((FIELD,CAST,CAST,PALE)))
    for oid,poly in PATHS.items():
        segs=edges(poly)
        ys=sorted({y for _,y in poly})
        lo,hi=ys[0],ys[-1]
        count=ceil((hi-lo)/1.18)
        for j in range(count):
            a=lo+(hi-lo)*j/count+.004
            b=lo+(hi-lo)*(j+1)/count-.004
            breaks=sorted({a,b,(a+b)*.5,*[y for y in ys if a<y<b]})
            for u,v in zip(breaks,breaks[1:]):
                mid=(u+v)*.5
                active=[e for e in segs if min(e[0][1],e[1][1])<mid<max(e[0][1],e[1][1])]
                active.sort(key=lambda e:intersection(e,mid))
                if len(active)!=2 or v-u<.003:
                    continue
                left,right=active
                x1,x2=intersection(left,u),intersection(right,u)
                x3,x4=intersection(left,v),intersection(right,v)
                if min(x2-x1,x4-x3)>.053:
                    slab((x1+.01,u),(x2-.01,u),(x4-.01,v),(x3+.01,v))
            report["path_units"]+=1
    # The stadium-side route uses the recorded path centres, offset clear
    # of the parking islands. Preserve the approach to the entry at 5957.
    line=[Vector(p) for p in ROUTE]
    def tangent(i):
        return (line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized()
    for i,(a,b) in enumerate(zip(line,line[1:])):
        t0,t1=tangent(i),tangent(i+1)
        left=Vector((-t0.y,t0.x))
        right=Vector((-t1.y,t1.x))
        n=round((b-a).length/1.49)
        for j in range(n):
            def p(t,d):
                f=(j+t)/n
                return a.lerp(b,f)+left.lerp(right,f).normalized()*d
            for d,e in ((-.724,-.004),(.004,.724)):
                for t in range(3):
                    s=.003+t*.994/3
                    end=s+.994/3
                    slab(p(s,d),p(end,d),p(end,e),p(s,e))
                report["path_units"]+=1
    # The upper entry apron is concrete. Model this central stretch inside
    # parking 43 and finish short of the arc walk and projecting portals.
    rmin,rmax=132.28,142.61
    for j in range(17):
        for i in range(6):
            finish=rng.choice((FIELD,FIELD,FIELD,CAST,PALE))
            top=[]
            for v in range(6):
                angle=((j+.003+.994*v/5)/17.-.5)*.231
                for u in range(6):
                    radius=rmin+(rmax-rmin)*(i+.003+.994*u/5)/6.
                    x=ARC[0]+radius*cos(angle)
                    y=ARC[1]+radius*sin(angle)
                    top.append((x,y,hit(x,y)[0]+.017))
            triangles=[]
            for u in range(5):
                for v in range(5):
                    k=u+v*6
                    triangles.extend(((k,k+1,k+7),(k,k+7,k+6)))
            out.add(top,triangles,finish)
            perimeter=(0,1,2,3,4,5,11,17,23,29,35,34,33,32,31,30,24,18,12,6)
            for a,b in edges(perimeter):
                x,y,z=top[a]
                xx,yy,zz=top[b]
                out.add([top[a],(x,y,z-.061),(xx,yy,zz-.061),top[b]],[(0,1,2,3)],WET)
            report["apron_panels"]+=1
    return out


def stripes(hit,report):
    """Parking bays follow the arc between measured walks and planted islands."""
    form=Form()
    rng=Random(1545)
    def line(a,b,width):
        length=(b-a).length
        k=ceil(length/.31)
        w=UP.cross((b-a).normalized())*width*.5
        for i in range(k):
            u=a.lerp(b,i/k)
            v=a.lerp(b,(i+1)/k)
            p=[u-w,v-w,v+w,u+w]
            if any(hit(*q.xy)[1] in (5,6) for q in p):
                continue
            for q in p:
                inside=(132.28**2<(q.x-ARC[0])**2+(q.y-ARC[1])**2<142.61**2 and
                        abs(q.y-ARC[1])<.1155*(q.x-ARC[0]))
                q.z=hit(*q.xy)[0]+(.029 if inside else .011)
            form.add(p,[(0,1,2),(0,2,3)],WHITE if rng.random()>.11 else FADE)
    def ring(r,a):
        return Vector((ARC[0]+r*cos(a),ARC[1]+r*sin(a),0.))
    for start,end in ((137.62,142.56),(144.26,149.48),(155.68,160.82),(163.87,168.93)):
        for sign in (-1,1):
            total=12 if sign==-1 else 10
            angle=2.658/((start+end)*.5)
            for j in range(total+1):
                a=sign*(.026+j*angle)
                line(ring(start,a),ring(end,a),.092)
            report["bays"]+=total
    # Pedestrian corridor from the two breaks in the arc out to the east.
    for j in range(25):
        x=-55.84+1.49*j
        if -44.2<x< -42.2 or -25.4<x< -22.8:
            continue
        line(Vector((x,-1546.95,0)),Vector((x,-1544.81,0)),.374)
    return form


def verdure(col,frame,hit,report):
    for oid,poly in BEDS.items():
        g=Understory(202610+oid)
        r=g.rng
        segments=edges(poly)
        lawn=oid==660
        step=.224 if lawn else .34
        y=min(v for _,v in poly)+step*.5
        ymax=max(v for _,v in poly)
        while y<ymax:
            xs=sorted(intersection(e,y) for e in segments
                      if min(e[0][1],e[1][1])<y<max(e[0][1],e[1][1]))
            for lo,hi in zip(xs[::2],xs[1::2]):
                n=int((hi-lo)/step)
                for i in range(n):
                    x=lo+(hi-lo)*(i+r.uniform(.23,.77))/n
                    v=y+r.uniform(-.09,.09)
                    if lawn and (x+41.55)**2+(v+1496.54)**2<74. and r.random()<.91:
                        continue
                    z,m,nz=hit(x,v)
                    if m!=(5 if lawn else 6) or nz<.78:
                        continue
                    gap=.18 if lawn else .263
                    if any(hit(x+a*gap,v+b*gap)[1]!=m for a,b in ((0,1),(0,-1),(1,0),(-1,0))):
                        continue
                    p=Vector((x,v,z-.007))
                    if lawn:
                        g.sedge(p,r.uniform(.056,.116),.14+.085*sin(.41*x+.93*v))
                    elif r.random()<.45+.26*sin(1.17*x-.72*v):
                        g.sedge(p,r.uniform(.19,.397),r.uniform(.07,.24))
                    else:
                        colour=r.choice(GROUND)
                        for _ in range(3):
                            g.shoot(p,r.uniform(.26,.51),.116,colour)
            y+=step
        if not g.faces:
            continue
        ob=_mesh(col,frame,"Upper Plaza",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name="Upper Plaza | "+("Windblown lawn " if lawn else "Low planting ")+str(oid)
        ob["ground_source"]="UBCV landscape_soft "+str(oid)
        report["beds"][str(oid)]=dict(blades=g.blades,shoots=g.shoots)


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    site=Grade(scene)
    col=group(scene,"178 | Thunderbird Stadium · Upper plaza",MODULE)
    col["source"]="UBCV 43, 336, 338, 490, 5959, 545, 586, 618, 631, 632, 635, 660 and 10521."
    @lru_cache(maxsize=106000)
    def hit(x,y):
        return site.hit(*(matrix@Vector((x,y,0))).xy)
    report=dict(cameras=list(VIEWS),kerbstones=0,path_units=0,apron_panels=0,bays=0,beds={})
    for tag in (CAST,FIELD,WET,PALE):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.934
    gm.basic(WHITE,(.604,.573,.488),.746,.016,WHITE)
    gm.basic(FADE,(.348,.329,.282),.803,.017,FADE)
    for label,f in (("Cast island kerbs",kerbs(hit,report)),("Arc walks",walks(hit,report)),
                    ("Worn parking lines",stripes(hit,report))):
        ob=gm.asset(col,"Upper Plaza | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
        if label=="Cast island kerbs":
            ob["collider"]="mesh"
    verdure(col,frame,hit,report)
    def point(x,y,h):
        return x,y,hit(x,y)[0]+h
    for name,start,aim,lens in (
            (VIEWS[0],(-31.63,-1545.91),(-59.63,-1545.72,4.72),20.6),
            (VIEWS[1],(-44.71,-1509.11),(-37.17,-1497.52,.57),22.78),
            (VIEWS[2],(-43.28,-1538.79),(-48.08,-1512.83,.82),21.86)):
        camera(col,name,point(*start,1.643),point(*aim),lens).parent=frame
    bpy.context.view_layer.update()
    return report
