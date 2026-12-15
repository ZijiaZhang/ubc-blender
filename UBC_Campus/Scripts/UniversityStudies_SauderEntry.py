"""ANGU public entrance, Main Mall. Keep the upper facade independent.

Replace only the mixed Business arcade visual. Preserve all prior UVs,
door data, lights, painted windows and colliders. No change to DLAM.
"""
from math import sin,cos,pi
from UniversityStudies_Detail import Detail,SCANS


def canopy(s,porcelain):
    import bpy
    import Garden_Materials as gm
    old=bpy.data.objects['Business | Entries and Angus arcade']
    mesh=old.data.copy()
    name='Sauder entry | Glazed canopy and retained arcade'
    mesh.name=name
    ob=bpy.data.objects.new(name,mesh)
    s.col.objects.link(ob)
    ob.parent=s.frame
    ob.matrix_basis=old.matrix_basis.copy()
    clear=len(mesh.materials)
    mesh.materials.append(gm.materials[s.clear])
    trim=len(mesh.materials)
    mesh.materials.append(gm.materials[porcelain])
    panes=0
    for f in mesh.polygons:
        # All plates lie within z 94.761..94.835. The wide faces,
        # short ends and long side faces belong to the same panel.
        x,y,z=old.matrix_basis@f.center
        if not (-221.67<y< -204.04 and -108.94<x< -106.97 and z>90.92):
            continue
        if mesh.materials[f.material_index].name=='Business | Enamel':
            if 94.75<z<94.84 and all(94.75<(old.matrix_basis@mesh.vertices[i].co).z<94.84
                                        for i in f.vertices):
                f.material_index=clear
                panes+=1
                continue
            f.material_index=trim
        elif 94.673<z<94.792 and -108.922<x< -106.991:
            f.material_index=trim
    s.stats['translucent_panel_faces']=panes
    # White projecting knife edge, glazing shoe and the short return.
    for i in range(17):
        y=-221.53+i*17.38/16.
        s.trim.box((-107.968,y,94.843),(1.883,.037,.027),porcelain)
        s.trim.box((-107.967,y,94.863),(1.885,.019,.014),s.zinc)
        for x in (-108.678,-107.247):
            s.accents.stem((x,y,94.871),(x,y,94.882),.012,.012,s.zinc,8)
    for i in range(16):
        y=-221.53+(i+.5)*17.38/16.
        s.trim.box((-106.985,y,94.682),(.047,1.079,.039),porcelain)
        s.trim.box((-107.113,y,94.633),(.044,1.078,.021),s.zinc)
        s.trim.box((-107.025,y,94.943),(.197,1.077,.031),porcelain)
    for i in range(5):
        y=-221.53+i*4.345
        s.trim.box((-107.322,y,94.623),(.147,.151,.103),porcelain)
        for h in (91.235,94.553):
            s.trim.box((-107.322,y,h),(.126,.138,.029),s.enamel)


