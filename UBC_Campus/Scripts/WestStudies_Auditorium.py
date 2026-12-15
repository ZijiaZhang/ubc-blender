"""Auditorium Annex Offices A and B. Separate subbuildings, West Mall.

The south and north sections of A meet at a turn in the open gallery.
The paired public flights face north. B sits lower on the west slope.
"""
from Campus_Access import camera
from WestStudies_CIRS import span
from WestStudies_Annex import Annex, SCANS, along, panels


VIEWS = ('AuditoriumWest','AuditoriumSouth','AuditoriumCourt')
NORTH = [(-214.129,51.265),(-243.516,51.327),(-243.554,33.211),(-214.165,33.185)]
SOUTH = [(-231.028,33.185),(-231.088,4.812),(-212.887,4.774),(-212.826,34.188),
         (-214.165,34.191),(-214.165,33.185)]
WEST = [(-235.728,4.830),(-235.721,26.866),(-253.739,26.872),(-253.745,4.836)]


def build(scene):
    k = Annex(scene,'Auditorium Annex Offices A and B','AuditoriumMall','AUDX','VBL10228')
    k.col['subbuildings'] = 'VSBL10022, VSBL10190. Historical VBST10276, VBST10275.'
    # A, northern section. The north apron and two flights face the path
    # from Memorial Road. Entry row 519 locates the westernmost landing.
    A = [84.293,88.156]
    H = 92.045
    w,nw,ns,ne = panels(NORTH)
    D = 3.101
    core = [w.p(-D,0,0).xy,w.p(-D,w.span,0).xy,*NORTH[2:]]
    k.block(core,NORTH,A[0],H)
    page,west,south,east = panels(core)
    entries = [(0,28.687,519),(0,5.93,285),(0,13.428,1381),(0,15.793,1382),
               (0,23.129,1383),(1,18.094,1384),(1,8.631,1410)]
    k.siding(page,A[0],H,8,A,entries,True)
    for side in (west,east):
        k.siding(side,A[0],H,0,A,(),True)
        for z in A:
            for u in (1.286,4.469,7.461,10.541,13.575):
                k.window(side,u,z,z+3.271)
    k.sign(west,8.516,86.221,'Auditorium Annex','Offices A',1.577)
    k.siding(along(south,0,0,12.526),A[0],H,4,A)
    cuts = [(5.171,11.367),(13.071,19.271)]
    k.gallery(w,D,A,H,8,[[(4.773,6.991),(11.395,13.047),(27.816,29.387)],cuts],cuts)
    for i,(a,b) in enumerate(cuts):
        k.flight(w,-.742,a if i else b,b if i else a,*A,1.346)
        k.barrier(w,-1.446,a,b,A[1])
    # Two lengths of route 778 return on themselves beside the lower rail.
    def ramp(a,b,z,h,width):
        line = span(a,b)
        vs = [line.p(d,u,t+off) for off in (-.156,0.) for d,u,t in
              ((-width/2,0,z),(width/2,0,z),(width/2,line.span,h),(-width/2,line.span,h))]
        k.deck.add(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k.pave)
        for d in (width/2-.062,-width/2+.062):
            for j in range(round(line.span/1.42)+1):
                t = j/max(1,round(line.span/1.42))
                v = z+(h-z)*t
                k.rails.stem(line.p(d,line.span*t,v-.106),line.p(d,line.span*t,v+.971),
                             .027,.027,k.metal,7)
            for v in (.348,.941):
                k.rails.stem(line.p(d,0,z+v),line.p(d,line.span,h+v),.032,.032,k.metal,8)
    p,q,r,s = (-213.659,53.716),(-224.914,53.732),(-224.912,51.949),(-219.944,51.949)
    ground = k.grade(p)+.042
    turn = ground+.694*(A[0]-ground)
    ramp(p,q,ground,turn,1.526)
    ramp(r,s,turn,A[0],1.424)
    k.deck.box((-225.635,52.842,turn-.077),(1.46,3.302,.157),k.pave)
    k.barrier(w,12.381-8.305,10.104,12.245,turn)
    k.deck.box((-219.066,51.654,A[0]-.142),(1.78,1.946,.281),k.oak)
    w.box(k.deck,.637,28.514,A[0]-.171,1.301,1.764,.34,k.cast)
    stair = span(w.p(1.281,28.514,0).xy,w.p(3.567,28.514,0).xy)
    k.flight(stair,0.,stair.span,0.,k.grade(stair.p(0,stair.span,0).xy),A[0],1.749)
    k.sign(page,10.237,86.143,'Auditorium Annex','1924 West Mall')

    # A, south-facing leg. The historic subbuilding footprint includes
    # recessed exterior corridors at both sides of this leg.
    sw,ss,se,*_ = panels(SOUTH)
    dw,de = 2.37,1.489
    core = [sw.p(-dw,0,0).xy,sw.p(-dw,sw.span,0).xy,
            se.p(-de,0,0).xy,se.p(-de,28.409,0).xy]
    k.block(core,SOUTH,A[0],H-.073)
    west,south,east,_ = panels(core)
    doors = [(0,6.385,290),(0,.711,1411),(1,1.146,1412),(0,15.851,1413),
             (0,23.629,1414),(1,23.101,1416),(0,22.324,1417),(1,14.584,1418),
             (0,12.782,1419),(1,8.,1420),(1,6.688,1421),(0,2.093,1422),
             (1,2.473,1423),(1,3.889,1424)]
    k.siding(west,A[0],H-.073,8,A,doors,True)
    k.siding(east,A[0],H-.073,8,A,[(0,7.042,253),(0,15.864,1380)],True)
    k.siding(south,A[0],H-.073,4,A,[(0,1.549,1415)])
    k.gallery(sw,dw,A,H-.073,8,[[(5.256,7.427),(24.721,26.897)],[(17.11,23.325)]],
              [(17.11,23.325)])
    k.flight(sw,-.723,23.325,17.11,*A,1.31)
    k.barrier(sw,-1.437,17.11,23.325,A[1])
    k.gallery(se,de,A,H-.073,8,[[(6.169,7.912),(14.955,16.823)],[]])
    for u in (6.34,25.812):
        side = span(sw.p(0,u,0).xy,sw.p(1.739,u,0).xy)
        k.flight(side,0.,side.span,0.,k.grade(sw.p(1.739,u,0).xy),A[0],1.61)
    k.sign(south,south.span*.638,86.084,'Auditorium Annex','Offices A')

    # B, the freestanding low wing nearest West Mall. Its surveyed west
    # elevation has six equal structural bays and paired office lights.
    B = [82.831,86.692]
    T = 90.560
    e,n,bw,bs = panels(WEST)
    D = 2.413
    core = [e.p(-D,0,0).xy,e.p(-D,e.span,0).xy,*WEST[2:]]
    k.block(core,WEST,B[0],T)
    east,north,west,south = panels(core)
    k.siding(west,B[0],T,6,B)
    k.siding(south,B[0],T,4,B,[(0,2.946,1427),(0,8.259,1428)])
    k.siding(north,B[0],T,0,B,(),True)
    k.siding(east,B[0],T,6,B,[(0,6.074,289),(0,13.085,696),(1,15.057,1425),
                                         (1,8.063,1426)],True)
    k.gallery(e,D,B,T,6,[[(5.148,7.004),(11.929,14.252)],[(14.939,21.27)]],
              [(14.939,21.27)])
    k.flight(e,-.723,14.939,21.27,*B,1.301)
    k.barrier(e,-1.451,14.939,21.27,B[1])
    for u in (6.046,13.086):
        t = span(e.p(0,u,0).xy,e.p(1.479,u,0).xy)
        k.flight(t,0.,t.span,0.,k.grade(e.p(1.479,u,0).xy),B[0],1.708)
    k.sign(west,8.626,85.253,'Auditorium Annex','Offices B',1.522)
    k.sign(east,11.437,84.646,'Offices B','1924 West Mall',1.438)
    for u in (2.764,8.787,15.958):
        west.box(k.fittings,.064,u,82.042,.146,1.063,.435,k.metal)
        for j in range(6):
            west.box(k.fittings,.166,u,81.865+j*.066,.069,.991,.037,k.al)
    return k.put([(VIEWS[0],-263.088,19.026,(-253.762,15.439,85.992),20.631),
                  (VIEWS[1],-227.228,-4.096,(-226.412,5.189,87.016),19.974),
                  (VIEWS[2],-225.637,69.583,(-226.734,51.261,86.824),25.721)])
