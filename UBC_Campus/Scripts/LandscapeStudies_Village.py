"""Wesbrook Village square, pedestrian terraces and Granite Terrace pool.

All positions in the Garden frame. Surveyed limits from UBCV and UNA.
Decorative detail and small trees in unrecorded street pits estimated.
Pending user testing.
"""
from functools import lru_cache
from math import ceil,cos,pi,sin,tau
from random import Random
import bpy
import numpy as np
from mathutils import Matrix,Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,IRON,SCANS,park_bench,rail
from LandscapeStudies_Crescent import ALLOY,EDGE,SLAB,UP,ZINC,edges
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from Mall_North import _mesh
from Maquette import Form


MODULE = "VillageGardens"
VIEWS = ("VillagePromenade","VillageMews","GranitePool")
WATER = "Village | Reflected sky"
SPRAY = "Village | Cascade"
LIGHT = "Village | Lamp"
BARK = "Village | Bark"
BRONZE = "Village | Bronze"
POOL = ((460.68,-1816.88),(455.85,-1816.56),(455.9,-1821.55),(461.49,-1821.21),
        (461.62,-1819.45),(459.58,-1819.41),(459.58,-1818.31),(460.68,-1818.31))
# Planting bed, then west/south/east/north at the inside of the paving.
BEDS = (
    (356,388.76,-1931.59,412.61,-1925.67),(390,415.11,-1931.53,443.02,-1925.67),
    (450,471.115,-1914.32,477.87,-1912.88),(460,479.84,-1914.24,486.73,-1912.87),
    (409,464.18,-1930.08,472.99,-1929.066),(416,475.18,-1930.88,477.91,-1928.79),
    (422,480.16,-1930.84,482.98,-1928.59),(430,485.05,-1930.79,487.64,-1929.22),
    (436,488.23,-1930.39,492.29,-1929.28),(437,492.42,-1930.51,493.79,-1929.37))
PITS = ((447.932,-1916.46),(447.912,-1923.4),(447.861,-1929.39),(457.06,-1917.15),
        (457.38,-1923.49),(464.632,-1916.99),(464.801,-1923.74),(493.12,-1916.753),
        (493.154,-1923.32))
LEAF = ((.072,.147,.029),(.109,.206,.042),(.064,.137,.045),(.172,.247,.057))
GROUND = ((.045,.094,.018),(.083,.118,.033),(.062,.106,.027),(.043,.067,.023))


def pave(pt,x0,y0,x1,y1,avoid):
    """Break a court at every planter and tree grate, then insert joints."""
    def splits(a,b,k):
        n=max(1,round((b-a)/1.14))
        lines={a+(b-a)*i/n for i in range(n+1)}
        for cut in avoid:
            lines.update(v for v in (cut[k],cut[k+2]) if a<v<b)
        return sorted(lines)
    xs,ys=splits(x0,x1,0),splits(y0,y1,1)
    f=Form()
    for j,(a,b) in enumerate(zip(ys,ys[1:])):
        if b-a<.033:continue
        for i,(u,v) in enumerate(zip(xs,xs[1:])):
            if v-u<.033:continue
            x,y=(u+v)*.5,(a+b)*.5
            if any(lo<x<hi and below<y<above for lo,below,hi,above in avoid):continue
            shade=EDGE if j in (1,len(ys)-3) or i%15==2 else SLAB
            cols=(u+.005,x,v-.005)
            rows=(a+.005,y,b-.005)
            pts=[pt(h,k,.019) for k in rows for h in cols]
            f.add(pts,[(0,1,4),(0,4,3),(1,2,4),(2,5,4),
                       (3,4,6),(4,7,6),(4,5,8),(4,8,7)],shade)
            for c,d in edges([pts[h] for h in (0,1,2,5,8,7,6,3)]):
                f.add([c,c-UP*.057,d-UP*.057,d],[(0,1,2,3)],EDGE)
    return f


