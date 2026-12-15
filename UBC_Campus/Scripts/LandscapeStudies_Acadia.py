"""Acadia Park playground and Commonsblock greenway. Pending user testing.

UBCV grade and landscape_hard 843 and 619 define the limits. The equipment
arrangement is an interpretation of the UBC Graduate School description.
"""
from functools import lru_cache
from math import ceil,cos,pi,sin,tau
import bpy
from mathutils import Matrix,Vector
import numpy as np
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Crescent import SCANS,apron,edges,SLAB,EDGE,ZINC,ALLOY,UP
from LandscapeStudies_Bosque import frond,GROUND,FERN
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from Mall_North import _mesh
from Maquette import Form


MODULE = "AcadiaGreen"
VIEWS = ("AcadiaPlay","AcadiaWalk","AcadiaMaples")
CEDAR = "Garden | Cedar"
IRON = "Acadia | Graphite"
SKY = "Acadia | Lagoon"
PEAR = "Acadia | Willow"
SUN = "Acadia | Saffron"
ROPE = "Acadia | Red cord"
PLAY = (
    (780.73,-970.60),(776.06,-975.22),(761.22,-975.19),(759.31,-973.53),
    (759.30,-970.19),(754.84,-965.29),(754.67,-962.91),(758.07,-959.56),
    (775.77,-959.50),(780.71,-964.48))
COURT = (
    (811.18,-1021.06),(811.11,-1004.38),(810.88,-1003.41),(810.51,-1002.53),
    (809.96,-1001.69),(809.3,-1001.),(808.8,-1000.68),(808.8,-1000.04),
    (786.67,-1000.14),(786.68,-1002.02),(782.14,-1001.48),(778.29,-1000.45),
    (776.99,-999.89),(759.74,-999.66),(752.65,-1000.16),(750.33,-1000.91),
    (750.31,-1020.37),(749.36,-1020.37),(749.29,-1003.73),(748.98,-1002.12),
    (747.88,-1001.35),(746.01,-1001.81),(746.01,-991.85),(747.89,-992.28),
    (748.79,-991.59),(749.39,-990.82),(749.32,-947.),(750.79,-947.),
    (750.54,-990.75),(749.61,-992.58),(749.63,-993.29),(750.13,-993.92),
    (752.87,-994.46),(760.36,-994.47),(768.01,-993.98),(775.87,-992.94),
    (777.8,-992.41),(782.65,-992.04),(783.59,-991.18),(783.97,-990.71),
    (784.5,-989.73),(784.98,-986.96),(784.89,-947.),(786.11,-947.),
    (786.18,-987.36),(785.82,-991.01),(785.85,-991.86),(789.66,-992.01),
    (803.1,-991.92),(804.28,-991.7),(804.76,-991.06),(804.62,-990.16),
    (806.66,-989.59),(806.96,-986.88),(809.19,-986.71),(809.51,-982.38),
    (812.25,-982.37),(812.34,-987.29),(815.73,-991.56),(819.55,-991.54),
    (819.56,-1045.94),(810.17,-1045.94))


def rail(f,points,r,material,segments=8):
    for a,b in zip(points,points[1:]):
        f.stem(a,b,r,r,material,segments)


def slide(f,pt,start,heading,reach,colour):
    # Swept rolled polymer section. A separate underside and curled lips
    # make the channels solid even when viewed looking up from the green.
    d=Vector((*heading,0.))
    side=UP.cross(d)
    bottom=pt(*(start+d*reach).xy,.294)
    rim=((-0.39,.223),(-.358,.248),(-.326,.239),(-.266,.047),(-.215,.008),
         (0.,0.),(.215,.008),(.266,.047),(.326,.239),(.358,.248),(.39,.223),
         (.362,.014),(.279,-.046),(0.,-.057),(-.279,-.046),(-.362,.014))
    n=len(rim)
    points=[]
    faces=[]
    for j in range(33):
        t=j/32.
        q=start.lerp(bottom,t)
        q.z=start.z+(bottom.z-start.z)*(.5-.5*cos(t*pi))
        for u,z in rim:
            points.append(q+side*u+UP*z)
        if j:
            k=j*n
            faces.extend((k+i-n,k+i,k+(i+1)%n,k+(i+1)%n-n) for i in range(n))
    faces.extend([tuple(range(n)),tuple(reversed(range(n*32,n*33)))])
    f.add(points,faces,colour)
    for u in (-.27,.27):
        p=bottom+side*u-d*.37
        f.stem(pt(*p.xy,-.121),p,.047,.047,IRON,10)


