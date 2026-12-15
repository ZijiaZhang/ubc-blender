"""West Mall from Memorial Road to Crescent Road, shared street furniture."""
from math import pi, sin, cos, tau, atan2
from mathutils import Matrix, Vector
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'TheatreWalk'
VIEWS = ['TheatreRoad','TheatreCrossing']


class Crossing(Chancellor):
    """Terrain-following road paint, ironwork and octagonal stop signs."""
    def setup(self):
        super().setup()
        self.worn = self.use('West crossing | Worn lines')
        self.stripe = self.use('Bosque | Faded road stripe')
        self.asphalt = self.use('Lower | Resurfaced',1.69)
        self.tar = self.use('Thunderbird | Bitumen')
        self.amber = self.use('Agricultural | Ochre cap')
        self.navy = self.use('Southern | Porcelain blue')
        self.paint,self.repairs = Form(),Form()

    def line(self,a,b,w=.163,yellow=False,loss=.021):
        for p,q in self.spans((a,b),.221):
            if self.rng.random()<loss:
                continue
            k = self.stripe if yellow else self.rng.choice((self.worn,self.worn,self.white))
            self.strip(self.paint,p,q,w*.5,-w*self.rng.uniform(.423,.51),k,.009)

    def teeth(self,p,d,count=2,width=.508,length=1.17,pitch=1.529):
        p = Vector(p)
        d = Vector(d).normalized()
        n = Vector((-d.y,d.x))
        for i in range(count):
            c = p+n*pitch*(i-(count-1)*.5)
            for j in range(12):
                a,b = j/12.,(j+1)/12.
                pts = (c-d*(length*a)-n*(width*(1-a)*.5),c-d*(length*a)+n*(width*(1-a)*.5),
                       c-d*(length*b)+n*(width*(1-b)*.5))
                if j<11:
                    pts += (c-d*(length*b)-n*(width*(1-b)*.5),)
                self.paint.add([(*u,self.z(*u)+.011) for u in pts],[tuple(range(len(pts)))],
                               self.rng.choice((self.white,self.worn)))

    def stop(self,x,y,angle,extra=False):
        f = self.metalwork
        h = self.z(x,y)
        R = Matrix.Rotation(angle,3,'Z')
        p = Vector((x,y,h+2.156))
        def at(a,b,c):
            return p+R@Vector((a,b,c))
        f.stem((x,y,h-.09),(x,y,h+2.395),.027,.025,self.metal,10)
        for r,t,k in ((.362,-.026,self.metal),(.36,-.035,self.white),(.341,-.038,self.red)):
            pts = [at(r*cos(i*tau/8+pi/8),t,r*sin(i*tau/8+pi/8)) for i in range(8)]
            f.add(pts,[tuple(reversed(range(8))) if t==-.026 else tuple(range(8))],k)
        self.letters('STOP',at(0,-.043,0),.531,angle,self.white)
        for z in (-.226,.226):
            f.stem(at(0,-.041,z),at(0,-.048,z),.012,.01,self.iron,7)
        if extra:
            f.box(at(0,-.036,-.464),(.36,.017,.142),self.red,R)
            self.letters('ALL WAY',at(0,-.048,-.464),.302,angle,self.white)
        self.block('Stop sign',(x,y,h+1.184),(.091,.091,2.384))

    def lid(self,x,y,r=.322):
        h = self.z(x,y)
        for a,b,d,k in ((-.04,.016,r,self.tar),(.016,.023,r-.019,self.iron)):
            self.repairs.stem((x,y,h+a),(x,y,h+b),d,d,k,24)
        for j in range(-7,8):
            q = j*r*.116
            w = ((r-.043)**2-q*q)**.5
            self.repairs.box((x+q,y,h+.024),(.011,2*w,.005),self.dark)
        for d in (-.116,.116):
            self.repairs.box((x,y+d,h+.029),(.071,.027,.007),self.tar)

    def finish_work(self):
        for key,f in (('Paving and channels',self.paving),('Curb returns',self.curbs),
                      ('Standards and signs',self.metalwork),('Lamp globes',self.glass),
                      ('Road repairs',self.repairs),('Traffic markings',self.paint)):
            if f.f:
                self.put(key,f)


