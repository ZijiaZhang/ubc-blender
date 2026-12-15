"""Point Grey Apartments outbuilding · UBC hard 3547 and VBST10711."""
from math import atan2,hypot
from UniversityStudies_Detail import Detail,SCANS


# Hardscape polygon 616, UBC OBJECTID 3547. The Timeslider building
# record 712 shares this outline. Positive local y runs up the lane.
PLAN=((599.247430,-1273.966689),(599.245046,-1251.002798),
      (592.643426,-1250.982101),(592.640786,-1273.973116))


def build(scene):
    from mathutils import Vector,Matrix
    from Maquette import Form
    s=Detail(scene,'Point Grey outbuilding','578 | Acadia Park · Point Grey outbuilding',
             'GreyShedMall','VBL10145','UBCV PGRA, VBST10711, landscape_hard OBJECTID 3547, driveway 92')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    flax=s.paint('Buff lap',(.556,.458,.338),.732,.019)
    ivory=s.paint('Cream jamb',(.684,.641,.52),.593,.072)
    oxblood=s.paint('Barge cap',(.134,.035,.026),.494,.207)
    tile=[s.paint('Russet '+str(j),k,.768,.028) for j,k in enumerate(
          ((.183,.051,.031),(.201,.064,.034),(.167,.042,.027),(.211,.068,.045)))]
    # Base top source +3.00 m matches a likely eave. Resolve the ridge
    # against the central DSM cells instead of nearby deciduous crowns.
    floor,eave,peak=94.38,97.38,99.29
    s.shell('Detached support volume',PLAN,93.785,eave,flax,cast,cast)
    s.stats.update(substructure='VBST10711',footprint_id=3547,west_panels=7,
                   base_m=floor,eave_m=eave,peak_m=peak,area_m2=151.746)
    s.col['support_uid']='VBST10711'
    # Two separately pitched surfaces with overlapping courses and
    # staggered ends. Low ridge cap, rake boards and slim outer gutter.
    a,b=595.944,-1262.478
    rise=peak-eave
    slope=atan2(rise,3.302)
    width=3.564
    run=hypot(width,width*rise/3.302)
    length=23.462
    roof=Form()
    for side in (-1.,1.):
        R=Matrix.Rotation(side*slope,3,'Y')
        def point(c,y,z):return Vector((a,b,peak))+R@Vector((side*c,y,z))
        roof.box(point(run*.5,0,-.079),(run,length,.151),oxblood,R)
        for j in range(22):
            pitch=run/22
            c=(j+.5)*pitch
            # Groups of shingles are longer than the kept visible
            # tabs. Shift the cuts by half a unit on alternate courses.
            for k in range(16+j%2):
                u=max(-.5*length,((k-(j%2)*.5)/16-.5)*length)
                v=min(.5*length,((k+1-(j%2)*.5)/16-.5)*length)
                roof.box(point(c,(u+v)*.5,.006),(pitch-.004,v-u-.008,.022),s.rng.choice(tile),R)
            roof.box(point(c+pitch*.5-.021,0,.017),(.029,length-.017,.014),tile[2],R)
        for sign in (-1.,1.):
            roof.box(point(run*.5,sign*length*.5,-.078),(run,.048,.201),ivory,R)
            roof.box(point(run*.5,sign*length*.5,.022),(run,.066,.038),oxblood,R)
        e=point(run,0,-.097)
        roof.box(e,(.116,length,.192),ivory)
        roof.box(e+Vector((side*.07,0,.076)),(.139,length-.031,.091),s.zinc)
        for j in range(19):
            roof.box(e+Vector((side*.077,-11.22+j*1.242,.038)),(.146,.034,.119),s.al)
        for y in (-1273.139,-1251.821):
            p=Vector((e.x+side*.052,y,e.z+.029))
            q=Vector((a+3.422*side,y,e.z-.453))
            h=s.grade(q.x,q.y)
            s.trim.stem(p,q,.063,.063,ivory,9)
            s.trim.stem(q,(q.x,q.y,h+.191),.063,.063,ivory,9)
            s.trim.stem((q.x,q.y,h+.191),(q.x+.137*side,q.y,h+.113),.064,.064,s.zinc,10)
            for z in (h+.511,e.z-.641):
                s.trim.stem((q.x,q.y,z-.025),(q.x,q.y,z+.025),.074,.074,s.zinc,10)
    roof.box((a,b,peak+.039),(.197,length+.142,.094),oxblood)
    s.put('Staggered gable roof and barge boards',roof,True)
    for j in range(4):
        L,P,B,R=s.edge(PLAN[j],PLAN[(j+1)%4])
        B(s.wall,L*.5,.026,floor-.074,L,.104,.628,cast)
        B(s.trim,L*.5,.044,floor+.263,L,.134,.067,ivory)
        for u in (.068,L-.068):B(s.trim,u,.058,95.827,.153,.168,2.707,ivory)
        if j in (1,3):
            s.wall.add([P(c,.015,z) for c,z in ((0.,eave),(L,eave),(L*.5,peak))],[(0,1,2)],flax)
            for k in range(1,11):
                B(s.trim,L*.5,.035,eave+k*rise/11,L*(1.-k/11),.031,.019,band)
            B(s.trim,L*.5,.061,98.154,.942,.063,.451,s.dark)
            for k in range(6):
                B(s.accents,L*.5,.119,97.977+k*.071,.934,.061,.036,ivory)
            B(s.trim,L*.5,.044,eave-.045,L,.153,.157,ivory)
        for k in range(14):
            B(s.trim,L*.5,.018,floor+.388+k*.174,L-.173,.041,.018,band)
        if j!=2:continue
        # The long frontage faces driveway 92. Seven blind, sectional
        # bays are a provisional interpretation of the wall, with no
        # asserted use, lettering, vehicle stalls or interior.
        pitch=(L-.816)/7
        for k in range(7):
            c=.408+(k+.5)*pitch
            z=s.grade(*P(c,.182,0.).xy)+.047
            w=pitch-.387
            B(s.trim,c,.061,z+1.173,w+.119,.084,2.341,s.carbon)
            for i in range(5):
                v=z+.251+i*.454
                B(s.wall,c,.112,v,w,.058,.439,ivory)
                for r in range(3):
                    u=c+(r-1)*w/3
                    B(s.wall,u,.139,v,w/3-.147,.046,.279,flax)
                    B(s.accents,u,.168,v,w/3-.194,.019,.233,ivory)
            B(s.trim,c,.144,z+2.401,w+.284,.177,.147,pearl)
            B(s.trim,c,.201,z+2.509,w+.347,.263,.036,s.zinc)
            B(s.trim,c,.127,z+.021,w+.137,.264,.026,s.dark)
            for sign in (-1.,1.):
                u=c+sign*(w*.5+.098)
                B(s.trim,u,.092,z+1.186,.129,.187,2.352,pearl)
                for h in (.316,2.114):s.bolt(P,u,.193,z+h,.012)
            if k in (1,3,5):s.down(P,c,.253,z+2.486,.077)
        # Cast edge strip to the shared lane. Leave the through-line
        # x 590.06 of routes 1451 and 1758 uncovered.
        for k in range(14):
            u=k*L/14+.008
            v=(k+1)*L/14-.008
            pts=[]
            for along,d in ((u,1.147),(v,1.147),(v,.171),(u,.171)):
                p=P(along,d,0.)
                p.z=s.grade(p.x,p.y)+.023
                pts.append(p)
            s.wall.add(pts,[(0,1,2),(2,3,0)],pave if k%4 else mortar)
    s.view('GreyShedEntry',584.975,-1261.193,(593.423,-1264.143,96.639),26)
    s.view('GreyShedCourt',590.026,-1282.034,(595.693,-1273.112,97.148),29)
    return s.complete()
