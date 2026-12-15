"""MacIsaac Health Building, formerly Gateway Health. Pending testing."""
from math import atan2,hypot
from UniversityStudies_Focal import Boulevard,SCANS


PLAN=((453.845,-265.607),(431.203,-271.996),(431.044,-273.147),
      (422.392,-272.989),(422.353,-269.893),(399.636,-265.86),
      (399.9,-343.511),(422.339,-340.338),(422.341,-338.277),
      (430.798,-338.275),(453.836,-344.721))
GROUND=((451.946,-269.153),(431.342,-273.223),(422.104,-273.169),
        (400.947,-269.706),(401.039,-338.248),(422.341,-338.277),
        (430.798,-338.275),(451.859,-338.121))


def build(scene):
    from Maquette import Form
    from mathutils import Vector,Matrix
    s=Boulevard(scene,'MacIsaac','208 | University Boulevard · MacIsaac Health Building',
                'GatewayMall','VBL10442',(0.,0.),(1.,0.))
    s.col['sources']='GWHB · UBC entrances 603 1310 1311 · UBC Properties Trust · Paul Joseph 2026'
    s.col['current_name']='MacIsaac Health Building'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    opaline=s.paint('Mint spandrel',(.367,.481,.449),.31,.194)
    oxide=s.paint('Dark graphite',(.058,.071,.072),.39,.429)
    rib=s.paint('Tile shadow',(.428,.428,.409),.573,.076)
    navy=s.paint('Campus blue',(.008,.029,.098),.41,.123)
    base=95.32
    levels=((95.634,103.456),(104.034,107.663),(108.257,111.893),
            (112.486,116.121),(116.734,121.361))
    top=121.844
    clay,shade,glass,metal,wood,roof,screen,entry,letters=(Form() for _ in range(9))
    views=metal,glass
    s.shell('West pavilion',(PLAN[3],PLAN[4],PLAN[5],PLAN[6],PLAN[7],PLAN[8]),
            base,top,mortar,pearl,cedar)
    s.shell('East pavilion',(PLAN[9],PLAN[10],PLAN[0],PLAN[1],PLAN[2]),
            base,top,mortar,pearl,cedar)
    s.shell('Timber colonnade glazing',GROUND,87.127,base,oxide,cast,cedar)
    s.shell('Lower link',(PLAN[8],PLAN[9],PLAN[2],PLAN[3]),base,108.022,oxide,cast,cedar)
    s.shell('Upper link',((422.341,-339.791),(430.807,-339.791),PLAN[2],PLAN[3]),
            108.022,120.771,oxide,pearl,cedar)
    # A repeat of twelve narrow and broad openings on both angled
    # south ends. The first opening spans the taller lower joint.
    def facade(i,n,end=False):
        length,P,B,R=s.edge(PLAN[i],PLAN[(i+1)%len(PLAN)])
        pitch=(length-.461)/n
        for j in range(n):
            c=.231+(j+.5)*pitch
            blank=not end and (j<4 or j>=n-4 or j%14 in (5,6))
            for row,(lo,hi) in enumerate(levels):
                z0=base if row==0 else (levels[row-1][1]+lo)*.5
                z1=top if row==4 else (levels[row+1][0]+hi)*.5
                wide=(j<6) if end else j%9<4
                if row in (0,1):wide=not wide
                w=pitch*(.692 if wide else .424)
                k=s.rng.choice((white,white,pearl))
                if blank:
                    sections=7 if row==0 else 4
                    for part in range(sections):
                        h=(z1-z0)/sections
                        B(clay,c,.146,z0+(part+.5)*h,pitch-.013,.317,h-.013,k)
                        if (j+part)%3==0:
                            B(shade,c-.291,.313,z0+(part+.253)*h,.324,.021,.058,mortar)
                    continue
                for side in (-1,1):
                    B(clay,c+side*(pitch+w)*.25,.146,(z0+z1)*.5,
                      (pitch-w)*.5-.009,.318,z1-z0-.011,k)
                    # Sloping jambs split the deep ceramic returns into
                    # lit and shaded planes, especially at grazing angles.
                    x=c+side*w*.5
                    u=x-side*.074
                    shade.add([P(x,.307,lo),P(u,.118,lo),P(u,.118,hi),P(x,.307,hi)],
                              [(0,1,2,3) if side>0 else (3,2,1,0)],rib)
                for a,b in ((z0,lo),(hi,z1)):
                    B(clay,c,.162,(a+b)*.5,w,.354,b-a-.011,k)
                s.window(views,B,c,.094,w-.147,lo+.073,hi-.053,1,oxide,
                         lo+.488 if row else hi-2.412)
                if not row:
                    B(metal,c,.134,lo+1.719,w-.169,.032,3.271,opaline)
                    B(metal,c,.162,lo+3.406,w-.131,.054,.087,oxide)
                else:
                    h=1.246 if row==4 else s.rng.choice((.364,.716,.482))
                    B(metal,c,.128,hi-h*.5-.093,w-.176,.028,h,opaline)
                    B(metal,c,.151,hi-h-.085,w-.156,.067,.066,oxide)
                B(shade,c,.316,lo+.013,w+.038,.089,.027,drip)
        for c in (.117,length-.117):
            B(clay,c,.134,(base+top)*.5,.236,.381,top-base,white)
        B(clay,length*.5,.174,base+.018,length,.449,.231,pearl)
        B(metal,length*.5,.163,top+.024,length+.051,.591,.116,s.enamel)
    for i,n in ((0,12),(4,12),(6,12),(9,12),(5,39),(10,40)):
        facade(i,n,i not in (5,10))
    for i in (1,3,7):
        length,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        for j,(lo,hi) in enumerate(levels):
            w=min(1.078,length-.267)
            B(clay,length*.5,.043,(lo+hi)*.5,length,.132,hi-lo+.513,pearl)
            s.window(views,B,length*.5,.145,w,lo+.137,hi-.141,1,oxide)
    for north in (False,True):
        a,b=(PLAN[2],PLAN[3]) if north else (PLAN[8],PLAN[9])
        length,P,B,R=s.edge(a,b)
        for j,(lo,hi) in enumerate(((base,99.541),(99.541,103.819),(103.819,108.022),
                                    (108.022,112.228),(112.228,116.337),(116.337,120.771))):
            d=.12 if north or j<3 else 1.637
            s.window(views,B,length*.5,d,length-.117,lo+.031,hi-.036,6,s.zinc)
            B(metal,length*.5,d+.044,lo+.418,length-.091,.071,.738,opaline)
            B(metal,length*.5,d+.097,hi-.016,length,.117,.138,s.zinc)
        if not north:
            B(wood,length*.5,.784,108.019,length,1.747,.153,cedar)
    # Glazed grade and the exposed square glulam posts. Doorways
    # share the projected UBC location across opposite side streets.
    for a,b in zip(GROUND,GROUND[1:]+GROUND[:1]):
        length,P,B,R=s.edge(a,b)
        n=max(1,round(length/1.436))
        for j in range(n):
            c=(j+.5)*length/n
            g=s.grade(*P(c,.267,0).xy)
            s.window(views,B,c,.107,length/n-.009,g+.078,base-.146,1,s.dark,g+2.616)
            B(metal,c,.137,g+.076,length/n,.188,.123,s.zinc)
            B(wood,c,.129,base-.141,length/n,.208,.191,cedar)
    cols=[(401.36,-342.214),(412.948,-339.404),(421.626,-339.043),
          (441.441,-340.531),(452.749,-343.274)]
    for x in (400.368,453.183):
        for j in range(18):
            y=-338.703+j*4.074
            if abs(y+296.482)>2.653:cols.append((x,y))
    for x,y in cols:
        g=s.grade(x,y)
        wood.box((x,y,(base+g)*.5),(.473,.491,base-g+.152),cedar)
        for sign in (-1,1):
            for j in range(6):
                wood.box((x+sign*.244,y-.198+j*.079,(base+g)*.5),(.018,.014,base-g),teak)
        metal.box((x,y,g+.089),(.504,.522,.349),oxide)
        s.proxy('Glulam post',(x,y,(base+g)*.5),(.488,.511,base-g))
    s.stats['glulam_posts']=len(cols)
    for i in (6,9):
        length,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        for k in range(12):
            B(wood,length*.5,-.172-.315*k,base-.046,length-.138,.301,.067,cedar if k%3 else teak)
        for j in range(6):B(entry,(j+.5)*length/6,-1.164,base-.093,.126,.149,.032,s.opal)
    for row,x,y,dx,dy in ((603,426.2,-338.28,1,0),(1310,451.86,-295.73,0,1),
                          (1311,401.04,-297.2,0,-1)):
        _,P,B,R=s.edge((x,y),(x+dx,y+dy))
        g=s.grade(x,y)+.026
        width=7.694 if row==603 else 4.723
        B(entry,0,.216,g+1.356,width,.216,2.727,s.shade)
        for i in range(2):
            u=(i-.5)*1.138
            s.window(views,B,u,.329,1.077,g+.068,g+2.419,1,oxide)
            for a in (-1,1):B(metal,u+.511*a,.393,g+1.274,.058,.108,2.421,s.dark)
            for h in (.884,1.438):
                entry.stem(P(.202*(2*i-1),.407,g+h),P(.202*(2*i-1),.537,g+h),.019,.019,s.al)
            entry.stem(P(.202*(2*i-1),.537,g+.762),P(.202*(2*i-1),.537,g+1.632),.022,.022,s.al)
        for sign in (-1,1):
            B(wood,sign*(width*.5-.104),.311,g+1.449,.217,.214,2.934,cedar)
            s.window(views,B,sign*(width*.25+.481),.304,width*.5-1.429,g+.097,g+2.437,
                     2 if row==603 else 1,s.zinc)
        B(wood,0,.292,g+2.677,width,.231,.321,cedar)
        s.proxy('Entrance '+str(row),P(0,.207,g+1.296),(width,.317,2.596),R)
        if row==603:
            B(entry,0,.432,g+2.679,4.043,.107,.263,navy)
            s.lettering(letters,'MacIsaac Health Building',P(0,.492,g+2.682),R,3.721,s.opal)
    # The two roof forms are different. The eastern gable and
    # translucent atrium ridge are both visible from the Boulevard.
    for a,b in zip(PLAN,PLAN[1:]+PLAN[:1]):
        length,P,B,R=s.edge(a,b)
        B(roof,length*.5,-.083,top+.109,length,.226,.241,pearl)
        B(roof,length*.5,-.083,top+.243,length+.024,.267,.044,s.al)
    roof.box((411.541,-300.483,123.021),(14.814,47.123,2.399),s.grey)
    roof.box((411.541,-300.483,124.273),(15.132,47.349,.125),s.enamel)
    for x in (404.083,418.992):
        for j in range(14):
            roof.box((x,-300.483,122.101+j*.137),(.131,45.722,.062),s.zinc)
    for side in (-1,1):
        x=440.734+side*3.137
        R=Matrix.Rotation(side*atan2(3.162,6.274),3,'Y')
        roof.box((x,-301.745,125.068),(hypot(6.274,3.162),47.832,.158),s.enamel,R)
        roof.box((440.734+side*6.274,-301.745,122.677),(.187,47.807,1.747),s.zinc)
        for j in range(17):
            roof.box((440.734+side*3.137,-325.673+j*2.991,124.991),
                     (hypot(6.274,3.162),.139,.297),s.al,R)
    for y in (-325.561,-277.914):
        roof.add([(434.46,y,121.793),(447.008,y,121.793),(447.008,y,123.49),
                  (440.734,y,126.652),(434.46,y,123.49)],
                 [(0,1,2,3,4) if y<-300 else (4,3,2,1,0)],s.grey)
        roof.box((440.734,y,124.247),(.179,.219,4.77),s.al)
    for j in range(32):
        y=-337.486+j*2.021
        roof.box((426.564,y,120.991),(8.118,1.957,.067),s.day[2])
        roof.box((426.564,y-.986,121.096),(8.167,.069,.236),s.al)
        roof.box((426.564,y,121.082),(.113,2.032,.256),s.al)
    _,P,B,R=s.edge(PLAN[9],PLAN[10])
    s.guard((metal,screen),P,B,1.074,22.293,-.319,122.064)
    for name,f in (('Terracotta rainscreen',clay),('Jambs and sill drips',shade),
                   ('Daylight glass',glass),('Anodized casings',metal),('Glulam and soffit',wood),
                   ('Roof plant and atrium',roof),('Roof rail',screen),('Entrance hardware',entry),
                   ('Building name',letters)):s.put(name,f)
    _plaza(s)
    s.view('GatewayPlaza',427.318,-358.637,(426.5,-337.682,102.216),17.761)
    s.view('GatewayEast',460.517,-312.232,(452.721,-296.91,98.916),17.853)
    s.view('GatewayWest',396.854,-319.917,(400.356,-296.483,97.385),18.724)
    return s.finish()


