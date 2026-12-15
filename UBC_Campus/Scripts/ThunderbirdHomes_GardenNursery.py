"""Botanical Garden. Propagation frames beside the workshop."""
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

MODULE = 'GardenNurseryMall'
VIEWS = ['GardenPropagation','GardenFrames','GardenWorkshop']
SITES = {'BOT6': ('VBL10005',(-269.709,-1443.913))}


class Place(Parent):


    def __init__(self,frame,grade,col,record):
        super().__init__(frame,grade,col,record,SITES)

    # UBC landscape_hard, observed rectangular pads. Coordinates ordered around
    # each slab from the southeast corner to preserve both slightly skewed ends.
    slabs = {
        3549: ((-271.91,-1427.38),(-270.91,-1421.51),(-283.27,-1419.53),(-284.29,-1425.53)),
        3550: ((-270.83,-1421.05),(-269.52,-1413.36),(-281.89,-1411.40),(-283.21,-1419.17))
    }

    def foundation(self,loop):
        high = max(self.ground(a) for a in loop)+.073
        for a,b in zip(loop,loop[1:]+loop[:1]):
            w = Wall(a,b)
            n = ceil(w.w/1.93)
            for j in range(n):
                u = (j+.5)*w.w/n
                g = self.ground(w.p(0.,u,0.).xy)-.296
                w.box(self.body,-.092,u,(g+high)/2-.053,.183,w.w/n+.002,high-g-.106,STONE)
                w.box(self.trim,-.063,u,high-.173,.149,w.w/n-.009,.063,'lg_Cinder')
        slope(self.body,[(*a,high) for a in loop],.128,PALE)
        return high

    def portal_frame(self,w,z,height,opening_width):
        mid = w.w/2
        for s in (-1,1):
            v = mid+s*opening_width/2
            w.box(self.trim,.067,v,z+height/2,.094,.073,height+.014,SILVER)
            w.box(self.trim,.078,v,z+.163,.133,.128,.286,METAL)
            for i in range(3):
                w.box(self.trim,.122,v,z+.361+.624*i,.047,.126,.073,DARK)
            w.box(self.entrywork,.084,mid+s*.038,z+height/2,.066,.057,height,SILVER)
            w.rod(self.trim,.173,mid+s*.113,z+.794,.173,mid+s*.113,z+1.153,.016,METAL,8)
            for h in (.797,1.153):
                w.rod(self.trim,.103,mid+s*.113,z+h,.173,mid+s*.113,z+h,.017,METAL,8)
        for h in (.146,height*.43,height-.063):
            w.box(self.trim,.088,mid,z+h,.084,opening_width,.093,SILVER)
        w.box(self.trim,.105,mid,z+height+.054,.126,opening_width+.414,.113,METAL)
        w.box(self.trim,.159,mid,z+height+.113,.176,opening_width+.516,.049,PALE)
        w.box(self.skin,.042,mid,z+.613,.052,opening_width-.055,1.074,'nursery_shade')
        w.box(self.glazing,.039,mid,z+height*.697,.018,opening_width-.061,height*.556,'prom_guard')
        # Gauge the outer sill at the high, eastern edge of the level pad.
        w.box(self.paths,.148,mid,z-.091,.478,opening_width+.243,.178,STONE)
        self.grating(w,.534,mid,opening_width+.119)

    def tunnel(self,index):
        loop = self.slabs[index]
        south,east,north,west = map(Vector,loop)
        axis = Wall((north+west)*.5,(south+east)*.5)
        half = min((south-east).length,(north-west).length)/2-.164
        z = self.foundation(loop)
        rise = 2.392 if index==3549 else 3.052
        rail = .524 if index==3549 else .781
        film = 'nursery_film'
        n = 18
        sec = [(-half,.11)]+[(-half*cos(i*tau/(2*n)),rail+(rise-rail)*sin(i*tau/(2*n)))
                              for i in range(n+1)]+[(half,.11)]
        a,b = .156,axis.w-.159
        segments = 10 if index==3549 else 12
        # The broad translucent roof is split at each curved steel rib.
        for j in range(segments+1):
            u = a+(b-a)*j/segments
            for k,((d,h),(e,l)) in enumerate(zip(sec,sec[1:])):
                axis.rod(self.trim,d,u,z+h,e,u,z+l,.031,SILVER,7)
                if j==segments:
                    continue
                v = a+(b-a)*(j+1)/segments
                mat = 'nursery_shade' if k in (0,n+1) else film
                pts = [axis.p(d,u,z+h),axis.p(e,u,z+l),axis.p(e,v,z+l),axis.p(d,v,z+h)]
                patch(self.body,pts,mat)
                if j in (1,segments-2) and 3<k<n-1:
                    axis.rod(self.trim,d,u+.082,z+h+.013,e,u+.082,z+l+.013,.013,PALE,5)
            if not j%2:
                for d in (-half,half):
                    axis.box(self.trim,d,u,z+.153,.093,.125,.281,METAL)
        for d,h in (sec[0],sec[1],sec[5],sec[10],sec[-6],sec[-2],sec[-1]):
            axis.rod(self.trim,d,a,z+h,d,b,z+h,.047,SILVER,8)
        for side in (-1,1):
            axis.box(self.body,side*half,(a+b)/2,z+.108,.111,b-a,.229,STONE)
        for side,t in ((-1,a),(1,b)):
            # Each end is closed by individual vertical panels following the arch.
            for k in range(1,len(sec)-2):
                d,h = sec[k]
                e,l = sec[k+1]
                corners = [axis.p(d,t,z),axis.p(e,t,z),axis.p(e,t,z+l),axis.p(d,t,z+h)]
                patch(self.body,corners if side<0 else corners[::-1],film)
                if k in (4,7,10,13,16):
                    axis.rod(self.trim,d,t,z,d,t,z+h,.034,SILVER)
            end = Wall(axis.p(side*half,t,0.).xy,axis.p(-side*half,t,0.).xy)
            end.box(self.trim,.024,half,z+.162,.119,end.w,.268,STONE)
            if side>0:
                self.portal_frame(end,z,2.025 if index==3549 else 2.213,1.628)
            else:
                end.box(self.trim,.073,half,z+1.298,.119,1.307,.876,DARK)
                for i in range(10):
                    end.box(self.trim,.157,half,z+.962+.076*i,.111,1.204,.047,SILVER)
        self.stats.setdefault('frames',[]).append([index,z,round(axis.w,3),round(2*half,3),z+rise])

    def east(self):
        # Short threshold approaches stop at the edge of the service apron.
        for index in (3549,3550):
            a,b,c,d = self.slabs[index]
            end = Wall(a,b)
            mid = end.w/2
            base = max(self.ground(p) for p in self.slabs[index])+.073
            for sign in (-1,1):
                v = mid+sign*(mid-.337)
                end.box(self.trim,-.113,v,base+.429,.169,.155,.857,STONE)
                end.rod(self.trim,-.041,v,base+.331,-.041,v,base+1.211,.033,SILVER)
                end.rod(self.trim,-.041,v,base+1.211,-.226,v,base+1.372,.033,SILVER)
                end.box(self.trim,.113,v,base+.753,.082,.187,.343,METAL)
                for j in range(3):
                    end.box(self.trim,.158,v,base+.691+j*.065,.037,.127,.037,DARK)
            for j in range(5):
                pts = []
                for fraction,step in ((1,j),(1,j+1),(-1,j+1),(-1,j)):
                    p = end.p(.204+.399*step,mid+.942*fraction,0.)
                    p.z = (base-.019)*(1.-step/5)+(self.ground(p.xy)+.047)*step/5
                    pts.append(p)
                slope(self.paths,pts,.126,'la_Paver')

    def glasshouse(self):
        # Immediately east of the workshop. Dimensions follow the oblique and
        # OSM way 98830554. Source attribution in ThunderbirdHomes_GardenNursery.
        loop = ((-265.99,-1440.47),(-262.95,-1440.47),(-262.97,-1431.34),(-266.01,-1431.35))
        z = self.foundation(loop)
        w = Wall((-264.47,-1440.47),(-264.49,-1431.345))
        eave,peak = z+1.934,z+2.568
        half = 1.474
        for s in (-1,1):
            d = s*half
            w.box(self.body,d,w.w*.5,z+.186,.088,w.w,.372,STONE)
            w.box(self.trim,d,w.w*.5,eave,.091,w.w+.069,.082,METAL)
            w.box(self.trim,d+s*.052,w.w*.5,eave-.076,.104,w.w+.118,.067,SILVER)
            for j in range(7):
                u = w.w*j/6
                w.rod(self.trim,d,u,z+.344,d,u,eave,.033,METAL,6)
                w.rod(self.trim,d+s*.076,u,eave-.013,0.,u,peak+.013,.034,METAL,6)
                if j==6:
                    continue
                v = w.w*(j+1)/6
                m = 'nursery_film' if j in (0,5) else 'nursery_mint'
                w.box(self.body,d,(u+v)/2,z+1.142,.028,v-u-.021,1.571,m)
                slope(self.body,[w.p(d+s*.077,u,eave-.028),w.p(d+s*.077,v,eave-.028),
                                 w.p(0.,v,peak),w.p(0.,u,peak)],.024,m)
                w.rod(self.trim,d+s*.025,u,z+.914,d+s*.025,v,z+.914,.024,DARK,6)
                if j in (0,5):
                    w.rod(self.trim,d+s*.024,u,z+.352,d+s*.024,v,eave,.016,SILVER,6)
        w.box(self.trim,0.,w.w*.5,peak,.123,w.w+.153,.096,SILVER)
        for s in (-1,1):
            v = w.w if s==1 else 0.
            end = Wall(w.p(s*half,v,0.).xy,w.p(-s*half,v,0.).xy)
            panel(self.body,end,0.,0.,end.w,z,eave,'nursery_film')
            patch(self.body,[end.p(0.,0.,eave),end.p(0.,end.w,eave),
                             end.p(0.,end.w/2,peak)],'nursery_film')
            end.box(self.trim,.027,half,eave,.081,end.w,.079,METAL)
            if s==1:
                self.portal_frame(end,z,1.989,1.151)
            else:
                for i in range(1,4):
                    end.box(self.trim,.027,end.w*i/4,z+.965,.075,.064,1.931,METAL)
                for i in range(6):
                    end.box(self.trim,.081,half,z+1.376+i*.076,.113,.891,.043,PALE)
        self.hedge((-262.348,-1439.953),(-262.371,-1431.788),.822,.282)
        self.stats['east_glasshouse'] = dict(way=98830554,base=z,peak=peak)

    def workshop(self):
        self.wing(self.rings[0])
        w = self.walls[2]
        # Flashing, timber screen at the eave and two rain leaders clear
        # of the three existing service doors on the workshop elevation.
        for i in range(28):
            u = w.w*(i+.5)/28
            w.box(self.trim,.116,u,80.581,.385,.073,.157,WOOD)
        w.box(self.trim,.329,w.w/2,80.698,.151,w.w+.514,.127,SILVER)
        for s in (-1,1):
            u = .361 if s==-1 else w.w-.307
            h = self.ground(w.p(.182,u,0.).xy)
            w.rod(self.trim,.284,u,80.648,.179,u,80.483,.052,METAL)
            w.rod(self.trim,.179,u,80.483,.179,u,h+.25,.052,METAL)
            w.rod(self.trim,.179,u,h+.25,.366,u,h+.136,.052,METAL)
            for v in (h+.601,80.279):
                w.box(self.trim,.164,u,v,.168,.139,.061,SILVER)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '400.1 | Garden workshop · nursery houses', MODULE)
    col['sources'] = 'VBL10005, UBC landscape_hard 3549 and 3550, 2 m surface model, Garden oblique and OSM 98830554 © OpenStreetMap contributors, ODbL 1.0.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('nursery_shade',(.238,.349,.296),.547,.082,'Garden nursery | Skirt')
    for key,color,label in [('nursery_mint',(.361,.536,.467),'Mint film'),
                            ('nursery_film',(.607,.691,.643),'White film')]:
        mat,shader = gm.basic(key,color,.388,.091,'Garden nursery | '+label)
        trans = shader.inputs.get('Transmission Weight')
        if trans is not None:
            trans.default_value = .187
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.tunnel(3549)
        house.tunnel(3550)
        house.east()
        house.glasshouse()
        house.workshop()
        house.finish(MODULE)
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('GardenPropagation',(-265.237,-1428.952),(-273.963,-1423.596,78.726),21.548),
            ('GardenFrames',(-287.063,-1411.258),(-278.689,-1419.151,78.863),20.449),
            ('GardenWorkshop',(-261.114,-1447.862),(-267.372,-1439.213,79.286),21.066)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
