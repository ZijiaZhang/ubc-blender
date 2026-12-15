"""Additive west vestibule, steel and glazed canopy at Simon Lee House."""
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_MarineOne import MAR1


MODULE='MarineEntryMall'
VIEWS=('MarineEntry','MarineArrival')
SCANS=scan_table('Marine porch')


def west(s):
    w=Run(MAR1[8],MAR1[9])
    door=w.o.y+443.547
    z=s.ground(*w.p(.468,door,0).xy)+.023
    cap=Form()
    black=s.basic('Welded frame',(.021,.027,.033),.334,.527)
    copper=s.basic('Satin bronze',(.173,.113,.063),.472,.615)
    stone=s.basic('Golden spandrel',(.368,.182,.081),.749)
    tint=[s.basic('Sky panel '+str(i),col,.199,.51) for i,col in enumerate(
        ((.126,.181,.207),(.165,.223,.24),(.179,.211,.226),(.141,.194,.211)))]
    # Retain the earlier lintel and its two posts. Widen the protected
    # opening with forward cheek frames at either side of the door leaf.
    for sign in (-1,1):
        u=door+1.357*sign
        w.box(s.trim,.477,u,z+1.258,.865,.939,2.604,s.dark)
        s.window(w,u-.423,u+.423,z+.227,z+2.511,1,(z+1.991,),.922,black,False)
        a=w.p(.061,u-sign*.469,0.)
        b=w.p(.889,u-sign*.469,0.)
        flank=Run(tuple(a.xy),tuple(b.xy)) if sign>0 else Run(tuple(b.xy),tuple(a.xy))
        s.window(flank,.049,.771,z+.201,z+2.546,1,(z+2.011,),.047,s.rail,False)
        w.box(s.trim,.943,u,z+.125,.165,.956,.209,s.stone)
        s.solid('Vestibule cheek',w.p(.508,u,z+1.178),(.997,.961,2.732),w.r)
        v=door+sign*1.927
        w.box(cap,1.411,v,z+1.243,.233,.228,2.947,s.stain)
        w.box(cap,1.411,v,z+.134,.304,.312,.369,s.stone)
        w.box(cap,1.411,v,z+2.531,.312,.313,.102,black)
        for d in (1.321,1.501):
            w.box(cap,d,v,z+1.271,.042,.243,2.17,copper)
        for h in (z+.307,z+2.411):
            s.line(w.p(1.51,v,h),w.p(1.581,v,h),.028,s.al)
    a,b=.399,w.length-.087
    D=3.491
    def h(d):
        return z+2.923-.026*d
    for i in range(8):
        u=a+(b-a)*i/7
        s.beam(w.p(.101,u,h(.101)-.099),w.p(D,u,h(D)-.099),.094,.154,black,cap)
        for d in (.249,1.688,3.303):
            w.box(cap,d,u,h(d)-.017,.124,.183,.034,s.al)
        if i in (0,2,4,7):
            s.line(w.p(.081,u,z+3.651),w.p(D-.445,u,h(D)),.016,s.rail)
            w.box(s.trim,.122,u,z+3.655,.161,.155,.198,s.al)
    for i in range(5):
        d=.061+(D-.061)*i/4
        w.box(cap,d,(a+b)/2,h(d),.061,b-a+.171,.089,s.rail)
    for i in range(7):
        u0,u1=(a+(b-a)*t/7 for t in (i,i+1))
        for j in range(4):
            d0,d1=(.061+(D-.061)*t/4 for t in (j,j+1))
            q=[w.p(d,u,h(d)+.012) for d,u in ((d0,u0),(d1,u0),(d1,u1),(d0,u1))]
            # Blue-green upper tint and a separate shaded lower reflection.
            cap.add(q,[(0,1,2,3)],s.rng.choice(tint))
            cap.add(q,[(3,2,1,0)],tint[0])
    w.box(cap,D-.026,(a+b)/2,h(D)-.043,.116,b-a+.211,.157,black)
    # The short west return opens onto survey walk 800. Leave its through
    # line and the v045 crossing free while paving the recessed threshold.
    for i in range(9):
        for j in range(5):
            d0=.153+.617*j
            u0=.158+.787*i
            pts=[]
            for d,u in ((d0,u0),(d0+.608,u0),(d0+.608,u0+.776),(d0,u0+.776)):
                q=w.p(d,u,0)
                q.z=s.ground(*q.xy)+.019
                pts.append(q)
            s.site.add(pts,[(0,1,2),(0,2,3)],s.rng.choice((s.tread,s.stone,s.stone)))
    for i in range(11):
        d=1.542+i*.079
        q=w.p(d,door,0)
        h0=s.ground(*q.xy)
        w.box(s.site,d,door,h0+.029,.067,1.646,.019,s.rail if i%2 else black)
    w.box(s.trim,.117,1.498,z+1.211,.076,2.025,2.451,stone)
    for t in (.693,1.498,2.303):
        w.box(s.trim,.158,t,z+1.181,.041,.018,2.366,s.stain)
    s.put(cap,'Steel ribs over vestibule')
    s.stats.update(vestibule_panels=28,forecourt_slabs=45)


