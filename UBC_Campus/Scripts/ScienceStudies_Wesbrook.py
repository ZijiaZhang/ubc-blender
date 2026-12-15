"""Ambulance Station and AYO pilot house on Wesbrook Mall.

Two buildings share the landscape edge east of the Life Sciences Centre.
Keep the solar array visually separate from the roof-mounted collectors.
"""
from math import atan2, cos, sin, pi, hypot
from mathutils import Matrix, Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

MODULE='WesbrookServices'
UID='VBL10186'
HOUSE='VBL10294'
VIEWS=('AmbulanceStation','AyoHouse')
TINTS={'Plinth':(.923,.889,.823),'Concrete':(1.257,1.197,1.151),
       'Aggregate':(1.573,1.517,1.392),'Stain':(.481,.433,.401)}
SCANS={**ESB_SCANS,**{'AMBS | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
STATION=((431.231,-743.420),(431.229,-737.067),(421.022,-737.070),
         (421.026,-752.171),(425.556,-752.170),(425.557,-757.746),
         (439.965,-757.755),(439.946,-749.827),(434.718,-749.829),
         (434.717,-743.419))
AYO=((435.637,-782.847),(435.663,-766.741),(425.919,-766.771),(425.968,-782.896))


def build(scene):
    e=Exterior(scene,'AMBS',UID,'226 | Wesbrook Mall · station and pilot house',MODULE)
    e.col['house_uid']=HOUSE
    e.col['sources']='UBC buildings and routes, BCEHS station list, AYO Smart Home photos and NRCan DSM'
    p,high=e.survey(STATION)
    e.code,e.uid='AYOH',HOUSE
    q,house_high=e.survey(AYO)
    e.code,e.uid='AMBS',UID
    plinth,cast,aggregate,dirt=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    spruce=e.paint('Posts',(.424,.214,.096),.618,.032)
    tan=e.paint('Timber edges',(.613,.378,.208),.621,.013)
    siding=e.paint('Slate panels',(.082,.109,.114),.648,.032)
    iron=e.paint('Metal cap',(.106,.113,.124),.444,.416)
    ivory=e.paint('Window surrounds',(.618,.592,.541),.333,.199)
    blue=e.paint('Sign blue',(.022,.062,.213),.349,.161)
    pv=e.paint('Solar cells',(.016,.061,.151),.192,.441)
    cells=e.paint('Cell traces',(.294,.377,.562),.306,.452)
    cream=e.paint('Station siding',(.512,.484,.418),.68,.064)
    trim=e.paint('Station trim',(.083,.128,.172),.471,.264)
    asphalt=e.paint('Roof shingles',(.079,.081,.086),.827,.019)

    def opening(f,w,u,z,b,h,n=2):
        w.box(f,u,.084,z,b,.166,h,ivory)
        for j in range(n):
            x=u+b*((j+.5)/n-.5)
            w.box(f,x,.153,z,b/n-.097,.077,h-.152,glass[(j+e.stats['windows'])%5])
            e.stats['windows']+=1
        w.box(f,u,.179,z-h/2,b+.111,.202,.059,alu)
        w.box(f,u,.18,z-h/2-.061,b+.128,.162,.043,dirt)

    def portal(f,idx,x,y,z,a,k,light=True):
        r=Matrix.Rotation(a,3,'Z')
        def piece(u,d,h,b,t,H,m):
            f.box(Vector((x,y,z))+r@Vector((d,u,h)),(t,b,H),m,r)
        piece(0,0,1.117,1.176,.161,2.246,ivory)
        piece(0,.114,1.071,.992,.089,2.119,k)
        if light:
            piece(0,.177,1.473,.661,.054,.764,slate)
            piece(0,.213,1.473,.591,.038,.697,glass[1])
        piece(.348,.192,1.056,.084,.071,.213,zinc)
        piece(.289,.232,1.052,.181,.039,.037,alu)
        piece(0,.221,.043,1.193,.374,.058,alu)
        e.stats['doors'][idx]=[x,y,round(z,3)]

    def solar(f,x,y,z,b,d,slope,n,m):
        r=Matrix.Rotation(slope,3,'X')
        o=Vector((x,y,z))
        def unit(u,v,h,w,l,t,k):
            f.box(o+r@Vector((u,v,h)),(w,l,t),k,r)
        unit(0,0,0,b,d,.051,alu)
        for i in range(n):
            for j in range(m):
                u,v=b*((i+.5)/n-.5),d*((j+.5)/m-.5)
                unit(u,v,.037,b/n-.039,d/m-.039,.022,pv)
                for k in range(1,6):
                    unit(u+(k/6-.5)*(b/n-.039),v,.052,.007,d/m-.039,.005,cells)
                for k in range(1,10):
                    unit(u,v+(k/10-.5)*(d/m-.039),.053,b/n-.039,.008,.006,cells)

    home,cover,posts,frames,ground=tuple(Form() for _ in range(5))
    # The low south porch has exposed timber, a glazed transom and a
    # standing-seam roof which rises toward the wooded north end.
    z=94.761
    solid=[(435.641,-780.464),(435.651,-774.514),(435.268,-774.516),
           (435.269,-773.093),(435.654,-773.094),q[1],q[2],(425.954,-780.511)]
    e.body(home,solid,93.654,z,siding,plinth,plinth)
    e.body(home,solid,z,97.962,siding,siding,plinth)
    def rz(y):
        return 97.893+(house_high-97.893)*(y+782.916)/16.207
    for a,b in zip(solid,solid[1:]+solid[:1]):
        w=Face(a,b)
        home.add([(*a,97.946),(*b,97.946),(*b,rz(b[1])),(*a,rz(a[1]))],[(0,1,2,3)],siding)
        for i in range(22):
            w.box(cover,w.length/2,.012,z+.122+i*.146,w.length,.043,.015,iron)
    e.asset('AYO body and east recess',home,solid=True)
    angle=atan2(house_high-97.893,16.207)
    rot=Matrix.Rotation(angle,3,'X')
    cover.box((430.796,-774.785,rz(-774.785)),(10.388,16.764,.142),iron,rot)
    for i in range(32):
        cover.box((425.702+i*.328,-774.785,rz(-774.785)+.084),(.039,16.763,.041),zinc,rot)
    cover.box((430.796,-783.102,97.839),(10.411,.124,.324),iron)
    cover.box((430.796,-766.471,house_high-.059),(10.417,.138,.329),iron)
    solar(cover,430.796,-775.594,rz(-775.594)+.166,5.164,3.171,angle,5,2)
    e.asset('Pilot house standing seam roof and panels',cover)
    for i in range(6):
        x=426.067+1.894*i
        y=-782.631
        posts.box((x,y,96.121),(.189,.198,3.278),spruce)
        posts.box((x,y,94.567),(.247,.236,.391),zinc)
        posts.box((x,-781.588,97.617),(.164,2.689,.214),tan,rot)
        e.collider('Pilot house porch post',(x,y,96.121),(.19,.207,3.298))
    posts.box((430.796,-782.647,97.632),(9.913,.217,.194),spruce)
    posts.box((430.796,-781.592,94.638),(9.922,2.571,.246),cast)
    e.collider('Pilot house porch',(430.796,-781.592,94.638),(9.922,2.571,.246))
    for i in range(2):
        posts.box((430.798,-783.414+i*.359,94.531+i*.113),(1.923,.369,.217),cast)
        e.collider('Porch step',(430.798,-783.414+i*.359,94.531+i*.113),(1.923,.369,.217))
    face=Face((425.954,-780.511),(435.641,-780.464))
    for u in (3.283,6.351):
        opening(frames,face,u,96.204,2.006,.993)
        opening(frames,face,u,97.25,2.006,.738)
    opening(frames,face,4.811,97.249,1.113,.719,1)
    portal(frames,1033,435.349,-773.799,z,0,spruce)
    portal(frames,'porch',430.805,-780.607,z,-pi/2,spruce,False)
    for a,b in [(solid[-2],solid[-1]),(solid[4],solid[5])]:
        w=Face(a,b)
        for t in (.245,.681):
            opening(frames,w,w.length*t,96.371,1.387,1.156)
    e.asset('Timber porch',posts)
    e.asset('Pilot house transoms and openings',frames)
    e.paving(ground,430.046,431.492,-797.461,-783.586,1,11,[broom,cast])
    e.paving(ground,435.332,437.261,-774.581,-772.991,2,2,[cast])
    # Separate low solar racks to the right of the approach.
    for j in range(2):
        x,y=435.149,-788.726-3.602*j
        z0=e.ground(x,y)
        solar(ground,x,y,z0+.929,5.919,2.955,.317,6,2)
        for u in (-2.391,0,2.391):
            for v in (-1,1):
                ground.box((x+u,y+v,z0+.419+v*.154),(.063,.073,.97+v*.298),zinc)
        e.collider('Solar rack',(x,y,z0+.907),(5.919,2.953,.139),.317,'X')
    e.asset('Walk and solar racks',ground)

    station,roof,lines,bays,walk=Form(),Form(),Form(),Form(),Form()
    chalk=e.paint('White battens',(.741,.738,.709),.623,.015)
    shingle=e.paint('Brown shingle',(.143,.088,.059),.804,.027)
    yellow=e.paint('Safety yellow',(.835,.473,.016),.434,.119)
    red=e.paint('Red plaque',(.516,.013,.009),.414,.193)
    p0=p[:9]+[(434.718,-748.632),(433.144,-748.632),(433.144,-746.657),
              (434.717,-746.657),p[9]]
    e.body(station,p0,93.644,97.495,cream,asphalt,cream)
    e.body(station,p[:4]+[(431.24,-752.166)],97.493,98.458,ivory,asphalt,chalk)
    e.asset('Station frame and entry alcove',station,solid=True)
    for i,(a,b) in enumerate(zip(p0,p0[1:]+p0[:1])):
        w=Face(a,b)
        z=98.447 if i in (0,1,2,3) else 97.512
        if i!=1:
            for j in range(5):
                w.box(lines,w.length/2,.043,94.364+j*.193,w.length,.127,.176,ivory)
            w.box(lines,w.length/2,.067,95.327,w.length,.154,.134,chalk)
            n=round(w.length/.261)
            for j in range(n):
                w.box(lines,(j+.5)*w.length/n,.044,(95.381+z)/2,.044,.112,z-95.381,chalk)
        w.box(lines,w.length/2,.012,94.108,w.length,.174,.291,cast)
        w.box(lines,0,.089,(z+94.107)/2,.154,.194,z-94.107,chalk)
    e.asset('Five base boards and vertical battens',lines)

    def hip(x0,x1,y0,y1,z,h,long):
        x,y=(x0+x1)/2,(y0+y1)/2
        u=max(.122,(x1-x0-y1+y0)/2) if long=='x' else 0
        v=max(.122,(y1-y0-x1+x0)/2) if long=='y' else 0
        rim=[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
        a,b=(x-u,y-v,h),(x+u,y+v,h)
        faces=[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)] if u else [
               (0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)]
        roof.add(rim+[a,b],faces,shingle)
        roof.stem(a,b,.069,.069,asphalt,8)
        for j,c in enumerate(rim):
            d=rim[(j+1)%4]
            w=Face(c[:2],d[:2])
            w.box(roof,w.length/2,-.357,z-.119,w.length,.742,.216,chalk)
            w.box(roof,w.length/2,.049,z-.042,w.length+.092,.127,.127,iron)
            tip=a if ((j in (0,3)) if u else j<2) else b
            tip2=a if ((((j+1)%4) in (0,3)) if u else (j+1)%4<2) else b
            roof.stem(c,tip,.067,.067,shingle,8)
            for k in range(16):
                t=(k+.5)/16
                v0=Vector(c).lerp(Vector(tip),t)
                v1=Vector(d).lerp(Vector(tip2),t)
                roof.stem(v0,v1,.017,.017,asphalt,6)
    hip(420.462,431.796,-752.521,-736.505,98.614,high,'y')
    hip(425.018,440.546,-758.302,-749.262,97.683,99.134,'x')
    hip(429.661,435.156,-750.128,-742.893,97.671,98.494,'y')
    e.asset('Brown hipped roofs and dark gutters',roof)
    # The ambulance bays face the north apron. Both overhead doors
    # have an oblong light, panel stiles and a red plate at eye level.
    for x in (423.761,428.548):
        z=e.ground(x,-737.022)
        bays.box((x,-737.004,z+1.989),(4.227,.183,4.009),gap)
        for j in range(8):
            bays.box((x,-736.898,z+.256+j*.483),(4.009,.117,.461),chalk)
            for k in range(4):
                bays.box((x+(k-1.5)*.986,-736.835,z+.257+j*.483),(.873,.034,.331),ivory)
        for r,k,y in [(.188,iron,-736.803),(.154,glass[2],-736.763)]:
            ring=[(x+s*.766+r*cos(t),y,z+1.738+r*sin(t))
                  for s,a in [(1,-pi/2),(-1,pi/2)] for t in [a+j*pi/12 for j in range(13)]]
            bays.add(ring,[tuple(reversed(range(len(ring))))],k)
        bays.box((x,-736.796,z+2.289),(.661,.024,.251),red)
        bays.box((x,-736.827,z+4.091),(.634,.284,.177),iron)
        bays.box((x,-736.678,z+4.052),(.531,.024,.079),opal)
    for x in (421.362,426.142,430.899):
        z=e.ground(x,-736.447)
        bays.stem((x,-736.447,z-.023),(x,-736.447,z+1.047),.101,.101,yellow,14)
        e.collider('Apron post',(x,-736.447,z+.525),(.201,.201,1.059))
    portal(bays,616,433.249,-747.662,e.ground(433.249,-747.662)+.038,0,trim)
    for idx,y in [(1031,-745.021),(1032,-747.263)]:
        portal(bays,idx,420.856,y,e.ground(420.856,y)+.029,pi,trim)
    for i in (6,7):
        w=Face(p[i],p[i+1])
        for t in ((.192,.517,.833) if i==6 else (.295,.712)):
            opening(bays,w,w.length*t,96.025,1.729,1.161)
    bays.box((434.824,-745.999,96.631),(.084,.812,.296),blue)
    e.text('2333',434.881,-745.996,96.633,.594,white,0)
    e.asset('Pair of bay doors, three posts and personnel entrances',bays)
    e.paving(walk,433.183,436.724,-748.521,-746.834,3,2,[cast,broom])
    e.paving(walk,436.751,453.622,-748.508,-747.163,14,1,[cast,broom,broom])
    e.paving(walk,420.864,431.449,-737.078,-729.461,7,6,[asphalt])
    for x in (421.346,426.053,426.234,430.883):
        for j in range(6):
            y=-736.469+j*1.259
            walk.box((x,y,e.ground(x,y)+.047),(.079,1.26,.013),yellow)
    e.asset('Marked apron and entrance walks',walk)
    return e.finish([('AmbulanceStation',433.153,-726.178,(426.536,-737.051,97.076),23.211),
                     ('AyoHouse',428.221,-795.354,(430.927,-781.102,96.052),25.163)],
                    uids=[UID,HOUSE],station_high_m=round(high,4),house_high_m=round(house_high,4))
