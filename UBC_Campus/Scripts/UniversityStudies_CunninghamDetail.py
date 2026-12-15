"""Cunningham and Wesbrook · ironwork below the elevated links."""
from math import sin,cos,pi
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Cunningham import WEST_LINK,CONNECTOR,PLAN


def build(scene):
    from mathutils import Vector
    s=Detail(scene,'Cunningham link','548 | East Mall · Cunningham and Wesbrook links',
             'CunninghamDetailMall','VBL10039','WESB and CUNN, west crossing and 2283, 2024 East Mall')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    # The black tubular rails visible beside the Cunningham flight are
    # along the neighbouring three-step approach to the timber doors.
    dark=s.paint('Painted iron',(.042,.041,.038),.463,.281)
    z1=s.grade(147.392,-398.265)+.017
    z2=z1+.429
    for y in (-399.457,-397.073):
        p=(147.211,y,z1+.898)
        q=(148.747,y,z2+.898)
        for a,b in ((p,(147.392,y,p[2])),((147.392,y,p[2]),(148.415,y,q[2])),((148.415,y,q[2]),q)):
            s.trim.stem(a,b,.027,.027,dark,12)
        for x,v,h in ((147.211,y,z1),(148.747,y,z2)):
            s.trim.stem((x,v,h-.069),(x,v,h+.898),.026,.026,dark,12)
            s.trim.stem((x,v,h+.001),(x,v,h+.039),.066,.066,s.zinc,12)
            for side in (-1,1):
                s.accents.stem((x+side*.042,y,h+.034),(x+side*.042,y,h+.053),.009,.009,dark,6)
        s.proxy('West handrail',(147.959,y,(z1+z2)*.5+.427),(1.577,.054,.863))
    _,P,B,R=s.edge((149.941,-398.265),(149.941,-399.265))
    for side in (-1,1):
        B(s.trim,1.118*side,.117,z2+1.242,.129,.266,2.489,pearl)
    B(s.trim,0,.136,z2+2.593,2.379,.372,.196,pearl)
    # Lighting and drip edges at the western glazed passage and the
    # shorter secondary link. Existing ceiling crossbars remain visible.
    for ring,bottom in ((WEST_LINK,93.464),(CONNECTOR,91.819)):
        x0,x1=min(p[0] for p in ring),max(p[0] for p in ring)
        y0,y1=min(p[1] for p in ring),max(p[1] for p in ring)
        for x in (x0+.136,x1-.136):
            s.trim.box((x,(y0+y1)*.5,bottom-.042),(.044,y1-y0-.027,.092),s.zinc)
            for j in range(1,6):
                v=y0+(y1-y0)*j/6
                s.trim.box((x,v,bottom-.089),(.096,.043,.041),s.carbon)
        # Symmetric edge luminaires offset from the older central strips.
        for j in range(3 if ring is WEST_LINK else 2):
            y=y0+1.084+j*(3.521 if ring is WEST_LINK else 2.433)
            for x in (x0+.459,x1-.459):
                s.trim.box((x,y,bottom-.028),(.193,.556,.084),s.carbon)
                s.lantern.box((x,y,bottom-.077),(.146,.469,.038),s.sconce)
                s.stats['sconces']+=1
    # Jambs and riveted threshold strips. WESB 366 was retained at its
    # modeled position in the east connection. No new opening is assumed.
    west=90.758
    east=max(88.172,s.grade(187.83,-416.01)+.056)
    for x,y,z,dx,dy,d in ((155.901,-409.448,west,-1,0,.334),
                           (187.255,-415.928,east,0,1,-.417),(190.021,-416.149,east,0,-1,.322)):
        _,P,B,R=s.edge((x,y),(x+dx,y+dy))
        B(s.trim,0,d+.161,z+.021,1.167,.143,.034,s.zinc)
        B(s.trim,0,d+.123,z+.154,.912,.019,.111,s.al)
        for u in (-.398,.398):
            s.bolt(P,u,d+.132,z+.136,.009)
            s.bolt(P,u,d+.116,z+2.259,.011)
        if x<160.:
            s.channel(P,B,-1.31,1.31,d+.826,z)
            for u in (-1.573,1.253):
                B(s.trim,u,d+.132,z+1.274,.127,.105,2.544,s.enamel)
                for v in (.277,1.661,2.397):
                    s.bolt(P,u,d+.185,z+v,.011)
    # Additional upper sill drips, local rain trails and small pale
    # aggregate flecks within the blank end facing East Mall.
    L,P,B,R=s.edge(PLAN[1],PLAN[2])
    for i in range(9):
        c=(i+.5)*L/9
        for k in range(7):
            z=91.455+k*1.576
            for t in (-.741,.741):s.bolt(P,c+t,.124,z+.577,.013)
            for j in range(4):
                u=c+s.rng.uniform(-.733,.733)
                h=s.rng.uniform(.083,.563)
                B(s.wall,u,.126,z+.768-h*.5,s.rng.uniform(.009,.025),.008,h,
                  band if j==0 else cast)
    # Turf and white flowers between the separate flights. Keep the
    # existing cycle rack, directory and stair centreline clear.
    for x,y,radius in ((148.898,-401.413,.841),(150.871,-401.363,.931),
                       (152.574,-401.366,.891),(149.043,-407.768,.873),(151.383,-407.758,.982)):
        for i in range(41):
            t=s.rng.uniform(0,2*pi)
            r=radius*s.rng.random()**.5
            a,b=x+r*cos(t),y+r*sin(t)
            z=s.grade(a,b)-.045
            h=s.rng.uniform(.319,.685)
            q=Vector((a,b,z))
            for j in range(5):
                angle=t+j*.741
                p=q+Vector((.162*cos(angle),.162*sin(angle),h*.73))
                s.plants.stem(q,p,.032,.009,s.rng.choice(s.leaf),4)
            if y>-405. and i%3==0:
                u=q+Vector((0.,0.,h))
                s.plants.stem(q,u,.017,.008,s.leaf[0],5)
                s.plants.crown(u,(.103,.106,.089),white,s.rng,1)
    s.view('CunninghamDetailEntry',143.145,-401.869,(151.444,-402.632,90.639),27)
    s.view('CunninghamDetailCourt',188.082,-423.457,(187.954,-414.618,90.295),25)
    return s.complete()
