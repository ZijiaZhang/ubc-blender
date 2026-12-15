"""Webber Lane and the two extensions of the Shrum Lane shopping street."""
from math import pi, sin, cos
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'VillageWalk'
VIEWS = ['VillageApproach','VillageCrossing']


def build(scene):
    col = group(scene,'347 | Village shops · Webber and Shrum',MODULE)
    col['reference'] = 'Routes 2478,2489–2491 and 2624/2625, 2980/2981, 1392/1741 and 5147/5148.'
    site = RoadDetail(scene,col,(448.,-1924.,85.),'Village shops | ',2489)
    z,use,put,block,rng = site.z,site.use,site.put,site.block,site.rng
    grey = [use('Southern | Aggregate '+str(i),1.72) for i in range(5)]
    buff = [use('Commons | Buff '+str(i),1.747) for i in range(4)]
    cast = use('Science | Pale aggregate',1.674)
    patch = use('Science | Patched concrete',1.61)
    graphite = use('Street | Graphite')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    iron = use('Science | Iron')
    red = use('Agricultural | Utility red')
    metal = use('Science | Galvanized tube')
    yellow = use('Agricultural | Ochre cap')
    opal = use('Southern | Opal globe')
    violet = use('Village Lane | Violet')
    rose = use('Village Lane | Rose')
    green = use('Thunderbird | Vine sunlight')
    brick,pale,post,paint = Form(),Form(),Form(),Form()

    def field(x0,x1,y0,y1,cols,rows,kind):
        dx,dy = (x1-x0)/cols,(y1-y0)/rows
        for i in range(-1,cols):
            for j in range(-1,rows):
                d = (i+j)%4
                if d%2:
                    continue
                a,b = max(i,0),min(i+(2 if d==0 else 1),cols)
                c,e = max(j,0),min(j+(2 if d==2 else 1),rows)
                if b<=a or e<=c:
                    continue
                x,y = x0+dx*(a+b)*.5,y0+dy*(c+e)*.5
                k = rng.choice(grey[1:])
                if kind=='Webber' and (abs(x-421.52)<1.77 or abs(x-446.12)<1.43):
                    if (y+1882.76)%1.036<.593:
                        k = rng.choice(buff)
                elif kind=='Shrum':
                    if abs(y+1889.704)<1.313:
                        if (x-449.5)%1.055<.582:
                            k = rng.choice(buff)
                    elif (y+1977.41)%9.76>8.12:
                        k = rng.choice(grey[:2])
                elif kind=='Bay':
                    k = rng.choice(grey[:2] if x>455. else buff)
                site.strip(brick,(x0+dx*a,y0+dy*c),(x0+dx*b,y0+dy*c),
                           dy*(e-c)-.002,.002,k,.012+rng.uniform(-.001,.001),gap=.005)

    field(403.19,449.41,-1882.616,-1876.958,289,36,'Webber')
    # Preserve the earlier Village Lane plaza and all its crossing fixtures.
    field(449.553,455.212,-1912.51,-1862.16,36,315,'Shrum')
    field(449.553,455.212,-1978.149,-1929.15,36,307,'Shrum')
    for y0,y1,x0,x1 in ((-1909.35,-1894.94,446.8,449.194),
                        (-1908.83,-1894.45,455.53,457.94),
                        (-1972.59,-1931.02,455.54,457.9),
                        (-1973.18,-1966.09,447.43,449.17),
                        (-1962.68,-1949.04,447.43,449.17)):
        field(x0,x1,y0,y1,round((x1-x0)/.162),round((y1-y0)/.162),'Bay')
    field(425.96,438.47,-1885.26,-1883.008,78,14,'Bay')
    for y in (-1882.792,-1876.784):
        for a,b in site.spans([(403.19,y),(449.395,y)],1.614):
            site.strip(pale,a,b,.166,-.166,cast,.012,gap=.007)
    for x in (449.376,455.393):
        for lo,hi in ((-1978.134,-1929.301),(-1912.396,-1862.175)):
            if x<450 and hi>-1900:
                spans = [(lo,-1883.043),(-1876.56,hi)]
            else:
                spans = [(lo,hi)]
            for v0,v1 in spans:
                for a,b in site.spans([(x,v0),(x,v1)],1.591):
                    site.strip(pale,a,b,.167,-.167,cast,.012,gap=.007)
    for x in (419.46,423.57,444.27,447.95):
        for a,b in site.spans([(x,-1882.62),(x,-1876.961)],1.468):
            site.strip(pale,a,b,.085,-.085,cast,.016,gap=.004)
    for y in (-1891.198,-1888.199):
        for a,b in site.spans([(449.56,y),(455.206,y)],1.44):
            site.strip(pale,a,b,.077,-.077,cast,.016,gap=.005)
    for i in range(3):
        x = 449.369+i*2.088
        site.strip(pale,(x,-1980.03),(x+2.084,-1980.03),1.873,.006,patch,.011,gap=.007)
    site.strip(paint,(449.69,-1979.308),(452.221,-1979.308),.346,-.347,worn,.016)
    for x,y,angle in ((448.161,-1980.48,-.621),(456.998,-1980.49,.713)):
        r = Matrix.Rotation(angle,3,'Z')
        h = z(x,y)
        paint.box((x,y,h+.011),(1.198,.561,.013),red,r)
        for i in range(20):
            for j in range(9):
                p = Vector((x,y,h+.017))+r@Vector((-.552+i*.058,-.227+j*.057,0))
                paint.stem(p,p+Vector((0,0,.007)),.011,.008,red,6)
    put('Webber and Shrum blockwork',brick)
    put('Concrete borders and thresholds',pale)

    # Graphite bollards carry a white pedestrian band on each approach.
    for x,y,A in ((423.88,-1876.231,pi*.5),(423.89,-1883.62,pi*.5),
                  (448.029,-1888.691,0.),(456.122,-1889.091,0.),(460.274,-1981.043,0.)):
        h = z(x,y)
        for lo,hi,r,R,k in ((-.053,.073,.152,.145,graphite),(.073,.69,.127,.131,graphite),
                            (.69,.909,.131,.131,white),(.909,.989,.131,.131,graphite),
                            (.989,1.012,.132,.086,graphite)):
            post.stem((x,y,h+lo),(x,y,h+hi),r,R,k,16)
        for a in (A,A+pi):
            R = Matrix.Rotation(a,3,'Z')
            def local(t):
                return Vector((x,y,h))+R@Vector((t[0],-.134,t[1]))
            for m,n,w in (((-.012,.84),(.007,.789),.018),((.007,.789),(-.035,.718),.01),
                          ((.007,.789),(.053,.734),.011),((-.008,.832),(.041,.794),.009),
                          ((-.009,.833),(-.052,.81),.009)):
                post.stem(local(m),local(n),w,w,graphite,7)
            post.stem(local((-.019,.875)),local((-.019,.869)),.018,.018,graphite,8)
        block('Walk post',(x,y,h+.485),(.261,.261,1.019))
    x,y = 446.978,-1884.012
    h = z(x,y)
    p = Vector((x,y,h+2.105))
    post.stem((x,y,h-.078),(x,y,h+2.373),.028,.027,metal,10)
    for d,r,k in ((.028,.333,metal),(.035,.315,white),(.041,.299,red)):
        paint.add([(x-d,y+r*cos(i*pi/4+pi/8),h+2.105+r*sin(i*pi/4+pi/8)) for i in range(8)],
                  [tuple(reversed(range(8)))],k)
    site.letters('STOP',p-Vector((.046,0,0)),.448,-pi*.5,white)
    block('Webber sign',(x,y,h+1.162),(.094,.091,2.401))

    plants = Form()
    for x,y in ((436.211,-1885.914),(456.945,-1979.512),(456.246,-1891.533)):
        h = z(x,y)
        site.lamps.append([x,y])
        post.stem((x,y,h-.067),(x,y,h+.147),.181,.163,iron,17)
        post.stem((x,y,h+.147),(x,y,h+5.79),.081,.054,graphite,15)
        for a,s in ((5.741,-1),(3.927,1)):
            post.stem((x,y,h+a),(x+.64*s,y,h+a),.039,.034,graphite,10)
            post.stem((x+.67*s,y,h+a-.157),(x+.67*s,y,h+a+.063),.236,.083,graphite,15)
            post.stem((x+.67*s,y,h+a-.183),(x+.67*s,y,h+a-.157),.206,.219,opal,15)
        post.box((x-.412,y,h+4.448),(.67,.022,2.178),rng.choice((rose,violet)))
        for sign in (-1,1):
            for word,a,w in (('LIVE',4.938,.453),('AT',4.721,.182),('UBC',4.527,.381)):
                site.letters(word,(x-.412,y+.017*sign,h+a),w,pi if sign>0 else 0.,white)
            Y = y+sign*.447
            post.stem((x,y,h+3.218),(x,Y,h+3.218),.022,.022,metal,8)
            for j in range(3):
                a = j*2*pi/3
                post.stem((x,Y,h+3.218),(x+.253*cos(a),Y+.253*sin(a),h+2.532),.005,.005,iron,5)
            plants.stem((x,Y,h+2.309),(x,Y,h+2.552),.119,.29,iron,13)
            plants.crown((x,Y,h+2.576),(.345,.357,.233),green,rng,2)
            for _ in range(46):
                a,r = rng.uniform(0,2*pi),rng.uniform(.113,.356)
                plants.crown((x+r*cos(a),Y+r*sin(a),h+2.813-r*r*3.358),
                             (.064,.063,.067),rng.choice((rose,rose,red,white,violet,green)),rng,1)
        block('Banner lamp',(x,y,h+2.898),(.167,.167,5.883))
    put('Tactile panels and stop plate',paint)
    put('Pedestrian posts and banner lamps',post)
    put('Trailing annuals',plants)
    return site.finish([
        ('VillageApproach',(418.415,-1879.925),(440.616,-1881.76),1.341,25.5),
        ('VillageCrossing',(451.871,-1983.03),(452.735,-1961.409),1.548,23.5)])
