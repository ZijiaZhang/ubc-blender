"""The Stratford and The Bristol. Hampton Place apartment façades."""
from math import atan2, ceil, cos, pi, sin

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Panhellenic import hip


MODULE = 'StratfordMall'
UID = 'VBL10206'
VIEWS = ('StratfordTower','BristolCourt')
CAST = 'Architecture/concrete_wall_007_base.jpg'


def finishes(code):
    return {code+' | '+name: (CAST,tint) for name,tint in (
        ('Terracotta',[1.332,.439,.272]),('Grey stucco',[.909,1.014,1.013]),
        ('Stone',[1.419,1.27,1.067]),('Ivory',[1.837,1.756,1.564]),
        ('White concrete',[1.994,1.982,1.926]),('Asphalt',[.356,.379,.398]),
        ('Brown brick',[.843,.387,.278]),('Taupe siding',[.968,.841,.778]),
    )}


STRATFORD = (
    ((890.3908,-1450.3062),0.698671,31.3435,27.2365,[
        (894.7281,-1432.8087),(893.7193,-1431.4150),(892.3207,-1432.5627),(891.9298,-1431.9902),
        (884.9272,-1437.8710),(884.5536,-1437.4255),(879.0943,-1442.0101),(879.2637,-1442.2112),
        (872.1290,-1448.2042),(872.5013,-1448.6479),(871.1423,-1449.7895),(872.5241,-1451.4337),
        (872.1211,-1451.7721),(876.5398,-1457.0322),(875.9732,-1457.5079),(880.5383,-1462.9422),
        (880.9413,-1462.6038),(885.5746,-1468.1208),(885.8205,-1467.9140),(887.0142,-1469.3347),
        (888.5062,-1468.0815),(888.8789,-1468.5243),(895.9985,-1462.5448),(896.4108,-1463.0347),
        (901.8039,-1458.5043),(901.5307,-1458.1790),(908.6580,-1452.2467),(908.2546,-1451.7422),
        (909.6068,-1450.7114),(908.3033,-1449.1712),(908.7320,-1448.8124),(904.2867,-1443.5211),
        (904.7981,-1443.0920),(900.2017,-1437.6206),(899.8228,-1437.9391),(895.1817,-1432.4134),
    ]),
)
BRISTOL = (
    ((752.0799,-1474.3987),1.560504,86.7947,76.4110,[
        (776.9810,-1434.6395),(776.9824,-1431.7472),(774.2122,-1431.7455),(774.2126,-1431.2268),
        (770.6758,-1431.2258),(767.0092,-1431.2243),(767.0083,-1432.1246),(763.5709,-1432.1233),
        (763.5697,-1434.1582),(761.4743,-1434.1569),(761.4749,-1433.0887),(735.8943,-1433.0782),
        (735.8935,-1434.0470),(733.7046,-1434.0459),(733.7056,-1431.2729),(730.3975,-1431.2707),
        (730.3982,-1430.8491),(728.7975,-1430.8487),(728.7975,-1431.0129),(727.0647,-1431.0119),
        (725.2047,-1431.0120),(725.2049,-1430.7224),(719.9898,-1430.7205),(719.9883,-1433.8215),
        (719.3076,-1433.8213),(719.3014,-1449.0850),(716.8798,-1449.0840),(716.8787,-1451.9092),
        (715.5352,-1451.9095),(715.5336,-1455.6137),(714.9795,-1455.6133),(714.9750,-1467.9986),
        (713.9744,-1467.9975),(713.9736,-1470.2710),(714.3817,-1470.2712),(714.3932,-1472.5263),
        (714.3804,-1474.7384),(713.8689,-1474.7374),(713.8684,-1476.9334),(714.6587,-1476.9333),
        (714.7290,-1489.7542),(715.1295,-1489.7433),(715.1281,-1493.4077),(716.4814,-1493.4082),
        (716.4805,-1496.0522),(720.6523,-1496.0535),(720.8155,-1496.0598),(720.6934,-1496.2824),
        (720.5499,-1496.5630),(720.4760,-1496.8475),(720.4601,-1497.0931),(720.4795,-1497.3238),
        (720.5517,-1497.6166),(720.6274,-1497.8884),(720.7662,-1498.1344),(719.6453,-1498.1655),
        (719.6311,-1498.2329),(719.6275,-1506.7574),(720.6420,-1506.7582),(720.6394,-1512.5840),
        (723.8889,-1512.5850),(723.8883,-1514.4753),(732.7905,-1514.4785),(732.7915,-1512.5085),
        (732.7878,-1511.9785),(732.9430,-1512.0511),(733.3676,-1512.1835),(733.9228,-1512.2836),
        (734.3438,-1512.2646),(734.6531,-1512.1913),(734.8899,-1512.0257),(734.8929,-1512.3843),
        (734.8917,-1513.4453),(745.3925,-1513.4489),(745.3920,-1514.9331),(748.0620,-1514.9178),
        (748.3284,-1515.6581),(748.6543,-1516.2049),(748.9926,-1516.7507),(749.4663,-1517.2452),
        (750.1534,-1517.5477),(750.8512,-1517.7616),(751.7252,-1517.7946),(752.5199,-1517.5494),
        (753.0914,-1517.2640),(753.6964,-1516.6742),(754.0688,-1516.0925),(754.2749,-1515.6332),
        (754.4043,-1515.1475),(757.6100,-1515.1395),(757.6130,-1513.7041),(767.9590,-1513.7654),
        (767.9516,-1512.9072),(767.9884,-1512.3697),(768.4105,-1512.6399),(768.6734,-1512.6700),
        (769.2251,-1512.7203),(770.0045,-1512.4530),(769.9678,-1513.0818),(770.0079,-1513.4059),
        (770.0547,-1514.8456),(778.9003,-1514.9478),(778.9013,-1513.4295),(782.3924,-1513.4306),
        (782.3953,-1507.5125),(783.5911,-1507.5134),(783.5946,-1498.8395),(782.2981,-1498.8392),
        (782.2988,-1496.9489),(788.0673,-1496.9519),(788.0680,-1494.3500),(789.1099,-1494.3508),
        (789.1105,-1491.0396),(790.1161,-1491.0400),(790.1194,-1482.5142),(789.0843,-1482.5135),
        (789.0879,-1472.9114),(788.5156,-1472.9113),(788.5172,-1469.7979),(781.9068,-1469.7953),
        (781.9067,-1469.2422),(772.9764,-1469.2383),(772.9767,-1469.6662),(766.9643,-1469.6629),
        (766.9625,-1472.6474),(766.3790,-1472.6469),(766.3744,-1483.7674),(769.0412,-1483.7683),
        (769.0411,-1484.9440),(767.5933,-1484.9430),(767.5924,-1488.5107),(767.4500,-1488.5376),
        (767.1872,-1488.5657),(766.8789,-1488.6100),(766.4523,-1488.7308),(766.1061,-1488.9755),
        (765.5525,-1489.4030),(765.0079,-1489.8390),(764.7052,-1490.3642),(764.4715,-1490.8633),
        (764.3748,-1491.3394),(764.3393,-1491.7556),(759.3387,-1491.7538),(759.3391,-1490.7733),
        (755.3704,-1490.7715),(755.0753,-1490.0408),(754.4181,-1489.0533),(753.3267,-1488.2191),
        (752.1234,-1487.6474),(751.2654,-1487.5898),(750.0802,-1488.0213),(749.3273,-1488.2985),
        (748.7161,-1489.0161),(748.1908,-1489.9369),(748.1545,-1490.7689),(743.9796,-1490.7670),
        (743.9792,-1491.4897),(738.8907,-1491.4878),(738.7944,-1491.1829),(738.7731,-1490.8724),
        (738.5888,-1490.2743),(738.3406,-1489.8349),(738.0572,-1489.4196),(737.7191,-1489.0609),
        (737.3606,-1488.8097),(736.9321,-1488.5782),(736.3871,-1488.3868),(735.9010,-1488.3187),
        (735.6758,-1488.3549),(735.6762,-1488.0963),(735.7091,-1484.6408),(734.4475,-1484.6289),
        (734.4538,-1483.3358),(736.9739,-1483.3612),(737.0523,-1477.0159),(738.0427,-1477.0171),
        (738.0355,-1472.3262),(738.0467,-1467.7139),(737.2470,-1467.7146),(737.2497,-1461.3620),
        (734.9140,-1461.3602),(734.9148,-1459.9522),(736.0001,-1459.9529),(736.0016,-1456.4859),
        (736.3979,-1456.5412),(736.7554,-1456.4714),(737.4433,-1456.2338),(737.9309,-1455.9434),
        (738.4046,-1455.4162),(738.8113,-1454.9093),(739.0503,-1454.4941),(739.2330,-1454.0172),
        (739.2846,-1453.4445),(739.4784,-1453.3968),(744.5789,-1453.3996),(744.5782,-1454.1725),
        (748.6248,-1454.1736),(748.5904,-1456.4834),(748.8022,-1457.6406),(748.9866,-1458.3050),
        (749.3501,-1458.9046),(749.8582,-1459.3404),(750.5396,-1459.7846),(750.9378,-1460.0131),
        (751.7275,-1460.2407),(752.9381,-1460.1709),(753.7318,-1459.8192),(754.1341,-1459.5139),
        (754.5429,-1459.1427),(754.9038,-1458.7213),(755.1439,-1458.3478),(755.3940,-1457.8063),
        (755.4564,-1457.1472),(755.4676,-1455.9513),(755.5610,-1454.1768),(759.6554,-1454.1779),
        (759.6552,-1453.6852),(761.7380,-1453.6864),(761.7377,-1454.5005),(771.3215,-1454.5043),
        (771.3212,-1456.8682),(778.8276,-1456.8715),(778.8288,-1456.3761),(782.5196,-1456.3773),
        (782.5228,-1449.4912),(781.5955,-1449.4915),(781.5973,-1444.3722),(780.1830,-1444.3725),
        (780.1839,-1441.2439),(777.8411,-1441.2427),(777.8438,-1434.6404),
    ]),
)


