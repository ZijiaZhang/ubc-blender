"""David Strangway Building and Nobel Biocare, production pending testing."""
from UniversityStudies_Focal import Boulevard,SCANS as FRONTAGE
from math import atan2,cos,sin,pi,hypot


PLAN=((438.181,-435.567),(438.205,-425.137),(443.26,-425.151),(443.254,-423.404),
      (444.679,-423.410),(444.682,-418.85),(443.583,-418.847),(443.59,-417.461),
      (438.403,-417.459),(438.396,-412.002),(443.071,-412.046),(443.087,-397.177),
      (444.349,-397.199),(444.341,-390.491),(421.915,-390.524),(422.078,-392.624),
      (413.673,-390.429),(414.596,-386.895),(406.006,-384.651),(405.696,-385.839),
      (399.570,-384.238),(399.96,-382.744),(382.878,-378.284),(382.597,-379.36),
      (376.647,-377.806),(376.969,-376.573),(365.068,-373.421),(353.842,-414.861),
      (395.559,-426.495),(417.426,-426.581),(417.389,-435.625))
SCANS={**FRONTAGE,**{'Strangway | '+tag:('Architecture/gravel_concrete_02_base.jpg',list(value))
       for tag,value in (('Silver granite',(1.112,1.09,1.059)),('Granite ash',(.964,.953,.934)),
                         ('Weathered granite',(.771,.732,.689)),('Granite vein',(1.234,1.159,1.057)))}}


