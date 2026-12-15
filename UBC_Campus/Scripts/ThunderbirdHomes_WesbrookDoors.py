"""Berton Avenue. Porte-cocheres, Village Lane gardens and SAGE pool edge."""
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

from ThunderbirdHomes_Birney import Place as Parent

MODULE = 'WesbrookDoorsMall'
VIEWS = ['SageArrival','WesbrookPorte','SageCourtDusk']
SITES = {'WSB1': ('VBL10184',(578.60482,-1845.35857)),
         'WSB2': ('VBL10076',(606.1,-1910.84)),
         'SAG1': ('VBL10187',(645.25192,-1859.29872)),
         'SAG2': ('VBL10188',(664.81,-1909.29))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def wash(self,w,d,t,z,span):
        w.box(self.trim,d,t,z,.023,span+.047,.154,INK)
        w.box(self.entrywork,d+.014,t,z,.013,span,.087,'la_lamp')
        w.box(self.trim,d+.036,t,z+.071,.076,span+.048,.031,METAL)

    def pool(self):
        w = self.walls[11]
        t = w.w/2
        water = self.ground(w.p(5.143,t,0.).xy)+.131
        # Refer to the pool margin at the back of the two piers.
        for s in (-1,1):
            side = t+s*7.659
            self.border(w.p(3.489,side,0.).xy,w.p(6.632,side,0.).xy,2.471,.779,True)
            for j in range(4):
                p = w.p(3.961+j*.712,side+s*.39,0.)
                p.z = self.ground(p.xy)+.743
                self.spray(p,.454,96)
            w.box(self.body,6.617,side,water-.019,.179,2.664,.553,STONE)
            w.box(self.trim,6.617,side,water+.269,.208,2.693,.044,PALE)
            self.wash(w,6.714,side,water+.061,.237)
            # The two lights on each return point across the surface.
            for d in (4.201,6.023):
                w.box(self.entrywork,d,t+s*6.049,water+.036,.264,.042,.057,'la_lamp')
        for j in range(15):
            u = t+(j-7)*.831
            w.box(self.trim,6.515,u,water+.115,.229,.824,.048,PALE)
        self.walk('SAGE pool coping path',w.p(7.728,t-9.348,0.).xy,
                  w.p(7.728,t+9.348,0.).xy,1.759)
        # Deep upper lintel and shielded linear lights in the existing coffer grid.
        w.box(self.trim,3.316,t,self.base+3.793,.25,15.887,.399,STONE)
        for i in range(7):
            w.box(self.entrywork,2.819,t+(i-3)*2.251,self.base+3.368,.058,.787,.031,'la_lamp')

    def portico(self,sage):
        w = self.walls[5 if sage else 10]
        t = opening(w,self.entry)[1] if sage else w.w*.5
        depth = 4.372 if sage else 3.283
        width = 12.477 if sage else 6.294
        span = 3.277 if sage else 2.167
        self.grating(w,.643,t,span)
        for s in (-1,1):
            u = t+s*(width*.5-.283)
            if not sage:
                # Satin round sleeves over the corner posts, with collar and base rings.
                for a,b,r,mat in ((.631,3.517,.219,SILVER),(.603,.729,.246,METAL),
                                  (3.379,3.518,.253,PALE)):
                    w.rod(self.trim,depth-.348,u,self.base+a,depth-.348,u,self.base+b,r,mat,20)
            d = depth-.137
            w.box(self.entrywork,d,u,self.base+1.463,.079,.162,.363,DARK)
            self.wash(w,d+.046,u,self.base+1.527,.099)
            # Each side of the lobby retains its own path to the sidewalk.
            run = depth+2.014
            end = run+2.922
            inside = t+s*(2.404 if sage else 2.169)
            self.border(w.p(run,inside,0.).xy,w.p(end,inside,0.).xy,.782,.664,True)
            for i in range(4):
                p = w.p(run+(i+.5)*.727,inside,0.)
                p.z = self.ground(p.xy)+.493
                self.spray(p,.279,47)
            if not sage:
                # Vary the coursing, especially at the return of the wall.
                for i in range(4):
                    for j in range(5):
                        k = run+.313+j*.569+.054*sin(i*2.+j)
                        q = inside-s*.465
                        z = self.ground(w.p(k,q,0.).xy)
                        w.box(self.trim,k,q,z+.052+i*.097,.544,.081,.089,
                              self.rng.choice(('lg_Cinder','tp_Marl',STONE,WOOD)))
            else:
                for i in range(3):
                    self.hoop(w,1.052+i*.914,t+s*7.371)
        for j in range(3 if sage else 2):
            u = t+(j-(1 if sage else .5))*1.114
            w.box(self.entrywork,depth-.204,u,self.base+3.536,.075,.642,.036,'la_lamp')
        if sage:
            self.pool()

    def lane(self,sage):
        entries = (0,4,36,40,44,48,52) if sage else (0,27,33,39,45,51,57)
        for j in entries:
            w = self.walls[j]
            t = w.w*.5
            g = self.ground(w.p(.097,t,0.).xy)+.086
            self.grating(w,1.552,t,1.493)
            # Thin warm tongue-and-groove soffits under the existing white blades.
            for k in range(11):
                w.box(self.trim,.592,t+w.w*((k+.5)/11-.5),g+3.086,
                      1.374,w.w/11-.009,.067,'la_oak')
            self.wash(w,1.312,t+1.046,g+.653,.281)
            self.hedge(w.p(1.899,t-2.958,0.).xy,w.p(1.899,t-1.422,0.).xy,.73,.244)
            if sage:
                self.border(w.p(3.117,t-3.078,0.).xy,w.p(3.117,t-1.372,0.).xy,.591,.342)
        if sage:
            # End rack seen from the cross-path.
            for k in range(5):
                self.hoop(self.walls[33],1.498,9.449+k*.811)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.6 | Berton Avenue · doors and pool', MODULE)
    col['sources'] = 'VBL10184 VBL10076 VBL10187 VBL10188, ASPAC, Henriquez Partners, August 2024 street.'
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
            house.portico(code=='SAG1')
        else:
            house.lane(code=='SAG2')
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('SageArrival',(652.408,-1847.217),(643.823,-1859.178,86.681),21.942),
            ('WesbrookPorte',(571.388,-1835.916),(577.748,-1844.719,87.965),22.737),
            ('SageCourtDusk',(652.164,-1891.285),(642.362,-1883.227,86.849),23.088)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
