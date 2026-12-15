"""Medical Sciences Block C to Woodward Library and the IRC stair."""
from math import sin,cos,pi,atan2,hypot
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_StormGarden import strip
from ScienceStudies_Volkoff import hoops
from ScienceStudies_BeatyGarden import Planting,LEAF,UP

UID='VBL10094'
MODULE='MedicalCourtMall'
VIEWS=('MedicalCourt','MedicalSteps')


def low_light(e,f,x,y,h,ash,opal):
    z=e.ground(x,y)
    for a,b,r,s,k in ((-.088,.076,.127,.123,ash),(.075,h-.184,.094,.094,ash),
                      (h-.184,h-.041,.093,.093,opal),(h-.041,h,.102,.096,ash)):
        f.stem((x,y,z+a),(x,y,z+b),r,s,k,14)
    for i in range(3):
        q=z+h-.171+.054*i
        f.stem((x,y,q),(x,y,q+.009),.097,.097,ash,14)
    e.collider('Path bollard',(x,y,z+h/2),(.212,.212,h))


def seat(e,f,x,y,L,stone,slat):
    z=e.ground(x,y)
    for d in (-1,1):
        u=x+d*L*.333
        low=e.ground(u,y)-.126
        f.box((u,y,(low+z+.36)*.5),(.221,.478,z+.36-low),stone)
    if slat:
        for i in range(6):f.box((x,y+(i-2.5)*.089,z+.401),(L,.077,.086),slat)
    else:
        f.box((x,y,z+.421),(L,.548,.145),stone)
    e.collider('Bench',(x,y,z+.297),(L,.548,.392))


def build(scene):
    e=Exterior(scene,'MEDC',UID,'519 | Health Sciences Mall · Medical Sciences court',MODULE)
    e.code='MEDY'
    e.col['sources']='UBCV routes 3825, 652, 3836, 642, 645 and Google May 2016, July 2019'
    pale=e.use('Science | Pale aggregate',1.79)
    cast=e.use('Science | Patched concrete',1.97)
    silver=e.use('Garden | Aluminium')
    ash=e.use('Garden | Pewter')
    iron=e.use('Street | Graphite')
    opal=e.use('Southern | Opal globe')
    white=e.use('IBLC | Porcelain')
    wood=e.use('Science | Aged seat',1.57)
    navy=e.paint('Map navy',(.011,.035,.112),.461,.311)
    teal=e.paint('Map greens',(.113,.223,.141),.681,.037)
    buff=e.paint('Map grey',(.342,.38,.384),.712,.026)
    path,frame,sign,beds=Form(),Form(),Form(),Form()
    tones=(cast,pale,pale,pale)
    strip(e,path,(215.492,-452.729),(260.991,-452.618),(260.991,-449.318),
          (215.492,-449.417),37,3,tones)
    strip(e,path,(260.991,-452.618),(268.273,-451.082),(267.672,-447.934),
          (260.991,-449.318),6,3,tones)
    strip(e,path,(251.996,-449.311),(253.883,-449.311),(253.88,-446.184),
          (251.996,-446.184),2,4,tones)
    strip(e,path,(251.996,-446.172),(265.097,-446.172),(265.097,-444.887),
          (251.996,-444.887),14,2,tones)
    strip(e,path,(265.112,-448.326),(267.701,-447.921),(267.793,-445.598),
          (265.111,-445.598),2,3,tones)
    strip(e,path,(266.321,-454.532),(269.816,-454.517),(268.268,-451.114),
          (265.954,-451.616),3,4,tones)
    e.paving(path,248.039,255.661,-457.483,-452.801,8,4,tones)
    e.asset('Walk, diagonal returns and 3836 ramp',path)
    # Leave the earlier three MEDC treads and ten IRC treads intact.
    hoops(e,frame,[(248.68+i*1.231,-455.519) for i in range(6)],silver)
    seat(e,frame,260.042,-455.664,2.831,cast,wood)
    seat(e,frame,249.667,-444.009,2.651,pale,None)
    for x,y in ((254.274,-447.961),(264.662,-447.628)):
        low_light(e,frame,x,y,.886,ash,opal)
    e.asset('Hoops, paired path lamps and seats',frame,.003)

    # A small local diagram on the south-facing totem. These rectangles
    # follow the relative positions of the four buildings at this crossing.
    x,y=240.87,-448.719
    z=e.ground(x,y)
    sign.box((x,y,z+1.161),(.781,.119,2.441),navy)
    sign.box((x,y-.067,z+1.412),(.691,.024,1.185),white)
    for s in (-1,1):
        sign.box((x+s*.391,y,z+1.169),(.032,.156,2.389),ash)
    for u,v,w,h,k in ((-.183,.421,.101,.251,buff),(.121,.364,.314,.171,buff),
                      (.116,.19,.335,.087,teal),(-.201,-.237,.157,.329,buff),
                      (.067,-.199,.236,.261,buff),(.226,-.239,.073,.324,buff),
                      (.112,-.028,.396,.051,teal),(-.067,.32,.046,.411,teal)):
        sign.box((x+u,y-.084,z+1.412+v),(w,.011,h),k)
    e.text('UBC',x-.204,y-.067,z+2.196,.254,white,-pi/2)
    e.text('Health Sciences Mall',x,y-.069,z+.64,.638,white,-pi/2)
    e.collider('Map totem',(x,y,z+1.177),(.827,.142,2.389))
    e.asset('Medical Sciences · map totem',sign)
    leaves=Planting(e)
    g=e.ground
    r=e.rng
    for a,b,c,d,n in ((221.63,238.816,-448.498,-443.298,141),
                      (222.441,241.047,-457.619,-454.558,98),
                      (242.776,247.76,-456.98,-454.469,26)):
        for i in range(n):
            x,y=r.uniform(a,b),r.uniform(c,d)
            z=g(x,y)
            leaves.bush(beds,x,y,z,r.uniform(.434,1.084),wood)
            leaves.tuft(x,y,z,r.uniform(.206,.471),LEAF,9)
    count=leaves.finish('Evergreen walk · broadleaf tips','UBC 2425 and 2446')
    e.asset('Evergreen walk · twigs',beds)
    return e.finish([('MedicalCourt',226.649,-451.061,(241.258,-448.417,92.427),23.6),
                     ('MedicalSteps',258.032,-450.874,(266.031,-442.397,91.92),22.4)],
                    plant_triangles=count,bicycle_hoops=6)
