"""Village Lane and Wesbrook Mall shared paving, Shrum to Berton."""
from math import cos, sin, pi, tau
from mathutils import Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'WesbrookWalk'
VIEWS = ['WesbrookCrossing','WesbrookSquare']


def build(scene):
    col = group(scene,'217 | Wesbrook · Village Lane',MODULE)
    col['reference'] = 'UBC 197,324,337,343,354. Routes 89,4452,3404,3405,2104,3576,3128,3646,3484,3485.'
    site = RoadDetail(scene,col,(503.,-1898.,87.),'Village Lane | ',4452)
    z,use,rng,block,put = site.z,site.use,site.rng,site.block,site.put
    grey = [use('Southern | Aggregate '+str(i),1.76) for i in range(5)]
    buff = [use('Commons | Buff '+str(i),1.754) for i in range(4)]
    cast = use('Science | Pale aggregate',1.67)
    patch = use('Science | Patched concrete',1.61)
    iron = use('Science | Iron')
    metal = use('Science | Galvanized tube')
    graphite = use('Street | Graphite')
    white = use('Southern | Ivory enamel')
    worn = use('West crossing | Worn lines')
    red = use('Agricultural | Utility red')
    yellow = use('Agricultural | Ochre cap')
    blue = use('Southern | Porcelain blue')
    clay = use('Southern | Fire clay')
    opal = use('Southern | Opal globe')
    green = use('Thunderbird | Vine sunlight')
    violet = 'Village Lane | Violet'
    rose = 'Village Lane | Rose'
    import Garden_Materials as gm
    gm.basic(violet,(.179,.055,.345),.691,.0,violet)
    gm.basic(rose,(.669,.032,.149),.719,.0,rose)
    brick,channels,details,paint = Form(),Form(),Form(),Form()
    # A two-cell domino in each orientation, in a four-cell repeat.
    # Colour changes occur on individual pavers under the white zebra bars.
    def bond(x0,x1,y0,y1,cols,rows,mode):
        w,h = (x1-x0)/cols,(y1-y0)/rows
        for i in range(-1,cols):
            for j in range(rows+1):
                if (i-j)%4 not in (0,2):
                    continue
                u,v = (i+2,j+1) if (i-j)%4==0 else (i+1,j+1)
                lo = j if (i-j)%4==0 else j-1
                a,b = x0+max(i,0)*w+.002,x0+min(cols,u)*w-.002
                c,d = y0+max(lo,0)*h+.002,y0+min(rows,v)*h-.002
                if b<=a or d<=c:
                    continue
                x,y = .5*(a+b),.5*(c+d)
                if mode=='Berton' and site.hit(x,y)[1]!=13:
                    continue
                if mode=='Shrum':
                    palette = grey[3:] if -1925.86<y<-1923.08 or -1917.8<y<-1915.6 else buff[1:]+grey[2:4]
                elif mode=='Village':
                    palette = buff[1:]+grey[2:4]
                else:
                    palette = grey[1:4]
                pts = [(U,V,z(U,V)+.011) for U,V in ((a,c),(b,c),(b,d),(a,d))]
                brick.add(pts,[(0,1,2),(0,2,3)],rng.choice(palette))
    bond(449.54,455.23,-1929.143,-1912.,47,141,'Shrum')
    bond(501.152,509.054,-1928.91,-1912.534,68,140,'Village')
    bond(501.19,509.052,-1909.158,-1894.413,62,116,'Street')
    bond(494.38,515.51,-1837.127,-1820.247,154,124,'Berton')
    west = ((500.85,-1935.),(500.89,-1909.14),(498.51,-1909.13),(498.45,-1841.5),
            (500.9,-1841.53),(500.9,-1838.24),(500.28,-1835.83),(499.69,-1834.77),
            (498.87,-1834.05),(496.58,-1832.64),(494.02,-1832.15))
    east = ((509.456,-1930.46),(509.3,-1895.7),(509.52,-1894.84),(512.,-1893.27),
            (512.2,-1841.68),(510.39,-1841.25),(509.75,-1840.74),(509.49,-1839.06),
            (509.68,-1837.81),(511.,-1834.9),(512.04,-1833.57),(514.32,-1832.21),(515.93,-1831.95))
    for path,s in ((west,1),(east,-1),(((449.54,-1929.14),(449.54,-1912)),1),
                   (((455.23,-1929.14),(455.23,-1912)),-1)):
        for a,b in site.spans(path,1.247):
            mid = (a+b)*.5
            flat = mid.x<460 or abs(mid.y+1920.8)<2.91 or mid.y>-1836.
            site.strip(channels,a,b,.256 if s==1 else 0.,-.256 if s==-1 else 0.,
                       cast if flat else patch,.019 if flat else .067,.1,.007)
    for x0,x1,y,h in ((449.265,455.472,-1928.978,.53),(501.02,509.21,-1918.003,.666),
                       (501.02,509.21,-1923.544,.719),(501.02,509.21,-1893.763,.807),
                       (501.02,509.21,-1878.12,.812),(501.02,509.21,-1861.842,.803)):
        for a,b in site.spans(((x0,y),(x1,y)),1.384):
            site.strip(channels,a,b,h*.5,-h*.5,cast,.016,0.,.006)
    # Painted pavers have a joint every 12 cm. Skip the round iron lid.
    for x,y,n,pitch,L,turn in ((505.102,-1920.786,8,.998,4.431,False),
                               (505.114,-1834.582,9,1.101,3.319,False),
                               (505.148,-1822.214,10,1.102,3.197,False),
                               (496.481,-1829.116,5,1.102,2.962,True),
                               (513.997,-1828.91,5,1.082,2.947,True)):
        u = Vector((1,0) if turn else (0,1))
        v = Vector((-u.y,u.x))
        for i in range(n):
            c = Vector((x,y))+v*(i-(n-1)*.5)*pitch
            for j in range(4):
                q = c+v*(j-1.5)*.124
                for a,b in site.spans((q-u*L*.5,q+u*L*.5),.243):
                    if ((a+b)*.5-Vector((507.64,-1920.91))).length<.324:
                        continue
                    if site.hit(*((a+b)*.5))[1]==13:
                        site.strip(paint,a,b,.061,-.06,worn if rng.random()<.173 else white,.023,0.,.002)
    for x,y in ((507.64,-1920.91),(453.312,-1920.522),(454.481,-1918.27),(450.619,-1928.792)):
        h = z(x,y)
        details.stem((x,y,h-.027),(x,y,h+.021),.286,.286,iron,36)
        for j in range(-7,8):
            w = .524*(1-(j/8)**2)**.5
            details.box((x,y+j*.032,h+.026),(w,.013,.008),metal)
    put('Herringbone road paving',brick)
    put('Five crosswalks',paint)
    put('Pale gutters and bands',channels)
    put('Circular grilles',details)

    poles,baskets,signs = Form(),Form(),Form()
    for ob in tuple(scene.objects):
        if ob.get('access_ref') in (124,125) and not any(c.get('godot_module') for c in ob.users_collection):
            col.objects.link(ob)
    for y in (-1927.603,-1923.648,-1917.828,-1913.524):
        x,h = 505.073,z(505.073,y)
        for a,b,r,k in ((.0,.049,.092,iron),(.049,.759,.024,yellow),
                        (.759,.804,.024,white),(.804,.869,.024,yellow),(.869,.916,.024,white)):
            poles.stem((x,y,h+a),(x,y,h+b),r,r,k,12)
    for x,y in ((499.973,-1915.026),(499.928,-1924.492),(510.32,-1923.736),
                (510.191,-1916.23),(499.902,-1911.722)):
        h = z(x,y)
        poles.stem((x,y,h-.061),(x,y,h+.968),.091,.089,graphite,15)
        poles.stem((x,y,h+.968),(x,y,h+.99),.089,.071,iron,15)
        block('Forecourt bollard',(x,y,h+.488),(.178,.178,.995))
    for x,y in ((500.292,-1918.723),(500.204,-1838.12)):
        h = z(x,y)
        for a,b,r,R,k in ((-.049,.121,.141,.124,iron),(.121,.824,.115,.114,red),
                          (.824,.883,.161,.163,red),(.883,.988,.158,.073,yellow),(.988,1.028,.054,.054,yellow)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,k,17)
        for s in (-1,1):
            poles.stem((x+s*.08,y,h+.692),(x+s*.221,y,h+.692),.061,.069,red,12)
        block('Hydrant',(x,y,h+.518),(.446,.302,1.036))
    for i,(x,y) in enumerate(((498.618,-1919.342),(511.222,-1920.764),(497.493,-1899.141),
                              (512.76,-1891.3),(497.28,-1876.083),(512.761,-1877.17),
                              (497.13,-1854.37),(512.694,-1856.302),(498.92,-1837.936),(511.567,-1837.784))):
        h = z(x,y)
        side = 1 if x<505 else -1
        for a,b,r,R in ((-.075,.127,.181,.136),(.127,.254,.121,.093),(.254,6.066,.084,.052)):
            poles.stem((x,y,h+a),(x,y,h+b),r,R,graphite,16)
        for t,L in ((5.927,1.094),(3.221,-.763)):
            u = x+side*L
            poles.stem((x,y,h+t),(u,y,h+t),.038,.027,graphite,10)
            poles.stem((u,y,h+t-.093),(u,y,h+t+.039),.281,.093,graphite,17)
            poles.stem((u,y,h+t-.112),(u,y,h+t-.093),.223,.264,opal,17)
        signs.box((x+.382*side,y,h+4.164),(.612,.019,1.773),violet if i%3 else blue)
        for t in (3.249,5.084):
            signs.box((x+.366*side,y,h+t),(.786,.046,.039),metal)
        for s in (-1,1):
            for t,title,w in ((4.316,'LIVE',.382),(4.099,'AT',.156),(3.933,'UBC',.332)):
                site.letters(title,(x+.382*side,y+s*.014,h+t),w,pi if s>0 else 0.,white)
        for s in (-1,1):
            Y = y+s*.458
            poles.stem((x,y,h+3.135),(x,Y,h+3.135),.019,.019,iron,8)
            for k in range(3):
                a = k*tau/3
                poles.stem((x,Y,h+3.137),(x+.269*cos(a),Y+.269*sin(a),h+2.481),.005,.005,iron,5)
            baskets.stem((x,Y,h+2.269),(x,Y,h+2.496),.093,.307,iron,15)
            baskets.crown((x,Y,h+2.54),(.371,.341,.242),green,rng,2)
            for _ in range(64):
                a,r = rng.uniform(0,tau),rng.uniform(.136,.392)
                q = (x+r*cos(a),Y+r*sin(a),h+2.768-r*r*2.99+rng.uniform(-.064,.027))
                baskets.crown(q,(.071,.059,.047),rng.choice((rose,rose,red,white,violet,green)),rng,1)
        block('Banner standard',(x,y,h+3.034),(.173,.173,6.068))
    put('Street poles and hydrants',poles)
    put('Hanging baskets',baskets)
    put('Fabric banners',signs)
    stats = site.finish([
        ('WesbrookCrossing',(508.604,-1926.021),(501.19,-1916.911),1.076,22.6),
        ('WesbrookSquare',(452.78,-1924.726),(452.319,-1913.853),1.23,22.6)])
    stats['pavers'] = len(brick.f)//2
    return stats