def school(s,white,navy,green,cast):
    # Behind the clipped hedge. The lettering panels have independent
    # edges and a shadow gap against the weathered concrete monument.
    _,P,B,R=s.edge((-106.693,-176.64),(-106.693,-175.64))
    z=91.784
    B(s.wall,0.,0.,91.061,5.852,.321,2.744,cast)
    s.proxy('North sign',P(0.,0.,91.061),(5.852,.321,2.744),R)
    B(s.trim,0.,.177,z+.064,5.622,.049,.913,s.grey)
    for c,w in ((-1.148,3.348),(1.684,2.307)):
        B(s.trim,c,.214,z+.064,w,.048,.925,white)
    B(s.accents,.807,.252,z+.085,.017,.023,.588,navy)
    for word,u,h,w in (('UBC',-1.968,.209,.478),('SAUDER',-.733,.209,1.207),
                        ('SCHOOL OF BUSINESS',-1.165,-.054,1.563),
                        ('ROBERT H. LEE',1.711,.176,1.548),('GRADUATE SCHOOL',1.708,-.062,1.573)):
        s.lettering(s.accents,word,P(u,.256,z+h),R,w,navy)
    # The small open green arch is made of three mitred portions with a
    # bevel in each colour. Model the silhouette, no imported decal.
    def emblem(coords,tint):
        s.accents.add([P(u,.265,z+h) for u,h in coords],[(0,1,2,3)],tint)
    emblem([(-1.691,.021),(-1.636,.079),(-1.636,.31),(-1.691,.359)],green)
    emblem([(-1.691,.359),(-1.636,.31),(-1.436,.31),(-1.372,.359)],green)
    emblem([(-1.436,.31),(-1.436,.079),(-1.372,.021),(-1.372,.359)],green)
    emblem([(-1.603,.089),(-1.561,.134),(-1.561,.223),(-1.603,.278)],navy)
    for u in (-2.84,2.84):
        for v in (z-.246,z+.459):s.bolt(P,u,.161,v,.011)
    # Tiered seats beside the northern flight, including the continuous
    # concrete support behind the slatted timber nosing.
    _,P,B,R=s.edge((-107.682,-191.727),(-107.682,-180.936))
    for row in range(2):
        d=.391+row*.837
        h=91.325-row*.367
        for j in range(4):
            u=(j+.5)*10.791/4
            B(s.wall,u,d,h-.644,2.69,.832,1.187,cast)
            B(s.trim,u,d+.444,h-.138,2.686,.072,.049,s.zinc)
            for k in range(7):
                v=d-.057+k*.082
                B(s.trim,u,v,h-.014,2.689,.076,.079,
                  s.finishes[7 if (j+k)%3 else 8])
            for sign in (-1.,1.):
                c=u+sign*1.182
                B(s.trim,c,d+.178,h-.085,.061,.562,.063,s.al)
                B(s.trim,c,d+.43,h-.159,.053,.039,.182,s.al)
                s.bolt(P,c,d+.452,h-.18,.009)
        s.proxy('Seat step',P(5.3955,d,h-.58),(10.791,.817,1.196),R)
    for j in range(8):
        u=(j+.5)*10.791/8
        B(s.wall,u,-.491,90.755,1.34,.949,1.138,cast)
    s.proxy('Seat backing',P(5.3955,-.491,90.755),(10.791,.949,1.138),R)


