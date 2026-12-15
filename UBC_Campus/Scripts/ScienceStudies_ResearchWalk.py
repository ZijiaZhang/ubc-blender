"""Research frontage at the Hospital Lane and Health Sciences Mall crossing."""
from math import sin,cos,pi,tau
from mathutils import Matrix, Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_BeatyGarden import Planting,LEAF,IRIS,UP
from ScienceStudies_StormGarden import strip,cover
from ScienceStudies_Biomedical import Exterior

UID='VBL10107'
MODULE='ResearchWalkMall'
VIEWS=('ResearchWalk','ResearchLink')
TREE_ROW=((163.06,-507.57),(168.65,-507.62),(174.78,-507.21),(181.15,-507.22),
          (187.62,-507.29),(193.57,-507.38),(199.38,-507.17))


def fern(group,x,y,z,scale):
    p=Vector((x,y,z))
    r=group.r
    for i in range(9):
        a=i*tau/9+r.uniform(-.17,.17)
        f=Vector((cos(a),sin(a),0))
        side=Vector((-sin(a),cos(a),0))
        length=scale*r.uniform(.54,.92)
        start=p
        for j in range(6):
            t=(j+1)/6
            q=p+length*(f*t*t+UP*(1.627*t-1.399*t*t))
            group.leaf(start,q-start,.014*side,.004,LEAF[2])
            if j>0:
                for k in (-1,1):
                    group.leaf(start,(side*k+f*.63+UP*.166)*(.171-.021*j)*scale,
                               (UP*.016+f*.033)*scale,.027*scale,r.choice(LEAF))
            start=q


