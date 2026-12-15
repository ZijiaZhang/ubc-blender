"""Exterior understory on Engineering Road and Stores Road. Garden coordinates.

See Documentation/Research/LandscapeStudies_Engineering.md. The TIN determines
where a bed survives next to paving, lawns and the raised tree court.
"""
from math import sin, cos, atan2, tau
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Mall_North import _mesh

MODULE = "EngineeringBeds"
VIEWS = ("StudentGarden", "ForwardGarden")
UP = Vector((0.,0.,1.))

# Local limits crop long source beds before the existing v017 shrub rows.
# Bed 1761 abuts the sign and a separate lawn island (UBC 11361).
BEDS = {
    1761: (-188.0,-603.33,-172.36,-587.57),
    1846: (-164.85,-597.88,-142.37,-591.51),
    1878: (8.60,-22.34,10.85,-4.44),
    1909: (11.33,.44,12.76,11.50),
    1924: (-19.50,13.68,-13.52,24.8),
}
ESC_BEDS = {1878,1909,1924}
DESIGN_PAVING = [(106.58,-687.08,110.17,-670.04),(78.70,-692.73,100.17,-691.04)]


def inside_boxes(graph, plane, bounds, x, y):
    """Build an artist-editable local XY selection on the root points."""
    def node(kind, u, v, op=None):
        item = graph.nodes.new(kind)
        item.location = x+u, y+v
        if op:
            item.operation = op
        return item

    link = graph.links.new
    pos = node("GeometryNodeInputPosition",0,0)
    rot = node("ShaderNodeVectorRotate",185,0)
    rot.rotation_type = "Z_AXIS"
    rot.inputs["Angle"].default_value = -atan2(plane[1][0],plane[0][0])
    local = node("ShaderNodeVectorMath",5,-150,"SUBTRACT")
    link(pos.outputs["Position"],local.inputs[0])
    local.inputs[1].default_value = plane.translation
    link(local.outputs[0],rot.inputs["Vector"])
    split = node("ShaderNodeSeparateXYZ",375,0)
    link(rot.outputs[0],split.inputs[0])
    union = None
    for j,(x0,y0,x1,y1) in enumerate(bounds):
        row = -560*j
        tests = []
        for i,value in enumerate((x0,y0,x1,y1)):
            test = node("ShaderNodeMath",570,row-i*132,"LESS_THAN" if i>=2 else "GREATER_THAN")
            link(split.outputs[i%2],test.inputs[0])
            test.inputs[1].default_value = value
            tests.append(test.outputs[0])
        def combine(a,b,u,v,op):
            result = node("FunctionNodeBooleanMath",u,row+v,op)
            link(a,result.inputs[0])
            link(b,result.inputs[1])
            return result.outputs[0]
        first = combine(tests[0],tests[1],770,-40,"AND")
        second = combine(tests[2],tests[3],770,-290,"AND")
        box = combine(first,second,950,-130,"AND")
        union = box if union is None else combine(union,box,1140,-130,"OR")
    return union


def exclusions(scene, garden, entrance):
    """Localize two instance selectors while sharing the original scatter meshes."""
    grass = "Planting | Fine grass"
    beds = "Planting | Shrubs and low planting"
    old, = [c for c in scene.collection.children if grass in c.objects and beds in c.objects]
    current = old.copy()
    scene.collection.children.unlink(old)
    scene.collection.children.link(current)
    total = 0
    for name in (grass,beds):
        source = current.objects[name]
        assert source.library and source.matrix_world == Matrix.Identity(4)
        obj = source.copy()
        obj.name = name
        current.objects.unlink(source)
        current.objects.link(obj)
        graph = source.modifiers[0].node_group.copy()
        obj.modifiers[0].node_group = graph
        graph.name = "Engineering | "+name.split(" | ")[1]
        if name == grass:
            # Trim under the ESC court, stair and timber platform.
            # The paved court lies over an old class 0 strip near the portal.
            student = inside_boxes(graph,entrance,[
                (-10.95,-15.99,3.24,.27),(2.90,-2.53,11.13,-.81),
                (3.22,-12.84,8.16,-4.37)],-1440,-3000)
            # EDC east bench apron and south atrium paving, in Garden space.
            campus = inside_boxes(graph,garden,DESIGN_PAVING,-1440,-4880)
        else:
            campus = inside_boxes(graph,garden,DESIGN_PAVING+
                                  [BEDS[k] for k in BEDS if k not in ESC_BEDS],-1440,-3000)
            student = inside_boxes(graph,entrance,[BEDS[k] for k in BEDS if k in ESC_BEDS],-1440,-5360)
        either = graph.nodes.new("FunctionNodeBooleanMath")
        either.operation = "OR"
        either.location = (-45,-3510)
        graph.links.new(campus,either.inputs[0])
        graph.links.new(student,either.inputs[1])
        cut = either.outputs[0]
        keep = graph.nodes.new("FunctionNodeBooleanMath")
        keep.operation = "NOT"
        keep.label = "Retain sites outside the engineering study"
        keep.location = (154,-3300)
        graph.links.new(cut,keep.inputs[0])
        for n in list(graph.nodes):
            if n.bl_idname != "GeometryNodeInstanceOnPoints":
                continue
            selection = n.inputs["Selection"]
            gate = graph.nodes.new("FunctionNodeBooleanMath")
            gate.operation = "AND"
            gate.location = (n.location.x-160,n.location.y-350)
            if selection.links:
                graph.links.new(selection.links[0].from_socket,gate.inputs[0])
            else:
                gate.inputs[0].default_value = selection.default_value
            graph.links.new(keep.outputs[0],gate.inputs[1])
            graph.links.new(gate.outputs[0],selection)
            total += 1
    bpy.context.view_layer.update()
    assert all(scene.objects[name].library is None for name in (grass,beds))
    assert total >= 3
    return total


