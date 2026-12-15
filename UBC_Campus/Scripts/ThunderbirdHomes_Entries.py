"""Thunderbird. Additive gate planters, posts and Selkirk entrance apron."""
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

from ThunderbirdHomes_Blocks import HOUSES
from ThunderbirdHomes_Birney import Place as Parent

MODULE = 'ThunderbirdEntriesMall'
VIEWS = ['SelkirkCourt','ThunderbirdCourt','MonasheeLane']
SITES = {'THR1': ('VBL10079',(79.36898,-943.29198)),
         'THR2': ('VBL10098',(-3.47642,-943.57687)),
         'THR3': ('VBL10215',(-151.72733,-941.39736)),
         'THR4': ('VBL10121',(-235.71745,-940.31544)),
         'THR5': ('VBL10122',(-238.92519,-847.52915))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def arrival(self):
        uid,name,number,view,entry,left,right,aim = HOUSES[self.code]
        origin = Vector(entry)
        front = (Vector(aim)-origin).normalized()
        side = Vector((-front.y,front.x))
        axis = Wall(origin,origin+side)
        ring = min(self.rings,key=lambda loop:min((p-Vector(left)).length for p in loop))
        a = min(range(len(ring)),key=lambda i:(ring[i]-Vector(left)).length)
        ring = ring[a:]+ring[:a]
        b = min(range(len(ring)),key=lambda i:(ring[i]-Vector(right)).length)
        arc = ring[:b+1]
        station = max((p-origin).dot(front) for p in arc)
        start = min((p-origin).dot(front) for p in (arc[0],arc[-1]))-4.98
        top = self.ground(entry)+(self.stats['original_cap_m']-self.ground(entry))*.465
        for sign,end in ((-1,arc[0]),(1,arc[-1])):
            edge = (end-origin).dot(side)
            t = edge-sign*.813
            begin = start+.437
            stop = min(station-1.954,(end-origin).dot(front)-.288)
            # The existing jamb and post line leave the centre aisle clear.
            if abs(t)>2.83:
                p = axis.p(begin,t,0.).xy
                q = axis.p(stop,t,0.).xy
                self.border(p,q,.878,.517 if self.code!='THR3' else .683,True)
                for h in (begin,stop):
                    z = self.ground(axis.p(h,t,0.).xy)
                    axis.box(self.body,h,t,z+.097,.124,1.018,.705,STONE)
                    axis.box(self.trim,h,t,z+.467,.158,1.052,.078,PALE)
                    if h==stop:
                        for dt in (-.278,.278):
                            axis.rod(self.trim,h+.071,t+dt,z+.269,h+.116,t+dt,z+.269,.048,DARK,8)
                self.grating(axis,stop+.23,t,.729)
            post = station-1.353
            u = sign*1.864
            z = self.ground(axis.p(post,u,0.).xy)
            for x in (-.226,.226):
                for y in (-.253,.253):
                    axis.rod(self.trim,post+x,u+y,z+.366,post+x,u+y,z+.421,.032,METAL,6)
            axis.box(self.trim,post+.192,u,z+1.176,.056,.206,.614,METAL)
            axis.box(self.entrywork,post+.222,u,z+1.163,.03,.153,.181,PALE)
            axis.box(self.entrywork,post+.227,u,z+1.329,.031,.149,.088,INK)
            for h in (.932,1.431):
                axis.rod(self.trim,post+.223,u,z+h,post+.239,u,z+h,.019,SILVER,6)
            for d in (start+.728,start+2.781,station-1.91):
                axis.rod(self.trim,d,sign*2.959,top-.061,d,sign*2.959,top+.01,.104,INK)
                axis.rod(self.glazing,d,sign*2.959,top-.075,d,sign*2.959,top-.053,.068,'la_lamp')
            for d in (start+1.824,start+3.773):
                axis.box(self.trim,d,sign*2.495,top-.014,.028,4.728,.029,STONE)
        if self.code=='THR3':
            self.selkirk()

    def selkirk(self):
        # Separate glazed entrance photographed beside the long east wing.
        ring = min(self.rings,key=lambda loop:min((p-Vector((-134.128,-941.803))).length for p in loop))
        i = min(range(len(ring)),key=lambda k:(ring[k]-Vector((-134.128,-941.803))).length)
        w = Wall(ring[i],ring[(i+1)%len(ring)])
        _,t = opening(w,(-135.10905,-939.55151))
        z = self.ground(w.p(.34,t,0.).xy)+.014
        self.walk('Selkirk east apron',w.p(.277,t,0.).xy,w.p(4.463,t,0.).xy,3.642)
        for i in range(7):
            a,b = .221+i*.598,.221+(i+1)*.598-.013
            pts = []
            for d,u in ((a,t+1.861),(b,t+1.861),(b,t+5.091),(a,t+5.091)):
                p = w.p(d,u,0.).xy
                pts.append((*p,self.ground(p)+.039))
            slope(self.entrywork,pts,.053,STONE)
        for sign in (-1,1):
            v = t+sign*1.193
            for i in (-1,1):
                w.rod(self.rail,.264,v+.059*i,z+1.686,.264,v+.059*i,z+1.984,.008,SILVER,6)
            for k in range(4):
                w.rod(self.rail,.267,v-.063,z+1.711+k*.074,.267,v+.063,z+1.711+k*.074,.008,SILVER,6)
        for i in range(17):
            w.box(self.trim,.844,t-1.696+i*.212,z+2.532,1.491,.019,.037,METAL)
        u = t-1.779
        g = self.ground(w.p(3.942,u,0.).xy)
        w.box(self.body,3.942,u,g+.428,.133,.146,1.165,DARK)
        w.box(self.trim,3.942,u,g+1.041,.164,.171,.068,METAL)
        w.box(self.trim,4.014,u,g+.868,.063,.097,.139,INK)
        w.box(self.trim,4.029,u,g+.679,.034,.051,.1,SILVER)
        self.grating(w,3.133,t,1.549)
        self.border(w.p(.639,t-2.423,0.).xy,w.p(3.94,t-2.423,0.).xy,.621,.588)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.1 | Thunderbird · entrance finishes', MODULE)
    col['sources'] = 'VBL10079 VBL10098 VBL10215 VBL10121 VBL10122, UBC Housing September 2026.'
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
        house.arrival()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('SelkirkCourt',(-126.409,-939.694),(-133.465,-939.833,92.656),23.681),
            ('ThunderbirdCourt',(98.733,-962.162),(92.118,-956.421,98.262),22.521),
            ('MonasheeLane',(-25.892,-965.449),(-17.315,-956.089,95.812),22.813)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
