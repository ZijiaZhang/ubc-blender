"""Field-level details and press wall of the existing open STAD grandstand."""
from math import ceil
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, Form, scan_table
from RecreationStudies_Lamps import Lamps
from RecreationStudies_Stadium import xy, RISE, GOING, DECK, BAY


MODULE='StadiumArrivalMall'
VIEWS=('StadiumEntry','StadiumPress')
SCANS=scan_table('Stadium arrival')


def north_bank(s):
    # Portable bench and six-foot picnic tables on the grass at the north end.
    planks=Form()
    wood=[s.basic('Birch '+str(i),(.429*t,.261*t,.112*t),.767)
          for i,t in enumerate((.753,.846,.971,1.058,1.146))]
    for x,y in ((-111.871,-1508.464),(-111.892,-1510.731),(-111.921,-1513.46),
                (-111.978,-1515.743),(-111.041,-1494.849),(-111.087,-1492.084),
                (-111.258,-1489.211)):
        g=s.ground(x,y)+.021
        for i in range(5):
            planks.box((x,y+(i-2)*.153,g+.747),(1.896,.142,.048),s.rng.choice(wood))
        for sign in (-1,1):
            for offset in (-.069,.069):
                planks.box((x,y+sign*.712+offset,g+.437),(1.913,.127,.052),s.rng.choice(wood))
            for edge in (-.673,.673):
                s.beam((x+edge,y+.661*sign,g-.048),(x+edge,y+.239*sign,g+.718),
                       .099,.087,s.rng.choice(wood),planks)
                s.beam((x+edge,y+.131*sign,g+.431),(x+edge,y+.673*sign,g+.427),
                       .075,.073,s.rail,planks)
                planks.stem((x+edge-.067,y+sign*.426,g+.371),
                            (x+edge+.067,y+sign*.426,g+.371),.022,.022,s.rail,8)
        for edge in (-.672,.672):
            for d,h,z in ((1.622,.084,.363),(.697,.112,.667)):
                planks.box((x+edge,y,g+z),(.077,d,h),s.rng.choice(wood))
            s.beam((x+edge,y,g+.393),(x,y,g+.707),.061,.079,s.rail,planks)
        s.solid('North lawn table',(x,y,g+.331),(1.918,1.692,.898))
    x,y=-106.052,-1516.541
    z=s.ground(x,y)
    for i in range(5):
        u=x-1.147+.574*i
        h=z+.419+i*.247
        for sign in (-1,1):
            planks.box((u+.067*sign,y,h),(.128,4.704,.058),s.pearl)
        if i:
            planks.box((u-.292,y,h-.398),(.263,4.699,.036),s.al)
        for j in (-1.966,-.647,.647,1.966):
            planks.box((u,y+j,(z+h)*.5-.03),(.067,.059,h-z+.044),s.rail)
    for j in (-1.966,-.647,.647,1.966):
        s.beam((x-1.289,y+j,z+.316),(x+1.287,y+j,z+1.421),.082,.072,s.rail,planks)
        planks.box((x,y+j,z+.026),(2.864,.127,.085),s.rail)
    s.solid('Portable bleacher',(x,y,z+.634),(2.848,4.731,1.472))
    s.put(planks,'North lawn picnic furniture')
    s.stats.update(tables=7,portable_rows=5)


def walkway(s):
    # UBC pedestrian paving 358. Preserve the darker 4169 tongue in v026
    # between the inner edge of the path and the football stripes.
    widths=((-1584.127,-109.023,-101.316),(-1582.682,-109.407,-100.91),
            (-1578.655,-109.419,-99.414),(-1577.105,-106.473,-98.896),
            (-1574.76,-103.149,-98.157),(-1573.073,-102.056,-97.682),
            (-1570.28,-101.312,-97.039),(-1564.611,-100.231,-95.804),
            (-1558.884,-99.7,-94.916),(-1551.1,-99.213,-94.46),
            (-1544.9,-99.027,-94.136),(-1537.66,-99.206,-94.397),
            (-1531.635,-99.747,-95.123),(-1527.24,-100.114,-95.786),
            (-1524.655,-100.304,-96.441),(-1517.442,-101.579,-98.168),
            (-1513.36,-102.487,-99.247),(-1507.578,-103.863,-101.132))
    for (y,a,b),(v,c,d) in zip(widths,widths[1:]):
        n=ceil((v-y)/1.113)
        for j in range(n+1):
            u=j/n
            row=[]
            for i in range(6):
                t=i/5
                x=(a+(c-a)*u)*(1-t)+(b+(d-b)*u)*t
                p=y+(v-y)*u
                row.append((x,p,s.ground(x,p)+.029))
            if j:
                for i in range(5):
                    s.site.add((prev[i],prev[i+1],row[i+1],row[i]),[(0,1,2),(2,3,0)],s.stain)
                s.beam(prev[0],row[0],.047,.027,s.stone)
            prev=row
    # The front wall already carries the blue finish. Add edge strips and
    # the seams between the lower blue panels beside the field.
    for i in range(24):
        if i in (8,9,14,15):
            continue
        a=(i-12)*5.5*BAY/12
        b=(i-11)*5.5*BAY/12
        w=Run(xy(.188,b),xy(.188,a))
        for j in range(2):
            w.box(s.trim,.019,j*w.length/2,79.163,.059,.037,2.816,s.dark)
        w.box(s.trim,.064,w.length/2,80.415,.113,w.length,.069,s.al)


