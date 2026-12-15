"""UBC LIFE · Retained upper envelope and western concrete recesses.

These appearance layers follow the original LifeMall shell. Leave LifePlazaMall
and its field frontage, LifeDetailMall threshold hardware, RCN and the NEST
passage clear. No opening, platform or grade is moved by this study.
"""
from math import ceil
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, Form, scan_table


MODULE='LifeDetail'
VIEWS=('LifeStreet','LifeDetailSide')
SCANS=scan_table('Life upper')
CORNERS=((282.648,-152.264),(282.698,-78.651),(186.992,-78.587),(186.942,-152.199))
# Along-facade positions in the original clerestory control, in metres.
GROUPS=(((0.,6.98),(21.338,24.588),(37.122,40.981),(60.304,64.443),(69.335,None)),
        ((0.,7.44),(31.911,39.117),(66.941,72.201),(87.441,None)),
        ((0.,11.853),(22.413,24.445),(47.681,51.261),(58.605,None)))


def material_edges(s):
    s.patina=[s.basic('Washed copper '+str(i),rgb,.513,.523) for i,rgb in enumerate((
        (.079,.097,.081),(.129,.112,.093),(.133,.149,.123),(.083,.071,.051)))]
    s.carbon=s.basic('Perimeter rubber',(.008,.011,.012),.735)
    s.teal=s.basic('Dark green folds',(.033,.081,.076),.531,.482)
    s.joint=s.basic('Graphite joint',(.027,.027,.023),.805)
    s.bracket=s.basic('Aged bracket',(.113,.101,.084),.512,.442)
    s.fleck=[s.basic('Weathered fines '+str(i),(.193*t,.181*t,.162*t),.881)
             for i,t in enumerate((.379,.627,.771,1.159,1.371))]


def panel(s,w,z0,z1,lower=False):
    # The pre-existing panels have a .6096 m nominal pitch, an 84 mm
    # projecting rib and a recessed, slightly lighter flat between ribs.
    line=s.lines
    n=max(1,round(w.length/.6096))
    pitch=w.length/n
    r=s.rng
    for j in range(n):
        u=(j+.079)*pitch
        for sign in (-1,1):
            # Fine chamfer and deep shadow at the root of each projecting fin.
            w.box(line,.173,u+.037*sign,(z0+z1)/2,.012,.008,z1-z0-.063,s.stone)
            w.box(line,.072,u+.046*sign,(z0+z1)/2,.014,.011,z1-z0-.083,s.stain)
        if lower:
            z=z1-1.311
            w.box(line,.176,u,z,.014,.083,.029,s.stain)
            w.box(line,.171,u,z+.026,.019,.084,.009,s.stone)
        w.box(line,.115,u,z1-.073,.127,.096,.014,s.stain)
        count=10 if lower else 4
        for _ in range(count):
            x=u+r.uniform(.061,pitch-.077)
            h=r.uniform(z0+.193,z1-.179)
            d=.0693
            width=r.uniform(.002,.008)
            t=r.uniform(.004,.016)
            pts=[w.p(d,x+a*width,h+b*t) for a,b in ((-1.,-.1),(-.1,-.8),(.92,0.),(.34,.81))]
            line.add(pts,[(0,1,2,3)],r.choice(s.fleck))
        if j%3!=2:
            for shift in (.129,.211):
                x=u+shift+r.uniform(-.028,.028)
                h=z1-.082
                v=h-r.uniform(.164,.916)
                line.add([w.p(.069,x,h),w.p(.069,x-.009,v),w.p(.069,x+.018,h)],
                         [(0,1,2)],r.choice(s.fleck[1:4]))
        s.stats['dressed_ribs']+=1


