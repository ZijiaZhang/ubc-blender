"""Brock Commons South · Walter Gage Road, production pending testing."""
from math import cos,sin,pi
from UniversityStudies_Focal import Boulevard,SCANS
from UniversityStudies_BrockNorth import cladding


PLAN=((133.895,112.242),(214.366,112.75),(214.197,134.683),(133.896,134.814))
GROUND=((135.159,112.521),(213.111,112.981),(212.989,133.304),
        (174.987,133.371),(174.989,134.705),(162.847,134.76),
        (162.844,133.391),(135.158,133.431))
WEST=(PLAN[0],(162.814,112.424),(162.847,134.76),PLAN[3])
EAST=((174.984,112.501),PLAN[1],PLAN[2],(174.989,134.747))
TOWER=((146.457,113.671),(208.449,113.973),(208.357,130.264),(146.458,130.527))


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Brock South','318 | Walter Gage Road · Brock Commons South',
                'BrockSouthMall','VBL10424',(0.,0.),(1.,0.))
    s.col['sources']='BRCS · 102 103 326 939 · UBC DP19020 · HCMA · Matthew Ramsey 2024 · UBC Properties Trust'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    char=s.paint('Frame',(.026,.029,.033),.371,.394)
    shades=[s.paint('Graphite '+str(j),(.084+.012*j,.088+.012*j,.102+.012*j),.59,.183)
            for j in range(4)]
    frost=s.paint('Translucent backing',(.417,.518,.486),.213,.169)
    red=[s.paint('Oxide '+str(j),(.302+.049*j,.027+.006*j,.042+.01*j),.471,.193) for j in range(4)]
    amber=s.paint('Yellow nylon',(.868,.586,.036),.792,.005)
    fir=s.paint('Fir',(.66,.519,.362),.511,.042)
    walls,trim,glass,frame,roof,metal,fold,ground,word,seats=(Form() for _ in range(10))
    views=frame,glass
    panels=walls,trim
    s.shell('Glazed base',GROUND,80.791,88.125,char,cast,fir)
    s.shell('West body',WEST,88.125,100.375,s.grey,pave,fir)
    s.shell('East body',EAST,88.125,104.5,s.grey,pave,fir)
    s.shell('Centre atrium',((162.814,112.424),(174.984,112.501),
            (174.989,134.747),(162.847,134.76)),88.125,104.5,char,pave,fir)
    s.shell('West setback',((146.457,113.671),(162.814,113.737),
            (162.848,130.454),(146.458,130.527)),100.375,104.5,shades[0],pave,coal)
    s.shell('Upper tower',TOWER,104.5,126.5,shades[0],pave,coal)
    s.shell('Service cap',((151.941,117.017),(202.734,117.209),
            (202.704,126.776),(151.936,126.847)),126.5,129.25,mortar,pave,cast)
    s.stats.update(upper=8,roof=126.5,mechanical=129.25)
    # Paired and single window strips interrupt a patchwork of three
    # dark panel widths. The ends use a distinct four-stack rhythm.
    for i,a in enumerate(TOWER):
        L,P,B,R=s.edge(a,TOWER[(i+1)%4])
        slots=([(L*(j+.84)/19.68,1.371 if j%6==2 else 1.066) for j in range(19)]
               if i%2==0 else [(L*.183,1.089),(L*.357,1.978),(L*.647,.983),(L*.798,1.064)])
        for j,(c,w) in enumerate(slots):
            for k in range(8):
                z=104.5+k*2.75
                s.window(views,B,c,.116,w-.048,z+.444,z+2.507,2 if w>1.539 else 1,char,z+1.326)
                B(frame,c,.103,z+.187,w,.12,.357,char)
                B(frame,c,.092,z+2.649,w,.117,.177,char)
        for u,v in zip([0.]+[c+w*.5 for c,w in slots],[c-w*.5 for c,w in slots]+[L]):
            count=max(1,round((v-u)/1.06))
            for j in range(count):
                h=(v-u)/count
                c=u+h*(j+.5)
                for k in range(16):
                    B(walls,c,.099,105.1875+k*1.375,h-.012,.198,1.364,
                      s.rng.choice(shades))
        B(trim,L*.5,.057,126.542,L+.164,.356,.121,s.zinc)
    for j in range(112):
        for y in (117.097,126.811):roof.box((152.091+j*.452,y,127.906),(.078,.461,2.623),s.al)
    for j in range(10):
        roof.box((156.155+4.493*j,121.98,129.281),(3.866,6.161,.076),cast)

    # The lower wings step at different floor lines. A modest change of
    # panel width every one or two levels offsets the ribbed white strips.
    for k,r in enumerate((WEST,EAST)):
        levels=(88.125,92.25,96.375,100.375) if k==0 else (88.125,92.25,96.375,100.375,104.5)
        for i,a in enumerate(r):
            if (k,i) in ((0,1),(1,3)):continue
            L,P,B,R=s.edge(a,r[(i+1)%4])
            count=round(L/2.437)
            for row,(lo,hi) in enumerate(zip(levels,levels[1:])):
                for j in range(count):
                    u,v=L*j/count,L*(j+1)/count
                    if k==0 and row==0 and (i==2 or (i==3 and j<2)):
                        s.window(views,B,(u+v)*.5,.097,v-u-.052,lo+.084,hi-.146,2,char,lo+1.466)
                        B(walls,(u+v)*.5,.157,lo+.466,v-u-.036,.067,.783,frost)
                        continue
                    shift=(.405 if row%2 else .632)
                    q=u+(v-u)*shift
                    cladding(s,panels,B,u,q,lo+.026,hi-.021,white if j%3 else pearl,True)
                    s.window(views,B,(q+v)*.5,.053,v-q-.057,lo+.127,hi-.119,1,char,lo+1.353)
                    B(metal,q,.161,(lo+hi)*.5,.064,.312,hi-lo-.034,s.zinc)
            B(trim,L*.5,-.107,levels[-1]-.038,L+.171,.413,.092,s.al)
            if i in (2,3,1):
                B(metal,L*.5,-.629,88.111,L,1.546,.062,fir)
                for j in range(count):
                    B(trim,(j+.5)*L/count,-.463,88.068,.109,.104,.026,s.opal)
    for a,b in (((174.989,134.747),(162.847,134.76)),((162.814,112.424),(174.984,112.501))):
        L,P,B,R=s.edge(a,b)
        for i in range(4):
            lo=88.125+i*4.089
            s.window(views,B,L*.5,.118,L-.147,lo+.119,lo+3.95,8,char,lo+2.85)
            for sign in (-1.,1.):
                B(metal,L*.5+sign*(L*.5-.458),.286,lo+2.012,.896,.741,4.094,fir)
    # Transparent wind screen along the planted west terrace.
    for a,b in (((146.392,134.611),(134.133,134.664)),((134.133,134.664),(134.141,113.226)),
                ((134.141,113.226),(146.392,113.297))):
        L,P,B,R=s.edge(a,b)
        n=round(L/1.386)
        for j in range(n):
            B(glass,(j+.5)*L/n,.037,101.851,L/n-.017,.022,2.928,s.clear)
            B(trim,j*L/n,.047,101.871,.056,.065,2.973,char)
        B(trim,L*.5,.024,103.321,L,.094,.081,char)
        s.proxy('Terrace rail',P(L*.5,.01,101.831),(L,.054,2.974),R)
    for x in (136.63,139.974,143.294):
        seats.box((x,122.514,100.598),(.786,6.137,.455),teak)
        for j in range(9):seats.box((x-.36+j*.091,122.514,100.851),(.082,6.139,.059),cedar)

    # Four campus addresses and entrances. Record 1613 is explicitly an
    # interior route, so the two central leaves terminate at glazing.
    for i,a in enumerate(GROUND):
        L,P,B,R=s.edge(a,GROUND[(i+1)%8])
        if i not in (0,1,2,4,6,7):continue
        entry={0:169.26,2:201.66,4:168.85,6:147.37}.get(i)
        mid=abs(a[0]-entry) if entry is not None else None
        gaps=((0.,mid-1.18),(mid+1.18,L)) if mid is not None else ((0.,L),)
        for low,high in gaps:
            n=max(1,round((high-low)/3.377))
            for j in range(n):
                c=low+(j+.5)*(high-low)/n
                z=s.grade(*P(c,.469,0.).xy)
                if i==0 and (c<17 or c>56):
                    B(walls,c,.047,(88.113+z)*.5,(high-low)/n-.011,.106,88.608-z,shades[1])
                else:
                    s.window(views,B,c,.079,(high-low)/n-.061,z+.057,88.071,2,char,z+2.573)
        if mid is not None:
            z=s.grade(*P(mid,.211,0.).xy)
            s.window(views,B,mid,.129,2.284,z+.024,87.934,2,char,z+2.483)
            for d in (-.134,.134):B(trim,mid+d,.247,z+1.112,.033,.07,.776,s.enamel)
            if i==2:s.lettering(word,'Brock Commons South',P(mid,.239,z+2.812),R,1.985,s.opal)
            s.stats['shop_doors']+=2
    # Deep red folded portal at the west food-service entry.
    def facets(a,b,n,opening=False):
        L,P,B,R=s.edge(a,b)
        for j in range(n):
            for k in range(8):
                if opening and j in (1,2,3,4) and k<4:continue
                u,v=j*L/n+.005,(j+1)*L/n-.005
                z=83.096+k*.734
                points=(P(u,.016,z),P(v,.016,z),P(v,.016,z+.728),P(u,.016,z+.728),
                        P((u+v)*.5,.173,z+.364))
                for t in range(4):
                    fold.add(points,[(t,(t+1)%4,4)],red[(t+j+k)%4])
    facets((149.461,135.336),(141.093,135.336),12,True)
    for a,b in (((141.093,135.336),(141.095,133.432)),((149.46,133.406),(149.461,135.336))):
        facets(a,b,3)
    fold.box((145.279,134.348,88.992),(8.397,1.973,.143),red[0])
    # Keep x147.37 on the GIS arrival line clear for the exterior approach.
    for x,w in ((143.531,4.867),(149.11,.689)):
        ground.box((x,134.381,84.548),(w,1.894,2.939),red[0])
        s.proxy('Folded portal edge',(x,134.381,84.548),(w,1.894,2.939))
    ground.box((147.37,134.381,86.111),(2.812,1.894,.163),red[0])
    for x0,x1 in ((134.083,141.063),(141.085,149.53),(149.546,162.753),
                  (162.861,174.917),(175.017,212.967)):
        y0=135.49 if x0<142 else (134.88 if x0<175 else 133.565)
        s.strip(ground,x0,x1,y0,140.611,max(2,round((x1-x0)/1.109)),5,pave,band)
    for j in range(6):
        y=116.846+j*1.337
        x=131.286
        z=s.grade(x,y)
        pts=[(x-.431,y,z-.171)]+[(x-.431*cos(t*pi/12),y,z+.464+.431*sin(t*pi/12))
                                 for t in range(13)]+[(x+.431,y,z-.171)]
        for a,b in zip(pts,pts[1:]):trim.stem(a,b,.026,.026,s.al,8)
        s.proxy('Cycle hoop',(x,y,z+.437),(.906,.079,.924))
    for j in range(3):
        x,y=131.617,126.504+2.623*j
        z=s.grade(x,y)
        seats.stem((x,y,z-.053),(x,y,z+.746),.063,.054,char,8)
        seats.stem((x,y,z+.746),(x,y,z+.791),.558,.557,amber,16)
        for side in (-1.,1.):
            seats.box((x+.776*side,y,z+.464),(.399,.447,.042),amber)
            seats.box((x+.96*side,y,z+.677),(.039,.445,.428),amber)
            for k in (-1.,1.):
                seats.box((x+.778*side,y+.198*k,z+.193),(.032,.034,.557),char)
        s.proxy('Bistro set',(x,y,z+.331),(1.957,.746,.711))
    for title,f in (('Mottled panels',walls),('Fins and caps',trim),('Vertical windows',glass),
                   ('Window frames',frame),('Mechanical roof',roof),('Reveals and soffits',metal),
                   ('Folded red entrance',fold),('Public approach',ground),('Address',word),
                   ('Terrace and café seats',seats)):s.put(title,f)
    s.view('BrockSouthEntry',132.863,140.264,(146.985,134.684,89.237),23.)
    s.view('BrockSouthGreen',181.784,142.844,(168.91,134.717,94.377),21.)
    return s.finish()
