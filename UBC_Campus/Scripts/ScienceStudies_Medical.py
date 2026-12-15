"""Medical Sciences Block C, 2176 Health Sciences Mall.

The lower storey is exposed along the north berm. The main approach
leaves route 2322 at the south canopy and joins the raised entry deck.
"""
from math import atan2, sin, cos, pi, hypot
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10094'
MODULE='MedicalMall'
VIEWS=('MedicalFront','MedicalEast')
TINTS={'Frame':(1.768,1.724,1.572),'Stone':(1.396,1.326,1.217),
       'Sill':(1.494,1.462,1.381),'Drip':(.618,.566,.505),
       'Infill':(1.184,.859,.646),'Infill faded':(1.268,.987,.746)}
SCANS={**ESB_SCANS,**{'MEDC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((271.160,-439.901),(271.137,-424.402),(220.836,-424.476),(220.844,-429.867),
      (219.749,-429.869),(219.752,-432.086),(220.781,-432.084),(220.792,-439.975))


def build(scene):
    e=Exterior(scene,'MEDC',UID,'174 | Health Sciences Mall · Medical Sciences Block C',MODULE)
    e.col['sources']='UBC GIS, Faculty of Medicine exterior photo, UBC Archives and NRCan DSM'
    p,high=e.survey(RING)
    cast,stone,sill,drip,tan,faded=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    metal=e.paint('Anodized trim',(.295,.301,.291),.364,.61)
    bronze=e.paint('Bronze glazing bars',(.057,.048,.039),.277,.664)
    teal=e.paint('Oxidized sill',(.076,.137,.131),.371,.538)
    navy=e.paint('UBC sign',(.011,.024,.081),.35,.203)
    zincwhite=e.paint('Roof equipment',(.476,.494,.489),.532,.313)
    roof=e.paint('Gravel',(.184,.178,.162),.762,.037)
    shades=[e.paint('Pale brick '+str(i),v,.689,.055) for i,v in enumerate([
        (.631,.635,.603),(.593,.591,.554),(.547,.546,.527),(.669,.663,.628)])]
    shell,edges,plant,trim=Form(),Form(),Form(),Form()
    lo,top=85.712,105.479
    # Main door point lies .65 m behind the surveyed south edge.
    q=p+[(263.438,-439.912),(263.438,-439.369),(267.817,-439.362),(267.817,-439.907)]
    e.body(shell,q,lo,93.793,drip,stone,stone)
    e.body(shell,p,93.771,top,drip,roof,sill)
    e.asset('Recessed ground and full upper floor plates',shell,solid=True)
    for i,a in enumerate(p):
        w=Face(a,p[(i+1)%len(p)])
        w.box(edges,w.length/2,.022,105.593,w.length+.137,.313,.424,cast)
        w.box(edges,w.length/2,.027,105.825,w.length+.187,.384,.06,zinc)
        w.box(edges,w.length/2,.087,105.332,w.length+.134,.291,.064,drip)
    e.asset('Coped roof edge',edges)

    # Brick return walls, lighter structural strips and a slight running
    # bond relief. Course positions continue below the sloping north bank.
    def masonry(w,u0,u1,z0,z1):
        span=u1-u0
        w.box(trim,(u0+u1)*.5,.074,(z0+z1)/2,span,.133,z1-z0,stone)
        dx=.333
        dz=.114
        for j in range(int((z1-z0)/dz)):
            a=u0-.5*dx*(j%2)
            while a<u1-.011:
                left,right=max(a,u0)+.005,min(a+dx,u1)-.005
                if right>left+.011:
                    w.box(trim,(left+right)/2,.148,z0+dz*(j+.5),right-left,
                          e.rng.uniform(.021,.039),dz-.012,e.rng.choices(shades,[6,6,3,2])[0])
                a+=dx

    # The deep mullions and shallow crossbars are separate from the
    # structural bays, so infill and reflected sky read at different depths.
    def bay(f,w,u,b,z,j,row):
        w.box(f,u,.081,z+.762,b-.052,.138,1.447,
              faded if (j+3*row)%7 in (0,3) else tan)
        w.box(f,u,.074,z+2.492,b-.046,.131,2.033,bronze)
        w.box(f,u,.136,z+1.428,b-.039,.247,.089,metal)
        w.box(f,u,.141,z+3.624,b-.027,.271,.179,sill)
        w.box(f,u,.177,z+3.516,b-.091,.201,.028,drip)
        width=(b-.202)/5
        for k in range(5):
            u0=u+(k-2)*width
            for h,height in [(1.817,.638),(2.833,1.289)]:
                w.box(f,u0,.153,z+h,width-.057,.061,height,e.rng.choice(glass))
                e.stats['windows']+=1
            w.box(f,u0-.5*width,.196,z+2.489,.051,.072,2.032,metal)
            if (j+4*k+row)%11==0:
                for h in range(6):
                    w.box(f,u0,.199,z+3.37-.087*h,width-.074,.031,.039,slate)
        w.box(f,u,.189,z+2.151,b-.137,.083,.062,bronze)
        w.box(f,u,.197,z+.074,b-.065,.124,.047,drip)
        for k in range(2):
            x=u+(-1 if k==0 else 1)*(b/2-.223)
            w.box(f,x,.161,z+.821,.025,.021,1.242,stone)
            for h in (.311,1.167):
                w.box(f,x,.181,z+h,.037,.023,.037,bronze)

    for i,n,label in [(1,14,'North'),(7,14,'South')]:
        w=Face(p[i],p[(i+1)%len(p)])
        b=w.length/n
        f=Form()
        for j in range(n+1):
            u=b*j
            x=w.pt(u,0,0).x
            low=93.76 if i==7 and 263<x<268 else 86.151
            w.box(f,u,.201,(low+105.392)*.5,.233,.442,105.392-low,cast)
            w.box(f,u-.086,.415,(low+105.262)*.5,.023,.036,105.262-low,sill)
            if j==n:
                break
            for row in range(5):
                z=86.694+3.716*row
                x=w.pt(u+b/2,0,0).x
                if i==7 and row==0:
                    if x<263:
                        w.box(f,u+b/2,.091,88.477,b-.081,.169,3.642,stone)
                    continue
                if (i==7 and row==1 and x>263) or (i==1 and row==0 and 264<x<268):
                    continue
                bay(f,w,u+b/2,b,z,j,row)
        e.asset(label+' · structure, bronze frames and infill',f)
    for i in (0,2,6):
        w=Face(p[i],p[(i+1)%len(p)])
        n=4 if i==0 else 2
        b=w.length/n
        f=Form()
        if i==0:
            masonry(w,.098,w.length-.098,87.020,105.358)
            for h in (93.563,97.311,101.028):
                w.box(f,w.length/2,.168,h,w.length-.155,.059,.074,bronze)
            for u in (.041,w.length-.041):
                w.box(f,u,.187,95.732,.217,.362,19.289,cast)
            e.asset('East expansion joints',f)
            continue
        for j in range(n):
            u=(j+.5)*b
            w.box(f,u-b/2,.187,95.732,.238,.382,19.289,cast)
            masonry(w,u-b/2+.093,u+b/2-.106,87.02,105.367)
        if i==2:
            face=Face(p[4],p[5])
            for j in range(4):
                z=92.411+3.566*j
                face.box(f,face.length/2,.061,z,face.length,.161,3.565,metal)
                for k in range(3):
                    face.box(f,face.length*(k+.5)/3,.167,z,face.length/3-.063,.067,3.414,glass[(j+k)%5])
                    e.stats['windows']+=1
        e.asset('End glazing '+str(i),f)
    e.asset('Brick end panels',trim)
    plant.box((246.47,-430.298,106.452),(41.226,5.943,2.063),zincwhite)
    plant.box((246.47,-430.298,107.512),(41.527,6.228,.113),zinc)
    for x in (231.384,240.767,248.293,259.818):
        plant.box((x,-426.824,(105.457+high)/2),(1.14,1.175,high-105.457),zincwhite)
        plant.box((x,-426.824,high-.105),(1.209,1.222,.187),metal)
        plant.box((x,-426.824,high-.007),(.901,.942,.019),gap)
        for i in range(8):
            plant.box((x,-426.212,high-.261-i*.091),(1.034,.092,.049),slate)
    for j in range(34):
        plant.box((226.443+j*1.209,-433.284,106.43),(.049,.053,1.915),metal)
    plant.box((224.124,-430.762,106.063),(2.454,2.534,1.217),sill)
    plant.stem((224.124,-430.762,106.652),(224.124,-430.762,106.872),.944,.944,gap,24)
    for j in range(9):
        plant.box((224.124,-430.762,106.899),(.029,1.887,.051),metal,Matrix.Rotation(j*pi/9,3,'Z'))
    e.asset('North flues and linear plant',plant)

    # Entry 675 has one leaf, side lights, a broad overhang and a short
    # run of stairs. The other doors face the west path and the low court.
    portal,stairs,rail,paving=Form(),Form(),Form(),Form()
    entry=90.819
    for idx,x,y,z,a in [(675,266.317,-439.253,entry,-pi/2),
                        (813,266.217,-424.278,e.ground(266.217,-424.278)+.021,pi/2),
                        (862,219.731,-430.996,e.ground(219.731,-430.996)+.021,pi)]:
        rot=Matrix.Rotation(a,3,'Z')
        def part(u,d,h,b,t,H,k):
            portal.box(Vector((x,y,z))+rot@Vector((d,u,h)),(t,b,H),k,rot)
        part(0,0,1.312,1.336,.313,2.651,bronze)
        part(0,.165,1.086,1.002,.118,2.161,alu)
        part(0,.228,1.259,.898,.077,1.728,glass[2])
        part(0,.292,1.142,.924,.062,.1,metal)
        part(.393,.338,1.191,.052,.101,.511,zinc)
        part(0,.189,2.393,1.208,.091,.337,glass[3])
        part(0,.243,.028,1.321,.348,.049,metal)
        e.stats['doors'][idx]=[x,y,round(z,3),1]
    for x,y,b in [(263.918,-439.847,.891),(264.982,-439.851,1.166),
                   (267.334,-439.847,.711),(269.431,-439.969,3.374)]:
        portal.box((x,y,92.241),(b,.162,2.981),bronze)
        n=max(1,round(b/1.137))
        for j in range(n):
            u=x+((j+.5)/n-.5)*b
            portal.box((u,y-.094,92.251),(b/n-.063,.053,2.817),glass[j%5])
            e.stats['windows']+=1
    portal.box((265.581,-441.496,93.798),(6.187,4.391,.304),stone)
    portal.box((265.581,-441.496,93.967),(6.299,4.587,.098),teal)
    portal.box((265.581,-443.695,93.811),(6.241,.089,.291),cast)
    portal.box((265.596,-443.779,93.794),(1.297,.084,.257),gap)
    e.text('2176',265.596,-443.837,93.792,.542,white,-pi/2)
    for x in (263.731,265.574,267.572):
        portal.box((x,-441.935,93.633),(.771,.277,.057),opal)
    e.asset('Canopy and entry leaves',portal)
    xa,xb=262.788,267.742
    cx=(xa+xb)*.5
    y0,y1=-444.068,-443.012
    foot=e.ground(266.296,y0)
    for i in range(3):
        z=foot+(i+1)*(entry-foot)/3
        y=y0+(i+.5)*.352
        stairs.box((cx,y,(z+89.716)/2),(xb-xa,.352,z-89.716),stone)
        stairs.box((cx,y-.145,z-.027),(xb-xa,.104,.053),sill)
        stairs.box((cx,y-.127,z-.006),(xb-xa-.086,.025,.021),drip)
    stairs.box((cx,-441.138,90.0595),(xb-xa,3.748,1.519),stone)
    e.collider('Canopy landing',(cx,-441.138,entry-.686),(xb-xa,3.748,1.372))
    e.collider('Three treads',(cx,(y0+y1)*.5,(foot+entry)*.5-.041),
               (xb-xa,hypot(y1-y0,entry-foot),.114),atan2(entry-foot,y1-y0),'X')
    for x in (xa+.091,xb-.091):
        rail.stem((x,y0,foot+.966),(x,y1,entry+.966),.029,.029,alu,12)
        rail.stem((x,y1,entry+.966),(x,-439.982,entry+.966),.029,.029,alu,12)
        for y,z in [(y0,foot),(y1,entry),(-441.549,entry),(-440.173,entry)]:
            rail.stem((x,y,z-.028),(x,y,z+.966),.027,.027,alu,12)
        for j in range(11):
            rail.box((x,y1+.137+j*.264,entry+.417),(.071,.167,.842),cast)
        rail.box((x,-441.484,entry+.857),(.109,3.058,.073),sill)
        e.collider('Guard',(x,-441.484,entry+.449),(.106,3.058,.906))
    rail.box((262.422,-444.102,90.993),(1.794,.117,.727),white)
    for x in (261.574,263.254):
        rail.box((x,-444.097,90.683),(.082,.091,1.429),metal)
    e.text('Medical Sciences',262.422,-444.178,91.127,1.554,navy,-pi/2)
    e.text('Block C',262.422,-444.178,90.867,.769,navy,-pi/2)
    e.asset('Entry terrace and treads',stairs)
    e.asset('Portal rails and directory',rail)
    for a,b,c,d,n,m in [(262.792,267.816,-445.547,y0,5,2),
                        (215.342,219.741,-431.979,-429.922,5,2),
                        (264.821,267.626,-424.359,-422.712,3,2)]:
        e.paving(paving,a,b,c,d,n,m,[broom,broom,broom,sill])
    e.asset('Walk joints',paving)
    leaf=[e.paint('Evergreen '+str(i),c,.749,.012) for i,c in enumerate(
        [(.016,.042,.015),(.037,.068,.021),(.071,.117,.035),(.115,.129,.042)])]
    bushes=Form()
    for a,b,n in [((223.016,-441.903),(262.148,-441.691),78),
                  ((268.782,-441.742),(271.927,-440.906),11),
                  ((218.118,-433.811),(218.193,-439.937),15),
                  ((221.859,-422.874),(256.087,-423.017),52)]:
        for i in range(n):
            t=(i+.5)/n
            x=a[0]+(b[0]-a[0])*t+e.rng.uniform(-.239,.232)
            y=a[1]+(b[1]-a[1])*t+e.rng.uniform(-.547,.539)
            z=e.ground(x,y)
            h=e.rng.uniform(.644,1.237)
            bushes.crown((x,y,z+.33*h),(.754,.697,.557*h),e.rng.choice(leaf[:2]),e.rng,1)
            for j in range(15):
                az=e.rng.uniform(0,2*pi)
                u=e.rng.uniform(.137,.713)
                pos=Vector((x+cos(az)*u,y+sin(az)*u,z+h*(.923-.824*u*u)))
                r=Matrix.Rotation(az,3,'Z')
                bushes.add([pos+r@Vector(v) for v in ((-.144,0,-.106),(.039,-.074,.011),
                    (.159,0,.082),(.017,.056,.026),(.038,0,.073))],
                    [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],e.rng.choice(leaf))
    e.asset('South and north shrub beds',bushes)
    return e.finish([('MedicalFront',254.917,-447.714,(264.718,-440.073,94.415),16.263),
                     ('MedicalEast',282.825,-431.811,(270.444,-432.167,95.412),16.811)],
                    main_roof_m=top,highest_m=round(high,4),landing_m=entry)