def canopy(f,g,p,scale):
    """New street tree in an aperture beyond the UBC campus tree atlas."""
    r=g.rng
    def branch(a,b,radius,tip,n=6):
        f.stem(a,b,radius*scale,tip*scale,BARK,n)
    root=p-UP*.14
    elbow=p+radial(r.uniform(0,tau))*.082+UP*1.822
    tip=elbow+UP*(scale*3.57)+radial(r.uniform(0,tau))*.164
    branch(root,elbow,.129,.093,11)
    branch(elbow,tip,.091,.023,9)
    # Offset four small sprays along each terminal shoot. Folded cards
    # retain natural gaps when looking up through the crown.
    phase=r.uniform(0,tau)
    for j in range(16):
        t=(j+.27)/16.
        phi=phase+j*2.399+r.uniform(-.17,.17)
        direction=radial(phi)
        a=elbow.lerp(tip,t)
        size=(1.45+.46*sin(pi*t)-.81*t)*r.uniform(.78,1.12)*scale
        b=a+direction*size*.54+UP*(size*.37)
        c=a+direction*size+UP*scale*r.uniform(.72,1.374)
        branch(a,b,.046,.027)
        branch(b,c,.027,.012)
        for k in range(4):
            u=b.lerp(c,(k+.5)/4)
            d=radial(phi+(1 if k%2 else -1)*r.uniform(.53,1.68))
            end=u+d*r.uniform(.285,.617)*scale+UP*r.uniform(.089,.49)
            branch(u,end,.011,.005,4)
            base_colour=r.choice(LEAF)
            for h in range(5):
                q=u.lerp(end,(h+.75)/5.)
                twig=q+radial(phi+h*2.4)*.23+UP*r.uniform(.055,.23)
                stalk(g,q,twig,.008,(.114,.076,.042))
                angle=r.uniform(0,tau)
                for l in range(6):
                    o=q.lerp(twig,(l+.3)/6.)
                    azimuth=angle+l*2.37
                    v=radial(azimuth)
                    axis=v*r.uniform(.145,.249)*scale+UP*r.uniform(-.13,.147)
                    side=UP.cross(v)*r.uniform(.052,.094)
                    mid=o+axis*.47+UP*.036
                    shade=r.uniform(.583,1.03)*(.73+.4*t)
                    g.part([o,mid-side,mid+side,o+axis],[(0,1,2),(1,3,2)],
                           base_colour,[shade*.78,shade,shade*1.21,shade])
                    g.leaves+=1


def avenue(pt,pit,g,wood,grates):
    p=pt(*pit,.022)
    for i in range(37):
        dx=(i-18)*.037
        limit=.663
        gap=max(0.,.243**2-dx**2)**.5
        for s in (-1,1):
            centre=p+Vector((dx,s*(limit+gap)*.5,.0))
            grates.box(centre,(.023,limit-gap,.036),IRON)
    for i in range(4):
        d=radial(i*pi*.5)
        rot=Matrix.Rotation(i*pi*.5,3,'Z')
        grates.box(p+d*.683,(.045,1.39,.05),ZINC,rot)
    rail(grates,[p+radial(tau*i/25)*.243 for i in range(26)],.021,ZINC,6)
    canopy(wood,g,p,g.rng.uniform(.882,1.19))


