"""Ken Woods Field, Rugby Pavilion landscape and stadium entry gardens.

UBCV 4161 controls the field footprint. Artificial turf dimensions come
from UBC Sport Facilities. Estimated summer condition pending user testing.
"""
from functools import lru_cache
from math import atan2,acos,ceil,cos,pi,sin,tau
from random import Random
import bpy
import numpy as np
from mathutils import Matrix,Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Bosque import GROUND
from LandscapeStudies_Totem import CAST,FIELD,PALE
from UniversityStudies_Nest import SCANS as ARCH
from RecreationStudies_MacInnes import SCANS as MATS
from Mall_North import _mesh
from Maquette import Form


MODULE = "FieldEdges"
VIEWS = ("WoodsTouchline","WoodsStand","PavilionPath","FootballGarden")
SCANS = {**ARCH,**MATS}
UP = Vector((0.,0.,1.))
RING = ((146.587,-1315.680),(223.091,-1315.660),(223.041,-1191.227),(146.553,-1191.257))
W = 75*.9144/2
L = 120*.9144/2
CX,CY = 184.818,-1253.456
WHITE = "Ken Woods | Turf inlay"
BLUE = "Ken Woods | Club blue"
NET = "Ken Woods | Braided nylon"
IRON = "Ken Woods | Painted screen"
HEDGE = "Ken Woods | Cedar shade"
METAL = "Garden | Aluminium"
ZINC = "Garden | Pewter"
LIGHT = "Barber | Opal"
TURF = tuple("ULOT | Pitch "+str(i) for i in range(3))


