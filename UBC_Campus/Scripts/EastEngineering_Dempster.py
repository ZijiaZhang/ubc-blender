"""Hugh Dempster Pavilion on Agronomy Road."""
from math import atan2, ceil, cos, pi, sin, sqrt

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'DempsterMall'
UID = 'VBL10363'
VIEWS = ('DempsterWest','DempsterLink')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'DMP | Boardformed concrete': (CAST,[1.436,1.471,1.531]),
    'DMP | Pearl fascia': (CAST,[1.841,1.932,2.063]),
    'DMP | Brushed slabs': (CAST,[1.119,1.176,1.223]),
    'DMP | Shaded underside': (CAST,[.792,.785,.741]),
    'DMP | Ballast': (CAST,[.648,.662,.686]),
    'DMP | Mulch': (CAST,[.417,.247,.138]),
}
PARTS = (
    ((38.4470,-791.5687),1.567686,34.7512,19.6680,[
        (47.9198,-793.0794),(47.9783,-774.2227),(28.6671,-774.1626),(28.5705,-805.2173),
        (30.9427,-805.2248),(30.9311,-808.9210),(44.5609,-808.9627),(44.5742,-804.8053),
        (47.7989,-804.8154),(47.8178,-798.7050),(48.2588,-798.7063),(48.2763,-793.0799),
    ]),
)


class Approach:
    def __init__(self,e):
        self.e = e
        self.racks = e.form('Galvanized bicycle hoops',True)
        self.plates = e.form('Base plates and fasteners')
        self.sign = e.form('Directory frame',True)
        self.leaves = e.form('Evergreens and autumn underplanting')
        self.wood = e.form('Twigs')
        self.fern = e.paint('Low laurel',(.075,.119,.039),.763,.024)
        self.pine = e.paint('Broad evergreens',(.037,.079,.028),.781,.017)
        self.red = e.paint('Dogwood red',(.278,.047,.028),.587,.061)
        self.oak = e.paint('Leaf litter',(.323,.181,.062),.777,.038)
        self.branch = e.paint('Stems',(.129,.049,.018),.716,.046)
        self.bronze = e.paint('Dark sign base',(.058,.063,.067),.468,.471)
        self.count = 0

    def hoops(self,f,u,d,n,pitch=.91):
        e = self.e
        for j in range(n):
            v = u+(j-(n-1)*.5)*pitch
            x,y = f.point(v,d,0).xy
            z = e.ground(x,y)
            p = [f.point(v,d+.337,z-.059)]
            for k in range(11):
                t = pi*k/10
                p.append(f.point(v,d+.337*cos(t),z+.647+.337*sin(t)))
            p.append(f.point(v,d-.337,z-.059))
            for a,b in zip(p,p[1:]):
                self.racks.stem(a,b,.026,.026,e.alum,9)
            for s in (-1,1):
                t = d+s*.337
                z0 = e.ground(*f.point(v,t,0).xy)
                self.plates.stem(f.point(v,t,z0-.058),f.point(v,t,z0+.042),.076,.076,e.zinc,12)
                for q in (-1,1):
                    self.plates.stem(f.point(v+.049*q,t,z0+.036),f.point(v+.049*q,t,z0+.065),
                                     .011,.011,e.alloy,6)
            self.count+=1

    def directory(self,f,lines,address,w):
        e = self.e
        z = e.ground(*f.origin.xy)
        f.put(self.sign,0,0,z+1.273,w,.107,.844,e.navy)
        for s in (-1,1):
            u = s*(w*.5+.066)
            h = e.ground(*f.point(u,0,0).xy)
            f.put(self.sign,u,0,(z+1.691+h)*.5,.083,.087,z+1.864-h,e.alloy)
            f.put(self.plates,u,0,h+.054,.212,.224,.204,self.bronze)
            f.put(self.plates,u,0,z+1.793,.094,.101,.027,e.alum)
        for j,t in enumerate(lines):
            wd = w*min(.818,len(t)*.0589)
            e.letters(f,t,-w*.397+wd*.5,.064,z+1.503-.161*j,wd)
        e.letters(f,address,-.092*w,.067,z+.956,w*.641)
        f.put(e.signs,0,.063,z+1.087,w-.166,.033,.022,e.zinc)

    def bed(self,f,start,end,d,red=False):
        e = self.e
        rng = e.rng
        n = max(2,round((end-start)/.439))
        for k in range(n):
            u = start+(k+.5)*(end-start)/n
            v = d+rng.uniform(-.148,.139)
            z = e.ground(*f.point(u,v,0).xy)
            centre = f.point(u,v,z-.013)
            if not red or k%5==0:
                self.leaves.crown(f.point(u,v,z+.271),(.477,.363,.36),
                                  self.pine if k%3 else self.fern,rng,1)
            for j in range(9):
                theta = 2*pi*j/9+rng.uniform(-.187,.187)
                q = rng.uniform(.182,.459)
                ht = rng.uniform(.384,.769)
                tip = f.point(u+q*cos(theta),v+q*sin(theta),z+ht)
                self.wood.stem(centre,tip,.009,.004,self.branch,5)
                for k0 in range(4):
                    root = centre.lerp(tip,.51+.153*k0)
                    t = theta+1.861*k0
                    endp = root+f.point(.129*cos(t),.129*sin(t),rng.uniform(.027,.149))-f.origin
                    off = f.point(-.053*sin(t),.053*cos(t),0)-f.origin
                    mid = root.lerp(endp,.416)
                    col = rng.choice((self.red,self.red,self.oak,self.fern)) if red else rng.choice((self.fern,self.pine))
                    self.leaves.add([root,mid-off,endp,mid+off],[(0,1,2,3)],col)


