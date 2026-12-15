"""Theology Mall and Chancellor Place, including Iona Drive crossings."""
from math import sin, cos, pi
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Stadium import RoadDetail, SCANS

MODULE = 'TheologyWalk'
VIEWS = ['TheologyCrossing','TheologyWest']


class Chancellor(RoadDetail):
    """Exposed aggregate, concrete unit paving and lanterns on the Iona axis."""
    def setup(self):
        self.grey = [self.use('Southern | Aggregate '+str(i),1.71) for i in range(5)]
        self.cast = self.use('Science | Pale aggregate',1.692)
        self.patch = self.use('Science | Patched concrete',1.597)
        self.white = self.use('Southern | Ivory enamel')
        self.iron = self.use('Science | Iron')
        self.dark = self.use('Street | Graphite')
        self.metal = self.use('Science | Galvanized tube')
        self.red = self.use('Agricultural | Utility red')
        self.opal = self.use('Southern | Opal globe')
        self.paving,self.metalwork,self.glass,self.curbs = Form(),Form(),Form(),Form()

    def herringbone(self,x0,y0,x1,y1,nx,ny,coat=.013):
        # Alternate runs of horizontal and vertical pairs, clipping at the soldier course.
        w,h = (x1-x0)/nx,(y1-y0)/ny
        for i in range(-1,nx):
            for j in range(-1,ny):
                d = (i+j)%4
                if d not in (0,2):
                    continue
                a,b = max(i,0),max(j,0)
                c,e = min(nx,i+(2 if d==0 else 1)),min(ny,j+(1 if d==0 else 2))
                if a>=c or b>=e:
                    continue
                border = a==0 or b==0 or c==nx or e==ny
                k = self.rng.choice(self.grey[1:4]) if not border else self.patch
                self.strip(self.paving,(x0+w*a,y0+h*b),(x0+w*c,y0+h*b),
                           h*(e-b)-.0025,.0025,k,coat+self.rng.uniform(-.001,.001),gap=.005)

    def kerb(self,points,high=.104):
        for a,b in self.spans(points,1.82):
            self.strip(self.curbs,a,b,.083,-.083,self.rng.choice([self.cast,self.patch,self.cast]),
                       high,high+.057,.007)
            self.strip(self.paving,a,b,-.086,-.295,self.patch,.006,gap=.006)

    def lantern(self,x,y):
        h = self.z(x,y)
        self.lamps.append([x,y])
        for a,b,r,R in ((-.09,.125,.174,.155),(.125,.21,.175,.107),(.21,.897,.107,.086),
                        (.897,.945,.119,.119),(.945,1.06,.109,.06),(1.06,4.126,.061,.049),
                        (4.126,4.218,.072,.135),(4.218,4.269,.145,.143),
                        (4.561,4.61,.194,.167),(4.61,4.738,.167,.089),(4.738,4.849,.057,.012)):
            self.metalwork.stem((x,y,h+a),(x,y,h+b),r,R,self.dark,14)
        self.glass.stem((x,y,h+4.266),(x,y,h+4.563),.131,.171,self.opal,12)
        for i in range(6):
            c,s = cos(i*pi/3),sin(i*pi/3)
            self.metalwork.stem((x+c*.135,y+s*.135,h+4.249),(x+c*.171,y+s*.171,h+4.586),
                                .009,.009,self.dark,6)
        self.block('Lantern',(x,y,h+2.39),(.187,.187,4.79))

    def parking(self,x,y,a):
        h = self.z(x,y)
        M = Matrix.Rotation(a,3,'Z')
        p = Vector((x,y,h+2.014))
        f = self.metalwork
        f.stem((x,y,h-.062),(x,y,h+2.189),.031,.028,self.metal,10)
        f.box(p+M@Vector((0,-.034,0)),(.319,.012,.337),self.white,M)
        self.letters('P',p+M@Vector((.004,-.043,.019)),.115,a,self.dark)
        for i in range(21):
            arc = [p+M@Vector((.127*cos(t),-.052,.015+.127*sin(t)))
                   for t in (i*pi*2/21,(i+1)*pi*2/21)]
            f.stem(*arc,.012,.012,self.red,6)
        f.stem(p+M@Vector((-.087,-.054,.104)),p+M@Vector((.089,-.054,-.074)),.012,.012,self.red,6)
        f.box(p+M@Vector((0,-.034,-.319)),(.314,.012,.279),self.white,M)
        for word,d,w in (('VEHICLE',-.24,.239),('WILL BE',-.32,.223),('TOWED',-.394,.215)):
            self.letters(word,p+M@Vector((0,-.045,d)),w,a,self.dark)
        self.block('Parking post',(x,y,h+1.097),(.085,.085,2.21))

    def submit(self):
        self.put('Herringbone aprons and gutters',self.paving)
        self.put('Segmented kerbs',self.curbs,.004)
        self.put('Lantern standards and signs',self.metalwork)
        self.put('Acorn lamp glass',self.glass)