def portals(s,white,cast):
    # Preserve both pairs of original leaves and the four slim pulls.
    # Dimensions from v012. The small expansion gaps remain shadowed.
    for y,h,v,u,g in ((-227.792,91.446,-229.735,-225.842,3),
                      (-194.41,91.319,-197.37,-192.51,4)):
        _,P,B,R=s.edge((-108.735,y),(-108.735,y+1.))
        a,b=v-y+.231,u-y-.15
        c=(a+b)*.5
        for i in range(6):
            q=a+(i+.5)*(b-a)/6
            B(s.wall,q,.492,94.695,(b-a)/6-.009,1.097,.086,white)
            B(s.trim,q,1.024,94.751 if g==3 else 94.829,(b-a)/6-.011,.071,.157 if g==3 else .321,white)
            B(s.trim,q,1.067,94.702,(b-a)/6-.012,.034,.027,s.zinc)
            if i in (1,4):s.down(P,q,.748,94.642,.063)
        # 2053 Main Mall is already raised on the belt at 94.985.
        if g==3:
            # Lower the forward edge only at the plaque to keep its
            # sight line open. The plaque stays on the earlier wall.
            for t in (-.751,.751):s.bolt(P,t,.305,94.988,.008)
        for t in (a,b):
            B(s.wall,t,.376,93.066,.077,.216,3.144,white)
            B(s.trim,t,.502,93.073,.048,.041,3.17,s.enamel)
            B(s.trim,t,.492,94.529,.079,.846,.075,white)
            B(s.trim,t,.882,94.566,.107,.076,.139,white)
        for sign in (-1.,1.):
            x=sign*.4765
            B(s.trim,x,.131,h+.173,.779,.022,.066,s.enamel)
            B(s.trim,x,.111,h+.94,.803,.042,.057,s.zinc)
            B(s.trim,x,.152,h+2.29,.793,.041,.027,s.zinc)
            for j in (-1.,1.):
                B(s.trim,x+j*.395,.103,h+1.238,.016,.023,2.021,s.black)
                s.bolt(P,x+j*.33,.149,h+.102,.008)
            for z in (.796,1.382):
                s.accents.stem(P(sign*.0805,.091,h+z),P(sign*.0805,.133,h+z),.04,.04,s.zinc,14)
                s.accents.stem(P(sign*.0805,.134,h+z),P(sign*.0805,.161,h+z),.027,.026,s.al,10)
            if g==3:
                s.accents.stem(P(x,.087,h+1.337),P(x,.094,h+1.337),.079,.079,s.amber,18)
                s.accents.stem(P(x,.095,h+1.337),P(x,.098,h+1.337),.058,.058,s.black,18)
                s.accents.stem(P(x,.098,h+1.337),P(x,.101,h+1.337),.05,.05,s.amber,18)
            for z in (.337,1.196,2.153):
                t=sign*.931
                s.accents.stem(P(t,.136,h+z-.082),P(t,.136,h+z+.082),.015,.015,s.enamel,10)
            # Narrow rubber stop and an aluminium boxed sidelight.
            q=sign*1.002
            B(s.trim,q,.093,h+1.246,.067,.133,2.487,white)
            B(s.trim,q+sign*.047,.119,h+1.246,.022,.078,2.483,s.zinc)
        B(s.trim,0.,.146,h+1.211,.017,.033,2.343,s.black)
        B(s.trim,0.,.184,h+2.449,2.115,.105,.078,white)
        B(s.trim,0.,.209,h+.016,2.156,.087,.023,s.al)
        B(s.trim,0.,.219,h+2.489,2.132,.114,.025,s.zinc)
        for t in (-1.048,0.,1.048):
            lo=h+2.488
            B(s.trim,t,.014,(lo+94.638)*.5,.056,.133,94.638-lo,white)
        # Flanged joints on existing sloped stair rails.
        for sign in (-1.,1.):
            t=sign*((5.095 if g==3 else 5.07)*.5-.135)
            start=(1.085 if g==3 else 1.21)-.163
            run=(g+1)*.37
            drop=(g+1)*(.145 if g==3 else .146)
            for x,z in ((start,h),(start+run,h-drop)):
                for j in range(3):
                    p=t+.049*cos(j*2*pi/3)
                    q=x+.049*sin(j*2*pi/3)
                    s.accents.stem(P(p,q,z+.009),P(p,q,z+.028),.008,.008,s.zinc,6)
                s.trim.stem(P(t,x,z+.032),P(t,x,z+.067),.036,.028,s.zinc,12)
        for j in range(3):
            s.trim.box((-107.913+j*.066,y,h+.003),(.024,4.523,.005),s.zinc)


def wayfinding(s,white,navy):
    # Sight line from University Boulevard. The blade parallels Main
    # Mall at the northern end of the angled planting bed 2445.
    x,y=-103.369,-246.249
    _,P,B,R=s.edge((x,y),(x,y+1.))
    h=s.grade(x,y)
    for u in (-.913,.913):
        z=s.grade(x,y+u)
        B(s.trim,u,0.,(h+1.734+z)*.5,.105,.174,h+1.823-z,s.enamel)
        s.trim.stem(P(u,0.,z-.028),P(u,0.,z+.045),.142,.116,s.al,16)
        s.trim.stem(P(u,0.,z+.045),P(u,0.,z+.072),.116,.083,s.enamel,16)
    for c,t in ((.569,.233),(.851,.271),(1.109,.207),(1.479,.486)):
        B(s.trim,0.,0.,h+c,1.744,.103,t,navy)
    for text,u,z,w in (('Henry Angus',-.164,1.579,1.152),('Building',-.364,1.374,.746),
                       ('Peter P. Dhillon Centre for Business Ethics',.008,1.115,1.527),
                       ('Access via left side of building',.117,.861,1.188),
                       ('2053 Main Mall',-.274,.571,1.017)):
        s.lettering(s.accents,text,P(u,.064,h+z),R,w,white)
    B(s.accents,-.659,.061,h+.86,.192,.011,.017,white)
    s.accents.add([P(u,.068,h+z) for u,z in ((-.796,.856),(-.718,.8),(-.718,.918))],[(0,1,2)],white)
    s.proxy('Building marker',P(0.,0.,h+.877),(1.932,.158,1.743),R)
    for j in range(10):
        yy=-242.51+j*.879
        xx=-103.607
        base=s.grade(xx,yy)
        for t in (-1.,1.):
            u=xx+.304*t
            s.trim.stem((u,yy,base-.074),(u,yy,base+.537),.029,.029,s.al,12)
            s.trim.stem((u,yy,base-.023),(u,yy,base+.019),.082,.082,s.zinc,14)
        def arc(i):return (xx+.304*cos(i*pi/12),yy,base+.537+.304*sin(i*pi/12))
        for i in range(12):s.trim.stem(arc(i),arc(i+1),.029,.029,s.al,10)
        s.proxy('Cycle hoop',(xx,yy,base+.416),(.662,.058,.836))


