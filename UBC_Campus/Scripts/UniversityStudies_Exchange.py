"""UBC Exchange · operators' pavilion and island, pending testing."""
from UniversityStudies_Focal import Boulevard,SCANS


PLAN=((431.616,-177.368),(415.338,-160.64),(415.293,-183.896))
ISLAND=((415.34,-160.64),(416.58,-161.92),(416.57,-158.05),(413.37,-158.44),
        (412.87,-159.53),(412.91,-186.91),(413.23,-187.55),(413.89,-187.78),
        (415.22,-187.83),(427.53,-187.94),(432.5,-184.08),(435.36,-178.84),
        (433.05,-178.84),(431.62,-177.37),(429.45,-178.23),(430.05,-179.65),
        (425.49,-181.66),(424.98,-180.02),(418.33,-182.68),(418.67,-183.54),
        (414.42,-185.05),(414.57,-163.01),(415.33,-163.0))


def build(scene):
    from Maquette import Form
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    s=Boulevard(scene,'Transit','238 | University Boulevard · UBC Exchange',
                'TransitMall','VBL10354',(0.,0.),(1.,0.))
    s.col['sources']='TRAN · DIALOG 2015 board 14 · TransLink 2019 · Kenneth Chan September 2019'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    frosted=s.paint('Opal privacy glass',(.388,.594,.554),.314,.174)
    smoke=s.paint('Louvers',(.163,.168,.169),.4,.312)
    sedum=s.paint('Sedum',(.105,.157,.048),.83,0.)
    sedge=s.paint('Reed',(.181,.215,.069),.87,0.)
    rail=s.paint('Dark frames',(.043,.045,.052),.324,.418)
    island,roof,structure,trim,glass,wall,doors,plant,letters=(Form() for _ in range(9))
    views=trim,glass
    ztop=95.627
    low=93.311
    s.shell('Crew building',PLAN,88.295,low-.017,s.shade,s.grey,cast)
    # A single ridge climbs from the SW point towards the back wall.
    # Two planar pitches are extended separately to make the soffit.
    ridge=(423.477,-169.004)
    tip=PLAN[2]
    halves=((PLAN[0],ridge,tip),(ridge,PLAN[1],tip))
    for i,half in enumerate(halves):
        heights=(low,ztop-.278,ztop-.278) if i==0 else (ztop-.278,low,ztop-.278)
        a,b,c=(Vector((*v,z)) for v,z in zip(half,heights))
        n=(b-a).cross(c-a)
        def height(x,y):return a.z-((x-a.x)*n.x+(y-a.y)*n.y)/n.z
        eave=tuple((x+(x-421.0)*.083,y+(y+174.03)*.083) for x,y in half)
        under=[(x,y,height(x,y)) for x,y in eave]
        top=[(x,y,z+.278) for x,y,z in under]
        roof.add(under,[(2,1,0)],cedar)
        roof.add(top,[(0,1,2)],white)
        roof.add(under+top,[(j,(j+1)%3,(j+1)%3+3,j+3) for j in range(3)
                          if j!=(1 if i==0 else 2)],s.enamel)
        structure.add([(*v,low-.022) for v in half]+[(*v,z) for v,z in zip(half,heights)],
                      [(j,(j+1)%3,(j+1)%3+3,j+3) for j in range(3)
                       if j!=(1 if i==0 else 2)],rail)
        # The transom lintel follows the pitch in each direction.
        first,last=(tip,PLAN[0]) if i==0 else (PLAN[1],tip)
        L,P,B,R=s.edge(first,last)
        z0,z1=height(*first),height(*last)
        def level(u):return z0+(z1-z0)*u/L
        count=11 if i==0 else 14
        for j in range(count):
            u=j*L/count
            v=(j+1)*L/count
            center=(u+v)*.5
            base=s.grade(*P(center,.124,0).xy)
            if i==0 and j in (3,4):
                if j==3:
                    d=v
                    s.window(views,B,d,.064,2.97,base+.029,92.079,2,s.enamel)
                    for q in (-.126,.126):
                        B(doors,d+q,.204,base+1.173,.032,.087,.751,s.enamel)
                    B(doors,d,.153,base+.109,2.974,.074,.182,rail)
                    B(doors,d,.124,92.329,3.115,.16,.393,rail)
                    s.lettering(letters,'UBC Exchange',P(d,.212,92.315),R,1.715,s.opal)
                    s.stats['shop_doors']+=2
            else:
                B(glass,center,.062,90.521,v-u-.021,.059,3.031,frosted)
            B(trim,u,.134,(89.031+level(u))*.5,.063,.132,level(u)-89.031,rail)
            glass.add([P(u+.019,.09,92.09),P(v-.019,.09,92.09),
                       P(v-.019,.09,level(v)-.034),P(u+.019,.09,level(u)-.034)],
                      [(0,1,2,3)],s.day[s.rng.choice((0,1,3))])
            s.stats['panes']+=1
            if i==1 and j<8:
                for k in range(12):
                    x=u+(k+.5)*(v-u)/12
                    B(trim,x,.207,(92.064+level(x))*.5,.041,.097,level(x)-92.064,smoke)
        B(trim,L*.5,.124,92.06,L,.141,.095,rail)
        for k in range(4):
            x=k*L/4
            roof.stem(P(x,.416,level(x)-.004),P(x+L/4,.416,level(x+L/4)-.004),
                      .026,.026,teak,6)
        B(wall,.177 if i else L-.177,.101,91.278,.342,.344,4.049,white)

    L,P,B,R=s.edge(PLAN[0],PLAN[1])
    crew=((427.17,-173.18),(421.5,-168.23),(419.7,-166.5),(417.71,-163.51))
    tangent=(P(1.,0,0)-P(0.,0,0)).normalized()
    for j in range(18):
        c=(j+.5)*L/18
        B(wall,c,.031,91.204,L/18-.016,.087,4.201,pearl if j%3 else white)
    for pt in crew:
        c=(Vector((*pt,0))-P(0.,0,0)).dot(tangent)
        z=s.grade(*P(c,.14,0).xy)
        B(doors,c,.106,z+1.165,1.349,.092,2.401,rail)
        B(doors,c,.163,z+1.135,1.191,.071,2.254,s.al)
        B(doors,c-.479,.232,z+1.093,.042,.073,.316,s.enamel)
        B(doors,c,.234,z+2.47,.315,.108,.067,s.opal)
        s.stats['shop_doors']+=1
    for j in range(46):
        u=(j+.5)*L/46
        h=.057+(ztop-low-.328)*(1.-abs(2*u/L-1.))
        B(trim,u,.087,low+h*.5-.049,L/46-.021,.123,h,s.zinc if j%3 else s.al)

    # The concrete apron follows the mapped curb rather than extending
    # rectangular paving into the turning lanes.
    pts=[Vector((x,y,0.)) for x,y in ISLAND]
    def triangle(a,b,c,depth):
        if depth:
            i,j,k=(a+b)*.5,(b+c)*.5,(c+a)*.5
            for ring in ((a,i,k),(i,b,j),(k,j,c),(i,j,k)):triangle(*ring,depth-1)
            return
        island.add([(p.x,p.y,s.grade(p.x,p.y)+.02) for p in (a,b,c)],[(0,1,2)],pave)
    for ids in tessellate_polygon([pts]):
        triangle(*(pts[v] if isinstance(v,int) else v for v in ids),3)
    for a,b in zip(ISLAND[2:12],ISLAND[3:13]):
        L,P,B,R=s.edge(a,b)
        n=max(1,round(L/1.05))
        for j in range(n):
            x=(j+.5)*L/n
            z=s.grade(*P(x,-.093,0).xy)
            B(island,x,-.093,z-.066,L/n-.009,.191,.22,pearl)
    for a,b in (((414.932,-163.18),(414.867,-184.36)),
                ((415.076,-184.217),(418.322,-182.982)),((425.605,-180.662),(429.351,-179.19))):
        L,P,B,R=s.edge(a,b)
        for j in range(max(1,round(L))):
            w=L/max(1,round(L))
            c=(j+.5)*w
            B(island,c,0.,s.grade(*P(c,0,0).xy)-.074,w,.68,.217,coal)
        for j in range(round(L/.207)):
            q=P(s.rng.uniform(.036,L-.036),s.rng.uniform(-.184,.184),0)
            h=s.rng.uniform(.161,.349)
            q.z=s.grade(q.x,q.y)+h*.42
            plant.crown(q,(.226,.202,h),s.rng.choice((sedum,sedum,sedge)),s.rng,1)
    # Marked crossing on the short crew access branch, UBC route 7093.
    L,P,B,R=s.edge((406.03,-185.58),(413.62,-185.31))
    for j in range(8):
        x=(j+.5)*L/8
        B(island,x,.0,s.grade(*P(x,0,0).xy)+.021,.491,2.286,.009,white)
    for title,f in (('Folded white roof and soffit',roof),('Gable shadow',structure),
                    ('Frosted and clear glass',glass),('Dark fins and framing',trim),
                    ('Concrete end walls',wall),('Doors and hardware',doors),
                    ('Arrival sign',letters),('Mapped curb and apron',island),
                    ('Perimeter planting',plant)):s.put(title,f)
    s.view('TransitBus',401.31,-187.026,(415.538,-176.871,92.011),31.)
    s.view('TransitPlaza',430.675,-185.066,(422.095,-181.194,91.728),23.)
    return s.finish()
