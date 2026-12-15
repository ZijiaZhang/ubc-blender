"""St John Hospice. Pond, pergola garden and east parking court."""
from math import ceil, sin, cos, tau, radians
import json
import random
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from Campus_Access import group, camera, Grade
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import INK, TRIM, ROOF, panel, patch, opening, slope
from ThunderbirdHomes_Legacy import Dwelling, palette, ROOT, SCANS, CampusHouse, DARK, METAL
import Garden_Materials as gm


SILVER = 'tp_Satin'
from ThunderbirdHomes_Wesbrook import Place as Berton, STONE, PALE, WOOD

from ThunderbirdHomes_Birney import Place as Parent

MODULE = 'HospiceWalkMall'
VIEWS = ['HospiceGarden','HospiceCourtWalk','HospiceArrival']
SITES = {'STJN': ('VBL10156',(-219.70354,-1399.82944))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    POND = [(-247.26,-1353.45),(-245.32,-1352.29),(-243.62,-1354.83),
        (-241.54,-1361.15),(-241.12,-1364.16),(-241.13,-1367.55),
        (-242.87,-1367.81),(-243.40,-1372.61),(-244.60,-1376.28),
        (-246.32,-1378.80),(-247.46,-1377.40),(-248.35,-1374.35),
        (-247.58,-1370.83),(-247.61,-1364.71),(-248.59,-1360.65),
        (-249.81,-1357.65),(-251.78,-1354.72),(-253.49,-1348.65),
        (-249.09,-1351.05)]

    def pond(self):
        level = 77.837
        p = [Vector((*q,level)) for q in reversed(self.POND)]
        self.roof.add(p,tessellate_polygon([p]),'ws_water')
        for a,b in zip(self.POND,self.POND[1:]+self.POND[:1]):
            w = Wall(a,b)
            n = max(1,ceil(w.w/.364))
            for i in range(n):
                t = w.w*(i+.5)/n
                point = w.p(0.,t,0.).xy
                g = self.ground(point)
                w.box(self.body,0.,t,(g+level)/2-.079,.391,w.w/n+.039,max(.428,level-g+.428),'lg_Cinder')
                for k in range(3):
                    r = self.rng.uniform(.147,.329)
                    q = w.p(self.rng.uniform(-.196,.171),t+self.rng.uniform(-.15,.159),level+.058)
                    self.trim.crown(q,(r*.811,r,r*.659),self.rng.choice((STONE,METAL,'lg_Cinder')),self.rng,1)
                if i%4==1:
                    self.spray(w.p(-.321,t,max(g+.142,level+.201)),.327,57)
        for x,y in ((-245.553,-1373.381),(-244.657,-1365.28),(-245.829,-1358.444)):
            for i in range(16):
                p = Vector((x,y,level))
                distance = self.rng.uniform(.292,.814)
                h = self.rng.uniform(.267,.771)
                for j in range(1,8):
                    t = j/7
                    q = Vector((x+distance*t*cos(tau*i/16),y+distance*t*sin(tau*i/16),level+4*h*t*(1.-t)))
                    self.trim.stem(p,q,.017,.014,'ws_water',5)
                    p = q
                self.trim.crown(p,(.087,.066,.051),'la_glass3',self.rng,1)
        self.stats['pond_surface_m'] = level

    def seat(self,x,y,r,theta):
        # Cast seating follows the semicircular bays of hardscape 345.
        z = self.ground((x,y))
        for i in range(15):
            a,b = theta+tau*i/30,theta+tau*(i+1)/30
            w = Wall((x+r*cos(a),y+r*sin(a)),(x+r*cos(b),y+r*sin(b)))
            w.box(self.body,0.,w.w*.5,z+.104,.497,w.w+.054,.621,STONE)
            w.box(self.trim,0.,w.w*.5,z+.461,.599,w.w+.058,.123,PALE)
            if i%3==1:
                w.rod(self.trim,-.258,w.w*.5,z+.224,-.246,w.w*.5,z+.224,.021,DARK,8)

    def court(self):
        self.seat(-208.979,-1382.229,1.328,tau*.549)
        self.seat(-213.802,-1383.677,1.267,tau*.086)
        for i,(x,y) in enumerate(((-214.494,-1385.748),(-207.252,-1380.227))):
            z = self.ground((x,y))
            for k in range(5):
                self.trim.box((x,y+.638*(k-2),z+2.941),(3.885,.046,.055),WOOD)
            s = -1 if i else 1
            for k in range(4):
                self.trim.box((x,y+s*1.182,z+1.593+.236*k),(3.217,.087,.133),'la_oak')
            for side in (-1,1):
                for k in range(19):
                    a = k*1.374
                    p = Vector((x+side*1.516+.146*cos(a),y+s*1.118+.15*sin(a),z+.146*k))
                    q = Vector((x+side*1.516+.146*cos(a+1.374),y+s*1.118+.15*sin(a+1.374),z+.146*(k+1)))
                    self.trim.stem(p,q,.009,.008,'lg_Forest',5)
                    self.spray(q,.076,4)
        for x,y in ((-205.756,-1382.235),(-215.311,-1382.341),(-199.483,-1383.026)):
            z = self.ground((x,y))
            self.body.stem((x,y,z-.136),(x,y,z+.719),.089,.089,DARK,12)
            self.glazing.stem((x,y,z+.719),(x,y,z+.884),.073,.073,'la_lamp',12)
            for k in range(4):
                h = z+.714+k*.055
                self.trim.stem((x,y,h),(x,y,h+.023),.104,.102,DARK,14)
            self.trim.stem((x,y,z+.904),(x,y,z+.973),.112,.057,DARK,14)
        self.walk('Sheltered garden path',(-201.438,-1379.941),(-205.052,-1379.964),.997)
        self.walk('Sheltered garden bend',(-205.052,-1379.964),(-215.771,-1385.637),1.149)
        self.border((-203.79,-1381.034),(-201.759,-1381.041),.821,.366)
        self.border((-215.737,-1381.043),(-215.711,-1377.667),.916,.438)

    def parking(self):
        for i in range(9):
            y = -1386.776-i*2.459
            for j in range(8):
                x = -204.21+j*.638
                pts = [(a,b,self.ground((a,b))+.024) for a,b in
                       ((x,y-.046),(x+.638,y-.046),(x+.638,y+.046),(x,y+.046))]
                slope(self.entrywork,pts,.011,'la_paint')
            if i<8:
                p = (-203.562,y-1.221)
                g = self.ground(p)
                self.body.box((*p,g+.046),(.181,1.559,.143),STONE)
                for s in (-1,1):
                    self.trim.box((p[0],p[1]+s*.514,g+.123),(.157,.126,.023),PALE)
        for k in range(12):
            y = -1386.478-k*1.616
            for d in (-.332,.332):
                x = -204.888+d
                g = self.ground((x,y))
                self.body.box((x,y,g+.042),(.122,1.604,.171),STONE)
            for i in range(16):
                p = Vector((-204.877+self.rng.uniform(-.273,.26),y+self.rng.uniform(-.761,.773),0.))
                p.z = self.ground(p.xy)+.053
                self.trim.crown(p,(.139,.174,.088),self.rng.choice((STONE,PALE,DARK)),self.rng,1)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.5 | St John Hospice · garden walks', MODULE)
    col['sources'] = 'VBL10156 VWF10038, hardscape 345 and 40, Blue Pine and VanMar photography, May 2022 street.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.pond()
        house.court()
        house.parking()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('HospiceGarden',(-250.733,-1362.082),(-244.316,-1364.677,78.198),21.996),
            ('HospiceCourtWalk',(-201.289,-1380.082),(-211.844,-1383.361,80.889),23.547),
            ('HospiceArrival',(-192.071,-1404.917),(-208.862,-1395.135,81.384),23.824)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
