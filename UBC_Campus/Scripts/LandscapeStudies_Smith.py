"""Michael Smith Park, the McCrae Lane crossing and wetland. Pending user testing.

Water and bank alignments follow the five parts of VWF10030. The two
playground lobes are divided by route 3120 at hardscape 855.
"""
from math import ceil,sin,cos,pi,tau
from mathutils import Vector
import bpy
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS,CEDAR,rail,park_bench
from LandscapeStudies_Community import Garden,STONE,boulder
from LandscapeStudies_Crescent import UP,ZINC,ALLOY,EDGE,SLAB,edges,strip
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Pathways import FLASH,stream,reed
from LandscapeStudies_Shore import intersection
from LandscapeStudies_Village import WATER,IRON
from Maquette import Form

MODULE="SmithGardens"
VIEWS=("SmithPark","SmithBoardwalk")
RUBBER="Smith Park | Rubber"
ENAMEL="Smith Park | Sky"
WEST=((650.63,-2084.30),(648.75,-2084.93),(648.40,-2085.44),(646.77,-2084.37),
      (645.10,-2084.16),(640.35,-2086.51),(630.33,-2087.77),(624.99,-2086.29),
      (623.22,-2086.26),(619.91,-2087.83),(617.89,-2087.89),(617.30,-2090.93),
      (620.46,-2092.87),(627.98,-2096.38),(641.21,-2101.04),(645.64,-2095.17),
      (648.73,-2096.01),(648.93,-2095.45),(649.61,-2095.65),(647.78,-2102.24),
      (655.52,-2103.06),(662.98,-2103.07),(662.06,-2098.38),(660.16,-2094.51),
      (656.40,-2090.50),(651.46,-2087.86),(652.21,-2085.23))
EAST=((665.87,-2102.64),(676.17,-2101.32),(684.72,-2099.06),(683.09,-2095.13),
      (679.92,-2092.13),(675.45,-2090.34),(670.85,-2090.29),(667.15,-2091.66),
      (663.75,-2094.04),(665.13,-2097.61))
RILLS=(
    (((648.75,-2084.93),(650.63,-2084.30)),((645.69,-2081.56),(647.68,-2081.28)),
     ((643.33,-2076.54),(645.79,-2078.06)),((642.88,-2071.70),(644.70,-2073.15)),
     ((643.62,-2067.52),(645.30,-2068.27))),
    (((644.42,-2065.68),(646.08,-2066.30)),((646.93,-2061.50),(648.65,-2062.34)),
     ((649.95,-2058.86),(652.65,-2059.26)),((655.18,-2056.30),(657.43,-2057.73)),
     ((658.71,-2055.79),(660.01,-2057.55)),((661.86,-2055.93),(663.36,-2058.06)),
     ((664.68,-2049.81),(666.53,-2050.74))),
    (((665.45,-2048.10),(667.23,-2049.00)),((667.38,-2044.00),(669.22,-2044.90))),
    (((668.36,-2041.45),(669.75,-2042.04)),((673.29,-2029.74),(674.78,-2030.36)),
     ((678.03,-2018.46),(679.52,-2019.17)),((683.28,-2006.03),(684.90,-2006.81))))
PLAY=((646.14,-2067.57),(638.74,-2064.50),(632.26,-2062.18),(625.71,-2060.47),
      (616.39,-2058.88),(610.96,-2058.55))
BOARD=((661.773,-2093.419),(663.02,-2094.97),(664.38,-2100.05),(664.89,-2105.74))


def pond(site,outline,height,seed):
    """Level water, dark vertical margins and irregular-sized glacial stone."""
    f=Form()
    gravel=Form()
    plants=Understory(seed)
    r=plants.rng
    segs=edges(outline)
    ys=sorted({y for x,y in outline})
    for y,z in zip(ys,ys[1:]):
        test=(y+z)*.5
        active=sorted((e for e in segs if min(e[0][1],e[1][1])<test<max(e[0][1],e[1][1])),
                      key=lambda e:intersection(e,test))
        for a,b in zip(active[::2],active[1::2]):
            points=[Vector((intersection(edge,h),h,height)) for edge,h in ((a,y),(b,y),(b,z),(a,z))]
            faces=[t for t in ((0,1,2),(0,2,3)) if
                   (points[t[1]]-points[0]).cross(points[t[2]]-points[0]).z>1.e-6]
            if faces:f.add(points,faces,WATER)
    for a,b in segs:
        a,b=Vector((*a,height)),Vector((*b,height))
        f.add((a,b,b-UP*.715,a-UP*.715),[(0,1,2,3)],EDGE)
        n=ceil((a-b).length/.19)
        for j in range(n):
            p=a.lerp(b,(j+r.uniform(.028,.94))/n)
            p+=radial(r.uniform(.0,tau))*r.uniform(.01,.14)
            boulder(gravel,r,p-UP*.097,r.uniform(.156,.364),r.choice((STONE,STONE,EDGE)))
            if j%4:continue
            for k in range(3):
                reed(plants,p+radial(k*2.4)*.157-UP*.028,r.uniform(.281,.719))
    return f,gravel,plants