def build(scene):
    import bpy
    import Garden_Materials as gm
    from Maquette import Form
    from mathutils import Matrix,Vector
    s=Boulevard(scene,'Strangway','198 | University Boulevard · David Strangway Building',
                'StrangwayMall','VBL10070',(0.,0.),(1.,0.))
    s.col['sources']='UBCV STRG, subbuilding 77 VSBL10265, VBST10071, UBC Properties Trust, CISC, Ubyssey'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    granite=[]
    for tag,(_,value) in SCANS.items():
        if not tag.startswith('Strangway | '):continue
        m=(bpy.data.materials.get('Garden | Grit') or bpy.data.materials['Garden | Coping']).copy()
        m.name=tag
        n=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and
               n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        n.inputs[2].default_value=(*value,1.)
        gm.materials[tag]=m
        gm.meters[tag]=1.837
        granite.append(tag)
    navy=s.paint('Wayfinding blue',(.011,.039,.128),.411,.237)
    spandrel=s.paint('Bronze grey',(.129,.134,.131),.298,.611)
    sand=s.paint('Roller shade',(.527,.42,.247),.586,.027)
    stone,facets,glass,metal,guards,roof,hardware,letters=(Form() for _ in range(8))
    views=(metal,glass)
    eave=114.361
    clinic=101.076
    bridge=95.471
    # The DSM places a low podium across the rear loading court.
    # Under it the drive, west-facing lobby and public L-shaped route
    # share one continuous open passage.
    s.shell('Dental podium above lanes',PLAN,bridge,clinic,s.grey,cast,mortar)
    back=(359.043,-395.661)
    upper=PLAN[9:27]+(back,(405.916,-408.883),(414.284,-406.291),(421.721,-411.876))
    s.shell('Office wings',upper,clinic,eave,s.grey,cast,pearl)
    west=PLAN[16:29]+((415.72,-426.518),(418.233,-419.688),(418.233,-391.623))
    east=((421.611,-411.779),)+PLAN[10:15]+((421.976,-392.322),)
    s.shell('West grade enclosure',west,87.469,bridge,s.shade,cast,pearl)
    s.shell('Wesbrook corner retail',east,88.854,bridge,s.shade,cast,pearl)
    s.shell('Nobel Biocare vestibule',((428.884,-424.99),(442.819,-425.13),
            (442.918,-417.568),(428.893,-417.577)),88.437,bridge,s.shade,mortar,white)
    # Stonework alternates long slabs and short returns and is
    # confined to the visible piers and plinths.
    def granite_face(P,B,c,d,w,lo,hi,depth=.328,blocks=True):
        B(stone,c,d-depth*.5,(lo+hi)*.5,w,depth,hi-lo,granite[2])
        n=max(1,round((hi-lo)/.367))
        for j in range(n):
            z0=lo+j*(hi-lo)/n+.007
            z1=lo+(j+1)*(hi-lo)/n-.007
            cuts=[-.5,.5]
            if blocks and w>.804:
                cuts.insert(1,(-.218,.096,.226,-.077)[j%4])
            for a,b in zip(cuts,cuts[1:]):
                x0=c+w*a+.006
                x1=c+w*b-.006
                k=s.rng.choice((granite[0],granite[0],granite[1],granite[3]))
                facets.add([P(x0,d+.006,z0),P(x1,d+.006,z0),
                            P(x1,d+.006,z1),P(x0,d+.006,z1)],[(0,1,2,3)],k)
    def office(a,b,n,mode='pier',low=False):
        length,P,B,R=s.edge(a,b)
        bottom=95.619 if not low else 101.262
        pitch=length/n
        for i in range(n):
            c=(i+.5)*pitch
            if mode=='pier':
                granite_face(P,B,c-pitch*.5+.36,.376,.739,bottom-.232,eave+.122,.454,False)
            lohi=((95.989,100.181),(101.565,104.432),(105.767,108.818),(110.108,113.296))
            if low:lohi=lohi[1:]
            for j,(lo,hi) in enumerate(lohi):
                offset=.413 if mode=='pier' else 0.
                w=pitch-.911 if mode=='pier' else pitch-.097
                u=c+offset
                count=max(1,round(w/1.237))
                s.window(views,B,u,.137,w,lo,hi,count,s.al)
                B(metal,u,.106,hi+.506,w+.082,.167,.978,spandrel)
                B(metal,u,.121,lo-.289,w+.082,.171,.564,s.carbon)
                for z in (lo-.043,hi+.052):
                    B(metal,u,.222,z,w+.108,.128,.074,s.enamel)
                for k in range(count+1):
                    x=u+(k/count-.5)*w
                    B(metal,x,.207,(lo+hi)*.5,.061,.192,hi-lo+1.172,s.al)
                    if mode=='pier' and k in (0,1,count-1,count):
                        B(metal,x,.329,(lo+hi)*.5,.087,.388,hi-lo+1.347,s.enamel)
                if s.rng.random()<.621:
                    h=s.rng.uniform(.211,1.187)
                    B(metal,u,.175,hi-.5*h,w-.061,.018,h,sand)
            if mode=='pier':
                for k in (-.442,.442):B(metal,c+k*pitch,.244,104.978,.097,.292,18.867,s.al)
        B(metal,length*.5,.181,eave-.074,length,.478,.199,s.al)
        s.stats['office_bays']+=n
    s.stats['office_bays']=0
    # Four levels of windows over retail. The three short breaks
    # follow the changes in the University Boulevard frontage.
    for i,n,k in ((10,3,'pier'),(12,1,'curtain'),(13,4,'pier'),(15,2,'curtain'),
                  (16,1,'curtain'),(17,2,'pier'),(19,1,'curtain'),(21,3,'pier'),
                  (23,1,'curtain'),(25,2,'pier')):
        office(PLAN[i],PLAN[i+1],n,k)
    office(PLAN[26],back,4)
    for i in (11,14,18,20,22,24):
        length,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        B(stone,length*.5,.029,104.922,length,.163,18.981,granite[1])
    for a,b,n in ((back,(405.916,-408.883),10),((405.916,-408.883),(414.284,-406.291),2),
                  ((414.284,-406.291),(421.721,-411.876),2),((421.721,-411.876),PLAN[9],4)):
        office(a,b,n,'curtain',True)
    # Dark glazed upper box cantilevered at the corner.
    length,P,B,R=s.edge(PLAN[13],PLAN[14])
    B(metal,5.692,1.027,111.922,7.084,2.486,5.115,spandrel)
    s.window(views,B,5.692,2.281,6.728,110.461,113.716,5,s.al)
    for u in (2.216,9.183):B(metal,u,1.154,111.921,.118,2.484,4.896,s.al)
    for z in (109.427,114.473):B(metal,5.692,1.176,z,7.136,2.554,.114,s.zinc)
    # Service side. A continuous glazed fascia over open parking
    # and a white sheet-metal soffit frame the driveway portal.
    for a,b in ((PLAN[0],PLAN[1]),(PLAN[8],PLAN[9]),(PLAN[27],PLAN[28]),
                (PLAN[28],PLAN[29]),(PLAN[29],PLAN[30]),(back,PLAN[27])):
        length,P,B,R=s.edge(a,b)
        n=max(1,round(length/1.466))
        s.window(views,B,length*.5,.111,length-.123,96.781,100.309,n,s.al)
        for z,h in ((96.048,1.112),(100.678,.673)):
            B(metal,length*.5,.101,z,length,.241,h,spandrel)
        for i in range(n+1):
            B(metal,i*length/n,.249,98.281,.059,.125,5.535,s.al)
    for i in (27,28):
        length,P,B,R=s.edge(PLAN[i],PLAN[i+1])
        n=round(length/5.027)
        for j in range(n):
            c=(j+.5)*length/n
            B(stone,c,.046,90.113,length/n,.178,1.931,cast)
            B(stone,c,.046,94.867,length/n,.177,1.186,cast)
            B(stone,c-length/n*.5,.143,92.143,.431,.383,6.901,granite[1])
            for k in range(8):
                B(metal,c,.218,91.169+k*.211,length/n-.429,.057,.059,s.al)
    for x in (418.069,426.795,437.219):
        for y in (-432.412,-425.811):
            g=s.grade(x,y)
            stone.box((x,y,(g+bridge)*.5),(.68,.712,bridge-g),cast)
            s.proxy('Loading column',(x,y,(g+bridge)*.5),(.68,.712,bridge-g))
    for y in (-431.418,-428.517,-415.824,-413.763):
        for x in (420.122,426.967,433.641):
            hardware.box((x,y,bridge-.117),(1.519,.151,.102),s.opal)
    for ring,z in ((upper,eave),(PLAN,clinic)):
        for a,b in zip(ring,ring[1:]+ring[:1]):
            length,P,B,R=s.edge(a,b)
            B(roof,length*.5,-.079,z+.091,length+.031,.198,.226,mortar)
            B(roof,length*.5,-.093,z+.214,length+.069,.268,.044,s.al)
    for x,y,w,t,h in ((414.226,-397.494,18.336,12.797,116.27),(366.774,-388.398,4.479,8.694,115.526),
                      (382.221,-394.108,5.436,3.786,115.477)):
        roof.box((x,y,(h+eave)*.5),(w,t,h-eave),mortar)
        roof.box((x,y,h+.084),(w+.283,t+.272,.171),s.al)
        for j in range(6):
            roof.box((x,y+t*.5+.031,eave+.279+j*.119),(w-.869,.113,.071),s.zinc)
        for i in (-1,0,1):
            u=x+i*1.157
            roof.stem((u,y,h+.093),(u,y,h+.793),.246,.247,s.al,12)
            roof.stem((u,y,h+.736),(u,y,h+.848),.326,.321,s.zinc,12)
    _street(s,stone,glass,metal,hardware,letters,guards,granite_face,navy,spandrel)
    for name,f in (('Stonework',stone),('Granite coursing',facets),('Spandrels fins and caps',metal),
                   ('Glazing',glass),('Canopy glass',guards),('Roof plant',roof),
                   ('Recessed lighting and doors',hardware),('Sign lettering',letters)):
        s.put(name,f)
    s.view('StrangwayWest',350.615,-371.318,(364.894,-383.529,100.728),19.482)
    s.view('StrangwayBoulevard',408.017,-366.386,(406.883,-385.97,101.046),19.05)
    s.view('StrangwayEast',456.974,-419.907,(442.653,-417.573,96.784),18.676)
    return s.finish()


