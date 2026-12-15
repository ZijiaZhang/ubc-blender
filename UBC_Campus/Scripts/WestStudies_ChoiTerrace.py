"""C.K. Choi. South Stone Garden and the planted drainage strip."""
from math import cos, sin, pi
from WestStudies_Farm import Edge, SCANS, span
from WestStudies_GeographyWalk import edging, drain, guide

VIEWS = ('ChoiTerrace','ChoiSteps')

# Original simplified strokes in a 10 by 10 design square, top down.
# Each raised boulder has one character. No photograph-derived surface.
MARKS = (
    '30 14 05|22 29|52 92|47 97',  # 仁
    '10 21|60 51|11 81|22 72|03 93|51 53|24 05|15 87|26 29 18|06 95|54 76 99 98|96 58|74 85',  # 義
    '10 21|02 32 05|23 29|24 35|41 44 94 91 41|60 64|80 84|42 92|45 95|46 48 98 96 46|58 59|88 89|39 99',  # 禮
    '10 02|11 41|21 23 05|03 43|23 44|61 65 95 91 61|26 29 89 86 26|27 87',  # 智
    '30 14 05|23 29|50 61|32 92|43 83|45 85|47 49 89 87 47'  # 信
)


def stone(k,i,x,y,w,H,angle):
    a,b = cos(angle),sin(angle)
    f = span((x-w*a/2,y-w*b/2),(x+w*a/2,y+w*b/2))
    z = k.z((x,y))
    r = k.r
    # A nearly level central field, ring of chipped shoulders and free
    # taper behind. Preserve a broad continuous patch for the gilt strokes.
    outline = [(-.31,-.108),(.303,-.108),(.481,.209),(.451,.716),
               (.338,.943),(.123,1.),(-.213,.963),(-.433,.792),(-.479,.379)]
    points = []
    for factor,off in [(.868,.254),(1.,.061),(.973,-.146),(.756,-.347)]:
        for u,h in outline:
            d = off+(r.uniform(-.042,.037) if factor!=.868 else 0)
            points.append(f.p(d,w*(.5+u*factor+r.uniform(-.019,.019)),
                              z+H*(.45+factor*(h-.45)+r.uniform(-.021,.022))))
    n = len(outline)
    faces = [tuple(range(n)),tuple(reversed(range(3*n,4*n)))]
    for j in range(3):
        for a in range(n):
            p,q = j*n+a,j*n+(a+1)%n
            faces.extend(((p,p+n,q+n),(p,q+n,q)))
    k.solid.add(points,faces,k.lib[4 if i%2 else 6])
    side = min(w*.479,H*.343)
    for stroke in MARKS[i].split('|'):
        p = [f.p(.261,.5*w+(int(v[0])-4.5)*side/9,z+H*.555+(4.5-int(v[1]))*side/9)
             for v in stroke.split()]
        for a,b in zip(p,p[1:]):
            k.fittings.stem(a,b,side*.023,side*.019,k.lib[2][1],7)


def bell(k,x,y):
    z = k.z((x,y))
    cast,al,bronze = k.lib[4],k.lib[9],k.lib[11]
    for s in (-1,1):
        k.solid.box((x+s*.843,y,z+1.397),(.282,.652,2.966),cast)
        k.strip.box((x+s*.843,y,z+.062),(.409,.744,.324),k.lib[0][1])
        k.strip.box((x+s*.843,y-.344,z+2.12),(.164,.044,.362),al)
    k.solid.box((x,y,z+2.916),(2.127,.726,.197),cast)
    profile = [(.49,.525),(.517,.583),(.479,.712),(.411,1.221),
               (.383,1.659),(.354,1.893),(.217,2.127),(.083,2.19),(.074,2.868)]
    for (r,h),(R,H) in zip(profile,profile[1:]):
        k.solid.stem((x,y,z+h),(x,y,z+H),r,R,bronze,20)
    for t,r in ((.687,.502),(.751,.494),(1.319,.429),(1.378,.427),(1.852,.382)):
        k.fittings.stem((x,y,z+t),(x,y,z+t+.027),r,r-.002,bronze,20)


def build(scene):
    k = Edge(scene,'ChoiTerraceMall','Stone Garden',
             'UBC VBL10338, plaza 1281, bed 2826, lawn 12236. SPPGA 2023 restoration. TCLF.',
             ['VBL10338'])
    # South lip of lawn 12236 behind the pedestrian plaza. The large
    # continuous hardscape polygon projects south to y=85.1.
    k.tile((-286.819,87.894),(-272.393,87.877),3.351,15,4)
    k.tile((-281.972,90.172),(-272.396,90.134),1.096,10)
    bell(k,-284.379,89.163)
    for i,settings in enumerate([
             (-281.818,90.453,1.071,1.776,-.147),(-279.801,90.857,1.164,1.536,-.075),
             (-277.729,90.826,1.159,1.983,.122),(-275.612,90.769,1.282,1.653,.163),
             (-273.683,91.358,1.064,1.845,.381)]):
        stone(k,i,*settings)
    k.stats['monoliths'] = 5
    for j in range(77):
        q = k.r.uniform(-279.869,-272.87),k.r.uniform(92.881,94.193)
        k.tuft(q,k.r.uniform(.189,.498),k.r.uniform(.261,.677))
    # Do not occupy the eastern footway or the bike hoops. The gravel
    # bed begins beyond them. Give each sedge clump separate upright spikes.
    k.tile((-272.109,131.611),(-271.149,131.621),2.811,3,5)
    drain(k,(-271.612,130.234),(-271.612,132.981))
    k.tile((-273.504,143.262),(-273.539,181.918),1.826,38,2,k.lib[6],.018)
    edging(k,(-272.409,143.311),(-272.423,181.931),.071,.113)
    for j in range(164):
        x,y = k.r.uniform(-274.061,-272.901),k.r.uniform(143.574,181.674)
        z = k.z((x,y))
        H = k.r.uniform(.227,.793)
        k.tuft((x,y),k.r.uniform(.159,.333),H)
        for t in range(3):
            a = j*.342+t*2.094
            tip = (x+.147*cos(a),y+.147*sin(a),z+H*k.r.uniform(.93,1.371))
            k.foliage.stem((x,y,z),tip,.015,.004,k.tones[t],4)
        if j%3==0:
            k.strip.crown((x+.216,y,z+.039),(.122,.149,.058),k.lib[4],k.r,1)
    # Gravel under the western projection, with open access at both exits.
    k.tile((-288.832,129.566),(-288.853,134.838),2.158,6,2,k.lib[6])
    k.tile((-287.704,130.131),(-284.792,130.141),1.163,4,2,k.lib[6])
    for x,y in [(-286.912,89.322),(-272.772,143.842),(-290.273,133.358)]:
        guide(k,(x,y))
    z = k.z((-277.72,90.813))
    h = k.z((-273.116,152.122))
    return k.publish([(VIEWS[0],-276.911,85.722,(-278.339,90.834,z+1.017),20.673),
                      (VIEWS[1],-270.446,141.243,(-273.524,151.541,h+1.948),24.715)])
