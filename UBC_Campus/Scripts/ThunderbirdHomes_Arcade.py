"""Village Lane. Bridge soffit, west shopfronts, benches and cafe returns."""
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

MODULE = 'LaneArcadeMall'
VIEWS = ['TapestryBridge','TapestryStore','MbaCafe']
SITES = {'TAP1': ('VBL10137',(517.96918,-1884.51535)),
         'TAP2': ('VBL10182',(517.5781,-1947.45251)),
         'MBAH': ('VBL10403',(491.55931,-1953.81972))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def sign(self,w,u,z,caption,span,wood=False):
        d = .673 if wood else .775
        w.box(self.entrywork,d,u,z,.101,span,.593,WOOD if wood else DARK)
        if wood:
            for row in range(6):
                w.box(self.trim,d+.057,u,z-.237+row*.095,.029,span-.019,.082,'la_oak')
        else:
            w.box(self.trim,d+.037,u,z+.304,.171,span+.067,.059,METAL)
        for s in (-1,1):
            v = u+s*span*.441
            w.rod(self.trim,.122,v,z+.126,d,v,z+.126,.045,DARK,8)
            w.rod(self.trim,.122,v,z-.123,d,v,z-.123,.045,DARK,8)
        self.text(w,caption,d+.087,u,z,span*.819,'la_paint')
        w.box(self.entrywork,d-.019,u,z-.304,.078,span*.821,.019,'la_lamp')

    def bench(self,x):
        # Seat backing lies outside the Village Lane central planting.
        y = -1925.117
        h = self.ground((x,y))
        for s in (-1,1):
            u = x+s*1.027
            self.body.box((u,y,h+.151),(.134,.628,.431),DARK)
            self.trim.box((u,y,h+.324),(.153,.681,.058),METAL)
            self.rail.stem((u,y+.165,h+.279),(u,y+.328,h+.827),.035,.035,DARK,8)
            self.rail.stem((u,y-.239,h+.291),(u,y-.239,h+.647),.028,.028,DARK,8)
            self.rail.stem((u,y-.239,h+.647),(u,y+.262,h+.647),.027,.027,DARK,8)
        self.body.box((x,y,h+.337),(2.476,.574,.112),DARK)
        for j in range(6):
            self.trim.box((x,y-.265+j*.106,h+.421),(2.522,.096,.059),'la_oak')
        for j in range(3):
            self.trim.box((x,y+.241+j*.031,h+.556+j*.106),(2.528,.052,.093),WOOD)
        for s in (-1,1):
            self.entrywork.box((x+s*.741,y-.304,h+.337),(.52,.031,.029),'la_lamp')

    def ceiling(self):
        # Side pairs of soffit strips frame the existing deep bridge spine.
        for side in (-1,1):
            x = 528.762+side*2.738
            self.trim.box((x,-1925.364,104.583),(.28,18.249,.387),DARK)
            for k in range(18):
                y = -1934.247+(k+.5)*17.766/18
                self.trim.box((528.762+side*2.474,y,104.154),(.113,.935,.106),PALE)
            for i in range(13):
                v = 528.762+side*(.617+i*.142)
                self.trim.box((v,-1925.364,100.355),(.129,17.852,.061),WOOD)
            for j in range(7):
                self.entrywork.box((528.762+side*1.767,-1932.619+j*2.396,100.317),
                                   (.121,.91,.013),'la_lamp')
        for x in (523.41,530.21,537.01,543.81):
            self.bench(x)

    def lane(self,north):
        w = self.walls[10 if north else 11]
        u = w.w-3.269 if north else 3.418
        z = self.base+3.511
        self.sign(w,u,z,'POKE BY RYUU' if north else 'VNYSA',4.199 if north else 3.831)
        # Return glazing receives the same wood pilaster buildup as the street.
        side = self.walls[11 if north else 10]
        n = max(1,round(side.w/4.166))
        span = side.w/n
        for i in range(3):
            v = span*i if north else side.w-span*(i+1)
            g = self.ground(side.p(.344,v,0.).xy)
            for k in (-1,0,1):
                side.box(self.trim,.501,v+k*.161,(g+z)/2+.298,.127,.121,z-g+.172,WOOD)
            side.box(self.entrywork,.571,v,g+2.596,.106,.211,.303,METAL)
            side.box(self.entrywork,.636,v,g+2.559,.028,.144,.169,'la_lamp')
        self.sign(side,3.163 if north else side.w-3.323,z,'POKE' if north else 'VNYSA',2.419)
        self.grating(w,.747,w.w*.5,2.064)
        if north:
            self.ceiling()

    def cafe(self):
        z = self.base+3.136
        east,corner,north = (self.walls[i] for i in (1,3,4))
        self.sign(north,north.w/2,z,'BLENZ COFFEE',4.343,True)
        self.sign(corner,corner.w/2,z,'BLENZ COFFEE',3.792,True)
        self.sign(east,east.w-2.387,z,'COFFEE',3.517,True)
        for w in (corner,north):
            for s in (-1,1):
                u = w.w*.5+s*(w.w/2-.355)
                h = self.ground(w.p(.436,u,0.).xy)
                w.rod(self.trim,.337,u,h+.061,.337,u,z+.426,.049,DARK)
                w.box(self.trim,.379,u,h+2.136,.196,.344,.172,METAL)
                w.box(self.entrywork,.377,u,h+2.027,.152,.288,.052,'la_lamp')
        # Black tapered planters and clipped crowns at the start of the return.
        for u in (east.w-1.327,east.w-6.641):
            h = self.ground(east.p(.813,u,0.).xy)
            for i in range(6):
                edge = .473+i*.027
                east.box(self.body,.813,u,h+.056+i*.107,edge,edge,.117,DARK)
            east.box(self.trim,.813,u,h+.688,.657,.657,.073,METAL)
            for i in range(5):
                a = i*tau/5
                p = east.p(.813+.127*sin(a),u+.143*cos(a),h+.863)
                self.spray(p,.237,58)
            self.spray(east.p(.813,u,h+.984),.263,89)
        self.hoop(east,1.438,east.w-8.028)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.8 | Village Lane · shopfronts and bridge', MODULE)
    col['sources'] = 'VBL10137 VBL10182 VBL10403, UBC Properties and DYS, August 2024 panorama, Wesbrook Properties.'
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
        if code=='MBAH':
            house.cafe()
        else:
            house.lane(code=='TAP1')
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('TapestryBridge',(515.286,-1928.216),(528.842,-1924.938,96.667),18.329),
            ('TapestryStore',(510.313,-1925.478),(517.193,-1916.988,86.076),23.449),
            ('MbaCafe',(498.088,-1930.654),(491.929,-1936.144,85.763),21.783)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
