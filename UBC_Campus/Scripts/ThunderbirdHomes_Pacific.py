"""Yu and Pacific on the two sides of Birney Avenue."""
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

from ThunderbirdHomes_Mews import Place as Parent

MODULE = 'PacificHomeMall'
VIEWS = ['YuHouse','YuLane','PacificHome']
SITES = {'YU': ('VBL10167',(416.06397,-1969.22413)),
         'PACC': ('VBL10169',(454.762,-1999.79652))}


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

    def court_cap(self,high,levels):
        loops = [[Vector((*p,high-.063)) for p in ring] for ring in self.rings]
        self.roof.add([p for loop in loops for p in loop],tessellate_polygon(loops),ROOF)
        self.stats['roof_z_m'].append(high)
        self.stats['levels'].append(levels)

    def yu(self):
        high = 102.931
        lobby = self.base+5.023
        pitch = (high-lobby)/5.
        self.court_cap(high,6)
        CampusHouse.lift(self,405.294,-1954.216,high,105.741,5.627,10.822)
        for y,sign in ((-1949.84,-1),(-1963.27,1)):
            for x0,x1,n in ((374.622,401.388,5),(409.234,431.572,4)):
                bay = (x1-x0)/n
                for i in range(n):
                    a = x0+i*bay
                    self.roof.box((a+bay/2,y,high+.043),(bay-.042,4.423,.231),STONE)
                    self.rail.box((a+bay/2,y+sign*2.129,high+.637),(bay-.032,.026,1.018),'prom_guard')
                    self.trim.box((a+bay/2,y+sign*2.129,high+1.181),(bay,.077,.076),SILVER)
                    if i%2:
                        for k in range(12):
                            self.trim.box((a,y,high+.227+k*.128),(.074,4.313,.107),'la_Russet')
                    else:
                        self.roof.box((a,y,high+.383),(.574,4.011,.498),DARK)
                        for k in range(7):
                            self.trim.box((a,y-1.675+k*.551,high+.726),(.601,.559,self.rng.uniform(.4,.783)),'lg_Forest')
        for loop,ring in enumerate(self.rings):
            self.wing(ring)
            for j,w in enumerate(self.walls):
                t = w.w*.5
                z = self.ground(w.p(.071,t,0.).xy)+.044
                dark = not loop and j in (0,1,3,9)
                gaps = []
                if not loop and j in (0,8):
                    main = j==8
                    loc = self.entry if main else (431.73185,-1973.66632)
                    d,u = opening(w,loc)
                    gaps.append(self.portal(w,min(d,-.387),u,z,2.813 if main else 2.184,2.734,.011))
                    if main:
                        self.canopy(w,u,z+3.319,5.911,2.334)
                        w.box(self.entrywork,.175,u,z+3.014,.214,3.234,.451,DARK)
                        self.text(w,'5955',.303,u,z+3.021,.746,TRIM)
                        self.walk('Yu recessed entry',(416.064,-1977.719),(416.064,-1969.271),3.214)
                tile = 'lg_Cinder' if dark else ('la_Russet' if loop or j==8 else PALE)
                self.shell(w,z+.383,high,gaps,tile)
                if w.w<1.712:
                    continue
                n = max(1,round(w.w/3.643))
                span = w.w/n
                for i in range(n):
                    u = (i+.5)*span
                    pair = i%5 in (1,2) and i-i%5+2<n and not loop and j!=8
                    if not any(a<span*(i+1) and b>span*i for a,b,_ in gaps):
                        self.store(w,u,z,span-.045,lobby-z-.232)
                    if i or j!=8:
                        w.box(self.trim,.153,i*span,(high+lobby)/2,.097,.032,high-lobby,DARK if dark else STONE)
                    for k in range(5):
                        s = lobby+k*pitch
                        self.aluminum_window(w,u,s+(.147 if pair else .511),
                                             span*(.855 if pair else .565),pitch-(.621 if pair else 1.014),2,dark)
                        if pair and i%5==1:
                            self.glass_balcony(w,u+span/2,s+.051,span*1.944,1.464)
                            w.box(self.rail,.819,u+span/2,s+pitch*.45,1.381,.113,pitch*.85,WOOD)
                        if loop and k%2==0:
                            w.box(self.trim,.343,u,s+.053,.584,span,.136,DARK)
                # Small tile reveals and open joint lines stop at the shop lintel.
                for i in range(1,round(w.w/.517)):
                    w.box(self.trim,.082,i*.517,(high+lobby)*.5,.021,.009,high-lobby,INK if dark else STONE)
                w.box(self.trim,.131,t,lobby-.041,.297,w.w,.144,INK)

    def tunnel(self,lobby):
        # Opposite sides of the open soffit. The apartment lobby is on the east.
        x0,x1 = 451.571,455.721
        centre = (x0+x1)/2
        self.walk('Pacific sheltered passage',(centre,-1993.862),(centre,-2013.197),3.941)
        self.walk('Pacific side lobby',(centre,-1999.7965),self.entry)
        self.body.box((centre,-2003.101,lobby-.082),(x1-x0,13.102,.183),PALE)
        self.trim.box((centre,-2003.101,lobby-.201),(x1-x0-.325,12.821,.069),WOOD)
        for i in range(5):
            y = -1997.435-2.872*i
            z = self.ground((x0,y))
            self.body.box((x0+.046,y,(z+lobby)/2-.102),(.338,.514,lobby-z+.235),DARK)
            self.trim.box((centre,y,lobby-.247),(4.213,.314,.248),TRIM)
            self.entrywork.box((centre,y,lobby-.389),(.289,.288,.043),'la_lamp')
        w = Wall((x1,-1996.559),(x1,-2009.917))
        _,t = opening(w,self.entry)
        gap = self.portal(w,-.607,t,self.base,2.422,2.468,.014)
        self.shell(w,self.base+.283,lobby,[gap],DARK)
        self.aluminum_window(w,7.718,self.base+.195,6.52,2.355,6,True)
        w = Wall((x0,-2009.847),(x0,-1996.431))
        self.shell(w,self.base+.383,lobby,[],PALE)
        for i in range(4):
            t = 7.158+.736*i
            for u in (t-.253,t+.253):
                w.rod(self.rail,.649,u,self.base-.171,.649,u,self.base+.776,.034,SILVER)
            w.rod(self.rail,.649,t-.253,self.base+.776,.649,t+.253,self.base+.776,.034,SILVER)

    def pacific(self):
        self.wing(self.rings[0])
        high,lobby = 95.837,self.base+3.414
        pitch = (high-lobby)/3.
        CampusHouse.lid(self,self.ring,high,4)
        for x,y in [(437.633,-2029.112),(477.487,-2027.752)]:
            CampusHouse.lift(self,x,y,high,97.584,5.824,6.561)
        for x in (434.016,445.769,456.131,467.629,479.364):
            self.roof.box((x,-2004.243,high+.038),(5.12,4.986,.207),STONE)
            for y in (-2006.718,-2001.768):
                self.rail.box((x,y,high+.615),(5.091,.06,1.034),'prom_guard')
                self.trim.box((x,y,high+1.151),(5.14,.079,.077),DARK)
            for sign in (-1,1):
                self.rail.box((x+sign*2.513,-2004.243,high+.615),(.088,5.081,1.064),DARK)
        for j,w in enumerate(self.walls):
            t = w.w/2
            z = self.ground(w.p(.082,t,0.).xy)+.047
            gaps = []
            if j in (11,73):
                a,b = sorted((x-w.o.x)/w.rot[0][1] for x in (451.571,455.721))
                gaps.append((a,b,lobby))
            self.shell(w,z+.232,high,gaps,'tp_Buff' if w.w<1.222 else PALE)
            if w.w>4.381:
                for k in range(max(1,round(w.w/5.389))):
                    step = w.w/max(1,round(w.w/5.389))
                    u = step*(k+.5)
                    w.box(self.roof,-1.147,u,high+.327,2.113,step-.321,.817,'lg_Cinder')
                    slope(self.roof,[w.p(d,u+a,h) for d,a,h in
                         ((-.056,-step*.487,high+.773),(-.056,step*.487,high+.773),
                          (-2.238,step*.487,high+1.284),(-2.238,-step*.487,high+1.284))],.142,METAL)
            if w.w<1.753:
                continue
            n = max(1,round(w.w/3.673))
            span = w.w/n
            for i in range(n):
                u = span*(i+.5)
                balcony = (i+j)%3==1 and span>2.445 and j not in (11,73)
                if not gaps:
                    self.aluminum_window(w,u,z+.451,span*.736,1.955,3,True)
                for k in range(3):
                    s = lobby+k*pitch
                    self.aluminum_window(w,u,s+(.162 if balcony else .578),span*.739,
                                         pitch-(.664 if balcony else 1.274),3,True)
                    if balcony:
                        depth = 1.298
                        self.glass_balcony(w,u,s+.013,span*.884,depth)
                        for d in (.241,.463,.685,1.083):
                            w.box(self.rail,depth+.061,u,s+d,.085,span*.893,.038,DARK)
                        w.box(self.rail,depth+.042,u,s-.109,.119,span*.914,.228,DARK)
            if n>1 or w.w>4.828:
                # Flat-laid stone stacks between bays.
                for k in range(max(1,int((high-lobby)/.178))):
                    w.box(self.brick,.161,.165,lobby+.077+k*.178,.318,.484,.171,
                          self.rng.choice(('tp_Buff','tp_Straw','tp_Silt')))
            w.box(self.trim,.139,t,lobby-.119,.273,w.w,.281,DARK)
            for k in range(1,int((high-lobby)/.242)):
                w.box(self.trim,.083,t,lobby+k*.242,.021,w.w,.013,STONE)
            if j==11:
                w.box(self.entrywork,2.109,.422,z+.401,.243,1.302,.813,DARK)
                self.text(w,'PACIFIC',2.235,.422,z+.467,1.038,TRIM)
                self.text(w,'5928 BIRNEY',2.235,.422,z+.189,.917,TRIM)
        self.tunnel(lobby)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '328 | Birney Avenue · Yu and Pacific', MODULE)
    col['sources'] = 'VBL10167 VBL10169, HRDEM, UBC Properties Trust, MLS R2715468 R2795413.'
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
        if code=='YU':
            house.yu()
        else:
            house.pacific()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('YuHouse',(410.203,-1991.811),(416.012,-1969.344,90.482),23.812),
            ('YuLane',(348.057,-1952.143),(367.715,-1961.363,90.397),21.365),
            ('PacificHome',(454.238,-1984.371),(453.428,-1997.726,85.126),22.131)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
