"""Dorothy Somerset Grove and the eastern Chan Centre walk.

The old grove and entry trees are retained at their atlas locations.
NorthArts_Chan owns the western steps and the concert hall. Pending user testing.
"""
from functools import lru_cache
from math import ceil,cos,pi,sin,tau
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Bosque import frond,FERN,GROUND
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,leaf,stalk
from LandscapeStudies_Shore import edges,intersection
from LandscapeStudies_SouthernRoots import SCANS as GROUND_MAP
from Mall_North import _mesh
from Maquette import Form
from NorthArts_Chan import SCANS as CENTRE


MODULE = "SomersetGrove"
VIEWS = ("SomersetGlass","FirTrail","ChanService","CrescentPines")
SCANS = {**GROUND_MAP,**CENTRE}
UP = Vector((0.,0.,1.))
EARTH = "Garden | Earth"
SLAB = "CHAN | Paving"
EDGE = "CHAN | Granite"
ZINC = "Garden | Pewter"
ALLOY = "Garden | Aluminium"
WOOD = "Grove | Fallen cedar"
CORE = "Grove | Pale heartwood"
MOSS = "Grove | Damp bark"
LINE = "Grove | Aged paint"
LOBBY = (
    (-13.74,277.37),(-11.31,278.13),(-9.49,278.23),(-7.92,277.78),(-6.51,277.09),
    (-5.14,276.101),(-.98,276.21),(-.971,276.82),(-.81,278.39),(.025,281.891),
    (1.54,285.37),(5.114,290.583),(7.235,293.045),(9.882,295.541),(13.817,298.86),
    (18.703,301.66),(22.742,303.876),(25.742,304.94),(25.747,308.15),(24.556,310.90),
    (24.273,312.397),(23.782,312.762),(21.879,313.132),(19.665,312.742),
    (18.412,312.31),(16.82,310.59),(15.842,309.048),(14.761,306.553),(13.162,303.569),
    (11.37,301.347),(9.067,299.446),(3.954,295.475),(1.803,293.554),(.581,291.568),
    (-.507,289.46),(-1.743,286.6),(-3.178,284.74),(-6.477,282.532),(-9.066,282.117),
    (-11.125,282.38),(-13.743,283.66))
APPROACH = ((56.72,281.436),(56.09,279.195),(55.102,276.83),(53.55,274.43),
            (51.841,272.24),(49.953,270.32),(47.826,268.737),(45.61,267.204),
            (42.625,265.671),(43.212,264.332),(46.004,265.775),(48.568,267.465),
            (51.011,269.434),(53.29,271.697),(54.593,270.49),(57.677,266.526),
            (58.425,262.68),(58.335,256.51),(57.834,254.398),(68.002,252.15),
            (65.35,264.426),(62.219,281.44))
APRON = ((66.986,306.021),(65.113,310.463),(62.394,309.584),(67.149,296.666),
         (71.239,298.231),(71.687,296.562),(75.723,295.706),(73.66,298.90),(70.52,306.939))
TRAILS = (
    ((3.10,291.67),(1.21,296.29),(-2.41,314.10)),
    ((-2.41,314.10),(12.23,322.44),(40.98,335.25),(70.94,333.98)),
    ((-34.71,293.10),(-16.92,306.82),(-2.41,314.10)),
)


def horizontal_cut(poly,point,sign):
    result=[]
    for (a,b),(c,d) in edges(poly):
        keep=(a-point)*sign>=0.
        if keep:result.append((a,b))
        if keep!=((c-point)*sign>=0.):
            result.append((point,b+(point-a)*(d-b)/(c-a)))
    return result


