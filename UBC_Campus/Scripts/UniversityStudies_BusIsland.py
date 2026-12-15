"""Exchange platforms, median and canopies. Production, pending testing."""
from math import hypot
from UniversityStudies_Focal import Boulevard,SCANS


# UBC 166 and 692 curb interface, with the small western bed excluded.
NORTH=((311.75,-190.593),(313.09,-190.41),(335.08,-192.43),
       (342.17,-190.3),(362.21,-192.41),(369.02,-190.23),(391.99,-190.2))
SOUTH=((331.99,-224.99),(353.33,-227.39),(359.36,-224.87),(379.47,-227.26),
       (384.76,-224.95),(395.54,-224.96),(415.3,-227.24),(422.19,-224.98),
       (442.29,-227.11),(451.7,-223.98))
ISLANDS=(((387.58,-209.32),(387.56,-202.34),(321.3,-202.37),(319.42,-203.1),
          (318.69,-203.79),(318.,-204.91),(317.54,-206.66),(317.66,-208.05),
          (317.96,-208.86),(318.6,-209.78),(319.49,-210.44),(321.36,-211.11),
          (386.63,-211.19)),
         ((452.33,-209.07),(452.34,-193.64),(450.85,-193.65),(450.61,-196.3),
          (449.64,-198.33),(448.37,-199.94),(446.83,-201.15),(444.98,-201.91),
          (442.72,-202.39),(437.74,-202.29),(436.07,-203.14),(434.89,-204.92),
          (434.2,-205.46),(415.21,-205.37),(414.55,-205.02),(412.16,-202.61),
          (410.3,-202.33),(396.63,-202.34),(395.8,-204.06),(395.81,-211.19),
          (451.39,-211.21)))


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Bus Island','258 | University Boulevard · Exchange platforms',
                'BusIslandMall','VBL10354',(0.,0.),(1.,0.))
    s.col['sources']='UBC hard 166 656 692 · soft 2796 2834 · TransLink · Kenneth Chan 2019'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    edge=s.paint('Blue-green glass edge',(.196,.382,.378),.145,.306)
    rail=s.paint('Steelwork',(.028,.031,.034),.391,.556)
    board=s.paint('Transit navy',(.011,.049,.145),.428,.158)
    ticket=s.paint('Stop marker',(.856,.621,.021),.443,.068)
    hebe=s.paint('Hebe',(.071,.116,.054),.859,0.)
    juniper=s.paint('Low juniper',(.058,.092,.047),.848,0.)
    frame,wood,glass,signs,furniture,curb,paving,lamps,green=(Form() for _ in range(9))
    # Vary the canopy pitch by run while keeping every steel connection
    # on the same axis as the neighbouring bay.
    def shelter(x0,x1,y,n,side,signposts):
        pitch=(x1-x0)/n
        heights=[s.grade(x0+j*pitch,y)+3.757 for j in range(n+1)]
        for j in range(n+1):
            x=x0+j*pitch
            h=heights[j]
            z=s.grade(x,y)
            frame.box((x,y,(z+h)*.5),(.216,.203,h-z+.179),rail)
            frame.box((x,y,z+.081),(.327,.323,.214),s.zinc)
            frame.box((x,y,h-.241),(.238,.497,.334),rail)
            s.proxy('Canopy column',(x,y,(z+h)*.5),(.233,.228,h-z))
            if j in signposts:
                yy=y+side*.592
                frame.box((x,yy,h-.528),(.087,.925,.683),board)
                frame.box((x,yy,h-.807),(.098,.927,.106),ticket)
                for direction in (-1.,1.):
                    _,P,B,R=s.edge((x,yy),(x,yy+direction))
                    s.lettering(signs,signposts[j],P(0.,.057,h-.486),R,.577,s.opal)
            if j==n:continue
            end=heights[j+1]
            for dy in (-.062,2.286):
                ys=y+side*dy
                frame.stem((x,ys,h-.179),(x+pitch,ys,end-.179),.126 if dy<0 else .071,
                           .126 if dy<0 else .071,rail,4)
            for i in range(4):
                u=x+i*pitch/4
                v=u+pitch/4
                a=h+(end-h)*i/4
                b=h+(end-h)*(i+1)/4
                wood.box((u,y+side*1.31,a-.096),(.119,3.907,.223),teak if i==2 else cedar)
                for dy in (-.326,.819,2.198,3.104):
                    yy=y+side*dy
                    frame.box((u,yy,a+.061),(.083,.076,.132),s.al)
                    frame.box((u,yy,a+.135),(.124,.094,.025),s.enamel)
                for dy in (-.687,3.362):
                    yy=y+side*dy
                    glass.stem((u,yy,a+.143),(v,yy,b+.143),.022,.022,edge,4)
                for k in range(2):
                    p,q=sorted((y+side*(-.687+k*2.021),y+side*(1.325+k*2.021)))
                    glass.add([(u+.009,p,a+.145),(v-.009,p,b+.145),
                               (v-.009,q,b+.145),(u+.009,q,a+.145)],
                              [(0,1,2,3)],s.clear)
                if i==1:frame.box((u,y+side*1.706,a-.223),(.086,1.467,.024),s.opal)
                s.stats['panes']+=2
            if j%3==1 and j not in signposts:
                bx=x+pitch*.418
                by=y+side*.41
                bz=s.grade(bx,by)
                for k in range(4):
                    furniture.box((bx,by+side*(k-1.5)*.121,bz+.44),(2.887,.112,.073),teak)
                for k in (-1.,1.):
                    furniture.box((bx+k*1.139,by,bz+.187),(.11,.449,.534),rail)
                s.proxy('Platform seat',(bx,by,bz+.168),(2.892,.486,.613))
        s.stats['columns']=s.stats.get('columns',0)+n+1

    # The two alignments leave the crosswalk axis at x389.96 unobstructed.
    shelter(316.319,385.647,-187.748,10,-1.,{1:'T  3',5:'T  2',9:'T  1'})
    shelter(332.865,445.037,-228.391,16,1.,{1:'T  4',5:'T  5',10:'T  6',14:'T  7'})
    for chain,side in ((NORTH,1.),(SOUTH,-1.)):
        for (xa,ya),(xb,yb) in zip(chain,chain[1:]):
            n=max(1,round((xb-xa)/.787))
            target=-184.965 if side==1. else -230.433
            for j in range(n):
                x0=xa+(xb-xa)*j/n+.004
                x1=xa+(xb-xa)*(j+1)/n-.004
                y0=ya+(yb-ya)*j/n
                y1=ya+(yb-ya)*(j+1)/n
                m=max(3,round(abs(target-(y0+y1)*.5)/.595))
                for k in range(m):
                    pts=[]
                    for x,y,t in ((x0,y0,k+.007),(x1,y1,k+.007),
                                  (x1,y1,k+.993),(x0,y0,k+.993)):
                        yy=y+(target-y)*t/m
                        pts.append((x,yy,s.grade(x,yy)+.022))
                    if side<0:pts.reverse()
                    paving.add(pts,[(0,1,2),(0,2,3)],band if k==0 or j%19==3 else pave)
                L,P,B,R=s.edge((x0,y0),(x1,y1))
                B(curb,L*.5,-side*.071,s.grade(*P(L*.5,0,0).xy)-.053,L,.142,.171,pearl)
    for r in ISLANDS:
        for a,b in zip(r,r[1:]+r[:1]):
            L,P,B,R=s.edge(a,b)
            n=round(L/.976)+1
            for j in range(n):
                c=(j+.5)*L/n
                q=P(c,-.087,0)
                B(curb,c,-.087,s.grade(q.x,q.y)-.044,L/n-.008,.185,.217,cast)
                for k in range(3):
                    x,y=P(c+s.rng.uniform(-.327,.327),-s.rng.uniform(.337,1.147),0).xy
                    z=s.grade(x,y)
                    green.crown((x,y,z+.211),(.41,.374,s.rng.uniform(.209,.349)),
                                s.rng.choice((juniper,hebe)),s.rng,1)
    # Pale stripes follow the three route centre lines across the lanes.
    for a,b,w in (((389.908,-224.95),(389.79,-211.5),5.914),
                  ((394.67,-202.34),(394.81,-189.794),4.65),
                  ((454.034,-223.93),(453.81,-210.79),3.714)):
        L,P,B,R=s.edge(a,b)
        n=round(L/.983)
        for j in range(n):
            x=(j+.5)*L/n
            for k in range(5):
                d=(k-2)*w/5
                B(paving,x,d,s.grade(*P(x,d,0).xy)+.026,.482,w/5,.013,white)
    s.strip(paving,387.62,395.72,-211.157,-202.34,11,16,pave,band)
    for x0,x1,y0,y1 in ((387.689,387.719,-210.054,-202.91),
                         (395.6,395.632,-210.5,-204.112)):
        L,P,B,R=s.edge((x0,y0),(x1,y1))
        for j in range(12):
            x=L*j/12
            z=s.grade(*P(x,0.,0).xy)
            furniture.stem(P(x,0.,z-.027),P(x,.123,z+.596),.027,.027,s.al,5)
            furniture.stem(P(x,.123,z+.596),P(x,-.042,z+1.14),.027,.027,s.al,5)
    # Suspended rectangular luminaires between the parallel shelters.
    for x in (334.08,348.64,363.2,377.76):
        south=s.grade(x,-228.391)+6.334
        north=s.grade(x,-187.748)+6.334
        for y,z in ((-228.391,south),(-187.748,north)):
            lamps.stem((x,y,z-2.677),(x,y,z),.048,.048,rail,8)
            lamps.stem((x,y,z-2.611),(x,y,s.grade(x,y)-.114),.056,.056,rail,8)
            s.proxy('Luminaire pole',(x,y,z-3.18),(.113,.113,6.436))
        for j in range(8):
            path=[]
            for t in (j/8,(j+1)/8):
                path.append((x,-228.391+40.643*t,south+(north-south)*t-1.222*t*(1-t)))
            lamps.stem(path[0],path[1],.009,.009,rail,5)
            if j in (1,5):
                u,v,z=path[1]
                lamps.box((u,v,z-.053),(.594,.432,.078),rail)
                lamps.box((u,v,z-.107),(.518,.342,.032),s.opal)
    for title,f in (('Posts and brackets',frame),('Glulam',wood),('Laminated panes',glass),
                    ('Bay flags',signs),('Seats and edge markers',furniture),('Stone kerbs',curb),
                    ('Block paving and crossings',paving),('Cable lighting',lamps),
                    ('Low median planting',green)):s.put(title,f)
    s.view('IslandWest',312.189,-186.648,(356.614,-194.279,89.946),32.)
    s.view('IslandEast',451.186,-229.01,(409.711,-225.344,91.258),27.)
    return s.finish()