def pitch(pt,put,box):
    turf,lines,goals,mesh=(Form() for _ in range(4))
    # Bilinear survey quadrilateral. Inlaid stripes follow the same TIN.
    a,b,c,d=map(Vector,RING)
    for j in range(231):
        l,r=a.lerp(d,j/230),b.lerp(c,j/230)
        nextrow=[pt(*l.lerp(r,i/144),.026) for i in range(145)]
        if j:
            for i in range(144):
                k=TURF[(0,2,1,2)[(i//9)%4]]
                turf.add([last[i],last[i+1],nextrow[i+1],nextrow[i]],[(0,1,2),(0,2,3)],k)
        last=nextrow
    def mark(p,q,width=.112):
        a,b=Vector(p),Vector(q)
        d=(b-a).normalized()
        side=Vector((-d.y,d.x))*width*.5
        n=max(1,ceil((b-a).length/.38))
        for j in range(n):
            u,v=a.lerp(b,j/n),a.lerp(b,(j+1)/n)
            lines.add([pt(CX+w.x,CY+w.y,.037) for w in (u-side,v-side,v+side,u+side)],
                      [(0,1,2),(0,2,3)],WHITE)
    def arc(x,y,r,a,b):
        n=ceil(r*(b-a)/.32)
        def q(i):
            theta=a+(b-a)*i/n
            return (x+r*cos(theta),y+r*sin(theta))
        for k in range(n):mark(q(k),q(k+1))
    for s in (-1,1):
        mark((s*W,-L),(s*W,L))
        mark((-W,s*L),(W,s*L))
        for length,depth in ((20.16,16.5),(9.16,5.5)):
            y=s*(L-depth)
            mark((-length,y),(length,y))
            for sign in (-1,1):mark((sign*length,s*L),(sign*length,y))
        alpha=acos(5.5/9.15)
        arc(0,s*(L-11),9.15,-s*pi/2-alpha,-s*pi/2+alpha)
        for side in (-1,1):
            angle=atan2(-s,-side)
            arc(side*W,s*L,1.,angle-pi/4,angle+pi/4)
    arc(0,0,9.15,0.,tau)
    mark((-W,0),(W,0))
    for y in (-L+11,0,L-11):
        p=pt(CX,CY+y,.038)
        lines.stem(p,p+UP*.003,.13,.13,WHITE,18)
    for sign in (-1,1):
        y=CY+sign*L
        z=pt(CX,y,.032).z
        def netpoint(u,t,f):
            x=CX+u
            v=y+sign*(2.05-.93*t)*f
            low=pt(x,v,.034).z
            return Vector((x,v,low+(z+2.44-low)*t-.061*sin(pi*f)))
        for x in (-3.66,3.66):
            foot=netpoint(x,0.,0.)
            top=netpoint(x,1.,0.)
            goals.stem(foot-UP*.064,top,.055,.055,WHITE,10)
            goals.stem(foot,netpoint(x,0,1),.033,.033,WHITE,8)
            goals.stem(top,netpoint(x,1,1),.035,.035,WHITE,7)
            goals.stem(netpoint(x,1,1),netpoint(x,0,1),.025,.025,ZINC,7)
            box("Post",foot+UP*1.2,(.109,.112,2.45))
            for j in range(13):
                mesh.stem(netpoint(x,0,j/12),netpoint(x,1,j/12),.003,.003,NET,3)
            for i in range(18):
                mesh.stem(netpoint(x,i/17,0),netpoint(x,i/17,1),.003,.003,NET,3)
        goals.stem(netpoint(-3.66,1,0),netpoint(3.66,1,0),.056,.056,WHITE,12)
        goals.stem(netpoint(-3.66,0,1),netpoint(3.66,0,1),.031,.031,WHITE,8)
        for j in range(51):
            x=(j-25)*7.32/50
            for p,q in ((netpoint(x,0,1),netpoint(x,1,1)),(netpoint(x,1,0),netpoint(x,1,.5)),
                        (netpoint(x,1,.5),netpoint(x,1,1))):
                mesh.stem(p,q,.003,.003,NET,3)
        for j in range(18):
            mesh.stem(netpoint(-3.66,j/17,1),netpoint(3.66,j/17,1),.003,.003,NET,3)
        for i in range(1,9):
            mesh.stem(netpoint(-3.66,1,i/9),netpoint(3.66,1,i/9),.003,.003,NET,3)
        box("Goal backing",(CX,y+sign*1.61,z+1.214),(7.305,.091,2.404))
    put("Artificial turf",turf)
    put("Soccer inlays",lines)
    put("Goals",goals)
    put("Goal netting",mesh)


def boundary(pt,put,box):
    poles,screen,lamps=Form(),Form(),Form()
    def fence(start,end,h):
        a,b=Vector(start),Vector(end)
        v=b-a
        count=ceil(v.length/3.29)
        R=Matrix.Rotation(atan2(v.y,v.x),3,'Z')
        for j in range(count+1):
            p=pt(*a.lerp(b,j/count))
            poles.stem(p-UP*.146,p+UP*(h+.089),.043,.038,IRON,7)
            poles.stem(p+UP*(h+.082),p+UP*(h+.105),.041,.035,ZINC,7)
            if j:
                for t in (.14,h*.51,h):
                    poles.stem(last+UP*t,p+UP*t,.019,.019,IRON,5)
                n=ceil(v.length/count/.136)
                for i in range(n):
                    r=last.lerp(p,(i+.5)/n)
                    screen.box(r+UP*h*.51,(.005,.005,h*.98),IRON,R)
                for i in range(1,ceil(h/.154)):
                    t=i*.154
                    screen.stem(last+UP*t,p+UP*t,.003,.003,IRON,3)
                box("Field screen",p.lerp(last,.5)+UP*h*.5,(v.length/count,.077,h),R)
            last=p
    # Preserve gate gaps at the pavilion, team benches and east approach.
    for a,b,h in (
            ((146.51,-1191.78),(149.81,-1191.78),2.438),
            ((177.35,-1191.78),(211.34,-1191.78),2.438),
            ((214.1,-1191.78),(222.96,-1191.78),2.438),
            ((222.96,-1191.78),(222.96,-1243.62),1.006),
            ((222.96,-1263.2),(222.96,-1315.52),1.006),
            ((222.96,-1315.52),(146.49,-1315.52),2.438),
            ((146.49,-1315.52),(146.49,-1273.04),2.438),
            ((146.49,-1270.52),(146.49,-1263.54),1.006),
            ((146.49,-1261.83),(146.49,-1248.71),1.006),
            ((146.49,-1243.15),(146.49,-1235.29),1.006),
            ((146.49,-1233.12),(146.51,-1191.78),2.438)):
        fence(a,b,h)
    for x,s in ((145.23,1),(224.15,-1)):
        for y in (-1209.237,-1253.88,-1299.13):
            if x<150 and -1267<y< -1247:
                y=-1246.19
            p=pt(x,y)
            lamps.stem(p-UP*.15,p+UP*.48,.336,.318,CAST,12)
            lamps.stem(p+UP*.397,p+UP*20.12,.198,.107,ZINC,12)
            box("Floodlight base",p+UP*3,(.46,.46,6.24))
            for j in range(2):
                head=p+UP*(19.28+j*.62)
                lamps.box(head,(.153,3.68,.095),ZINC)
                R=Matrix.Rotation(s*.49,3,'Y')
                for k in range(5):
                    q=head+Vector((s*.241,(k-2)*.718,.071))
                    lamps.box(q,(.239,.666,.536),IRON,R)
                    lamps.box(q+R@Vector((s*.126,0,0)),(.022,.619,.476),LIGHT,R)
    put("Painted posts and rails",poles)
    put("Windblown perimeter wires",screen)
    put("Six floodlight masts",lamps)


def seating(pt,put,box):
    metal,seats,roof=Form(),Form(),Form()
    for y,length,covered in ((-1239.26,7.22,False),(-1255.41,12.81,True),(-1267.04,6.64,False)):
        x=144.123
        z=pt(x,y).z
        for j in range(4):
            u=x+1.122-j*.745
            h=z+.464+j*.294
            metal.box((u,y,h-.412),(.716,length,.067),ZINC)
            metal.box((u-.335,y,h-.256),(.053,length,.337),METAL)
            for sign in (-1,1):
                seats.box((u+sign*.091,y,h),(.169,length,.039),METAL)
            n=ceil(length/1.61)
            for i in range(n+1):
                v=y+length*(i/n-.5)
                foot=pt(u,v,-.148)
                metal.box((u,v,(h+foot.z)*.5),(.081,.059,max(.022,h-foot.z)),ZINC)
        for j in range(ceil(length/1.49)+1):
            v=y+length*(j/ceil(length/1.49)-.5)
            metal.stem(pt(x-1.53,v,-.094),(x-1.53,v,z+2.318),.026,.026,METAL,6)
        for j in range(4):
            metal.box((x-1.53,y,z+1.512+j*.266),(.035,length,.044),METAL)
        box("Bleachers",(x,y,z+.671),(3.13,length,1.497))
        if covered:
            for t in (-.48,-.16,.16,.48):
                v=y+t*length
                roof.box((x-1.48,v,z+1.759),(.177,.137,3.86),IRON)
                roof.box((x,v,z+3.632),(3.792,.125,.201),IRON,Matrix.Rotation(-.082,3,'Y'))
            for j in range(16):
                u=(j-7.5)*.246
                r=Matrix.Rotation(-.082,3,'Y')
                roof.box((x+u,y,z+3.781+u*.082),(.247,length+.42,.094),BLUE,r)
                roof.box((x+u-.113,y,z+3.841+u*.082),(.023,length+.42,.043),ZINC,r)
            roof.box((x+1.964,y,z+3.897),(.075,length+.52,.199),BLUE)
    # Two covered player benches, facing the pitch from the opposite side.
    for y in (CY-5.08,CY+5.08):
        x=221.685
        z=pt(x,y).z+.025
        for j in range(6):
            seats.box((x+(j-2.5)*.071,y,z+.431),(.065,6.03,.057),BLUE)
        for j in range(5):
            v=y+(j-2)*1.47
            seats.box((x,v,z+.182),(.336,.086,.457),METAL)
            metal.box((x+.59,v,z+1.035),(.067,.079,2.241),ZINC)
            metal.box((x,v,z+2.113),(1.74,.089,.077),ZINC)
        roof.box((x,y,z+2.19),(1.781,6.39,.095),BLUE)
        box("Team bench",(x,y,z+.204),(.448,6.06,.47))
        box("Shelter back",(x+.59,y,z+1.082),(.098,6.06,2.209))
    put("Bleacher rails and legs",metal)
    put("Seating",seats)
    put("Stand and dugouts",roof)


def approaches(pt,put):
    f=Form()
    r=Random(3095)
    def path(a,b,width):
        p,q=Vector(a),Vector(b)
        d=(q-p).normalized()
        side=Vector((-d.y,d.x))
        n=ceil((q-p).length/1.32)
        for i in range(n):
            for h in (-1,1):
                tag=r.choice((FIELD,FIELD,CAST,PALE))
                def position(t,u):
                    k=p.lerp(q,(i+t)/n)+side*u
                    return pt(*k,.018)
                left,right=sorted((h*.004,h*(width*.5-.004)))
                for j in range(4):
                    s=.004+j*.248
                    t=s+.248
                    v=[position(s,left),position(t,left),position(t,right),position(s,right)]
                    f.add(v+[k-UP*.052 for k in v],[(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),
                                                     (2,6,7,3),(3,7,4,0)],tag)
    # Short ties on either side of East Mall. Stop before the main door aprons.
    path((137.58,-1178.563),(146.929,-1178.499),2.43)
    path((148.079,-1187.61),(148.157,-1172.92),2.248)
    path((177.104,-1179.346),(230.91,-1172.646),1.694)
    path((-73.54,-1483.18),(-71.64,-1482.45),1.664)
    path((-71.41,-1480.597),(-76.491,-1467.845),1.776)
    path((-76.499,-1467.834),(-81.888,-1453.822),1.776)
    put("Pedestrian links",f)


def planting(col,frame,hit,put,trunks):
    report={}
    def finish(name,g):
        if not g.faces:
            return
        ob=_mesh(col,frame,"Outdoor beds",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name="Ken Woods | "+name
        ob["ground_source"]="UBCV planting "+name
        report[name]=dict(shoots=g.shoots,leaves=g.leaves,blades=g.blades)
    # Join existing Thuja rows with a clipped screen. The turf-facing side
    # stays west of the stepped seating cuts in planting bed 1067.
    core=Form()
    g=Understory(1067)
    r=g.rng
    for a,b in ((-1315.27,-1272.85),(-1270.63,-1248.54),(-1243.05,-1202.25)):
        count=ceil((b-a)/.65)
        for j in range(count+1):
            y=a+(b-a)*j/count
            x=140.27+.19*sin(y*.147)
            z=hit(x,y)[0]
            h=4.29+.132*sin(.41*y)+r.uniform(-.108,.123)
            w=r.uniform(.623,.728)
            ring=[Vector((x+u,y,z+v)) for u,v in ((-w,.083),(-w*.89,h*.79),(-w*.73,h-.157),
                                                  (-w*.28,h),(w*.6,h-.075),(w*.93,h*.78),(w,.049))]
            if j:
                core.add(old+ring,[(i,i+1,i+8,i+7) for i in range(6)],HEDGE)
            if j==0:core.add(ring,[tuple(reversed(range(7)))],HEDGE)
            if j==count:core.add(ring,[tuple(range(7))],HEDGE)
            old=ring
            for k in range(33):
                t=r.random()
                sign=r.choice((-1,1))
                span=w*(1.-.22*t**4)
                base=Vector((x+sign*(span-.104),y+r.uniform(-.24,.24),z+.154+(h-.296)*t))
                tip=base+Vector((sign*r.uniform(.154,.323),r.uniform(-.122,.122),r.uniform(-.079,.245)))
                mid=base.lerp(tip,.58)
                lateral=Vector((0,r.uniform(.079,.187),r.uniform(-.111,.111)))
                lower=mid-UP*r.uniform(.12,.23)
                upper=mid+UP*r.uniform(.114,.266)
                g.part([base,mid-lateral,upper,mid+lateral,lower,tip],
                       [(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],
                       r.choice(((.026,.058,.012),(.042,.081,.019),(.064,.093,.011),(.029,.055,.029))),
                       [.19,.53,.82,.73,.41,r.uniform(.71,1.43)])
                g.leaves+=1
    put("East Mall cedar hedge",core,True)
    finish("Cedar tips 1067",g)

    for oid,bounds in ((1097,(137.53,-1199.72,144.95,-1182.28)),
                       (1217,(137.51,-1175.04,147.56,-1154.1)),
                       (673,(-65.54,-1491.76,-43.74,-1465.53))):
        x0,y0,x1,y1=bounds
        g=Understory(107000+oid)
        r=g.rng
        for i in range(ceil((x1-x0)/.416)):
            for j in range(ceil((y1-y0)/.416)):
                x=x0+(i+r.uniform(.22,.78))*.416
                y=y0+(j+r.uniform(.22,.78))*.416
                if x>x1 or y>y1 or any((x-u)**2+(y-v)**2<.266**2 for u,v in trunks):
                    continue
                z,m,n=hit(x,y)
                if m!=6 or n<.76 or any(hit(x+a*.212,y+b*.212)[1]!=6
                                         for a,b in ((1,0),(0,1),(-1,0),(0,-1))):
                    continue
                p=Vector((x,y,z-.009))
                if sin(x*.917+y*.415)+cos(.624*y)>r.uniform(-.5,.9):
                    for _ in range(3):
                        g.shoot(p,r.uniform(.271,.567),.179,r.choice(GROUND))
                else:
                    g.sedge(p,r.uniform(.11,.261),r.uniform(.08,.292))
        finish(("Football garden " if oid==673 else "Maple understory ")+str(oid),g)
    return report


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    m=frame.matrix_world.copy()
    inv=m.inverted()
    site=Grade(scene)
    col=group(scene,"188 | Thunderbird Park · Ken Woods and pavilion gardens",MODULE)
    col["source"]="UBCV 4161, 1067, 1097, 1217, 673. UBC Sport Facilities and AFTN photographs."
    for tag in (METAL,ZINC,LIGHT,CAST,FIELD,PALE,*TURF):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=.792 if tag in TURF else 2.294
    for tag,colour in ((WHITE,(.685,.687,.638)),(NET,(.357,.365,.319)),
                        (BLUE,(.017,.043,.091)),(IRON,(.026,.039,.036)),(HEDGE,(.017,.046,.012))):
        gm.basic(tag,colour,.8 if tag!=IRON else .44,.53 if tag==IRON else 0.,tag)
    @lru_cache(maxsize=164000)
    def hit(x,y):
        return site.hit(*(m@Vector((x,y,0))).xy)
    def pt(x,y,d=0.):
        return Vector((x,y,hit(x,y)[0]+d))
    def put(label,f,solid=False):
        ob=gm.asset(col,"Ken Woods | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid:ob["collider"]="mesh"
    def box(label,p,size,rot=None):
        ob=bpy.data.objects.new("Ken Woods | "+label,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=p
        if rot is not None:ob.rotation_euler=rot.to_euler()
        ob.empty_display_size=.021
        ob["collider"]="box"
        ob["size_m"]=list(size)
    pitch(pt,put,box)
    boundary(pt,put,box)
    seating(pt,put,box)
    approaches(pt,put)
    trunks=[]
    for ob in scene.objects:
        if "tree_id" in ob:
            p=inv@ob.matrix_world.translation
            if 136.<p.x<150. and -1201.<p.y< -1152.:
                trunks.append((p.x,p.y))
    summary=planting(col,frame,hit,put,trunks)
    for name,start,aim,lens in (
            (VIEWS[0],(149.27,-1246.53),(185.11,-1252.48,.96),20.45),
            (VIEWS[1],(155.49,-1244.74),(144.46,-1255.26,1.52),22.67),
            (VIEWS[2],(141.67,-1178.53),(149.31,-1182.36,1.36),22.74),
            (VIEWS[3],(-72.21,-1478.56),(-58.33,-1482.21,.91),22.91)):
        camera(col,name,pt(*start,1.652),pt(*aim),lens).parent=frame
    bpy.context.view_layer.update()
    return dict(cameras=list(VIEWS),dimensions_m=[2*L,2*W],planting=summary,
                colliders=sum("collider" in o for o in col.objects))