def apron(poly,pt):
    """Trim each slab against the glass-wall arc and forest-side edge."""
    f=Form()
    segs=edges(poly)
    ys=sorted({v for _,v in poly})
    first=int(ys[0]//1.128)
    for j in range(first,ceil(ys[-1]/1.128)):
        lo,hi=j*1.128+.004,(j+1)*1.128-.004
        breaks=sorted(set([lo,hi,(lo+hi)*.5]+[y for y in ys if lo<y<hi]))
        for y,z in zip(breaks,breaks[1:]):
            if z-y<.0005:continue
            mid=(y+z)*.5
            active=[e for e in segs if min(e[0][1],e[1][1])<mid<max(e[0][1],e[1][1])]
            active.sort(key=lambda e:intersection(e,mid))
            for left,right in zip(active[::2],active[1::2]):
                p=(intersection(left,y),y)
                q=(intersection(right,y),y)
                r=(intersection(right,z),z)
                s=(intersection(left,z),z)
                start=int(min(p[0],s[0])//.564)
                for i in range(start,ceil(max(q[0],r[0])/.564)):
                    outline=horizontal_cut([p,q,r,s],i*.564+.003,1)
                    outline=horizontal_cut(outline,(i+1)*.564-.003,-1)
                    if len(outline)<3:continue
                    points=[pt(x,y,.017) for x,y in outline]
                    faces=[(0,k,k+1) for k in range(1,len(points)-1)
                           if (points[k]-points[0]).cross(points[k+1]-points[0]).z>1e-6]
                    if faces:
                        f.add(points,faces,EDGE if i%12==5 else SLAB)
                    for a,b in edges(points):
                        if (a-b).length<.002:continue
                        if abs(a.x-b.x)<1.e-5 or (abs(a.y-b.y)<1.e-5 and
                                                  min(abs(a.y-lo),abs(a.y-hi))<1.e-5):
                            f.add((a,a-UP*.06,b-UP*.06,b),[(0,1,2,3)],EDGE)
    return f


def strip(pt,start,end,width,form,material,lift):
    a,b=Vector(start),Vector(end)
    d=(b-a).normalized()
    side=Vector((-d.y,d.x))
    n=ceil((b-a).length/.263)
    for j in range(n):
        p,q=a.lerp(b,j/n),a.lerp(b,(j+1)/n)
        form.add([pt(*k,lift) for k in (p-side*width*.5,q-side*width*.5,
                                       q+side*width*.5,p+side*width*.5)],[(0,1,2),(0,2,3)],material)


def loading(pt,box):
    f=Form()
    for j in range(7):
        y=310.74+2.647*j
        strip(pt,(83.34,y),(88.59,y),.092,f,LINE,.011)
        if j==6:continue
        y+=1.3235
        p=pt(87.67,y,.059)
        f.box(p,(.171,1.778,.18),EDGE)
        for s in (-1,1):
            q=pt(87.666,y+s*.535,.149)
            f.stem(q-UP*.03,q+UP*.008,.024,.024,ZINC,6)
        box("Wheel stop",p,(.172,1.775,.182))
    # A brushed apron shares the surveyed edge with the service drive.
    # Drainage grates follow the long threshold parallel to the facade.
    a,b=Vector((68.784,301.783)),Vector((66.001,309.27))
    d=(b-a).normalized()
    edge=Vector((d.y,-d.x))
    for k in range(85):
        q=a.lerp(b,k/84)
        f.stem(pt(*(q-edge*.121),.044),pt(*(q+edge*.121),.044),.011,.011,ZINC,5)
    for t in (-.12,.12):
        strip(pt,a+edge*t,b+edge*t,.024,f,ALLOY,.042)
    return f


def distance(p,a,b):
    v=b-a
    return (p-a-v*max(0.,min(1.,(p-a).dot(v)/v.length_squared))).length


def path_and_floor(pt,hit,trees,col,frame,put):
    r=Random(7147)
    path,wood=Form(),Form()
    links=[]
    for route in TRAILS:
        pts=list(map(Vector,route))
        def heading(i):
            return (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            links.append((a,b))
            n=ceil((b-a).length/.326)
            side1,side2=heading(i),heading(i+1)
            old=None
            for j in range(n+1):
                d=side1.lerp(side2,j/n).normalized()
                across=Vector((-d.y,d.x))
                middle=a.lerp(b,j/n)
                width=.622+.049*sin(.295*j)+r.uniform(-.038,.04)
                row=[]
                for amount in (-1.,-.71,-.355,0.,.355,.71,1.):
                    q=middle+across*amount*width
                    row.append(pt(*q,.017 if abs(amount)<1 else -.005))
                if old:
                    for k in range(6):
                        x,y=(old[k].xy+row[k+1].xy)*.5
                        if hit(x,y)[1] in (1,2,15,16,17):
                            path.add((old[k],row[k],row[k+1],old[k+1]),[(0,1,2),(0,2,3)],EARTH)
                old=row
    if path.f:put("Needle paths",path)
    report={}
    # Wild ground around the glass lobby and three beds around the main
    # theatre. Preserve existing fir and cedar tree origins throughout.
    for label,oid,bounds,step in (
            ("Glass lobby",3114,(-13.42,283.07,15.83,311.39),.664),
            ("Fir trail",3114,(15.86,309.32,56.06,338.41),.836),
            ("Pines",3022,(4.45,254.49,57.995,271.46),.686),
            ("Drive return",11892,(67.28,281.5,86.45,297.93),.631),
            ("East walk",11893,(65.6,250.24,79.33,265.35),.648)):
        x0,y0,x1,y1=bounds
        wild=oid==3114
        g=Understory(411+oid+len(report))
        r=g.rng
        count=0
        for i in range(ceil((x1-x0)/step)):
            for j in range(ceil((y1-y0)/step)):
                x=x0+(i+r.uniform(.24,.76))*step
                y=y0+(j+r.uniform(.24,.76))*step
                z,m,n=hit(x,y)
                if (m not in (1,2) if wild else m!=6) or n<.67:
                    continue
                p=Vector((x,y))
                if any((p-t).length<.476 for t in trees):
                    continue
                if wild and any(distance(p,a,b)<1.015 for a,b in links):
                    continue
                if any(hit(x+u*.316,y+v*.316)[1]!=m for u,v in ((0,1),(0,-1),(1,0),(-1,0))):
                    continue
                foot=Vector((x,y,z-.016))
                drift=sin(.713*x-.628*y)+cos(.247*x+.423*y)
                if drift>.806:
                    colour=r.choice(FERN)
                    first=r.random()*tau
                    for k in range(4):
                        frond(g,foot,radial(first+k*2.4),r.uniform(.346,.559),colour)
                elif drift>-.54:
                    for _ in range(3):
                        g.shoot(foot,r.uniform(.201,.437),.164,r.choice(GROUND))
                else:
                    g.sedge(foot,r.uniform(.141,.288),.239)
                    if wild and r.random()<.178:
                        # Short exposed sections of fallen branches in the duff.
                        angle=r.uniform(0,tau)
                        d=Vector((cos(angle),sin(angle)))
                        q=p+d*r.uniform(.27,.72)
                        if hit(*q)[1] not in (1,2) or any(distance(q,a,b)<.84 for a,b in links):
                            continue
                        start=foot+UP*.059
                        end=pt(*q,.012)
                        core=start.lerp(end,.462)+UP*.035
                        wood.stem(start,core,.036,.031,WOOD,7)
                        wood.stem(core,end,.032,.024,MOSS,7)
                        wood.stem(start,start-(core-start).normalized()*.012,.029,.027,CORE,7)
                count+=1
        if g.faces:
            obj=_mesh(col,frame,"Somerset",np.asarray(g.points),np.asarray(g.faces,"i"),
                      "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
            obj.name=obj.data.name="Somerset | "+label
            obj["ground_source"]="UBCV landscape_soft "+str(oid)
        report[label]=dict(groups=count,fronds_and_shoots=g.shoots,leaflets=g.leaves,blades=g.blades)
    if wood.f:put("Windblown branches",wood)
    return report


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    inv=matrix.inverted()
    site=Grade(scene)
    col=group(scene,"198 | Crescent Road · Dorothy Somerset Grove",MODULE)
    col["source"]="UBCV 3114, 3022, 11892, 11893, 177, 693, 696, 7146–7148. Chan Centre."
    for tag in (EARTH,SLAB,EDGE,ZINC,ALLOY):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.437 if tag==EARTH else 2.245
    for tag,colour in ((LINE,(.54,.518,.421)),(WOOD,(.076,.047,.026)),
                       (CORE,(.176,.119,.061)),(MOSS,(.042,.073,.024))):
        gm.basic(tag,colour,.834,.014,tag)
    @lru_cache(maxsize=135000)
    def hit(x,y):
        return site.hit(*(matrix@Vector((x,y,0))).xy)
    def pt(x,y,d=0.):
        return Vector((x,y,hit(x,y)[0]+d))
    def put(label,f):
        ob=gm.asset(col,"Somerset | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
    def box(label,p,size):
        ob=bpy.data.objects.new("Somerset | "+label,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=p
        ob.empty_display_size=.032
        ob["collider"]="box"
        ob["size_m"]=list(size)
    trees=[]
    for ob in scene.objects:
        if "tree_id" in ob:
            p=inv@ob.matrix_world.translation
            if -15.<p.x<90. and 247.<p.y<340.:
                trees.append(p.xy.copy())
    for label,plan in (("Lobby terrace",LOBBY),("East approach",APPROACH),("Stage apron",APRON)):
        put(label,apron(plan,pt))
    put("Service court",loading(pt,box))
    stats=path_and_floor(pt,hit,trees,col,frame,put)
    for name,start,aim,lens in (
            (VIEWS[0],(5.91,294.41),(11.74,296.53,3.59),18.62),
            (VIEWS[1],(-1.07,307.41),(-6.86,299.59,1.21),23.11),
            (VIEWS[2],(80.98,317.27),(63.19,310.01,3.758),23.62),
            (VIEWS[3],(60.12,261.57),(46.26,263.44,1.412),22.57)):
        camera(col,name,pt(*start,1.65),pt(*aim),lens).parent=frame
    return dict(planting=stats,cameras=list(VIEWS),tree_origins=len(trees),service_spaces=6)
