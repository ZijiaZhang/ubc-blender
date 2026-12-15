"""Volkoff passage from Chemistry past Hennings and Hebb."""
from math import cos,sin,pi,tau
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_BeatyGarden import Planting,LEAF,UP
from ScienceStudies_StormGarden import strip,cover,hydrant
from ScienceStudies_Biomedical import Exterior

UID='VBL10359'
MODULE='VolkoffMall'
VIEWS=('VolkoffWalk','VolkoffWest')


def wheeler(e,f,x,y,blue,lid,rubber,accent,sgn=1):
    """Small taper, axle below the rear corners, pressed lid and grab bar."""
    z=e.ground(x,y)
    p=Vector((x,y,z))
    def q(u,d,h):return p+Vector((u,d*sgn,h))
    def box(u,d,h,w,t,r,k):f.box(q(u,d,h),(w,t,r),k)
    def corners(scale,h):
        return [p+Vector((u*scale,d*scale,h)) for u,d in
                ((-.304,-.319),(.304,-.319),(.304,.319),(-.304,.319))]
    v=corners(.701,.097)+corners(1.,.974)
    f.add(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)],blue)
    box(0,0,.893,.612,.667,.053,blue)
    box(0,0,.983,.661,.708,.057,lid)
    box(0,-.352,1.002,.392,.084,.029,lid)
    box(0,-.308,.771,.227,.014,.149,accent)
    for u in (-.255,.255):
        f.stem(q(u-.047,.193,.109),q(u+.047,.193,.109),.104,.104,rubber,14)
        f.stem(q(u-.051,.193,.109),q(u+.051,.193,.109),.049,.049,lid,12)
        box(u,.356,.964,.062,.183,.071,blue)
        box(u*.651,.052,1.011,.036,.483,.027,lid)
    f.stem(q(-.286,.419,.954),q(.286,.419,.954),.019,.019,rubber,9)
    e.collider('Wheeled bin',p+UP*.53,(.653,.717,1.011))


def hoops(e,f,centres,k):
    for x,y in centres:
        z=e.ground(x,y)
        def pt(a):return (x,y+.364*cos(a),z+.501+.364*sin(a))
        for s in (-1,1):
            yy=y+s*.364
            g=e.ground(x,yy)
            f.stem((x,yy,g-.033),(x,yy,z+.504),.029,.029,k,10)
            f.stem((x,yy,g+.013),(x,yy,g+.055),.073,.071,k,12)
        for i in range(12):f.stem(pt(pi*i/12),pt(pi*(i+1)/12),.029,.029,k,9)
        e.collider('Hoop',(x,y,z+.431),(.089,.792,.877))


