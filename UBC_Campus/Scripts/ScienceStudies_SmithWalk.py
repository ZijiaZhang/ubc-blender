"""Service lane between Michael Smith Laboratories and Food Nutrition Health."""
from math import sin,cos,tau
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_BeatyGarden import Planting,LEAF,UP
from ScienceStudies_StormGarden import strip,cover
from ScienceStudies_Ocean import Face

UID='VBL10221'
MODULE='SmithWalkMall'
VIEWS=('SmithWalk','SmithTrees')


def build(scene):
    e=Exterior(scene,'MSL',UID,'509 | East Mall · Smith and FNH lane',MODULE)
    e.code='MSLN'
    e.col['sources']='UBC Vancouver 2327, routes 6256 1880 6261 6255, Google Aug 2024'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    walk=e.use('Garden | Coping',2.738)
    steel=e.use('Garden | Aluminium')
    ash=e.use('Garden | Pewter')
    wood=e.use('Garden | Cedar',1.67)
    iron=e.use('Street | Graphite')
    gap=e.use('IBLC | Shadow')
    light=e.use('Southern | Opal globe')
    yellow=e.paint('Worn safety yellow',(.714,.448,.031),.511,.119)
    pine=e.paint('Forest enamel',(.029,.093,.078),.299,.355)
    brick=e.paint('Buff return',(.639,.532,.376),.832,.008)
    peach=e.paint('Tinted concrete',(.422,.32,.245),.774,.021)
    g=e.ground
    r=e.rng
    path,curb,drain=Form(),Form(),Form()
    # Meet the existing SmithMall paving at y -421.73.
    for a,b,c,d,n in ((50.048,-422.019,104.051,-421.924,43),
                      (45.699,-431.03,77.559,-430.926,26),(77.559,-430.926,104.071,-430.806,22)):
        lo,hi=(-1.016,.184) if b>-425 else (-1.249,1.294)
        strip(e,path,(a,b+lo),(c,d+lo),(c,d+hi),(a,b+hi),n,2,(walk,cast,walk,pale))
        t=lo-.219 if b>-425 else hi+.011
        strip(e,curb,(a,b+t),(c,d+t),(c,d+t+.201),(a,b+t+.201),n,1,(cast,pale),.055)
    strip(e,path,(39.334,-436.741),(46.991,-432.286),(45.571,-429.779),(38.419,-435.601),
          8,2,(walk,pale))
    strip(e,path,(47.593,-420.794),(50.914,-420.761),(50.834,-413.805),(47.603,-413.817),
          3,6,(peach,peach,walk))
    strip(e,curb,(47.448,-421.128),(47.622,-421.047),(47.591,-414.314),(47.395,-414.317),
          1,6,(yellow,cast,yellow),.066)
    for x,y in ((48.214,-422.761),(69.722,-423.421),(94.706,-423.392),(98.947,-429.315)):
        cover(e,drain,x,y,ash,iron,gap)
    e.asset('Service apron and sidewalk joints',path)
    e.asset('Worn corner paint and curb',curb)
    e.asset('Slotted gutter grates',drain)

    # West return. The original upper screen and projecting glazed canopy
    # remain in place above the green lower panels on the service apron.
    w=Face((51.211,-409.517),(51.197,-420.447))
    shell,gate=Form(),Form()
    z=g(50.748,-417.514)
    w.box(shell,8.1,.313,z+1.307,5.604,.181,3.052,walk)
    for row in range(29):
        for j in range(21):
            u=5.519+.261*j+.129*(row%2)
            if u>10.817:continue
            w.box(shell,u,.414,z+.049+row*.101,.251,.058,.091,brick if (j+row)%11 else pale)
    for u,b,h in ((7.131,2.899,2.519),(9.662,1.111,2.207)):
        w.box(gate,u,.469,z+h/2,b+.162,.126,h+.214,iron)
        w.box(gate,u,.542,z+h/2,b,.067,h,pine)
        if b>2:
            for j in range(31):
                w.box(gate,u,.592,z+.041+j*.081,b-.047,.04,.023,pine)
            for t in (-1.457,0.,1.457):w.box(gate,u+t,.601,z+h*.5,.064,.083,h,steel)
            w.box(gate,u,.616,z+h+.136,b+.241,.176,.114,steel)
        else:
            w.box(gate,u-.312,.601,z+.988,.059,.094,.289,steel)
            w.box(gate,u,.598,z+.117,b-.031,.045,.163,ash)
    for u in (5.629,10.642):
        w.box(gate,u,.549,z+2.311,.223,.301,.186,steel)
        w.box(gate,u,.593,z+2.212,.199,.191,.037,light)
    x,y=49.826,-414.811
    q=g(x,y)
    gate.stem((x,y,q-.052),(x,y,q+1.101),.089,.089,yellow,14)
    gate.stem((x,y,q+1.101),(x,y,q+1.173),.089,.031,yellow,14)
    e.collider('Yellow bollard',(x,y,q+.548),(.191,.191,1.139))
    gate.stem((49.869,-420.039,z-.241),(49.869,-420.039,92.412),.232,.232,cast,12)
    e.collider('Corner pier',(49.869,-420.039,z+1.406),(.491,.491,3.142))
    e.asset('Service bay · pale brick',shell)
    e.asset('Paired lamps and green panels',gate)
    e.collider('Service wall',w.pt(8.122,.411,z+1.376),(.521,5.553,2.861),w.angle)

    # Low walk to FNH entrance 193 follows the existing terrain down to
    # the retained depressed porch. Keep the 3.42 m old landing clear.
    bank,steelwork,twigs=Form(),Form(),Form()
    strip(e,bank,(75.24,-436.707),(78.654,-436.707),(78.773,-432.196),(75.205,-432.251),
          3,8,(walk,pale,cast))
    for s in (-1,1):
        last=None
        for j in range(8):
            y=-432.694-j*.917
            x=76.943+s*(1.661+.211*max(0,2-j))
            z=g(x,y)+.039
            if y<-436.745:z=max(z,88.876-(y+441.617)*.109)
            p=Vector((x,y,z+.933))
            steelwork.stem(p-UP*1.171,p,.022,.022,iron,9)
            if last is not None:
                for h in (.0,.456):steelwork.stem(last-UP*h,p-UP*h,.025,.025,iron,9)
            last=p
    for a,b,c,d in ((62.757,-432.721,73.302,-436.673),(81.977,-436.72,92.699,-433.15)):
        for i in range(13):
            t=(i+.5)/13
            x=a+(c-a)*t
            y=b+(d-b)*t
            z=g(x,y)
            bank.box((x,y,z+.022),(.842,.308,.281),cast)
    # Flare the existing MSL stair guard toward the southern apron.
    for s in (-1,1):
        x=92.784+s*.664
        z=g(x,-417.72)
        a=Vector((x,-417.763,z))
        b=Vector((x+s*.408,-419.221,z))
        for j in range(12):
            p=a.lerp(b,j/11)
            steelwork.stem(p,p+UP*1.138,.014,.014,steel,6)
        for h in (.181,1.122):steelwork.stem(a+UP*h,b+UP*h,.029,.029,steel,9)
    x,y=87.812,-432.865
    z=g(x,y)
    steelwork.box((x,y,z+.435),(.661,.619,.911),ash)
    steelwork.box((x,y,z+.911),(.682,.644,.079),iron)
    steelwork.box((x,y,z+.954),(.442,.331,.027),gap)
    e.collider('Square bin',(x,y,z+.485),(.675,.637,.959))
    e.asset('FNH approach and sloped bed edges',bank)
    e.asset('FNH rails and Smith balusters',steelwork)
    ivy=Planting(e)
    for i in range(518):
        x=r.uniform(44.717,95.288)
        y=r.uniform(-438.417,-433.226)
        if 73.501<x<79.533:continue
        if x<73.501 and y> -432.921-max(0,x-62.731)*.373:continue
        if x>79.533 and y> -436.832+max(0,x-81.981)*.321:continue
        z=g(x,y)
        h=r.uniform(.236,.515)
        ivy.bush(twigs,x,y,z,h,wood)
        if i%3==0:ivy.tuft(x,y,z,h,LEAF,11)
    leaves=ivy.finish('Ivy and fern margins','UBCV planting 2327')
    e.asset('FNH · low branch structure',twigs)
    return e.finish([('SmithWalk',43.294,-424.375,(50.957,-416.803,91.428),21.3),
                     ('SmithTrees',85.422,-430.621,(70.482,-435.629,90.589),23.3)],
                    plant_triangles=leaves)
