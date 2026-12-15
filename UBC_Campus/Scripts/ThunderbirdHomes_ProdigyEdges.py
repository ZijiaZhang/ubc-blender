"""Gray Avenue and Ross Drive. Entrance ponds, soffits, courtyard paving and bridge edges."""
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

MODULE = 'ProdigyEdgesMall'
VIEWS = ['ProdigyFrame','ProdigyRill','SailTerrace']
SITES = {'PRD1': ('VBL10349',(323.67161,-2150.49413)),
         'PRD2': ('VBL10336',(250.46172,-2135.12067)),
         'SAL1': ('VBL10172',(419.11334,-2112.48108)),
         'SAL2': ('VBL10390',(432.60106,-2087.48074))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def basin(self,w,d,t,length,width,pebbles=False):
        h = max(self.ground(w.p(d+i*length/4,t+k*width/2,0.).xy)
                for i in range(-2,3) for k in (-1,0,1))+.062
        w.box(self.body,d,t,h-.184,length,width,.261,'lg_Cinder')
        if pebbles:
            # Low iron transparent top over the visible stone bed.
            w.box(self.glazing,d,t,h-.014,length,width,.021,'prom_guard')
            for i in range(int(length/.152)):
                for j in range(int(width/.157)):
                    p = w.p(d-length/2+.093+i*.152+self.rng.uniform(-.032,.032),
                            t-width/2+.084+j*.157+self.rng.uniform(-.021,.021),h-.049)
                    self.trim.crown(p,(.089,.079,.033),self.rng.choice(
                        ('tp_Buff','tp_Silt','tp_Marl','la_Clay',STONE)),self.rng,1)
        else:
            w.box(self.entrywork,d,t,h-.016,length,width,.032,'ws_water')
        for s in (-1,1):
            w.box(self.body,d,t+s*width/2,h-.117,length,.142,.362,PALE)
            w.box(self.body,d+s*length/2,t,h-.118,.151,width+.147,.367,PALE)
            w.box(self.trim,d,t+s*(width/2-.077),h+.021,length-.108,.022,.027,DARK)
        return h

    def wood(self,w,d,t,z,length,width):
        count = max(3,round(width/.164))
        for i in range(count):
            v = t+width*((i+.5)/count-.5)
            w.box(self.trim,d,v,z,length,width/count-.004,.042,
                  WOOD if i%7==4 else 'la_oak')
        for i in (-1,1):
            for j in (-1,1):
                x,y = d+i*length*.282,t+j*width*.29
                w.rod(self.trim,x,y,z-.027,x,y,z-.012,.091,SILVER,12)
                w.rod(self.entrywork,x,y,z-.032,x,y,z-.023,.068,'la_lamp',12)

    def prodigy(self,gray):
        w = self.walls[45 if gray else 23]
        width = 2.847 if gray else min(1.749,w.w-.131)
        u = min(w.w-width*.5-.051,max(width*.5+.051,opening(w,self.entry)[1]))
        z = self.ground(w.p(.212,w.w*.5,0.).xy)+.053
        self.wood(w,1.093,u,z+2.754,2.131,3.886 if gray else 3.445)
        self.grating(w,1.133,u,2.427 if gray else 1.472)
        if not gray:
            for s in (-1,1):
                v = u+s*1.889
                for k in range(5):
                    w.box(self.trim,1.156+.177*k,v,z+1.298,.124,.116,2.677,WOOD)
                w.box(self.trim,1.542,v,z+.144,.992,.179,.305,METAL)
                w.box(self.trim,1.542,v,z+2.539,.992,.179,.125,METAL)
                self.border(w.p(2.716,v,0.).xy,w.p(4.873,v,0.).xy,.788,.569,True)
            return
        # Two shallow basins either side of the inherited path, independent of VWF10083.
        mid = u-3.126
        h = self.basin(w,2.953,mid,4.049,2.568,True)
        self.basin(w,2.856,u+2.437,3.699,1.238,True)
        for s in (-1,1):
            w.box(self.trim,3.634,mid+s*.666,h+.183,.24,.266,.426,PALE)
            w.box(self.trim,3.634,mid+s*.666,h+.237,.198,.214,.096,METAL)
        w.box(self.body,3.634,mid,h+.508,.171,1.829,.494,METAL)
        self.text(w,'PRODIGY',3.734,mid,h+.508,1.212,'tp_Buff')
        wall = u-5.178
        self.border(w.p(1.491,wall,0.).xy,w.p(4.985,wall,0.).xy,1.446,.891,True)
        w.box(self.body,4.966,wall,h+.095,.182,1.675,.855,STONE)
        for j in range(5):
            w.box(self.trim,5.061,wall,h-.023+j*.104,.016,1.493,.097,'tp_Silt')
        self.text(w,'6033 GRAY AVE.',5.085,wall,h+.288,1.162,INK)
        self.border(w.p(1.318,u+3.786,0.).xy,w.p(4.401,u+3.786,0.).xy,.861,.545,True)
        for i in range(3):
            self.hoop(w,1.036+i*.785,u+4.737)
        for s in (-1,1):
            t = u+(-1.763 if s<0 else 1.776)
            for i in range(6):
                d = 1.113+i*.721
                a = self.ground(w.p(d,t,0.).xy)
                b = self.ground(w.p(d+.721,t,0.).xy)
                w.rod(self.trim,d,t,a+.172,d+.721,t,b+.172,.021,INK)
                w.rod(self.trim,d,t,a+.003,d,t,a+.172,.018,INK)

    def crossing(self):
        w = Wall((347.223,-2122.935),(353.812,-2120.297))
        # Keep the existing paving clear between the opposing banks.
        for s in (-1,1):
            v = s*.631
            for j in range(4):
                a = w.w/2+(j-2)*.823
                b = a+.823
                h,k = [self.ground(w.p(v,t,0.).xy) for t in (a,b)]
                w.rod(self.rail,v,a,h+.079,v,b,k+.079,.046,WOOD)
                w.box(self.trim,v,a,h+.078,.126,.088,.116,METAL)
                w.box(self.entrywork,v,a,h+.143,.061,.051,.018,'la_lamp')
            self.border(w.p(s*1.572,.497,0.).xy,w.p(s*1.572,1.994,0.).xy,.714,.467)
            self.border(w.p(s*1.572,5.248,0.).xy,w.p(s*1.572,6.621,0.).xy,.688,.534)

    def sail(self,south):
        w = self.walls[1 if south else 4]
        u = min(w.w-1.516,max(1.516,opening(w,self.entry)[1]))
        z = self.ground(w.p(.143,w.w*.5,0.).xy)+.056
        self.wood(w,1.005,u,z+2.763,1.846,4.342)
        self.grating(w,1.336,u,2.129)
        if south:
            for i in range(4):
                self.hoop(w,1.217+i*.832,u-3.113)
            self.border(w.p(1.761,u-4.262,0.).xy,w.p(5.31,u-4.262,0.).xy,1.146,.621,True)
            return
        # First transverse beam aligns with the front of the existing entry roof.
        self.wood(w,3.472,u,z+2.759,2.824,4.336)
        w.box(self.roof,3.477,u,z+2.958,2.871,4.452,.326,WOOD)
        for s in (-1,1):
            v = u+s*2.101
            w.box(self.trim,3.514,v,z+3.009,2.967,.219,.373,DARK)
            for i in range(2):
                d = 2.326+i*2.335
                g = self.ground(w.p(d,v,0.).xy)
                w.box(self.body,d,v,(g+z)/2+1.246,.241,.226,z-g+2.946,'la_oak')
                w.box(self.trim,d,v,g+.057,.259,.241,.182,METAL)
                for hh in (.246,2.331,2.482):
                    w.rod(self.trim,d+.114,v,z+hh,d+.138,v,z+hh,.023,SILVER)
                if i==1:
                    w.rod(self.trim,d,v+s*.169,z+2.872,d,v+s*.169,g+.193,.047,DARK)
                    w.rod(self.trim,d,v+s*.169,g+.193,d-.166,v+s*.169,g+.063,.047,DARK)
                if s==1:
                    w.box(self.trim,d,u,z+2.627,.233,4.474,.213,'la_oak')
        self.basin(w,3.849,u+3.123,4.753,1.268)
        self.border(w.p(1.684,u+4.482,0.).xy,w.p(6.197,u+4.482,0.).xy,.974,.753)
        for i in range(4):
            self.hoop(w,1.157,u-2.284-i*.756)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.7 | Gray and Ross · garden edges', MODULE)
    col['sources'] = 'VBL10349 VBL10336 VBL10172 VBL10390, VWF10083, Adera, MLS elevation photography.'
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
        if code.startswith('PRD'):
            house.prodigy(code=='PRD1')
            if code=='PRD1':
                house.crossing()
        else:
            house.sail(code=='SAL1')
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('ProdigyFrame',(328.394,-2159.844),(321.812,-2154.192,81.327),23.667),
            ('ProdigyRill',(346.413,-2123.751),(350.624,-2121.472,80.456),20.253),
            ('SailTerrace',(430.926,-2098.824),(433.536,-2090.514,82.446),21.116)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
