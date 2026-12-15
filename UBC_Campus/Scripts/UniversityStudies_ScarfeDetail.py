"""Education Road and the Scarfe foyer. Additive exterior, pending testing."""
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_ScarfeGIS import RING


def build(scene):
    s=Detail(scene,'Scarfe approach','478 | Education Road · west canopy and foyer',
             'ScarfeDetailMall','VBL10095','UBC SCRF, 477, hard 485, soft 3638, UBC admissions, UBC Studios 2019–20')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    zinc=s.paint('Dull charcoal',(.068,.071,.069),.388,.372)
    # Education Road. Narrow pedestal opening where hardscape 485
    # separates the halves of planting 3638 directly below the vines.
    L,P,B,R=s.edge(RING[1],RING[2])
    x=11.262
    g=s.grade(*P(x,.429,0.).xy)
    B(s.wall,x,.114,g+1.516,2.978,.279,3.083,drip)
    B(s.wall,x,.237,g+1.362,2.373,.097,2.701,zinc)
    for side in (-1.,1.):
        c=x+side*.557
        B(s.wall,c,.298,g+1.317,1.083,.072,2.583,coal)
        s.window(s.lights,B,c,.419,.843,g+1.288,g+2.266,1,s.zinc)
        B(s.accents,x+side*.111,.36,g+.989,.167,.046,.238,s.al)
        B(s.accents,x+side*.134,.419,g+.978,.038,.062,.324,s.zinc)
        s.pullplate(P,B,c,.377,g,1.067)
        s.lamp(P,B,x+side*1.692,.297,g+2.262)
        u=x+side*1.633
        s.bollard(P,u,1.826,s.grade(*P(u,1.826,0.).xy),s.amber)
    for h,m in ((2.959,drip),(3.117,zinc),(3.242,s.al)):
        B(s.wall,x,1.204,g+h,4.596,2.461,.151,m)
    for side in (-1.,1.):
        s.trim.stem(P(x+side*1.915,.254,g+4.273),P(x+side*1.915,2.184,g+3.206),.027,.027,s.zinc,8)
        for height in (4.191,4.317):s.bolt(P,x+side*1.915,.221,g+height)
    s.proxy('Weather cover',P(x,1.204,g+3.073),(4.578,2.369,.353),R)
    s.strip(s.wall,-182.471,-180.876,-316.32,-312.353,3,7,pave,band)
    for start,end in ((.087,9.101),(13.464,L-.141)):
        n=round((end-start)/.432)
        for i in range(n):
            c=start+(i+.5)*(end-start)/n
            z=s.grade(*P(c,1.577,0.).xy)
            B(s.wall,c,1.476,z+.118,(end-start)/n,.151,.411,cast)
            B(s.wall,c,1.476,z+.347,(end-start)/n-.011,.208,.067,mortar)
            s.plants.crown(P(c,.927,z+.395),(.509,.512,.426),s.rng.choice(s.leaf),s.rng,1)
        for i in range(18):
            c=start+s.rng.uniform(.424,end-start-.419)
            z=s.grade(*P(c,.342,0.).xy)
            high=min(104.804,z+s.rng.uniform(3.613,11.251))
            last=P(c,.091,z+.301)
            for k in range(31):
                y=z+.51+(high-z-.51)*k/30
                c=max(start+.174,min(c+s.rng.uniform(-.147,.147),end-.174))
                q=P(c,.124,y)
                s.plants.stem(last,q,.019,.017,teak,5)
                last=q
                for side in (-1.,1.):
                    u=c+side*s.rng.uniform(.061,.312)
                    d=s.rng.uniform(.151,.284)
                    w=s.rng.uniform(.071,.194)
                    pts=[P(u,d,y),P(u-w,d,y+.083),P(u,d+.119,y+.121),P(u+w,d,y+.086),P(u,d+.033,y+.222)]
                    s.plants.add(pts,[(0,2,1),(0,3,2),(1,2,4),(2,3,4)],s.rng.choice(s.leaf))
    # Glazed two-level connector. Retain door 398 and the upper X.
    L,P,B,R=s.edge(RING[51],RING[52])
    for j in range(7):
        u=L*(j+.5)/7
        z=s.grade(*P(u,.221,0.).xy)
        if 1.507<u<4.536:continue
        s.window(s.lights,B,u,.104,L/7-.073,z+.214,97.821,1,s.enamel,96.078)
    # Main foyer trim follows the already recessed four leaves.
    _,P,B,R=s.edge((-121.468,-339.768),(-121.479,-330.524))
    for i in range(4):
        x=(i-1.5)*1.022
        s.pullplate(P,B,x,.192,94.096,1.022)
        B(s.trim,x,.171,96.742,.854,.032,.039,s.al)
    for x in (-1.652,2.178):
        for d in (1.738,4.318,5.918):s.down(P,x,d,97.143,.068)
    s.channel(P,B,-1.933,1.934,.513,94.096)
    for y in (-343.571,-335.487):
        for x in (-119.6,-115.69):
            for dx in (-.111,.111):
                for dy in (-.107,.107):
                    s.accents.stem((x+dx,y+dy,94.193),(x+dx,y+dy,94.222),.024,.024,s.al,6)
    s.view('ScarfeDetailEntry',-112.419,-338.737,(-121.261,-339.418,95.837),24)
    s.view('ScarfeDetailCourt',-185.881,-319.715,(-180.864,-314.551,g+2.154),18)
    return s.complete()
