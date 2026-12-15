"""Totem Park south entrance. Applied metalwork and apron-facing trim only."""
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

MODULE = 'PavilionDoorMall'
VIEWS = ['PavilionArrival','PavilionSidelight']
SITES = {'TPR7': ('VBL10105',(-403.20573,-1101.24336))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def pair(self,w,t,z):
        # TPR7 v025 dimensions, including the 21 mm difference between
        # the nominal threshold line and the recessed door assembly.
        recess = -.361
        side_stile = recess+.281
        pull = recess+.417
        for s in (-1,1):
            # Preserve the existing outer pane and lower silver kick plates.
            v = t+s*.922
            w.box(self.trim,side_stile+.084,v,z+1.224,.026,.101,2.169,DARK)
            w.box(self.trim,side_stile+.103,v+s*.055,z+1.219,.019,.014,2.161,INK)
            outer = t+s*1.286
            w.box(self.trim,.144,outer,z+1.164,.028,.131,2.168,DARK)
            w.box(self.trim,.153,outer-s*.076,z+1.165,.017,.018,2.167,INK)
            w.box(self.trim,.149,outer,z+.184,.035,.159,.238,METAL)
            # Dark narrow closing stiles on either side of the centre gasket.
            w.box(self.entrywork,.011,t+s*.029,z+1.304,.038,.049,1.997,DARK)
            w.box(self.entrywork,.011,t+s*.442,z+2.264,.051,.772,.087,DARK)
            w.box(self.trim,-.031,t+s*.519,z+1.453,.058,.712,.057,DARK)
            w.box(self.trim,-.024,t+s*1.079,z+1.453,.045,.167,.051,DARK)
            # Bridge the two existing tubular pulls back to their bearing plates.
            u = t+s*.107
            for height in (.696,1.414):
                w.box(self.trim,-.062,u,z+height,.077,.093,.113,DARK)
                w.rod(self.rail,-.019,u,z+height,pull-.012,u,z+height,.016,SILVER,10)
                w.rod(self.rail,-.029,u,z+height,-.011,u,z+height,.037,METAL,12)
            for height in (.494,1.211,2.063):
                w.box(self.trim,.034,v-s*.042,z+height,.023,.079,.086,METAL)
                w.rod(self.rail,.048,v-s*.046,z+height-.046,.048,v-s*.046,z+height+.047,.014,DARK,8)
        w.box(self.trim,.009,t,z+1.305,.049,.014,1.992,INK)
        w.box(self.trim,.013,t,z+2.374,.027,2.454,.125,DARK)
        w.box(self.trim,.038,t,z+2.421,.037,2.486,.019,METAL)
        # Applied dark metal cap above the arch, leaving both reveal lights exposed.
        w.box(self.trim,.177,t,z+2.728,.049,2.694,.158,DARK)
        w.box(self.trim,.191,t,z+2.828,.086,2.783,.041,METAL)

    def eaves(self):
        # Folded bottom return of the charcoal fascia. Depth offsets step
        # down where the masonry stops and the existing canopy continues.
        for j in (6,7):
            w = self.walls[j]
            front = .204
            start = w.w-20.589 if j==6 else 0.
            n = max(1,round((w.w-start)/2.092))
            span = (w.w-start)/n
            for k in range(n):
                u = start+(k+.5)*span
                w.box(self.trim,front,u,82.411,.023,span-.014,.214,DARK)
                w.box(self.trim,front-.028,u,82.292,.104,span-.014,.034,SILVER)
                w.box(self.trim,front-.046,u,82.267,.035,span-.014,.027,INK)
                if k:
                    w.box(self.trim,front-.008,u-span/2,82.417,.008,.029,.203,INK)
            # The charcoal standing seams continue across the pale lower lip.
            ribs = max(1,round((w.w-start)/.431))
            for i in range(1,ribs):
                w.box(self.trim,front+.024,start+i*(w.w-start)/ribs,82.409,
                      .032,.018,.214,METAL)
        # Dark base shoe and collars at the existing screen beneath the tip.
        tip = self.walls[7]
        for i in range(16):
            u = 1.518+.208*i
            tip.box(self.trim,.014,u,78.764,.168,.082,.117,DARK)
            tip.box(self.trim,.014,u,82.266,.169,.082,.108,DARK)

    def service(self,lip,z):
        # Red-orange closure photographed beside the dark glazed pair.
        # Follow the end of the eastern return, keeping the downpipe at
        # its corner and the open portion of the canopy free.
        wall = Wall(self.ring[6],lip)
        bays = max(1,round(wall.w/1.47))
        spacing = wall.w/bays
        u = wall.w-spacing
        bottom = min(z,self.ground(wall.p(.273,u,0.).xy)+.107)
        head = z+2.516
        top = 82.256
        wall.box(self.skin,.274,u,(bottom+top)/2,.032,2*spacing-.053,top-bottom,INK)
        for side in (-1,1):
            v = u+side*spacing*.497
            wall.box(self.skin,.308,v,(bottom+head)/2,.028,spacing-.073,head-bottom,'tp_closure')
            wall.box(self.trim,.326,v,bottom+.081,.025,spacing-.086,.107,'tp_closure')
            wall.box(self.trim,.333,v,z+1.311,.032,spacing-.084,.047,DARK)
            w0 = u+side*(spacing-.056)
            wall.box(self.trim,.306,w0,(top+bottom)/2,.061,.061,top-bottom,METAL)
            for h in (.448,1.207,2.149):
                wall.box(self.trim,.345,w0,z+h,.057,.082,.17,SILVER)
                wall.rod(self.rail,.377,w0,z+h-.083,.377,w0,z+h+.083,.014,DARK,8)
            wall.rod(self.rail,.36,u+side*.104,z+.917,.36,u+side*.104,z+1.137,.016,SILVER)
            for h in (.931,1.123):
                wall.rod(self.rail,.318,u+side*.104,z+h,.363,u+side*.104,z+h,.014,METAL)
        wall.box(self.trim,.319,u,head+.019,.057,spacing*2-.038,.073,INK)
        # Folded charcoal cap with narrow standing ribs and a silver drip.
        if top>head+.131:
            a = head+.063
            n = max(1,round(2*spacing/.429))
            wall.box(self.trim,.306,u,(top+a)/2,.026,2*spacing-.071,top-a,DARK)
            for i in range(n+1):
                wall.box(self.trim,.331,u+spacing*(2*i/n-1),(top+a)/2,
                         .032,.023,top-a,METAL)
            wall.box(self.trim,.329,u,a,.093,2*spacing+.021,.024,SILVER)

    def enter(self):
        self.wing(self.rings[0])
        lip = Vector((-394.808,-1084.329))
        front = Wall(lip,self.ring[8])
        t = 1.778
        p = front.p(-.34,t,0.).xy
        z = self.ground(p)+.039
        self.stats['retained_threshold'] = [round(v,4) for v in (*p,z)]
        self.pair(front,t,z)
        self.eaves()
        self.service(lip,z)
        # Fill the narrow solid spandrel under the angled portion of the
        # existing roof. The lintel and original glazing stay below it.
        a,b = z+2.862,82.159
        if b>a+.122:
            front.box(self.trim,.193,t,(a+b)/2,.035,3.421,b-a,DARK)
            for i in range(9):
                front.box(self.trim,.229,t+(i-4)*.421,(a+b)/2,.042,.024,b-a,METAL)
            front.box(self.trim,.221,t,a,.094,3.439,.037,SILVER)
            front.box(self.trim,.216,t,b-.027,.086,3.447,.058,INK)
        return (*p,z+1.363)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '587 | Totem Park · south pavilion entry', MODULE)
    col['sources'] = 'TPR7 VBL10105, 788, DP15032, August 2024 8GvxI2i7tAG0abOy0jiA6A, Chris Miller 2017.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('tp_closure',(.456,.074,.021),.415,.18,'Pavilion | Oxide door enamel')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        target = house.enter()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('PavilionArrival',(-378.292,-1080.582),target,38.602),
            ('PavilionSidelight',(-393.151,-1080.476),target,23.473)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