def build(scene):
    e = Exterior(scene,'Hugh Dempster Pavilion',MODULE,UID,'DMP',
                 'UBC VBL10363, HRDEM, UBC Computer Science, street and oblique photos',SCANS)
    cast,white,paving,soffit,ballast,mulch = e.scans
    a = Approach(e)
    brushed = e.paint('Standing seam',(.446,.513,.565),.366,.531)
    clear = e.paint('Translucent blue sill',(.186,.276,.297),.297,.454)
    silver = e.paint('Window stiles',(.537,.569,.577),.332,.612)
    deep = e.paint('Glass shadow',(.054,.083,.094),.316,.38)
    grout = e.paint('Recesses',(.192,.193,.173),.686,.056)
    seams = e.form('Standing seams')
    skin = e.form('Folded panels',True)
    shell = e.form('Upper facings')
    slots = e.form('Cast panel joints')
    lights = e.form('Globe lamps')
    service = e.form('Roof mechanical screens')
    p = PARTS[0][4]
    # Along Agronomy the projecting metal shell overhangs the base glazing.
    # Include the recessed main and south-west return thresholds in contact.
    low = p[:3]+[(28.668,-792.303),(30.928,-792.309),(30.913,-797.639),
                 (28.578,-797.632),(28.572,-800.712),(29.371,-800.714),
                 (29.367,-802.243),(28.574,-802.241)]+p[3:5]+p[7:]
    e.prism(low,93.177,98.924,cast)
    e.prism(p[:5]+p[7:],98.924,102.232,cast)
    e.prism(p[:5]+p[7:],102.232,105.971,ballast)
    e.body.box((37.751,-807.071,102.388),(13.644,3.819,.402),soffit)
    # Double skin rolled from the vertical fascia onto each roof. Profiles
    # use local run along the roof, negative when moving away from the road.
    def cap(f,w,z,top,depth,r,width):
        path = [(0,z)]
        for k in range(14):
            t = (pi*.5)*k/13
            path.append((r*(cos(t)-1),top-r+r*sin(t)))
        path.append((-depth,top))
        n = round(w/width)
        for j in range(n):
            u,v = w*(j/n-.5),w*((j+1)/n-.5)
            for k,((q,b),(q1,c)) in enumerate(zip(path,path[1:])):
                skin.add([f.point(u,q,b),f.point(v,q,b),f.point(v,q1,c),f.point(u,q1,c)],
                         [(0,1,2,3)],brushed)
                out = 0 if k==0 else .029
                e.span(seams,f.point(u,q+.015,b+out),f.point(u,q1+.015,c+out),.046,.053,e.alloy)
        f.put(shell,0,.018,z-.211,w+.446,.184,.433,white)
        f.put(shell,0,-.033,z-.473,w+.232,.216,.089,e.zinc)
        for s in (-1,1):
            f.put(shell,s*(w*.5+.078),-depth*.5,(z+top)*.5,.213,depth+.068,top-z+.091,white)
            f.put(seams,s*(w*.5+.088),-depth*.5,top+.061,.246,depth+.137,.083,e.zinc)
    south = Face(37.746,-808.943,-.00305)
    cap(south,13.417,102.849,109.311,14.262,.995,.432)
    cap(Face(38.332,-774.191,pi-.0031),18.988,101.374,106.846,14.074,.864,.516)
    # Close the central mechanical strip below the roof caps.
    e.body.box((38.324,-791.487,106.367),(19.119,6.51,.798),ballast)
    service.box((37.842,-791.671,108.839),(11.657,5.767,4.278),brushed)
    service.box((37.842,-791.671,111.037),(11.886,6.011,.216),silver)
    for j in range(17):
        service.box((32.411+j*.674,-791.672,111.171),(.069,5.965,.197),e.zinc)
    for y in (-790.585,-792.85):
        e.grille(Face(43.674,y,pi*.5),0,108.986,1.827,2.01,13)
    # South corner columns and six structural glass modules behind the hood.
    f = Face(37.758,-805.015,.030766)
    for u in (-6.761,6.761):
        f.put(e.body,u,.06,100.403,.391,.473,11.674,cast)
        for z in (96.313,98.964,102.146,104.338):
            f.put(slots,u,.313,z,.402,.011,.021,grout)
    for k in range(6):
        u = (k-2.5)*2.145
        f.put(shell,u,.053,98.48,2.116,.113,7.086,deep)
        for j,(z,z1) in enumerate(((95.137,96.132),(96.132,98.189),(98.189,99.272),
                                    (99.272,100.392),(100.392,101.741))):
            if j in (0,2) and k not in (1,4):
                f.put(shell,u,.151,(z+z1)*.5,2.092,.063,z1-z,clear)
            else:
                e.pane(f,u,.183,(z+z1)*.5,2.095,z1-z)
            f.put(e.frames,u,.222,z,2.158,.117,.067,silver)
        f.put(e.frames,u-1.07,.229,98.446,.081,.122,6.998,silver)
        if k in (1,4):
            for z in (96.697,99.868,101.041):
                f.put(e.frames,u,.241,z,2.154,.141,.074,silver)
    f.put(e.frames,6.431,.223,98.446,.081,.122,6.998,silver)
    for u in (-7.953,8.326):
        side = Face(37.756,-805.287,-.00305) if u<0 else Face(37.756,-804.857,-.00305)
        e.window(side,u-1.075,u+1.075,95.226,105.791,2,5,d=.098,mat=silver)
    for u in (-6.271,-3.028,0,3.028,6.271):
        south.put(shell,u,-1.88,102.197,.046,3.613,.108,e.zinc)
    # North street wall has a scored cast base and pale round lamps.
    north,L = edge(p,1)
    for j in range(9):
        u = j*L/8
        north.put(slots,u,.025,97.885,.021,.026,6.221,grout)
        if j%2==1:
            z = e.ground(*north.point(u,.231,0).xy)+2.53
            north.put(lights,u,.083,z,.173,.159,.235,e.steel)
            lights.stem(north.point(u,.143,z),north.point(u,.241,z),.143,.146,e.zinc,14)
            lights.crown(north.point(u,.255,z),(.136,.164,.164),e.opal,e.rng,1)
        for k in range(6):
            z = 95.428+.928*k
            if not j:
                north.put(slots,L*.5,.027,z,L,.023,.018,grout)
            if j<8:
                for v in (.302,L/8-.302):
                    slots.stem(north.point(u+v,.024,z+.174),north.point(u+v,.045,z+.174),
                               .021,.021,grout,8)
    # Entrances line up with the campus survey. Use the setback instead of
    # bringing the paired doors out to the western building limit.
    west = Face(28.599,-795.07,-pi*.5-.00311)
    entrance,z = e.door(432,30.9131,-795.0698,-pi*.5-.00311,count=2,colour=silver)
    e.window(entrance,-2.334,-1.151,z+.123,z+2.416,1,mat=silver,clear=True)
    e.window(entrance,1.151,2.273,z+.123,z+2.416,1,mat=silver,clear=True)
    e.window(entrance,-2.391,2.28,z+2.49,98.711,4,mat=silver,clear=True)
    entrance.put(shell,0,1.217,98.838,5.088,2.451,.147,soffit)
    e.letters(entrance,'Hugh Dempster Pavilion',0,.248,z+2.769,2.586)
    e.door(213,29.366,-801.4632,-pi*.5-.00311,colour=e.slate,glass=False)
    e.door(1131,48.2357,-796.7625,pi*.5-.00311,colour=silver)
    for i in (0,2,8,10):
        f,L = edge(p,i)
        for j in range(3):
            z = 95.164+j*3.754
            if i==2 and j==0:
                runs = ((.286,17.871),(23.828,25.838),(28.581,30.893))
            elif i==10 and j==0:
                runs = ((3.098,L-.232),)
            else:
                runs = ((.266,L-.266),)
            for u,v in runs:
                e.window(f,u,v,z,z+(3.189 if j==0 else 2.979),max(1,round((v-u)/1.589)),
                         2,mat=silver)
                f.put(shell,(u+v)*.5,.144,z+3.219,v-u,.237,.366,clear)
            f.put(shell,L*.5,.107,z+3.546,L,.282,.236,white)
    # The two groups of three hoops straddle trees 1893, 8124 and 4600.
    a.hoops(south,-.687,2.615,3,.827)
    a.hoops(south,5.651,2.479,3,.807)
    a.bed(south,-6.206,6.185,1.031,True)
    a.bed(south,-8.588,-7.29,-.393,True)
    a.bed(south,7.535,9.558,-.687,True)
    a.directory(Face(29.649,-810.524,-.243),('Hugh Dempster','Pavilion'),'6245 Agronomy Road',1.802)
    e.pavement(26.826,30.727,-797.289,-792.837,paving,1.162)
    e.stats.update(hoops=a.count,roof_m=[106.846,109.311,111.27])
    return e.finish(((VIEWS[0],20.638,-799.298,(29.638,-794.937,98.944),21),
                     (VIEWS[1],25.913,-818.742,(37.231,-805.516,101.291),22)))
