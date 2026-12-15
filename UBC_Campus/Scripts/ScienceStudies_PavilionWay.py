"""Koerner Pavilion red garden walk and east court landscape."""
from math import sin,cos,pi,tau
from mathutils import Vector,Matrix
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_BeatyGarden import Planting,LEAF,UP
from ScienceStudies_DentalWalk import chain
from ScienceStudies_StormGarden import hydrant

UID='VBL10318'
MODULE='PavilionWayMall'
VIEWS=('PavilionWay','PavilionGate')


def build(scene):
    e=Exterior(scene,'KPAV',UID,'549 | Hospital · sheltered garden walk',MODULE)
    e.code='KPWK'
    e.col['sources']='UBCV 1626 1827 3855 2324 2217, NRCan DSM, Google 3D and UBC Studios 2022'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.634)
    steel=e.use('Garden | Aluminium')
    ash=e.use('Garden | Pewter')
    dark=e.use('Street | Graphite')
    opal=e.use('Southern | Opal globe')
    white=e.use('IBLC | Porcelain')
    cedar=e.use('Garden | Cedar',1.597)
    red=e.paint('Oxide roof',(.324,.044,.028),.467,.291)
    faded=e.paint('Faded seams',(.449,.091,.052),.439,.314)
    ruby=e.paint('Painted column',(.178,.027,.021),.364,.401)
    glass=e.paint('Diffuse rooflight',(.343,.443,.475),.242,.246)
    yellow=e.paint('Corner yellow',(.757,.481,.037),.486,.143)
    blue=e.paint('Hospital blue',(.012,.038,.138),.351,.234)
    g=e.ground
    r=e.rng
    roof,support,skylight,path=Form(),Form(),Form(),Form()
    # The return broadens beneath three adjacent barrel lights. The
    # original south entry and the PPAV awning remain separate assets.
    a,b=272.336,317.846
    y=-624.213
    pitch=(b-a)/12
    for j in range(12):
        x=a+pitch*(j+.5)
        roof.box((x,y,97.919),(pitch-.013,3.261,.167),red)
        for t in range(7):
            roof.box((x+pitch*(t-3)/7,y,98.028),(.041,3.274,.069),faded)
        roof.box((x,y,97.823),(pitch-.031,2.892,.052),pale)
        support.stem((x,y,97.731),(x,y,97.812),.134,.141,dark,14)
        support.stem((x,y,97.714),(x,y,97.737),.106,.106,opal,14)
    def pier(x,y):
        z=g(x,y)
        support.box((x,y,(97.855+z)*.5),(.119,.119,98.062-z),ruby)
        support.box((x,y,z+.071),(.196,.193,.216),cast)
        support.box((x,y,97.653),(.17,.17,.286),red)
        e.collider('Pier',(x,y,(z+97.86)*.5),(.159,.159,97.86-z))
    for s in (-1,1):
        roof.box(((a+b)*.5,y+s*1.605,97.881),(b-a,.114,.391),red)
        roof.box(((a+b)*.5,y+s*1.644,98.081),(b-a,.044,.055),faded)
    for j in range(13):
        x=a+j*pitch
        support.box((x,y,97.693),(.089,3.136,.186),ruby)
        for s in (-1,1):pier(x,y+s*1.411)
    ya,yb=-627.652,-621.143
    half=1.263
    for j in range(3):
        x=b+(j*2+1)*half
        def rib(t,y):
            return Vector((x-half*cos(pi*t),y,98.021+.838*sin(pi*t)))
        for i in range(16):
            v0,v1=i/16,(i+1)/16
            skylight.add([rib(v0,ya),rib(v1,ya),rib(v1,yb),rib(v0,yb)],[(0,1,2,3)],glass)
            for k in range(7):
                yy=ya+(yb-ya)*k/6
                skylight.stem(rib(v0,yy),rib(v1,yy),.034,.034,steel,8)
        for yy in (ya,yb):
            fan=[rib(i/16,yy) for i in range(17)]
            idx=tuple(range(17))
            skylight.add(fan,[idx if yy==yb else idx[::-1]],glass)
    for i in range(4):
        x=b+2*i*half
        roof.box((x,(ya+yb)*.5,97.947),(.149,yb-ya,.226),red)
        for yy in (ya,yb):pier(x,yy)
    for yy in (ya,yb):roof.box((b+half*3,yy,97.912),(half*6+.123,.139,.257),red)
    roof.box((327.071,-624.409,97.964),(3.29,6.517,.261),red)
    for yy in (ya,yb):pier(328.589,yy)
    e.collider('Red walk roof',((a+b)*.5,y,97.921),(b-a,3.261,.226))
    e.collider('Barrel walk roof',(323.259,-624.396,98.233),(10.891,6.512,.603))
    e.asset('Long red walk · seams and eaves',roof)
    e.asset('Walk · supports, ties and lights',support)
    e.asset('East return · three barrel lights',skylight)
    tones=(pale,walk,walk,cast)
    e.paving(path,272.407,322.266,-625.402,-623.611,42,2,tones)
    e.paving(path,325.371,328.931,-627.489,-621.395,3,5,tones)
    e.paving(path,322.321,325.321,-640.891,-632.987,3,7,tones)
    e.asset('Sheltered path to 1626',path)

    # Complete 1827 to the south, only the northern edge of 3855 toward
    # Wesbrook. The central crosswalk, posts and lower doors are retained.
    approach,kerb,lamps=Form(),Form(),Form()
    chain(e,approach,((356.359,-619.336),(356.563,-634.243),(377.471,-634.225)),
          1.934,tones)
    q=((356.324,-584.623),(357.069,-582.607),(358.517,-579.024),
       (359.501,-576.757),(362.25,-574.15),(364.66,-572.43),(370.157,-570.081),
       (376.023,-568.53),(377.824,-567.751))
    chain(e,approach,q,1.741,tones)
    chain(e,kerb,((357.614,-584.85),(359.579,-579.275),(360.447,-577.532),
                  (362.899,-575.128),(365.189,-573.562),(370.521,-571.172),
                  (376.431,-569.636)),.176,(yellow,yellow,cast),.669,.073)
    # Rounded planted forecourt island. Its original shrubs and approach
    # stripes stay where they are in the PavilionMall collection.
    verge=((365.51,-589.02),(365.51,-586.14),(366.22,-584.5),(367.58,-582.96),
           (368.79,-582.64),(369.64,-582.58),(370.7,-582.82),(371.6,-583.38),
           (372.22,-584.29),(372.43,-585.56),(372.44,-589.01),(365.51,-589.02))
    chain(e,kerb,verge,.174,(yellow,yellow,cast),.418,.112)
    for x,y in ((364.887,-570.798),(372.987,-567.987)):
        z=g(x,y)
        lamps.stem((x,y,z-.118),(x,y,z+4.054),.077,.051,dark,14)
        lamps.stem((x,y,z+3.861),(x,y,z+4.003),.124,.237,opal,16)
        lamps.stem((x,y,z+3.999),(x,y,z+4.154),.349,.113,dark,16)
        lamps.box((x,y-.097,z+2.817),(.686,.051,.261),blue)
        e.text('UBC Hospital',x,y-.132,z+2.823,.571,white,-pi/2)
        e.collider('Court post',(x,y,z+2.037),(.173,.173,4.103))
    hydrant(e,lamps,375.009,-566.882,red,yellow,steel,dark)
    e.asset('Curved east walk and southern extension',approach)
    e.asset('Traffic island · chipped curb',kerb)
    e.asset('Court · disc lamps, markers and hydrant',lamps)

    shrubs=Planting(e)
    stems=Form()
    for a,b,c,d,n in ((325.956,329.165,-640.311,-628.645,64),
                      (329.444,343.959,-640.482,-636.864,79),
                      (298.69,308.295,-623.297,-619.491,57),
                      (284.956,295.49,-623.219,-619.629,56)):
        for j in range(n):
            x,y=r.uniform(a,b),r.uniform(c,d)
            t=g(x,y)
            shrubs.bush(stems,x,y,t,r.uniform(.518,1.103),cedar)
            shrubs.tuft(x,y,t,r.uniform(.218,.456),LEAF,9)
    e.asset('Shelter understory · stems',stems)
    count=shrubs.finish('Garden walk · foreground shrubs','UBCV beds 2203 2211 2217')
    return e.finish([('PavilionWay',299.166,-629.447,(318.832,-624.683,97.249),20.838),
                     ('PavilionGate',374.26,-569.118,(354.311,-585.632,97.226),20.294)],
                    plant_triangles=count,barrel_rooflights=3)
