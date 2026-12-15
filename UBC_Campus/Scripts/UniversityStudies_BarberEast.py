"""Irving K. Barber, East Mall · overhang, joint returns and approach hardware.

The LibraryReturn and Real_Barber meshes stay in place. The ten glazed
bays and three portal centres use their existing Garden-frame dimensions.
"""
from UniversityStudies_Detail import Detail,SCANS


def build(scene):
    s=Detail(scene,'Barber east','604 | East Mall · Barber glass and doors',
             'BarberEastDetail','VBL10080','UBC IBLC door 435, UBC Studios 2022-06 CIHM0ogKEICAgICOh_e-Jw, DA Architects, UBC Library')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    shadow=s.paint('Perimeter seal',(.012,.019,.023),.383,.126)
    ink=s.paint('Printed blue edge',(.026,.058,.089),.249,.214)
    smoke=s.paint('Smoke anodizing',(.046,.063,.071),.322,.472)
    nickel=s.paint('Brushed caps',(.48,.509,.536),.292,.661)
    oak=s.paint('Oiled timber',(.368,.156,.064),.541,.024)
    s.stats.update(central_lites_retained=70,door_pairs_retained=3,benches=0,shoe_pairs=0)
    _,P,B,R=s.edge((99.194,-16.55),(99.194,-15.55))
    h=s.grade(99.434,-17.304)+.078
    s.stats['threshold_m']=h
    low,high,width=89.079,106.538,15.071
    pitch=width/10
    rise=(high-low)/7
    # The previous glass ends at d .2055. Inside the reveal a narrow
    # ink-coloured edge and the reflected sight line follow each gasket.
    # No second sheet, outdoor image card or dense speculative dot field.
    for j in range(10):
        c=(j-4.5)*pitch
        for i in range(7):
            z=low+(i+.5)*rise
            for t in (-1.,1.):
                B(s.accents,c+t*(pitch*.5-.049),.209,z,.018,.006,rise-.092,ink)
                B(s.accents,c,.209,z+t*(rise*.5-.046),pitch-.116,.006,.016,ink)
        # Concealed joints in the dark bottom and bright upper extrusions.
        B(s.trim,c,.405,88.972,pitch-.013,.063,.119,smoke)
        B(s.trim,c,.45,106.686,pitch-.017,.043,.156,nickel)
        B(s.trim,c,.477,106.609,pitch-.013,.022,.028,shadow)
    for j in range(1,10):
        u=(j-5)*pitch
        for i in range(7):
            z=low+(i+.5)*rise
            B(s.trim,u,.286,z,.032,.022,rise-.028,shadow)
            B(s.accents,u-.019,.294,z,.006,.009,rise-.072,ink)
        for i in range(1,7):
            z=low+i*rise
            B(s.trim,u,.291,z,.091,.021,.052,smoke)
    # Returns into the pale pier. A small surface break in the metal
    # aligns with the glass at each horizontal module. The flanks go
    # back to the old return walls at x 97.73.
    for side in (-1.,1.):
        u=side*(width*.5+.018)
        for j in range(7):
            z=low+(j+.5)*rise
            B(s.trim,u,.436,z,.201,.032,rise-.014,pearl)
            B(s.trim,u-side*.093,.458,z,.025,.027,rise-.013,nickel)
            B(s.wall,u+side*.114,-.572,z,.049,1.923,rise-.018,mortar)
            B(s.trim,u+side*.143,.167,z,.027,.276,rise-.016,s.zinc)
        B(s.trim,u,.432,88.986,.254,.092,.176,nickel)
    # The raw UBC entrance is recessed 1.238 m behind the survey
    # projection. Preserve the existing outer shell, using a stepped
    # transom and deep shade at the full-width head above the doors.
    underside=max(88.882,h+3.664)
    base=h+3.532
    if underside>base+.227:
        s.window(s.lights,B,0.,.246,14.891,base+.013,underside-.047,10,smoke)
    for i in range(10):
        c=(i-4.5)*pitch
        B(s.wall,c,.606,underside+.049,pitch-.011,.914,.104,shadow)
        B(s.trim,c,1.051,underside+.067,pitch-.008,.091,.171,smoke)
        B(s.trim,c,1.107,underside+.121,pitch-.013,.038,.036,nickel)
        if i in (1,3,6,8):
            s.down(P,c,.832,underside-.003,.064)
    for u in (-7.519,7.519):
        B(s.trim,u,.601,underside+.047,.083,.973,.153,nickel)
    B(s.trim,0.,.734,h+3.453,15.214,.044,.059,nickel)
    B(s.trim,0.,.689,h+3.403,15.172,.038,.022,shadow)
    # Fitted leaves on the existing frames. The original handles end at
    # d .512, and each transom frame ends at d .4395.
    for u in (-3.981,-.754,2.473):
        for side in (-1.,1.):
            c=u+side*.5595
            v=u+side*.136
            B(s.trim,c,.431,h+.108,.953,.017,.084,nickel)
            B(s.trim,c,.384,h+2.204,.988,.031,.029,smoke)
            B(s.trim,c,.387,h+2.337,1.013,.031,.023,shadow)
            B(s.trim,c+side*.496,.403,h+1.208,.021,.073,2.032,nickel)
            for a in (-.439,.439):s.bolt(P,c+a,.443,h+.109,.008)
            for z in (h+.876,h+1.287):
                s.accents.stem(P(v,.368,z),P(v,.408,z),.041,.041,s.al,14)
                s.accents.stem(P(v,.407,z),P(v,.436,z),.028,.023,nickel,12)
                s.accents.stem(P(v,.455,z),P(v,.522,z),.019,.019,s.zinc,12)
            # Bright pull caps, with narrow side rail and brush channel.
            # Recent UBC Studios view resolves full-height pulls beyond
            # the older short centre grips, with a continuous crossbar.
            s.trim.stem(P(v,.506,h+.488),P(v,.506,h+1.774),.023,.023,nickel,12)
            for z in (h+.531,h+1.732):
                s.accents.stem(P(v,.368,z),P(v,.508,z),.018,.018,nickel,10)
            B(s.trim,c,.409,h+.928,.989,.059,.058,s.al)
            B(s.trim,c,.427,h+.255,.969,.022,.042,nickel)
            if u< -2.:
                B(s.accents,c,.381,h+1.244,.162,.013,.207,white)
                for k in range(3):
                    B(s.accents,c,.39,h+1.193+.042*k,.119,.008,.012,smoke)
            B(s.trim,u+side*1.119,.447,h+1.436,.057,.027,2.743,nickel)
            B(s.trim,u+side*1.522,.343,h+1.377,.123,.031,2.738,smoke)
            for z in (h+.242,h+1.961):s.bolt(P,u+side*1.119,.461,z,.01)
        s.accents.stem(P(u+.064,.431,h+1.079),P(u+.064,.469,h+1.079),.038,.038,pearl,12)
        B(s.trim,u,.451,h+1.132,.017,.028,2.133,shadow)
        B(s.trim,u,.452,h+2.27,2.243,.031,.025,nickel)
        B(s.trim,u,.539,h+.023,2.359,.059,.035,smoke)
        for i in range(4):
            s.bolt(P,u-.993+i*.662,.571,h+.026,.007)
    for c in (-2.3675,.8595):
        B(s.trim,c,.363,h+1.374,.338,.044,2.739,shadow)
        B(s.accents,c,.398,h+1.616,.201,.021,.146,white)
        for j in range(2):
            B(s.accents,c,.413,h+1.604+.026*j,.131,.011,.011,smoke)
    # Small white wireless pictogram below the northern notice.
    from math import cos,sin
    c=.8595
    for r in (.056,.091,.127):
        for k in range(9):
            def arc(i):
                t=(i/9-.5)*1.682
                return P(c+r*sin(t),.397,h+1.275+r*cos(t))
            s.accents.stem(arc(k),arc(k+1),.006,.006,white,6)
    s.accents.stem(P(c,.389,h+1.275),P(c,.404,h+1.275),.014,.014,white,10)
    # Narrow grate at the outer edge of the existing aggregate pad.
    # The line stays beyond its four parallel traction bars.
    s.channel(P,B,-5.44,3.927,.944,h)
    # The adjacent four-light bays have light metal support shoes that
    # project beneath each mullion. Broad plates taper back into the
    # existing fixed bracket at z 88.204. Each carries two cap screws.
    for x,y0,y1,n in ((97.938,-31.3,-24.1,4),(97.817,-8.4,-1.4,4),
                      (97.457,6.8,13.,4),(97.497,16.,22.3,4),(97.447,25.,31.4,4)):
        L,Q,A,S=s.edge((x,y0),(x,y1))
        for i in range(n+1):
            c=i*L/n
            A(s.trim,c,.412,88.52,.156,.163,.111,nickel)
            for t in (-.047,.047):
                pts=[Q(c+t+side,d,z) for side in (-.009,.009)
                     for d,z in ((.209,87.895),(.588,88.478),(.209,88.478))]
                s.trim.add(pts,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],nickel)
            for z in (87.923,88.134):
                s.bolt(Q,c,.399,z,.014)
            s.stats['shoe_pairs']+=1
        for j in range(n):
            c=(j+.5)*L/n
            A(s.trim,c,.486,88.59,L/n-.014,.044,.108,nickel)
            A(s.trim,c,.378,88.433,L/n-.019,.146,.048,smoke)
            A(s.trim,c,.292,89.352,L/n-.062,.044,.063,s.al)
            A(s.trim,c,.254,88.104,.089,.046,.579,smoke)
        # Horizontal reveals throughout the base strips, inset between
        # support feet. The sides continue into the next pale recess.
        for j in range(6):
            A(s.trim,L*.5,.229,84.031+j*.632,L-.052,.012,.014,cast)
        for j in range(1,6):
            A(s.trim,L*j/6,.23,85.923,.013,.014,4.247,band)
    # The paired wall washes and slatted benches are visible from
    # across East Mall. Retain the four-light glazing above the seats.
    for x,y,w in ((97.938,-27.14,2.325),(97.817,-5.211,2.322),
                  (97.457,9.921,2.188),(97.497,19.191,2.198),(97.447,28.247,2.238)):
        _,Q,A,S=s.edge((x,y),(x,y+1.))
        g=s.grade(*Q(0.,.804,0.).xy)
        for side in (-1.,1.):
            c=side*w*.361
            A(s.trim,c,.727,g+.396,.087,.624,.074,smoke)
            s.trim.stem(Q(c,.539,g-.093),Q(c,.57,g+.432),.034,.034,smoke,9)
            s.trim.stem(Q(c,.973,g-.073),Q(c,.901,g+.392),.032,.034,smoke,9)
            s.trim.stem(Q(c,.56,g+.366),Q(c,.391,g+.953),.027,.027,smoke,8)
            for d in (.54,.973):
                s.accents.stem(Q(c,d,g-.026),Q(c,d,g+.033),.068,.068,s.zinc,10)
        for i in range(5):
            d=.566+i*.098
            A(s.wall,0.,d,g+.449,w,.088,.044,oak if i in (1,2,4) else cedar)
            for sign in (-1.,1.):
                c=sign*w*.361
                s.accents.stem(Q(c,d,g+.466),Q(c,d,g+.478),.009,.009,s.al,8)
        for i in range(4):
            d=.547-.028*i
            z=g+.586+i*.101
            A(s.wall,0.,d,z,w,.046,.091,oak if i!=1 else cedar)
            for sign in (-1.,1.):
                s.bolt(Q,sign*w*.361,d+.023,z,.007)
        for side in (-1.,1.):
            c=side*w*.521
            A(s.trim,c,.296,g+1.95,.114,.164,.357,smoke)
            A(s.lantern,c,.388,g+1.95,.073,.057,.29,s.sconce)
            s.stats['sconces']+=1
        s.proxy('East seating',Q(0.,.724,g+.46),(w,.597,.937),S)
        s.stats['benches']+=1
    s.view('BarberEastGlass',119.427,-4.633,(99.352,-16.31,94.678),23)
    s.view('BarberEastDoors',106.297,-18.669,(99.562,-17.245,h+2.061),24)
    return s.complete()
