"""Acadia Park. The common entry court and highrise approach."""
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

MODULE = 'AcadiaStepsMall'
VIEWS = ['AcadiaApproach','AcadiaLobby','AcadiaSteps']
SITES = {'ACOM': ('VBL10185',(806.10129,-1016.61859)),
         'APRH': ('VBL10260',(816.40246,-1059.33834))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def urn(self,x,y):
        z = self.ground((x,y))+.025
        self.body.stem((x,y,z-.064),(x,y,z+.622),.291,.469,DARK,20)
        self.trim.stem((x,y,z+.544),(x,y,z+.676),.467,.502,STONE,20)
        self.skin.stem((x,y,z+.661),(x,y,z+.684),.443,.443,'lg_Cinder',20)
        for i in range(53):
            a = i*2.4
            r = self.rng.uniform(.155,.53)
            h = self.rng.uniform(.985,1.387)-r*.472
            p = Vector((x+r*.208*cos(a),y+r*.208*sin(a),z+.675))
            q = Vector((x+r*cos(a),y+r*sin(a),z+h))
            self.trim.stem(p,q,.009,.004,'lg_Forest',4)
            self.spray(p.lerp(q,.701),.083,9)
            for j in range(4):
                t = tau*j/4
                tip = q+Vector((.048*cos(t),.048*sin(t),.022))
                self.trim.stem(q,tip,.015,.033,'ap_rose' if i%3 else 'ap_honey',5)

    def rack(self,w,d,t,slots):
        g = self.ground(w.p(d,t,0.).xy)
        for i in range(slots):
            u = t+i*.445
            for y in (u,u+.163):
                w.rod(self.trim,d,y,g+.188,d+.547,y,g+.754,.021,'ap_red')
                w.rod(self.trim,d+.547,y,g+.754,d+.823,y,g+.131,.021,'ap_red')
            w.rod(self.trim,d+.547,u,g+.754,d+.547,u+.163,g+.754,.024,'ap_red')
        for x,h in ((d,.176),(d+.824,.12)):
            w.rod(self.trim,x,t-.12,g+h,x,t+slots*.445,g+h,.035,'ap_red')
            for u in (t,t+slots*.445-.134):
                w.rod(self.trim,x,u,g-.144,x,u,g+h,.028,DARK)

    def cycle(self,w,d,t,light):
        z = self.ground(w.p(d,t,0.).xy)
        for centre in (t-.536,t+.536):
            for i in range(20):
                a,b = tau*i/20,tau*(i+1)/20
                w.rod(self.trim,d,centre+.327*cos(a),z+.363+.327*sin(a),
                      d,centre+.327*cos(b),z+.363+.327*sin(b),.028,INK,7)
                w.rod(self.trim,d,centre,z+.363,d,centre+.294*cos(a),
                      z+.363+.294*sin(a),.004,SILVER,4)
        for p,q in (((-.536,.363),(-.147,.763)),((-.536,.363),(.014,.339)),
                    ((-.179,.863),(.014,.339)),((.014,.339),(.406,.663)),
                    ((.536,.363),(.305,.909)),((-.139,.724),(.342,.801))):
            w.rod(self.trim,d,t+p[0],z+p[1],d,t+q[0],z+q[1],.024,'ap_honey' if light else 'tp_Ash')
        w.box(self.trim,d,t-.169,z+.866,.169,.244,.061,DARK)
        w.rod(self.trim,d-.26,t+.303,z+.927,d+.26,t+.303,z+.927,.021,DARK)
        w.rod(self.trim,d,t+.023,z+.336,d-.107,t+.023,z+.336,.078,METAL)
        for side in (-1,1):
            u = t+side*.133
            w.rod(self.trim,d+side*.072,t+.023,z+.336,d+side*.072,u,z+.376,.018,SILVER)
            w.box(self.trim,d+side*.127,u,z+.376,.147,.087,.033,INK)

    def commons(self):
        w = Wall((806.81,-1045.204),(806.81,-1000.223))
        _,t = opening(w,self.entry)
        for side in (-1,1):
            self.urn(811.624,-1016.614+side*1.898)
            w.box(self.trim,1.877,t+side*.827,self.base+3.871,.146,.701,.241,DARK)
        self.text(w,'2707',1.962,t-.827,self.base+3.867,.568,TRIM)
        self.text(w,'Tennis Crescent',.242,t-4.955,self.base+1.858,1.722,TRIM)
        for offset in (-9.476,-4.693,3.198,7.973):
            self.rack(w,2.292,t+offset,5)
        for offset,d in ((-7.932,3.495),(-3.711,3.338),(4.616,3.428),(8.283,3.392)):
            self.cycle(w,d,t+offset,offset>5.)
        # Close the two pavement wings up to the previously tiled court.
        for side in (-1,1):
            a,b = sorted((t+1.224*side,t+10.847*side))
            count = ceil((b-a)/.612)
            for i in range(count):
                u,v = a+i*(b-a)/count+.004,a+(i+1)*(b-a)/count-.004
                for k in range(6):
                    x,y = .221+k*.697,.911+k*.697
                    pts = []
                    for d,r in ((x,u),(y,u),(y,v),(x,v)):
                        p = w.p(d,r,0.).xy
                        pts.append((*p,self.ground(p)+.027))
                    slope(self.entrywork,pts,.051,'la_Paver')
        self.grating(w,3.214,t,1.658)

    def tower_entry(self):
        self.wing(max(self.rings,key=len))
        w = self.walls[19]
        _,t = opening(w,self.entry)
        w.box(self.roof,2.846,t,self.base+3.379,5.679,5.614,.201,'lg_Cinder')
        w.box(self.trim,5.656,t,self.base+3.336,.117,5.641,.293,METAL)
        for side in (-1,1):
            u = t+side*2.143
            g = self.ground(w.p(5.341,u,0.).xy)
            w.box(self.body,5.341,u,(self.base+g)/2+1.55,.212,.236,self.base-g+3.515,METAL)
            self.grating(w,2.144,u,.698)
            w.box(self.trim,.102,u,self.base+3.245,.229,.848,.326,DARK)
            for i in range(4):
                w.rod(self.rail,1.593+i*1.294,u,self.base+3.115,
                      1.593+i*1.294,u,self.base+3.207,.089,'la_lamp',10)
            w.box(self.roof,3.431,u,self.base+3.238,4.478,.144,.129,METAL)
        for i in range(5):
            x,y = 822.618+i*1.367,-1049.595
            z = self.ground((x,y))
            self.body.stem((x,y,z-.194),(x,y,z+.88),.094,.094,'ap_honey',12)
            self.trim.stem((x,y,z+.68),(x,y,z+.813),.096,.096,'ap_rose',12)
            self.trim.stem((x,y,z+.87),(x,y,z+.945),.099,.063,'ap_honey',12)
        self.border((806.637,-1052.762),(812.938,-1052.697),1.171,.67)
        self.border((820.164,-1053.099),(822.592,-1053.061),.875,.541)
        x,y = 825.517,-1034.162
        z = self.ground((x,y))
        self.body.stem((x,y,z-.31),(x,y,z+4.716),.098,.062,DARK,12)
        for sign in (-1,1):
            self.trim.stem((x,y,z+4.204),(x+sign*.471,y,z+4.781),.051,.047,METAL,8)
            self.trim.box((x+sign*.471,y,z+4.863),(.486,.337,.237),DARK)
            self.glazing.box((x+sign*.471,y,z+4.728),(.409,.282,.055),'la_lamp')
        rack = Wall((824.737,-1032.05),(824.737,-1020.74))
        self.rack(rack,.252,.349,14)
        self.cycle(rack,1.341,1.241,True)
        self.cycle(rack,1.443,4.413,True)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.2 | Acadia Park · lobby courts', MODULE)
    col['sources'] = 'VBL10185 VBL10260, UBC Housing Acadia September 2026, Fairview Place 2022.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('ap_honey',(.687,.386,.028),.452,.214,'Acadia | Golden bollards')
    gm.basic('ap_red',(.293,.024,.021),.387,.278,'Acadia | Rack paint')
    gm.basic('ap_rose',(.485,.024,.079),.751,0.,'Acadia | Rose flowers')
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        if code=='ACOM':
            house.commons()
        else:
            house.tower_entry()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('AcadiaApproach',(822.151,-1017.133),(807.406,-1016.478,100.524),24.161),
            ('AcadiaLobby',(816.013,-1042.749),(816.262,-1055.423,100.293),22.511),
            ('AcadiaSteps',(812.429,-1009.842),(811.016,-1015.158,99.958),24.141)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