def build(scene):
    e=Exterior(scene,'SPPH',UID,'499 | Health Sciences Mall · Hospital Lane corner',MODULE)
    e.code='HSLN'
    e.col['sources']='UBC Vancouver 5472, 5466/67, 1962, 5473/5407, 2959, 2313, 2330 and Google 2023–24'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.691)
    iron=e.use('Street | Graphite')
    zinc=e.use('Garden | Pewter')
    silver=e.use('Garden | Aluminium')
    black=e.use('IBLC | Shadow')
    opal=e.use('Southern | Opal globe')
    cedar=e.use('Garden | Cedar',1.684)
    soil=e.use('Garden | Earth',1.165)
    chalk=e.paint('Road white',(.627,.634,.593),.719,.011)
    red=e.paint('Vermilion',(.502,.016,.014),.452,.116)
    navy=e.paint('Nameplates',(.009,.026,.113),.33,.179)
    yellow=e.paint('Curb yellow',(.778,.472,.053),.447,.04)
    g=e.ground
    r=e.rng
    paving,edge,paint=Form(),Form(),Form()
    tones=(walk,walk,pale,walk,cast)
    # The centre and both endpoints come from sidewalk object 5472.
    x0,x1=134.532,203.254
    y0,y1=-510.627,-510.904
    for a,b,n,k,h in ((-1.046,1.047,2,tones,.017),(-1.32,-1.058,1,[cast,walk],.047),
                       (-1.666,-1.323,1,[cast],.012)):
        strip(e,paving if n==2 else edge,(x0,y0+a),(x1,y1+a),(x1,y1+b),(x0,y0+b),58,n,k,h)
    # Connect the WLIB ramp corner to BRC's stair apron just outside the
    # earlier foreground modules. Continue the west sidewalk to the bend.
    for x,y,a,b,n in ((217.996,-519.999,218.088,-535.063,15),
                      (218.088,-535.063,218.097,-540.682,6),
                      (205.993,-519.478,205.629,-536.72,15)):
        right=.964 if y>-535 else -.018
        strip(e,paving,(a-.986,b),(a+right,b),(x+right,y),(x-.986,y),2,n,tones)
        strip(e,edge,(a-1.192,b),(a-.992,b),(x-.992,y),(x-1.192,y),1,n,[cast],.046)
    strip(e,paving,(202.281,-509.826),(204.237,-509.826),(204.121,-499.938),(202.193,-499.938),
          2,10,tones)
    strip(e,edge,(218.361,-519.196),(224.523,-519.216),(224.523,-518.978),(218.361,-518.958),
          8,1,[cast,yellow,yellow],.04)
    for x,y in ((141.871,-512.033),(182.729,-512.462),(213.117,-512.655)):
        cover(e,edge,x,y,zinc,iron,black)
    e.asset('SPPH edge and mall sidewalks',paving)
    e.asset('Broomed curb returns and gutters',edge)

    # Paired white lines follow each leg of the surveyed crossing. Retain
    # the original dark asphalt. The centre of Hospital Lane is unmarked.
    for a,b in (((203.254,-510.904),(218.085,-510.921)),
                ((203.254,-510.904),(205.993,-519.478)),
                ((218.085,-510.921),(217.996,-519.999))):
        p=Vector(a)
        q=Vector(b)
        along=(q-p).normalized()
        across=Vector((-along.y,along.x))
        for sign in (-1,1):
            aa=p+along*1.296+across*(sign*.997)
            bb=q-along*1.181+across*(sign*.997)
            strip(e,paint,aa-across*.072,bb-across*.072,bb+across*.072,aa+across*.072,
                  round((bb-aa).length/.442),1,[chalk],.027,.0007)
            for i in range(67):
                point=aa.lerp(bb,r.random())+across*r.uniform(-.065,.046)
                x,y=point
                z=g(x,y)+.029
                w=r.uniform(.002,.027)
                paint.add([(x-w,y,z),(x+w,y-.008,z),(x+.022,y+.008,z)],[(0,1,2)],cast)
    e.asset('Paired crossing marks',paint)
    sign=Form()
    x,y=217.087,-512.306
    z=g(x,y)
    p=Vector((x,y,z))
    angle=-pi*.794
    R=Matrix.Rotation(angle,3,'Z')
    sign.stem(p-UP*.083,p+UP*4.883,.083,.047,iron,14)
    sign.stem(p,p+UP*.22,.141,.111,zinc,14)
    sign.stem(p+UP*4.721,p+UP*4.838,.213,.182,opal,16)
    sign.stem(p+UP*4.824,p+UP*4.973,.341,.139,iron,20)
    def loc(d,h):return p+R@Vector((d,0,h))
    for d,radius,k in ((.097,.414,silver),(.109,.402,chalk),(.115,.376,red)):
        q=[loc(d,2.412)+R@Vector((0,radius*cos((i+.5)*tau/8),radius*sin((i+.5)*tau/8)))
           for i in range(8)]
        sign.add(q,[tuple(range(8))],k)
    sign.box(loc(.083,1.879),(.044,.506,.196),red,R)
    sign.box(loc(.094,3.106),(.087,1.557,.238),navy,R)
    e.text('STOP',*loc(.127,2.419),.601,chalk,angle)
    e.text('4-WAY',*loc(.119,1.886),.406,chalk,angle)
    e.text('Hospital Lane',*loc(.145,3.101),1.271,chalk,angle)
    e.collider('Crossing lamp',p+UP*2.446,(.173,.173,4.89))
    e.asset('Hospital Lane and four way stop',sign)

    # SPPH lawn strip. Preserve all seven recorded tulip trees even where
    # the nearest panorama shows only five in the field of view.
    turf=Planting(e)
    flecks=Form()
    for i in range(396):
        x=r.uniform(159.39,201.231)
        y=-509.421+r.uniform(.013,.176)
        turf.tuft(x,y,g(x,y),r.uniform(.069,.129),IRIS,6)
    for x,y in TREE_ROW:
        for i in range(46):
            a=r.uniform(0,tau)
            rad=r.uniform(.308,1.711)
            u,v=x+rad*cos(a),y+rad*sin(a)
            p=Vector((u,v,g(u,v)+.027))
            along=Vector((cos(a),sin(a),.133))*r.uniform(.064,.142)
            side=Vector((-sin(a),cos(a),.121))*.037
            flecks.add([p,p+along*.554-side,p+along-side*.573,p+along*.818,
                        p+along+side*.546,p+along*.477+side,p+along*.52+UP*.014],
                       [(k,(k+1)%6,6) for k in range(6)],r.choice((cedar,soil)))
            if rad<.776:turf.tuft(u,v,g(u,v),r.uniform(.082,.172),IRIS,6)
    leaves=turf.finish('Grass at tulip trees','UBCV lawn 2313')
    e.asset('Tulip leaf litter',flecks)

    # FBIC has a splayed northern face. Taper the gravel edge as it
    # approaches the retained FBIC walkway and planting at its west tip.
    planting=Planting(e)
    wood,gravel,rocks=Form(),Form(),Form()
    def north(x):
        if x<160.576:return -518.938-(x-139.073)*1.435/21.503
        return -520.373+(x-160.576)*2.116/40.498
    for i in range(51):
        x=145.952+i*.818
        y=north(x)+.307
        up=north(x+.818)+.307
        strip(e,gravel,(x,y),(x+.818,up),(x+.818,up+.159),(x,y+.159),2,1,[cast],.028)
        for j in range(12):
            u=x+r.random()*.815
            v=north(u)+r.uniform(.324,.451)
            s=r.uniform(.014,.067)
            p=Vector((u,v,g(u,v)+.027))
            gravel.crown(p,(s,s*.813,s*.662),r.choice((cast,walk,pale,soil)),r,0)
        if y> -518.939:continue
        yy=r.uniform(y+.321,-518.491)
        if i%2==0:fern(planting,x,yy,g(x,yy),r.uniform(.222,.483))
        if i%3:
            planting.bush(wood,x+.215,yy,g(x+.215,yy),r.uniform(.291,.732),cedar)
    for x,y,s in ((153.678,-518.881,.526),(157.411,-519.026,.474)):
        z=g(x,y)
        rocks.crown((x,y,z+.113),(s,s*.803,s*.676),cast,r,2)
        e.collider('Boulder',(x,y,z+.179),(1.574*s,1.389*s,.91*s))
    # Keep the older clipped shrub line at BRC and add an understory
    # along the exposed northwestern bed.
    for i in range(83):
        x=r.uniform(219.527,221.475)
        y=r.uniform(-534.678,-521.671)
        if x<220.823 and y>-526.007:continue
        planting.bush(wood,x,y,g(x,y),r.uniform(.681,1.311),cedar)
        if i%3==0:fern(planting,x,y,g(x,y),r.uniform(.36,.691))
    e.asset('FBIC · gravel margin',gravel)
    e.asset('FBIC · two near-wall boulders',rocks)
    e.asset('Shrub stems',wood)
    leaves+=planting.finish('Understory, rushes and fern pinnules','FBIC north edge and bed 2330')
    return e.finish([('ResearchWalk',150.326,-510.677,(168.981,-513.78,93.451),24.3),
                     ('ResearchLink',203.807,-510.824,(218.732,-521.095,92.431),21.6)],
                    plant_triangles=leaves,tree_bases=7)
