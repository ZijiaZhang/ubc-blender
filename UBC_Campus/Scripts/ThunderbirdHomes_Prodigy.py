"""Prodigy residences, reflecting pools and municipal stream."""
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

MODULE = 'ProdigyMall'
VIEWS = ['ProdigyGray','ProdigyRoss','ProdigyCourt']
SITES = {'PRD1': ('VBL10349',(323.67161,-2150.49413)),
         'PRD2': ('VBL10336',(250.46172,-2135.12067))}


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

    def timber_bay(self,w,u,s,span,pitch,last):
        depth = 1.597
        width = span*.932
        self.glass_balcony(w,u,s+.019,width,depth)
        w.box(self.trim,depth+.039,u,s-.111,.131,width+.139,.218,DARK)
        w.box(self.trim,depth*.5,u,s-.235,depth-.091,width-.094,.079,WOOD)
        for side in (-1,1):
            v = u+side*(width/2-.196)
            w.box(self.rail,depth+.073,v,s+.579,.082,.071,1.137,DARK)
            for k in (-1,1):
                w.box(self.trim,depth-.244,v+k*.087,s+pitch/2,.174,.132,pitch,'la_oak')
        for h in (.122,.289,1.097):
            w.box(self.rail,depth+.077,u,s+h,.072,width+.082,.056,DARK)
        if last:
            w.box(self.roof,.661,u,s+pitch-.192,3.036,width+.673,.204,WOOD)
            w.box(self.trim,2.126,u,s+pitch-.066,.108,width+.69,.272,DARK)

    def dwelling(self,gray):
        self.wing(self.rings[0])
        high = 98.681 if gray else 99.121
        CampusHouse.lid(self,self.ring,high,6)
        for j,w in enumerate(self.walls):
            t = w.w/2
            z = self.ground(w.p(.212,t,0.).xy)+.053
            pitch = (high-z)/6
            front = j==(45 if gray else 23)
            gaps = []
            if front:
                d,u = opening(w,self.entry)
                width = 2.847 if gray else min(1.749,w.w-.131)
                u = min(w.w-width*.5-.051,max(width*.5+.051,u))
                gaps.append(self.portal(w,min(d,-.973),u,z,width,2.572,.009))
                self.walk('Gray Avenue' if gray else 'Ross Drive',
                          (326.5565,-2156.13) if gray else (244.77335,-2139.53528),self.entry,
                          2.798 if gray else 1.746)
                breadth = 4.726 if gray else 4.281
                w.box(self.roof,.928,u,z+2.921,2.644,breadth,.279,'la_oak')
                w.box(self.trim,2.223,u,z+3.041,.188,breadth+.189,.352,DARK)
                for side in (-1,1):
                    v = u+side*(breadth/2-.243)
                    w.box(self.trim,.537,v,z+1.392,.293,.212,2.958,'la_oak')
                    w.box(self.trim,1.028,v,z+2.701,2.493,.214,.235,'la_oak')
                self.text(w,'6033' if gray else '3462',2.326,u,z+3.052,.729,TRIM)
            mat = ('tp_Silt','lg_Cinder','tp_Buff','tp_Ash')[j%4]
            self.shell(w,z+.324,high,gaps,mat)
            if w.w<1.864:
                continue
            count = max(1,round(w.w/3.624))
            span = w.w/count
            for i in range(count):
                u = (i+.5)*span
                balcony = span>2.594 and (j+i)%3==0 and not front
                for k in range(6):
                    s = z+k*pitch
                    if k==0 and front:
                        continue
                    self.aluminum_window(w,u,s+(.183 if balcony else .578),
                                         span*(.826 if balcony else .71),
                                         pitch-(.694 if balcony else 1.143),3,(i+j)%2==0)
                    if k and balcony:
                        self.timber_bay(w,u,s,span,pitch,k==5)
                    elif k==0 and balcony:
                        w.box(self.trim,.243,u,s+pitch-.132,.531,span,.256,STONE)
                        w.box(self.body,.187,u-span*.44,s+1.412,.552,.511,3.632,STONE)
                if (j+i)%4==1 and span>2.757:
                    # Narrow shaft and louvred chimney cap above the fascia.
                    v = i*span+.224
                    w.box(self.trim,.242,v,(high+z)/2+.377,.691,.489,high-z+.784,'tp_Silt')
                    for k in range(4):
                        w.box(self.trim,.242,v,high+.823+k*.094,.826,.581,.068,DARK)
            if j%2:
                for k in range(1,int((high-z)/.287)):
                    w.box(self.trim,.08,t,z+k*.287,.024,w.w,.013,STONE)
            w.box(self.roof,.573,t,high-.198,1.529,w.w+.116,.218,WOOD)
            w.box(self.trim,1.268,t,high-.048,.163,w.w+.196,.241,DARK)
            if w.w>4.911:
                rows = max(1,round(w.w/6.761))
                for i in range(rows):
                    v = w.w*(i+.5)/rows
                    h = 1.466+((i+j)%3)*.336
                    width = w.w/rows-.352
                    w.box(self.roof,-3.681,v,high+h/2-.086,4.415,width,h,'lg_Cinder')
                    w.box(self.trim,-3.681,v,high+h,4.747,width+.328,.186,METAL)
                    w.box(self.trim,-1.422,v,high+.549,.142,width*.825,.842,INK)
                    for k in range(4):
                        w.box(self.trim,-1.333,v,high+.219+k*.194,.071,width*.846,.071,SILVER)

    def court(self):
        axis = Wall((283.783,-2138.353),(303.863,-2125.641))
        split = 10.117
        span = 10.623
        for a,b in ((.0,split-.987),(split+.987,axis.w)):
            h = max(self.ground(axis.p(d,t,0.).xy) for d in (-5.31,-2.65,0,2.65,5.31)
                    for t in (a,(a+b)/2,b))+.081
            axis.box(self.roof,0.,(a+b)/2,h-.033,span,b-a,.073,'ws_water')
            for d in (-span/2,span/2):
                axis.box(self.body,d,(a+b)/2,h-.574,.286,b-a+.173,1.432,STONE)
                axis.box(self.trim,d,(a+b)/2,h+.173,.332,b-a+.178,.099,PALE)
                axis.box(self.entrywork,d*.957,(a+b)/2,h+.129,.046,b-a,.053,'la_lamp')
            for t in (a,b):
                axis.box(self.body,0.,t,h-.529,span,.199,1.317,STONE)
                axis.box(self.trim,0.,t,h+.158,span,.244,.098,PALE)
            if a==0.:
                for i in range(17):
                    axis.box(self.body,0.,-.299-i*.208,h-.024,span,.194,.212,WOOD)
                for d in (-2.897,-.965,.965,2.897):
                    for k in range(23):
                        t = -.542-k*.116
                        chair = h+.495+.269*sin(k*.282)+.718*(max(0,k-15)/7)**2
                        axis.box(self.trim,d,t,chair,1.079,.101,.076,'la_oak')
                        if k%8==3:
                            axis.box(self.trim,d,t,(chair+h)/2,.791,.096,chair-h,DARK)
        self.walk('Reflecting court',axis.p(-8.121,split,0.).xy,axis.p(8.121,split,0.).xy,1.763)
        # Surveyed VWF10083 is a separate narrow rill on the outside of Gray.
        banks = [((357.885,-2138.254),(356.339,-2138.849),(351.493,-2122.005),(349.755,-2122.714)),
                 ((350.951,-2120.628),(349.566,-2121.222),(342.697,-2100.490),(341.19,-2101.071))]
        for bank in banks:
            p,q,r,s = map(Vector,bank)
            n = ceil((r-p).length/.615)
            last = None
            for i in range(n+1):
                a,b = p.lerp(r,i/n),q.lerp(s,i/n)
                z = max(self.ground(a.lerp(b,k/4)) for k in range(5))+.061
                front = [Vector((*a,z)),Vector((*b,z))]
                if last:
                    slope(self.roof,last+front[::-1],.046,'ws_water')
                    for c,d in zip(last,front):
                        w = Wall(c.xy,d.xy)
                        w.box(self.body,0,w.w/2,(c.z+d.z)/2-.256,.249,w.w+.041,.764,STONE)
                last = front
        self.walk('Prodigy stream crossing',(347.223,-2122.935),(353.812,-2120.297),1.194)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '335 | Gray Avenue · Prodigy and Ross Drive', MODULE)
    col['sources'] = 'VBL10349 VBL10336 VWF10083, HRDEM, Adera and Vincent Helton.'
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
        house.dwelling(code=='PRD1')
        if code=='PRD1':
            house.court()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('ProdigyGray',(333.007,-2165.211),(323.701,-2150.528,84.467),21.481),
            ('ProdigyRoss',(232.524,-2147.578),(248.216,-2136.397,85.309),22.087),
            ('ProdigyCourt',(294.534,-2127.133),(316.152,-2122.582,85.478),22.014)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