def planting(pt,hit,plan,g,f):
    oid,u,a,v,b=plan
    rng=g.rng
    for start,end in edges([(u,a),(v,a),(v,b),(u,b)]):
        lo,hi=Vector(start),Vector(end)
        n=ceil((hi-lo).length/1.46)
        for i in range(n):
            p,q=lo.lerp(hi,(i+.004)/n),lo.lerp(hi,(i+.996)/n)
            p,q=pt(*p,.04),pt(*q,.04)
            f.box((p+q)*.5,((p-q).length,.127,.201),EDGE,(q-p).to_track_quat('X','Z').to_matrix())
    pitch=.548 if oid<400 else .368
    nx=max(1,round((v-u-.375)/pitch))
    ny=max(1,round((b-a-.375)/pitch))
    for j in range(ny):
        for i in range(nx):
            x=u+.184+(i+rng.uniform(.2,.8))*(v-u-.368)/nx
            y=a+.184+(j+rng.uniform(.2,.8))*(b-a-.368)/ny
            if hit(x,y)[1]!=6:continue
            p=pt(x,y,-.018)
            bank=sin(x*.833+y*.41)+cos(x*.265-y*.678)
            if bank<-.51:
                g.sedge(p,.318,.247)
            else:
                for _ in range(4 if bank>.82 else 3):
                    g.shoot(p,rng.uniform(.278,.524)+bank*.094,.243,rng.choice(GROUND))
            if bank>1.24:
                for _ in range(3):
                    flower=p+radial(rng.uniform(0,tau))*.157+UP*rng.uniform(.613,.862)
                    stalk(g,p,flower,.004,(.087,.121,.038))
                    for j2 in range(6):
                        delta=radial(j2*tau/6)
                        side=UP.cross(delta)*.014
                        petal=flower+delta*.043-UP*.013
                        g.part([flower,petal-side,petal+side],[(0,1,2)],
                               (.495,.36,.213),[.53,1.02,.848])


def cafe(pt,x,y):
    f=Form()
    p=pt(x,y,.016)
    f.stem(p,p+UP*.048,.291,.269,IRON,24)
    f.stem(p+UP*.028,p+UP*.724,.054,.043,IRON,10)
    f.stem(p+UP*.703,p+UP*.749,.451,.451,ZINC,28)
    for j in range(4):
        yaw=pi*.5*j+.184*cos(x+j)
        rot=Matrix.Rotation(yaw,3,'Z')
        base=p+rot@Vector((0.,.84+.084*sin(y+j),.0))
        def at(u,v,h):return base+rot@Vector((u,v,h))
        for u in (-.192,.192):
            rail(f,[pt(*at(u,-.225,0).xy,-.043),at(u,-.18,.428),at(u,.18,.427),
                    pt(*at(u,.212,0).xy,-.047)],.014,IRON)
            rail(f,[at(u,.147,.427),at(u,.219,.816)],.013,IRON)
        for k in range(6):
            f.box(at(0.,(k-2.5)*.063,.444),(.408,.056,.026),CEDAR,rot)
        for k in range(3):
            f.box(at(0.,.189+.013*k,.651+.069*k),(.416,.025,.061),CEDAR,rot)
    return f


def baskets(pt):
    """Shrum Lane lamp, twin flower baskets and curbside cycle hoops."""
    f=Form()
    g=Understory(44852)
    rng=g.rng
    p=pt(448.52,-1921.8)
    f.stem(p-UP*.22,p+UP*.416,.149,.119,IRON,12)
    f.stem(p+UP*.41,p+UP*4.489,.079,.056,IRON,12)
    f.stem(p+UP*4.45,p+UP*4.53,.231,.214,IRON,18)
    f.stem(p+UP*4.53,p+UP*4.89,.181,.204,LIGHT,18)
    f.stem(p+UP*4.89,p+UP*5.03,.264,.051,IRON,18)
    for sign in (-1,1):
        a=p+UP*3.127
        b=a+Vector((0.,.532*sign,0.))
        rail(f,[a,b,a-UP*.197],.018,IRON)
        q=b-UP*.626
        f.stem(q-UP*.198,q,.12,.261,BRONZE,16)
        for i in range(3):
            f.stem(b,q+radial(i*tau/3)*.246,.006,.006,IRON,4)
        for j in range(88):
            axis=radial(j*2.399)
            d=rng.random()**.51
            root=q+axis*.146*d
            end=q+axis*d*.372+UP*(.232-.325*d*d+rng.uniform(-.057,.065))
            if j%5==0:
                g.shoot(q+axis*.235-UP*.297,.28,.098,rng.choice(GROUND))
            stalk(g,root,end,.004,(.072,.131,.029))
            colour=(.244,.023,.314) if d<.62 else rng.choice(((.647,.028,.165),(.702,.652,.594)))
            for h in range(5):
                v=radial(h*tau/5)
                side=UP.cross(v)*.021
                tip=end+v*.041+UP*.017
                g.part([end,tip-side,tip+side],[(0,1,2)],colour,[.39,.902,1.077])
    for x in (446.718,447.53):
        p=pt(x,-1921.75)
        arch=[p+Vector((0.,.373*cos(i*pi/12),.522+.37*sin(i*pi/12))) for i in range(13)]
        rail(f,[p+Vector((0.,.373,-.08)),*arch,p+Vector((0.,-.373,-.08))],.025,ZINC,10)
    return f,g


