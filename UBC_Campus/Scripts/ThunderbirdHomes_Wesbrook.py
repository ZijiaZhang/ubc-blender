"""Berton Avenue, the Wesbrook and SAGE towers and fourteen townhouses."""
from math import ceil, sin, cos, tau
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
from ThunderbirdHomes_Promontory import Home

MODULE = 'WesbrookHomeMall'
VIEWS = ['WesbrookTower','WesbrookRow','SageTower','SageLane']
SITES = {'WSB1': ('VBL10184',(578.60482,-1845.35857)),
         'WSB2': ('VBL10076',(606.1,-1910.84)),
         'SAG1': ('VBL10187',(645.25192,-1859.29872)),
         'SAG2': ('VBL10188',(664.81,-1909.29))}
STONE,PALE,WOOD = 'tp_Ash','gr_Pale','lg_Walnut'


class Place(Home):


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

    def shell(self,w,low,high,gaps,stone):
        left = 0.
        for a,b,head in sorted(gaps)+[(w.w,w.w,self.toe)]:
            for x,y,z in ((left,a,self.toe),(a,b,head)):
                panel(self.body,w,0.,x,y,z,high,INK)
                panel(self.skin,w,.069,x,y,z,high,stone)
                if z<low:
                    panel(self.brick,w,.082,x,y,z,low,'lg_Cinder')
            left = b
        w.box(self.trim,.074,w.w/2,high-.087,.337,w.w+.054,.197,SILVER)
        if w.w>2.11:
            w.box(self.rail,.122,.085,(low+high)/2,.094,.132,high-low,METAL)

    def porte(self, w, t, z, breadth, depth, height, glass):
        top = z+height
        w.box(self.roof,depth*.5,t,top,depth,breadth,.172,'prom_guard' if glass else PALE)
        w.box(self.trim,depth,t,top,.218,breadth+.093,.26,SILVER)
        count = ceil(breadth/1.167)
        for k in range(count+1):
            w.box(self.trim,depth*.5,t+breadth*(k/count-.5),top-.12,depth,.088,.233,PALE)
        for s in (-1,1):
            u = t+s*(breadth*.5-.283)
            w.box(self.body,depth-.348,u,z+height/2-.128,.279,.32,height+.19,PALE)
            w.box(self.entrywork,depth-.348,u,z+.29,.38,.41,.67,'lg_Cinder')
            w.box(self.entrywork,depth*.548,u-s*.641,top-.137,depth*.773,.117,.037,'la_lamp')

    def highrise(self,sage):
        z = self.base
        levels,high = (18,138.934) if sage else (17,137.338)
        CampusHouse.lid(self,self.ring,high,levels)
        lobby = z+4.627
        pitch = (high-lobby)/(levels-1)
        for j,w in enumerate(self.walls):
            gates = []
            entry = j==(5 if sage else 10)
            mid = w.w/2
            main = j in ((5,11) if sage else (0,15))
            if entry:
                d,t = opening(w,self.entry)
                if not sage:
                    t = mid
                gates.append(self.portal(w,min(-.561,d),t,z,4.351 if sage else w.w-.133,3.537,.004))
                self.porte(w,t,z,12.477 if sage else 6.294,4.372 if sage else 3.283,3.712,True)
                self.walk('Berton entrance',(644.82,-1848.6) if sage else (578.53,-1835.82),
                          w.p(-.396,t,0.).xy,3.447 if sage else 2.686)
            self.shell(w,z+.194,high,gates,STONE if main and not sage else METAL)
            if w.w<1.232:
                continue
            n = max(1,round(w.w/4.286))
            for i in range(n):
                u = w.w*(i+.5)/n
                if not any(a-w.w/n*.5<u<b+w.w/n*.5 for a,b,_ in gates):
                    self.aluminum_window(w,u,z+.187,w.w/n-.283,3.591,4,True)
            if sage and j==11:
                self.porte(w,mid,z,15.774,3.314,3.476,False)
                # Shallow reflecting pool in front of the amenity glazing.
                water = self.ground(w.p(5.143,mid,0.).xy)+.131
                w.box(self.paths,5.143,mid,water-.188,2.637,12.237,.332,'lg_Bracken')
                w.box(self.entrywork,5.143,mid,water,2.573,12.127,.035,'ws_water')
                for s in (-1,1):
                    w.box(self.body,5.143+s*1.376,mid,water-.047,.198,12.676,.291,'lg_Cinder')
                    w.box(self.body,5.143,mid+6.184*s,water-.047,2.857,.237,.291,'lg_Cinder')
            if sage and main:
                for i in range(8):
                    u = i*w.w/7
                    w.box(self.trim,.218,u,(high+lobby)*.5,.373,.323,high-lobby+1.036,WOOD)
                    w.box(self.trim,.621,u,high+1.052,.34,.335,2.437,PALE)
                w.box(self.trim,.618,mid,high+2.201,.376,w.w+.492,.313,PALE)
            for k in range(1,levels):
                h = lobby+(k-1)*pitch
                if not sage and main and k<levels-2:
                    # Five punched lights across the broad limestone wall.
                    for i in range(5):
                        u = w.w*(i+.605)/5.866
                        self.aluminum_window(w,u,h+.687,2.238,1.922,2,False)
                        w.box(self.trim,.128,u,h+.611,.211,2.414,.117,'tp_Marl')
                    for i in range(4):
                        w.box(self.brick,.075,mid,h+.029+i*pitch/4,.031,w.w,.021,'lg_Bracken')
                    continue
                bays = 7 if sage and main else max(1,round(w.w/4.22))
                span = w.w/bays
                for i in range(bays):
                    u = span*(i+.5)
                    self.aluminum_window(w,u,h+.176,span-(.808 if sage and main else .193),
                                         pitch-.389,max(1,round(span/1.419)),True)
                    if sage and main:
                        w.box(self.skin,.118,u-span/2+.31,h+pitch/2,.087,.518,pitch-.047,WOOD)
                        if (i+k)%2==0 or i in (0,6) and k%3==0:
                            self.glass_balcony(w,u,h,span-.147,2.387 if i%2 else 2.151)
                            w.box(self.trim,1.125,u,h-.287,2.146,.231,.27,PALE)
                    elif sage and j in (2,8) and i in (0,bays-1) and (k+i)%2:
                        self.glass_balcony(w,u,h,span-.125,2.047)
                    elif not sage and j in (2,4,13,17,19,25) and k<levels-1:
                        self.glass_balcony(w,u,h,span-.115,1.742)
                w.box(self.trim,.119,mid,h-.041,.188,w.w+.046,.263,DARK)
        if sage:
            self.roof.box((644.722,-1869.582,high+.041),(32.314,16.192,.103),'la_Hearth')
            CampusHouse.lift(self,644.722,-1869.582,high,142.119,19.128,7.733)
            self.roof.box((644.722,-1869.582,142.199),(19.526,8.168,.161),'la_Russet')
            for sign in (-1,1):
                self.trim.box((644.722,-1869.582+sign*3.902,140.477),
                              (19.156,.108,3.047),'la_Hearth')
            for i in range(7):
                self.trim.box((628.714+i*5.335,-1869.818,high+.172),
                              (.178,22.54,.274),PALE)
        else:
            self.roof.box((584.423,-1858.713,high+.271),(18.307,25.746,.58),PALE)
            self.roof.box((584.423,-1858.713,high+.861),(15.219,20.627,.623),PALE)
            points = [(584.423+5.154*cos(i*tau/48),-1858.713+7.241*sin(i*tau/48))
                      for i in range(48)]
            patch(self.roof,[(*p,142.598) for p in points],PALE)
            for p,q in zip(points,points[1:]+points[:1]):
                wall = Wall(p,q)
                panel(self.roof,wall,0.,0.,wall.w,high+1.124,142.598,PALE)
                wall.box(self.trim,.037,0.,140.528,.086,.082,4.168,SILVER)

    def townhomes(self,sage):
        z = self.base
        high = 91.124 if sage else 91.888
        CampusHouse.lid(self,self.ring,high,2 if sage else 3)
        entrances = (0,4,36,40,44,48,52) if sage else (0,27,33,39,45,51,57)
        bays = (2,34,38,42,46,50,54) if sage else (25,31,37,43,49,55,61)
        for j,w in enumerate(self.walls):
            t = w.w/2
            z = self.ground(w.p(.097,t,0.).xy)+.086
            gates = []
            if j in entrances:
                gates.append(self.portal(w,-1.108,t,z,1.821,2.614,.013))
                self.walk('Village Lane gate',w.p(5.317,t,0.).xy,w.p(-.809,t,0.).xy,1.754)
                w.box(self.body,.507,t+1.046,z+.482,1.584,.454,1.143,STONE)
                w.box(self.entrywork,.507,t+1.046,z+1.098,1.566,.419,.189,'lg_Forest')
                w.box(self.roof,.579,t,z+3.217,1.383,w.w+.186,.224,PALE)
            self.shell(w,z+.284,high,gates,PALE if sage else STONE)
            if w.w<1.517:
                continue
            if j in bays:
                self.aluminum_window(w,t,z+.619,w.w-.562,1.783,3,False)
                self.aluminum_window(w,t,z+3.032,w.w-.139,high-z-3.246,4,True)
                w.box(self.trim,.141,t,z+5.342,.199,w.w,.099,SILVER)
                if sage:
                    self.glass_balcony(w,t,z+2.96,w.w-.037,.719)
            elif j not in entrances:
                n = max(1,round(w.w/3.249))
                for level in range(2):
                    for i in range(n):
                        u = w.w*(i+.5)/n
                        self.aluminum_window(w,u,z+.734+level*3.047,w.w/n-.849,2.173,3,True)
            if j in entrances or j in bays:
                w.box(self.roof,.589,t,high+.113,1.718,w.w+.267,.245,PALE)
                w.box(self.trim,.588,t,high-.032,1.676,w.w+.253,.057,'la_oak')
            if j in entrances:
                w.box(self.body,.627,t+w.w/2-.077,(high+z)/2,1.496,.232,high-z+.423,PALE)
        for i in range(7):
            x = (623.238 if sage else 563.477)+6.764*i
            y = -1904.612 if sage else -1906.435
            self.roof.box((x,y,high+.336),(2.635,3.728,.719),METAL)
            self.trim.box((x,y,high+.725),(2.768,3.819,.119),SILVER)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '239 | Berton Avenue · The Wesbrook and SAGE', MODULE)
    col['sources'] = 'UBC VBL10184 VBL10076 VBL10187 VBL10188, HRDEM, ASPAC, Henriquez Partners, DP08007.'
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
        house.wing(house.rings[0])
        if code.endswith('1'):
            house.highrise(code=='SAG1')
        else:
            house.townhomes(code=='SAG2')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('WesbrookTower',(563.419,-1824.171),(579.946,-1843.728,102.769),18.477),
            ('WesbrookRow',(598.918,-1918.262),(605.271,-1911.713,86.577),21.862),
            ('SageTower',(644.89,-1835.494),(644.297,-1859.018,99.677),18.887),
            ('SageLane',(654.398,-1917.037),(662.496,-1910.533,86.105),21.926)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