def score(s):
    # Blank, unlit readouts remain part of the static model.
    w=Run((-163.417,-1464.871),(-151.417,-1464.871))
    z=max(s.ground(*w.p(0,u,0).xy) for u in (1.,6.,11.))
    for u,v,title in ((1.177,1.133,'T.O.L.'),(10.823,1.133,'T.O.L.'),
                      (2.729,1.233,'DOWN'),(4.927,1.247,'TO GO'),(7.319,1.596,'BALL ON'),
                      (9.43,.846,'QTR')):
        s.sign(w,u,z+(3.533 if title=='T.O.L.' else 4.227),.325,v,title,s.white)
    for u in (1.148,2.722,4.641,5.198,7.038,7.616,9.421,10.842):
        h=z+(4.092 if u<1.5 or u>10.4 else 3.613)
        w.box(s.trim,.324,u,h,.029,.479,.739,s.dark)
        for j in range(6):
            w.box(s.trim,.343,u,h-.277+j*.108,.013,.386,.019,s.black)
    for u in (1.213,1.849,4.808,5.467,6.533,7.192,10.151,10.787):
        w.box(s.trim,.315,u,z+5.185,.036,.596,.787,s.black)
    for j in range(22):
        w.box(s.trim,.302,6.,z+5.596+.088*j,.017,6.889,.027,s.dark)


def press(s,lights):
    # Existing full-width glazing and internal returns remain untouched.
    w=Run(xy(14.52,.069),xy(14.52,-.069))
    middle=w.length/2
    for h in (88.468,89.931):
        w.box(s.trim,.214,middle,h,.144,w.length,.093,s.dark)
    for side in (-1,1):
        w.box(s.trim,.202,middle+side*(middle-.098),89.217,.139,.083,1.401,s.dark)
    for h in (86.576,87.585):
        w.box(s.trim,.284,middle,h,.139,9.117,.081,s.blue)
    for j in range(7):
        w.box(s.trim,.291,middle+(j-3)*1.506,87.062,.153,.094,1.084,s.blue)
    for i in (-1,1):
        w.box(s.trim,.267,middle+i*.755,87.038,.043,1.374,.876,s.blue)
        lights.box(w,.367,middle+i*5.169,87.538,.416)
    # Timber roof underside fittings on either side of the centre.
    for sign in (-1,1):
        for j in range(2,6):
            a=sign*(j-.5)*BAY
            w=Run(xy(19.614,a+.014),xy(19.614,a-.014))
            w.box(s.trim,.115,w.length/2,88.97,.132,w.length,.103,s.blue)


def identification(s):
    w=Run(xy(33.32,-.0222),xy(33.32,.0158))
    h=s.ground(-60.622,-1545.710)
    u=w.length/2+1.327
    patina=s.basic('Bronze plaque',(.216,.177,.119),.477,.463)
    brass=s.basic('Polished letters',(.531,.355,.16),.366,.583)
    w.box(s.trim,.37,u,h+1.472,.024,.433,.46,brass)
    w.box(s.trim,.384,u,h+1.472,.018,.414,.436,patina)
    for t in (-1,1):
        for q in (-1,1):
            s.trim.stem(w.p(.386,u+t*.183,h+1.472+q*.187),w.p(.404,u+t*.183,h+1.472+q*.187),
                        .009,.008,brass,8)
    for y,width,body in ((.161,.268,'THUNDERBIRD'),(.112,.167,'STADIUM'),(.016,.158,'OCTOBER 7, 1967')):
        s.sign(w,u,h+1.472+y,.396,width,body,brass)
    for i in range(8):
        w.box(s.trim,.396,u,h+1.439-i*.016,.005,.197+(.026*(i%3)),.004,brass)


