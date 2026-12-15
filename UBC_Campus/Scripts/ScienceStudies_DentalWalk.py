"""Landscape walk to the MacDonald opening and Friedman south court."""
from math import sin,cos,pi,tau
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_BeatyGarden import Planting,LEAF,IRIS,UP
from ScienceStudies_StormGarden import strip

UID='VBL10366'
MODULE='DentalWalkMall'
VIEWS=('DentalWalk','DentalLink')


def chain(e,f,pts,width,tones,pitch=1.25,height=.018):
    """Mitre at each survey point before placing the concrete joints."""
    pts=[Vector(v) for v in pts]
    tangents=[(b-a).normalized() for a,b in zip(pts,pts[1:])]
    normals=[Vector((-q.y,q.x)) for q in tangents]
    offset=[]
    for i,p in enumerate(pts):
        l=normals[max(i-1,0)]
        r=normals[min(i,len(normals)-1)]
        offset.append((l+r)*(.5*width/max(.19,1+l.dot(r))))
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        strip(e,f,a-offset[i],b-offset[i+1],b+offset[i+1],a+offset[i],
              max(1,round((b-a).length/pitch)),max(1,round(width/1.116)),tones,height)


def build(scene):
    e=Exterior(scene,'MCDN',UID,'529 | Dentistry · courtyard walk',MODULE)
    e.code='DNTY'
    e.col['sources']='UBCV paths 2–6 1535 1536 1585 1586 1588 1589 3857 3859 3860 3861'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.926)
    wood=e.use('Science | Aged seat',1.57)
    moss=e.paint('Leaf litter',(.231,.179,.065),.89,.02)
    r=e.rng
    g=e.ground
    lawn,diagonal,porch=Form(),Form(),Form()
    tones=(walk,walk,cast,pale)
    # Join the east end at the joint to MacDonaldMall's existing portal.
    chain(e,lawn,((359.622,-492.118),(390.663,-492.587),(394.789,-489.762),
                  (414.832,-489.751)),2.194,tones)
    chain(e,lawn,((368.358,-469.455),(389.188,-474.838),(394.882,-477.965),
                  (394.796,-488.656)),1.943,tones)
    chain(e,lawn,((395.791,-478.502),(413.227,-488.645)),1.783,tones)
    # South lawn X. The crossing diagonals terminate short of the joint
    # where individual diagonal ends would overlap.
    for a,b in (((361.188,-494.113),(370.593,-504.704)),
                ((372.149,-504.969),(389.688,-493.245)),
                ((360.183,-514.486),(370.395,-506.282)),
                ((372.011,-506.361),(380.196,-515.548))):
        chain(e,diagonal,(a,b),1.751,tones)
    e.paving(diagonal,370.252,372.325,-506.611,-504.503,2,2,[walk,cast])
    chain(e,porch,((359.484,-469.687),(368.358,-469.455),(368.378,-461.585),
                   (373.346,-456.175),(383.193,-455.848)),1.796,tones)
    chain(e,porch,((385.592,-455.841),(390.319,-455.883),(394.939,-460.469),
                   (394.882,-476.841)),1.902,tones)
    e.asset('MacDonald · grass triangle paths',lawn)
    e.asset('Friedman · entry paths',porch)
    e.asset('South lawn · crossed walks',diagonal)

    branch,litter=Form(),Form()
    shrubs=Planting(e)
    for a,b,c,d,m in ((396.657,413.989,-477.098,-473.216,86),
                      (409.887,414.272,-473.019,-460.313,61),
                      (361.893,366.274,-467.863,-459.164,52)):
        for j in range(m):
            x,y=r.uniform(a,b),r.uniform(c,d)
            h=r.uniform(.584,1.084)
            shrubs.bush(branch,x,y,g(x,y),h,wood)
            for k in range(3):
                u,v=x+r.uniform(-.286,.286),y+r.uniform(-.34,.34)
                shrubs.tuft(u,v,g(u,v),h*r.uniform(.163,.467),LEAF,9)
    for x,y in ((364.74,-487.06),(370.49,-487.57),(375.35,-474.23),
                (384.47,-477.36),(387.21,-482.99),(388.49,-468.46),
                (380.22,-458.33),(386.39,-458.41),(400.8,-496.88),
                (394.29,-513.32),(405.54,-480.44),(401.92,-493.34)):
        for j in range(51):
            a=r.random()*tau
            rad=r.uniform(.481,2.13)
            u,v=x+rad*cos(a),y+rad*sin(a)
            if j%3==0:shrubs.tuft(u,v,g(u,v),r.uniform(.094,.221),IRIS,6)
            p=Vector((u,v,g(u,v)+.027))
            b=Vector((cos(a),sin(a),.097))*r.uniform(.086,.181)
            t=Vector((-sin(a),cos(a),.003))*.036
            litter.add([p,p+b*.55-t,p+b,p+b*.63+t,p+b*.49+UP*.014],
                       [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],moss if j%2 else wood)
    e.asset('Wooded borders · branchwork',branch)
    e.asset('Oak and chestnut leaf fall',litter)
    leaves=shrubs.finish('Groundcover and tree collars','UBCV 2584 2539 and adjacent lawns')

    edge=Form()
    # Beds flanking the small south return. Leave the doorway on route
    # 4 and the diagonal heading to the public throughway unobstructed.
    for pts in (((396.374,-472.687),(409.512,-473.379),(409.669,-460.051)),
                ((366.749,-457.024),(366.726,-468.109),(361.665,-468.179))):
        chain(e,edge,pts,.153,[cast,pale],1.15,.093)
    e.asset('Bed edge · pressed concrete',edge)
    # At the southern junction route 3859 falls toward the Macdonald
    # lawn. Rails, boulders and painted marker use the 2019 panorama.
    guard,seat,rocks=Form(),Form(),Form()
    steel=e.use('Garden | Aluminium')
    pole=e.use('Street | Graphite')
    white=e.use('IBLC | Porcelain')
    redwood=e.use('Earth | Honey',2.54)
    a=Vector((380.196,-515.548))
    b=Vector((372.011,-506.361))
    unit=(b-a).normalized()
    across=Vector((-unit.y,unit.x))
    for side in (-1,1):
        previous=None
        for i in range(9):
            u,v=a.lerp(b,i/8)+across*(1.001*side)
            p=Vector((u,v,g(u,v)))
            guard.stem(p-UP*.086,p+UP*.964,.022,.022,steel,9)
            guard.stem(p,p+UP*.051,.061,.059,steel,10)
            if previous is not None:
                guard.stem(previous+UP*.964,p+UP*.964,.025,.025,steel,10)
            previous=p
    for j in range(5):
        u,v=a.lerp(b,.166+j*.157)-across*(1.821+.211*sin(j))
        z=g(u,v)
        size=r.uniform(.398,.65)
        rocks.crown((u,v,z+.197),(size*.953,size*.716,size*.807),cast,r,2)
        e.collider('Boulder',(u,v,z+.269),(size*1.519,size*1.256,size*.881))
    for i in range(5):
        x,y=365.361+i*1.371,-517.537
        z=g(x,y)
        seat.box((x,y,z+.154),(1.365,.752,.537),cast)
        for j in range(7):
            seat.box((x,y+(j-3)*.102,z+.452),(1.361,.088,.081),redwood)
        e.collider('Bench run',(x,y,z+.224),(1.367,.729,.515))
    x,y=377.843,-514.962
    z=g(x,y)
    guard.stem((x,y,z-.029),(x,y,z+.934),.073,.071,pole,14)
    guard.stem((x,y,z+.932),(x,y,z+1.002),.073,.068,white,14)
    e.collider('Capped post',(x,y,z+.478),(.157,.157,1.002))
    x,y=372.688,-512.269
    z=g(x,y)
    guard.box((x,y,z+.037),(.396,.279,.078),steel)
    guard.box((x,y,z+.079),(.357,.224,.019),pole)
    e.asset('Lawn rails, marker and plaque',guard)
    e.asset('Cedar topped seat wall',seat,.005)
    e.asset('Five boulders',rocks)
    return e.finish([('DentalWalk',398.061,-489.769,(417.116,-489.667,92.896),21.5),
                     ('DentalLink',393.158,-476.926,(386.986,-455.483,94.332),22.1)],
                    plant_triangles=leaves)