def glass(s,w,left,right,projecting):
    width=right-left
    count=round(width/1.241)
    pitch=width/count
    low,head=91.972,95.033
    for i in range(count+1):
        u=left+pitch*i
        w.box(s.trim,.144,u,93.481,.018,.032,2.946,s.dark)
        for sign in (-1,1):
            if i==0 and sign<0 or i==count and sign>0:
                continue
            w.box(s.trim,.101,u+sign*.029,93.473,.019,.012,2.905,s.carbon)
        if i==count:
            continue
        for t in (low+.056,94.222,94.304,head-.046):
            w.box(s.trim,.105,u+pitch*.5,t,.023,pitch-.044,.015,s.joint)
        w.box(s.trim,.153,u+pitch*.5,91.944,.196,pitch-.009,.036,s.rail)
        w.box(s.trim,.248,u+pitch*.5,91.924,.018,pitch-.006,.043,s.bracket)
    if projecting:
        for j in range(round(width/2.444)):
            c=left+.327+j*2.444
            for sign in (-1,1):
                w.box(s.trim,.511,c+sign*.081,93.42,.048,.014,2.931,s.stain)
            w.box(s.trim,.323,c,92.003,.417,.145,.084,s.stone)
            w.box(s.trim,.321,c,94.901,.413,.156,.067,s.stain)
    s.stats['clerestory_bays']+=count


def upper(s):
    for i in range(3):
        w=Run(CORNERS[i],CORNERS[i+1])
        last=.0
        for a,b in GROUPS[i]:
            if a>last:
                glass(s,w,last,a,i!=1)
            last=w.length if b is None else b
            panel(s,w.interval(a,last),91.954,95.021)
        n=round(w.length/.6096)
        for j in range(n):
            u=w.length*j/n
            if j%4==0:
                w.box(s.trim,.181,u,95.535,.018,.016,.923,s.patina[2])
            else:
                w.box(s.trim,.127,u,95.536,.009,.009,.926,s.patina[3])
            m=u+.5*w.length/n
            if j%5!=2:
                for _ in range(2):
                    x=m+s.rng.uniform(-.269,.268)
                    v=s.rng.uniform(.043,.472)
                    s.lines.add([w.p(.129,x-.006,96.014),w.p(.129,x,96.014-v),
                                 w.p(.129,x+.004,96.014)],[(0,1,2)],s.rng.choice(s.patina))
        # Thin folded edge returns around the existing cap. Keep the original
        # control corners and copper panel faces above this pale underside.
        count=round(w.length/1.524)
        reach=(.624,.324,.638)[i]
        for j in range(count):
            pitch=w.length/count
            u=(j+.5)*pitch
            w.box(s.trim,(reach+.083)/2,u,95.011,reach-.083,pitch-.011,.036,s.stone)
            w.box(s.trim,reach,u,95.029,.044,pitch-.007,.092,s.patina[1 if j%3 else 3])
            w.box(s.trim,reach+.027,u,94.996,.027,pitch-.009,.017,s.patina[2])
        for h,d,dep,size,k in ((91.924,.104,.081,.019,s.stain),
                               (91.589,.122,.089,.023,s.bracket)):
            w.box(s.trim,d,w.length/2,h,dep,w.length-.081,size,k)


def lintels(s):
    # The west entrance and two smaller east pockets retain the original
    # transoms, address boards, lamps, striped leaves and ground levels.
    for a,b in (((190.305,-117.633),(190.314,-130.193)),
                ((278.548,-127.018),(278.548,-120.433)),
                ((278.545,-98.609),(278.545,-91.829)),
                ((226.336,-86.053),(215.679,-86.053))):
        w=Run(a,b)
        n=max(4,round(w.length/1.414))
        for i in range(n):
            u=w.length*(i+.5)/n
            w.box(s.trim,.498,u,90.722,.044,w.length/n-.011,.046,s.joint)
            w.box(s.trim,.469,u,90.707,.126,w.length/n-.007,.016,s.rail)
            w.box(s.trim,.495,u,91.436,.022,w.length/n-.012,.039,s.stain)
            for k in (-1,1):
                x=u+k*.299
                s.trim.stem(w.p(.491,x,91.265),w.p(.504,x,91.265),.019,.017,s.stain,9)
                s.trim.stem(w.p(.501,x,91.265),w.p(.507,x,91.265),.011,.009,s.rail,9)
        for t in (.068,w.length-.068):
            w.box(s.trim,.314,t,89.142,.392,.052,3.163,s.dark)
            w.box(s.trim,.506,t,89.147,.026,.069,3.145,s.rail)


