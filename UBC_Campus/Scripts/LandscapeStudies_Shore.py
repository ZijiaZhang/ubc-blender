"""Maple court between Haida / Salish House and the Totem Park commons.

Garden-space cuts of UBCV 421 at the edges of the pavilion, service walk
and earlier building approaches. Production geometry pending user testing.
"""
from functools import lru_cache
from math import cos,ceil,floor,sin,tau
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade,camera,group
from LandscapeStudies_Bosque import FERN,GROUND,frond
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk,leaf
from LandscapeStudies_Totem import CAST,FIELD,WET,PALE,SCANS
from Mall_North import _mesh
from Maquette import Form
import Garden_Materials as gm


MODULE = "ShoreBeds"
VIEWS = ("MapleCourt","MagnoliaPath","SalishGarden")
UP = Vector((0.,0.,1.))
METAL = "Garden | Pewter"
SURFACE = (
    (-422.587,-968.764),(-399.9,-968.891),(-399.9,-968.752),(-394.147,-968.752),
    (-394.147,-1002.6),(-400.974,-1002.6),(-437.319,-1002.245),(-437.318,-1002.6),
    (-439.97,-1002.6),(-439.97,-997.806),(-438.577,-997.772),(-438.56,-996.),
    (-438.256,-994.539),(-437.4,-993.499),(-435.031,-992.206),(-432.948,-990.857),
    (-431.05,-989.903),(-429.76,-989.459),(-428.19,-988.773),(-428.559,-987.874),
    (-428.782,-987.144),(-428.877,-986.1),(-428.814,-985.126),(-428.618,-984.49),
    (-427.781,-982.889),(-431.679,-979.443),(-431.582,-972.441),
    (-439.97,-972.511),(-439.97,-968.752))
NORTH = (
    (-417.128,-977.281),(-416.163,-974.984),(-415.835,-973.78),(-415.705,-972.264),
    (-429.665,-972.425),(-430.069,-978.866),(-426.302,-982.195),(-425.083,-981.883),
    (-424.454,-981.775),(-423.875,-981.811),(-422.929,-981.989),(-421.569,-982.413))
SOUTH = (
    (-415.72,-980.065),(-416.458,-979.751),(-417.024,-980.06),(-417.707,-980.684),
    (-420.039,-983.191),(-420.173,-983.883),(-419.948,-984.718),(-419.815,-985.543),
    (-419.844,-986.697),(-419.98,-987.417),(-420.379,-988.168),(-421.066,-989.142),
    (-421.722,-989.546),(-423.177,-990.203),(-424.477,-990.226),(-425.358,-990.447),
    (-426.264,-990.538),(-428.561,-990.459),(-430.067,-990.699),(-434.945,-993.122),
    (-436.396,-994.092),(-436.874,-995.086),(-436.925,-995.916),(-436.81,-997.418),
    (-415.815,-997.429))
EAST = (
    (-410.223,-977.074),(-412.837,-977.101),(-412.735,-982.602),(-410.145,-982.745),
    (-410.123,-997.733),(-401.094,-997.647),(-401.1,-995.628),(-397.807,-995.548),
    (-397.098,-994.729),(-397.055,-981.583),(-399.9,-981.583),(-399.9,-972.179),
    (-410.152,-972.264))
WEST = SURFACE[10:27]+((-439.97,-972.511),(-439.97,-997.772))


def edges(poly):
    return list(zip(poly,poly[1:]+poly[:1]))


def intersection(edge,y):
    (u,v),(a,b)=edge
    return u+(a-u)*(y-v)/(b-v)


def clip(points,x,sign):
    """Keep the half-plane of one transverse joint."""
    result=[]
    for (a,b),(u,v) in edges(points):
        left=(a-x)*sign>=0.
        right=(u-x)*sign>=0.
        if left:
            result.append((a,b))
        if left!=right:
            result.append((x,b+(v-b)*(x-a)/(u-a)))
    return result