def build(scene):
    col = group(scene,'287 | Theology Mall · Chancellor Place',MODULE)
    col['reference'] = 'Theology Mall 4388–90 and 5225–27, hardscape index 755 and 440.'
    site = Chancellor(scene,col,(404.,339.,84.),'Theology | ',4390)
    site.setup()
    z,rng = site.z,site.rng
    for x,y,x1,y1,n,m in ((387.76,292.52,390.51,299.44,20,49),
                          (420.29,292.44,423.04,298.64,20,45),
                          (391.86,299.75,417.67,302.4,180,19),
                          (393.57,361.05,399.76,363.88,44,20),
                          (409.29,361.08,415.31,363.93,43,20),
                          (401.19,303.83,407.79,307.,49,24)):
        site.herringbone(x,y,x1,y1,n,m,.012)
    site.kerb([(399.785,361.),(399.84,305.01),(400.16,304.16),(400.9,303.861)])
    site.kerb([(407.81,303.86),(408.67,304.23),(409.18,304.94),(409.38,305.63),(409.24,360.89)])
    site.kerb([(409.23,363.91),(408.86,364.92),(408.17,365.31),(400.9,365.32),(399.83,364.71),(399.81,363.87)])
    for x,s in ((393.57,-1),(415.38,1)):
        path = [(x,306.81),(x,307.59),(x+s*2.37,307.69),(x+s*2.37,327.79),
                (x+s*.41,327.84),(x,328.47),(x,331.99),(x+s*.39,332.7),
                (x+s*2.39,332.81),(x+s*2.39,346.13),(x+s*.49,346.17),(x,347.11)]
        site.kerb(path if s<0 else path[::-1])
        if s>0:
            site.kerb([(415.34,361.04),(415.35,347.12)])
        for u,v in ((307.83,327.64),(333.,345.95)):
            for a,b in site.spans([(x+s*2.46,u),(x+s*2.46,v)],1.56):
                site.strip(site.paving,a,b,.28,-.28,site.patch,.006,gap=.006)
    site.kerb([(393.54,349.21),(393.54,351.72)])
    site.kerb([(393.54,359.87),(393.54,360.89)])

    # Sweep the annular apron between the two edges of the mapped ring.
    def xy(r,t):
        return (404.764+r*cos(t),376.39+r*1.016*sin(t))
    for j in range(14):
        r = 3.955+j*.147
        n = round((r+.07)*pi/.142)
        for i in range(n):
            a = (i+.5*(j%2))*2*pi/n
            b = a+2*pi/n
            pts = [xy(t,u) for t,u in ((r+.003,a+.0006),(r+.144,a+.0006),
                                         (r+.144,b-.0006),(r+.003,b-.0006))]
            k = site.patch if j in (0,6,13) else rng.choice(site.grey)
            site.paving.add([(*p,z(*p)+.012) for p in pts],[(0,1,2,3)],k)
    ring = [xy(3.87,i*pi/42) for i in range(85)]
    for a,b in zip(ring,ring[1:]):
        site.strip(site.curbs,a,b,.083,-.083,site.patch,.122,.178,.005)
    ring = [xy(6.13,i*pi/59) for i in range(119)]
    for a,b in zip(ring,ring[1:]):
        site.strip(site.paving,a,b,.113,-.113,site.cast,.008,gap=.003)

    stone,flowers = Form(),Form()
    for y in (315.34,356.21):
        for u,v in ((399.98,402.61),(405.93,409.1)):
            h = z((u+v)*.5,y)
            for j in range(3):
                n = (5 if j%2 else 6)
                for i in range(n):
                    x = u+(i+.5)*(v-u)/n
                    stone.box((x,y,h+.184*j+.05),((v-u)/n-.011,.298,.176),rng.choice(site.grey))
            for j in range(4):
                stone.box((u+(j+.5)*(v-u)/4,y,h+.573),((v-u)/4-.009,.341,.115),site.patch)
            site.block('Granite seat end',((u+v)*.5,y,h+.304),(v-u,.34,.638))
    for x in (400.555,408.354):
        y = 305.331
        h = z(x,y)
        for lo,hi,r,R,k in ((-.05,.044,.149,.152,site.patch),(.044,.423,.152,.226,site.grey[3]),
                            (.423,.46,.24,.24,site.patch),(.46,.464,.198,.198,site.iron)):
            stone.stem((x,y,h+lo),(x,y,h+hi),r,R,k,18)
        for j in range(27):
            a = j*2.398
            r = .161*(j/27)**.5
            p = Vector((x+r*cos(a),y+r*sin(a),h+.563+rng.uniform(-.057,.037)))
            flowers.stem(p-Vector((0,0,.116)),p,.005,.003,site.dark,5)
            for i in range(4):
                flowers.stem(p,p+Vector((.021*cos(i*pi/2),.021*sin(i*pi/2),.012)),.008,.013,site.red,5)
        site.block('Stone urn',(x,y,h+.222),(.426,.426,.467))
    for x in (400.37,408.79):
        for y in (307.06,328.43,350.61):
            site.parking(x,y,(-1 if x<404 else 1)*pi*.478)
    for x,y in ((391.81,291.76),(419.23,291.56),(390.53,330.29),
                (418.06,330.49),(392.67,369.32),(416.43,369.38)):
        site.lantern(x,y)
    site.put('Granite returns and pebbled urns',stone,.007)
    site.put('Red annuals',flowers)
    site.submit()
    return site.finish([
        ('TheologyCrossing',(400.107,300.759),(404.447,308.741),.783,24.5),
        ('TheologyWest',(411.126,381.276),(401.612,372.87),.674,24.)])