def second_pair(s,white,cast):
    _,P,B,R=s.edge((-108.735,-223.904),(-108.735,-222.904))
    h=91.446
    # The right-hand bay was represented by one opening. Its new leaf
    # shares the old hinge line and leaves the original GIS offset intact.
    u=.953
    B(s.trim,u,0.,h+1.206,.949,.104,2.416,s.dark)
    B(s.glass,u,.064,h+1.262,.818,.043,2.094,s.day[3])
    for i in (-1.,1.):
        B(s.trim,u+i*.434,.092,h+1.18,.073,.072,2.36,s.al)
    for z,t in ((.113,.216),(2.319,.122)):
        B(s.trim,u,.098,h+z,.81,.075,t,s.al)
    for z in (.796,1.382):
        s.trim.stem(P(.557,.117,h+z),P(.557,.208,h+z),.019,.019,s.zinc,10)
    s.trim.stem(P(.557,.204,h+.787),P(.557,.204,h+1.39),.019,.019,s.al,12)
    for j in range(7):B(s.accents,u+(j-3)*.108,.091,h+1.545,.061,.006,.024,white)
    B(s.trim,u+.014,.101,h+2.422,.951,.116,.085,s.al)
    B(s.trim,u+.014,.101,h+.018,.951,.148,.035,s.zinc)
    for c in (0.,u):
        B(s.trim,c,.111,h+.94,.803,.042,.057,s.zinc)
        s.accents.stem(P(c,.089,h+1.332),P(c,.096,h+1.332),.079,.079,s.amber,18)
        for t in (-.344,.344):s.bolt(P,c+t,.135,h+.114,.009)
    for i in range(4):
        q=-1.332+(i+.5)*.828
        B(s.wall,q,.653,h-.61,.823,1.369,1.063,cast)
        B(s.wall,q,.656,h-.039,.823,1.37,.078,s.finishes[5])
    s.proxy('Right sill',P(.324,.656,h-.535),(3.301,1.355,1.07),R)
    for y in (-229.696,-221.931,-192.471):
        # Fill the exposed pier opposite the retained alternate sconces.
        _,Q,D,A=s.edge((-108.438,y),(-108.438,y+1.))
        D(s.trim,0.,.056,94.219,.141,.108,.279,s.zinc)
        D(s.lantern,0.,.064,94.068,.119,.082,.019,s.sconce)
        s.stats['sconces']+=1


def build(scene):
    s=Detail(scene,'Sauder entry','623 | Main Mall · Sauder entrance and lettering',
             'SauderEntryDetail','VBL10067','UBC Studios July 2019 and June 2022, UBC Planning Henry Angus SAUD01 SAUD02 SAUD04, Acton Ostry')
    white=s.paint('White powder coat',(.779,.806,.788),.368,.221)
    navy=s.paint('Navy raised letters',(.009,.022,.067),.363,.186)
    green=s.paint('Lime emblem',(.207,.522,.053),.437,.031)
    cast=s.finishes[5]
    canopy(s,white)
    school(s,white,navy,green,cast)
    portals(s,white,cast)
    second_pair(s,white,cast)
    wayfinding(s,white,navy)
    s.view('SauderThreshold',-102.552,-229.392,(-108.735,-226.119,93.056),20.52)
    s.view('SauderLettering',-101.221,-173.548,(-106.752,-177.326,91.948),21.5)
    return s.complete()
