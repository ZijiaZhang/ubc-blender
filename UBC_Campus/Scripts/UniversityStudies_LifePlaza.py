"""Life south plaza over the old SUB extension. Production pending testing."""
from UniversityStudies_Detail import Detail,SCANS


def build(scene):
    s=Detail(scene,'Life south plaza','592 | MacInnes Field · Life frontage and terrace',
             'LifePlazaMall','VBL10248','UBCV LIFE, UBC Planning MFLD02, routes 6980 7623 1097, VBST10590')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    charcoal=s.paint('Graphite mullion',(.041,.047,.049),.391,.432)
    vinyl=s.paint('Ceramic letters',(.802,.817,.801),.548,.021)
    sun=s.paint('Faded cedar',(.442,.258,.104),.588,.017)
    s.stats.update(benches=0,plaza_units=0)
    # Existing LifeMall base edge 4. Preserve its small yaw over 41.5 m.
    # Independent framed glass stands just ahead of the modeled ribs.
    # Leave the GIS door groups and existing operating hardware clear.
    slope=.04/(266.471-224.968)
    y0=-147.599-224.968*slope
    _,P,B,R=s.edge((0.,y0),(41.503,y0+.04))
    top=90.576
    for start,end,n in ((225.117,237.115,9),(238.527,263.077,18),(264.489,266.328,2)):
        pitch=(end-start)/n
        for j in range(n):
            c=start+(j+.5)*pitch
            g=s.grade(*P(c,.314,0.).xy)
            base=min(88.296,g+.138)
            # Slight variation in plinth height allows for the sloping
            # grade. Use a single continuous head below the concrete band.
            B(s.wall,c,.179,base-.226,pitch-.008,.193,.443,cast)
            s.window(s.lights,B,c,.235,pitch-.063,base,top,1,charcoal)
            B(s.trim,c,.324,base+.561,pitch-.043,.035,.036,charcoal)
            for h in (.146,1.817):
                s.bolt(P,c-pitch*.5+.042,.319,base+h,.008)
    # Recessed lights and gravel-textured front beam. The existing
    # opening, roof, and strips over the two end bays stay in place.
    for j in range(14):
        c=224.968+(j+.5)*41.503/14
        B(s.wall,c,.215,91.067,41.503/14-.013,.362,.944,mortar if j%5 else pave)
        B(s.trim,c,.405,90.657,41.503/14-.011,.058,.068,drip)
        for offset in (-.893,.893):s.bolt(P,c+offset,.398,91.268,.015)
        if not j%2:
            B(s.trim,c,.494,90.665,.296,.333,.179,charcoal)
            s.down(P,c,.517,90.581,.088)
    B(s.trim,245.712,.368,91.506,41.473,.175,.053,cast)
    # Full-resolution UBC MFLD02 resolves the two separate words.
    # Place the gap between B and C at the mapped leaf 271.
    for word,x,w in (('U',233.365,1.681),('B',235.964,1.506),('C',239.873,1.762),
                     ('Life',246.606,5.944)):
        s.lettering(s.accents,word,P(x,.363,89.008),R,w,vinyl)
    # The panorama has an uninterrupted dark clerestory above this
    # frontage. Infill only the two ribbed returns interrupting the
    # upper LifeMall glass on side 3. Its other glass stays exposed.
    _,Q,A,S=s.edge((186.942,-152.199),(282.648,-152.264))
    for a,b,n in ((40.369,52.12,10),(74.401,81.433,6)):
        s.window(s.lights,A,.5*(a+b),.247,b-a,91.983,95.022,n,charcoal,94.263)
        for j in range(n+1):
            x=a+(b-a)*j/n
            A(s.trim,x,.333,92.156,.062,.077,.353,s.grey)
    # Two slatted benches face the open playing field. Keep the west
    # cycle hoops and approach to 271 clear. Low feet share the grade.
    for x,y in ((239.994,-151.428),(249.221,-151.408)):
        z=s.grade(x,y)+.018
        w=3.952
        for i in range(6):
            v=y-.249+.098*i
            for sign in (-1.,1.):
                u=x+sign*(w*.25+.003)
                s.wall.box((u,v,z+.461),(w*.5-.011,.091,.062),sun if i%3 else cedar)
        for j in range(4):
            s.wall.box((x,y+.319+.022*j,z+.591+.104*j),(w,.061,.089),
                       sun if j!=2 else cedar)
        for t in (-1.715,-.618,.618,1.715):
            u=x+t
            b=s.grade(u,y)
            s.trim.box((u,y,(z+.421+b)*.5),(.104,.397,z+.595-b),charcoal)
            s.trim.box((u,y,z+.399),(.142,.612,.069),charcoal)
            s.trim.box((u,y,b+.025),(.221,.456,.053),s.zinc)
            s.trim.stem((u,y+.262,z+.393),(u,y+.424,z+.969),.035,.035,charcoal,7)
            for j in range(4):
                s.accents.stem((u,y+.28+.022*j,z+.591+.104*j),
                               (u,y+.301+.022*j,z+.591+.104*j),.011,.011,s.zinc,8)
            for j in range(6):
                v=y-.249+.098*j
                s.accents.stem((u,v,z+.488),(u,v,z+.497),.008,.008,s.zinc,8)
        s.proxy('Field bench',(x,y+.042,z+.452),(w,.677,.949))
        s.stats['benches']+=1
    # The adjacent Nest panels stop at x 229.231 and the LIFE apron's
    # southern limit is -153.814. Crossing 6980/7623 branches at 1097.
    # Adapt to the existing surface at each corner without adding steps
    # or redefining the level of the historical below-grade expansion.
    def panels(x0,x1,y0,y1,n,m,turn=False):
        for i in range(n):
            for j in range(m):
                p=[]
                for du,dv in ((0,0),(1,0),(1,1),(0,1)):
                    x=x0+(x1-x0)*(i+du)/n+.005*(1-2*du)
                    y=y0+(y1-y0)*(j+dv)/m+.005*(1-2*dv)
                    p.append((x,y,s.grade(x,y)+.018))
                k=band if (i if turn else j)==0 else (mortar if (j if turn else i)%13==4 else pave)
                s.wall.add(p,[(0,1,2),(0,2,3)],k)
                s.stats['plaza_units']+=1
    panels(229.247,280.681,-160.944,-153.828,51,8)
    panels(280.697,297.718,-160.944,-151.291,17,11)
    panels(232.212,235.202,-171.012,-160.961,4,11,True)
    s.view('LifePlazaEntry',241.361,-158.962,(243.607,-147.763,89.673),26)
    s.view('LifePlazaField',281.244,-202.674,(243.773,-149.012,91.923),36)
    return s.complete()
