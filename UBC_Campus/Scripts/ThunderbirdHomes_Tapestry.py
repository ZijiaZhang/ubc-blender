"""The paired Tapestry wings and high pedestrian link at Village Lane."""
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

MODULE = 'TapestryMall'
VIEWS = ['TapestryNorth','TapestrySouth','TapestryCourt']
SITES = {'TAP1': ('VBL10137',(517.96918,-1884.51535)),
         'TAP2': ('VBL10182',(517.5781,-1947.45251))}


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

    def bridge(self):
        # DYS photographs and the x=529 HRDEM profile place the single
        # enclosed storey at the top of the 16 m clear lane opening.
        x,y = 528.762,-1925.364
        roof,base = 104.631,100.922
        self.body.box((x,y,base-.246),(4.913,17.893,.579),METAL)
        self.roof.box((x,y,roof),(5.716,18.236,.226),PALE)
        self.trim.box((x,y,base-1.038),(1.094,17.891,1.331),'lg_Cinder')
        self.stats['bridge_m'] = [x,y,base,roof]
        for s in (-1,1):
            side = Wall((x+2.298*s,y-8.883*s),(x+2.298*s,y+8.883*s))
            panel(self.body,side,0.,0.,side.w,base,roof,STONE)
            self.aluminum_window(side,side.w/2,base+.631,side.w-.314,2.579,18,True)
            for i in range(10):
                side.box(self.trim,.23,.177+i*(side.w-.354)/9,base+1.921,.202,.107,2.786,PALE)
            side.box(self.trim,.117,side.w*.5,base+.195,.237,side.w,.809,PALE)

    def water(self):
        # Last run of the Tapestry court before the Pathways stream. No
        # posts or planters on the adjoining pedestrian paths.
        h = self.ground((551.367,-1923.564))+.219
        for i in range(4):
            x = 548.406+i*2.651
            level = h+.093*(3-i)
            self.body.box((x,-1923.692,level-.297),(2.643,2.384,.517),'lg_Bracken')
            self.entrywork.box((x,-1923.692,level),(2.628,2.268,.032),'ws_water')
            for s in (-1,1):
                self.trim.box((x,-1923.692+s*1.179,level+.063),(2.645,.179,.162),STONE)
            if i<3:
                self.trim.box((x+1.269,-1923.692,level-.039),(.175,2.194,.107),'lg_Cinder')
                self.entrywork.box((x+1.335,-1923.692,level-.064),(.049,1.897,.149),'ws_water')
        for i in range(3):
            y = -1924.409+.741*i
            self.body.box((547.174,y,h+.458),(.264,.47,.506),DARK)
            self.trim.box((547.277,y,h+.748),(.531,.477,.117),SILVER)
            self.entrywork.box((547.547,y,h+.546),(.026,.351,.429),'ws_water')

    def tapestry(self,north):
        self.wing(self.rings[0])
        high = 105.124 if north else 104.608
        grade = self.base
        lobby = grade+4.444
        interval = (high-lobby)/6.
        CampusHouse.lid(self,self.ring,high,7)
        if north:
            self.bridge()
            self.water()
            for x,y in ((530.4,-1853.2),(529.1,-1898.568)):
                CampusHouse.lift(self,x,y,high,109.095,9.331,12.842)
        else:
            CampusHouse.lift(self,533.667,-1957.904,high,107.951,10.146,8.863)
        for j,w in enumerate(self.walls):
            if w.w<.061:
                continue
            z = self.ground(w.p(0,w.w/2,0.).xy)+.067
            gaps = []
            main = j==(8 if north else 13)
            if main:
                d,t = opening(w,self.entry)
                t = max(2.319,min(w.w-2.319,t))
                gaps.append(self.portal(w,min(d,-.652),t,z,3.149,3.316,.021))
                self.walk('Tapestry entrance',(514.142,-1884.562) if north else
                          (512.264,-1948.073),w.p(-.436,t,0.).xy,2.512)
                self.canopy(w,t,z+3.689,6.783,2.162)
                self.text(w,'TAPESTRY',.25,t,z+3.233,1.648,'la_paint')
            retail = j in ((6,10) if north else (11,13))
            if retail and not main:
                gaps.append(self.portal(w,-.61,w.w/2,z,2.391,3.306,.009))
            self.shell(w,z+.472,high,gaps,STONE)
            if w.w<1.372:
                continue
            n = max(1,round(w.w/4.166))
            span = w.w/n
            if retail:
                self.canopy(w,w.w*.5,lobby-.144,w.w,1.907)
            for i in range(n):
                t = (i+.5)*span
                if all(abs(t-(a+b)/2)>(span+b-a)/2 for a,b,_ in gaps):
                    self.store(w,t,z,span-.492,lobby-z-.14)
                if not any(a-.612<i*span<b+.612 for a,b,_ in gaps):
                    self.pier(w,i*span,z,lobby-z,False)
                    if retail:
                        for k in (-1,0,1):
                            w.box(self.trim,.579,i*span+k*.181,(lobby+z)/2,.184,.146,lobby-z-.196,WOOD)
                for k in range(6):
                    h = lobby+k*interval
                    on_bridge = ((north and j==11) or (not north and j in (8,10))) and (
                        522.661<w.p(0.,t,0.).x<534.576 and k>=4)
                    balcony = (i+j)%3 in (0,1) and not on_bridge
                    width = span-(.767 if balcony else 1.133)
                    self.aluminum_window(w,t,h+.209 if balcony else h+.691,width,
                                          interval-(.51 if balcony else 1.013),2,True)
                    if balcony:
                        self.glass_balcony(w,t,h,span-.136,1.264)
                    else:
                        w.box(self.trim,.131,t,h+.588,.222,width+.186,.112,PALE)
                    if (i+j)%3==0:
                        w.box(self.trim,.137,t-span/2,h+interval/2,.162,.216,interval,PALE)
                if w.w>3.74:
                    w.box(self.rail,-.331,t,high+.589,.031,span-.026,1.058,'prom_guard')
                    w.box(self.rail,-.331,t,high+1.128,.061,span,.059,DARK)
                    if i%2==0:
                        w.box(self.trim,-1.072,t,high+.275,.867,span-.116,.544,'lg_Cinder')
                        w.box(self.trim,-1.072,t,high+.637,.777,span-.293,.247,'lg_Forest')
            w.box(self.roof,.271,w.w/2,high+.107,1.182,w.w+.445,.146,PALE)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '321 | Village Lane · Tapestry', MODULE)
    col['sources'] = 'VBL10137 VBL10182, HRDEM cap profiles, UBC Properties and DYS Architecture.'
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
        house.tapestry(code=='TAP1')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('TapestryNorth',(508.764,-1889.457),(518.073,-1884.45,88.595),21.631),
            ('TapestrySouth',(506.921,-1951.886),(519.233,-1948.018,87.276),22.621),
            ('TapestryCourt',(555.642,-1920.975),(529.01,-1925.25,97.581),21.047)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