def play_set(pt):
    f=Form()
    # Two timber decks with handrails, climbing net, slatted footbridge
    # and three slide lanes. Each post extends to its own terrain contact.
    first=pt(764.47,-966.4,1.725)
    last=pt(769.93,-966.4,1.396)
    for i,p in enumerate((first,last)):
        colour=SKY if i==0 else PEAR
        def at(x,y,z):return p+Vector((x,y,z))
        for a in (-.857,.857):
            for b in (-.857,.857):
                u=at(a,b,0)
                f.stem(pt(*u.xy,-.19),u+UP*1.923,.072,.072,ZINC,14)
                for h in (-.085,.164,.961,1.885):
                    f.stem(u+UP*(h-.033),u+UP*(h+.033),.084,.084,colour,12)
            f.box(at(a,0.,-.117),(.092,1.8,.118),IRON)
        for k in range(14):
            f.box(at(0.,(k-6.5)*.123,-.048),(1.73,.114,.09),CEDAR)
        for h in (.156,.94):
            f.stem(at(-.857,.857,h),at(.857,.857,h),.023,.023,colour,10)
        for k in range(15):
            q=at((k-7)*.109,.857,.156)
            f.stem(q,q+UP*.792,.012,.012,ALLOY,8)
        # Hipped canopy with a contrasting folded fascia.
        rim=[at(u,v,1.97) for u,v in [(-1.,-1.),(1.,-1.),(1.,1.),(-1.,1.)]]
        roof=at(0.,0.,2.528)
        for a,b in edges(rim):
            f.add([a,b,roof,a-UP*.068,b-UP*.068,roof-UP*.063],
                  [(0,1,2),(5,4,3),(0,3,4,1)],colour)
            f.stem(a,roof,.027,.027,ALLOY,7)
        f.stem(roof,roof+UP*.054,.091,.068,SUN,12)
    for d in (-.403,.403):
        slide(f,pt,first+Vector((d,-.858,.008)),(0.,-1.),3.881,SKY)
    slide(f,pt,last+Vector((0.,-.857,.006)),(0.,-1.),3.271,SUN)
    for d in (-.64,.64):
        a=last+Vector((.854,d,.016))
        b=pt(a.x+2.348,a.y,.058)
        f.stem(a,b,.054,.054,IRON,10)
        f.stem(a+UP*.817,b+UP*.815,.033,.033,PEAR,9)
        for j in range(10):
            q=a.lerp(b,j/9)
            f.stem(q,q+UP*.82,.014,.014,ZINC,7)
            if d<0.:
                f.box(q+Vector((.094,.64,-.054)),(.269,1.222,.079),CEDAR)
    # The two moving rail profiles share a shallow catenary.
    def walk(t,u,h):
        v=first.lerp(last,t)
        v.x+=.857*(1.-2.*t)
        return v+Vector((0.,u,h-.277*4.*t*(1.-t)))
    for j in range(21):
        f.box(walk((j+.5)/21,0.,-.041),(.162,1.476,.081),CEDAR)
    for d in (-.724,.724):
        for height in (-.026,.889,.441):
            rail(f,[walk(j/21,d,height) for j in range(22)],.022 if height>.8 else .015,ROPE)
        for j in range(22):
            f.stem(walk(j/21,d,-.042),walk(j/21,d,.892),.012,.012,ROPE,7)
    net=first+Vector((-.857,0.,.0))
    def knot(t,q):
        a=net+Vector((0.,q,.01))
        return a.lerp(pt(a.x-1.907,a.y,.083),t)-UP*(.125*sin(pi*t))
    for j in range(8):
        rail(f,[knot(k/9,(j-3.5)*.21) for k in range(10)],.016,ROPE)
    for k in range(10):
        rail(f,[knot(k/9,(j-3.5)*.21) for j in range(8)],.014,ROPE)
    for d in (-.735,.735):
        f.stem(knot(0.,d),knot(1.,d)-UP*.242,.04,.04,SKY,10)
    return f


def rope_peak(pt):
    f=Form()
    pole=pt(775.81,-966.17)
    f.stem(pole-UP*.219,pole+UP*3.36,.107,.081,ALLOY,16)
    f.stem(pole+UP*3.33,pole+UP*3.478,.132,.103,PEAR,14)
    for i in range(8):
        angle=tau*i/8.
        foot=pole+Vector((cos(angle),sin(angle),0))*2.611
        foot=pt(*foot.xy,.081)
        f.stem(foot-UP*.214,foot,.067,.067,ZINC)
        f.stem(foot,pole+UP*3.281,.021,.021,ROPE)
        for j in range(8):
            t=(j+.5)/9.
            points=[]
            for k in range(4):
                a=angle+tau*k/24.
                q=pole+Vector((cos(a),sin(a),0))*2.611
                points.append(pt(*q.xy,.081).lerp(pole+UP*3.281,t)-UP*(.056*sin(pi*k/3)))
            rail(f,points,.014,ROPE,6)
            f.stem(points[0]-UP*.031,points[0]+UP*.036,.037,.037,IRON)
    return f