def flights(s):
    # Two flights descend from each of the central landings. The v026
    # concrete portal cheeks are between the treads and the stand face.
    for a in (-.092,.092):
        w=Run(xy(.152,a+.063),xy(.152,a-.063))
        mid=w.length/2
        w.box(s.site,1.231,mid,DECK-.146,2.294,1.844,.292,s.stone)
        w.box(s.trim,1.174,mid,DECK-.029,2.394,1.868,.059,s.tread)
        s.solid('Lower landing',w.p(1.216,mid,DECK-.156),(2.326,1.843,.312),w.r)
        s.guard(w.p(2.326,mid-.932,DECK),w.p(2.326,mid+.932,DECK),.969)
        for sign in (-1,1):
            toe=mid+sign*6.025
            head=mid+sign*.919
            x,y=w.p(1.667,toe,0).xy
            low=s.ground(x,y)+.051
            rises=max(2,round((DECK-low)/.173))
            if DECK-low<.291:
                continue
            s.strip(w.p(1.667,toe,low),w.p(1.667,head,DECK),1.323,rises,depth=.213)
            for d in (1.054,2.312):
                s.beam(w.p(d,toe,low-.064),w.p(d,head,DECK-.136),.111,.249,s.stone)
                s.guard(w.p(d,toe,low+.095),w.p(d,head,DECK),.968,False)
            s.beam(w.p(2.351,toe,low+.112),w.p(2.351,head,DECK+.039),.091,.199,s.tread)
            s.stats['lower_flights']+=1


def seating(s):
    # The apparent horizontal gold band in oblique views is the UBC parapet.
    # Blue moulded chair faces and the old blue-grey bench rows remain.
    gold=s.basic('Field yellow',(.758,.512,.087),.457,.117)
    chair=s.basic('Seat rim',(.017,.131,.438),.411,.086)
    cap=Form()
    limit=1.5*BAY-.0061
    start=-limit*.6
    for j in range(16):
        z=DECK+(j+1)*RISE
        d=1.651+(j+.547)*GOING
        for i in range(3):
            a=start+i*limit*.4
            b=a+limit*.4
            w=Run(xy(d,a),xy(d,b))
            for k in range(7):
                u=w.length*(k+.5)/7
                half=w.length/14-.022
                # A rolled top edge follows the seat centres set in v026.
                for side in (-1,1):
                    s.beam(w.p(.156,u+side*half,z+.785),
                           w.p(.173,u+side*(half-.037),z+.829),.048,.046,chair,cap)
                w.box(cap,.173,u,z+.829,.054,2*half-.073,.057,chair)
                w.box(cap,-.154,u,z+.346,.047,2*half,.048,chair)
    # Numbered end plaques on the projecting ends of the side rows.
    for side in (-1,1):
        for j in range(22):
            d=1.651+(j+.547)*GOING
            z=DECK+(j+1)*RISE
            a=side*(1.5*BAY+.0061)
            w=Run(xy(d-.16*side,a),xy(d+.16*side,a))
            w.box(cap,.009,w.length/2,z+.193,.046,.176,.119,s.blue)
            s.sign(w,w.length/2,z+.195,.036,.097 if j>8 else .053,str(j+1))
    w=Run(xy(1.651+13.086*GOING,.064),xy(1.651+13.086*GOING,-.064))
    z=DECK+14*RISE
    w.box(cap,.021,w.length/2,z+.546,.127,w.length,1.146,gold)
    w.box(cap,.059,w.length/2,z+1.126,.188,w.length+.08,.074,s.pearl)
    for j in range(13):
        u=.074+(w.length-.148)*j/12
        w.box(cap,.089,u,z+.832,.016,.021,.484,s.dark)
    s.sign(w,w.length/2,z+.401,.106,2.637,'U B C',s.blue)
    s.put(cap,'Chair rims and yellow parapet')
    s.stats.update(chair_rims=336,row_plates=44)


def build(scene):
    s=Addition(scene,'Stadium arrival','VBL10214',580,'Thunderbird · Lower flights and press wall',
               MODULE,'UBC 358 and 3646, UBC Sport Facilities stadium views, AFTN and overhead views',
               (-98.545,-1543.997,81.443))
    s.stats.update(lower_flights=0)
    lamp=Lamps(s)
    north_bank(s)
    walkway(s)
    flights(s)
    press(s,lamp)
    seating(s)
    score(s)
    identification(s)
    s.eye('StadiumEntry',-99.005,-1542.543,(-94.561,-1535.762,80.147),23.468)
    s.eye('StadiumPress',-108.278,-1529.819,(-80.377,-1544.832,86.968),32.748)
    return s.finish()

