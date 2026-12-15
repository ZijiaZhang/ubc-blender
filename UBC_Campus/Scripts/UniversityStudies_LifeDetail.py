"""Life Building · old SUB threshold fittings and cylindrical lenses."""
from math import cos,sin,pi
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Life import ENTRANCES


def build(scene):
    s=Detail(scene,'Life frontage','528 | University Boulevard · Life porticoes',
             'LifeDetailMall','VBL10248','UBCV LIFE, DP14023 existing survey, R Morton, UBC Studios')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    # Fitted caps to the pendant cylinders in the original study.
    ring=((282.648,-152.264),(282.698,-78.651),(186.992,-78.587),(186.942,-152.199))
    for j,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        L,P,B,R=s.edge(a,b)
        d=-(1.742,1.549,.791,1.812)[j]*.55
        n=round(L/1.524)
        for k in range(1,n,3):
            c=(k+.5)*L/n
            s.lantern.stem(P(c,d,91.267),P(c,d,91.277),.063,.063,s.sconce,12)
            s.stats['sconces']+=1
        B(s.trim,L*.5,.043,91.562,L-.083,.151,.031,s.carbon)
        for k in range(n):
            u=L*(k+.5)/n
            s.bolt(P,u,.102,91.711,.012)
    for x,y,w,d in ((219.876,-147.673,10.133,5.731),(221.017,-83.322,10.616,5.442),
                    (279.825,-123.727,2.645,6.481),(279.816,-95.221,2.643,6.658)):
        n=round(w/1.225)
        for k in range(n):
            u=x+w*((k+.5)/n-.5)
            s.lantern.stem((u,y,91.197),(u,y,91.206),.059,.059,s.sconce,12)
            s.stats['sconces']+=1
    # Morton's photograph has a beam between grooved concrete walls,
    # a small clerestory and thin exposed conduit. Position the recess
    # ahead of the existing address board at entry 123. Existing
    # downlights sit in front, toward the 11-loop rack at the right.
    L,P,B,R=s.edge((214.799,-147.337),(224.968,-147.337))
    g=s.grade(219.886,-144.813)+.038
    h=min(g+2.773,90.688)
    B(s.wall,L*.5,-.128,h+.212,L,.344,.423,cast)
    B(s.trim,L*.5,.051,h+.039,L,.048,.033,drip)
    n=12
    for j in range(n):
        B(s.glass,(j+.5)*L/n,-.104,(h+.42+91.483)*.5,L/n-.026,.057,91.483-h-.42,s.day[3])
        B(s.trim,(j+1)*L/n,-.082,(h+.42+91.483)*.5,.034,.083,91.483-h-.42,s.black)
    B(s.trim,L*.5,-.077,h+.443,L,.082,.042,s.black)
    for height in (h+.238,h+.289):
        s.accents.stem(P(0,.087,height),P(L,.087,height),.016,.016,s.zinc,10)
    for i in range(10):
        u=L*(i+.5)/10
        B(s.accents,u,.096,h+.262,.046,.042,.169,s.al)
        s.bolt(P,u,.118,h+.329,.008)
    for i in range(4):
        s.down(P,L*(i+.5)/4,-.133,h,.063)
    # Side strips under each deeply recessed entrance, leaving the
    # transom, original address plaque and visible pull edges free.
    for row,(x,y,n) in ENTRANCES.items():
        if row in (1439,1440,1441):continue
        a=(pi*.5 if row in (34,35,36,1435,1436) else
           -pi*.5 if row in (1442,1443,1444) else 0. if row in (123,232,271,1445,1446) else pi)
        _,P,B,R=s.edge((x,y),(x+cos(a),y+sin(a)))
        z=87.783 if row in (37,38,1437,1438) else s.grade(x,y)+.038
        if row in (1443,1444):z=87.739
        if row==1442:z=87.667
        for j in range(n):
            u=(j+.5-n*.5)*1.011
            B(s.trim,u,.352,z+.122,.854,.014,.149,s.carbon)
            B(s.trim,u,.352,z+1.022,.832,.021,.029,s.enamel)
            for t in (-.398,.398):
                s.bolt(P,u+t,.36,z+.17,.009)
                s.bolt(P,u+t,.349,z+2.509,.01)
        if row in (1442,1443,1444):
            s.channel(P,B,-1.581,1.581,.626,z)
        if row in (122,123,34,35,1442,1445,1446):
            for u in (-.866,.866):
                for h in (3.149,3.451):s.bolt(P,u,.47,z+h,.008)
            B(s.accents,n*.505+.18,.236,z+.96,.193,.198,.394,s.dark)
            s.accents.stem(P(n*.505+.18,.337,z+.96),P(n*.505+.18,.371,z+.96),.061,.061,s.al,16)
    # Aggregate cover around the two west landings with narrow runoff
    # trails below the paired rail returns. No added walk obstruction.
    for y,w,x0,x1,h in ((-102.143,5.417,185.071,187.679,87.667),
                         (-120.781,5.811,186.124,190.272,87.739)):
        for j in range(1,6):
            s.wall.box(((x0+x1)*.5,y-w*.5+j*w/6,h+.002),(x1-x0-.092,.009,.004),band)
        for j in (1,2):
            s.wall.box((x0+j*(x1-x0)/3,y,h+.003),(.01,w-.043,.005),cast)
    for x,y,d in ((187.029,-126.678,5.962),(187.011,-138.668,13.474)):
        n=round(d/1.15)
        for j in range(1,n):
            c=y-d*.5+d*j/n
            s.wall.box((x-.072,c,86.354),(.012,.014,2.617),drip)
            for k in range(4):
                h=s.rng.uniform(.117,.914)
                s.wall.box((x-.073,c+s.rng.uniform(-.117,.117),87.645-h*.5),
                           (.009,s.rng.uniform(.009,.025),h),coal if k==3 else drip)
    s.view('LifeDetailEntry',223.371,-152.993,(219.601,-146.268,89.917),24)
    s.view('LifeDetailCourt',177.291,-123.739,(189.644,-121.843,88.359),29)
    return s.complete()
