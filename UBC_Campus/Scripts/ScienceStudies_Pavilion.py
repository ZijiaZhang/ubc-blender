"""UBC Hospital Koerner Pavilion, 2211 Wesbrook Mall.

The east drive turns back beneath the south ward wing. Keep both vehicle
lanes and the parallel sidewalk open. The inner low roof is visible from
the exterior. No hospital rooms or indoor routes are represented.
"""
from math import atan2, sin, cos, pi, hypot
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10318'
MODULE='KoernerPavilion'
VIEWS=('PavilionSouth','PavilionWest')
TINTS={'Pebble finish':(1.644,1.606,1.489),'Washed band':(1.806,1.763,1.618),
       'Stains':(1.195,1.164,1.044),'Service wall':(1.239,1.267,1.243),
       'Kerb':(1.041,1.031,1.006)}
SCANS={**ESB_SCANS,**{'KPAV | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((371.506,-538.007),(371.553,-522.536),(346.005,-522.458),(346.013,-519.979),
      (329.655,-519.929),(329.598,-538.350),(270.792,-538.290),(270.759,-619.270),
      (280.045,-619.254),(280.044,-618.109),(299.858,-618.171),(299.856,-618.895),
      (329.593,-618.985),(329.539,-636.431),(345.788,-636.481),(345.793,-634.400),
      (353.389,-634.397),(353.397,-619.162),(375.150,-619.094),(375.169,-612.747),
      (378.662,-612.759),(378.706,-598.657),(374.449,-598.645),(374.467,-593.202),
      (352.596,-593.198),(352.590,-564.197),(374.824,-564.266),(374.843,-557.964),
      (378.301,-557.974),(378.343,-543.916),(375.141,-543.905),(375.160,-538.019))


def build(scene):
    e=Exterior(scene,'KPAV',UID,'215 | Wesbrook Mall · Koerner Pavilion',MODULE)
    e.col['sources']='UBC buildings and routes, University Archives, Vancouver Coastal Health, Ubyssey, NRCan DSM'
    p,high=e.survey(RING)
    wall,pale,dirt,cast,kerb=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    metal=e.paint('Bronze frames',(.042,.044,.049),.277,.638)
    blue=e.paint('Plant blue',(.057,.163,.267),.41,.498)
    navy=e.paint('Pavilion sign',(.011,.039,.158),.449,.213)
    cyan=e.paint('Blue canopy',(.016,.128,.418),.384,.181)
    curb=e.paint('Pavement markings',(.641,.654,.617),.684,.031)
    roof=e.paint('Gravel roof',(.183,.101,.099),.792,.023)
    wood=e.paint('Cedar soffit',(.172,.069,.029),.616,.083)
    silver=e.paint('Painted posts',(.438,.474,.491),.355,.591)
    low,core,bars,soffit,plant=tuple(Form() for _ in range(5))
    # Northern service doors are inset one module behind the floor plate.
    # The Biomedical Research Centre touches only the northwest corner.
    q=[p[0],p[1],p[2],p[3],p[4],p[5],(324.056,-538.343),(324.056,-539.212),
       (273.951,-539.164),(273.951,-538.291),p[6],(270.776,-581.466),
       (271.947,-581.466),(271.947,-592.502),(270.773,-592.501)]+p[7:18]+[
       (353.373,-607.497),(351.105,-607.497),(351.105,-605.268),(353.353,-605.268),
       (353.337,-593.198),(351.971,-593.198),(351.974,-589.168),(352.593,-589.168),
       (352.591,-575.194),(351.944,-575.194),(351.944,-572.786),(352.592,-572.786),
       p[25],p[26],(374.839,-556.578),(372.707,-556.578),(372.707,-546.022),
       (375.132,-546.022),p[31]]
    e.body(low,q,87.3,99.318,cast,roof,pale)
    # Ground island between the drive lanes. Centre lines run near
    # x=360.5 and 376.2. The accessible sidewalk follows x=356.
    q=[(364.062,-598.481),(364.062,-617.331),(373.075,-617.331),
       (373.075,-611.024),(366.049,-611.024),(366.049,-608.837),
       (366.692,-608.837),(366.692,-605.17),(373.075,-605.17),(373.075,-598.481)]
    e.body(low,q,92.929,99.329,cast,roof,wall)
    e.asset('Public frontage, drive island and service level',low,solid=True)
    # Break the roof mass around the deep open lightwell on the DSM.
    e.body(core,p,99.287,100.117,wall,roof,pale)
    e.body(core,[p[6],p[7]]+p[8:13]+[(346.041,-618.989),(352.592,-618.992),
       (352.591,-591.981),(308.779,-591.981),(308.779,-564.219),
       (352.589,-564.219),(352.589,-538.339)],100.093,114.879,wall,roof,cast)
    e.body(core,[(331.137,-564.217),(331.137,-591.99),(352.596,-591.99),
       (352.591,-564.217)],100.092,114.871,wall,roof,cast)
    core.box((319.975,-578.123,100.418),(22.533,27.949,1.124),roof)
    e.body(core,[p[3],p[4],p[5],(346.01,-538.339)],100.093,114.551,wall,roof,pale)
    e.body(core,p[12:16]+[(345.834,-618.942)],100.093,114.566,wall,roof,pale)
    e.asset('Ward block with recessed court and end cores',core,solid=True)
    e.body(bars,[(352.561,-538.072),(352.564,-564.213)]+p[26:32],100.094,
           110.218,wall,roof,wall)
    e.body(bars,[(352.564,-593.195),(352.565,-619.143)]+p[18:24],100.095,
           110.238,wall,roof,pale)
    e.body(bars,p[15:18]+[(345.818,-619.145)],100.095,104.613,wall,roof,pale)
    e.asset('Two lower east wards',bars,solid=True)
    for i in range(134):
        soffit.box((353.246+i*.19,-606.12,99.255),(.176,25.803,.087),wood)
    for x in (355.201,360.721,375.951):
        for y in (-595.835,-601.422,-608.327,-615.478):
            soffit.box((x,y,99.153),(.359,1.123,.134),opal)
    e.asset('Timber slats over hospital drive',soffit)
    # The pale blue louvred attic is higher over the U-shaped western
    # block. The cut-out above the low roof stays open to the sky.
    attic=[(278.837,-543.118),(278.816,-612.817),(348.792,-612.803),
           (348.819,-543.143)]
    holes=[(308.501,-563.736),(331.521,-563.736),(331.521,-592.067),(308.501,-592.067)]
    for x,y,b,d in [(293.718,-577.978,29.766,69.699),(328.639,-553.423,40.222,20.612),
                    (328.641,-602.459,40.284,20.861),(340.166,-577.901,17.323,28.346)]:
        plant.box((x,y,117.405),(b,d,5.116),blue)
        plant.box((x,y,119.936),(b+.139,d+.144,.171),roof)
    for a,b in list(zip(attic,attic[1:]+attic[:1]))+list(zip(holes,holes[1:]+holes[:1])):
        w=Face(a,b)
        for j in range(24):
            w.box(plant,w.length*.5,.119,115.089+j*.197,w.length,.236,.089,slate)
        n=max(1,round(w.length/3.733))
        for j in range(n+1):
            w.box(plant,w.length*j/n,.141,117.445,.122,.236,5.041,blue)
        w.box(plant,w.length/2,.114,120.042,w.length+.164,.333,.142,zinc)
    for x,y in [(293.266,-576.012),(315.021,-549.672),(340.129,-524.334),
                (367.321,-550.809),(368.618,-605.583)]:
        z=120.004 if x<330 else 114.506 if y>-530 else 110.209
        h=max(.869,high-z) if x<330 else 1.425
        plant.box((x,y,z+.571),(4.588,4.128,1.128),zinc)
        for k in (-1,1):
            plant.stem((x+k,y,z+.765),(x+k,y,z+h),.407,.373,alu,12)
            plant.stem((x+k,y,z+h-.047),(x+k,y,z+h+.012),.277,.277,gap,12)
    for x in (282.81,287.18,291.55,295.92):
        plant.box((x,-587.113,120.351),(3.924,4.042,.767),zinc)
        plant.stem((x,-587.113,120.737),(x,-587.113,120.881),1.693,1.693,gap,24)
        for j in range(10):
            plant.box((x,-587.113,120.946),(.041,3.428,.046),alu,Matrix.Rotation(pi*j/10,3,'Z'))
    for y in (-551.172,-606.036):
        plant.box((367.392,y,111.115),(6.311,4.061,1.841),pale)
        for x in (364.263,370.521):
            plant.stem((x,y,110.215),(x,y,112.031),2.023,2.023,pale,18)
    e.asset('Blue plant enclosure and grouped vents',plant)

    # Thin angled strips between broad pebble-finished spandrels. Project
    # the glazing toward the base and draw a narrow shadow on every sill.
    def band(f,w,z,sloping=False):
        n=max(1,round(w.length/1.754))
        b=w.length/n
        w.box(f,w.length*.5,.208,z,w.length,.419,1.646,metal)
        for j in range(n):
            u=(j+.5)*b
            d=.621 if sloping else .237
            r=w.R@Matrix.Rotation(-atan2(d-.184,1.533),3,'Y')
            mat=glass[(j+int(z))%5]
            f.box(w.pt(u,.467+(d-.184)/2,z),(.071,b-.059,hypot(d-.184,1.541)),mat,r)
            f.box(w.pt(u-b/2,.504+(d-.184)/2,z),(.095,.043,hypot(d-.184,1.551)),metal,r)
            if j%5==1 or (j+int(z))%7==0:
                w.box(f,u+.312*b,.556,z,.221*b,.047,1.428,pale)
            e.stats['windows']+=1
        w.box(f,w.length/2,.524,z-.812,w.length,.827,.111,slate)
        w.box(f,w.length/2,.337,z+.824,w.length,.712,.073,dirt)
        w.box(f,w.length/2,.341,z-1.724,w.length,.712,1.729,wall)
        for j in range(n):
            w.box(f,(j+.366)*b,.704,z-1.043,.033,.021,e.rng.uniform(.221,.511),dirt)
    east=[(p[18],p[19]),(p[20],p[21]),(p[22],p[23]),(p[23],p[24]),
          (p[25],p[26]),(p[26],p[27]),(p[28],p[29]),(p[30],p[31]),
          (p[31],(352.587,-538.073))]
    for i,(a,b) in enumerate(east):
        w=Face(a,b)
        f=Form()
        for z in (103.122,107.909):
            band(f,w,z,True)
        w.box(f,w.length/2,.323,109.499,w.length,.712,1.483,wall)
        w.box(f,w.length/2,.207,110.251,w.length+.217,.979,.129,pale)
        e.asset('Drive ribbons '+str(i),f)
    outer=[(p[5],p[6]),(p[6],p[7]),(p[7],p[12]),(p[24],p[25]),
           (p[13],p[14]),(p[12],p[13]),(p[4],p[5])]
    for i,(a,b) in enumerate(outer):
        w=Face(a,b)
        f=Form()
        for z in (102.005,106.836,111.673):
            band(f,w,z)
        if i in (0,1,2):
            band(f,w,97.382)
        w.box(f,w.length/2,.368,113.731,w.length,.792,2.433,wall)
        w.box(f,w.length/2,.281,114.956,w.length+.143,.981,.119,pale)
        e.asset('Main ward ribbons '+str(i),f)

    doors,front,canopies,hard,posts=tuple(Form() for _ in range(5))
    def portal(idx,x,y,a,n=1):
        z=e.ground(x,y)+.019
        r=Matrix.Rotation(a,3,'Z')
        def part(u,d,h,b,w,H,k):
            doors.box(Vector((x,y,z))+r@Vector((d,u,h)),(w,b,H),k,r)
        b=1.088 if idx!=472 else 1.813
        part(0,0,1.309,b*n+.157,.197,2.689,metal)
        for j in range(n):
            u=(j-(n-1)/2)*b
            part(u,.144,1.128,b-.017,.133,2.227,zinc if idx!=472 else metal)
            part(u,.213,1.181,b-.113,.047,1.924,glass[(idx+j)%5])
            part(u,.261,1.067,b-.132,.054,.083,metal)
            part(u,.197,2.453,b-.128,.061,.259,glass[3])
            if idx==472:
                part(u,.269,1.092,.063,.079,2.129,metal)
                for s in (-1,1):
                    part(u+s*.482,.276,1.289,.327,.044,.063,white)
            else:
                part(u+.417,.295,1.116,.047,.071,.464,alu)
        part(0,.192,.034,b*n+.148,.349,.063,alu)
        e.stats['doors'][idx]=[x,y,round(z,3),n]
    portal(472,352.041,-590.901,0)
    portal(190,352.016,-573.952,0)
    portal(119,328.089,-619.097,-pi/2,2)
    portal(1043,297.439,-618.232,-pi/2)
    portal(1044,283.037,-618.179,-pi/2)
    portal(1045,271.873,-591.152,pi)
    portal(1046,271.859,-582.664,pi)
    for i,x in [(1053,274.721),(188,280.321),(1054,289.299),(1055,292.199),
                (1081,307.845),(1082,311.417),(1083,314.108),(189,322.242)]:
        portal(i,x,-539.114,pi/2)
    portal(1084,329.58,-522.965,pi)
    portal(1085,353.752,-522.479,pi/2)
    portal(1086,371.634,-535.031,0)
    portal(1087,372.789,-547.373,0)
    portal(1088,372.801,-555.056,0)
    portal(1089,355.087,-564.288,-pi/2)
    portal(1090,351.165,-606.401,0)
    portal(1091,363.962,-606.973,pi)
    portal(1092,366.798,-605.987,0)
    portal(1093,366.173,-609.679,0)
    portal(1094,344.961,-636.54,-pi/2)
    yellow=e.paint('Service yellow',(.728,.381,.016),.372,.218)
    for j in range(4):
        x=332.693+3.308*j
        for k in range(4):
            z=100.904+3.686*k
            doors.box((x,-519.874,z),(1.023,.298,1.599),dirt)
            doors.box((x,-519.693,z),(.853,.094,1.428),glass[(j+k)%5])
            e.stats['windows']+=1
    for x in (281.123,320.078):
        for j in range(14):
            doors.box((x,-539.088,91.263+j*.191),(3.846,.278,.179),zinc)
    for x in (289.298,292.196):
        doors.box((x,-538.859,91.059),(.988,.068,2.084),yellow)
    e.asset('Entrance recesses and service doors',doors)
    # Main court canopy rises to the wall in an array of dark glazed
    # lights, unlike the horizontal blue fabric awning to its north.
    front.box((352.856,-578.598,99.695),(.963,28.99,3.513),wall)
    front.box((352.841,-578.591,101.483),(1.062,28.993,.213),pale)
    for j in range(39):
        y=-592.613+j*.728
        front.box((353.348,y,101.25),(.037,.061,e.rng.uniform(.191,.557)),dirt)
    for y0,y1,n in [(-589.126,-575.003,11),(-572.814,-564.832,6)]:
        for j in range(n):
            y=y0+(j+.5)*(y1-y0)/n
            b=(y1-y0)/n
            front.box((352.672,y,96.719),(.244,b,2.623),metal)
            front.box((352.826,y,97.151),(.097,b-.067,1.683),glass[j%5])
            front.box((352.823,y,95.691),(.149,b-.048,1.223),blue)
    for j in range(8):
        y=-593.006+(j+.5)*.678
        a=Vector((353.235,y,100.235))
        b=Vector((355.484,y,98.076))
        r=Matrix.Rotation(atan2(a.z-b.z,b.x-a.x),3,'Y')
        canopies.box((a+b)/2,((a-b).length,.657,.086),glass[j%5],r)
        canopies.box((a+b)/2+Vector((0,-.339,.047)),((a-b).length,.092,.141),metal,r)
        canopies.stem(b,Vector((352.514,y,98.072)),.051,.051,metal,10)
    canopies.box((355.484,-590.288,98.068),(.232,5.627,.192),metal)
    canopies.box((354.068,-569.593,98.565),(2.013,9.436,.089),cyan,
                 Matrix.Rotation(.342,3,'Y'))
    canopies.box((355.021,-569.593,98.163),(.119,9.471,.257),cyan)
    front.box((353.398,-584.503,99.533),(.163,3.825,1.526),navy)
    for words,z,b in [('UBC Hospital',99.991,3.287),('Koerner Pavilion',99.547,3.515),
                      ('2211 Wesbrook Mall',99.091,3.384)]:
        e.text(words,353.514,-584.503,z,b,white,0)
    front.box((353.408,-590.475,100.991),(.15,1.834,.281),metal)
    e.text('2211',353.512,-590.475,100.998,.748,white,0)
    e.asset('Main glazing and signs',front)
    e.asset('Glazed vestibule and blue awning',canopies)
    for a,b,c,d,n,k in [(352.189,356.935,-596.531,-584.739,4,10),
                        (352.078,357.924,-574.031,-567.013,5,6),
                        (354.743,357.347,-619.281,-596.546,2,18),
                        (322.306,325.337,-632.937,-619.118,3,12),
                        (325.353,329.395,-621.312,-619.119,4,2)]:
        e.paving(hard,a,b,c,d,n,k,[broom,broom,cast,kerb])
    for j in range(15):
        x=357.211+j*1.526
        z=e.ground(x,-591.149)+.029
        hard.box((x,-591.149,z),(.603,2.687,.023),curb)
    e.asset('Drive crossing and approach joints',hard)
    for x,y in [(357.717,-588.872),(357.772,-593.691),(357.811,-595.697),(357.831,-598.148)]:
        z=e.ground(x,y)
        posts.stem((x,y,z-.078),(x,y,z+1.033),.109,.103,silver,14)
        posts.stem((x,y,z+.857),(x,y,z+.942),.111,.11,white,14)
        e.collider('Bollard',(x,y,z+.53),(.217,.217,1.066))
    for j in range(6):
        x=354.196
        y=-600.137-1.209*j
        z=e.ground(x,y)
        q=[(x-.332,y,z)]+[(x-.332*cos(k*pi/12),y,z+.521+.332*sin(k*pi/12)) for k in range(13)]
        q.append((x+.332,y,z))
        for a,b in zip(q,q[1:]):
            posts.stem(a,b,.027,.027,slate,9)
        e.collider('Bicycle stand',(x,y,z+.431),(.719,.073,.851))
    e.asset('Entry posts and bicycle stands',posts)
    greens=[e.paint('Shrub '+str(i),v,.711,.029) for i,v in enumerate([
        (.017,.039,.016),(.035,.078,.018),(.066,.091,.025),(.118,.113,.054)])]
    for x,y,b,d in [(355.128,-579.412,3.118,8.306),(369.256,-585.877,5.162,4.743),
                    (366.183,-566.595,11.271,3.194),(317.932,-619.787,9.726,1.194)]:
        bed=Form()
        for j in range(round(b*d*1.548)):
            u=x+e.rng.uniform(-b*.5,b*.5)
            v=y+e.rng.uniform(-d*.5,d*.5)
            z=e.ground(u,v)
            h=e.rng.uniform(.433,.914)
            bed.crown((u,v,z+h*.296),(.712,.714,h*.682),e.rng.choice(greens[:2]),e.rng,1)
            for k in range(8):
                t=e.rng.uniform(0,2*pi)
                r=e.rng.uniform(.172,.64)
                bed.crown((u+r*cos(t),v+r*sin(t),z+h*(.914-.845*r*r)),
                          (.191,.174,.158),e.rng.choice(greens),e.rng,0)
        e.asset('Planting '+str(round(y)),bed)
    return e.finish([('PavilionSouth',371.487,-590.917,(352.572,-588.687,101.331),17.741),
                     ('PavilionWest',304.283,-629.539,(317.042,-618.719,103.318),17.412)],
                    roof_m=119.936,soffit_m=99.255,highest_m=round(high,4))
