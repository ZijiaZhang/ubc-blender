"""Totem Park. Thresholds, sheltered routes and the dining entry."""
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

MODULE = 'TotemEntriesMall'
VIEWS = ['TotemApproach','TotemLane','TotemWalk']
SITES = {'TPR1': ('VBL10231',(-440.92099,-955.318)),
         'TPR2': ('VBL10126',(-422.33209,-852.85423)),
         'TPR6': ('VBL10002',(-446.59372,-992.42317))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def entry_mat(self,w,d,t,width):
        # Rubber threshold follows the terrain, left slightly proud of the walk.
        for i in range(15):
            a,b = d+i*.069,d+i*.069+.067
            pts = []
            for x,u in ((a,t-width/2),(b,t-width/2),(b,t+width/2),(a,t+width/2)):
                xy = w.p(x,u,0.).xy
                pts.append((*xy,self.ground(xy)+.057))
            slope(self.entrywork,pts,.034,INK if i in (0,14) else DARK)
        for side in (-1,1):
            u = t+side*width/2
            zz = self.ground(w.p(d+.52,u,0.).xy)
            w.box(self.trim,d+.52,u,zz+.047,1.061,.037,.026,INK)

    def common(self):
        self.wing(max(self.rings,key=len))
        gate = self.walls[13]
        d,t = opening(gate,self.entry)
        z = self.base
        self.entry_mat(gate,d+.296,t,1.638)
        walk = Wall(self.entry,(-441.681,-964.811))
        for i in range(8):
            u = (i+.5)*walk.w/8
            for sign in (-1,1):
                x = sign*1.552
                walk.box(self.trim,x,u,z+4.185,.083,walk.w/8-.073,.091,TRIM)
                for y in (u-.454,u+.454):
                    walk.rod(self.trim,x,y,z+4.204,x,y,z+4.259,.032,METAL,8)
        for sign in (-1,1):
            for i in range(3):
                u = (i+.5)*walk.w/3
                x = sign*1.616
                zz = self.ground(walk.p(x,u,0.).xy)
                for k in (-1,1):
                    walk.box(self.trim,x+k*.138,u,zz+.642,.037,.351,.131,STONE)
                    for v in (-.095,.095):
                        walk.rod(self.trim,x+k*.129,u+v,zz+.635,x+k*.172,u+v,zz+.635,.023,SILVER,6)
            for i in range(10):
                u = 1.963+.689*i
                x = sign*1.118
                zz = self.ground(walk.p(x,u,0.).xy)
                walk.box(self.trim,x,u,zz+.024,.074,.691,.054,STONE)
        for x in (-1.239,0.,1.239):
            gate.rod(self.trim,1.421,t+x,z+3.917,1.421,t+x,z+3.994,.122,DARK)
            gate.rod(self.glazing,1.421,t+x,z+3.892,1.421,t+x,z+3.924,.087,'la_lamp')
        gate.box(self.roof,1.213,t,z+4.018,2.089,3.528,.134,PALE)
        gate.box(self.entrywork,.239,t-1.248,z+1.734,.047,.414,.612,'tp_Steel')
        for i in range(6):
            gate.box(self.trim,.269,t-1.281,z+1.925-.067*i,.022,.287-.019*(i%3),.014,PALE)
        # Feast remains a side door. No threshold raised in the through lane.
        side = self.walls[12]
        for k in (-1,1):
            u = 2.541+k*.481
            side.box(self.trim,.201,u,z+.182,.114,.811,.271,METAL)
            side.box(self.trim,.201,u,z+2.336,.114,.884,.104,METAL)
            side.rod(self.entrywork,.28,2.541+k*.129,z+.986,.28,2.541+k*.129,z+1.474,.019,SILVER)
        self.grating(gate,3.681,t,1.927)

    def pair(self,dene):
        self.wing(max(self.rings,key=len))
        w = self.walls[117 if dene else 101]
        d,t = opening(w,self.entry)
        self.entry_mat(w,d+.322,t,1.874)
        z = self.base
        for side in (-1,1):
            u = t+side*1.576
            w.box(self.trim,.231,u,z+1.426,.211,.117,2.852,METAL)
            for i in range(6):
                w.box(self.trim,.342,u,z+.198+.442*i,.037,.126,.024,STONE)
            for j in range(3):
                x = .563+j*.896
                w.rod(self.trim,x,t+side*.914,z+2.824,x,t+side*.914,z+2.917,.089,METAL)
                w.rod(self.glazing,x,t+side*.914,z+2.803,x,t+side*.914,z+2.846,.067,'la_lamp')
            for i in range(2):
                w.box(self.trim,.903,u+side*.219*i,z+2.885,3.251,.04,.031,SILVER)
        self.grating(w,2.088,t,1.941)
        if dene:
            self.border((-419.099,-855.032),(-416.428,-855.016),.647,.462)
            self.border((-419.096,-850.737),(-417.875,-850.72),.661,.531)
            return
        # Match each joint of the two earlier spans. Short bright straps wrap
        # dark shoes without obscuring the open space between the twin posts.
        for a,b in (((-442.198,-972.861),(-442.328,-990.563)),
                    ((-442.329,-994.119),(-442.11,-1001.33))):
            line = Wall(a,b)
            n = ceil(line.w/3.416)
            for i in range(n+1):
                u = i*line.w/n
                g = self.ground(line.p(0.,u,0.).xy)
                for s in (-1,1):
                    x = 1.408*s
                    for v in (u-.094,u+.094):
                        for h in (.213,2.841):
                            line.box(self.trim,x,v,g+h,.241,.169,.103,DARK)
                            line.rod(self.trim,x+.116*s,v,g+h,x+.143*s,v,g+h,.027,SILVER,6)
                    if i in (0,n):
                        line.rod(self.trim,1.592*s,u,g+.194,1.592*s,u,g+3.147,.044,METAL)
                        line.rod(self.trim,1.592*s,u,g+.194,1.866*s,u,g+.056,.046,METAL)
                    if i<n:
                        v = (i+1)*line.w/n
                        h = self.ground(line.p(0.,v,0.).xy)
                        line.rod(self.trim,s*1.681,u,g+3.057,s*1.681,v,h+3.057,.054,SILVER,8)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.3 | Totem Park · threshold details', MODULE)
    col['sources'] = 'Totem Park housing photographs September 2026, DP15032 A0.00g, VBL10231 VBL10126 VBL10002.'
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
        if code=='TPR1':
            house.common()
        else:
            house.pair(code=='TPR2')
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('TotemApproach',(-441.702,-962.721),(-440.969,-955.711,84.237),20.166),
            ('TotemLane',(-413.738,-851.127),(-420.183,-852.891,83.553),23.139),
            ('TotemWalk',(-442.316,-983.409),(-442.191,-992.463,82.428),21.753)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