def build(scene):
    e=Exterior(scene,'HENN',UID,'479 | Physics · Volkoff Walk',MODULE)
    e.code='VLKF'
    e.col['sources']='UBCV 3946 3981 4364 6846, HENN/HEBB, UBC Studios June 2022'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    white=e.use('IBLC | Porcelain')
    iron=e.use('Street | Graphite')
    steel=e.use('Garden | Aluminium')
    black=e.use('IBLC | Shadow')
    zinc=e.use('Garden | Pewter')
    timber=e.use('Garden | Cedar',1.5)
    opal=e.use('Southern | Opal globe')
    blue=e.paint('Cobalt bins',(.027,.103,.319),.446,.018)
    navy=e.paint('Dark blue polyethylene',(.017,.048,.184),.451,.012)
    red=e.paint('Signal red',(.508,.021,.013),.423,.19)
    yellow=e.paint('Yellow enamel',(.824,.547,.031),.39,.216)
    g=e.ground
    path,parts=Form(),Form()
    tones=(pale,pale,cast)
    # Keep the dark west asphalt. Concrete joints follow the eastward fall.
    for a,b,n in ((35.931,55.119,14),(55.394,72.452,13),(72.452,94.159,16)):
        slope=(b-a)*.00253
        y=-168.611+(a-35.931)*.00253
        strip(e,path,(a,y),(b,y+slope),(b,y+slope+5.309),(a,y+5.309),n,4,tones)
        strip(e,path,(a,y-.257),(b,y+slope-.257),(b,y+slope-.007),(a,y-.007),n,1,[cast])
    strip(e,path,(55.125,-168.824),(55.383,-168.824),(55.383,-163.257),(55.125,-163.257),
          1,4,[cast])
    strip(e,path,(5.117,-164.137),(22.071,-164.069),(22.071,-162.609),(5.117,-162.657),15,2,tones)
    strip(e,path,(55.063,-174.493),(56.431,-174.516),(56.329,-168.819),(55.053,-168.821),
          2,6,tones)
    for x,y in ((26.538,-164.296),(67.059,-163.533),(88.804,-168.053)):
        cover(e,parts,x,y,zinc,iron,black)
    e.asset('Eastern joints and service aprons',path)
    e.asset('Lane · catch basins',parts)
    # The bridge remains open across the service route. Keep the bollard
    # row below Hebb and the rack curb south of the traffic line.
    furniture,bins,rail=Form(),Form(),Form()
    for i in range(9):
        x=42.323+1.423*i
        y=-169.082+.002*i
        z=g(x,y)
        furniture.box((x,y,z+.464),(.117,.117,.962),iron)
        furniture.box((x,y,z+.853),(.126,.126,.039),zinc)
        furniture.box((x,y,z+.949),(.119,.119,.017),black)
        furniture.box((x,y,z+.032),(.204,.204,.063),iron)
        e.collider('Square bollard',(x,y,z+.479),(.142,.142,.979))
    hoops(e,rail,[(57.407+j*1.166,-169.507) for j in range(7)],steel)
    for j in range(9):
        x=56.875+j*.997
        y=-170.099
        z=g(x,y)
        rail.box((x,y,z+.031),(.991,.214,.251),pale)
    for i in range(5):
        wheeler(e,bins,18.113+i*.791,-163.094-.036*sin(i*1.92),blue,navy,black,white)
    hydrant(e,furniture,23.886,-170.083,red,yellow,steel,iron)
    hydrant(e,furniture,89.722,-169.706,red,red,steel,iron)
    wheeler(e,bins,88.513,-169.617,iron,black,black,white,-1)
    e.asset('Posts and hydrants',furniture,.003)
    e.asset('Hennings · rolling bins and Hebb litter bin',bins)
    e.asset('Cycle hoops and low curb',rail)

    # Hennings · wire-mesh guard already belongs to ChemistryLane. Return
    # two tubular handrails toward the 909 doorway in the break beside it.
    wall,approach=Form(),Form()
    for x in (22.472,25.307):
        prev=None
        for i in range(4):
            y=-161.934-i*.891
            z=g(x,y)
            t=Vector((x,y,z+.93))
            approach.stem((x,y,z-.031),t,.021,.021,iron,9)
            if prev is not None:
                for dz in (0,.462):
                    approach.stem(prev-UP*dz,t-UP*dz,.021,.021,iron,9)
            prev=t
    for j in range(2):
        y=-164.326-j*.371
        x=23.873
        z=g(x,y)+.048
        approach.box((x,y,z-.121),(2.716,.387,.243),pale)
        approach.box((x,y-.127,z+.002),(2.682,.045,.017),zinc)
    for x,y in ((35.917,-162.347),(49.16,-160.99),(56.23,-159.445),
                (59.586,-162.995),(62.13,-162.982)):
        z=g(x,y-.72)
        wall.box((x,y-.356,z+2.296),(.273,.211,.301),iron)
        wall.stem((x,y-.456,z+2.296),(x,y-.496,z+2.296),.135,.142,steel,17)
        wall.stem((x,y-.497,z+2.296),(x,y-.537,z+2.296),.119,.109,opal,17)
    for x,y in ((40.934,-161.043),(46.539,-161.043),(55.755,-159.437)):
        z=g(x,y-1)
        wall.box((x,y-.488,z+1.417),(1.569,.157,1.874),iron)
        for i in range(22):
            wall.box((x,y-.594,z+.572+i*.081),(1.553,.114,.054),white)
    # Recessed signs and switch pedestal near the east end.
    wall.box((72.841,-171.119,88.659),(.116,1.049,.379),black)
    e.text('HEBB 100',72.778,-171.119,88.663,.837,white,pi)
    wall.box((72.841,-171.374,88.227),(.114,.308,.364),blue)
    wall.box((72.841,-171.119,89.184),(.174,.219,.316),iron)
    wall.box((72.792,-171.119,89.012),(.139,.204,.044),opal)
    x,y=71.472,-170.615
    z=g(x,y)
    wall.box((x,y,z+.511),(.131,.129,1.089),zinc)
    wall.stem((x-.067,y,z+.912),(x-.092,y,z+.912),.071,.071,steel,18)
    e.collider('Door switch',(x,y,z+.517),(.146,.142,1.086))
    e.asset('HEBB 100 and Hennings service lights',wall)
    e.asset('Lower landing · tubular returns',approach)
    plants=Planting(e)
    branch=Form()
    r=e.rng
    for a,b,count in ((65.358,87.138,65),(87.234,91.15,16)):
        for i in range(count):
            x=a+(b-a)*(i+.5)/count
            y=-161.954+r.uniform(-.221,.192)
            h=.816+.179*sin(i*.864)+r.uniform(-.173,.186)
            plants.bush(branch,x,y,g(x,y),h,timber)
            for j in range(4):
                u=x+r.uniform(-.181,.181)
                v=y+r.uniform(-.501,.321)
                plants.tuft(u,v,g(u,v),r.uniform(.179,.439),LEAF,7)
    for j in range(39):
        x=r.uniform(2.921,4.087)
        y=r.uniform(-164.02,-161.626)
        plants.tuft(x,y,g(x,y),r.uniform(.278,.716),LEAF,13)
    leaves=plants.finish('East shrubs and corner bed','UBCV 11942 and 2721')
    e.asset('Hennings · woody stems',branch)
    return e.finish([('VolkoffWalk',70.154,-166.535,(53.212,-166.778,89.266),21.5),
                     ('VolkoffWest',7.469,-166.746,(23.714,-162.969,88.802),24.3)],
                    plant_triangles=leaves,bicycle_hoops=7,square_posts=9)