def park_bench(pt,x,y,yaw):
    f=Form()
    rot=Matrix.Rotation(yaw,3,'Z')
    o=pt(x,y,.012)
    def p(u,v,h):return o+rot@Vector((u,v,h))
    for i in range(6):
        f.box(p(0.,(i-2.5)*.079,.433),(1.879,.071,.05),CEDAR,rot)
    for i in range(4):
        f.box(p(0.,.201+.019*i,.568+.088*i),(1.879,.054,.074),CEDAR,
              rot@Matrix.Rotation(-.212,3,'X'))
    for u in (-.713,.713):
        for v in (-.184,.187):
            q=p(u,v,.394)
            f.stem(pt(*q.xy,-.087),q,.034,.034,IRON,10)
            f.stem(p(u,v,.414),p(u,v,.464),.008,.008,ALLOY,7)
        rail(f,[p(u,-.22,.394),p(u,.204,.394),p(u,.289,.887)],.033,IRON)
        rail(f,[p(u,-.174,.401),p(u,-.174,.657),p(u,.236,.657)],.023,IRON)
    return f


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    site=Grade(scene)
    col=group(scene,"208 | Acadia Park · Commonsblock walk",MODULE)
    col["source"]="UBCV 843 and 619. UBC Graduate School. Equipment dimensions and layout inferred."
    for tag in (CEDAR,SLAB,EDGE,ZINC,ALLOY):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.667 if tag==CEDAR else 2.26
    for tag,rgb in ((IRON,(.038,.046,.052)),(SKY,(.014,.194,.286)),(SUN,(.844,.342,.014)),
                    (PEAR,(.249,.428,.066)),(ROPE,(.428,.043,.024))):
        gm.basic(tag,rgb,.62 if tag==ROPE else .336,.358 if tag==IRON else .025,tag)
    @lru_cache(maxsize=104000)
    def hit(x,y):
        return site.hit(*(matrix@Vector((x,y,0.))).xy)
    def pt(x,y,d=0.):
        return Vector((x,y,hit(x,y)[0]+d))
    def put(label,f,solid=False):
        ob=gm.asset(col,"Acadia | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid:ob["collider"]="mesh"
    put("Commons court",apron(COURT,pt))
    put("Slide decks",play_set(pt),True)
    put("Web climber",rope_peak(pt),True)
    # Leave the GIS concrete surface visible. A segmented timber edge
    # stops at both east and west entries to the play area.
    border=Form()
    for i,(a,b) in enumerate(edges(PLAY)):
        if i in (4,9):continue
        p,q=Vector(a),Vector(b)
        n=ceil((q-p).length/1.837)
        for j in range(n):
            u,v=p.lerp(q,(j+.004)/n),p.lerp(q,(j+.996)/n)
            e=pt(*u,.067)
            h=pt(*v,.067)
            rot=(h-e).to_track_quat('X','Z').to_matrix()
            border.box((e+h)*.5,((h-e).length,.162,.162),CEDAR,rot)
            for t in (.144,.856):
                r=e.lerp(h,t)
                border.stem(r+UP*.05,r+UP*.086,.014,.014,ZINC)
    put("Wood edge",border)
    for i,(x,y,a) in enumerate(((762.04,-958.748,0.),(770.31,-958.73,0.),
                               (769.04,-975.994,pi),(782.185,-966.391,-pi*.5),
                               (769.761,-993.03,0.),(777.22,-992.276,0.))):
        put("Seat "+str(i+1),park_bench(pt,x,y,a),True)
    # Fine ground cover below the existing katsura in GIS bed 10444.
    plants=Understory(10444)
    r=plants.rng
    for i in range(11):
        for j in range(8):
            x=798.48+i*.411+r.uniform(-.089,.089)
            y=-991.63+j*.422+r.uniform(-.084,.084)
            if (x-801.03)**2+(y+990.62)**2<.224 or hit(x,y)[1]!=6:continue
            origin=pt(x,y,-.018)
            if cos(.88*x-.76*y)>.18:
                for k in range(7):
                    frond(plants,origin,radial(k*2.4),r.uniform(.421,.648),r.choice(FERN))
            else:
                plants.sedge(origin,.27,.213)
                for _ in range(5):
                    plants.shoot(origin,r.uniform(.26,.576),.237,r.choice(GROUND))
    if plants.faces:
        obj=_mesh(col,frame,"Acadia",np.asarray(plants.points),np.asarray(plants.faces,"i"),
                  "Wells | Summer foliage",{"Patina":np.asarray(plants.color)})
        obj.name=obj.data.name="Acadia | Katsura bed"
    for name,start,aim,lens in (
            (VIEWS[0],(770.42,-973.25),(767.11,-966.264,1.965),19.76),
            (VIEWS[1],(785.405,-961.79),(772.3,-967.731,1.652),22.4),
            (VIEWS[2],(814.128,-1019.444),(815.98,-1004.83,1.554),25.7)):
        camera(col,name,pt(*start,1.65),pt(*aim),lens).parent=frame
    return dict(cameras=list(VIEWS),slides=3,climbers=2,seats=6,plant_leaflets=plants.leaves)
