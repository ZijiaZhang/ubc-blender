"""Woodward Library, service apron and west IRC threshold at Hospital Lane."""
from math import atan2,hypot,pi,sin,cos,tau
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_BeatyGarden import Planting,LEAF,UP
from ScienceStudies_StormGarden import strip,cover
from ScienceStudies_Volkoff import wheeler

UID='VBL10262'
MODULE='LibraryCourtMall'
VIEWS=('WoodwardWalk','WoodwardCourt')
TRACK=((218.085,-510.921),(227.374,-511.372),(235.981,-511.68),
       (243.351,-511.757),(249.157,-512.345),(252.033,-512.743),
       (264.458,-514.465),(266.668,-514.771),(273.672,-516.136))


def top(e,x,y):
    return Vector((x,y,e.ground(x,y)))


def build(scene):
    e=Exterior(scene,'WLIB',UID,'489 | Hospital Lane · Woodward court',MODULE)
    e.col['sources']='UBCV WLIB / IRC, sidewalks 1039 1040 1042 5470 5471, Google May 2023'
    e.code='WWLK'
    iron=e.use('Street | Graphite')
    steel=e.use('Garden | Aluminium')
    zinc=e.use('Garden | Pewter')
    dark=e.use('IBLC | Shadow')
    white=e.use('IBLC | Porcelain')
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    weather=e.use('Garden | Coping',2.329)
    masonry=e.use('Garden | Cast',2.981)
    cedar=e.use('Garden | Cedar',1.39)
    opal=e.use('Southern | Opal globe')
    grain=e.paint('Rubber bumper',(.023,.026,.031),.63,.041)
    yellow=e.paint('Worn curb paint',(.693,.438,.036),.585,.068)
    blue=e.paint('Polyethylene',(.021,.086,.342),.487,.0)
    green=e.paint('Olive green',(.028,.151,.117),.542,.161)
    wine=e.paint('Oxide handrail',(.258,.052,.027),.44,.326)
    red=e.paint('Red enamel',(.418,.032,.021),.413,.27)
    cloud=e.paint('Frosted glass',(.26,.331,.332),.277,.156)
    pavers,curb,wear=Form(),Form(),Form()
    r=e.rng
    g=e.ground
    # Sidewalk chain follows the curve of the lane. Offsets at its eastern
    # end let the road apron follow on without an extra full-width crossing.
    for i,((x,y),(u,v)) in enumerate(zip(TRACK,TRACK[1:])):
        n=max(2,round((u-x)/1.231))
        for a,b,count,palette,h in ((-.791,.596,2,(pale,pale,cast),.025),
                                    (-.984,-.801,1,(yellow,yellow,cast),.056),
                                    (-1.342,-.991,1,(weather,masonry),.019)):
            strip(e,pavers if count==2 else curb,(x,y+a),(u,v+a),(u,v+b),(x,y+b),
                  n,count,palette,h)
        for j in range(12*n):
            t=r.uniform(.03,.967)
            xx=x+(u-x)*t
            yy=y+(v-y)*t+r.uniform(-.966,-.823)
            z=g(xx,yy)+.064
            w=r.uniform(.006,.036)
            wear.add([(xx-w,yy,z),(xx+w,yy-.006,z),(xx+w*.47,yy+.022,z+.001)],
                     [(0,1,2)],r.choice((cast,weather,masonry)))
    e.asset('Segmented lane sidewalk',pavers)
    e.asset('Yellow curb and dark gutter',curb)
    e.asset('Chipped paint',wear)

    trim,edge,wood=Form(),Form(),Form()
    bed=Planting(e)
    # Ground-level guard along the sidewalk. The higher guard and separate
    # lamp posts behind the bed already belong to LibraryMall.
    line=((219.432,-510.109),(239.923,-510.314),(247.378,-510.703))
    for (x,y),(u,v) in zip(line,line[1:]):
        n=round((u-x)/1.613)
        prev=None
        for i in range(n+1):
            a=x+(u-x)*i/n
            b=y+(v-y)*i/n
            p=top(e,a,b)
            trim.stem(p-UP*.115,p+UP*.974,.024,.024,zinc,9)
            trim.stem(p,p+UP*.069,.073,.071,steel,11)
            if prev is not None:
                for h in (.514,.962):
                    trim.stem(prev+UP*h,p+UP*h,.024,.024,steel,11)
                for j in range(4):
                    q=prev.lerp(p,(j+.5)*.25)
                    xx,yy=q.x,q.y+r.uniform(.246,.661)
                    bed.bush(wood,xx,yy,g(xx,yy),r.uniform(.884,1.27),cedar)
                mid=(prev+p)*.5
                e.collider('Edge rail',mid+UP*.516,((p-prev).xy.length,.072,.965),atan2(v-y,u-x))
            prev=p
    for i in range(191):
        x=r.uniform(219.432,247.23)
        y=r.uniform(-509.747,-507.021)
        bed.tuft(x,y,g(x,y),r.uniform(.284,.703),LEAF,7)
    e.asset('Galvanized rails and cuffs',trim)
    e.asset('Hospital Lane hedge · wood',wood)
    leaves=bed.finish('Hospital Lane hedge and groundcover','Landscape 2425')
    # Four spaces below the eastern wall. The existing apron has the
    # underlying pavers. Keep both ends of the connecting walk open.
    for i in range(5):
        x=252.034+2.561*i
        strip(e,edge,(x-.043,-510.693),(x+.043,-510.693),(x+.043,-505.953),
              (x-.043,-505.953),1,7,[white],.043,.0006)
        if i==4:continue
        u=x+1.28
        z=g(u,-506.527)
        edge.box((u,-506.527,z+.072),(1.648,.168,.123),weather)
        for side in (-1,1):
            edge.box((u+.614*side,-506.527,z+.134),(.168,.156,.017),yellow)
    for x,y in ((231.611,-512.921),(266.724,-515.986)):
        cover(e,edge,x,y,zinc,iron,dark)
    e.asset('Four parking stalls and catch basins',edge)
    bins,lights=Form(),Form()
    for i in range(4):
        wheeler(e,bins,249.304+i*.711,-506.275,blue,iron,grain,white)
    for i,k in enumerate((green,blue)):
        x=266.896
        y=-504.187+i*2.361
        z=g(x,y)
        bins.box((x,y,z+.806),(1.242,1.818,1.161),k)
        for d in (-.516,.524):
            bins.box((x,y,z+.808+d),(1.367,1.893,.073),k)
            for t in (-.699,.699):
                bins.stem((x+d,y+t-.062,z+.111),(x+d,y+t+.062,z+.111),.121,.121,grain,10)
                bins.box((x+d,y+t,z+.212),(.117,.202,.119),zinc)
        for j in range(2):
            bins.box((x,y+(j-.5)*.935,z+1.417),(1.343,.919,.088),grain)
        for j in range(13):
            bins.box((x,y+(j-6)*.136,z+1.465),(1.248,.064,.027),iron)
        bins.box((x-.634,y,z+.843),(.038,.592,.356),white)
        e.collider('Collection cart',(x,y,z+.741),(1.321,1.887,1.479))
    e.asset('Wheeled carts and ribbed hopper covers',bins)
    for x in (233.691,241.769,249.113,256.415):
        z=91.812
        lights.box((x,-505.871,z),(.386,.168,.208),iron)
        lights.stem((x,-505.967,z-.124),(x,-505.967,z-.049),.116,.182,opal,14)
        lights.stem((x,-505.967,z-.048),(x,-505.967,z+.028),.211,.189,iron,14)
    e.asset('Wall half shades',lights)

    # The May 2023 oblique shows a raised door beside the lower one.
    # Project the visible raised threshold onto the IRC 191 axis. Keep
    # the low door to the west and existing building shells unchanged.
    steps,rail,threshold,tree=Form(),Form(),Form(),Form()
    x=271.797
    y0=-504.412
    foot=g(x,y0)+.013
    dz=.157
    span=2.123
    landing=foot+10*dz
    guide=[]
    y=y0
    z=foot
    guide.append((y,z))
    for count,run,flat in ((1,.613,.517),(4,.308,.847),(5,.309,1.735)):
        pitch=atan2(count*dz,count*run)
        e.collider('Stair incline',(x,y+.5*run*count,z+.5*count*dz-.063),
                   (span,hypot(count*run,count*dz),.136),pitch,'X')
        for i in range(count):
            z+=dz
            steps.box((x,y+run*.5,(87.083+z)*.5),(span,run,z-87.083),cast)
            steps.box((x,y+.041,z-.025),(span+.011,.101,.049),pale)
            steps.box((x,y+.017,z+.003),(span-.069,.024,.012),iron)
            y+=run
        guide.append((y,z))
        steps.box((x,y+flat*.5,(z+87.083)*.5),(span,flat,z-87.083),weather)
        e.collider('Stair landing',(x,y+flat*.5,z-.117),(span,flat,.234))
        y+=flat
        guide.append((y,z))
    previous=None
    for u,h in guide:
        p=Vector((x-.991,u,h+.936))
        rail.stem(p-UP*1.013,p,.022,.022,wine,9)
        if previous is not None:
            for d in (0,.499):rail.stem(previous-UP*d,p-UP*d,.026,.026,wine,10)
        previous=p
    e.asset('Service stair and extended landings',steps)
    e.asset('Weathered red rail',rail)
    threshold.box((x,-497.149,landing+1.471),(1.764,1.827,3.282),masonry)
    threshold.box((x,-498.071,landing+1.088),(1.121,.117,2.289),iron)
    threshold.box((x,-498.142,landing+1.077),(.987,.072,2.101),red)
    threshold.box((x-.364,-498.227,landing+1.035),(.053,.099,.294),zinc)
    for i in range(3):
        threshold.box((x+(i-1)*.471,-498.116,landing+2.621),(.443,.073,.706),cloud)
    for j in (-1,1):
        threshold.box((x+j*.754,-498.118,landing+1.429),(.069,.073,2.852),steel)
    threshold.box((x,-498.129,landing+3.049),(1.67,.073,.084),zinc)
    for u,v,z,a,b,h in ((273.421,-501.179,88.325,1.079,4.931,1.292),
                        (273.421,-503.972,88.168,1.081,.637,1.367),
                        (273.421,-504.291,88.351,1.149,.131,1.704)):
        threshold.box((u,v,z),(a,b,h),masonry)
    threshold.box((273.409,-501.351,88.978),(.913,5.056,.088),iron)
    threshold.box((273.892,-501.259,89.061),(.169,5.831,.163),pale)
    threshold.box((273.417,-504.253,89.144),(1.147,.191,.12),pale)
    threshold.box((273.941,-499.108,90.553),(.391,.269,.182),iron)
    threshold.box((273.811,-499.108,90.447),(.181,.236,.052),opal)
    railwire=Vector((273.914,-499.108,90.609))
    threshold.stem(railwire,railwire+UP*2.491,.017,.017,zinc,8)
    e.asset('Red upper door, screened light and raised planter',threshold,solid=True)
    branch=Planting(e)
    for i in range(6):
        y=-503.849+i*.925
        branch.bush(tree,273.331,y,89.013,.727,cedar)
    root=Vector((273.388,-501.13,88.949))
    crown=root+Vector((-.128,.23,1.743))
    tree.stem(root,crown,.091,.049,cedar,9)
    for i in range(12):
        a=i*tau/12
        d=Vector((.822*cos(a),1.358*sin(a),r.uniform(.153,1.423)))
        q=crown+d
        tree.stem(crown-UP*.311,q,.036,.009,cedar,6)
        branch.bush(tree,*q,.741,cedar)
    e.asset('Service planter · low branching tree',tree)
    leaves+=branch.finish('Service planter · foliage','May 2023 photographic estimate')
    return e.finish([('WoodwardWalk',222.707,-511.341,(242.122,-507.904,91.944),24.3),
                     ('WoodwardCourt',270.868,-510.416,(270.452,-498.116,90.125),21.5)],
                    stair_treads=10,stalls=4,plant_triangles=leaves)