def north(s):
    w=Run(MAR1[5],MAR1[6])
    u=w.o.x+424.598
    z=s.ground(*w.p(.468,u,0).xy)+.023
    for sign in (-1,1):
        v=u+sign*2.344
        w.box(s.trim,1.411,v,z+.123,.269,.267,.397,s.stain)
        w.box(s.trim,1.411,v,z+2.493,.204,.22,.194,s.rail)
        w.box(s.trim,.083,v,z+1.27,.197,.283,2.531,s.al)
    for j in range(9):
        w.box(s.trim,.833,u+(j-4)*.581,z+2.555,1.654,.048,.073,s.rail)
    for j in range(5):
        w.box(s.lights,1.632,u+(j-2)*.911,z+2.562,.079,.347,.029,s.white)


def arcade(s):
    # The camera-to-portal bearing measures about 2 degrees true north.
    # Existing lawn-side planting stops inside x=-439.22. The six pier
    # centres and the outer header are just beyond that edge.
    timber=[s.basic('Silvered timber '+str(i),(.219*t,.143*t,.087*t),.745)
            for i,t in enumerate((.734,.831,.954,1.,1.183))]
    brick=[s.basic('Arcade brick '+str(i),rgb,.861) for i,rgb in enumerate(
        ((.291,.129,.061),(.247,.109,.062),(.359,.169,.084),(.311,.156,.074)))]
    glow=s.basic('Warm lens',(.961,.705,.362),.309,.082)
    x=-439.794
    y0,y1=-445.816,-468.872
    h=s.ground(-438.757,-443.547)+2.778
    piers=Form()
    for i in range(6):
        y=y0-.518-(y0-y1-1.036)*i/5
        g=s.ground(x,y)
        piers.box((x,y,(g+h-.204)/2),(.431,.431,h-g+.127),s.stain)
        s.solid('Arcade pier',(x,y,(g+h-.204)/2),(.469,.469,h-g+.165))
        n=round((h-.373-g)/.081)
        for j in range(n):
            t=(h-.373-g)/n
            z=g+(j+.5)*t
            for sign in (-1,1):
                for q in (-1,1):
                    delta=.051 if j%2 else -.051
                    a,b=(.225+q*delta)/2,(.225-q*delta)/2
                    piers.box((x+sign*.217,y+q*a,z),(.032,2*b-.009,t-.008),s.rng.choice(brick))
                    piers.box((x+q*b,y+sign*.219,z),(2*a-.009,.027,t-.008),s.rng.choice(brick))
        piers.box((x,y,h-.317),(.516,.516,.123),s.stone)
        piers.box((x,y,h-.219),(.302,.313,.086),s.rail)
    piers.box((x,(y0+y1)/2,h-.121),(.174,y0-y1,.256),s.dark)
    piers.box((-436.669,(y0+y1)/2,h-.111),(.192,y0-y1,.229),timber[1])
    for j in range(39):
        y=y0-(y0-y1)*j/38
        length=5.791 if -459.037<y<-455.536 else 3.781
        piers.box((x-.429+length/2,y,h+.057),(length,.133,.231),s.rng.choice(timber))
        piers.box((x-.431,y,h+.057),(.017,.127,.218),timber[0])
        piers.box((x,y,h+.181),(.171,.095,.024),s.rail)
    # Additional glazed wood leaf toward the end of the west return.
    w=Run(MAR1[14],MAR1[15])
    u=7.146
    z=s.ground(*w.p(.235,u,0).xy)+.023
    s.door(w,tuple(w.p(0,u,0).xy),z,1,.263)
    for side in (-1,1):
        w.box(s.trim,.343,u+side*.576,z+1.175,.159,.164,2.376,timber[4])
    w.box(s.trim,.343,u,z+2.339,.172,1.323,.174,timber[4])
    for y in (-444.168,-442.944):
        s.lights.stem((-439.426,y,h-.173),(-439.426,y,h-.144),.121,.137,s.rail,16)
        s.lights.stem((-439.426,y,h-.183),(-439.426,y,h-.171),.104,.103,glow,16)
    for x,y in ((-443.37,-440.113),(-443.381,-446.976),(-443.387,-452.817),
                (-443.408,-458.681),(-443.431,-464.484),(-443.445,-470.307)):
        g=s.ground(x,y)
        for a,b,r,k in ((-.053,.101,.132,s.stain),(.083,.572,.101,s.rail),
                        (.574,.733,.099,glow),(.733,.775,.114,s.dark)):
            s.lights.stem((x,y,g+a),(x,y,g+b),r,r,k,14)
        s.solid('Lawn light',(x,y,g+.323),(.219,.219,.899))
    s.put(piers,'Pergola timbers and six fired brick piers')
    s.stats.update(arcade_piers=6,lawn_lights=6)


def build(scene):
    s=Addition(scene,'Marine porch','VBL10319',475,'Marine · Simon Lee arrival',MODULE,
               'MAR1 and UBC hardscape 800. 2015 court panorama and UBC Properties Trust',
               (-432.956,-438.429,81.874))
    west(s)
    north(s)
    arcade(s)
    s.eye('MarineEntry',-447.148,-444.105,(-438.014,-442.509,82.414),25.257)
    s.eye('MarineArrival',-442.157,-433.989,(-437.961,-443.504,83.314),25.061)
    return s.finish()