def _plaza(s):
    from Maquette import Form
    from math import sin,cos,pi
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    path,seat,rock,sedge=(Form() for _ in range(4))
    s.strip(path,422.473,430.691,-345.291,-338.307,9,8,pave,band)
    s.strip(path,396.083,400.891,-298.941,-295.429,5,4,pave,band)
    s.strip(path,451.926,458.334,-297.712,-293.973,7,4,pave,band)
    # Split forecourt across the planted bank. Keep a clear centre
    # approach on route 619. Rake the outside edges toward the feet.
    for i in range(12):
        for j in range(7):
            v=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                p=(j+b+.005*(1-2*b))/7
                u=(i+a+.005*(1-2*a))/12
                x=(420.967+11.369*u)*(1-p)+(422.473+8.218*u)*p
                y=(-351.182-1.858*u)*(1-p)-345.301*p
                v.append((x,y,s.grade(x,y)+.018))
            path.add(v,[(0,1,2),(0,2,3)],band if i in (1,10) else pave)
    # Angular timber seat at the perimeter of the east planting.
    length,P,B,R=s.edge((431.997,-346.474),(435.237,-348.173))
    g=s.grade(*P(length*.5,0,0).xy)
    for j in range(13):
        w=length*(1-j*.039)
        B(seat,w*.5,-.123*j,g+.419,w,.109,.093,teak if j%3 else cedar)
    B(seat,length*.423,-.409,g+.106,length*.794,.753,.554,cast)
    s.proxy('Garden seat',P(length*.423,-.409,g+.201),(length*.841,.869,.494),R)
    for x,y,w,h in ((435.723,-347.361,.584,.333),(440.083,-347.914,.753,.434),
                    (449.718,-345.655,1.112,.592),(414.266,-344.828,.746,.291),
                    (419.442,-345.113,.477,.237)):
        g=s.grade(x,y)
        rock.crown((x,y,g+.014),(w,w*.739,h),s.rng.choice((mortar,cast,band)),s.rng,1)
        if h>.386:s.proxy('Erratic',(x,y,g+.136),(1.223*w,w*.911,h*.996))
    foliage=[s.paint('Sedge '+str(i),c,.716,.037) for i,c in enumerate(
             ((.085,.128,.036),(.174,.201,.062),(.094,.172,.081),(.226,.213,.096)))]
    for poly,count in ((((399.9,-343.51),(418.82,-347.08),(422.34,-340.34)),148),
                       (((430.88,-338.27),(434.02,-346.68),(439.38,-349.42)),84),
                       (((430.88,-338.27),(439.38,-349.42),(453.84,-344.72)),188),
                       (((439.38,-349.42),(451.01,-346.8),(453.84,-344.72)),53)):
        for i in range(count):
            u=s.rng.random()
            v=s.rng.random()
            if u+v>1:u,v=1-u,1-v
            x,y=(poly[0][j]*(1-u-v)+poly[1][j]*u+poly[2][j]*v for j in range(2))
            g=s.grade(x,y)
            k=s.rng.randrange(4)
            for j in range(13):
                h=s.rng.uniform(.141,.388)
                t=j*2.401+s.rng.uniform(-.2,.2)
                dx,dy=h*cos(t),h*sin(t)
                r=s.rng.uniform(.256,.883)
                sedge.add([(x-.038*dy,y+.038*dx,g-.049),(x+.038*dy,y-.038*dx,g-.049),
                           (x+.159*dx+.029*dy,y+.159*dy-.029*dx,g+.61*h),
                           (x+.159*dx-.029*dy,y+.159*dy+.029*dx,g+.61*h),
                           (x+r*dx,y+r*dy,g+h*(1.12-r*.583))],
                          [(0,1,2,3),(3,2,4)],foliage[(k+int(j%7==0))%4])
    s.put('Jointed entrance paths',path)
    s.put('Angular wooden seat',seat)
    s.put('Planted edge stones',rock)
    s.put('Sedge clumps',sedge)
    s.stats['sedge_clumps']=len(sedge.v)//65
