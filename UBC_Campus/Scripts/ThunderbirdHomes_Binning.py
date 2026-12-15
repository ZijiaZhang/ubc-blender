"""Binning Tower and Ivy on the Park, Wesbrook Place lots 6 and 8."""
from math import ceil, cos, sin, tau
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

MODULE = 'BinningMall'
VIEWS = ['BinningTower','BinningRow','IvyTower','IvyCourt']
SITES = {'BINH': ('VBL10210',(816.86913,-1932.26544)),
         'BINT': ('VBL10299',(810.83,-1971.98)),
         'IVYH': ('VBL10265',(780.25773,-2027.08193)),
         'IVYM': ('VBL10457',(746.959,-1966.261)),
         'IVYT': ('VBL10264',(729.78,-2002.73))}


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

    def highrise(self,ivy):
        self.wing(self.rings[0])
        if ivy:
            # DP-350/351 spot elevations, feet converted at exactly 0.3048.
            z = self.base
            floors = [(271.25+9.5*k)*.3048 for k in range(20)]+[462.25*.3048]
            high = 474.5*.3048
            CampusHouse.lift(self,789.738,-2014.052,high,494.5*.3048,10.492,19.248)
            for x,y in ((779.5,-2002.),(788.5,-1999.5),(796.2,-2004.2),
                        (799.8,-2022.6),(795.1,-2034.4),(785.8,-2034.4)):
                self.roof.box((x,y,high+.831),(1.725,1.989,1.771),'la_paint')
                self.trim.box((x,y,high+1.727),(1.821,2.05,.147),PALE)
            self.body.box((775.273,-2029.02,z+.685),(.513,3.714,1.511),'la_Hearth')
        else:
            z = self.base
            high = 149.243
            floors = [z+4.272+k*(high-z-4.272)/21 for k in range(21)]
            CampusHouse.lift(self,804.349,-1932.024,high,153.648,11.95,10.662)
        CampusHouse.lid(self,self.ring,high,22)
        for j,w in enumerate(self.walls):
            t = w.w*.5
            gaps = []
            if j==(16 if ivy else 27):
                d,u = opening(w,self.entry)
                u = min(w.w-1.442,max(1.442,u))
                gaps.append(self.portal(w,min(-.77,d),u,z,2.692,2.883,.006))
                self.porte(w,u,z,5.694 if ivy else 7.308,3.152,3.141,True)
                self.walk('Main approach',(772.86,-2030.12) if ivy else (830.29,-1933.96),
                          w.p(-.624,u,0.).xy,2.791)
                w.box(self.entrywork,2.417,u-2.127,z+.493,.371,1.311,1.13,'lg_Cinder')
            self.shell(w,z+.302,high,gaps,DARK if ivy else PALE)
            if w.w<1.62:
                continue
            count = max(1,round(w.w/(4.577 if ivy else 3.87)))
            span = w.w/count
            for i in range(count):
                u = (i+.5)*span
                if all(abs(u-(a+b)/2)>(b-a)/2+span*.5 for a,b,_ in gaps):
                    self.aluminum_window(w,u,z+.26,span-.31,max(2.41,floors[0]-z-.527),3,True)
                if not ivy:
                    w.box(self.trim,.176,u-span*.5,(high+floors[0])/2,.287,.222,high-floors[0],PALE)
                for level,(h,end) in enumerate(zip(floors,floors[1:]+[high])):
                    balcony = (j in (1,3,4,6,7,9,11,13,22,24,27) and i%2==0) if ivy else (
                        j in (1,3,4,8,12,13,15,16,20,23,25) and i in (0,count-1))
                    self.aluminum_window(w,u,h+.187,span-.266,end-h-(.481 if balcony or ivy else .719),
                                         max(1,round(span/1.256)),ivy or balcony)
                    if balcony:
                        self.glass_balcony(w,u,h,span-.139,1.596 if ivy else 1.733)
                    w.box(self.trim,.147,u,h-.057,.267,span,.237 if ivy else .164,
                          'la_paint' if ivy else STONE)
                    if not ivy:
                        w.box(self.skin,.084,u,h+.092,.062,span,.144,'la_Sage')
                if ivy:
                    w.box(self.trim,.592,u,high,.998,span,.239,'la_paint')
                    for k in range(6):
                        if i%2:
                            w.box(self.trim,1.462,u+(k-2.5)*span/6,high+.054,
                                  1.656,.121,.152,PALE)
            if not ivy and w.w>10.:
                w.box(self.roof,.497,t,high,.922,w.w+.186,.298,PALE)
        if not ivy:
            # The white truss turns around the west half of the rooftop.
            def point(k,h):
                angle = tau*(.25+k/32)
                return (804.147+11.436*cos(angle),-1932.195+12.446*sin(angle),high+h)
            for k in range(16):
                for h in (.323,3.929):
                    self.trim.stem(point(k,h),point(k+1,h),.145,.145,'la_paint',8)
                if k%2==0:
                    self.trim.stem(point(k,.323),point(k+2,3.929),.124,.124,PALE,8)
                    self.trim.stem(point(k,3.929),point(k+2,.323),.118,.118,PALE,8)
            self.roof.box((804.192,-1932.11,high+2.657),(2.377,17.592,5.423),'la_paint')

    def rows(self):
        ivy = self.code=='IVYT'
        midrise = self.code=='IVYM'
        for index,ring in enumerate(self.rings):
            self.wing(ring)
            z = sorted(self.ground(p) for p in ring)[len(ring)//2]+.144
            levels = 5 if midrise else 2 if ivy else 3
            high = 95.814 if midrise else (284+1/12)*.3048 if ivy else z+8.994
            CampusHouse.lid(self,ring,high,levels)
            for j,w in enumerate(self.walls):
                if w.w<.032:
                    continue
                if midrise and j in (1,3,7,9):
                    w.box(self.trim,-.626,w.w/2,high+.193,1.176,w.w-2.23,.407,'lg_Cinder')
                    w.box(self.trim,-.626,w.w/2,high+.474,.994,w.w-2.436,.233,'lg_Forest')
                if ivy:
                    doors = ((3+index) if j==1 else 0)
                elif midrise:
                    doors = 1 if j==5 else 0
                else:
                    doors = int(j in ((5,9,15,21) if index==0 else (0,2,52,56,60,64,68)))
                t = w.w*.5
                gaps = []
                for i in range(doors):
                    u = (i+.5)*w.w/doors
                    grade = self.ground(w.p(.116,u,0.).xy)+.062
                    gaps.append(self.portal(w,-.676,u,grade,min(1.973,w.w-.175),2.519,.019,not midrise))
                    w.box(self.roof,.672,u,grade+2.745,1.514,2.28,.178,DARK)
                    self.walk('Residential forecourt',w.p(2.632,u,0.).xy,w.p(-.57,u,0.).xy,1.484)
                    if ivy:
                        w.box(self.roof,-6.148,u,high+1.185,3.671,2.411,2.415,DARK)
                        w.box(self.trim,-6.148,u,high+2.429,3.854,2.597,.133,PALE)
                        w.box(self.rail,-.185,u,high+.496,.046,w.w/doors,1.081,'prom_guard')
                        w.box(self.trim,-.185,u,high+1.04,.094,w.w/doors,.09,DARK)
                self.shell(w,z+.433,high,gaps,'la_Flashed' if ivy or midrise else STONE)
                if w.w<1.612:
                    continue
                n = max(1,round(w.w/3.396))
                span = w.w/n
                if ivy or midrise:
                    for row in range(int((high-z)/.082)):
                        h = z+.082*row
                        if not gaps or h>z+3.061:
                            panel(self.brick,w,.078,0.,w.w,h,h+.007,'la_Soot')
                for k in range(levels):
                    h = z+(high-z)*k/levels
                    for i in range(n):
                        u = (i+.5)*span
                        if not k and any(abs(u-(a+b)/2)<(b-a+span)*.5 for a,b,_ in gaps):
                            continue
                        self.aluminum_window(w,u,h+.424,span-.624,min(2.521,(high-z)/levels-.621),3,False)
                        if k and (i+j)%3==1:
                            self.glass_balcony(w,u,h,span-.421,1.107)
                        if not ivy and not midrise and j%3==1:
                            for side in (-1,1):
                                w.box(self.trim,.176,u+side*(span-.53)/2,h+1.453,.415,.173,2.378,WOOD)
                            w.box(self.trim,.166,u,h+2.642,.398,span-.381,.178,WOOD)
        if midrise:
            self.pool()

    def pool(self):
        # UBC VWF10043. Plan edge follows the seven changes in bearing.
        outline = [(727.871,-1931.845),(731.912,-1922.417),(724.16,-1919.054),
                   (720.331,-1928.135),(720.373,-1928.835),(724.228,-1930.504),
                   (724.94,-1930.495)]
        z = max(self.ground(p) for p in outline)+.068
        patch(self.entrywork,[(*p,z) for p in outline],'ws_water')
        for a,b in zip(outline,outline[1:]+outline[:1]):
            w = Wall(a,b)
            w.box(self.body,.041,w.w/2,z-.311,.296,w.w+.131,.792,'lg_Cinder')
            w.box(self.trim,.041,w.w/2,z+.081,.426,w.w+.213,.103,PALE)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '256 | Binning Road · Binning Tower and Ivy on the Park', MODULE)
    col['sources'] = 'VBL10210 VBL10299 VBL10265 VBL10457 VBL10264, VWF10043, DP14010 & DP18001, HRDEM.'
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
        if code in ('BINH','IVYH'):
            house.highrise(code=='IVYH')
        else:
            house.rows()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('BinningTower',(834.613,-1938.981),(818.579,-1931.157,91.222),20.147),
            ('BinningRow',(801.768,-1980.871),(804.775,-1975.294,85.734),20.537),
            ('IvyTower',(767.442,-2035.615),(780.264,-2027.262,86.912),21.463),
            ('IvyCourt',(736.482,-1982.883),(742.359,-1974.033,85.051),22.471)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