def build(scene):
    col = group(scene,'397 | West Mall · Crescent and theatre access',MODULE)
    col['reference'] = 'UBC 2149, 2153, 6462–68, 6926, 6927, 7377–78 and hardscape 769, 822'
    site = Crossing(scene,col,(-258.,182.,83.),'Theatre road | ',2151)
    site.setup()
    for y in (131.61,207.35,220.54):
        for d in (-1.47,1.47):
            site.line((-267.02,y+d),(-260.12,y+d),.197,loss=.076 if y>200 else .026)
    for y,Y in ((103.75,128.88),(134.1,204.96),(222.91,234.25)):
        site.line((-263.54,y),(-263.61,Y),.109,True)
    for x,y,dy in ((-261.854,129.421,1),(-265.396,133.858,-1)):
        site.teeth((x,y),(0,dy))
    for x,y,X,Y in ((-263.667,204.68,-260.15,204.68),(-263.75,223.018,-267.03,223.018),
                    (-257.877,209.614,-257.89,216.489),(-260.698,209.101,-260.704,217.57)):
        site.line((x,y),(X,Y),.243,loss=.114)
    for x,y,a in ((-259.53,204.84,0),(-267.984,222.853,pi),(-256.316,217.562,pi/2)):
        site.stop(x,y,a,True)
    site.kerb(((-260.036,129.44),(-259.884,103.75)))
    site.kerb(((-260.02,205.08),(-259.972,198.4),(-260.03,133.762)))
    for y,Y in ((103.75,129.44),(133.762,205.238),(222.614,234.25)):
        site.kerb(((-267.139,y),(-267.209,Y)))
    site.kerb(((-255.31,217.189),(-252.13,216.306),(-207.1,216.344)))
    site.kerb(((-221.91,209.695),(-252.46,209.702),(-255.16,209.17)))
    for a,b in site.spans(((-259.904,103.75),(-260.063,199.8)),1.84):
        site.strip(site.paving,a,b,-.141,-1.666,site.rng.choice((site.patch,site.cast)),.009,gap=.009)
    for a,b in site.spans(((-252.33,209.689),(-221.941,209.719)),1.787):
        site.strip(site.paving,a,b,-.14,-2.098,site.cast,.009,gap=.009)
    for x,y,X,Y,w in ((-263.59,211.84,-263.59,214.015,1.17),(-259.2,212.014,-221.,212.015,1.63),
                      (-262.023,143.34,-262.023,147.62,1.439),(-265.092,159.22,-265.092,161.83,1.16)):
        for a,b in site.spans(((x,y),(X,Y)),.722):
            site.strip(site.repairs,a,b,w,-w,site.asphalt,.004)
    for x,y in ((-263.61,212.97),(-266.457,214.308),(-222.885,211.322)):
        site.lid(x,y)
    for x,y in ((-258.38,123.79),(-258.368,147.27),(-258.45,175.698),(-259.64,207.68),
                (-267.814,204.15),(-257.69,218.78)):
        h = site.z(x,y)
        d = -1 if x>-264 else 1
        f = site.metalwork
        f.stem((x,y,h-.07),(x,y,h+.67),.127,.113,site.dark,12)
        f.stem((x,y,h+.67),(x,y,h+5.733),.071,.052,site.dark,12)
        f.box((x+.334*d,y,h+5.732),(.715,.208,.112),site.dark)
        site.glass.box((x+.45*d,y,h+5.669),(.44,.165,.017),site.opal)
        site.lamps.append([x,y])
        site.block('Streetlight',(x,y,h+2.89),(.166,.166,5.8))
        if y>207:
            f.box((x,y,h+3.41),(1.13,.061,.172),site.navy)
            for a in (0,pi):
                site.letters('Crescent Rd',(x,y-.036*cos(a),h+3.409),.918,a,site.white)
            f.box((x,y,h+3.248),(1.13,.053,.118),site.amber)
    for x,y in ((-237.09,208.34),(-238.41,217.25),(-221.72,217.06)):
        site.globe(site.metalwork,site.glass,x,y)
    x,y = -258.604,207.086
    h = site.z(x,y)
    for a,b,r,R,k in ((-.067,.619,.122,.117,site.red),(.606,.686,.151,.151,site.red),
                      (.688,.808,.143,.058,site.amber),(.808,.856,.048,.046,site.amber)):
        site.metalwork.stem((x,y,h+a),(x,y,h+b),r,R,k,14)
    site.metalwork.stem((x-.201,y,h+.504),(x+.201,y,h+.504),.079,.079,site.red,10)
    site.block('Hydrant',(x,y,h+.414),(.29,.26,.846))
    site.finish_work()
    return site.finish([('TheatreRoad',(-258.934,121.13),(-262.16,142.41),1.22,27.1),
                        ('TheatreCrossing',(-243.96,208.487),(-261.254,213.8),1.58,23.3)])
