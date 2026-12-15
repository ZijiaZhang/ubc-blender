"""Exeter Hall at Lot 26. Permit design intent. Exterior only."""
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

from ThunderbirdHomes_Mews import Place as Parent

MODULE = 'ExeterMall'
VIEWS = ['ExeterTower','ExeterLane','ExeterCourt']
SITES = {'EXH1': ('VBL10451',(326.73265,-2180.1885)),
         'EXH2': ('VBL10452',(359.52084,-2166.54944))}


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

    def highrise(self):
        self.wing(self.rings[0])
        lid = self.base+49.5
        lobby = self.base+5.614
        pitch = (lid-lobby)/15.
        CampusHouse.lid(self,self.ring,lid,16)
        # The white slab wall is broken only where the guard line continues
        # across the recessed corner and along the west window ribbon.
        for j,w in enumerate(self.walls):
            t = w.w*.5
            z = self.ground(w.p(.121,t,0.).xy)+.053
            gaps = []
            if j==3:
                d,u = opening(w,self.entry)
                gaps.append(self.portal(w,min(-.471,d),u,self.base,2.883,3.222,.01))
                self.walk('Gray Avenue lobby',(324.33248,-2174.06571),self.entry,2.682)
                self.canopy(w,u,self.base+3.497,3.511,1.263)
                w.box(self.body,1.997,u+4.124,z+.538,.414,4.286,1.238,STONE)
                self.text(w,'EXETER HALL',2.224,u+4.124,z+.788,3.411,TRIM)
                self.text(w,'6036 Gray Avenue',2.224,u+4.124,z+.367,2.077,TRIM)
                w.box(self.trim,1.997,u+4.124,z+1.177,.469,4.356,.102,PALE)
                for a,b in ((.057,gaps[0][0]-.09),(gaps[0][1]+.09,w.w-.057)):
                    if b-a>.671:
                        self.store(w,(a+b)/2,z,b-a,lobby-z)
            stone = j in (0,1,3,4,8,10,12,13,17,21,25)
            self.shell(w,z+.224,lid,gaps,PALE if stone else DARK)
            if w.w<1.139:
                continue
            n = max(1,round(w.w/3.177))
            span = w.w/n
            if j!=3:
                self.store(w,t,z,w.w-.089,lobby-z-.118)
            w.box(self.trim,.317,t,lobby-.157,.854,w.w+.042,.517,DARK)
            for i in range(n):
                u = span*(i+.5)
                deck = (j==7 and i%4!=0) or (j in (0,3,4,13,17,25) and i==n-1) or j in (8,10,12)
                if deck:
                    panel(self.skin,w,.086,u-span*.5,u+span*.5,lobby,lid,DARK)
                for k in range(15):
                    s = lobby+k*pitch
                    height = pitch-.483 if deck else pitch-.961
                    self.aluminum_window(w,u,s+(.132 if deck else .519),span*(.873 if deck else .641),
                                         height,3 if span>2.173 else 2,deck)
                    if deck and span>1.976:
                        self.glass_balcony(w,u,s+.013,span-.036,1.597)
                        for h in (-.231,.116,1.123):
                            w.box(self.rail,1.657,u,s+h,.092,span,.056,DARK)
                        if j in (0,13,17) and k%2==0:
                            w.box(self.rail,1.632,u,s+.536,.059,span-.117,.976,PALE)
                    else:
                        w.box(self.trim,.092,u,s,.044,span,.018,'lg_Cinder')
                w.box(self.trim,.109,i*span,lobby+(lid-lobby)/2,.061,.047,lid-lobby,DARK)
            w.box(self.trim,.256,t,lid,.631,w.w+.147,.266,PALE)
            w.box(self.trim,-.134,t,lid+.246,.211,w.w+.076,.222,DARK)
        # A recessed cap with a perimeter service screen.
        CampusHouse.lift(self,336.076,-2204.431,lid,lid+2.412,9.543,17.629)

    def homes(self):
        for j,ring in enumerate(self.rings):
            self.wing(ring)
            z0 = sum(self.ground(p) for p in ring)/len(ring)
            high = z0+9.5
            CampusHouse.lid(self,ring,high,3)
            doors = {1:4} if not j else {0:2,2:2}
            for k,w in enumerate(self.walls):
                t = w.w/2
                z = self.ground(w.p(.121,t,0.).xy)+.061
                pitch = (high-z)/3
                n = doors.get(k,max(1,round(w.w/3.892)))
                span = w.w/n
                gaps = []
                if k in doors:
                    for i in range(n):
                        u = (i+.226)*span
                        if not j and not i:
                            _,v = opening(w,self.entry)
                            u = min(span-.904,max(.904,v))
                        home = self.ground(w.p(.133,u,0.).xy)+.053
                        gaps.append(self.portal(w,-.822,u,home,1.592,2.387,.013))
                        self.walk('Townhouse '+str(j+1),w.p(2.823,u,0.).xy,w.p(.128,u,0.).xy,1.493)
                        w.box(self.roof,.712,u,home+2.724,1.898,2.373,.198,PALE)
                        w.box(self.trim,.899,u-.932,home+1.274,.246,.234,2.899,DARK)
                self.shell(w,z+.294,high,gaps,'lg_Cinder')
                if w.w<1.295:
                    continue
                panel(self.skin,w,.082,0.,w.w,z+pitch*2,high,PALE)
                for i in range(n):
                    u = (i+.5)*span
                    if k in doors:
                        v = (i+.737)*span
                        self.aluminum_window(w,v,z+.327,span*.357,pitch-.759,3,False)
                        self.aluminum_window(w,u,z+pitch+.382,span*.71,pitch-.894,4,True)
                        self.aluminum_window(w,u,z+2*pitch+.418,span*.584,pitch-1.087,3,False)
                        for d in (-.425,.425):
                            w.box(self.trim,.416,u+d*span,z+pitch,.987,.322,pitch*2.111,DARK)
                        w.box(self.trim,.548,u,z+2*pitch,1.183,span-.161,.242,DARK)
                        w.box(self.trim,.791,u,z+2*pitch+.159,.821,span-.205,.143,PALE)
                    else:
                        for m in range(2):
                            self.aluminum_window(w,u,z+m*pitch+.453,span*.691,pitch-.937,2,True)
                    w.box(self.trim,.101,u-span*.451,high-pitch/2,.041,.026,pitch,STONE)
                w.box(self.roof,.247,t,high-.061,.843,w.w+.126,.231,TRIM)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '356 | Lot 26 · Exeter Hall design', MODULE)
    col['sources'] = 'UBC DP23020 and DP23020-1, GBL Architects, VBL10451 VBL10452. Permit design, completion unconfirmed.'
    col['construction_status'] = 'Permit exterior. No as-built confirmation.'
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
        house.stats['status'] = 'Permit exterior, construction completion unconfirmed'
        if code=='EXH1':
            house.highrise()
        else:
            house.homes()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('ExeterTower',(305.866,-2155.938),(332.241,-2180.824,98.571),20.283),
            ('ExeterLane',(384.421,-2182.416),(364.565,-2182.602,81.677),24.557),
            ('ExeterCourt',(348.188,-2161.158),(334.755,-2174.273,86.314),21.254)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