def _street(s,stone,glass,trim,entry,letters,guard,granite_face,navy,spandrel):
    from Maquette import Form
    from mathutils import Vector,Matrix
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    views=trim,glass
    deck,rails,paving,benches=(Form() for _ in range(4))
    def portal(x,y,dx,dy,n=2):
        _,P,B,R=s.edge((x,y),(x+dx,y+dy))
        g=s.grade(x,y)+.029
        B(trim,0,.123,g+1.312,n*1.038+.143,.228,2.693,s.dark)
        for i in range(n):
            c=(i+.5-n*.5)*1.038
            s.window(views,B,c,.264,.978,g+.072,g+2.477,1,s.enamel,g+.978)
            for u in (-1,1):B(entry,c+u*.486,.331,g+1.263,.088,.108,2.497,s.enamel)
            for h in (.119,.975,2.428):
                B(entry,c,.339,g+h,1.019,.094,.111,s.enamel)
            v=c+(.298 if not i%2 else -.298)
            for h in (.871,1.312):entry.stem(P(v,.363,g+h),P(v,.481,g+h),.023,.023,s.al)
            entry.stem(P(v,.481,g+.81),P(v,.481,g+1.378),.024,.024,s.al)
        s.stats['shop_doors']+=n
        s.proxy('Entrance group',P(0,.154,g+1.239),(n*1.038+.223,.383,2.618),R)
        return P,B,R,g
    for i in (10,12,13,17,19,21,23,25,26):
        a=PLAN[i]
        b=PLAN[i+1] if i!=26 else (359.043,-395.661)
        length,P,B,R=s.edge(a,b)
        n=max(1,round(length/1.453))
        pitch=length/n
        for j in range(n):
            c=(j+.5)*pitch
            g=s.grade(*P(c,.376,0).xy)
            s.window(views,B,c,.132,pitch-.073,g+.199,95.082,1,s.al,g+2.671)
            B(stone,c,.116,g-.033,pitch,.231,.389,cast)
            B(trim,c,.223,g+.724,pitch,.092,.057,s.al)
            B(guard,c,1.121,94.169,pitch-.017,2.263,.032,s.clear)
            B(trim,c-pitch*.5,1.129,94.116,.072,2.271,.119,s.enamel)
            B(trim,c,2.241,94.145,pitch,.079,.084,s.enamel)
            trim.stem(P(c-pitch*.5,2.077,94.157),P(c-pitch*.5,.158,95.256),.022,.022,s.al)
            if j%4==0:
                granite_face(P,B,c-pitch*.5,.423,.577,g-.151,95.621,.636)
        if i in (10,13,17,21,26):
            c=length*(.619 if i==26 else .54)
            if i==26:c=12.66
            x,y=P(c,.192,0).xy
            portal(x,y,b[0]-a[0],b[1]-a[1])
        if i in (10,13,21):
            body='Scotiabank' if i!=21 else 'SHOPPERS DRUG MART'
            width=4.426 if i!=21 else 6.345
            B(entry,length*.5,.609,93.781,width+.738,.362,.662,s.scarlet)
            s.lettering(letters,body,P(length*.5,.807,93.784),R,width,s.opal)
    # Central notch and covered connector. Entrance 877 opens toward
    # the public cut on route 5416, west of the projected offices.
    P,B,R,g=portal(418.532,-395.791,0,1)
    B(trim,0,.48,g+2.867,3.827,1.01,.211,s.zinc)
    B(entry,0,.449,g+2.585,2.833,.194,.334,navy)
    s.lettering(letters,'DAVID STRANGWAY',P(0,.556,g+2.583),R,2.523,s.opal)
    for x,side in ((418.246,1),(421.681,-1)):
        for j in range(10):
            y=-397.801-j*1.379
            _,P,B,R=s.edge((x,y),(x,y+side))
            z=s.grade(x,y)
            s.window(views,B,0,.094,1.311,z+.316,95.139,1,s.al,z+2.674)
            if j%3==1:granite_face(P,B,.687,.222,.316,z-.06,95.46,.258)
    for y in (-399.131,-404.492,-409.833):
        entry.box((419.914,y,95.339),(.147,1.36,.086),s.opal)
    # The Oral Health Centre is a subbuilding. The surveyed door
    # sits west of the granite jambs and projecting upper bay.
    P,B,R,g=portal(442.951,-421.171,0,1)
    for sign in (-1,1):
        granite_face(P,B,sign*2.767,1.772,1.092,g-.449,102.218,2.026)
        s.window(views,B,sign*1.578,.12,1.047,g+.053,g+2.893,1,s.enamel)
        for d in (.649,1.834):
            entry.stem(P(sign*2.771,d,g+3.435),P(sign*2.771,d,g+3.986),.108,.108,s.al,12)
    granite_face(P,B,0,.368,4.342,g+2.931,g+4.404,.623)
    B(entry,0,.459,g+3.319,1.371,.201,.306,s.dark)
    s.lettering(letters,'2151',P(0,.577,g+3.319),R,.663,s.opal)
    B(stone,0,1.847,98.512,4.543,.486,7.931,spandrel)
    s.window(views,B,0,2.11,4.297,96.767,101.202,3,s.al)
    B(entry,0,2.074,95.287,4.574,.917,.923,spandrel)
    B(trim,0,2.121,95.788,4.668,.984,.136,s.al)
    s.lettering(letters,'Nobel Biocare',P(0,2.551,95.483),R,2.126,s.opal)
    s.lettering(letters,'Oral Health Centre',P(0,2.551,95.129),R,3.241,s.opal)
    for x,y in ((445.018,-421.971),(445.159,-417.834),(445.717,-412.978)):
        h=s.grade(x,y)
        entry.stem((x,y,h-.071),(x,y,h+.68),.32,.396,mortar,14)
        entry.stem((x,y,h+.659),(x,y,h+.705),.422,.413,pearl,14)
        entry.stem((x,y,h+.691),(x,y,h+.704),.332,.332,coal,14)
        s.proxy('Planter',(x,y,h+.341),(.724,.724,.685))
    _,Q,A,T=s.edge((447.557,-424.143),(447.557,-423.143))
    h=s.grade(447.557,-424.143)
    A(entry,0,0,h+.814,1.296,.149,1.763,navy)
    for txt,z,w in (('David Strangway',1.457,1.076),('Building',1.271,.612),
                    ('Nobel Biocare',.924,.91),('Oral Health Centre',.749,1.142),
                    ('2151 Wesbrook Mall',.471,1.119)):
        s.lettering(letters,txt,Q(0,.079,h+z),T,w,s.opal)
    s.proxy('Building directory',Q(0,0,h+.793),(1.317,.165,1.761),T)
    # Switchback route 5418. Keep the joining end open and align
    # the sloping decks to the street-level ground at the west ends.
    x0,x1=428.304,437.618
    apex=max(s.grade(x1,-414.59),s.grade(x1,-416.472))+.092
    for y,side in ((-414.599,1),(-416.485,-1)):
        low=s.grade(x0,y)+.035
        angle=-atan2(apex-low,x1-x0)
        M=Matrix.Rotation(angle,3,'Y')
        dims=(hypot(x1-x0,apex-low),1.867,.273)
        c=Vector(((x0+x1)*.5,y,(low+apex)*.5))+M@Vector((0,0,-.1365))
        deck.box(c,dims,pave,M)
        s.proxy('Accessible ramp',c,dims,M)
        v=y+side*.856
        for z in (.112,.924):rails.stem((x0,v,low+z),(x1,v,apex+z),.025,.025,s.enamel)
        for j in range(8):
            x=x0+(x1-x0)*j/7
            h=low+(apex-low)*j/7
            rails.stem((x,v,h-.082),(x,v,h+.952),.027,.027,s.al)
        s.proxy('Rail',((x0+x1)*.5,v,.5*(low+apex)+.463),(dims[0],.064,.891),M)
    deck.box((438.489,-415.542,apex-.152),(1.752,3.751,.304),pave)
    s.proxy('Turn',(438.489,-415.542,apex-.152),(1.752,3.751,.304))
    for y in (-425.172,-417.392):
        z=s.grade(445.59,y)
        for h in (.119,.994):rails.stem((442.978,y,z+h),(448.282,y,z+h),.029,.029,s.enamel)
        for i in range(26):
            x=442.978+i*5.304/25
            rails.stem((x,y,z-.222),(x,y,z+.994),.018,.018,s.enamel)
        s.proxy('Clinic guard',(445.63,y,z+.421),(5.304,.063,1.059))
    s.strip(paving,418.744,421.094,-412.562,-391.154,2,18,pave,band)
    s.strip(paving,418.644,428.201,-414.054,-412.581,9,2,pave,band)
    s.strip(paving,444.737,449.751,-424.943,-417.746,5,7,pave,band)
    s.strip(paving,444.411,449.723,-411.796,-390.661,5,18,pave,band)
    # Long walk at University Boulevard, leaving room for the
    # street trees along the northern rim of the sidewalk.
    length,P,B,R=s.edge(PLAN[17],PLAN[26])
    for i in range(69):
        for j in range(4):
            pts=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                x,y=P(length*(i+a)/69+.004*(1-2*a),4.242-(j+b)*.736-.004*(1-2*b),0).xy
                pts.append((x,y,s.grade(x,y)+.021))
            paving.add(pts,[(0,1,2),(0,2,3)],band if i%7==2 else pave)
    for c in (9.42,26.06,38.522):
        x,y=P(c,3.524,0).xy
        z=s.grade(x,y)
        B(benches,c,3.524,z+.101,2.511,.594,.627,cast)
        for j in range(6):B(benches,c,3.271+j*.101,z+.441,2.383,.089,.061,teak)
        s.proxy('Boulevard bench',P(c,3.524,z+.227),(2.508,.584,.474),R)
    s.put('Clinic switchback',deck)
    s.put('White railings',rails)
    s.put('Public walk',paving)
    s.put('University Boulevard seats',benches)
