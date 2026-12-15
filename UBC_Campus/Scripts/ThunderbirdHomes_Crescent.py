"""Spirit, Larkspur House and seven Crescent West housing wings."""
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

MODULE = 'WestCrescentMall'
VIEWS = ['SpiritLane','CrescentWest','LarkspurWalk']
SITES = {'SPRT': ('VBL10238',(517.35676,-2096.85162)),
         'CRSW': ('VBL10219',(562.80018,-2128.05040)),
         'LARK': ('VBL10018',(517.92616,-2025.38136))}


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

    def iron(self,w,t,z,span,projection):
        self.stats['balconies'] += 1
        w.box(self.trim,projection*.5,t,z-.094,projection,span,.193,'lg_Bracken')
        for h in (.092,.817,1.061):
            w.box(self.rail,projection,t,z+h,.054,span,.052,DARK)
        n = max(3,round(span/.127))
        for i in range(n+1):
            w.box(self.rail,projection,t+span*(i/n-.5),z+.564,.024,.026,1.023,DARK)
        for side in (-1,1):
            u = t+side*span*.5
            for h in (.092,.817,1.06):
                w.box(self.rail,projection*.5,u,z+h,projection,.046,.055,DARK)
            for i in range(8):
                w.box(self.rail,projection*(i+.5)/8,u,z+.566,.026,.024,1.023,DARK)

    def lane(self):
        spirit = self.code=='SPRT'
        z = self.base
        high = 92.295 if spirit else 92.412
        pitch = (high-z)*.25
        self.wing(self.rings[0])
        CampusHouse.lid(self,self.ring,high,4)
        if spirit:
            CampusHouse.lift(self,524.823,-2113.25,high,94.623,7.417,5.169)
            for index in (0,5,9,17,24,28,32,36,41,45,51,60,62,69,85,96):
                edge = self.walls[index]
                t = edge.w*.5
                breadth = min(edge.w-.22,4.792)
                edge.box(self.roof,-2.511,t,high+.853,4.942,breadth,1.778,'la_Pine')
                edge.box(self.trim,-2.394,t,high+1.835,5.824,breadth+.584,.219,DARK)
                edge.box(self.glazing,.026,t,high+.884,.077,breadth-.539,1.177,'la_glass2')
                for k in range(3):
                    edge.box(self.trim,.079,t+(k-1)*(breadth-.54)/2,high+.884,.081,.081,1.247,TRIM)
        else:
            CampusHouse.lift(self,525.091,-2025.371,high,93.524,6.302,5.65)
        for j,w in enumerate(self.walls):
            t = w.w/2
            lobby = j==(30 if spirit else 26)
            gaps = []
            if lobby:
                d,u = opening(w,self.entry)
                gaps.append(self.portal(w,min(-.657,d),t,z,w.w-.757,2.635,.034))
                self.walk('Wesbrook Mall',(509.297,-2095.51) if spirit else (512.688,-2024.815),
                          w.p(-.514,t,0.).xy,2.27)
                for s in (-1,1):
                    self.stone_pier(w,.515,t+s*(t-.111),.426,2.811)
                w.box(self.roof,.657,t,z+2.979,1.827,w.w+.376,.209,DARK)
                w.box(self.trim,.657,t,z+2.838,1.782,w.w+.312,.086,WOOD)
                w.box(self.body,1.867,t-2.814,z+.372,.62,1.729,.985,'tp_Silt')
                w.box(self.entrywork,2.216,t-2.814,z+.553,.115,1.471,.407,METAL)
            self.shell(w,z+.396,high,gaps,'la_Pine' if spirit else 'lg_Bracken')
            if w.w<1.73:
                continue
            n = max(1,round(w.w/3.17))
            span = w.w/n
            for i in range(n):
                u = span*(i+.5)
                for k in range(4):
                    if lobby and k==0:
                        continue
                    h = z+k*pitch
                    balcony = k>0 and w.w>2.364 and (i+j)%3==1
                    width = span-.547
                    self.window(w,-.018,u,h+(.211 if balcony else .653),width,
                                pitch-(.813 if balcony else 1.089),2,.768)
                    if balcony:
                        self.iron(w,u,h,span-.149,1.126)
                    stone = (not spirit and k<2) or (spirit and k<3 and (i+j)%2==0)
                    if stone:
                        for side in (-1,1):
                            x = u+side*(span/2-.108)
                            for course in range(17):
                                w.box(self.brick,.131,x,h+(course+.5)*pitch/17,
                                      .125,.204,pitch/17-.009,
                                      self.rng.choice(('tp_Straw','tp_Buff','tp_Ash')) if spirit else STONE)
                    else:
                        w.box(self.trim,.094,u-span*.5,h+pitch*.5,.127,.093,pitch,DARK)
                    w.box(self.trim,.195,u,h-.027,.245,span,.177,DARK)
            if w.w>3.841:
                w.box(self.roof,.524,t,high+.052,1.296,w.w+.397,.213,DARK)
                w.box(self.trim,.534,t,high-.09,1.213,w.w+.331,.079,'la_oak')

    def crescent(self):
        for index,ring in enumerate(self.rings):
            self.wing(ring)
            z = sorted(self.ground(p) for p in ring)[len(ring)//2]+.102
            top = z+9.327
            CampusHouse.lid(self,ring,top,3)
            for j,w in enumerate(self.walls):
                t = w.w*.5
                gaps = []
                # Narrow setbacks between larger brick bays face the street.
                door = 1.641<w.w<2.138 and j>2 and (j%2 or index%2==0)
                if door:
                    base = self.ground(w.p(0.,t,0.).xy)+.077
                    gaps.append(self.portal(w,-.446,t,base,1.421,2.253,.009,True))
                    w.box(self.roof,.86,t,base+2.534,1.975,w.w+.344,.211,STONE)
                    w.box(self.trim,1.798,t,base+2.503,.175,w.w+.454,.147,TRIM)
                    for sign in (-1,1):
                        w.box(self.body,1.058,t+sign*(t+.127),base+.281,2.114,.174,.819,'la_Flashed')
                    self.walk('Crescent threshold',w.p(2.331,t,0.).xy,w.p(-.286,t,0.).xy,1.411)
                self.shell(w,z+.416,top,gaps,'la_Flashed')
                if w.w<2.086:
                    continue
                n = max(1,round(w.w/3.682))
                span = w.w/n
                for i in range(n):
                    u = (i+.5)*span
                    for k in range(3):
                        h = z+3.093*k
                        if k==2:
                            w.box(self.skin,.082,u,h+1.569,.025,span,3.184,TRIM)
                        self.aluminum_window(w,u,h+.594,span-.843,1.873,3,False)
                        for side in (-1,1):
                            w.box(self.trim,.201,u+side*(span-.724)/2,h+1.52,
                                  .142,.127,2.151,STONE)
                        w.box(self.trim,.197,u,h+.487,.238,span-.527,.161,TRIM)
                    if span>3.078 and (j+i)%2==1:
                        self.gable(w,.355,u,span,top,top+1.233,4.288,'lg_Grain')
                        self.window(w,.394,u,top-.011,.799,.477,2,0.)
                    for row in range(66):
                        h = z+.093*row
                        panel(self.brick,w,.088,u-span*.5,u+span*.5,h,h+.009,'la_Mortar')
        self.walk('Gray Avenue',(554.433,-2131.321),self.entry,1.57)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '291 | Wesbrook Mall · Spirit, Larkspur and Crescent West', MODULE)
    col['sources'] = 'UBC VBL10238 VBL10219 VBL10018, HRDEM, Village Gate Homes, UBC Properties Trust.'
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
        if code=='CRSW':
            house.crescent()
        else:
            house.lane()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('SpiritLane',(503.629,-2095.61),(514.173,-2095.514,82.079),21.924),
            ('CrescentWest',(560.591,-2136.581),(563.115,-2127.304,81.363),21.256),
            ('LarkspurWalk',(506.761,-2024.655),(517.011,-2025.507,84.231),21.895)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
