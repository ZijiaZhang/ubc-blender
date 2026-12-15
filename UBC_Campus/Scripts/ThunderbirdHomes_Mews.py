"""The Mews and Robert H. Lee MBA House."""
from math import ceil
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

from ThunderbirdHomes_Granite import Place as Parent

MODULE = 'MewsMall'
VIEWS = ['MewsLane','MewsCorner','MbaHouse']
SITES = {'MEWS': ('VBL10165',(490.43958,-1872.2654)),
         'MBAH': ('VBL10403',(491.55931,-1953.81972))}


class Place(Parent):


    def __init__(self, frame, grade, col, record):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = SITES[self.code]
        points = [inv @ Vector(p) for p in record['vertices']]
        edges = {a: b for a, b, c in record['faces'] if points[a].z == points[b].z < points[c].z}
        self.rings = []
        while edges:
            ring = []
            a = next(iter(edges))
            while a in edges:
                ring.append(points[a].xy.copy())
                a = edges.pop(a)
            self.rings.append(ring)
        self.base = self.ground(self.entry)+.039
        self.stats = dict(uid=uid, entry=[*self.entry, round(self.base, 4)], windows=0, doors=0,
                          bricks=0, balconies=0, gables=0, blocks=[],
                          original_cap_m=round(max(p.z for p in points), 4), roof_z_m=[], levels=[])
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def canopy(self,w,t,z,width,depth):
        w.box(self.roof,depth/2,t,z,depth,width,.046,'prom_guard')
        w.box(self.trim,depth,t,z-.104,.141,width,.179,DARK)
        count = max(3,round(width/1.212))
        for i in range(count+1):
            u = t+width*(i/count-.5)
            w.box(self.trim,depth*.5,u,z-.103,depth,.091,.158,DARK)
            if i in (0,count):
                w.rod(self.trim,.174,u,z+.881,depth-.126,u,z+.032,.028,METAL,6)

    def pier(self,w,t,z,h,red):
        w.box(self.body,.148,t,z+h/2,.498,.629,h+.21,PALE)
        w.box(self.trim,.191,t,z+.291,.529,.701,.714,'lg_Cinder')
        if red:
            for i in range(round((h-.672)/.083)):
                half = .113 if i%2 else -.113
                for s in (-1,1):
                    a,b = (-.313,half) if s<0 else (half,.313)
                    w.box(self.brick,.409,t+(a+b)*.5,z+.695+i*.083,
                          .054,b-a-.009,.074,self.rng.choice(('la_Hearth','la_Kiln','la_Flashed')))
        else:
            for k in range(3):
                w.box(self.brick,.406,t,z+.774+k*1.216,.041,.628,.023,'lg_Bracken')

    def lintel(self,w,t,z,width):
        # Suspended tenant blade and the short metal bar at each bay.
        x = t-width*.326
        w.rod(self.entrywork,.14,x,z+.127,1.139,x,z+.127,.028,DARK)
        for d in (.46,1.036):
            w.rod(self.entrywork,d,x,z+.127,d,x,z-.129,.019,METAL)
        w.box(self.entrywork,.748,x,z-.312,.738,.087,.415,DARK)
        w.box(self.entrywork,.748,x,z-.257,.492,.099,.057,STONE)

    def develop(self,mews):
        self.wing(self.rings[0])
        high = 101.464 if mews else 95.421
        total = 5 if mews else 4
        lobby = self.base+(4.212 if mews else 3.869)
        pitch = (high-lobby)/(total-1)
        CampusHouse.lid(self,self.ring,high,total)
        if mews:
            for y in (-1850.536,-1890.742):
                CampusHouse.lift(self,475.432,y,high,102.73,9.471,6.241)
        else:
            self.hip(461.212,493.998,-1977.598,-1934.565,high+.134,99.174)
            self.roof.box((480.317,-1954.29,98.879),(8.191,10.556,1.015),'lg_Cinder')
        for j,w in enumerate(self.walls):
            t = w.w*.5
            z = self.ground(w.p(.105,t,0.).xy)+.057
            gaps = []
            primary = j==(38 if mews else 1)
            if primary:
                d,u = opening(w,self.entry)
                if mews:
                    u = t
                gaps.append(self.portal(w,min(-.411,d),u,z,2.78,3.183,.016))
                self.canopy(w,u,z+3.379,4.842 if mews else 6.151,2.156)
                self.walk('Wesbrook Mall lobby',(496.497,-1872.167) if mews else
                          (496.471,-1954.295),self.entry,2.456)
                self.text(w,'3333' if mews else 'MBA HOUSE',.302,u,z+3.057,
                          .571 if mews else 1.443,'la_paint')
            commercial = j in ((4,5,9,12,16,20,23,27,28,32,36,40) if mews else (1,4,8,9,20,25,29))
            if commercial and w.w>8.2 and not primary:
                gaps.append(self.portal(w,-.539,t,z,1.981,2.826,.016))
                self.canopy(w,t,z+3.137,4.297,1.473)
            self.shell(w,z+.286,high,gaps,'la_Hearth' if mews else 'lg_Dark wood')
            if w.w<1.378:
                continue
            n = max(1,round(w.w/(3.759 if mews else 5.233)))
            span = w.w/n
            for i in range(n):
                u = span*(i+.5)
                if all(abs(u-(a+b)/2)>(b-a+span)*.5 for a,b,_ in gaps):
                    self.store(w,u,z,span-.471,lobby-z-.163,False)
                    if mews and commercial:
                        self.lintel(w,u,z+2.982,span)
                if not any(a-.33<span*i<b+.33 for a,b,_ in gaps):
                    self.pier(w,span*i,z,lobby-z,mews)
                for k in range(total-1):
                    h = lobby+k*pitch
                    if mews:
                        self.aluminum_window(w,u,h+.44,span-.727,pitch-.914,3,False)
                        if (i+j)%2==0 and span>2.356:
                            self.glass_balcony(w,u,h,span-.098,1.041)
                        w.box(self.trim,.181,u,h+.327,.242,span-.435,.137,STONE)
                    else:
                        width = span*.787
                        front = Wall(w.p(.482,u-width/2,0.).xy,w.p(.482,u+width/2,0.).xy)
                        w.box(self.body,.229,u,h+pitch/2,.497,width,pitch,'lg_Walnut')
                        self.aluminum_window(front,width/2,h+.924,width-.253,pitch-1.172,
                                             max(2,round(width/1.147)),False)
                        for row in range(7):
                            front.box(self.skin,.066,width/2,h+.073+row*.112,.108,width,.091,'la_oak')
                        if k==total-2:
                            w.rod(self.trim,.054,u-width*.5,high-1.249,
                                  .879,u-width*.5,high-.102,.079,WOOD,4)
            w.box(self.trim,.219,t,lobby-.083,.42,w.w+.063,.171,DARK)
            w.box(self.roof,.413,t,high,.964,w.w+.231,.147,DARK)
            w.box(self.trim,.457,t,high-.122,.88,w.w+.191,.083,'la_oak')
            if mews and j==36:
                self.text(w,'MEWS',.428,w.w-.531,z+2.201,.832,'la_paint')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '307 | Wesbrook Mall · The Mews and MBA House', MODULE)
    col['sources'] = 'VBL10165 VBL10403, UBC Properties Trust, VanMar, HRDEM, streets and access paths.'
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
        house.develop(code=='MEWS')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('MewsLane',(500.388,-1875.112),(491.316,-1872.245,87.249),21.561),
            ('MewsCorner',(501.054,-1827.877),(492.241,-1839.251,90.036),21.417),
            ('MbaHouse',(501.883,-1944.287),(493.786,-1954.053,86.794),22.366)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
