"""Wesbrook, Ross and Gray. Screened patios and entry stairs facing the streets."""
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

MODULE = 'ThresholdsMall'
VIEWS = ['EvolveThreshold','PineThreshold','CypressThreshold']
SITES = {'EVLV': ('VBL10422',(508.17359,-2164.08456)),
         'PINE': ('VBL10321',(396.48311,-2245.66957)),
         'CYPR': ('VBL10322',(400.04672,-2151.01617))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def edge(self,w,u,length,new_screen):
        h = self.ground(w.p(1.536,u,0.).xy)
        # At the existing opal guards only add the planter on the street side.
        if new_screen:
            w.box(self.body,1.528,u,h+.234,.219,length,.741,STONE)
            w.box(self.trim,1.528,u,h+.614,.254,length+.014,.067,PALE)
            n = max(2,round(length/1.179))
            for k in range(n):
                v = u+length*((k+.5)/n-.5)
                w.box(self.rail,1.526,v,h+1.083,.038,length/n-.066,.842,'mh_milk')
                w.box(self.rail,1.532,v-length/(2*n),h+1.073,.071,.061,.968,DARK)
            w.box(self.rail,1.532,u+length*.5,h+1.073,.071,.061,.968,DARK)
            w.box(self.rail,1.532,u,h+1.552,.085,length+.047,.073,DARK)
        self.border(w.p(2.257,u-length*.459,0.).xy,w.p(2.257,u+length*.459,0.).xy,.751,.482,True)
        for k in range(7):
            t = u+length*(k-3)*.132
            p = w.p(2.269,t,0.)
            p.z = self.ground(p.xy)+.512
            for j in range(11):
                a = 2.399*j
                d = self.rng.uniform(.094,.176)
                side = Vector((-.012*sin(a),.012*cos(a),.012))
                tip = p+Vector((d*cos(a),d*sin(a),self.rng.uniform(.196,.396)))
                mid = p.lerp(tip,.629)+Vector((0.,0.,.071))
                patch(self.trim,[p,mid-side,tip,mid+side],'lg_Forest' if j%3 else 'lg_Grain')

    def stoop(self,w,u,span):
        # The three shallow steps belong to private garden terraces only.
        h = self.ground(w.p(2.39,u,0.).xy)
        top = h+.438
        w.box(self.body,.734,u,top-.308,1.364,span-.483,.587,STONE)
        w.box(self.trim,.741,u,top-.017,1.39,span-.433,.048,PALE)
        for i in range(3):
            d = 1.588+i*.334
            high = top-i*.146
            w.box(self.body,d,u,high-.287,.338,1.464,.574,STONE)
            w.box(self.trim,d+.103,u,high-.011,.146,1.478,.031,PALE)
            for s in (-1,1):
                w.box(self.trim,d,u+.776*s,high-.159,.335,.134,.517,STONE)
        for s in (-1,1):
            v = u+s*.785
            for d,b in ((.853,top),(1.607,top),(2.339,h+.109)):
                w.rod(self.rail,d,v,b-.038,d,v,b+.862,.024,DARK,8)
            w.rod(self.rail,.816,v,top+.857,1.604,v,top+.857,.032,DARK)
            w.rod(self.rail,1.604,v,top+.857,2.35,v,h+.962,.032,DARK)
            a = u+s*.981
            b = u+s*(span/2-.176)
            if abs(a-b)>.182:
                self.hedge(w.p(1.792,a,0.).xy,w.p(1.792,b,0.).xy,.827,.217)
        self.grating(w,2.637,u,1.448)

    def door(self,w,u,z,evolve):
        self.grating(w,.671,u,1.929)
        for s in (-1,1):
            for j in range(2):
                d = .761+j*.793
                v = u+s*.737
                w.rod(self.trim,d,v,z-.031,d,v,z,.089,METAL,12)
                w.rod(self.entrywork,d,v,z-.036,d,v,z-.028,.069,'la_lamp',12)
            # Flush strike strips and grab hardware at the outer jambs.
            v = u+s*(.938 if evolve else 1.224)
            w.box(self.trim,.199,v,z-1.684,.042,.134,2.384,METAL)
            for h in (1.361,1.994):
                w.rod(self.trim,.183,v,z-h,.298,v,z-h,.018,SILVER)
            w.rod(self.trim,.298,v,z-1.361,.298,v,z-1.994,.021,SILVER)
        if evolve:
            b = self.ground(w.p(.127,w.w/2,0.).xy)+.063
            for i in range(3):
                for j in range(4):
                    x,y = .791+.057*i,b+1.124-j*.039
                    w.box(self.trim,.336,x,y,.024,.041,.028,SILVER)
            w.box(self.entrywork,.371,.849,b+1.234,.016,.124,.029,'la_lamp')
        else:
            for s in (-1,1):
                v = u+s*1.631
                w.box(self.trim,1.611,v,z-1.477,.094,.226,.391,METAL)
                w.box(self.entrywork,1.671,v,z-1.491,.029,.138,.291,'la_lamp')
                for k in (-1,1):
                    w.box(self.trim,1.694,v,z-1.496+k*.069,.033,.169,.018,DARK)

    def front(self):
        self.wing(self.rings[0])
        evolve = self.code=='EVLV'
        cypress = self.code=='CYPR'
        door = self.walls[5 if evolve else 9 if cypress else 14]
        u = (door.w/2+.514 if evolve else
             min(door.w-1.527,max(1.527,opening(door,self.entry)[1])))
        h = self.ground(door.p(.127 if evolve else .184,door.w/2,0.).xy)
        self.door(door,u,h+(3.018 if evolve else 2.92),evolve)
        # Evolve's side toward Echo remains untouched.
        edges = (3,7) if evolve else (7,11) if cypress else (13,16,18)
        for j in edges:
            w = self.walls[j]
            count = max(1,round(w.w/(3.429 if evolve else 3.913)))
            span = w.w/count
            for i in range(count):
                t = (i+.5)*span
                if evolve:
                    if j==3 and i==count-1 or j==7 and not i:
                        continue
                    if (i+j)%3:
                        self.edge(w,t,span-.389,True)
                elif (i+j)%2==0:
                    # Match the alternating existing privacy wall centres.
                    if j!=16 or i:
                        self.edge(w,t,span-.437,False)
                elif cypress and (i+j)%4==1 and span>2.974:
                    self.stoop(w,t,span)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '400 | Wesbrook · street thresholds', MODULE)
    col['sources'] = 'VBL10422 VBL10321 VBL10322, UBC Properties Trust, ZGF, August 2024 street photography.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.materials['mh_milk'] = bpy.data.materials['Mundell | Opal screen']
    gm.meters['mh_milk'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.front()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('EvolveThreshold',(500.782,-2160.717),(507.286,-2164.737,house.ground((507.286,-2164.737))+1.821),22.262),
            ('PineThreshold',(390.557,-2251.058),(397.164,-2246.333,house.ground((397.164,-2246.333))+1.864),24.861),
            ('CypressThreshold',(407.739,-2143.617),(417.528,-2145.36,house.ground((417.528,-2145.36))+1.194),22.417)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
