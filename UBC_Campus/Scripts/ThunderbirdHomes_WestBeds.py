"""Field Studies. Gate returns, side gardens and rainwater details."""
from math import ceil, sin, cos, tau, radians
import json
import random
import bpy
from mathutils import Vector
from Campus_Access import group, camera, Grade
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import INK, TRIM, ROOF, panel, patch, opening, slope
from ThunderbirdHomes_Legacy import Dwelling, palette, ROOT, SCANS, CampusHouse, DARK, METAL
import Garden_Materials as gm


SILVER = 'tp_Satin'
from ThunderbirdHomes_Wesbrook import Place as Berton, STONE, PALE, WOOD

from ThunderbirdHomes_Birney import Place as Parent

MODULE = 'WestMallBedsMall'
VIEWS = ['FieldGarden','FieldBeds','StudioYard']
SITES = {'TFS': ('VBL10223',(-297.5827,-1258.01088)),
         'PLS1': ('VBL10433',(-308.58845,-1239.09856)),
         'PLS2': ('VBL10432',(-286.32476,-1234.68366))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def downpipes(self,indices,eave):
        self.wing(self.rings[0])
        for j in indices:
            w = self.walls[j]
            w.box(self.trim,.407,w.w/2,eave-.064,.185,w.w+.134,.143,METAL)
            w.box(self.trim,.409,w.w/2,eave+.017,.207,w.w+.148,.038,TRIM)
            for u in (.351,w.w-.373):
                z = self.ground(w.p(.286,u,0.).xy)
                line = [(.416,eave-.044),(.416,eave-.354),(.263,eave-.511),
                        (.263,z+.354),(.383,z+.173),(.694,z+.117)]
                for (x,h),(y,k) in zip(line,line[1:]):
                    w.rod(self.trim,x,u,h,y,u,k,.047,METAL,10)
                for h in (z+.713,eave-.812):
                    w.rod(self.trim,.263,u,h,.263,u,h+.077,.056,SILVER,10)
                    w.box(self.trim,.22,u,h+.032,.089,.173,.049,DARK)
                self.grating(w,.743,u,.418)

    def hydrant(self):
        x,y = -279.361,-1240.389
        z = self.ground((x,y))
        def ring(a,b,p,q,mat):
            self.trim.stem((x,y,z+a),(x,y,z+b),p,q,mat,16)
        ring(-.13,.148,.18,.172,DARK)
        ring(.106,.162,.194,.193,'yard_red')
        ring(.159,.564,.115,.123,'yard_red')
        ring(.564,.803,.143,.143,'yard_red')
        ring(.803,.872,.176,.176,'yard_hat')
        ring(.872,.978,.164,.053,'yard_hat')
        ring(.976,1.014,.039,.039,DARK)
        for i in range(8):
            t = i*tau/8
            u,v = x+.163*cos(t),y+.163*sin(t)
            self.trim.stem((u,v,z+.157),(u,v,z+.187),.018,.018,METAL,6)
        for angle in (0.,tau/4,-tau/4):
            def p(d):
                return (x+d*cos(angle),y+d*sin(angle),z+.676)
            self.trim.stem(p(.074),p(.217),.077,.079,'yard_red',12)
            self.trim.stem(p(.209),p(.251),.091,.09,'yard_hat',12)
            self.trim.stem(p(.243),p(.28),.034,.033,DARK,6)
        self.block('Hydrant plinth',Wall((x,y),(x,y+1)),0.,0.,z+.411,.42,.461,.973)

    def gate(self):
        self.downpipes((4,6),84.741)
        self.hydrant()
        for a,b in (((-281.047,-1234.179),(-285.156,-1234.207)),
                    ((-281.192,-1239.204),(-285.194,-1239.188))):
            w = Wall(a,b)
            g,h = self.ground(a),self.ground(b)
            w.rod(self.rail,.061,.089,g+.119,.061,w.w-.104,h+.129,.027,DARK)
            w.rod(self.rail,.066,.089,g+.122,.066,w.w-.098,h+1.799,.019,DARK)
            for height in (.29,1.583):
                w.rod(self.rail,0.,0.,g+height,0.,0.,g+height+.138,.073,SILVER,10)
                w.box(self.trim,.042,.122,g+height+.062,.111,.203,.066,METAL)
            w.rod(self.trim,0.,w.w,h+1.922,0.,w.w,h+2.037,.058,METAL)
            w.box(self.trim,.067,w.w-.109,h+.947,.089,.264,.083,DARK)
        self.grating(self.walls[6],1.04,16.83,1.669)

    def garden(self):
        self.downpipes((1,3),81.962)
        for y in (-1216.733,-1221.547,-1226.528):
            x = -282.346
            z = self.ground((x,y))
            for side in (-1,1):
                for k in range(3):
                    self.trim.box((x+side*.548,y,z-.023+k*.134),(.051,3.811,.123),WOOD)
                    self.trim.box((x,y+side*1.913,z-.023+k*.134),(1.125,.054,.123),WOOD)
                for i in range(3):
                    u = y+(i-1)*1.794
                    self.trim.box((x+side*.586,u,z+.171),(.051,.09,.489),METAL)
                    for h in (z+.058,z+.241):
                        self.trim.stem((x+side*.604,u,h),(x+side*.635,u,h),.016,.018,SILVER,6)
            for i in range(16):
                u = y-1.574+.211*i
                side = 1 if i%2 else -1
                p = Vector((x+.287*side,u,z+.361))
                q = p+Vector((.031,0.,self.rng.uniform(.136,.416)))
                self.trim.stem(p,q,.011,.004,'lg_Forest',5)
                for k in range(3):
                    tip = q+Vector((.127*cos(i+k),.122*sin(i+k),.124))
                    self.spray(tip,.063,7,side<0 and i%7==0)
        w = self.walls[2]
        _,t = opening(w,self.entry)
        self.grating(w,.271,t,1.228)
        for side in (-1,1):
            w.box(self.entrywork,.284,t+side*.489,self.base+1.011,.126,.034,1.668,'yard_red')
        w.box(self.entrywork,.296,t,self.base+.128,.11,1.016,.177,METAL)

    def station(self):
        self.downpipes((1,3),80.982)
        w = self.walls[3]
        _,t = opening(w,self.entry)
        self.grating(w,.759,t,1.573)
        for i in range(6):
            x = .29+i*.448
            u = t+1.014
            p = w.p(x,u,0.).xy
            w.box(self.trim,x,u,self.ground(p)+.043,.437,.136,.142,STONE)
        self.border((-306.972,-1236.739),(-306.964,-1231.912),.714,.463)
        self.border((-306.936,-1229.628),(-306.944,-1225.124),.692,.512)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.4 | West Mall · field and yard edges', MODULE)
    col['sources'] = 'VBL10223 VBL10432 VBL10433, July 2022 UBC Studios panoramas, UBC Plant Care Services.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('yard_red',(.491,.032,.016),.493,.262,'Field | Hydrant paint')
    gm.basic('yard_hat',(.695,.437,.037),.473,.294,'Field | Hydrant cap')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='TFS':
            house.gate()
        elif code=='PLS1':
            house.station()
        else:
            house.garden()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('FieldGarden',(-301.173,-1236.024),(-308.821,-1233.109,79.249),24.561),
            ('FieldBeds',(-276.179,-1228.584),(-282.241,-1224.727,78.663),23.941),
            ('StudioYard',(-274.426,-1236.273),(-283.285,-1239.021,79.114),21.997)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