def west(s):
    w=Run((187.782,-117.633),(187.782,-130.193))
    # A deep lintel spans the western recess in the existing-site photograph.
    # Keep daylight between the reveal and all hardware on the back wall.
    w.box(s.shell,-.279,w.length/2,91.09,.691,w.length+.084,.799,s.stone)
    w.box(s.trim,.078,w.length/2,90.707,.084,w.length+.079,.061,s.stain)
    w.box(s.trim,.044,w.length/2,91.479,.123,w.length+.086,.022,s.teal)
    n=round(w.length/1.524)
    for i in range(n):
        u=w.length*(i+.5)/n
        w.box(s.trim,-.308,u,90.674,.682,w.length/n-.016,.035,s.tread)
        w.box(s.trim,-1.317,u,91.506,1.294,w.length/n-.013,.045,s.teal)
        w.box(s.trim,-1.964,u,91.501,.043,w.length/n-.018,.054,s.patina[0])
        for side in (-1,1):
            x=u+side*.433
            s.trim.stem(w.p(.069,x,91.337),w.p(.079,x,91.337),.018,.017,s.stain,8)
        if i:
            w.box(s.trim,.067,u-w.length/(2*n),91.083,.008,.011,.728,s.stain)
    # Façade grooves and corner fluting along the west and northwest.
    for a,b in (((187.782,-80.208),(187.782,-117.633)),
                ((187.782,-130.193),(187.782,-150.339)),
                ((187.782,-117.633),(190.305,-117.633)),
                ((190.314,-130.193),(187.782,-130.193))):
        panel(s,Run(a,b),85.009 if a[0]==b[0] else 87.379,91.546,True)
    panel(s,Run((215.679,-80.208),(187.782,-80.208)),87.379,91.546,True)
    # Clip bands, lateral lines and the folded metal seam below the
    # overhang on the long Bosque elevation.
    w=Run(CORNERS[2],CORNERS[3])
    n=round(w.length/1.524)
    for d in (-.776,-.097):
        w.box(s.trim,d,w.length*.5,91.509,.036,w.length,.027,s.teal)
    for j in range(n):
        c=w.length*j/n
        w.box(s.trim,-.449,c,91.508,.684,.019,.023,s.patina[0])
        if j%3==1:
            p=w.p(-.791*.55,c+w.length/(2*n),91.493)
            s.trim.stem(p,w.p(-.791*.55,c+w.length/(2*n),91.521),.119,.119,s.dark,14)
    # Project the two dark vertical reveals at the upper west door. Reuse
    # the same three leaves and keep the transom and 6138 address exposed.
    door=Run((187.782,-98.871),(187.782,-102.871))
    for sign in (-1,1):
        u=2+sign*1.639
        door.box(s.trim,.274,u,89.528,.413,.095,3.691,s.dark)
        door.box(s.trim,.482,u,89.532,.022,.087,3.693,s.bracket)
        door.box(s.trim,.187,u+sign*.124,89.53,.329,.165,3.694,s.stone)
    door.box(s.trim,.259,2.,91.356,.461,3.614,.166,s.stain)
    door.box(s.trim,.313,2.,91.261,.419,3.343,.039,s.teal)
    # Sleeves attach to the existing handrail tubes on either landing.
    for x0,x1,y,z,offsets in ((181.535,183.182,-102.143,86.649,(-2.536,2.536)),
                               (182.408,183.834,-120.781,86.702,(-2.736,.862,2.736))):
        for d in offsets:
            for x in (x0,x1):
                for a,b,r,k in ((.045,.061,.047,s.rail),(.061,.082,.035,s.al)):
                    s.trim.stem((x,y+d,z+a),(x,y+d,z+b),r,r,k,12)
                for dx in (-.044,.044):
                    s.trim.stem((x+dx,y+d,z+.051),(x+dx,y+d,z+.066),.009,.009,s.rail,6)


def build(scene):
    s=Addition(scene,'Life upper','VBL10248',615,'LIFE · Bosque and clerestory trim',MODULE,
               'UBCV LifeMall ring. Existing conditions DP14023 and UBC Studios western views 2019 and 2022.',
               (228.632,-112.639,90.619))
    s.stats.update(dressed_ribs=0,clerestory_bays=0)
    s.lines=Form()
    material_edges(s)
    upper(s)
    lintels(s)
    west(s)
    s.put(s.lines,'Precast weathering and shadow edges')
    s.eye('LifeStreet',176.434,-111.195,(187.734,-120.154,90.967),23.113)
    s.eye('LifeDetailSide',182.251,-102.847,(187.734,-97.613,91.786),19.921,z=86.649)
    return s.finish()

