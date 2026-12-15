"""Two Botanical Garden wetland margins in the v066 public realm study. Pending user testing."""
from math import sin,pi,tau,ceil
from mathutils import Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import SCANS
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,EDGE
from LandscapeStudies_Gateways import fern
from LandscapeStudies_Nest import radial
from LandscapeStudies_Shore import edges
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nobel import ground
from LandscapeStudies_Village import WATER
from LandscapeStudies_Wordsworth import water_assets
from Maquette import Form


MODULE="BotanicalWetlands"
VIEWS=("LawnPond","AsianCove")
HEAD="Garden pond | Cattail spikes"
STEM="Garden pond | Flower stalks"
LAWN=((-318.88,-1551.65),(-317.87,-1552.88),(-313.95,-1553.28),(-312.44,-1552.82),
           (-311.58,-1551.44),(-309.6,-1539.43),(-310.5,-1530.11),(-309.31,-1524.22),
           (-310.13,-1515.32),(-312.88,-1504.87),(-311.19,-1493.69),(-311.02,-1486.45),
           (-311.58,-1482.86),(-314.34,-1475.57),(-316.32,-1473.88),(-318.07,-1473.78),
           (-319.49,-1474.64),(-320.55,-1476.83),(-321.64,-1482.18),(-322.47,-1491.74),
           (-321.91,-1497.53),(-319.39,-1505.82),(-320.57,-1520.59),(-319.94,-1522.41),
           (-318.12,-1524.36),(-317.85,-1526.65),(-320.12,-1539.7),(-319.82,-1547.93))
# The southern edge of VWF10014 yields to the through trail 306.
ASIAN=((-506.11,-1427.05),(-508.16,-1426.96),(-508.17,-1426.13),(-509.77,-1425.07),
           (-510.41,-1423.55),(-510.64,-1420.43),(-511.85,-1418.51),(-520.8,-1410.76),
           (-521.71,-1410.74),(-523.19,-1409.52),(-524.58,-1409.52),(-525.69,-1410.2),
           (-526.35,-1411.94),(-528.07,-1414.05),(-531.66,-1413.26),(-534.46,-1414.29),
           (-537.1,-1417.33),(-537.99,-1419.4),(-537.94,-1421.99),(-536.68,-1424.38),
           (-534.4,-1425.95),(-531.93,-1426.31),(-529.21,-1425.38),(-527.6,-1423.78),
           (-526.76,-1421.87),(-526.65,-1418.87),(-525.29,-1418.53),(-524.11,-1418.88),
           (-522.96,-1420.54),(-523.51,-1423.57),(-522.67,-1425.7),(-520.94,-1427.11),
           (-517.87,-1427.25),(-516.55,-1428.31),(-516.09,-1429.85),(-516.66,-1431.51),
           (-517.94,-1432.44),(-519.36,-1432.3),(-520.93,-1433.2),(-524.05,-1436.46),
           (-525.31,-1439.34),(-525.7,-1442),(-525.38,-1443.04),(-522.71,-1445.05),
           (-519.23,-1447.8),(-515.81,-1452.57),(-515.01,-1452.95),(-505.07,-1453.48),
           (-503.35,-1452.87),(-501.42,-1451),(-500.66,-1447.84),(-502.02,-1444.69),
           (-504.39,-1443.19),(-506.21,-1443.75),(-508.24,-1443.36),(-509.93,-1442.07),
           (-510.67,-1440.78),(-510.67,-1439.46),(-509.91,-1439.36),(-507.39,-1435.36),
           (-507.48,-1434.08),(-506.08,-1432.97),(-505.88,-1432.13),(-503.36,-1431.46),
           (-502.25,-1429.71),(-502.24,-1428.83),(-503.16,-1427.65),(-505.65,-1427.54))


def blade(g,p,d,h,radius,width,tone):
    """Fold a long leaf at its midrib. The free outer end bends back down."""
    w=UP.cross(d)
    r=g.rng
    curl=h*r.uniform(.063,.193)
    for i in range(9):
        t=i/8.
        q=p+UP*(h*t-curl*t**4)+d*(radius*(.207*t+.793*t*t))
        breadth=width*(.512+.548*sin(pi*t)-.485*t**3)
        pts=(q-w*breadth,q+UP*breadth*.34,q+w*breadth)
        if i:
            tint=.45+.55*t
            g.part(prev+pts,[(0,1,4),(0,4,3),(1,2,5),(1,5,4)],tone,
                   [.644*tint,tint,.805*tint,.747*tint,1.085*tint,.88*tint])
        prev=pts


def flower(g,tip,d,tone):
    # An iris has three long falls and three shorter upright standards.
    for j in range(3):
        for upright in (True,False):
            u=radial(d+j*tau/3+(.761 if upright else .0))
            w=UP.cross(u)
            for i in range(6):
                t=i*.2
                if upright:p=tip+UP*(.069*t)+u*(.036*t)
                else:p=tip+u*(.093*t)+UP*(.106*t-.135*t*t)
                r=(.013 if upright else .029)*(.109+sin(pi*t*.923))
                points=(p-w*r,p+UP*.004,p+w*r)
                if i:
                    g.part(previous+points,[(0,1,4),(0,4,3),(1,2,5),(1,5,4)],
                           tone,[.863,1.,.925,1.,1.12,1.039])
                    if not upright and i<3:
                        g.part([previous[1]+w*.004+UP*.001,previous[1]-w*.004+UP*.001,
                                p-w*.003+UP*.006,p+w*.003+UP*.006],
                               [(0,1,2),(0,2,3)],(.729,.482,.071),[1.,.755,.886,1.])
                previous=points


