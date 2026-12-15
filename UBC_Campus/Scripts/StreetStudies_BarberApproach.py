"""Barber west approach. Keep the v067 stair, landing and collision datum."""
from math import tau, sin, cos
from mathutils import Vector
from Maquette import Form
from Campus_Access import group, camera
from StreetStudies_Stadium import RoadDetail, SCANS
import Garden_Materials as gm

MODULE = 'BarberApproach'
VIEWS = ['BarberLanding', 'BarberStepsSide']
Y = -17.08
COURT, TOP = 86.40, 88.00
RISE = (TOP-COURT)/9.
B = ('https://www.google.com/maps/@?api=1&map_action=pano&viewpoint='
     '49.2673528%2C-123.2532006&heading=284&pitch=-36&fov=71')
S = ('https://www.google.com/maps/@?api=1&map_action=pano&viewpoint='
     '49.2672598%2C-123.2531977&heading=62&pitch=4&fov=72')


def grips(site,steel,seal):
    # Real_Barber railpos ends 176 mm below the short horizontal end
    # pieces. The two central steel rails continue directly into the stone.
    f = Form()
    for side in (-1,1):
        y = Y+side*2.11
        for x,z,base in ((25.69,COURT+RISE+.898,COURT),(30.47,TOP+.898,TOP)):
            f.stem((x,y,base-.058),(x,y,z-.173),.0298,.0298,steel,20)
            for h,t,r,R,k in ((-.012,.003,.047,.047,seal),(.003,.008,.042,.039,steel),
                               (.008,.01,.033,.032,seal)):
                f.stem((x,y,base+h),(x,y,base+t),r,R,k,20)
            site.block('Rail end',(x,y,(z+base)*.5),(.059,.059,z-base))
    site.put('Centre rail end posts and seals',f)


def inlay(site,insert):
    # Four strips per granite nosing. Keep the joint pitch from Real_Barber.
    # Their 2 mm relief is visual only. Stop the grooves at the metal sockets.
    f = Form()
    for k in range(9):
        x = 26.+k*.5
        z = COURT+(k+1)*RISE
        half = 8.26-.25*k
        count = round(half*2/1.27)
        gaps = []
        if k%2==0:
            span = 8.047-(k+.075)*.25
            gaps = [(-span-.077,-span+.077),(-2.187,-2.033),(2.033,2.187),(span-.077,span+.077)]
        for j in range(count):
            a,b = -half+2*half*j/count+.007,-half+2*half*(j+1)/count-.007
            cuts = sorted([a,b]+[p for pair in gaps for p in pair if a<p<b])
            for l,r in zip(cuts,cuts[1:]):
                if r-l<.012 or any(low<(l+r)*.5<high for low,high in gaps):
                    continue
                for i in range(4):
                    u = x+.009+.0185*i
                    f.box((u,Y+(l+r)*.5,z-.0003),(.0093,r-l,.0049),
                          site.rng.choice(insert))
    site.put('Grooved nosing inserts',f)


def drain_pair(site,rust,black):
    # Two dark cast discs on the penultimate tread, straddling the north
    # handrail. Leave the south tread plain as in the reverse view.
    f = Form()
    z = COURT+8*RISE
    for x,y in ((29.744,Y+1.642),(29.731,Y+2.624)):
        f.stem((x,y,z-.017),(x,y,z+.001),.086,.086,black,40)
        for r,width in ((.08,.005),(.069,.0025),(.058,.0026),(.047,.0024),
                        (.036,.0023),(.025,.0023),(.014,.0021)):
            def ring(t,d,h):
                return x+d*cos(t),y+d*sin(t),z+h
            for j in range(36):
                a,b = tau*j/36,tau*(j+1)/36
                pts = [ring(t,d,h) for h in (.0007,.004) for t,d in
                       ((a,r+width),(b,r+width),(b,r-width),(a,r-width))]
                f.add(pts,[(4,5,6,7),(0,1,5,4),(2,3,7,6)],rust)
        for j in range(4):
            a = tau*j/4+.221
            p = Vector((x+.076*cos(a),y+.076*sin(a),z+.0037))
            f.stem(p,p+Vector((0,0,.0011)),.0029,.0029,black,8)
    site.put('North tread iron drain rings',f)

def shoes(site,steel,seal):
    # Existing landing pane starts 430 mm into the first 1.073 m bay.
    # A low stainless channel seats its lower edge. Inward brackets hold
    # the second grip clear of both the glazing and the original top tube.
    f = Form()
    for sign in (-1,1):
        y = Y+sign*5.93
        for i in range(7):
            a = 30.73+1.073*(i+(.43 if i==0 else .01))
            b = 30.73+1.073*(i+1-(.2 if i==6 else .01))
            x = (a+b)*.5
            f.box((x,y,88.157),(b-a+.011,.042,.038),steel)
            f.box((x,y,88.176),(b-a,.018,.004),seal)
            for end in (a+.135,b-.135):
                centre = Vector((end,y,88.857))
                p = centre+Vector((0,-sign*.145,0))
                f.stem(centre+Vector((0,sign*.016,0)),centre-Vector((0,sign*.017,0)),
                       .031,.031,steel,14)
                f.stem(centre,p,.0095,.0095,steel,10)
                f.stem(p,p+Vector((0,0,.036)),.01,.01,steel,10)
        f.stem((31.138,y-sign*.145,88.894),(38.031,y-sign*.145,88.894),.021,.021,steel,18)
    site.put('Landing guard channels and grip',f)


def build(scene):
    col = group(scene,'603 | IKB · West stair fittings',MODULE)
    col['reference'] = 'S1 2019 and B 2022. Real_Barber nine rises with attached tread details.'
    site = RoadDetail(scene,col,(29.,Y,87.9),'Barber approach | ',6841)
    steel = site.use('Arrival | Stainless')
    seal = site.use('Arrival | Seal')
    rust = 'Barber approach | Aged iron'
    gm.basic(rust,(.151,.061,.039),.634,.481,rust)
    strips = []
    for j,v in enumerate((.052,.059,.074)):
        key = 'Barber approach | Grit '+str(j)
        gm.basic(key,(v,v*.953,v*.896),.911,.0,key)
        strips.append(key)
    grips(site,steel,seal)
    inlay(site,strips)
    drain_pair(site,rust,seal)
    shoes(site,steel,seal)
    # Raised terrace and lower stair court each have a fixed
    # model datum. Bare-earth terrain would put the first eye inside the stair.
    for name,eye,look,lens,source in (
            ('BarberLanding',(30.933,-17.302,89.639),(27.726,-14.379,86.979),25.23,B),
            ('BarberStepsSide',(23.818,-24.168,88.04),(29.589,-17.849,87.772),23.182,S)):
        ob = camera(col,name,eye,look,lens)
        ob.parent = site.frame
        ob['reference'] = source
    return dict(cameras=VIEWS,lamps=[],meshes=sum(ob.type=='MESH' for ob in col.objects),
                colliders=sum('collider' in ob for ob in col.objects))
