"""Botanical Garden visitor entrances, pedestrian links and ramp walls."""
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
from ThunderbirdHomes_GardenGate import Place as Gate

MODULE = 'GardenWalkMall'
VIEWS = ['GardenBridge','GardenShopFront','BotanicRamp']
SITES = {'BOT1': ('VBL10419',(-503.79601,-1407.71548)),
         'BOT3': ('VBL10008',(-534.69965,-1385.43616)),
         'BOT4': ('VBL10003',(-314.86677,-1605.85013))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    def brick_link(self,a,b,width):
        w = Wall(a,b)
        n,m = ceil(w.w/.228),round(width/.112)
        for i in range(m):
            d = width*((i+.5)/m-.5)
            for j in range(n+(i%2)):
                t0 = max(0.,w.w*(j-.5*(i%2))/n)
                t1 = min(w.w,w.w*(j+1-.5*(i%2))/n)
                pts = []
                for s,t in ((-1,t0+.002),(1,t0+.002),(1,t1-.002),(-1,t1-.002)):
                    p = w.p(d+s*(width*.5/m-.002),t,0.)
                    p.z = self.ground(p.xy)+.049
                    pts.append(p)
                patch(self.entrywork,pts,self.rng.choice(('la_Paver','tp_Marl','tp_Silt','tp_Buff')))
        self.walk('Paver approach',a,b,width)

    def planter(self,w,d,t):
        z = self.ground(w.p(d,t,0.).xy)
        p = w.p(d,t,z)
        for a,b,r1,r2 in ((-.043,.071,.202,.211),(.071,.427,.196,.263),(.421,.471,.277,.272)):
            self.trim.stem(w.p(d,t,z+a),w.p(d,t,z+b),r1,r2,'la_Clay',18)
        self.trim.stem(w.p(d,t,z+.469),w.p(d,t,z+.479),.241,.241,'lg_Cinder',18)
        for i in range(25):
            v = i*2.39996
            base = w.p(d+.123*sin(v),t+.123*cos(v),z+.469)
            h = self.rng.uniform(.184,.412)
            up = Vector((.092*sin(v),.092*cos(v),h))
            side = Vector((.026*cos(v),-.026*sin(v),.038))
            patch(self.trim,[base,base+up*.592+side,base+up,base+up*.56-side],'lg_Forest')
            if i%2:
                self.trim.stem(base,base+up,.007,.005,'la_Pine',5)
                self.trim.crown(base+up,(.039,.043,.062),'la_Hearth',self.rng,1)

    def shop(self):
        w = self.walls[0]
        _,t = opening(w,self.entry)
        z = self.base
        # Low fabric hood has a separate front valance.
        slope(self.roof,[w.p(d,t+dt,z+h) for d,dt,h in
             [(.267,-1.844,3.185),(1.209,-1.844,2.793),(1.209,1.844,2.793),
              (.267,1.844,3.185)]],.068,'lg_Forest')
        w.box(self.trim,1.191,t,z+2.626,.073,3.698,.342,'lg_Forest')
        self.text(w,'Shop in the Garden',1.237,t,z+2.634,2.789,'la_paint')
        for s in (-1,1):
            u = t+s*1.786
            w.rod(self.trim,.218,u,z+2.543,1.172,u,z+2.781,.032,METAL)
            w.box(self.trim,.392,t+s*1.426,z+1.274,.081,.173,2.568,'lg_Dark wood')
            self.planter(w,.841,t+s*1.703)
        # Separate brick path at the outer end of the v030 access bridge.
        path = Wall((-511.5,-1402.1),(-515.143,-1399.118))
        self.brick_link(path.o.xy,path.p(0.,path.w,0.).xy,2.147)
        seat = Wall(path.p(1.569,.361,0.).xy,path.p(1.569,2.389,0.).xy)
        z = self.ground(seat.p(0.,1.,0.).xy)
        seat.box(self.body,0.,1.011,z+.337,.448,2.003,.084,WOOD)
        for s in (-1,1):
            a = 1.011+s*.886
            for d in (-.212,.212):
                seat.box(self.body,d,a,z+.206,.097,.102,.534,WOOD)
            seat.box(self.trim,.228,a,z+.668,.075,.098,.641,WOOD)
            seat.box(self.trim,.021,a,z+.623,.598,.109,.069,'la_oak')
            seat.box(self.trim,-.198,a,z+.48,.066,.078,.253,WOOD)
        for j in range(6):
            seat.box(self.trim,-.231+j*.09,1.011,z+.409,.082,2.003,.061,'la_oak')
        for i in range(16):
            seat.box(self.trim,.231,.225+i*.104,z+.632,.068,.091,.423,'la_oak')
        seat.box(self.trim,.225,1.011,z+.876,.092,2.047,.124,WOOD)
        self.planter(path,1.593,2.872)
        self.border(path.p(-1.686,.416,0.).xy,path.p(-1.686,2.849,0.).xy,.689,.583)
        self.hedge(w.p(1.181,t-4.282,0.).xy,w.p(1.181,t-2.286,0.).xy,1.052,.421)

    def bridge(self):
        origin,end = (-544.79817,-1383.03232),(-546.873,-1385.583)
        z = self.ground(end)+.058
        Gate.timber_bridge(self,origin,end,2.165,self.base,z)
        w = self.walls[7]
        d,u = opening(w,origin)
        self.text(w,'WC',.472,u,self.base+2.815,.289,'la_paint')
        for s in (-1,1):
            w.box(self.trim,.418,u+1.411*s,self.base+1.341,.092,.194,2.647,'lg_Forest')
            self.border(w.p(.839,u+1.987*s,0.).xy,w.p(2.802,u+1.987*s,0.).xy,.659,.726)
        self.brick_link((-550.121,-1383.083),(-543.072,-1388.962),2.003)

    def ramp(self):
        w = Wall((-309.951,-1605.01),(-313.843,-1605.831))
        for s in (-1,1):
            for i in range(8):
                a,b = w.w*i/8,w.w*(i+1)/8
                za,zb = 75.988+.83*i/8,75.988+.83*(i+1)/8
                d = s*.961
                foot = self.ground(w.p(d,(a+b)/2,0.).xy)-.483
                lo = min(foot,za-.438)
                w.box(self.body,d,(a+b)/2,(lo+za)/2+.047,.221,b-a+.003,za-lo+.094,STONE)
                pts = [w.p(d+v,t,h+.132) for v,t,h in ((-.123,a,za),(.123,a,za),
                                                       (.123,b,zb),(-.123,b,zb))]
                slope(self.trim,pts,.107,PALE)
                if i%2==0:
                    w.rod(self.rail,d,a,za+.093,d,a,za+.928,.034,METAL)
            w.rod(self.rail,d,w.w,76.911,d,w.w,77.746,.034,METAL)
            w.rod(self.rail,d,-.117,76.891,d,w.w+.114,77.769,.039,SILVER,12)
        self.brick_link((-305.693,-1605.06),(-309.893,-1605.025),1.897)
        # Exposed joints under the eastern eave.
        east = self.walls[3]
        for k in range(12):
            t = .417+k*1.348
            east.rod(self.trim,.133,t,79.493,.783,t,80.172,.059,'lg_Dark wood',4)
            east.box(self.trim,.762,t,80.184,.187,.149,.138,'la_oak')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '399.9 | Botanical Garden · approach details', MODULE)
    col['sources'] = 'VBL10419 VBL10008 VBL10003, pedestrian 785 and 358, UBC Garden shop, June 2011 garden panoramas.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.materials['bg_guard'] = gm.materials['prom_guard']
    gm.meters['bg_guard'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.wing(house.rings[0])
        if code=='BOT1':
            house.shop()
        elif code=='BOT3':
            house.bridge()
        else:
            house.ramp()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('GardenBridge',(-550.327,-1387.273),(-544.382,-1382.481,73.315),22.009),
            ('GardenShopFront',(-511.733,-1402.427),(-504.715,-1406.967,73.829),21.679),
            ('BotanicRamp',(-307.482,-1601.362),(-314.117,-1605.256,77.989),21.591)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
