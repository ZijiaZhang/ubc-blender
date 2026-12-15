"""University Boulevard north verge, Chemistry to Chemistry Physics.

Coordinate with VWF10004 StepPool. Its retained weirs, poles and paths
meet the connecting walk, banner mounts and lawn here at y about -267.
"""
from math import cos,sin,tau
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_BeatyGarden import Planting, LEAF, IRIS, UP
from ScienceStudies_Biomedical import Exterior

UID='VBL10328'
MODULE='StormGardenMall'
VIEWS=('ScienceRain','ChemistryRain')


def strip(e,f,a,b,c,d,n,m,tones,raise_by=.019,joint=.005):
    """Two end sections of a graded path. Supply corners in CCW order."""
    a,b,c,d=[Vector(v) for v in (a,b,c,d)]
    def pt(i,j):
        return a.lerp(d,j/m).lerp(b.lerp(c,j/m),i/n)
    for j in range(m):
        for i in range(n):
            q=[pt(i+u,j+v) for u,v in ((0,0),(1,0),(1,1),(0,1))]
            mid=sum(q,Vector((0.,0.)))*.25
            q=[v+(mid-v).normalized()*joint for v in q]
            v=[(x,y,e.ground(x,y)+raise_by) for x,y in q]
            f.add(v+[(x,y,z-.043) for x,y,z in v],
                  [(0,1,2),(0,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],e.rng.choice(tones))
            e.stats['pavers']+=1


def cover(e,f,x,y,frame,lid,openings):
    """Small cast inlet set in a rebated frame."""
    z=e.ground(x,y)
    f.box((x,y,z+.014),(.744,.463,.047),frame)
    f.box((x,y,z+.04),(.684,.397,.017),openings)
    for i in range(15):
        f.box((x+(i-7)*.045,y,z+.048),(.023,.395,.019),lid)
    for i in (-1,1):
        f.box((x,y+.117*i,z+.055),(.671,.017,.014),lid)


def build(scene):
    e=Exterior(scene,'CHEM',UID,'469 | University Boulevard · Chemistry lawns',MODULE)
    e.code='CHR'
    e.col['sources']='UBCV route 4563 and 3498, landscape areas 11935, 2596 and 2605, UBC Planning photographs'
    iron=e.use('Street | Graphite')
    steel=e.use('Garden | Aluminium')
    zinc=e.use('Garden | Pewter')
    gap=e.use('IBLC | Shadow')
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.771)
    soil=e.use('Garden | Earth',.974)
    cedar=e.use('Garden | Cedar',1.434)
    opal=e.use('Southern | Opal globe')
    gold=e.paint('Ochre leaves',(.406,.244,.081),.871,.01)
    orange=e.paint('Red enamel',(.431,.038,.016),.408,.235)
    r=e.rng
    g=e.ground
    path,edge=Form(),Form()
    tones=(pale,walk,walk,cast)
    # Adjacent turf polygons define the two oblique cuts of the walk.
    strip(e,path,(39.073,-267.017),(46.121,-267.017),(65.284,-257.063),(65.314,-253.578),5,24,tones)
    strip(e,path,(65.343,-266.962),(72.117,-266.945),(72.107,-253.49),(65.358,-253.49),6,13,tones)
    strip(e,path,(-20.272,-261.868),(-14.481,-267.118),(-10.603,-267.118),(-19.881,-257.918),
          8,4,tones)
    strip(e,edge,(-10.507,-267.152),(39.013,-267.066),(39.016,-266.911),(-10.505,-266.996),
          40,1,(pale,cast))
    strip(e,edge,(46.257,-267.032),(65.243,-266.965),(65.241,-266.811),(46.256,-266.871),
          15,1,(pale,cast))
    for x,y in ((24.216,-267.281),(49.113,-267.224),(65.788,-260.517)):
        cover(e,edge,x,y,zinc,iron,gap)
    e.asset('Lawn · diagonal walk 4563 and approach 3498',path)
    e.asset('Exposed edge and cast inlets',edge)

    bed,wood=Form(),Form()
    herb=Planting(e)
    for j in range(34):
        a=-28.726+j*47.597/34
        b=a+47.597/34
        ya=-247.734+(a+28.807)*.00761
        yb=ya+(b-a)*.00761
        strip(e,bed,(a,ya),(b,yb),(b,yb+.13),(a,ya+.13),1,1,(cast,),.056)
        strip(e,bed,(a,ya+.132),(b,yb+.132),(b,-245.987),(a,-245.987),2,2,(soil,),.021)
        for i in range(5):
            x=r.uniform(a,b)
            y=r.uniform(ya+.423,-246.384)
            h=.668+.154*sin(.8*x)+r.uniform(-.161,.156)
            herb.bush(wood,x,y,g(x,y),h,cedar)
            for j2 in range(3):
                xx=x+r.uniform(-.151,.148)
                yy=y+r.uniform(-.191,.326)
                herb.tuft(xx,yy,g(xx,yy),r.uniform(.186,.404),LEAF,8)
    e.asset('11935 · curb and earth',bed)
    e.asset('Chemistry · twigwork',wood)
    leaves=herb.finish('Clipped shrubs below screen wall','UBC Vancouver 11935')
    verge=Planting(e)
    scatter=Form()
    for x,y in ((-4.81,-264.26),(16.62,-264.38),(39.58,-264.6),(62.81,-264.44),
                (10.06,-253.65),(10.28,-249.57),(21.86,-257.54),(33.42,-256.72),(46.6,-259.18)):
        for i in range(56):
            a=r.random()*tau
            d=r.uniform(.341,1.063)
            u,v=x+d*cos(a),y+d*sin(a)
            if i%3==0:verge.tuft(u,v,g(u,v),r.uniform(.082,.171),IRIS,6)
            d=r.uniform(.401,2.157)
            u,v=x+d*cos(a),y+d*sin(a)
            p=Vector((u,v,g(u,v)+.031))
            t=Vector((cos(a),sin(a),.17))*r.uniform(.062,.143)
            n=Vector((-t.y,t.x,.007))*.318
            scatter.add([p,p+t*.45-n,p+t,p+t*.5+n,p+t*.54+UP*.008],
                        [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],gold if i%4 else cedar)
    for j in range(762):
        x=r.uniform(-10.275,65.094)
        if 38.817<x<46.496:continue
        y=-266.799+r.uniform(.003,.199)
        verge.tuft(x,y,g(x,y),r.uniform(.061,.169),IRIS,6)
    leaves+=verge.finish('Mown edge and tree bases','UBC Vancouver 2596 and 2605')
    e.asset('Plane and oak leaves',scatter)

    # Clamp the adjustable twin heads to the two existing StepPool poles,
    # keeping their original cantilevered shades and footings intact.
    heads,street=Form(),Form()
    for x,y in ((3.75,-267.388),(51.11,-267.384)):
        z=g(x,y)
        for i,side in enumerate((1,-1,1)):
            a=Vector((x,y,z+6.162-.315*i))
            b=a+Vector((.211*side,-.027,.085))
            d=Vector((.398*side,-.673,-.618)).normalized()
            heads.stem(a-UP*.047,a+UP*.047,.076,.076,zinc,12)
            heads.stem(a,b,.024,.021,iron,8)
            heads.stem(b-d*.033,b+d*.161,.074,.145,iron,14)
            heads.stem(b+d*.158,b+d*.179,.159,.159,zinc,14)
            heads.stem(b+d*.179,b+d*.183,.124,.124,opal,14)
        for h in (2.82,4.44):
            heads.stem((x,y,z+h-.063),(x,y,z+h+.064),.094,.094,zinc,14)
            heads.box((x+.447,y,z+h),(.711,.038,.042),steel)
        for i in range(3):
            heads.box((x+.422,y-.016,z+3.881-.051*i),(.423-.068*i,.023,.023),pale)
    e.asset('Boulevard · gimbals and banner fasteners',heads)
    hydrant(e,street,22.141,-266.438,orange,gold,steel,iron)
    e.asset('Chemistry · painted hydrant',street)
    return e.finish([('ScienceRain',63.637,-269.071,(40.421,-256.156,91.051),24.5),
                     ('ChemistryRain',15.185,-255.91,(-3.83,-247.341,92.927),21.3)],
                    plant_triangles=leaves,supplementary_heads=6)


def hydrant(e,f,x,y,paint,cap,metal,foot):
    z=e.ground(x,y)
    def p(h):return Vector((x,y,z+h))
    for a,b,r,s,k in ((-.131,.132,.197,.186,foot),(.129,.734,.129,.129,paint),
                      (.702,.762,.155,.155,paint),(.751,.837,.143,.084,cap),
                      (.837,.884,.038,.038,metal),(.178,.206,.158,.158,paint)):
        f.stem(p(a),p(b),r,s,k,14)
    for a in (0.,tau*.5,tau*.75):
        d=Vector((cos(a),sin(a),0))
        c=p(.528)
        f.stem(c,c+d*.191,.092,.078,paint,12)
        f.stem(c+d*.177,c+d*.221,.087,.081,cap,12)
        f.stem(c+d*.22,c+d*.246,.036,.036,metal,6)
    for i in range(8):
        a=i*tau/8
        d=Vector((.137*cos(a),.137*sin(a),0.))
        f.stem(p(.201)+d,p(.229)+d,.012,.012,metal,6)
    e.collider('Hydrant',p(.419),(.397,.397,.882))