def paving(hit):
    """Cut a surveyed polygon with three holes into staggered walks.

    Insert horizontal breaks at each contour vertex before filling between
    successive edge pairs. The curves and the narrow diagonal are retained.
    """
    slab=Form()
    border=Form()
    rings=(SURFACE,NORTH,SOUTH,EAST)
    segs=[e for ring in rings for e in edges(ring)]
    ys=sorted({y for ring in rings for _,y in ring})
    rng=Random(421)
    tags={}
    south,north=ys[0],ys[-1]
    pitch=1.17
    width=.624
    v=-1003.12
    x0=-440.02
    j=0
    while v<north:
        lo=max(south,v+.004)
        hi=min(north,v+pitch-.004)
        origin=x0+.5*width*(j%2)
        cut=sorted({lo,hi,(lo+hi)*.5,*[y for y in ys if lo<y<hi]})
        for a,b in zip(cut,cut[1:]):
            if b-a<.0002:
                continue
            mid=(a+b)*.5
            active=[e for e in segs if min(e[0][1],e[1][1])<mid<max(e[0][1],e[1][1])]
            active.sort(key=lambda e:intersection(e,mid))
            for left,right in zip(active[::2],active[1::2]):
                p,q,r,s=intersection(left,a),intersection(right,a),intersection(right,b),intersection(left,b)
                bounds=[(p,a),(q,a),(r,b),(s,b)]
                for i in range(floor((min(p,s)-origin)/width),ceil((max(q,r)-origin)/width)):
                    u=origin+i*width
                    piece=clip(clip(bounds,u+.0032,1),u+width-.0032,-1)
                    if len(piece)<3:
                        continue
                    if (j,i) not in tags:
                        tag=rng.choice((FIELD,FIELD,FIELD,CAST,CAST,PALE))
                        tags[j,i]=(tag,rng.uniform(.015,.019))
                    tag,h=tags[j,i]
                    tris=[]
                    x,y=piece[0]
                    for k in range(1,len(piece)-1):
                        x1,y1=piece[k]
                        x2,y2=piece[k+1]
                        if (x1-x)*(y2-y)-(y1-y)*(x2-x)>.0000008:
                            tris.append((0,k,k+1))
                    if not tris:
                        continue
                    pts=[(x,y,hit(x,y)[0]+h) for x,y in piece]
                    slab.add(pts,tris,tag)
                    for (x,y,z),(xx,yy,zz) in edges(pts):
                        if (x-xx)**2+(y-yy)**2<.000001:
                            continue
                        if (abs(x-xx)<1e-6 or (abs(y-yy)<1e-6 and
                                                (abs(y-lo)<1.e-6 or abs(y-hi)<1.e-6))):
                            slab.add([(x,y,z),(x,y,z-.053),(xx,yy,zz-.053),(xx,yy,zz)],
                                     [(0,1,2,3)],WET)
        j+=1
        v+=pitch
    # Thin upright landscape edging at the bed boundary. Its upper arris
    # meets the concrete. It never spans any of the four diagonal routes.
    for ring in (NORTH,SOUTH,EAST,SURFACE[10:27]):
        pairs=edges(ring)
        if ring==SURFACE[10:27]:
            pairs=pairs[:-1]
        for u,v in pairs:
            a,b=Vector((*u,0)),Vector((*v,0))
            count=max(1,ceil((b-a).length/.47))
            side=UP.cross((b-a).normalized())*.009
            for k in range(count):
                q,r=a.lerp(b,k/count),a.lerp(b,(k+1)/count)
                q.z=hit(*q.xy)[0]+.025
                r.z=hit(*r.xy)[0]+.025
                cap=[q-side,r-side,r+side,q+side]
                border.add(cap+[t-UP*.119 for t in cap],[(0,1,2,3),(0,4,5,1),(2,6,7,3)],METAL)
    return slab,border,len(tags)


def bleeding_heart(g,p):
    """Arching pink flowering stems above paired, cut foliage."""
    r=g.rng
    az=r.random()*tau
    d=radial(az)
    side=UP.cross(d)
    h=r.uniform(.23,.357)
    q=p
    for j in range(1,9):
        t=j/8
        k=p+UP*h*(1.54*t-.673*t**3)+d*(.21*t*t)
        stalk(g,q,k,.0036,(.135,.162,.066))
        q=k
        if j<5:
            u=radial(az+j*2.41)
            for v in (-.71,0.,.71):
                leaf(g,k,(u+UP.cross(u)*v).normalized(),r.uniform(.014,.043),
                     .091,.034,r.choice(FERN))
        elif j>=6:
            bud=k-UP*r.uniform(.042,.068)+side*r.uniform(-.024,.024)
            stalk(g,k,bud,.0019,(.127,.186,.054))
            for sign in (-1,1):
                outer=bud+side*(sign*.009)-UP*.009
                lip=bud+side*(sign*.015)-UP*.016
                lower=bud-UP*.027
                g.part([bud,outer+d*.008,lip,lower,outer-d*.008],
                       [(0,1,2),(0,2,4),(1,3,2),(2,3,4),(0,4,3),(0,3,1)],
                       (.51,.089,.146),[.64,.96,1.29,.81,1.08])
            g.part([lower-d*.004,lower+d*.004,lower-UP*.008],
                   [(0,1,2)],(.743,.581,.499),[.79,.99,.93])


