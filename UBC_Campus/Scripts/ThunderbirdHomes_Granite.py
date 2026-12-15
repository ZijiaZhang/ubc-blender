"""Granite Terrace, the supermarket and bank pavilion."""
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

from WestStudies_Audain import letters

MODULE = 'GraniteMall'
VIEWS = ['GraniteTerrace','GraniteCommercial','GraniteCourt']
SITES = {'GRT1': ('VBL10164',(461.47384,-1790.20063)),
         'GRT2': ('VBL10414',(471.471,-1799.6492))}


class Place(Berton):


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

    def text(self,w,body,d,t,z,width,mat):
        letters(self.entrywork,self.col,w,body,d,t,z,width,mat)

    def store(self,w,t,z,width,h,overhang=False):
        self.aluminum_window(w,t,z+.225,width-.156,h-.426,max(2,round(width/1.226)),True)
        count = max(2,round(width/1.226))
        for j in range(count+1):
            w.box(self.trim,.224,t+(width-.156)*(j/count-.5),z+h/2,.122,.103,h,DARK)
        w.box(self.trim,.241,t,z+h*.727,.14,width,.127,DARK)
        if overhang:
            slope(self.trim,[w.p(d,u,v) for d,v in ((.162,z+h*.892),(1.561,z+h*.733))
                             for u in ((t-width/2,t+width/2) if d<1. else (t+width/2,t-width/2))],
                  .117,DARK)
            for s in (-1,1):
                u = t+s*width*.452
                w.rod(self.trim,.228,u,z+h-.084,1.419,u,z+h*.758,.032,METAL,8)

    def splitstone(self,w,d,t,z,width,height):
        w.box(self.body,d,t,z+height/2,.417,width,height+.413,'lg_Bracken')
        for k in range(ceil(height/.219)):
            count = max(1,round(width/.412)+k%2)
            for i in range(count):
                w.box(self.brick,d+.223,t+width*((i+.5)/count-.5),z+.219*(k+.5),.081,
                      width/count-.012,.201,self.rng.choice(('tp_Silt','lg_Cinder','la_Paver')))

    def supermarket(self,w,t,z):
        gate = self.portal(w,-1.748,t,z,5.161,3.498,.01)
        self.walk('Market doors',(436.134,-1822.858),(435.97842,-1820.9299),4.631)
        # The low canopy falls from the inset sign wall toward the plaza.
        a,b = .351,w.w-.344
        rise,run = z+6.617,z+4.338
        slope(self.roof,[w.p(d,u,v) for d,u,v in [(-8.403,a,rise),(-8.403,b,rise),
              (1.488,b,run),(1.488,a,run)]],.164,'lg_Cinder')
        for i in range(43):
            u = a+(b-a)*i/42
            w.rod(self.trim,-8.403,u,rise,1.488,u,run,.031,SILVER,6)
        for i in range(6):
            u = a+(b-a)*i/5
            w.box(self.body,.484,u,z+2.047,.247,.226,4.77,DARK)
        w.box(self.trim,.441,(a+b)/2,z+4.304,.412,b-a+.191,.369,DARK)
        w.box(self.roof,-8.493,(a+b)/2,z+6.284,.472,b-a,3.744,PALE)
        self.text(w,'save on foods',-8.187,(a+b)/2,z+7.466,8.441,'gt_leaf')
        return gate

    def terrace(self):
        ring = self.rings[0]
        self.wing(ring)
        podium = 94.886
        back = Vector((429.337,-1812.287))
        CampusHouse.lid(self,ring[:57]+[back]+ring[60:],podium,1)
        CampusHouse.lid(self,ring[56:61]+[back],90.731,1)
        CampusHouse.riser(self,ring[56],back,90.731,podium,PALE)
        CampusHouse.riser(self,back,ring[60],90.731,podium,PALE)
        for j,w in enumerate(self.walls):
            z = self.ground(w.p(.162,w.w/2,0.).xy)+.06
            gaps = []
            if j==56:
                # The main retail entrance is nested within the mixed-use UID.
                _,t = opening(w,(435.97842,-1820.9299))
                gaps.append(self.supermarket(w,t,z))
            elif j in (1,39):
                point = self.entry if j==1 else (362.296,-1804.642)
                d,t = opening(w,point)
                gaps.append(self.portal(w,min(-.59,d),t,z,3.216,3.267,.013))
                if j==1:
                    self.walk('Residential lobby',(466.386,-1787.634),point,2.318)
                    self.porte(w,t,z,5.316,2.152,3.667,True)
            top = 90.731 if j in (56,57,58,59,60) else podium
            self.shell(w,z+.385,top,gaps,PALE)
            if j in (48,52):
                # Facing the narrow Berton loading lane. Both shutter planes
                # are closed. The side piers carry a projecting concrete hood.
                t = w.w*.5
                width = w.w-.984
                clear = 3.356 if j==48 else 4.873
                w.box(self.entrywork,.101,t,z+clear/2,.076,width+.238,clear+.188,DARK)
                for k in range(ceil(clear/.167)):
                    h = z+(k+.5)*.167
                    w.box(self.entrywork,.157,t,h,.072,width,.152,METAL if j==48 else 'lg_Cinder')
                for s in (-1,1):
                    self.splitstone(w,.271,t+s*(width*.5+.251),z,.458,clear+.42)
                    w.rod(self.body,.967,t+s*(width*.5-.184),z-.103,.967,t+s*(width*.5-.184),
                          z+.977,.087,'tp_Buff',12)
                w.box(self.trim,.397,t,z+clear+.241,1.183,w.w+.117,.336,'lg_Cinder')
                w.box(self.trim,.65,t,z+clear+.048,.211,1.433,.068,'la_lamp')
                continue
            if w.w<1.477:
                continue
            retail = j in (42,44,48,52,54,56,57,58,60,61)
            n = max(1,round(w.w/(5.547 if retail else 3.677)))
            for k in range(n):
                t = (k+.5)*w.w/n
                if any(abs(t-(a+b)/2)<(b-a+w.w/n)/2 for a,b,_ in gaps):
                    continue
                if retail:
                    self.store(w,t,z,w.w/n-.398,min(4.615,top-z-.109),j not in (56,57))
                    self.splitstone(w,.115,w.w*k/n,z,.498,min(4.667,top-z+.067))
                else:
                    self.window(w,-.017,t,z+.938,w.w/n-.723,2.413,3,.766)
            if top==podium:
                w.box(self.trim,.193,w.w/2,z+4.862,.386,w.w+.079,.242,STONE)
        # Inset courtyard and the long north residential band. A shallow
        # rear wing over the shops is lower than the apartments behind it.
        lower = [Vector(p) for p in ((391.607,-1823.043),(429.317,-1823.31),
                                     (429.317,-1810.254),(391.607,-1810.239))]
        upper = ring[:51]+[Vector(p) for p in ((385.923,-1796.883),(438.857,-1796.683),
                                               (438.97,-1812.523),(457.011,-1812.193))]
        for row,shape in enumerate((lower,upper)):
            self.wing(shape)
            height,levels = (100.782,2) if row==0 else (103.453,3)
            CampusHouse.lid(self,shape,height,levels)
            for j,w in enumerate(self.walls):
                if w.w<.043:
                    continue
                # Storey datum steps with the storefront below.
                bottom = 93.926 if row else podium-.104
                panel(self.body,w,0.,0.,w.w,bottom,height,INK)
                panel(self.skin,w,.081,0.,w.w,bottom,height,'lg_Bracken')
                if w.w>1.591:
                    n = max(1,round(w.w/3.489))
                    span = w.w/n
                    for k in range(levels):
                        h = bottom+(height-bottom)*k/levels
                        for i in range(n):
                            t = span*(i+.5)
                            self.aluminum_window(w,t,h+.424,span-.749,(height-bottom)/levels-.834,
                                                 3 if span>3.128 else 2,False)
                            if row and (j+i)%4==0 and span>2.781:
                                self.glass_balcony(w,t,h,span-.177,1.183)
                    w.box(self.trim,.281,w.w/2,height-.05,.772,w.w+.347,.227,DARK)
                if row and j in (0,6,14,18,22,30,39,44,48,53):
                    self.gable(w,.122,w.w*.5,w.w+.067,height,height+1.515,6.778,'lg_Cinder')
        # Long pitched strip over the smaller Berton storefronts.
        for edge in (-1823.803,-1809.662):
            slope(self.roof,[(391.131,edge,100.829),(429.679,edge,100.829),
                  (429.679,-1816.731,102.127),(391.131,-1816.731,102.127)],.164)
            self.trim.box((410.405,edge,100.767),(38.681,.154,.203),DARK)
        for x in (391.446,429.453):
            patch(self.roof,[(x,-1823.326,100.666),(x,-1816.731,102.105),
                             (x,-1810.241,100.666)],STONE)
        self.trim.box((410.402,-1816.731,102.148),(38.767,.237,.117),DARK)
        self.hip(363.782,457.182,-1796.715,-1776.44,103.492,106.188)
        self.hip(361.123,385.152,-1819.814,-1782.329,103.471,105.115)
        self.hip(438.346,457.833,-1812.994,-1781.171,103.493,106.022)
        CampusHouse.lift(self,450.381,-1789.162,104.843,107.739,6.182,6.995)

    def commercial(self):
        self.wing(self.rings[0])
        z = self.base
        top = 98.751
        CampusHouse.lid(self,self.ring,top,3)
        for j,w in enumerate(self.walls):
            gaps = []
            if j in (10,15):
                t = w.w/2
                if j==10:
                    self.walk('Commercial approach',(466.331,-1799.177),self.entry,2.247)
                    self.porte(w,t,z,4.916,1.798,3.487,True)
                else:
                    self.text(w,'RBC',.241,t,z+4.283,1.52,'gt_bank')
                gaps.append(self.portal(w,-.822,t,z,2.727,3.346,.011))
            self.shell(w,z+.316,top,gaps,'lg_Grain')
            if w.w<1.45:
                continue
            n = max(1,round(w.w/3.389))
            span = w.w/n
            for k in range(n):
                u = span*(k+.5)
                if all(abs(u-(a+b)*.5)>(b-a+span)/2 for a,b,_ in gaps):
                    self.store(w,u,z,span-.393,3.858)
                if all(abs(k*span-(a+b)*.5)>(b-a)/2+.284 for a,b,_ in gaps):
                    self.splitstone(w,.108,k*span,z,.551,4.674)
                for h in (z+5.241,z+9.17):
                    self.aluminum_window(w,u,h,span*.562,2.307,2,False)
            w.box(self.trim,.158,w.w/2,z+4.675,.353,w.w+.094,.228,PALE)
            for k in range(39):
                w.box(self.trim,.077,w.w/2,z+4.831+k*.193,.028,w.w,.017,'lg_Bracken')
            if j in (0,4,5,9,10,15):
                self.gable(w,.071,w.w/2,min(w.w,12.541),top,top+1.726,6.418,'lg_Grain')
        self.hip(466.366,492.35,-1818.928,-1793.259,top+.035,101.454)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '298 | Granite Terrace · Village shops and courtyard', MODULE)
    col['sources'] = 'UBC VBL10164 VBL10414 VSBL10131, rooftop profiles, UBC Properties Trust Granite Terrace.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('gt_leaf',(.102,.377,.031),.375,.217,'Granite | Store letters')
    gm.basic('gt_bank',(.027,.105,.311),.379,.141,'Granite | Bank letters')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='GRT1':
            house.terrace()
        else:
            house.commercial()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('GraniteTerrace',(440.193,-1833.784),(435.976,-1821.906,90.855),22.813),
            ('GraniteCommercial',(499.673,-1826.449),(491.226,-1817.775,91.214),22.471),
            ('GraniteCourt',(464.299,-1801.557),(461.944,-1790.94,90.318),22.144)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
