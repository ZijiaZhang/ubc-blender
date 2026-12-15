"""Chemistry / Physics · secondary details. Additive, pending testing."""
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_ChemPhys import RING,ENTRY


def build(scene):
    s=Detail(scene,'Chemistry Physics approach','488 | University Boulevard · Chemistry Physics threshold',
             'PhysicsDetailMall','VBL10327','UBC CHPH, 482, 6851, Weixi Zeng entrance, UBC Studios 2022')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    chalk=s.paint('Door lettering',(.834,.861,.816),.561,.056)
    stain=s.paint('Mineral wash',(.182,.159,.121),.794,.017)
    steel=s.paint('Brushed frame',(.494,.501,.483),.359,.551)
    # Projected aluminium bands. Add dark rebates at the corners,
    # perimeter rivets and ring diffusers around the original downlights.
    for i in range(28,36):
        L,P,B,R=s.edge(RING[i],RING[i+1])
        for side in (.038,L-.038):
            for f in range(3):
                lift=.993 if i==30 and f==0 else 0.
                z=90.285+3.858*f+lift
                h=1.822-lift
                B(s.trim,side,.511,z+h*.5,.031,.044,h-.026,steel)
                for offset in (.116,h-.116):s.bolt(P,side,.533,z+offset,.008)
        if i%2==0:
            for x in (.18*L,.82*L):
                z=91.278 if i==30 else 90.285
                s.down(P,x,.19,z-.092,.072)
            for t in range(5):
                x=(t+.5)*L/5
                B(s.trim,x,.474,90.278+(.993 if i==30 else 0.),L/5-.031,.126,.046,drip)
    # Vestibule. Keep both opaque backing and existing glass.
    x,y=ENTRY
    _,P,B,R=s.edge((x,y),(x+1.,y))
    g=s.grade(x,y-.48)+.025
    for i in range(6):
        u=(i-2.5)*1.046
        if i in (2,3):
            s.pullplate(P,B,u,.216,g,1.019)
            B(s.trim,u,.229,g+2.378,.987,.054,.146,white)
            B(s.accents,u,.237,g+1.693,.082,.045,.094,s.blue)
            for h in (.383,1.163,2.172):s.bolt(P,u+(.417 if i==3 else -.417),.212,g+h,.012)
        else:
            B(s.trim,u,.129,g+.361,.941,.075,.038,steel)
            B(s.trim,u,.137,g+1.601,.942,.046,.023,pearl)
    for j,(body,w) in enumerate((('Chemistry',.636),('Physics',.492),('Building',.526))):
        s.lettering(s.accents,body,P(1.569,.159,g+1.992-j*.151),R,w,chalk)
    s.channel(P,B,-1.239,1.241,.527,g+.007)
    # Wheeled blue collection carts beside the west return in the
    # historical entrance view. Keep the centre of route 6851 open.
    for i in range(2):
        u=-2.812+.671*i
        h=s.grade(*P(u,1.983,0.).xy)
        B(s.wall,u,1.983,h+.571,.558,.638,.891,s.blue)
        B(s.trim,u,1.983,h+1.025,.597,.709,.077,s.blue)
        B(s.trim,u,2.043,h+1.069,.391,.104,.023,s.black)
        B(s.accents,u,2.306,h+.802,.296,.023,.149,pearl)
        for side in (-1.,1.):
            q=u+side*.226
            s.trim.stem(P(q-.034,1.762,h+.139),P(q+.034,1.762,h+.139),.127,.127,s.black,16)
        s.proxy('Roll cart',P(u,1.983,h+.511),(.572,.632,1.031),R)
    # Alternate narrow shadow and calcium streaks beneath the
    # coarse concrete band on both sides of the deep fins.
    for i in (2,6,10,14,18,22,26):
        L,P,B,R=s.edge(RING[i],RING[i+1])
        for u,sign in ((-.009,-1.),(L+.009,1.)):
            for row in range(4):
                z=90.451+4.174*row
                B(s.trim,u,-1.499,z-.032,.031,2.877,.036,drip)
                for j in range(9):
                    d=-s.rng.uniform(.137,2.76)
                    w=s.rng.uniform(.034,.112)
                    h=s.rng.uniform(.163,.694)
                    s.wall.add([P(u,d,z-.061),P(u,d+w,z-.061),P(u,d+w*.458,z-h)],
                               [(0,1,2) if sign>0 else (0,2,1)],s.rng.choice((band,stain,cast)))
    # Base plates at the mapped areaway rail, without adding a
    # second rail or changing the vertical profile of the planted bed.
    for j in range(25):
        x=19.267+(57.11-19.267)*j/24
        z=s.grade(x,-251.105)
        s.trim.stem((x,-251.105,z+.138),(x,-251.105,z+.177),.085,.085,steel,12)
        for a in (-.057,.057):
            s.accents.stem((x+a,-251.105,z+.177),(x+a,-251.105,z+.193),.013,.013,s.al,6)
    s.view('PhysicsDetailEntry',69.859,-246.181,(68.311,-240.603,g+1.686),26)
    s.view('PhysicsDetailCourt',86.872,-244.946,(75.139,-238.745,92.048),24)
    return s.complete()
