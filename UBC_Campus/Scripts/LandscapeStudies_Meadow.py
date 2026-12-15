"""Summer pollinator meadows, University Boulevard and Main Mall.

See Documentation/Research/LandscapeStudies_Meadow.md for sources.
All polygon coordinates are UBC Vancouver GIS in the local Garden frame.
"""
from math import cos, sin, tau, floor
from random import Random

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
from Mall_North import _mesh

MODULE = "MeadowMall"
VIEWS = ("PiperBloom", "PoleBloom")
UP = Vector((0,0,1))

# UBCV landscape_soft, LS_CLASS = Meadow. OBJECTID 1409 also has a hole
# for the gravel ring represented by the exclusion around its centre below.
BEDS = {
    2463: [(-21.6379,-286.9581),(-35.1027,-273.3881),(-59.1684,-273.4198),
           (-59.1538,-287.0650)],
    2480: [(-15.0774,-274.4709),(-15.0765,-273.3108),(-31.1520,-273.3641),
           (-23.7278,-280.7399),(-21.8037,-278.6172),(-21.8037,-276.6990),
           (-15.7447,-276.6990),(-15.7448,-282.2156),(-17.9804,-282.2156),
           (-20.6395,-279.7549),(-22.5664,-281.8935),(-17.4047,-287.0217),
           (-14.1904,-287.0152),(-14.1850,-274.4727)],
    1409: [(-71.1925,-876.3662),(-83.4573,-861.0152),(-85.1478,-862.5310),
           (-85.0882,-889.9051),(-71.1809,-889.9195)],
    1432: [(-71.2845,-872.8225),(-71.3330,-851.8646),(-76.5158,-855.8567),
           (-76.3854,-858.3123),(-79.6984,-858.3085),(-81.7521,-859.8917)],
    1475: [(-71.3401,-848.8640),(-71.3605,-826.9380),(-85.1701,-826.9526),
           (-85.1627,-855.6964),(-83.3790,-857.9779)],
}
GREENS = [( .086,.141,.038),(.061,.125,.024),(.044,.106,.012),(.131,.181,.039)]
STRAW = [(.235,.193,.074),(.189,.138,.043),(.306,.247,.116)]
PINKS = [(.69,.139,.347),(.79,.316,.516),(.46,.085,.226),(.78,.371,.431)]
PALE = [(.677,.498,.23),(.625,.638,.524),(.75,.581,.526)]


def allowed(oid, x, y):
    """Keep the entire canopy back at least 25 cm from paths, steps and gravel."""
    if oid == 1409 and (x+77.85)**2+(y+882.04)**2 < 3.34**2:
        return False
    polygon = BEDS[oid]
    a,b = polygon[-1]
    inside = False
    for c,d in polygon:
        u,v = c-a,d-b
        if (b > y) != (d > y) and x < a+u*(y-b)/v:
            inside = not inside
        t = min(1.,max(0.,((x-a)*u+(y-b)*v)/(u*u+v*v)))
        if (x-a-t*u)**2+(y-b-t*v)**2 < .505**2:
            return False
        a,b = c,d
    return inside


def direction(angle):
    return Vector((cos(angle),sin(angle),0))