class Hampton:
    def __init__(self,e):
        self.e = e
        self.red,self.grey,self.stone,self.cream,self.white,self.roof,self.chestnut,self.taupe = e.scans
        self.laminated = e.use('Arrival | Laminated glass')
        self.bronze = e.paint('Dark bronze',(.052,.047,.033),.352,.467)
        self.forest = e.paint('Glossy hedge',(.061,.088,.024),.759,.026)
        self.light = e.paint('Leaf tips',(.154,.186,.048),.758,.028)
        self.metal = e.paint('Pale frame',(.738,.759,.728),.344,.353)
        self.trim = e.form('Belt courses and caps')
        self.glass = e.form('Balcony rails')
        self.bays = e.form('Window surrounds')
        self.soffits = e.form('Entrance hoods',True)
        self.planter = e.form('Stone planter walls',True)
        self.hedge = e.form('Clipped shrubs')
        self.slab = e.form('Gallery floors')
        self.gable = e.form('Roof returns')
        self.plant = e.form('Roof equipment')

    def rail(self,f,u,z,w,d,mat=None):
        frame = mat or self.metal
        f.put(self.slab,u,d*.5,z-.107,w,d,.209,self.grey)
        f.put(self.trim,u,d,z-.092,w,.088,.214,self.white)
        f.put(self.glass,u,d-.077,z+.587,w-.123,.027,.86,self.laminated)
        n = max(2,ceil(w/1.577))
        for k in range(n+1):
            f.put(self.glass,u+(k/n-.5)*(w-.128),d-.078,z+.539,.048,.056,1.079,frame)
        for h in (.13,1.051):
            f.put(self.glass,u,d-.079,z+h,w-.088,.069,.052,frame)
        for s in (-1,1):
            f.put(self.glass,u+s*(w*.5-.06),d*.5,z+.586,.023,d-.139,.866,self.laminated)
            f.put(self.glass,u+s*(w*.5-.06),d*.5,z+1.052,.051,d-.153,.056,frame)

    def round_rail(self,f,r,z,mat):
        # The curved parapet is divided radially. Each panel has its own
        # outward normal and the top rail follows the same chords.
        p = [f.point(r*sin(a*pi/18),r*cos(a*pi/18),z) for a in range(-9,10)]
        for a,b in zip(p,p[1:]):
            v = b-a
            g = Face(a.x,a.y,atan2(v.y,v.x))
            L = v.length
            g.put(self.slab,L*.5,.079,z-.147,L+.024,.335,.281,mat)
            g.put(self.glass,L*.5,.081,z+.563,L,.041,.921,self.laminated)
            g.put(self.glass,L*.5,.087,z+1.046,L+.019,.08,.08,self.white)
            g.put(self.glass,0,.087,z+.522,.044,.045,1.041,self.white)

    def portico(self,door,x,y,angle,z,n,mat,w,d,address,post_radius=.273):
        e = self.e
        f,z = e.door(door,x,y,angle,count=n,colour=self.bronze,z=z)
        for side in (-1,1):
            a = side*(.506*n+.671)
            e.window(f,a-.515,a+.515,z+.203,z+2.348,1,mat=self.metal,clear=True)
            g = f.point(side*(w*.5-.622),d-.691,0)
            hz = e.ground(*g.xy)
            self.soffits.stem((g.x,g.y,hz-.188),(g.x,g.y,z+3.216),post_radius,
                              post_radius,mat,18)
            for h,r in ((hz+.099,.099),(z+3.008,.041)):
                self.trim.stem((g.x,g.y,h-.127),(g.x,g.y,h+.112),
                               post_radius+r,post_radius+r,self.stone,18)
            for k in range(4):
                v = f.point(side*(w*.5-.918),.589+.822*k,z+3.062)
                e.flash.stem(v,v+(f.point(0,0,.051)-f.origin),.108,.108,e.opal,10)
        f.put(self.soffits,0,d*.5,z+3.287,w,d,.356,mat)
        f.put(self.trim,0,d*.5,z+3.502,w+.217,d+.217,.126,self.grey)
        f.put(self.trim,0,d*.5,z+3.602,w+.294,d+.294,.086,e.zinc)
        e.letters(f,address,0,d+.041,z+3.279,.941,self.bronze)
        return f

    def bed(self,f,u,d,w,h=.558):
        for j in range(max(1,ceil(w/.78))):
            L = w/ceil(w/.78)
            t = u+L*(j+.5)-w*.5
            g = self.e.ground(*f.point(t,d,0).xy)
            f.put(self.planter,t,d,g+h*.5-.124,L,.83,h+.168,self.stone)
            f.put(self.trim,t,d,g+h,L+.003,.949,.13,self.cream)
            for k in (-.236,.236):
                self.hedge.crown(f.point(t+k,d,g+h+.339),(.419,.448,.442),
                                 self.forest,self.e.rng,1)
                self.hedge.crown(f.point(t+k,d+.123,g+h+.547),(.302,.298,.218),
                                 self.light,self.e.rng,1)

    def pediment(self,f,u,d,h,w,l,rise,mat,cover=None):
        a = w*.5
        bank = cover or self.roof
        pts = [f.point(u+du,v,z) for v in (d,d-l) for du,z in
               ((-a,h),(a,h),(0,h+rise))]
        self.gable.add(pts,[(0,1,2),(5,4,3),(0,3,4,1)],mat)
        self.gable.add(pts,[(0,2,5,3),(2,1,4,5)],bank)
        for s in (-1,1):
            self.e.span(self.trim,f.point(u+s*a,d+.057,h),
                        f.point(u,d+.057,h+rise),.176,.178,self.white)
        f.put(self.trim,u,d+.055,h,w,.19,.171,self.white)

    def plant_room(self,f,w,d,z,h):
        f.put(self.plant,0,0,z+h*.5,w,d,h,self.taupe)
        f.put(self.trim,0,0,z+h,w+.339,d+.339,.172,self.e.zinc)
        for side in (-1,1):
            for k in range(2):
                x,y = f.point(side*w*.347,(k-.5)*d*.45,z+h+.042).xy
                self.plant.stem((x,y,z+h),(x,y,z+h+.235),.472,.449,self.bronze,14)
                self.plant.stem((x,y,z+h+.232),(x,y,z+h+.324),.549,.549,self.e.zinc,14)

    def facade(self,ring,z,step,count,mat,frame,excluded=(),balconies=True):
        e = self.e
        for i in range(len(ring)):
            if i in excluded:
                continue
            f,L = edge(ring,i)
            if L<.147:
                continue
            for j in range(count+1):
                f.put(self.trim,L*.5,.032,z+j*step-.094,L,.154,.151,mat)
            if L<1.38:
                continue
            n = max(1,round(L/3.596))
            bay = L/n
            for k in range(n):
                u = (k+.5)*bay
                open_bay = balconies and bay>2.86 and ((n>2 and k%3==1) or (n==1 and 3.64<L<4.95))
                w = min(2.433,bay*(.778 if open_bay else .646))
                for j in range(count):
                    h = z+j*step
                    if open_bay and j:
                        self.rail(f,u,h,bay-.173,1.157)
                        e.window(f,u-w*.5,u+w*.5,h+.084,h+step-.429,2,mat=frame)
                    else:
                        e.window(f,u-w*.5,u+w*.5,h+.698,h+step-.494,
                                 2 if w>1.326 else 1,mat=frame)
                        f.put(self.bays,u,.098,h+.589,w+.228,.229,.115,mat)
                if k>0:
                    f.put(self.bays,u-bay*.5,.091,z+count*step*.5,.316,.193,count*step,mat)

