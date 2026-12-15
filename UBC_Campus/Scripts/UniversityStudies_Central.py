"""Central at UBC, 6015 University Boulevard · production pending testing."""
from math import cos,sin,pi
from UniversityStudies_Focal import Boulevard,SCANS


# Unit axes follow the long 74.981 m sill, with origin at Garden
# (318.050,-320.528). The north and east walls each have their own turn.
PLAN=((62.859,23.654),(61.564,28.275),(29.853,19.181),(12.22,18.735),
      (12.223,17.744),(11.306,17.741),(11.267,19.16),(7.95,19.306),
      (7.97,13.87),(7.129,14.022),(7.026,12.752),(-.081,12.977),
      (0.,0.),(74.981,0.),(74.794,11.045),(69.807,11.027),(69.232,13.01),
      (71.432,13.633),(68.166,25.159))
DOORS=((13.783,1.656),(23.629,.858),(33.659,.85),(42.038,.647),(70.48,15.365),
       (67.703,19.981),(64.511,22.806),(31.874,22.408),(46.372,.64),(23.117,18.774),
       (6.255,12.161),(65.972,.438),(5.395,6.831),(54.069,1.763),(73.686,8.685),
       (68.994,11.897))


def build(scene):
    from Maquette import Form
    from mathutils import Vector,Matrix
    s=Boulevard(scene,'Central','188 | University Boulevard · Central','CentralBlvd',
                'VBL10356',(318.05,-320.528),(.96252935,-.27117753))
    s.col['sources']='UBCV CNTL and entrances 0–15, VBST10440, RWA, UBC DP14027, Wesbrook Properties'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    shell,metal,glass,screen,brick,roof,signs,canopy=(Form() for _ in range(8))
    views=(metal,glass)
    rails=(metal,screen)
    base=93.511
    rise=3.079
    cap=base+4*rise
    eave=108.921
    # Inset commercial walls, open west corner and two-storey shops
    # beneath the residential ends. The lobby remains set back.
    retail=((5.473,1.666),(18.219,1.666),(18.219,.876),(38.671,.876),(38.671,.686),
            (50.423,.686),(50.423,1.842),(56.792,1.842),(56.792,.512),(73.768,.512),
            (73.687,10.582),(69.563,10.622),PLAN[16],(70.652,13.393),(67.271,24.764),
            PLAN[0],PLAN[1],PLAN[2],PLAN[3],PLAN[4],PLAN[5],PLAN[6],PLAN[7],
            (7.933,12.456),(5.473,12.456))
    s.shell('Shopfront base',retail,86.093,base,s.shade,cast,cast)
    s.shell('West cafe clerestory',((5.473,1.666),(9.628,1.666),(9.628,12.456),(5.473,12.456)),
            base,96.19,s.shade,cast,cast)
    s.shell('East cafe clerestory',((68.024,.512),(73.768,.512),(73.687,10.582),(68.024,10.582)),
            base,96.19,s.shade,cast,cast)
    north=PLAN[:11]
    apartments=north+((9.642,12.685),(9.642,.221),(50.423,.221),(50.423,1.871),
                      (56.792,1.871),(56.792,.221),(67.963,.221),(67.963,10.949))+PLAN[15:]
    s.shell('Apartment bars',apartments,base,cap,mortar,white,cedar)
    s.shell('Recessed terrace level',north+((9.642,12.685),(9.642,1.886),(67.963,1.886),
                                           (67.963,10.949))+PLAN[15:],
            cap,eave,pearl,cast,white)
    for label,ring in (('DownLow projection',PLAN[11:13]+((9.642,0.),(9.642,12.685))),
                       ('JJ Bean projection',((67.963,0.),PLAN[13],PLAN[14],(67.963,10.949)))):
        s.shell(label,ring,96.19,eave,pearl,cast,cedar)
    # Large framed recesses in the pale brick elevation. Keep the
    # top storey behind the continuous parapet.
    def south(x0,x1,n,small=False):
        length,P,B,R=s.edge((x0,.221),(x1,.221))
        pitch=length/n
        def clad(a,b,z0,z1):
            if b-a<.012:return
            B(shell,(a+b)*.5,.108,(z0+z1)*.5,b-a,.227,z1-z0,mortar)
            s.brick(brick,P,a,b,.227,z0,z1,(white,pearl,pearl))
        for i in range(n):
            w=1.986 if small else 2.794
            c=(i+.5)*pitch
            for j in range(4):
                z=base+j*rise
                if j==0 and small:
                    if i==0:clad(0,4.024,z,z+rise)
                    else:
                        s.window(views,B,c,.117,pitch-.109,z+.758,z+2.692,4,s.enamel,z+1.317)
                        clad(i*pitch,(i+1)*pitch,z,z+.716)
                        clad(i*pitch,(i+1)*pitch,z+2.748,z+rise)
                    continue
                clad(i*pitch,(i+1)*pitch,z,z+.528)
                clad(i*pitch,(i+1)*pitch,z+2.656,z+rise)
                clad(i*pitch,c-w*.5,z+.528,z+2.656)
                clad(c+w*.5,(i+1)*pitch,z+.528,z+2.656)
                s.window(views,B,c,.099,w-.123,z+.589,z+2.591,2 if small else 3,s.zinc,z+1.421)
                B(metal,c,.237,z+2.671,w+.109,.362,.043,s.dark)
                B(metal,c,.214,z+.503,w+.116,.289,.041,s.al)
                for side in (-1,1):
                    B(shell,c+side*(w*.5-.032),.185,z+1.586,.062,.222,2.127,s.carbon)
                if not small:B(metal,c+.871,.179,z+1.084,.736,.081,.053,s.zinc)
            s.window(views,B,c,-1.543,pitch-.714,cap+.087,eave-.326,3,s.al)
            B(shell,c-pitch*.5,-.867,cap+.419,.143,2.079,.896,white)
        B(shell,length*.5,.081,cap+.427,length,.302,.867,white)
        B(metal,length*.5,.078,cap+.881,length,.352,.052,s.al)
        s.guard(rails,P,B,.104,length-.105,-.128,cap+.494)
    south(9.642,50.423,9)
    south(56.792,67.963,3,True)
    # The centre notch marks the residential entrance. Balcony tiers
    # have partial opaque lower panels and a dark top rail.
    def bay(a,b,n,levels=4,ends=False):
        length,P,B,R=s.edge(a,b)
        for j in range(5-levels,5):
            z=base+j*rise
            s.window(views,B,length*.5,.124,length-.671,z+.156,z+2.692,n,s.zinc,z+.783)
            depth=1.113 if ends and j==4 else .481
            s.balcony(rails,P,B,R,length*.5,z+.143,length-.451,depth,cedar)
            B(screen,length*.5,depth+.014,z+.522,length-.455,.031,.667,s.grey)
            B(metal,length*.5,depth+.014,z+1.248,length-.417,.066,.048,s.dark)
    bay((50.423,1.871),(56.792,1.871),5,5)
    bay((0.,0.),(9.642,0.),7,4,True)
    bay((67.963,0.),PLAN[13],5,4,True)
    # Vertical stair curtain at the northwest return. The diagonal
    # linework is an opaque exterior graphic behind the reflections.
    for a,b in ((7,8),(6,7),(8,9),(5,6)):
        length,P,B,R=s.edge(PLAN[a],PLAN[b])
        for j in range(6):
            z=base+(j-1)*rise
            s.window(views,B,length*.5,.133,length-.096,z+.036,z+rise-.052,
                     max(1,round(length/1.076)),s.zinc)
            if a==7:
                for k in range(2):
                    z0=z+k*rise*.5
                    u,v=(.118,length-.116) if k==0 else (length-.116,.118)
                    metal.stem(P(u,.189,z0+.047),P(v,.189,z0+rise*.5),.063,.063,s.zinc)
                B(metal,length*.5,.196,z+rise-.053,length,.102,.096,s.al)
    for a,b,n in ((1,2,9),(2,3,5),(17,18,3)):
        length,P,B,R=s.edge(PLAN[a],PLAN[b])
        pitch=length/n
        for j in range(5):
            z=base+j*rise
            B(shell,length*.5,.031,z+rise*.5,length,.103,rise-.013,pearl)
            B(metal,length*.5,.089,z+.062,length,.041,.024,mortar)
            for i in range(n):
                c=(i+.5)*pitch
                w=pitch*(.697 if i%3==0 or a==2 else .479)
                s.window(views,B,c,.151,w,z+.544,z+2.62,3 if w>2.24 else 2,s.zinc,z+1.214)
                B(metal,c+w*.5+.217,.197,z+2.331,.092,.173,.128,s.dark)
                if a==1 and i in (0,4,8) and j==4:
                    s.balcony(rails,P,B,R,c,z+.132,pitch-.342,1.174,cedar)
    for a,b in ((11,12),(13,14)):
        length,P,B,R=s.edge(PLAN[a],PLAN[b])
        for j in range(1,5):
            z=base+j*rise
            B(shell,length*.5,.091,z+1.309,length,.219,3.061,pearl)
            for c,w in ((.125,1.079),(.774,2.44)):
                s.window(views,B,c*length,.256,w,z+.217,z+2.824,2,s.zinc,z+.881)
            c=.774*length
            s.balcony(rails,P,B,R,c,z+.128,2.646,1.758 if j==4 else .528,teak)
            for i in range(3):
                B(shell,.452*length+(i-1)*1.118,.281,z+1.383,1.109,.203,3.064,
                  white if a==11 else s.grey)
        if a==13:
            for i in range(27):
                B(screen,.452*length-1.629+i*.126,.431,102.297,.059,.139,12.803,s.zinc)
    # Main roof and faceted north return. Set the clerestory under
    # a cedar soffit, with separate dark mechanical screens above.
    roof_ring=((-.923,-1.311),(76.098,-1.311),(76.062,12.021),(72.601,12.019),
               (68.933,26.273),(63.787,24.953),(62.327,29.424),(29.644,20.053),
               (7.073,20.101),(6.758,14.126),(-.934,14.086))
    s.shell('Overhanging roof',roof_ring,eave-.095,eave+.098,s.al,pearl,cedar)
    for a,b in zip(roof_ring,roof_ring[1:]+roof_ring[:1]):
        length,P,B,R=s.edge(a,b)
        for z,d in ((eave+.124,.029),(eave+.189,.114)):
            B(roof,length*.5,.036,z,length+.079,.204,d,s.al)
    for x,y,w,t in ((20.419,13.712,13.141,3.551),(50.191,14.109,22.443,5.396)):
        for side in (-1,1):
            roof.box((x,y+side*t*.5,109.497),(w,.082,.826),s.dark)
            roof.box((x+side*w*.5,y,109.497),(.082,t,.826),s.dark)
        roof.box((x-w*.172,y,109.853),(3.827,3.641,1.664),white)
        roof.box((x-w*.172,y,110.751),(3.971,3.797,.142),s.al)
        for j in range(4):
            u=x+1.113+j*1.217
            roof.box((u,y,109.484),(.892,.977,.789),s.grey)
            roof.stem((u,y,109.834),(u,y,109.973),.342,.382,s.zinc,12)
    _commercial(s,shell,metal,glass,screen,signs,canopy)
    for name,f in (('Limestone frames',shell),('Frame metal',metal),('Daylight glazing',glass),
                   ('Guards and fins',screen),('Pale brickwork',brick),('Roof plant',roof),
                   ('Store lettering',signs),('Shop canopies',canopy)):
        s.put(name,f)
    s.view('CentralPlaza',-10.024,4.449,(5.316,5.969,96.038),16.8)
    s.view('CentralBoulevard',56.672,-23.694,(37.963,.661,97.215),19.91)
    s.view('CentralLane',25.637,32.105,(12.726,17.669,97.387),18.659)
    return s.finish()


