"""Wesbrook Building · articulated East Mall and inner court thresholds."""
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Wesbrook import DOORS,MAIN,ANNEX


def build(scene):
    s=Detail(scene,'Wesbrook approach','538 | East Mall · Wesbrook entrance stonework',
             'WesbrookDetailMall','VBL10266','UBCV WESB, UBC Archives 1.0020890, east ramp 7392')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    bronze=s.paint('Black bronze',(.087,.065,.043),.358,.439)
    # The nine narrow light recesses return into the portal overhang.
    L,P,B,R=s.edge(MAIN[3],MAIN[4])
    for i in range(9):
        u=4.509+i*1.042
        B(s.lantern,u,-.204,92.681,.142,.471,.011,s.sconce)
        s.stats['sconces']+=1
    for t in (92.824,95.621,99.171,102.754):
        # Sawn coping joints, flashing lip and underslung drip groove.
        B(s.trim,L*.5,1.092,t+.093,L-.142,.069,.046,s.zinc)
        B(s.trim,L*.5,.923,t-.118,L-.042,.027,.011,drip)
        for i in range(1,18):
            B(s.wall,i*L/18,1.101,t+.02,.014,.012,.149,cast)
    # Water staining and mineral variation at recessed granite joints.
    for u,v in ((0.,4.015),(13.267,L)):
        for i in range(11):
            c=s.rng.uniform(u+.067,v-.067)
            h=s.rng.uniform(.091,.847)
            B(s.wall,c,.114,92.558-h*.5,s.rng.uniform(.019,.049),.011,h,drip if i%4 else cast)
    s.channel(P,B,4.209,13.109,.57,90.036)
    # Threshold and operating plates are aligned to their own GIS door
    # direction. The southwest pair has timber lower rails, kept exposed.
    for row,(x,y,n,a) in DOORS.items():
        u,v=MAIN[a]
        p,q=MAIN[(a+1)%len(MAIN)]
        _,P,B,R=s.edge((x,y),(x+p-u,y+q-v))
        g=s.grade(x,y)+.034
        if row==367:g=s.grade(147.392,-398.265)+.446
        if row==384:g=90.036
        if row==548:g=89.954
        for k in range(n):
            c=(k+.5-n*.5)*1.006
            B(s.accents,c,.342,g+.094,.893,.019,.116,bronze if row==367 else s.zinc)
            for d in (-.407,.407):
                s.bolt(P,c+d,.351,g+.092,.009)
                s.bolt(P,c+d,.336,g+2.442,.009)
            if row==367:
                # Raised mouldings around the inset lower panels.
                for d in (-.341,.341):B(s.wall,c+d,.337,g+.398,.031,.028,.362,teak)
                for h in (.217,.58):B(s.wall,c,.337,g+h,.707,.028,.037,teak)
        B(s.trim,0,.364,g+.021,n*1.006+.101,.224,.031,s.al)
        if row==367:s.channel(P,B,-1.188,1.188,.872,g)
        if row in (367,548,314,369,370,368):
            u=n*.503+.246
            B(s.trim,u,.119,g+2.172,.186,.234,.497,bronze)
            s.lamp(P,B,u,.201,g+2.172)
        if row==548:
            B(s.trim,-.708,.151,g+.973,.184,.204,.292,s.carbon)
            s.accents.stem(P(-.708,.244,g+.973),P(-.708,.279,g+.973),.057,.057,s.enamel,16)
    # Basement lights under the 13-bay rhythm along East Mall and the
    # other broad return. Transom shadow and framed opening reveals.
    for a,b in ((6,7),(0,1)):
        L,P,B,R=s.edge(MAIN[a],MAIN[b])
        pitch=(L-7.248)/13
        for i in range(13):
            u=3.624+(i+.5)*pitch
            w=pitch-.721
            B(s.trim,u,.254,89.454,w-.029,.071,.036,s.enamel)
            B(s.trim,u,.257,90.458,w+.129,.127,.056,pearl)
            for d in (-1.,1.):
                B(s.trim,u+d*(w*.5+.051),.209,89.678,.044,.125,1.441,mortar)
        for i in range(14):
            u=3.624+i*pitch
            for z in (91.328,95.169,98.903):
                B(s.wall,u,.538,z,.343,.017,.012,band)
    # Timber bank along path 1711. Locate every recessed fixing directly
    # over one of the existing pair of cantilever brackets per seat.
    L,P,B,R=s.edge((188.712,-321.005),(170.941,-316.145))
    for i in range(9):
        c=(i+.5)*L/9
        g=s.grade(*P(c,.391,0).xy)
        for d in (-.623,.623):
            for j in range(6):
                v=.184+.078*j
                s.accents.stem(P(c+d,v,g+.456),P(c+d,v,g+.465),.009,.009,s.al,8)
            for j in range(3):s.bolt(P,c+d,.17,g+.513+.078*j,.008)
    # Exterior annex rainwater heads, elbow and clips beneath the pale
    # membrane lip. Leave the historic electrical and roof masses alone.
    for a,b in ((9,10),(10,11),(11,0)):
        L,P,B,R=s.edge(ANNEX[a],ANNEX[b])
        for c in (1.214,L-1.214):
            g=s.grade(*P(c,.182,0).xy)
            B(s.wall,c,.097,93.371,.24,.228,.394,mortar)
            s.trim.stem(P(c,.141,g+.314),P(c,.141,93.299),.061,.061,s.zinc,12)
            s.trim.stem(P(c,.141,g+.314),P(c,.271,g+.139),.061,.061,s.zinc,12)
            for i in range(3):
                h=g+.622+i*(92.606-g)*.5
                B(s.trim,c,.062,h,.177,.116,.047,s.carbon)
                s.accents.stem(P(c,.141,h-.021),P(c,.141,h+.021),.069,.069,s.enamel,12)
    s.view('WesbrookDetailEntry',144.693,-396.578,(149.932,-398.331,90.216),31)
    s.view('WesbrookDetailCourt',196.272,-357.011,(191.284,-352.041,91.109),25)
    return s.complete()
