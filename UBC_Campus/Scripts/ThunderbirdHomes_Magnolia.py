"""Pine House, Magnolia House and the staff courtyard at Wesbrook."""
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

from ThunderbirdHomes_Mundell import Place as Parent

MODULE = 'MagnoliaMall'
VIEWS = ['PineHouse','MagnoliaHouse','MagnoliaLane']
SITES = {'PINE': ('VBL10321',(396.48311,-2245.66957)),
         'MAGN': ('VBL10191',(472.59867,-2226.8091))}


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

    def hip_range(self,a,b,width,eave,rise):
        axis = Wall(a,b)
        half = width/2
        inset = min(half*.792,axis.w*.349)
        p,q,r,s = [axis.p(d,t,eave) for d,t in ((half,0),(half,axis.w),(-half,axis.w),(-half,0))]
        x,y = axis.p(0,inset,eave+rise),axis.p(0,axis.w-inset,eave+rise)
        for poly in ([p,q,y,x],[q,r,y],[r,s,x,y],[s,p,x]):
            slope(self.roof,poly,.162,'lg_Shake')
        axis.rod(self.trim,0,inset,eave+rise,0,axis.w-inset,eave+rise,.113,DARK,8)
        for d in (-half,half):
            axis.box(self.trim,d,axis.w/2,eave-.086,.193,axis.w+.079,.254,DARK)
        for t in (0.,axis.w):
            axis.box(self.trim,0.,t,eave-.1,width,.168,.254,DARK)

    def grove(self,modern,gate,sidewalk,address,roof):
        self.wing(self.rings[0])
        levels = 6 if modern else 4
        CampusHouse.lid(self,self.ring,roof,levels)
        for j,w in enumerate(self.walls):
            t = w.w/2
            z = self.ground(w.p(.184,t,0.).xy)+.049
            pitch = (roof-z)/levels
            if pitch<1.5:
                pitch = 2.573
            door = j==gate
            gaps = []
            if door:
                d,u = opening(w,self.entry)
                u = min(w.w-1.527,max(1.527,u))
                gap = self.portal(w,min(-.694,d),u,z,2.675,2.566,.014)
                gaps.append(gap)
                self.walk('Street approach '+address,sidewalk,w.p(.073,u,0.).xy,2.56)
                self.porte(w,u,z,3.824,1.798,2.961,modern)
                w.box(self.entrywork,.129,u,z+2.739,.254,1.782,.331,DARK)
                self.text(w,address,.266,u,z+2.747,.863,TRIM)
            veneer = j in ({0,7,10,13,19,23,24} if modern else {5,17,20,23,27,31,34,45,47})
            self.shell(w,z+.294,roof,gaps,'tp_Silt' if not modern else STONE)
            hbase = z+pitch*(2 if modern else 3)
            if not door:
                panel(self.skin,w,.086,0,w.w,z,hbase,'tp_Buff' if modern else ('la_Clay' if veneer else 'tp_Silt'))
            panel(self.skin,w,.087,0,w.w,roof-pitch,roof,PALE)
            if w.w<1.374:
                continue
            n = max(1,round(w.w/3.913))
            span = w.w/n
            for i in range(n):
                u = (i+.5)*span
                deck = span>2.222 and ((i+j)%4==1 or n==1 and j%2==0)
                if modern and deck:
                    panel(self.skin,w,.091,i*span,(i+1)*span,z+pitch,hbase+pitch*3,DARK)
                for k in range(levels):
                    if k==0 and any(a<(i+1)*span and b>i*span for a,b,_ in gaps):
                        continue
                    h = z+k*pitch
                    width = span*(.812 if deck or i==0 else .695)
                    self.aluminum_window(w,u,h+(.223 if deck else .523),width,
                                         pitch-(.837 if deck else 1.197),3 if width>2.17 else 2,modern)
                    if k and deck:
                        self.balcony(w,u,h+.037,span-.181,1.289,modern)
                        if not modern:
                            for level in range(3):
                                w.box(self.rail,1.371,u,h+.301+.19*level,.063,span-.158,.041,DARK)
                    if modern and not deck and k in (2,3):
                        w.box(self.skin,.104,u,h+.188,.041,width,.539,'lg_Cinder')
                if modern and not door and (i+j)%2==0:
                    g = self.ground(w.p(1.536,u,0.).xy)
                    w.box(self.body,1.528,u,g+.223,.202,span-.337,.679,STONE)
                    w.box(self.rail,1.528,u,g+1.049,.041,span-.425,.965,'mh_milk')
                    w.box(self.rail,1.528,u,g+1.559,.081,span-.307,.067,DARK)
                    for sign in (-1,1):
                        w.box(self.rail,1.528,u+sign*(span-.379)/2,g+1.073,.076,.074,1.02,DARK)
                if not modern and not veneer:
                    for k in range(1,round((hbase-z)/.282)):
                        w.box(self.trim,.101,u,z+k*.282,.016,span,.016,STONE)
            if modern:
                for h in (hbase,roof-pitch):
                    w.box(self.trim,.192,t,h,.383,w.w,.132,PALE)
                w.box(self.roof,.532,t,roof-.193,1.473,w.w+.154,.198,WOOD)
                w.box(self.trim,1.197,t,roof-.049,.154,w.w+.148,.189,DARK)
                if j%3 and w.w>6.64:
                    w.box(self.roof,-2.96,t,roof+.334,5.971,w.w*.771,.842,STONE)
                    w.box(self.trim,-2.97,t,roof+.796,6.321,w.w*.813,.182,DARK)
            else:
                w.box(self.trim,.158,t,roof-pitch,.374,w.w+.086,.224,DARK)

    def pool(self):
        # VWF10005 in the gap between Magnolia and Dahlia.
        pts = [(450.0383,-2204.4472),(449.6619,-2207.1838),(453.4681,-2207.7072),(453.8444,-2204.9706)]
        h = max(self.ground(p) for p in pts)+.161
        slope(self.roof,[(*p,h) for p in pts],.057,'ws_water')
        for p,q in zip(pts,pts[1:]+pts[:1]):
            w = Wall(p,q)
            w.box(self.body,.102,w.w/2,h-.303,.262,w.w+.211,.843,STONE)
            w.box(self.trim,.098,w.w/2,h+.149,.336,w.w+.349,.077,PALE)
        self.terrace(435.132,-2216.534,self.ground((435.132,-2216.534))+3.221,9.642,5.711,True)
        self.walk('Shared court',(435.132,-2203.446),(435.132,-2213.151),2.432)

    def magnolia(self):
        self.grove(False,48,(478.39018,-2227.47964),'3565',88.416)
        self.hip_range((466.287,-2211.561),(459.624,-2265.211),24.162,88.556,2.417)
        self.hip_range((437.873,-2249.918),(461.259,-2252.885),21.589,88.526,2.086)
        self.pool()


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '378 | Magnolia House and Pine House', MODULE)
    col['sources'] = 'VBL10321 VBL10191 VWF10005, UBC Properties Trust, Ventana Construction.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.materials['mh_milk'] = bpy.data.materials['Mundell | Opal screen']
    gm.materials['mh_teal'] = bpy.data.materials['Mundell | Patio fabric']
    gm.meters['mh_milk'] = gm.meters['mh_teal'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='PINE':
            house.grove(True,14,(395.55376,-2250.28638),'3588',house.base+19.942)
        else:
            house.magnolia()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('PineHouse',(383.992,-2263.783),(398.185,-2245.672,83.734),22.097),
            ('MagnoliaHouse',(492.271,-2223.622),(474.346,-2226.739,81.227),22.523),
            ('MagnoliaLane',(440.382,-2196.133),(455.744,-2214.984,80.154),24.859)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