def marginal(g,f,p,iris):
    r=g.rng
    count=r.randrange(3,7)
    for i in range(count):
        root=p+radial(i*2.39)*r.uniform(.033,.178)
        a=r.random()*tau
        h=r.uniform(.429,.633) if iris else r.uniform(.788,1.227)
        normal=r.choice(((.042,.137,.083),(.071,.132,.033),(.106,.198,.045)))
        for j in range(5):
            blade(g,root,radial(a+j*2.399),h*r.uniform(.67,1.01),
                  h*r.uniform(.212,.422),r.uniform(.013,.021),normal)
        if r.random()<.411:continue
        q=root+UP*h+radial(a)*h*.111
        f.stem(root,q,.008,.006,STEM,6)
        if iris:
            flower(g,q,a,r.choice(((.287,.107,.487),(.177,.079,.314),(.347,.288,.502))))
        else:
            d=(q-root).normalized()
            f.stem(q,q+d*.018,.011,.019,HEAD,8)
            f.stem(q+d*.018,q+d*.131,.019,.018,HEAD,8)
            f.stem(q+d*.131,q+d*.146,.018,.009,HEAD,8)
            f.stem(q+d*.146,q+d*.211,.004,.002,STEM,6)


def waterline(site,outline,level):
    """Intersect horizontal water with small triangles sampled over the shared terrain."""
    samples=ground(site,(outline,),WATER,0.)
    f=Form()
    bank=[]
    for tri in samples.f:
        pts=[samples.v[j] for j in tri]
        cut=[]
        kept=[]
        for a,b in edges(pts):
            if (a.z<level)!=(b.z<level):
                u=a.lerp(b,(level-a.z)/(b.z-a.z))
                cut.append(u)
                kept.append(u)
            if b.z<level:kept.append(Vector((b.x,b.y,level)))
        faces=[(0,j,j+1) for j in range(1,len(kept)-1)
               if (kept[j]-kept[0]).cross(kept[j+1]-kept[0]).z>1.e-6]
        if faces:f.add(kept,faces,WATER)
        if len(cut)==2 and (cut[0]-cut[1]).length>.156:
            bank.append((cut[0]+cut[1])*.5)
    return f,bank


def wetland(site,name,outline,level,seed):
    water,bank=waterline(site,outline,level)
    plants=Understory(seed)
    r=plants.rng
    verge=Form()
    stems=Form()
    # At the low bank, continue the stone base down to the original grade.
    for a,b in edges(outline):
        a=Vector(a)
        b=Vector(b)
        side=(b-a).normalized().to_3d().cross(UP).xy
        count=max(1,ceil((b-a).length/.321))
        base=[site.pt(*a.lerp(b,i/count),-.047) for i in range(count+1)]
        for k,(u,v) in enumerate(zip(base,base[1:])):
            if min(u.z,v.z)>level:continue
            if max(u.z,v.z)>level:
                z=u.lerp(v,(level-u.z)/(v.z-u.z))
                if u.z>level:u=z
                else:v=z
            U,V=Vector((u.x,u.y,level)),Vector((v.x,v.y,level))
            if (U-V).length<.003:continue
            faces=[]
            if (u-U).length>.001:faces.append((0,1,3))
            if (v-V).length>.001:faces.append((1,2,3))
            if faces:verge.add((u,v,V,U),faces,EDGE)
            p=(U.xy+V.xy)*.5
            q=site.pt(*(p+side*r.uniform(.085,.225)),-.022)
            if site.hit(*q.xy)[1] in (16,17):continue
            rise=level-q.z
            n=max(1,ceil(rise/.215))
            for j in range(n):
                boulder(verge,r,q+UP*((j+.248)*rise/n),r.uniform(.206,.341),
                        EDGE if r.random()<.167 else STONE)
            if k%2==0:bank.append(q)
    # Break the upper bank planting into uneven clumps.
    occupied=set()
    for point in bank:
        cell=(int(point.x*1.333),int(point.y*1.333))
        if cell in occupied:continue
        occupied.add(cell)
        p=site.pt(*point.xy,-.047)
        if site.hit(*p.xy)[1] in (16,17):continue
        if seed==10014 and p.y< -1442:
            # Keep plants clear of the path crossing the old survey polygon.
            if p.x< -517 and p.y< -1448+(p.x+520)*(-.86):continue
        if r.random()<.142:fern(plants,p,r.uniform(.297,.568),5)
        for j in range(r.randrange(2,5)):
            s=p+radial(j*2.39996)*r.uniform(.045,.217)
            plants.sedge(site.pt(*s.xy,-.024),r.uniform(.21,.526),r.random()<.153)
        if r.random()<(.178 if seed==10002 else .228):
            marginal(plants,stems,p,seed==10014)
    site.put(name+" still water",water)
    site.put(name+" exposed banks",verge)
    site.put(name+" flower stems",stems)
    site.planting(name+" wetland margins",plants)


def build(scene):
    site=Garden(scene,"582 | Outbuildings · Cattail Pond and the Asian Garden",MODULE,
                "Garden wetlands","UBCV VWF10002 and VWF10014. Ground-derived summer levels.")
    water_assets()
    gm.basic(STEM,(.071,.116,.025),.649,.0,STEM)
    gm.basic(HEAD,(.101,.047,.022),.807,.0,HEAD)
    wetland(site,"Cattail Pond",LAWN,74.588,10002)
    wetland(site,"Asian Garden",ASIAN,69.062,10014)
    site.view(VIEWS[0],(-299.573,-1489.001),(-317.173,-1503.493,.347),35.127)
    site.view(VIEWS[1],(-513.19,-1412.853),(-523.427,-1416.54,.17),27.229)
    return dict(cameras=list(VIEWS),water=["VWF10002","VWF10014"],routes=[268,2214])