class Patch:
    def __init__(self):
        self.xyz, self.tri, self.rgb = [],[],[]
        self.heads = self.flowers = self.blades = 0

    def add(self, points, faces, rgb, values):
        start = len(self.xyz)
        self.xyz.extend(points)
        self.tri.extend(tuple(start+i for i in face) for face in faces)
        self.rgb.extend((rgb[0]*s,rgb[1]*s,rgb[2]*s) for s in values)

    def tuft(self, root, rng, scale, lean, dry):
        """Darker swards beneath the stalks, some cured stems and a common breeze."""
        hue = rng.choice(GREENS)
        angle = rng.random()*tau
        for i in range(rng.randint(7,11)):
            angle += rng.uniform(2.,2.87)
            d = direction(angle)
            w = direction(angle+1.57+rng.uniform(-.46,.46))*rng.uniform(.0034,.009)
            base = root+d*rng.uniform(.005,.045)
            h = scale*rng.uniform(.159,.392)
            end = base+d*rng.uniform(.042,.138)+UP*h+lean
            middle = base.lerp(end,.39)+UP*h*.29
            color = rng.choice(STRAW) if rng.random() < dry else hue
            self.add([base-w,base+w,middle-w*.75,middle+w*.75,end],
                     [(0,2,1),(1,2,3),(2,4,3)],color,[.24,.33,.78,1.04,rng.uniform(.9,1.58)])
            self.blades += 1

    def stalk(self, root, rng, scale, lean, colors):
        angle = rng.random()*tau
        end = root+UP*scale*rng.uniform(.394,.582)+direction(angle)*rng.uniform(.01,.109)+lean
        stem = rng.choice(GREENS if colors else STRAW)
        width = .00195 if colors else .00130
        for a in (angle,angle+1.57):
            w = direction(a)*width
            self.add([root-w,root+w,end-w*.64,end+w*.64],[(0,1,2),(1,3,2)],
                     stem,[.27,.39,.94,1.25])
        if not colors:
            # Tapered seed heads lean from the tips of the straw.
            self.heads += 1
            tip = end+(end-root)*rng.uniform(.114,.243)+lean*.47
            ridge = end.lerp(tip,.37)
            for a in (angle,angle+1.57):
                w = direction(a)*rng.uniform(.0035,.0083)
                self.add([end,ridge-w,tip,ridge+w],[(0,1,2),(2,3,0)],stem,[.71,1.12,1.52,1.05])
            return
        self.flowers += 1
        for t in (.42,.58,.71,.87):
            angle += 2.4
            mid = root.lerp(end,t)
            axis = direction(angle)*rng.uniform(.029,.058)+UP*.024
            side = direction(angle+1.57)*.003
            self.add([mid,mid+axis*.36-side,mid+axis,mid+axis*.36+side],
                     [(0,1,2),(0,2,3)],stem,[.54,.79,1.25,.95])
        # Four concave petals with dark throats and asymmetric pale rims.
        color = rng.choice(colors)
        size = rng.uniform(.021,.035)
        north = (UP+direction(angle)*rng.uniform(.12,.94)).normalized()
        u = north.orthogonal().normalized()
        v = north.cross(u)
        for i in range(4):
            a = angle+i*tau/4
            d = (u*cos(a)+v*sin(a))*size
            w = north.cross(d)*.491
            lip = end+d*.73+north*size*rng.uniform(.3,.6)
            tip = lip+.23*d
            core = end+.44*d+north*size*.047
            self.add([end,lip-w,core,tip,lip+w],[(0,1,2),(2,1,3),(2,3,4),(0,2,4)],
                     color,[.44,.93,.35,rng.uniform(1.08,1.26),1.13])
        self.add([end+u*.004,end+v*.004,end-u*.004,end+north*.012],
                 [(0,1,3),(1,2,3),(2,0,3)],(.63,.41,.053),[.75,.94,.76,1.31])

    def emit(self, col, frame, oid, index):
        obj = _mesh(col,frame,"Meadow",np.asarray(self.xyz),np.asarray(self.tri,"i"),
                    "Wells | Summer foliage",{"Patina":np.asarray(self.rgb)})
        obj.name = obj.data.name = f"Meadow | {oid} · {index}"
        obj["ground_source"] = f"UBCV landscape_soft OBJECTID {oid} · LS_CLASS Meadow"
        assert not obj.data.validate()


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    col = group(scene,"103 | Main Mall and University Boulevard · meadow",MODULE)
    col["reference"] = "UBCV landscape_soft. UBC Planning, From Lawns to Living Ecosystems."
    grade = Grade(scene)
    garden = frame.matrix_world.copy()
    report = dict(beds={},triangles=0,meshes=0,cameras=list(VIEWS))
    for oid,ring in BEDS.items():
        rng = Random(27001+oid)
        sections = {}
        x0,y0 = np.min(ring,axis=0)
        x1,y1 = np.max(ring,axis=0)
        southern = oid < 2000
        count = 0
        for i in range(round((x1-x0)*(y1-y0)*11.6)):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            if not allowed(oid,x,y):
                continue
            # Different length scales for patch density, height, bloom and drying.
            vigor = .5+.22*sin(.82*x+.39*y)+.18*cos(1.8*y-.41*x)+.10*sin(3.81*x-2.61*y)
            if rng.random() > .37+.61*vigor:
                continue
            p = Vector((x,y,0))
            z,kind,n = grade.hit(*(garden@p).xy)
            if kind != 5 or n < .93:
                continue
            p.z = z-.015
            key = (floor((x-x0)/10),floor((y-y0)/10))
            if key not in sections:
                sections[key] = Patch()
            part = sections[key]
            lean = direction(.75*sin(.49*x+.86*y))*rng.uniform(.006,.055)
            size = rng.uniform(.77,1.15)*(.71+.45*vigor)
            dry = .19+.105*cos(1.93*x+.77*y)
            part.tuft(p,rng,size,lean,dry)
            bloom = .50+.31*cos(.86*x-.41*y)+.18*sin(2.81*x+1.92*y)
            if rng.random() < bloom*(.66 if southern else .41):
                colors = PINKS if southern or rng.random()<.43 else PALE
                part.stalk(p,rng,size,lean,colors)
            elif rng.random() < .57:
                part.stalk(p,rng,size,lean,None)
            count += 1
        assert count and sections
        summary = dict(tufts=count,blades=0,flowers=0,heads=0,triangles=0)
        for j,part in enumerate(sections.values()):
            part.emit(col,frame,oid,j)
            for field in ("blades","flowers","heads"):
                summary[field] += getattr(part,field)
            summary["triangles"] += len(part.tri)
        report["beds"][str(oid)] = summary
        report["triangles"] += summary["triangles"]
        report["meshes"] += len(sections)
    for name,x,y,aim,lens in (
            (VIEWS[0],-48.,-288.3,(-55.21,-282.64,91.90),26.3),
            (VIEWS[1],-70.,-888.,(-76.,-879.5,93.86),23.8)):
        height,kind,_ = grade.hit(*(garden@Vector((x,y,0))).xy)
        assert kind == 17 and name not in scene.objects
        camera(col,name,(x,y,height+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    return report
