"""North Parkade · split exterior levels and upper parking surfaces. Pending testing."""
from math import hypot
from UniversityStudies_Focal import Boulevard,SCANS


WEST=((261.128,110.042),(232.469,110.057),(232.466,104.193),(227.594,104.195),
      (227.589,94.34),(227.459,91.487),(227.435,43.663),(227.436,40.832),
      (227.432,30.694),(232.554,30.692),(232.551,25.128),(261.126,25.118))
EAST=((297.338,112.203),(297.34,116.346),(294.797,116.347),(294.796,117.354),
      (263.261,117.369),(263.26,114.575),(261.13,114.576),(261.128,110.042),
      (261.126,38.015),(291.904,38.222),(299.764,38.272),(299.773,56.149),
      (299.774,58.9),(299.8,112.202))
FRONT=((261.126,38.015),(261.126,25.118),(292.,25.107),(291.904,38.222))
WEST_TOP=95.277
EAST_TOP=96.838


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'North Parkade','268 | Student Union Boulevard · North Parkade',
                'NorthParkadeMall','VBL10234',(0.,0.),(1.,0.))
    s.col['sources']='UBC PARN · North Parkade UBC Archives · campus surface raster · routes 1575 and 1632'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    tile=s.paint('Glazed tile',(.173,.245,.267),.286,.139)
    faded=s.paint('Faded edge',(.319,.34,.316),.561,.073)
    blue=s.paint('Parking blue',(.017,.108,.245),.456,.073)
    gold=s.paint('Safety yellow',(.858,.541,.046),.556,.019)
    go=s.paint('Gate green',(.048,.311,.073),.411,.027)
    steel=s.paint('Grey steel',(.134,.152,.158),.461,.387)
    deck,slabs,edge,trim,doors,glass,mark,signs,walk=(Form() for _ in range(9))
    s.shell('Western split deck',WEST,83.898,WEST_TOP,s.shade,cast,drip)
    s.shell('Eastern split deck',EAST,83.898,EAST_TOP,s.shade,cast,drip)
    s.shell('South entrance overhang',FRONT,90.575,92.087,cast,pave,cast)
    # Keep the driveway and door approaches inset below the low volume.
    s.shell('Entry shadow',((261.126,38.015),(261.126,27.592),(292.,27.571),(291.904,38.222)),
            85.213,90.575,s.shade,cast,cast)
    s.stats.update(west_top=WEST_TOP,east_top=EAST_TOP)

    def course(a,b,top,n,layers=4):
        L,P,B,R=s.edge(a,b)
        pitch=L/n
        for j in range(n):
            c=(j+.5)*pitch
            column=j==0 or j%2==0
            q=P(c,.1,0.)
            grade=s.grade(q.x,q.y)
            if column:
                B(slabs,c-pitch*.5,.074,(top+grade)*.5,.518,.209,top-grade+.317,mortar)
                B(trim,c-pitch*.5,.186,(top+grade)*.5,.294,.031,top-grade+.069,cast)
            for row in range(layers):
                z=top-row*3.046
                B(slabs,c,.196,z+.322,pitch-.023,.337,1.109,
                  mortar if (row+j)%4 else cast)
                B(slabs,c,.263,z-.263,pitch-.015,.247,.083,drip)
                B(edge,c,.324,z+.858,pitch-.018,.19,.084,pearl)
                B(trim,c,.266,z+.925,pitch-.013,.083,.055,steel)
                B(edge,c,.373,z+.201,pitch-.044,.019,.016,drip)
                if row>0:
                    B(edge,c,.156,z+1.224,pitch-.117,.037,.043,steel)
                    for k in (-.35,.35):
                        B(edge,c+k*pitch,.156,z+1.061,.034,.037,.338,steel)
                # Small glazed inserts embedded in the precast horizontal band.
                for k in range(6):
                    B(trim,c-pitch*.5+.319+k*.166,.381,z+.538,
                      .153,.032,.149,blue if j in (0,n-1) else (tile if k%4 else faded))
                for k in range(s.rng.randint(1,4)):
                    u=c+s.rng.uniform(-.486,.486)*pitch
                    h=s.rng.uniform(.042,.283)
                    B(edge,u,.368,z+.821-h*.5,s.rng.uniform(.014,.058),.007,h,drip)
        B(slabs,L-.125,.119,(top+85.838)*.5,.252,.299,top-85.838,cast)
    for i,n in ((0,6),(1,1),(2,1),(3,2),(5,10),(7,2),(8,1),(9,1),(10,6)):
        course(WEST[i],WEST[(i+1)%len(WEST)],WEST_TOP,n)
    for i,n in ((3,7),(4,1),(6,1),(8,6),(9,2),(10,4),(12,11)):
        course(EAST[i],EAST[(i+1)%len(EAST)],EAST_TOP,n)
    for x,y,w,d,h in ((225.174,92.91,4.579,2.854,97.06),(225.168,42.247,4.53,2.831,97.02),
                      (301.945,57.526,4.342,2.752,98.614),(263.046,30.381,3.83,7.23,99.069),
                      (296.017,113.843,2.584,4.979,98.603)):
        z=s.grade(x,y)-.613
        slabs.box((x,y,(z+h)*.5),(w,d,h-z),cast)
        slabs.box((x,y,h-.066),(w+.147,d+.147,.153),mortar)
        s.proxy('Concrete return',(x,y,(z+h)*.5),(w,d,h-z))
        for side in (-1.,1.):
            for k in range(3):
                edge.box((x+side*(w*.5+.018),y,h-1.52-k*3.037),(.071,d-.179,.199),tile)
        for a,b in (((x-w*.5,y-d*.5),(x+w*.5,y-d*.5)),
                    ((x+w*.5,y+d*.5),(x-w*.5,y+d*.5))):
            L,P,B,R=s.edge(a,b)
            for k in range(3):
                z1=h-.371-3.021*k
                s.window((trim,glass),B,L*.5,.093,L-.486,z1-2.742,z1,3,steel,z1-1.37)
    for a,b in (((232.61,25.11),(261.094,25.112)),((261.22,25.11),(291.991,25.111))):
        L,P,B,R=s.edge(a,b)
        top=92.087 if a[0]>260 else 90.587
        if a[0]>260:
            for x in (5.447,12.158,16.505,24.973,30.297):
                z=s.grade(*P(x,0,0).xy)-.175
                B(slabs,x,-.454,(z+90.575)*.5,.525,.591,90.575-z,mortar)
                s.proxy('Entry pier',P(x,-.454,(z+90.575)*.5),(.525,.591,90.575-z),R)
            B(edge,L*.5,.051,91.787,L,.146,.243,tile)
            B(signs,20.427,.141,91.143,7.236,.143,.831,blue)
            s.lettering(signs,'North Parkade',P(20.427,.223,91.146),R,4.713,s.opal)
            B(trim,20.427,-.577,89.962,6.526,.151,.168,gold)
            B(signs,20.427,-.426,90.221,2.393,.11,.273,steel)
            s.lettering(signs,'1.96 m',P(20.427,-.36,90.221),R,.777,s.opal)
        for j in range(7):
            c=(j+.5)*L/7
            B(edge,c,.084,top-.115,L/7-.028,.179,.164,mortar)
    for a,b in (((286.916,27.558),(288.77,27.558)),((267.65,27.565),(269.243,27.565)),
                ((246.29,25.099),(247.865,25.099)),((227.547,101.727),(227.547,100.212)),
                ((222.815,43.102),(222.815,41.387)),((222.832,93.788),(222.832,92.079)),
                ((304.179,56.835),(304.179,58.284)),((263.094,114.61),(261.432,114.61)),
                ((297.368,112.99),(297.368,114.511))):
        L,P,B,R=s.edge(a,b)
        z=s.grade(*P(L*.5,.41,0.).xy)
        B(doors,L*.5,.276,z+1.235,L+.148,.571,2.47,cast)
        s.window((trim,glass),B,L*.5,.608,L-.163,z+.045,z+2.392,1,steel,z+1.981)
        B(doors,L*.5,.683,z+.416,L-.223,.075,.715,steel)
        B(doors,L-.285,.757,z+1.18,.043,.071,.449,s.al)
        B(trim,L*.5,.614,z+2.466,L+.242,.332,.079,s.al)
        s.stats['shop_doors']+=1
    # Weathering seams, deck markings and the narrow centre wall rise
    # between the two roof surfaces at the half-storey offset.
    deck.box((261.148,74.027,96.282),(.241,71.98,1.992),cast)
    for z,x0,x1,y0,y1 in ((WEST_TOP,233.136,260.131,31.621,109.18),
                           (EAST_TOP,264.041,298.514,39.116,111.561)):
        for j in range(1,7):
            deck.box((x0+(x1-x0)*j/7,(y0+y1)*.5,z+.006),(.019,y1-y0,.009),drip)
        for j in range(1,17):
            deck.box(((x0+x1)*.5,y0+(y1-y0)*j/17,z+.009),(x1-x0,.025,.013),drip)
        for x in (x0+2.637,(x0+x1)*.5-2.679,(x0+x1)*.5+2.679,x1-2.637):
            for j in range(int((y1-y0)/2.594)):
                mark.box((x,y0+.51+j*2.594,z+.018),(5.214,.081,.012),white)
    for x in (278.269,281.631,285.063):
        for j in range(12):
            y=9.214+j*1.489
            mark.box((x,y,s.grade(x,y)+.029),(.093,1.46,.012),gold if x==281.631 else white)
    # Hipped entrance canopy and opposing coloured lane bands.
    corners=((276.964,20.994,90.69),(286.484,20.994,90.69),
             (286.484,25.118,90.69),(276.964,25.118,90.69))
    crest=((278.933,23.056,91.507),(284.515,23.056,91.507))
    glass.add(corners+crest,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],s.clear)
    for a,b in ((0,1),(1,2),(2,3),(3,0),(0,4),(1,5),(2,5),(3,4),(4,5)):
        trim.stem((corners+crest)[a],(corners+crest)[b],.079,.079,steel,6)
    for j in range(6):
        x=279.009+j*1.081
        for y in (21.006,25.107):trim.stem((x,y,90.69),(x,23.056,91.517),.034,.034,steel,5)
    for x in (277.317,285.805):
        z=s.grade(x,21.355)
        trim.stem((x,21.355,z-.115),(x,21.355,90.701),.108,.108,steel,10)
        s.proxy('Canopy support',(x,21.355,(90.7+z)*.5),(.235,.235,90.7-z))
        for j in range(3):
            y=20.349+j*1.125
            z=s.grade(x+.366,y)
            trim.stem((x+.366,y,z-.027),(x+.366,y,z+1.034),.071,.071,gold,8)
    for x,k in ((279.916,s.scarlet),(283.373,go)):
        signs.box((x,21.024,90.403),(3.417,.114,.298),k)
    for j in range(8):
        x=278.418+.908*j
        mark.box((x,11.136,s.grade(x,11.136)+.038),(.441,2.017,.012),white)
    s.strip(walk,285.206,286.717,9.09,25.051,2,14,band,pave)
    s.strip(walk,273.33,274.718,9.09,25.031,2,14,pave,cast)
    # Eastern access stair 1575 climbs from the recessed stair tower toward
    # the western sidewalk of Gage Road. Only the adjacent run rises.
    L,P,B,R=s.edge((304.501,55.446),(312.113,55.37))
    lo=s.grade(*P(0,0,0).xy)+.019
    hi=s.grade(*P(L,0,0).xy)+.023
    n=max(1,round(abs(hi-lo)/.151))
    stairs=Form()
    for j in range(n):
        z=lo+(hi-lo)*(j+1)/n
        B(walk,(j+.5)*L/n,0,z-.136,L/n+.009,2.064,.272,pave)
    stairs.add([P(0,1.032,lo+.037),P(L,1.032,hi),P(L,-1.032,hi),P(0,-1.032,lo+.037)],
               [(0,1,2,3)],cast)
    for d in (-.959,.959):
        edge.stem(P(0,d,lo+.948),P(L,d,hi+.948),.026,.026,s.al,8)
        for j in range(7):
            z=lo+(hi-lo)*j/6
            edge.stem(P(j*L/6,d,z-.116),P(j*L/6,d,z+.948),.022,.022,s.al,8)
    for title,f in (('Deck repairs',deck),('Precast panels',slabs),('Drip edges and rails',edge),
                    ('Inset bands',trim),('Door hardware',doors),('Door glazing',glass),
                    ('Parking lines',mark),('Entry boards',signs),('Aprons and steps',walk)):
        s.put(title,f)
    s.put('Eastern stair profile',stairs,True)
    s.view('NorthGarageWest',223.94,108.449,(227.885,90.219,91.514),24.)
    s.view('NorthGarageEast',297.318,11.534,(281.721,25.111,91.462),25.)
    return s.finish()