def build(scene):
    e = Exterior(scene,'Stratford and Bristol',MODULE,UID,'STRA',
                 'VBL10206 and VBL10286. HRDEM, VADA and REW photographs.',finishes('STRA'))
    a = Hampton(e)
    e.stats['other_uids'] = ['VBL10286']
    # Stratford has a stepped red pilaster frame on a grey shaft. Corner
    # balconies and the deeper central loggia read separately at street level.
    (x,y),ang,w,l,ring = STRATFORD[0]
    z,top = 95.457,127.209
    step = (top-z)/12
    e.prism(ring,z-3.079,top,a.grey)
    for i in range(len(ring)):
        f,L = edge(ring,i)
        if L<1.823:
            continue
        centre = i in (5,14,23,32)
        n = 2 if centre else (3 if L>8 else 2)
        for k in range(n):
            wd = L/n
            u = wd*(k+.5)
            for j in range(12):
                h = z+step*j
                if not j and i==14:
                    continue
                is_rail = (centre or (i in (3,7,21,25) and (k==(0 if i in (3,21) else n-1)))) and j
                wid = max(.861,wd-.482)
                if is_rail:
                    e.window(f,u-wid/2,u+wid/2,h+.143,h+step-.266,2,mat=e.slate)
                    if not centre:
                        a.rail(f,u,h,wd-.036,1.624)
                else:
                    e.window(f,u-wid/2,u+wid/2,h+.273,h+step-.37,2,mat=e.slate)
                    f.put(a.bays,u,.13,h+.868,wid,.068,.042,a.metal)
                if centre and k==0 and j:
                    a.rail(f,L*.5,h,L-.351,1.533)
            end_level = 12 if centre else (9 if k==1 else 5)
            for side in (-1,1):
                if side==1 and k<n-1:
                    continue
                if centre and ((k==0 and side==1) or (k==1 and side==-1)):
                    continue
                t = u+side*wd*.5
                depth = 1.472 if centre else .378
                f.put(a.bays,t,depth*.5,z+end_level*step*.5,.368,depth,
                      end_level*step+.298,a.red)
                f.put(a.trim,t,depth*.5,z+end_level*step+.186,.403,depth+.089,.066,e.zinc)
            f.put(a.trim,u,.145,z+end_level*step-.063,wd,.296,.465,a.red)
        f.put(a.trim,L*.5,.222,top,L+.156,.57,.246,a.grey)
    a.plant_room(Face(x,y,ang),14.213,12.513,top,1.989)
    front = a.portico(804,878.9285,-1459.8756,ang-pi*.5,z,2,a.red,8.326,4.017,'5657',.437)
    for s in (-1,1):
        a.bed(front,s*5.89,3.274,3.869)

    # Bristol. Four ridges describe the C-shaped plan around the garden.
    # Keep the surveyed curved upper balconies. The lower façade is set back
    # at the driveway so the glazed lobby sits at the measured route end.
    bp = BRISTOL[0][4]
    lower = [v for v in bp if not (747.98<v[0]<754.51 and v[1]<-1514.9)]
    n = next(j for j,p in enumerate(lower) if p==(745.3920,-1514.9331))
    lower[n+1:n+1] = [(748.694,-1515.83),(754.36,-1515.893)]
    z = 92.662
    e.prism(lower,89.031,z+3.656,a.stone)
    e.prism(bp,z+3.656,105.991,a.cream)
    excluded = tuple(i for i,(x,y) in enumerate(bp) if 745.11<x<754.99 and y<-1514)
    a.facade(bp,z,3.351,4,a.white,a.metal,excluded)
    for x,y,theta,l,w,r in ((750.646,-1443.748,0.,63.176,23.026,110.644),
                            (725.857,-1472.735,pi*.5,49.633,23.711,110.872),
                            (777.964,-1483.217,pi*.5,28.21,23.646,109.993),
                            (751.571,-1503.27,0.,63.715,23.67,110.865)):
        hip(e,Face(x,y,theta),l,w,106.068,r,l-w*.744,a.roof,a.white,a.cream)
    for i in (10,24,30,38,61,72,90,100,110,116,122,126,180,221):
        f,L = edge(bp,i)
        if L>4.1:
            a.pediment(f,L*.5,.462,106.146,min(L,9.45),8.512,2.532,a.cream)
    f = Face(751.326,-1514.581,0)
    for j in range(1,4):
        a.round_rail(f,3.512,z+j*3.351+.29,a.white)
        for i in excluded:
            face,L = edge(bp,i)
            if L>.18 and bp[i][0]>748.:
                h = z+j*3.351
                e.window(face,.036,L-.036,h+.158,h+2.626,1,mat=a.metal)
    a.pediment(f,0,3.109,106.266,11.776,10.879,3.146,a.cream)
    for side in (-1,1):
        f.put(a.bays,side*5.174,.407,z+6.736,.569,.681,13.468,a.white)
        f.put(a.trim,side*5.174,.409,106.037,.927,.939,.371,a.white)
    a.portico(407,752.1159,-1515.8906,0,z,1,a.white,8.913,4.775,'5735',.297)
    for s in (-1,1):
        a.bed(f,s*7.787,5.125,4.787,.311)
    for x,y in ((722.546,-1440.137),(768.725,-1437.273),(729.674,-1502.65),
                (773.013,-1503.86),(723.641,-1477.683)):
        a.plant.box((x,y,109.274),(1.081,1.171,3.522),a.cream)
        a.plant.box((x,y,111.055),(1.326,1.36,.227),a.white)
    e.stats.update(stratford_roof=top,bristol_south_ridge=110.865)
    return e.finish(((VIEWS[0],861.787,-1476.062,(883.76,-1455.874,108.179),22),
                     (VIEWS[1],752.81,-1527.77,(750.91,-1515.283,98.83),18)))
