"""Birney Avenue and Wesbrook Mall. Mundell House and Nobel House."""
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

from ThunderbirdHomes_Mews import Place as Parent

MODULE = 'MundellMall'
VIEWS = ['MundellHouse','NobelHouse','MundellCorner']
SITES = {'NOBL': ('VBL10379',(459.04589,-2324.08016)),
         'MUNH': ('VBL10213',(356.94454,-1999.68211))}


class Place(Parent):


    def __init__(self, frame, grade, col, record):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = SITES[self.code]
        points = [inv @ Vector(p) for p in record['vertices']]
        edges = {a: b for a, b, c in record['faces'] if points[a].z == points[b].z < points[c].z}
        self.rings = []
        while edges:
            ring = []
            a = next(iter(edges))
            while a in edges:
                ring.append(points[a].xy.copy())
                a = edges.pop(a)
            self.rings.append(ring)
        self.base = self.ground(self.entry)+.039
        self.stats = dict(uid=uid, entry=[*self.entry, round(self.base, 4)], windows=0, doors=0,
                          bricks=0, balconies=0, gables=0, blocks=[],
                          original_cap_m=round(max(p.z for p in points), 4), roof_z_m=[], levels=[])
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def balcony(self,w,t,z,width,depth,milk):
        self.glass_balcony(w,t,z,width,depth)
        if milk:
            count = max(2,round(width/1.298))
            for i in range(count):
                v = t+width*((i+.5)/count-.5)
                w.box(self.rail,depth+.064,v,z+.533,.036,width/count-.042,.927,'mh_milk')
        for u in (t-width/2,t,t+width/2):
            w.box(self.rail,depth+.081,u,z+.576,.069,.067,1.182,DARK)
        for h in (.074,1.126):
            w.box(self.rail,depth+.083,t,z+h,.093,width+.082,.069,DARK)

    def terrace(self,x,y,z,span,depth,lattice):
        # Four piers, edge beams, raised skylights and open seating.
        for sign in (-1,1):
            for side in (-1,1):
                a,b = x+side*(span/2-.313),y+sign*(depth/2-.25)
                g = self.ground((a,b))
                self.body.box((a,b,(z+g)/2-.182),(.474,.519,z-g+.478),STONE if lattice else DARK)
            self.trim.box((x,y+sign*(depth*.5-.124),z-.21),(span,.326,.551),WOOD if lattice else DARK)
        self.roof.box((x,y,z),(span+.171,depth+.086,.215),METAL)
        for i in range(3):
            self.trim.box((x+(i-1)*1.628,y,z+.215),(1.413,depth*.525,.245),STONE)
            self.roof.box((x+(i-1)*1.628,y,z+.367),(1.333,depth*.512,.096),'la_glass2')
        if lattice:
            for i in range(18):
                self.trim.box((x+span*(i/17-.5),y,z+.032),(.119,depth+1.569,.178),WOOD)
        for i in range(2):
            for side in (-1,1):
                a,b = x+(i-.5)*3.311,y+side*1.185
                g = self.ground((a,b))
                self.body.box((a,b,g+.174),(2.493,.804,.482),DARK)
                self.trim.box((a,b,g+.428),(2.494,.818,.173),'mh_teal')
                self.trim.box((a,b+side*.342,g+.653),(2.487,.166,.554),'mh_teal')
                self.trim.box((a,b-side*.731,g+.353),(1.857,.623,.132),WOOD)
                self.body.box((a,b-side*.731,g+.142),(.332,.412,.389),DARK)

    def breezeway(self,head,high):
        w,v = self.walls[9],self.walls[29]
        a,b = 2.143,6.192
        p,q = w.p(0,a,0).xy,w.p(0,b,0).xy
        u0,u1 = sorted(opening(v,point)[1] for point in (p,q))
        for t,u in ((a,u1),(b,u0)):
            block = Wall(w.p(0,t,0.).xy,v.p(0,u,0.).xy)
            block.box(self.body,0,block.w/2,(self.toe+head)/2,.168,block.w+.116,head-self.toe,DARK)
        slope(self.body,[w.p(0,a,head),w.p(0,b,head),v.p(0,u0,head),v.p(0,u1,head)],.166,WOOD)
        self.walk('Mundell passage',w.p(12.44,(a+b)/2,0.).xy,w.p(-10.211,(a+b)/2,0.).xy,2.764)
        for d in (-.226,-1.947):
            w.box(self.body,d,b-.145,(self.toe+head)/2,.213,.206,head-self.toe,DARK)
        for i in range(4):
            u = b+1.957+i*.786
            g = self.ground(w.p(4.65,u,0.).xy)
            for v0 in (u-.236,u+.236):
                w.rod(self.rail,4.65,v0,g-.198,4.65,v0,g+.798,.032,SILVER)
            w.rod(self.rail,4.65,u-.236,g+.798,4.65,u+.236,g+.798,.032,SILVER)
        for edge in (w,v):
            panel(self.skin,edge,.085,0.,edge.w,head,high,'la_oak')
            for k in range(5):
                h = head+(high-head)*k/5
                self.aluminum_window(edge,edge.w*.522,h+.208,edge.w*(.819 if not k else .575),
                                      (high-head)/5-.412,6,True)
                edge.box(self.trim,.219,edge.w*.522,h+.184,.167,edge.w*.612,.275,DARK)
        return {9:[(a,b,head)],29:[(u0,u1,head)]}

    def home(self,mundell):
        self.wing(self.rings[0])
        high = self.base+20.613 if mundell else 93.145
        CampusHouse.lid(self,self.ring,high,6)
        cuts = self.breezeway(self.base+3.393,high) if mundell else {}
        if mundell:
            CampusHouse.lift(self,391.565,-2010.324,high,high+1.523,7.912,6.719)
            self.terrace(366.743,-2036.472,self.ground((366.743,-2036.472))+3.198,11.981,4.606,False)
        else:
            CampusHouse.lift(self,449.424,-2324.282,high,high+1.317,5.121,7.621)
        for j,w in enumerate(self.walls):
            t = w.w*.5
            z = self.ground(w.p(.098,t,0.).xy)+.048
            pitch = (high-z)/6
            entry = j==(7 if mundell else 56)
            gaps = cuts.get(j,[])
            if entry:
                d,u = opening(w,self.entry)
                u = min(w.w-1.415,max(1.415,u))
                ground = z if mundell else z+.723
                gaps.append(self.portal(w,min(-.487,d),u,ground,2.642,2.476,.011))
                self.canopy(w,u,ground+2.82,4.125,1.912)
                self.walk('Birney lobby' if mundell else 'Wesbrook lobby',
                          (356.61,-1993.6) if mundell else (464.85,-2324.96),
                          self.entry,2.421)
                if mundell:
                    w.box(self.body,2.392,u-1.946,z+.324,.314,1.438,.912,STONE)
                    w.box(self.entrywork,2.571,u-1.946,z+.589,.094,1.417,.492,DARK)
                    self.text(w,'6038',2.641,u-1.946,z+.591,.938,TRIM)
                else:
                    self.text(w,'3655',.295,u,ground+2.631,.752,TRIM)
                    w.box(self.body,.427,u,ground-.497,2.056,2.691,.989,STONE)
                    for i in range(5):
                        h = ground-(i+1)*.1446
                        w.box(self.body,1.612+i*.326,u,h-.376,.327,2.693,.754,STONE)
                    w.box(self.body,1.477,u-1.443,z+.375,3.154,.267,1.562,'la_Clay')
                    w.box(self.trim,1.477,u-1.443,z+1.167,3.173,.296,.092,PALE)
                    for i in range(4):
                        x = .412+.769*i
                        h = ground+.523-.616*max(0.,(x-1.248)/1.538)
                        w.box(self.rail,x,u+1.369,h,.748,.027,.955,'prom_guard')
                        w.box(self.rail,x,u+1.369,h+.504,.763,.071,.065,SILVER)
            material = (PALE if j in (3,4,15,20) else DARK) if mundell else 'tp_Silt'
            self.shell(w,z+.214,high,gaps,material)
            if j in cuts or w.w<1.341:
                continue
            if not mundell:
                panel(self.skin,w,.084,0.,w.w,z,z+2*pitch,'la_Clay')
                panel(self.skin,w,.085,0.,w.w,z+5*pitch,high,PALE)
            n = max(1,round(w.w/3.697))
            span = w.w/n
            for i in range(n):
                u = (i+.5)*span
                end = (i==0 or i==n-1) and n>=3
                deck = (i+j)%4==1 or end and mundell and j in (3,4,20)
                if deck and mundell:
                    panel(self.skin,w,.091,i*span,(i+1)*span,z,high,'la_oak')
                if not mundell and end:
                    w.box(self.trim,.381,i*span,z+pitch,.825,.566,2*pitch+.133,'la_Hearth')
                for k in range(6):
                    if not k and entry and any(a<(i+1)*span and b>i*span for a,b,_ in gaps):
                        continue
                    h = z+k*pitch
                    tall = deck or end and not mundell
                    self.aluminum_window(w,u,h+(.254 if tall else .691),span*(.83 if tall else .618),
                                         pitch-(.882 if tall else 1.576),2 if mundell else 3,tall)
                    if deck and k and span>2.026:
                        self.balcony(w,u,h+.018,span-.148,1.285,mundell)
                    elif mundell:
                        w.box(self.trim,.18,u,h+.527,.102,span*.621,.312,DARK)
                if mundell and not entry and n>3 and j in (3,4,20):
                    g = self.ground(w.p(1.692,u,0.).xy)
                    w.box(self.body,1.692,i*span,g+.481,.247,.213,1.281,STONE)
                    w.box(self.rail,1.692,u-.369,g+.538,.069,span-.915,1.062,'mh_milk')
                    w.box(self.rail,1.692,u-.369,g+1.117,.081,span-.901,.083,DARK)
            if mundell:
                for k in range(1,6):
                    w.box(self.trim,.095,t,z+k*pitch,.048,w.w,.026,METAL)
            else:
                for k in (2,5):
                    w.box(self.trim,.188,t,z+k*pitch,.417,w.w,.168,STONE)
                w.box(self.roof,.566,t,high-.193,1.482,w.w+.134,.18,WOOD)
                w.box(self.trim,1.24,t,high-.075,.211,w.w+.171,.241,DARK)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '371 | Mundell House and Nobel House', MODULE)
    col['sources'] = 'VBL10213 VBL10379, UBC Properties Trust, Village Gate Homes and Ventana Construction.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    gm.materials['prom_guard'] = bpy.data.materials['Bosque | Patio guard glass']
    gm.meters['prom_guard'] = 1.
    gm.materials['ws_water'] = bpy.data.materials.get('Village | Reflected sky',gm.materials['la_glass2'])
    gm.meters['ws_water'] = 1.
    gm.basic('mh_milk',(.565,.649,.679),.412,.185,'Mundell | Opal screen')
    gm.basic('mh_teal',(.024,.199,.227),.745,.083,'Mundell | Patio fabric')
    gm.meters['mh_milk'] = gm.meters['mh_teal'] = 1.
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Place(frame, grade, col, record)
        house.home(code=='MUNH')
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name,eye,target,lens in [
            ('MundellHouse',(352.113,-1984.916),(353.219,-2007.221,90.216),23.089),
            ('NobelHouse',(479.257,-2322.792),(458.906,-2324.317,80.432),23.545),
            ('MundellCorner',(418.419,-1980.416),(402.973,-1997.271,89.642),21.338)]:
        camera(col,name,(*eye,house.ground(eye)+1.633),target,lens).parent = frame
    bpy.context.view_layer.update()
    return report