def boardwalk(site,points,width):
    f=Form()
    for a,b in zip(points,points[1:]):
        a,b=Vector(a),Vector(b)
        v=(b-a).normalized()
        tangent=v.to_3d()
        side=UP.cross(tangent)
        n=ceil((b-a).length/.167)
        for i in range(n):
            p=site.pt(*a.lerp(b,i/n),.024)
            q=site.pt(*a.lerp(b,(i+1)/n),.024)
            middle=(p+q)*.5
            angle=(q-p).to_track_quat("X","Z").to_matrix()
            f.box(middle,((q-p).length-.006,width,.061),CEDAR,angle)
            for s in (-1.,1.):
                peg=middle+side*((width*.5-.12)*s)
                f.stem(peg+UP*.023,peg+UP*.033,.009,.008,ZINC,6)
        if width<2.:continue
        for direction in (-1.,1.):
            count=ceil((b-a).length/1.61)
            rows=[]
            for j in range(count+1):
                p=site.pt(*a.lerp(b,j/count))+side*direction*(width*.5-.043)
                f.box(p+UP*.413,(.091,.091,1.287),ZINC,tangent.to_track_quat('X','Z').to_matrix())
                rows.append(p)
            for j in range(4):
                rail(f,[p+UP*(.227+.25*j) for p in rows],.009,ALLOY,6)
            rail(f,[p+UP*1.075 for p in rows],.041,CEDAR,9)
    return f


def swings(site,x,y,heading,count):
    f=Form()
    d=radial(heading)
    side=UP.cross(d)
    centre=site.pt(x,y,2.632)
    width=count*1.02
    for s in (-1.,1.):
        top=centre+d*width*s
        for t in (-1.,1.):
            low=site.pt(*(top+side*.979*t).xy,-.17)
            f.stem(low,top,.072,.062,ENAMEL,12)
    f.stem(centre-d*(width+.11),centre+d*(width+.11),.064,.064,ZINC,12)
    for k in range(count):
        t=centre+d*(2.04*k+.98-width)
        seat=t-UP*2.143
        for sign in (-1.,1.):
            start=t+d*.427*sign
            end=seat+d*.25*sign+UP*.112
            for j in range(33):
                p=start.lerp(end,(j+.5)/33)
                axis=d if j%2 else side
                path=[p+UP*(cos(i*tau/10)*.038)+axis*(sin(i*tau/10)*.017) for i in range(11)]
                rail(f,path,.0045,ALLOY,4)
            f.stem(start-UP*.077,start+UP*.048,.047,.043,ENAMEL,8)
        for j in range(14):
            u=j/7.-1.
            v=(j+1)/7.-1.
            a=seat+d*.25*u+UP*.113*u*u
            b=seat+d*.25*v+UP*.113*v*v
            f.box((a+b)*.5,((b-a).length,.186,.028),RUBBER,(b-a).to_track_quat('X','Z').to_matrix())
    return f


def build(scene):
    site=Garden(scene,"348 | Village Shops · Michael Smith Park",MODULE,"Michael Smith",
                "UBCV VWF10030, playground 855, McCrae Lane and Scholars Greenway.")
    for name in (STONE,FLASH):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=1.4
    gm.basic(RUBBER,(.018,.021,.025),.892,.0,RUBBER)
    gm.basic(ENAMEL,(.037,.193,.272),.465,.234,ENAMEL)
    for name,poly,z in (("East",EAST,76.777),("West",WEST,76.81)):
        pool,rocks,clumps=pond(site,poly,z,len(poly))
        site.put(name+" basin",pool)
        site.put(name+" shore",rocks)
        site.planting(name+" marginal rush",clumps)
    for i,line in enumerate(RILLS):
        stream(site,"Channel "+str(i+1),line,600+i)
    site.put("McCrae timber walk",boardwalk(site,BOARD,2.21))
    site.put("Scholars crossing",boardwalk(site,((664.437,-2048.749),(667.981,-2050.331)),1.512))
    site.put("Park crossing",boardwalk(site,((642.979,-2066.168),(645.924,-2067.428)),1.47))
    f=Form()
    for a,b in zip(PLAY[1:],PLAY[2:]):
        for shift in (-.687,.687):
            delta=UP.cross((Vector(b)-Vector(a)).normalized().to_3d()).xy*shift
            strip(site.pt,Vector(a)+delta,Vector(b)+delta,.089,f,EDGE,.022)
    site.put("Path edging",f)
    site.put("North double swing",swings(site,618.242,-2054.137,.11,2))
    site.put("South swing row",swings(site,623.721,-2071.794,-.239,3))
    for i,(x,y,a) in enumerate(((626.488,-2059.191,.268),(631.471,-2063.17,3.39))):
        site.put("Seat "+str(i+1),park_bench(site.pt,x,y,a),True)
    site.view(VIEWS[0],(626.445,-2060.572),(619.537,-2054.632,1.304),25.274)
    site.view(VIEWS[1],(664.434,-2102.872),(661.193,-2093.188,.824),23.274)
    return dict(cameras=list(VIEWS),water="VWF10030",swings=5,route=3120)