def _commercial(s,wall,trim,glass,guard,signs,canopy):
    from Maquette import Form
    from mathutils import Vector
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    fixtures,seating,paving=(Form() for _ in range(3))
    teal=s.paint('Cafe seating',(.018,.324,.468),.329,.282)
    navy=s.paint('Coffee sign',(.014,.174,.641),.367,.261)
    def storefront(a,b,top=93.426,awning=True,service=False):
        length,P,B,R=s.edge(a,b)
        n=max(1,round(length/1.521))
        pitch=length/n
        for j in range(n):
            u=(j+.5)*pitch
            g=s.grade(*P(u,.226,0).xy)
            B(wall,u,.092,g+.048,pitch,.243,.281,cast)
            if service:
                B(wall,u,.117,(g+top)*.5,pitch-.012,.243,top-g,pearl)
                for i in range(8):B(trim,u,.271,top-.891+.084*i,pitch-.031,.086,.041,s.zinc)
                continue
            s.window((trim,glass),B,u,.145,pitch-.031,g+.204,top-.118,1,s.enamel,g+2.784)
            B(trim,u,.193,g+.639,pitch,.084,.053,s.al)
            if top>95.:
                for h in range(5):
                    B(trim,u,.226,top-.542-.294*h,pitch,.256,.082,s.enamel)
            if awning:
                B(guard,u,.961,92.531,pitch-.023,1.814,.024,s.clear)
                B(canopy,u-pitch*.5,.961,92.439,.083,1.847,.175,s.zinc)
                B(canopy,u,1.867,92.479,pitch,.074,.125,s.zinc)
                B(canopy,u,.806,92.462,.131,.162,.053,s.opal)
    for a,b in (((5.473,1.666),(9.642,1.666)),((5.473,12.456),(5.473,1.666)),
                ((68.021,.512),(73.768,.512)),((73.768,.512),(73.687,10.582))):
        storefront(a,b,96.126,False)
    for a,b in (((9.642,1.666),(18.219,1.666)),((18.219,.876),(38.671,.876)),
                ((38.671,.686),(50.423,.686)),((50.423,1.842),(56.792,1.842)),
                ((56.792,.512),(68.021,.512)),((70.652,13.393),(67.271,24.764)),
                (PLAN[2],PLAN[3]),(PLAN[1],PLAN[2])):
        storefront(a,b,service=a==PLAN[1])
    # Sixteen surveyed single-leaf positions. Use the current UBC
    # points where possible and a shallow return at recessed exits.
    for i,(x,y) in enumerate(DOORS):
        if i in (10,12):vec=(0,-1)
        elif i in (4,5,6,15):vec=(-.272,.962)
        elif i==14:vec=(0,1)
        elif i in (7,9):vec=(-.962,-.272) if i==7 else (-1,0)
        else:vec=(1,0)
        _,P,B,R=s.edge((x,y),(x+vec[0],y+vec[1]))
        g=s.grade(x,y)+.036
        offset={4:.063,5:-.949,6:-.223,7:-1.833,10:.833,14:-.116,15:-.31}.get(i,0.)
        B(trim,0,offset+.188,g+1.284,1.237,.241,2.647,s.shade)
        if i in (4,6,7,15):B(trim,0,offset+.328,g+1.212,1.039,.064,2.388,s.grey)
        else:s.window((trim,glass),B,0,offset+.329,1.003,g+.111,g+2.489,1,s.enamel,g+.917)
        for u in (-.538,.538):
            B(trim,u,offset+.381,g+1.254,.082,.131,2.498,s.al)
        for h in (.769,1.367):
            trim.stem(P(.338,offset+.401,g+h),P(.338,offset+.522,g+h),.019,.019,s.al)
        trim.stem(P(.338,offset+.52,g+.679),P(.338,offset+.52,g+1.416),.023,.023,s.al)
        if i==13:
            B(canopy,0,.893,g+2.867,4.518,2.181,.138,white)
            B(trim,0,.397,g+2.623,1.345,.086,.213,s.dark)
            s.lettering(signs,'6015',P(0,.449,g+2.616),R,.611,s.opal)
        s.proxy('Door '+str(i),P(0,offset+.211,g+1.279),(1.149,.313,2.537),R)
        s.stats['shop_doors']+=1
    for a,b,name,w,z,k in (
            ((5.473,9.841),(5.473,8.841),'DOWNLOW CHICKEN',3.56,94.762,s.opal),
            ((16.113,1.666),(17.113,1.666),'CHIPOTLE',3.307,91.791,s.opal),
            ((26.672,.876),(27.672,.876),"UNCLE FATIH'S PIZZA",4.699,91.853,s.opal),
            ((44.671,.686),(45.671,.686),'HUNGRY ZUS',3.423,91.953,s.opal),
            ((73.72,3.343),(73.72,4.343),'JJBean',2.699,95.047,navy),
            ((69.834,16.267),(69.562,17.229),'rain or shine',2.133,92.131,s.dark),
            ((24.225,19.034),(23.225,19.034),"ROSIE'S BURGERS",4.213,91.847,s.scarlet)):
        _,P,B,R=s.edge(a,b)
        if name!='JJBean':
            B(canopy,0,.328,z,w+.476,.191,.683,white if k!=s.opal else s.dark)
        s.lettering(signs,name,P(0,.457,z),R,w,k)
    for x,y in ((1.239,1.489),(1.903,1.489),(1.197,11.283),(1.861,11.283),
                (72.851,.819),(73.535,.819),(73.517,9.621)):
        g=s.grade(x,y)
        fixtures.stem((x,y,g-.123),(x,y,96.222),.273,.273,pearl,16)
        s.proxy('Cafe column',(x,y,(96.222+g)*.5),(.549,.549,96.222-g))
    for x in (2.61,4.03,72.21):
        for i in range(5):
            fixtures.stem((x,2.183+i*1.814,96.144),(x,2.183+i*1.814,96.199),.094,.092,s.opal,10)
    for i in range(4):
        x=1.611+(i%2)*2.408
        y=3.06+(i//2)*4.211
        z=s.grade(x,y)
        seating.box((x,y,z+.765),(1.523,.809,.094),teak)
        for k in (-1,1):
            seating.box((x,y+k*.693,z+.479),(1.526,.389,.081),cedar)
            for j in (-1,1):
                seating.box((x+k*.521,y+j*.334,z+.347),(.084,.093,.754),s.dark)
        s.proxy('Patio table',(x,y,z+.392),(1.524,1.764,.792))
    for a,b in (((-.97,-1.538),(6.291,-1.538)),((-.97,9.832),(-.97,-1.538))):
        length,P,B,R=s.edge(a,b)
        h=s.grade(*a)
        for j in range(7):
            B(seating,length*.5,0,h+.129+.136*j,length,.123,.092,s.dark)
        for i in range(6):
            c=i*length/5
            B(seating,c,0,h+.362,.113,.112,1.218,s.zinc)
        s.proxy('Slatted patio',P(length*.5,0,h+.467),(length,.132,.963),R)
    for x in (60.019,62.798,69.266,72.218):
        y=-1.209
        g=s.grade(x,y)
        seating.box((x,y,g+.771),(.76,.742,.036),white)
        seating.stem((x,y,g-.076),(x,y,g+.77),.064,.064,s.zinc)
        seating.stem((x,y,g-.048),(x,y,g+.066),.292,.292,s.zinc)
        for side in (-1,1):
            u=x+side*.684
            seating.box((u,y,g+.471),(.412,.438,.041),teal)
            seating.box((u+side*.18,y,g+.689),(.039,.437,.408),teal)
            for a in (-.18,.18):
                for b in (-.181,.181):
                    seating.stem((u+a,y+b,g-.045),(u+a,y+b,g+.472),.015,.015,teal,6)
        s.proxy('Blue cafe set',(x,y,g+.411),(1.853,.735,.811))
    for x in (9.296,30.537,55.223,62.169):
        y=-3.087
        g=s.grade(x,y)
        fixtures.box((x,y,g+.162),(2.977,.529,.588),cast)
        for j in range(5):fixtures.box((x,y-.201+j*.101,g+.485),(2.573,.088,.063),teak)
        s.proxy('Seat wall',(x,y,g+.249),(2.977,.529,.503))
    for x0,n in ((18.117,3),(24.613,5),(46.224,4),(67.081,5)):
        for i in range(n):
            x,y=x0+i*.895,-3.739
            g=s.grade(x,y)
            def q(j):return (x,y+.284*cos(j*pi/8),g+.588+.284*sin(j*pi/8))
            for j in range(8):fixtures.stem(q(j),q(j+1),.026,.026,s.al)
            for j in (0,8):
                u,v,z=q(j)
                fixtures.stem((u,v,g-.083),(u,v,z),.026,.026,s.al)
            s.proxy('Cycle hoop',(x,y,g+.425),(.057,.623,.853))
    s.strip(paving,.121,74.892,-4.02,-.051,116,7,pave,band)
    s.strip(paving,-3.479,5.371,.021,12.319,14,20,pave,band)
    s.strip(paving,75.019,78.416,-.035,10.876,5,16,pave,band)
    s.stats['paving_panels']=len(paving.v)//8
    s.put('Patio furniture',seating)
    s.put('Hoops columns and seat walls',fixtures)
    s.put('University Boulevard walk',paving)