def festival(pt):
    posts=Form()
    cord=Form()
    for i in range(4):
        x=468.12+6.846*i
        a,b=pt(x,-1913.34,5.432),pt(x,-1929.471,5.416)
        for p in (a,b):
            q=pt(*p.xy,-.22)
            posts.stem(q,p,.062,.044,IRON,12)
            posts.stem(q,p-UP*4.88,.108,.088,BRONZE,12)
            posts.stem(p,p+UP*.124,.073,.051,BRONZE,12)
        points=[a.lerp(b,j/30)-UP*(.826*sin(pi*j/30)) for j in range(31)]
        rail(cord,points,.009,IRON,5)
        for p in points[1:-1]:
            cord.stem(p,p-UP*.109,.021,.021,IRON,7)
            cord.stem(p-UP*.109,p-UP*.154,.021,.05,LIGHT,8)
            cord.stem(p-UP*.154,p-UP*.202,.05,.013,LIGHT,8)
    return posts,cord


def fountain(pt):
    """Ornamental VWF10073. A horizontal inset water surface and stepped curb."""
    rng=Random(73)
    z=max(pt(x,y).z for x,y in POOL)+.16
    curb,water=Form(),Form()
    pts=[Vector((x,y,z)) for x,y in POOL]
    # Concave notch in eastern edge, with individual triangles from a
    # centre that stays inside the visible part of the basin.
    water.add(pts,[(0,1,6),(6,7,0),(1,2,6),(2,5,6),(2,3,5),(3,4,5)],WATER)
    for a,b in edges(pts):
        n=ceil((b-a).length/1.153)
        rot=(b-a).to_track_quat('X','Z').to_matrix()
        for i in range(n):
            p=a.lerp(b,(i+.5)/n)
            lower=pt(*p.xy,-.239).z
            curb.box(Vector((p.x,p.y,(lower+z)*.5)),((a-b).length/n,.277,z-lower),EDGE,rot)
            curb.box(p+UP*.045,((a-b).length/n-.009,.307,.116),SLAB,rot)
    for j in range(3):
        for i in range(3):
            p=Vector((456.848+1.012*i,-1820.4+1.32*j,z))
            water.stem(p-UP*.01,p+UP*.014,.112,.087,BRONZE,15)
            high=rng.uniform(.37,.968)
            prev=p
            for k in range(1,13):
                r=k/12
                q=p+radial(1.11*k+i+j)*.041*r**2+UP*high*r
                water.stem(prev,q,.022+.009*r,.021+.012*r,SPRAY,7)
                prev=q
            for k in range(23):
                d=radial(k*2.399)
                q=p+UP*(high*rng.uniform(.73,1.074))+d*rng.uniform(.029,.086)
                h=rng.uniform(.18,.892)
                q+=d*(h*.164)-UP*(h*h*high*.86)
                water.stem(q,q+UP*rng.uniform(.016,.057),.011,.005,SPRAY,5)
            for radius in (.163,.236,.355):
                rail(water,[p+radial(tau*k/19)*radius+UP*.004 for k in range(20)],.004,SPRAY,4)
    return curb,water


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    site=Grade(scene)
    col=group(scene,"218 | Wesbrook Village · Pedestrian square",MODULE)
    col["source"]="UBCV 324/337/343 and VWF10073. Street trees inferred at holes in UNA paving."
    for tag in (ZINC,ALLOY,IRON,SLAB,EDGE,CEDAR):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=2.31 if tag!=CEDAR else 1.783
    for tag,tint,rough,metal in (
            (WATER,(.066,.143,.167),.104,.185),(SPRAY,(.376,.486,.519),.195,.317),
            (LIGHT,(.881,.676,.348),.268,.01),(BARK,(.077,.057,.043),.912,0.),
            (BRONZE,(.223,.134,.067),.389,.618)):
        _,bs=gm.basic(tag,tint,rough,metal,tag)
        if tag==LIGHT:
            bs.inputs["Emission Color"].default_value=(*tint,1.)
            bs.inputs["Emission Strength"].default_value=1.83
    @lru_cache(maxsize=143000)
    def hit(x,y):
        return site.hit(*(matrix@Vector((x,y,0.))).xy)
    def pt(x,y,d=0.):return Vector((x,y,hit(x,y)[0]+d))
    def put(label,f,solid=False):
        ob=gm.asset(col,"Village | "+label,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid:ob["collider"]="mesh"
    def leaves(label,g):
        if not g.faces:return
        ob=_mesh(col,frame,"Village",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name="Village | "+label
    wells=[(x-.706,y-.702,x+.706,y+.702) for x,y in PITS]
    for tag,plan in (("West lane",(387.74,-1933.534,445.04,-1919.04)),
                     ("Mews",(456.16,-1934.883,493.924,-1907.054))):
        x,y,u,v=plan
        cuts=[q for q in wells+[b[1:] for b in BEDS] if q[0]<u and q[2]>x]
        put(tag,pave(pt,*plan,cuts))
    tree=Form()
    plate=Form()
    g=Understory(21473)
    for x,y in PITS:
        avenue(pt,(x,y),g,tree,plate)
        ob=bpy.data.objects.new("Village | Street tree",None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=pt(x,y,1.032)
        ob.empty_display_size=.031
        ob["collider"]="box"
        ob["size_m"]=[.208,.208,2.214]
    put("Branch structure",tree)
    put("Slotted grilles",plate)
    leaves("Street crowns",g)
    for k,sites in enumerate((BEDS[:1],BEDS[1:2],BEDS[2:])):
        kerb=Form()
        plants=Understory(1931+k)
        for b in sites:
            planting(pt,hit,b,plants,kerb)
        put("Bed coping "+str(k+1),kerb)
        leaves("Garden "+str(k+1),plants)
    for i,x in enumerate((391.774,404.08,417.637,435.13,441.137)):
        put("Promenade seat "+str(i+1),park_bench(pt,x,-1925.18,pi),True)
    for i,x in enumerate((470.76,474.31,479.086,482.327,487.1)):
        put("Cafe "+str(i+1),cafe(pt,x,-1909.861),True)
    hardware,flowers=baskets(pt)
    put("Shrum lamp and cycle stands",hardware,True)
    leaves("Shrum flower baskets",flowers)
    posts,lights=festival(pt)
    put("Catenary supports",posts,True)
    put("Hanging lights",lights)
    kerb,pool=fountain(pt)
    put("Granite coping",kerb,True)
    put("Nine jets",pool)
    for name,start,aim,lens in (
            (VIEWS[0],(441.91,-1923.85),(430.98,-1926.82,.896),23.33),
            (VIEWS[1],(490.91,-1920.458),(475.96,-1918.461,1.592),21.92),
            (VIEWS[2],(463.049,-1823.334),(458.06,-1819.16,.737),24.86)):
        camera(col,name,pt(*start,1.65),pt(*aim),lens).parent=frame
    return dict(cameras=list(VIEWS),ornamental_pool="VWF10073",estimated_trees=len(PITS),
                foliage=g.leaves,beds=[p[0] for p in BEDS],strings=4,cafe_tables=5)