class Understory:
    """Model stems, longitudinally folded leaves and arching blades as solids or ribbons."""
    def __init__(self, seed):
        self.rng = Random(seed)
        self.points, self.faces, self.color = [], [], []
        self.blades = self.shoots = self.leaves = 0

    def part(self, points, faces, rgb, shades):
        base = len(self.points)
        self.points.extend(points)
        self.faces.extend(tuple(base+j for j in f) for f in faces)
        self.color.extend((rgb[0]*k,rgb[1]*k,rgb[2]*k) for k in shades)

    def shoot(self, p, h, radius, rgb):
        rng = self.rng
        self.shoots += 1
        a = rng.random()*tau
        spread = Vector((cos(a),sin(a),0))*radius*rng.uniform(.28,1.)
        tip = p+spread+UP*h*rng.uniform(.69,1.16)
        mid = p.lerp(tip,.41)-spread*.13
        pts,faces = [],[]
        for j,(base,w) in enumerate(((p,.009),(mid,.006),(tip,.002))):
            for i in range(4):
                pts.append(base + Vector((cos(a+i*tau/4),sin(a+i*tau/4),0))*w)
                if j < 2:
                    u,v = 4*j+i,4*j+(i+1)%4
                    faces.extend([(u,v,v+4),(u,v+4,u+4)])
        self.part(pts,faces,(.068,.050,.024),[.45]*4+[.72]*4+[1.]*4)
        for j in range(10):
            base = mid.lerp(tip,(j+.4)*.10)
            a += 2.4+rng.uniform(-.26,.25)
            l = rng.uniform(.088,.179)*(.87+.24*h)
            d = Vector((cos(a),sin(a),rng.uniform(-.28,.58)))*l
            r = Vector((-sin(a),cos(a),rng.uniform(-.45,.45)))*l*rng.uniform(.16,.29)
            bend = rng.uniform(.009,.033)
            centre = base+d*.47+UP*bend
            edge = centre+UP*.006
            tip_leaf = base+d
            t = (.66+.04*j)*rng.uniform(.66,1.22)
            self.part([base,edge-r,centre,edge+r,tip_leaf],
                      [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],rgb,
                      [.47*t,.89*t,.69*t,1.16*t,1.29*t])
            self.leaves += 1

    def sedge(self, p, h, dry):
        rng = self.rng
        for i in range(rng.randint(14,24)):
            a = i*2.4+rng.random()
            d = Vector((cos(a),sin(a),0))
            root = p+d*rng.uniform(.006,.042)
            length = h*rng.uniform(.68,1.12)
            end = root+d*length*rng.uniform(.37,.93)+UP*length*rng.uniform(.24,.98)
            mid = root.lerp(end,.46)+UP*length*rng.uniform(.19,.43)
            w = Vector((-d.y,d.x,rng.uniform(-.52,.52)))*rng.uniform(.004,.012)
            color = (.211,.156,.053) if rng.random()<dry else rng.choice([
                (.074,.138,.036),(.044,.093,.023),(.129,.164,.042)])
            self.part([root-w,root+w,mid-w,mid+w,end],[(0,2,1),(1,2,3),(2,4,3)],
                      color,[.27,.29,.84,1.19,rng.uniform(.94,1.56)])
            self.blades += 1

    def finish(self,col,frame,oid):
        ob = _mesh(col,frame,"Engineering bed",np.asarray(self.points),np.asarray(self.faces,"i"),
                   "Wells | Summer foliage",{"Patina":np.asarray(self.color)})
        ob.name = ob.data.name = f"Engineering | Understory {oid}"
        ob["ground_source"] = f"UBCV landscape_soft OBJECTID {oid}, evaluated TIN class 6"
        assert not ob.data.validate()


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    garden = frame.matrix_world.copy()
    original, = [o for o in scene.objects if o.name.startswith("BLD_ESC_")]
    local = garden.inverted() @ original.matrix_world
    edge = local @ original.data.vertices[16].co - local @ original.data.vertices[2].co
    angle = atan2(edge.y,edge.x)
    assert abs(angle-.003657)<.00001
    esc = Matrix.Translation((9.874519,-672.443769,0.)) @ Matrix.Rotation(angle,4,"Z")
    col = group(scene,"101 | Engineering · arrival planting",MODULE)
    col["source"] = "UBCV landscape_soft 1761,1846,1878,1909,1924. UBC Planning ESCC and MTRL."
    report = {"selector_gates":exclusions(scene,garden,garden@esc),"cameras":list(VIEWS),"beds":{}}
    grade = Grade(scene)
    inv = garden.inverted()
    trunks = [(inv@o.matrix_world.translation).xy.copy() for o in scene.objects
              if "tree_id" in o and 70 < o.matrix_world.translation.x < 400
              and -650 < o.matrix_world.translation.y < -475]
    for oid,(x0,y0,x1,y1) in BEDS.items():
        study = Understory(1904+oid)
        rng = study.rng
        occupied = []
        shrubs = herbs = 0
        space = .80 if oid in (1761,1846,1924) else .62
        def ground(x,y,radius):
            if not (x0+radius < x < x1-radius and y0+radius < y < y1-radius):
                return
            pt = Vector((x,y,0))
            if oid in ESC_BEDS:
                pt = esc@pt
            if any((t-pt.xy).length < .25+radius for t in trunks):
                return
            if oid == 1761:
                if abs(x+173.644)<1.01+radius and abs(y+597.251)<.27+radius:
                    return
                if (x+173.791)**2+(y+601.828)**2 < (.17+radius)**2:
                    return
            for delta in ((0,0),(radius,0),(-radius,0),(0,radius),(0,-radius)):
                v = pt+Vector((*delta,0))
                z,m,slope = grade.hit(*(garden@v).xy)
                if m != 6 or slope < .78:
                    return
                if delta == (0,0):
                    pt.z = z-.021
            return pt

        for i in range(round(5*(x1-x0)*(y1-y0))):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            if any((x-u)**2+(y-v)**2<space*space for u,v in occupied):
                continue
            radius = rng.uniform(.244,.421) if oid in ESC_BEDS else rng.uniform(.30,.52)
            p = ground(x,y,radius)
            if p is None:
                continue
            occupied.append((x,y))
            shrubs += 1
            h = rng.uniform(.35,.83)
            if oid in ESC_BEDS:
                h *= .64
            if oid == 1761 and x > -176.:
                h *= .59
            rgb = rng.choice([(.039,.093,.030),(.067,.118,.019),(.061,.109,.033),
                              (.031,.068,.019),(.116,.093,.028)])
            for _ in range(rng.randint(7,11)):
                study.shoot(p,h,radius,rgb)
        for i in range(round(2.5*(x1-x0)*(y1-y0))):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            if any((x-u)**2+(y-v)**2<.19**2 for u,v in occupied):
                continue
            p = ground(x,y,.135)
            if p is not None:
                study.sedge(p,rng.uniform(.12,.348),rng.uniform(.03,.31))
                herbs += 1
        assert shrubs and herbs, oid
        study.finish(col,frame,oid)
        report["beds"][str(oid)] = dict(shrubs=shrubs,sedges=herbs,shoots=study.shoots,
                                        leaves=study.leaves,blades=study.blades,triangles=len(study.faces))
    for label,eye,aim,lens in [
            (VIEWS[0],esc@Vector((4.2,-18.7,0)),esc@Vector((6.4,-5.61,95.61)),22.8),
            (VIEWS[1],Vector((-173.,-587.1,0)),Vector((-174.43,-597.87,94.18)),22.4)]:
        height,kind,_ = grade.hit(*(garden@eye).xy)
        assert kind == 17 and label not in scene.objects
        eye.z = height+1.64
        camera(col,label,eye,aim,lens).parent = frame
    report["triangles"] = sum(row["triangles"] for row in report["beds"].values())
    bpy.context.view_layer.update()
    return report
