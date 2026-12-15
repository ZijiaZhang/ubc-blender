"""Village Lane through Tapestry to the Pathways channel and McCrae Lane."""
from math import sin, cos, pi, ceil
from mathutils import Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'PathwaysWalk'
VIEWS = ['PathwaysCrossing','PathwaysDrive']

# Re-centred on the paired edges of hardscape 772 at each bend.
SPINE = ((551.08,-1919.80),(605.29,-1918.47),(630.18,-1917.838),
         (636.35,-1917.695),(665.02,-1916.895),(673.49,-1916.705),
         (709.69,-1931.947),(711.87,-1933.97))


def build(scene):
    col = group(scene,'307 | Village Lane · Pathways',MODULE)
    col['reference'] = 'Hardscape 772 and tree squares 581,625. Routes 6343,4453,2642,2639,2484.'
    site = RoadDetail(scene,col,(609.,-1920.,84.),'Pathways | ',4453)
    z,rng,use,block,put = site.z,site.rng,site.use,site.block,site.put
    grey = [use('Southern | Aggregate '+str(i),1.76) for i in range(5)]
    buff = [use('Commons | Buff '+str(i),1.754) for i in range(4)]
    cast = use('Science | Pale aggregate',1.68)
    patch = use('Science | Patched concrete',1.627)
    metal = use('Science | Galvanized tube')
    graphite = use('Street | Graphite')
    iron = use('Science | Iron')
    opal = use('Southern | Opal globe')
    oxid = use('Agricultural | Oxidised drain')
    leaf = use('Thunderbird | Vine sunlight')
    pale,brick,grate,poles,glass = Form(),Form(),Form(),Form(),Form()

    # Shared crossing on Wesbrook Mall ends at the gutter. Inside the passage,
    # heading joints in the aggregate pick up the timber bays on its north side.
    for j in range(28):
        v = -1922.76+j*.161
        for i in range(-1,19):
            u = 509.788+i*.331+.1655*(j%2)
            a,b = max(509.792,u),min(515.98,u+.331)
            if b-a>.016:
                k = rng.choice(grey[2:]+buff*3)
                site.strip(brick,(a,v),(b,v),.158,.003,k,.011,gap=.006)
    for x,y in ((512.606,-1923.553),(512.591,-1916.985)):
        h = z(x,y)
        for j in range(28):
            a = x-.551+j*.0394
            d = max(0.,.156**2-(a+.017-x)**2)**.5
            for s in (-1,1):
                b,c = sorted((y+s*d,y+s*.537))
                site.strip(grate,(a,b),(a,c),.0,-.033,oxid,.032,.063)
        for j in range(32):
            a,b = j*pi/16,(j+1)*pi/16
            grate.stem((x+.16*cos(a),y+.16*sin(a),h+.027),
                       (x+.16*cos(b),y+.16*sin(b),h+.027),.012,.012,iron,6)
        for s in (-1,1):
            for a,b in site.spans([(x+s*.594,y-.588),(x+s*.594,y+.588)],.72):
                site.strip(pale,a,b,.033,-.033,cast,.03,.09,.004)
    for i in range(19):
        u,v = 515.99+i*1.846,515.99+(i+1)*1.846
        for k in range(3):
            y = -1921.14+k*.455+.0112*(u-516.)
            site.strip(pale,(u,y),(v,y+.02068),.452,.003,
                       rng.choice([cast,cast,cast,patch]),.012,gap=.008)
        for j in range(6):
            a = Vector((u+.304*j,-1920.993+.0112*(u+.304*j-516.)))
            b = a+Vector((.304,.0034))
            site.strip(brick,a,b,-.159,-.427,rng.choice(grey[1:]),.012,gap=.006)
        for j in range(5):
            y = -1919.75+j*.526+.0112*(u-516.)
            if i%3==0 or j==4:
                site.strip(pale,(u,y),(v,y+.02068),.522,.003,cast,.011,gap=.005)
            else:
                for r in range(6):
                    a = Vector((u+r*1.846/6,y+r*.02068/6))
                    b = a+Vector((1.846/6,.02068/6))
                    for l in range(3):
                        site.strip(brick,a,b,.171+l*.175,.002+l*.175,rng.choice(buff),.011,gap=.005)

    # A single pale edge course and a narrow clay field on the channel side.
    for idx,(A,B) in enumerate(zip(SPINE,SPINE[1:])):
        a,b = Vector(A),Vector(B)
        d = (b-a).normalized()
        if idx==4:
            b -= d*.239
        if idx==5:
            a += d*.24
            b -= d*.281
        if idx==6:
            a += d*.28
        length = (b-a).length
        count = ceil(length/.359)
        for row in range(11):
            delta = .5*(row%2)
            for i in range(-1,count):
                t,u = max(0.,(i+delta)/count),min(1.,(i+1+delta)/count)
                if u-t<.0003:
                    continue
                k = rng.choice(buff+buff+[patch])
                lo = -.972+row*.177
                site.strip(brick,a.lerp(b,t),a.lerp(b,u),lo+.174,lo+.002,k,
                           rng.uniform(.009,.011),gap=.005)
        for p,q in site.spans([a,b],1.452):
            for side in (-1,1):
                lo,hi = sorted((side*.978,side*1.078))
                site.strip(pale,p,q,hi,lo,cast,.012,gap=.006)
    put('Long brick promenade',brick)
    put('Arcade joints and channel edging',pale)
    put('Entrance tree grates',grate)

    # Metal lamps sit on thickened square bases in the arcade. Keep the
    # aisle under the cantilever and both channel-side connections open.
    for x,y in ((518.94,-1919.31),(532.41,-1919.107),(546.37,-1919.011)):
        h = z(x,y)
        site.lamps.append([x,y])
        poles.box((x,y,h+.052),(.361,.361,.142),graphite)
        poles.box((x,y,h+.142),(.237,.237,.041),metal)
        poles.stem((x,y,h+.152),(x,y,h+3.291),.069,.045,metal,16)
        poles.stem((x,y,h+3.219),(x,y-.467,h+3.219),.039,.039,metal,12)
        poles.stem((x,y-.473,h+3.123),(x,y-.473,h+3.252),.198,.097,metal,15)
        glass.stem((x,y-.473,h+3.091),(x,y-.473,h+3.127),.181,.192,opal,15)
        block('Portal lamp',(x,y,h+1.626),(.193,.193,3.277))
    for x in (518.18,519.46):
        y = -1917.442
        h = z(x,y)
        for s in (-1,1):
            chain = [(x+s*.517,y-.29,h+.024),(x+s*.517,y+.184,h+.024),
                     (x+s*.517,y+.275,h+.149),(x+s*.517,y-.115,h+.731)]
            for a,b in zip(chain,chain[1:]):
                poles.stem(a,b,.033,.033,graphite,11)
        poles.stem((x-.535,y-.115,h+.731),(x+.535,y-.115,h+.731),.038,.038,graphite,12)
        for d in (-.482,-.137,.208):
            chain = [(x+d,y-.115,h+.721),(x+d+.133,y+.23,h+.181),
                     (x+d+.192,y+.23,h+.174),(x+d+.274,y-.115,h+.72)]
            for a,b in zip(chain,chain[1:]):
                poles.stem(a,b,.015,.015,iron,7)
        block('Cycle stand',(x,y,h+.35),(1.14,.54,.745))
    planting = Form()
    for i,x in enumerate((523.41,530.21,537.01,543.81)):
        y = -1923.533
        h = z(x,y)
        poles.box((x,y,h+.043),(6.74,2.327,.172),patch)
        for s in (-1,1):
            poles.box((x,y+s*1.067,h+.142),(6.685,.11,.161),cast)
            poles.box((x+s*3.292,y,h+.142),(.118,2.031,.161),cast)
        for j in range(34):
            u = x-3.12+j*.189
            for s in (-1,1):
                H = rng.uniform(.521,.618)
                planting.box((u,y+s*.728,h+.186+H*.5),(.203,.525,H),leaf)
                for _ in range(3):
                    planting.crown((u+rng.uniform(-.083,.083),y+s*rng.uniform(.464,.93),h+H+.172),
                                   (.061,.079,.062),leaf,rng,1)
        block('Arcade planters',(x,y,h+.377),(6.702,2.312,.776))
    put('Lamp standards and rails',poles)
    put('Opal lenses',glass)
    put('Clipped planter hedge',planting)
    return site.finish([
        ('PathwaysCrossing',(514.153,-1920.397),(532.321,-1920.213),1.127,25.),
        ('PathwaysDrive',(626.658,-1917.943),(645.27,-1920.86),.974,26.)])
