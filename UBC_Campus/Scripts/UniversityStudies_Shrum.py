"""Gordon B. Shrum Building · University Boulevard. Pending testing."""
from math import atan2,hypot,pi,cos,sin
from UniversityStudies_Focal import Boulevard,SCANS


PLAN=((321.85,-392.956),(321.85,-422.975),(341.554,-423.173),(345.587,-408.097),
      (345.786,-394.939),(350.414,-386.904),(346.181,-385.655),(345.915,-368.694),
      (292.95,-354.378),(282.573,-372.119),(277.738,-371.115),
      (277.701,-380.041),(270.361,-392.6))
NORTH=(PLAN[7],PLAN[8])


def build(scene):
    from Maquette import Form
    from mathutils import Matrix,Vector
    s=Boulevard(scene,'Shrum','218 | University Boulevard · Gordon B. Shrum Building',
                'ShrumMall','VBL10444',(0.,0.),(1.,0.))
    s.col['sources']='UBCV SHRM · DP21003 · Michael Elkin Photography for UBC · UBC Properties Trust'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    pale=s.paint('White powder coat',(.759,.754,.739),.365,.228)
    zinc=s.paint('Blue anodized',(.197,.237,.264),.361,.541)
    sky=s.paint('Blue green frit',(.167,.321,.334),.33,.194)
    bronze=s.paint('Planted terrace',(.417,.234,.09),.779,.021)
    sedum=[s.paint('Sedum '+str(i),c,.738,.047) for i,c in enumerate(
        ((.433,.127,.039),(.322,.191,.077),(.313,.251,.087),(.209,.214,.06),(.24,.277,.113)))]
    glass,trim,fins,shade,plants,roof,doors,letters,walk,rails=(Form() for _ in range(10))
    views=trim,glass
    # An occupied rear terrace sits below the folded white laboratory
    # frontage. The west and east short glazed stair returns project
    # through the two angled side planes.
    deck=94.174
    soffit=93.211
    top=112.628
    end=(345.571,-392.963)
    rear=(345.587,-408.097)
    lab=(PLAN[0],rear)+PLAN[4:]
    ground=((321.173,-391.417),(322.258,-422.443),(341.128,-422.607),(345.211,-407.956),
            (345.362,-394.813),(349.006,-387.539),(345.277,-386.672),(345.114,-369.441),
            (293.574,-355.234),(282.946,-373.028),(278.292,-372.606),
            (278.337,-380.083),(271.679,-391.212))
    s.shell('Inset public level',ground,85.392,soffit,s.shade,cast,white)
    s.shell('Landscaped lower roof',PLAN[:4],soffit,deck,white,bronze,white)
    s.shell('Research wings',lab,soffit,top,s.grey,pearl,white)
    # Curve of the south garden is contained by the low surveyed
    # projection. The triangular light well separates the two roofs.
    for i in range(3):
        l,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        B(roof,l*.5,-.127,deck+.143,l,.343,.401,white)
        B(roof,l*.5,-.126,deck+.382,l,.394,.071,s.al)
        B(shade,l*.5,.103,soffit+.139,l,.314,.211,mortar)
        if i!=1:s.guard((trim,shade),P,B,.172,l-.172,-.179,deck+.397)
    a=Vector((322.471,-394.211,deck+.022))
    b=Vector((322.479,-422.349,deck+.022))
    c=Vector((340.813,-422.519,deck+.022))
    d=Vector((344.651,-408.443,deck+.022))
    for j in range(15):
        for k in range(14):
            def p(u,v):return (a*(1-u)+d*u)*(1-v)+(b*(1-u)+c*u)*v
            u0,u1=j/15,(j+1)/15
            v0,v1=k/14,(k+1)/14
            points=[p(u,v) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
            near_light=k<2 and j<11
            m=s.grey if near_light else s.rng.choice(sedum)
            plants.add(points,[(3,2,1,0)],m)
            if not near_light:
                for t in range(5):
                    x=p(s.rng.uniform(u0,u1),s.rng.uniform(v0,v1))
                    plants.crown(x,(.217,.161,s.rng.uniform(.039,.142)),s.rng.choice(sedum),s.rng,1)
    # Long greenish public curtain and a continuous canopy. The
    # vertical blades are angled, with a reversal across the middle.
    length,P,B,R=s.edge(*NORTH)
    count=68
    pitch=length/count
    for j in range(4):
        z=soffit+j*4.822
        s.window(views,B,length*.5,.146,length-.164,z+.089,z+4.649,count,zinc,z+3.596)
        B(trim,length*.5,.214,z+.074,length,.183,.239,s.enamel)
        B(trim,length*.5,.161,z+4.773,length,.123,.157,s.grey)
    for i in range(count+1):
        c=i*pitch
        angle=(.292+.28*abs(2*i/count-1))*(-1 if i<count*.5 else 1)
        T=R@Matrix.Rotation(angle,3,'Z')
        for j in range(4):
            z=soffit+j*4.822
            fins.box(P(c,.397,z+2.398),(.064,.599,4.774),pale,T)
        B(fins,c,.374,soffit+.013,.091,.574,.085,s.al)
    B(fins,length*.5,.256,top+.058,length+.112,.843,.186,s.enamel)
    for i in range(61):
        c=(i+.5)*length/61
        angle=R@Matrix.Rotation(.128,3,'X')
        shade.box(P(c,2.119,92.569),(length/61-.017,5.183,.026),s.clear,angle)
        fins.box(P(c,2.119,92.537),(.084,5.241,.131),pale,angle)
        if i%3==0:
            fins.stem(P(c,.152,93.314),P(c,4.26,92.303),.019,.019,s.al)
            B(doors,c,.384,92.706,.127,.151,.063,s.opal)
    for v,h in ((4.727,92.208),(.106,92.828)):
        B(fins,length*.5,v,h,length+.103,.123,.179,pale)
    # A light screened plant box sits well back from each corner.
    B(roof,length*.5,-14.671,115.504,41.061,23.309,5.883,mortar)
    B(roof,length*.5,-14.677,118.512,41.401,23.639,.251,pearl)
    for j in range(78):
        c=length*.5-20.194+j*.524
        B(roof,c,-2.836,115.508,.064,.406,5.812,s.enamel)
    for h in (112.977,114.728,116.496,118.274):
        B(roof,length*.5,-2.771,h,41.167,.166,.099,pale)
    for c,n in ((17.477,3),(34.228,2)):
        B(roof,c,-11.438,119.343,n*1.984,3.442,1.457,s.grey)
        for i in range(n):
            u=c+(i+.5-.5*n)*1.821
            for z0,z1,r0,r1 in ((119.391,120.996,.591,.634),(120.996,121.227,.708,.708),
                                (121.227,123.021,.624,.332)):
                roof.stem(P(u,-11.478,z0),P(u,-11.478,z1),r0,r1,s.enamel,14)
            for sign in (-1,1):
                B(roof,u,-11.478+.596*sign,120.293,.134,.167,1.871,s.zinc)
    for i in range(4):
        u,v=37.084+2.594*(i%2),-18.864-2.593*(i//2)
        B(roof,u,v,118.947,2.377,2.377,.716,s.enamel)
        roof.stem(P(u,v,119.267),P(u,v,119.474),.919,.913,s.zinc,16)
        roof.stem(P(u,v,119.467),P(u,v,119.488),.862,.862,s.dark,16)
    # White folded spandrels cant above south and west glazing.
    def return_wall(a,b,n,stair=False):
        l,Q,A,T=s.edge(a,b)
        for j in range(4):
            z=soffit+j*4.822
            if stair:
                s.window(views,A,l*.5,.155,l-.111,z+.083,z+4.701,n,zinc,z+2.472)
                for i in range(n+1):
                    A(fins,i*l/n,.325,z+2.398,.087,.461,4.774,pale)
            else:
                s.window(views,A,l*.5,.146,l-.103,z+.246,z+2.635,n,s.al,z+1.946)
                A(trim,l*.5,.259,z+.165,l,.327,.231,white)
                A(trim,l*.5,.172,z+3.561,l,.413,2.002,pearl)
                for i in range(n):
                    u=(i+.5)*l/n
                    A(fins,u,.448,z+3.607,l/n-.013,.197,1.957,white if i%6 else pearl)
                    A(fins,u,.436,z+2.581,l/n-.016,.623,.147,s.enamel)
                    A(fins,u-l/n*.5,.222,z+1.519,.059,.271,2.207,pale)
        A(roof,l*.5,.114,top+.061,l+.116,.853,.223,white)
    for i,n,stair in ((3,8,False),(4,6,True),(5,3,True),(6,11,True),
                      (8,13,False),(9,3,True),(10,6,True),(11,9,False)):
        return_wall(PLAN[i],PLAN[i+1],n,stair)
    return_wall(PLAN[12],PLAN[0],31)
    return_wall(PLAN[0],rear,18)
    for a,b in zip(ground,ground[1:]+ground[:1]):
        l,Q,A,T=s.edge(a,b)
        n=max(2,round(l/1.378))
        for i in range(n):
            u=l*(i+.5)/n
            g=s.grade(*Q(u,.166,0).xy)
            A(trim,u,.093,g-.137,l/n,.266,.479,cast)
            s.window(views,A,u,.147,l/n-.041,g+.114,soffit-.087,1,zinc,g+2.536)
    for row,x,y,a,b in ((32,295.03,-355.46,7,8),(18,320.55,-391.91,12,0),
                        (30,279.31,-372.76,9,10),(31,348.34,-387.55,5,6)):
        delta=Vector(PLAN[b])-Vector(PLAN[a])
        _,Q,A,T=s.edge((x,y),(x+delta.x,y+delta.y))
        g=s.grade(x,y)+.034
        A(doors,0,.319,g+1.312,1.333,.221,2.671,s.dark)
        s.window(views,A,0,.451,1.123,g+.082,g+2.527,1,s.enamel,g+1.041)
        for h in (.831,1.361):
            doors.stem(Q(.366,.493,g+h),Q(.366,.611,g+h),.021,.021,s.al)
        doors.stem(Q(.366,.614,g+.751),Q(.366,.614,g+1.432),.022,.022,s.al)
        s.proxy('Door '+str(row),Q(0,.349,g+1.279),(1.285,.323,2.553),T)
        if row==32:
            A(doors,-1.633,.393,g+2.961,4.217,.114,.367,s.dark)
            s.lettering(letters,'Gordon B. Shrum Building',Q(-1.633,.459,g+2.956),T,3.863,s.opal)
    # Paved north apron and sloped garden routes 2097, 2098 and
    # 2103. Keep grades tied to the exterior terrain throughout.
    def pavement(a,b,width,rows,cols,edge=False):
        l,Q,A,T=s.edge(a,b)
        for i in range(cols):
            for j in range(rows):
                pts=[]
                for u,v in ((0,0),(1,0),(1,1),(0,1)):
                    c=(i+u+.005*(1-2*u))*l/cols
                    d=width*(.5-(j+v+.005*(1-2*v))/rows)
                    x,y=Q(c,d,0).xy
                    pts.append((x,y,s.grade(x,y)+.019))
                walk.add(pts,[(0,1,2),(0,2,3)],pave if i%7 else band)
        if edge:
            n=max(1,round(l/1.543))
            for i in range(n):
                p0,p1=(Q(l*k/n,width*.5,0) for k in (i,i+1))
                p0.z,p1.z=s.grade(*p0.xy),s.grade(*p1.xy)
                rails.stem(p0-Vector((0,0,.087)),p0+Vector((0,0,.928)),.023,.023,s.al)
                for h in (.091,.927):
                    rails.stem(p0+Vector((0,0,h)),p1+Vector((0,0,h)),.027,.027,s.al)
                if i==n-1:rails.stem(p1-Vector((0,0,.084)),p1+Vector((0,0,.927)),.023,.023,s.al)
    pavement(tuple(P(.127,2.886,0).xy),tuple(P(length-.147,2.886,0).xy),5.452,6,53)
    pavement((319.364,-431.625),(319.954,-394.411),1.868,2,31,True)
    pavement((319.947,-394.323),(269.691,-394.359),2.103,2,41,True)
    pavement((348.332,-385.683),(348.301,-370.029),1.994,2,13)
    pavement((279.217,-372.752),(275.849,-371.624),1.753,2,3)
    _flights(s,rails,cast,pave,band)
    for name,f in (('Finned curtain',glass),('Bands and mullions',trim),
                   ('Folded aluminium blades',fins),('Glass canopy and guard',shade),
                   ('Roof terrace planting',plants),('Screen and stacks',roof),
                   ('Public doors',doors),('Name',letters),('Approach paving',walk)):
        s.put(name,f)
    s.put('Garden rails',rails,True)
    s.view('ShrumBoulevard',320.651,-341.468,(320.836,-361.632,99.285),18.766)
    s.view('ShrumLane',355.743,-402.815,(343.485,-389.716,99.047),20.056)
    s.view('ShrumWest',268.608,-365.016,(283.486,-373.021,98.036),17.953)
    return s.finish()


def _flights(s,rails,cast,pave,band):
    from Maquette import Form
    from mathutils import Matrix,Vector
    stair=Form()
    s.stats['treads']=0
    # Each route spans a short flight plus its approaches. Infer
    # the rise from the two terrain contacts. Leave the walking
    # surface continuous under the visible risers.
    for x,y0,y1,w in ((314.11,-399.639,-395.591,2.379),(269.703,-407.849,-395.529,2.031)):
        z0=s.grade(x,y0)+.022
        z1=s.grade(x,y1)+.022
        count=max(2,round(abs(z1-z0)/.139))
        pitch=(y1-y0)/count
        for i in range(count):
            y=y0+(i+.5)*pitch
            z=z0+(i+.5)*(z1-z0)/count+.021
            stair.box((x,y,z-.178),(w,pitch,.356),pave if i%3 else cast)
            stair.box((x,y-.5*pitch+.034,z+.002),(w-.063,.048,.004),band)
        M=Matrix.Rotation(atan2(z1-z0,y1-y0),3,'X')
        p=Vector((x,(y0+y1)*.5,(z0+z1)*.5+.018))+M@Vector((0,0,-.126))
        s.proxy('Garden stair contact',p,(w,hypot(y1-y0,z1-z0),.252),M)
        for side in (-1,1):
            u=x+side*(w*.5-.086)
            n=max(2,round((y1-y0)/1.429))
            for i in range(n+1):
                v=y0+(y1-y0)*i/n
                z=z0+(z1-z0)*i/n
                rails.stem((u,v,z-.112),(u,v,z+.922),.026,.026,s.al)
            rails.stem((u,y0,z0+.924),(u,y1,z1+.924),.028,.028,s.al)
        s.stats['treads']+=count
    s.put('Rear garden steps',stair)