def beds(col,frame,hit,trunks):
    stats={}
    row=((-436.81,-1003.836),(-401.15,-1004.094),(-401.154,-1002.62),(-436.82,-1002.26))
    for index,(name,oid,shape) in enumerate((("North maples",1100,NORTH),("West maples",1100,WEST),
                                             ("Magnolia",972,SOUTH),("Cherry",990,EAST),
                                             ("Salish ribbon",950,row))):
        segs=edges(shape)
        g=Understory(42160+index)
        r=g.rng
        count=flowers=0
        y0=min(y for _,y in shape)
        y1=max(y for _,y in shape)
        pitch=.625 if index!=4 else .443
        y=y0+pitch*.56
        while y<y1:
            xs=sorted(intersection(e,y) for e in segs
                      if min(e[0][1],e[1][1])<y<max(e[0][1],e[1][1]))
            for x0,x1 in zip(xs[::2],xs[1::2]):
                number=int((x1-x0)/pitch)
                for i in range(number):
                    x=x0+(i+r.uniform(.27,.73))*(x1-x0)/number
                    v=y+r.uniform(-.146,.146)
                    z,m,n=hit(x,v)
                    if m!=6 or n<.66 or any((x-a)**2+(v-b)**2<.306**2 for a,b in trunks):
                        continue
                    gap=.215
                    if any(hit(x+gap*u,v+gap*w)[1]!=6 for u,w in ((1,0),(0,1),(-1,0),(0,-1))):
                        continue
                    count+=1
                    p=Vector((x,v,z-.011))
                    tall=index!=4 and all(hit(x+.48*u,v+.48*w)[1]==6 for u,w in
                                          ((1,0),(0,1),(-1,0),(0,-1)))
                    hue=sin(.863*x+.36*v)+cos(1.281*v-.13*x)
                    if tall and hue>.816:
                        a=r.uniform(0,tau)
                        colour=r.choice(FERN)
                        for k in range(r.randint(4,6)):
                            frond(g,p,radial(a+2.39*k),r.uniform(.363,.587),colour)
                    elif hue<-.57 or (not tall and r.random()<.64):
                        g.sedge(p,r.uniform(.091,.216),r.uniform(.054,.226))
                        if hue>-.39 and r.random()<.353:
                            bleeding_heart(g,p)
                            flowers+=1
                    else:
                        h=r.uniform(.349,.745) if tall else r.uniform(.132,.261)
                        tone=r.choice(GROUND)
                        for _ in range(4 if tall else 3):
                            g.shoot(p,h*r.uniform(.81,1.16),.19 if tall else .113,tone)
            y+=pitch
        if g.faces:
            ob=_mesh(col,frame,"Maples",np.asarray(g.points),np.asarray(g.faces,"i"),
                     "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
            ob.name=ob.data.name="Maple court | "+name
            ob["ground_source"]="UBCV landscape_soft "+str(oid)
        stats[name]=dict(footprints=count,leaves=g.leaves,blades=g.blades,flowers=flowers)
    return stats


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    inv=matrix.inverted()
    grade=Grade(scene)
    col=group(scene,"168 | Totem Park · Haida and Salish gardens",MODULE)
    col["source"]="UBCV 421, 950, 972, 990, 1100. PWL DP12013 and DP15032 photos."
    @lru_cache(maxsize=82000)
    def hit(x,y):
        return grade.hit(*(matrix@Vector((x,y,0))).xy)
    for tag in (CAST,FIELD,PALE,WET,METAL):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=2.04
    slab,border,units=paving(hit)
    for title,f in (("Paths and circular plaza",slab),("Steel landscape edging",border)):
        ob=gm.asset(col,"Maple court | "+title,f,0.,np.mean(f.v,axis=0))
        ob.parent=frame
    trunks=[]
    for o in scene.objects:
        if "tree_id" in o:
            p=inv@o.matrix_world.translation
            if -441.<p.x< -394. and -1005.<p.y< -970.:
                trunks.append((p.x,p.y))
    summary=beds(col,frame,hit,trunks)
    def xyz(x,y,h):
        return (x,y,hit(x,y)[0]+h)
    for name,start,aim,lens in (
            (VIEWS[0],(-427.34,-982.53),(-421.76,-990.24,.64),23.13),
            (VIEWS[1],(-413.85,-986.83),(-417.92,-983.72,.96),22.8),
            (VIEWS[2],(-401.83,-999.76),(-409.98,-1003.63,.81),23.02)):
        camera(col,name,xyz(*start,1.647),xyz(*aim),lens).parent=frame
    bpy.context.view_layer.update()
    return dict(panels=units,planting=summary,cameras=list(VIEWS))
