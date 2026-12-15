"""Summer foliage at the Robert H. Lee Alumni Centre.

See Documentation/Research/LandscapeStudies_Alumni.md. Retain the original
tree points, low ground scatter, soil and the concrete from AlumniMall.
"""
from math import cos, sin, tau
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
from LandscapeStudies_Engineering import Understory
from Mall_North import _mesh


MODULE = "AlumniBeds"
VIEWS = ("BlossomCourt","CherryReturn")
TREES = (5299,5300,13489,13490,13491,13492,14559,14561,14566,14569)
UP = Vector((0.,0.,1.))
# The interior is to the left along the corresponding AlumniMall wall.
# Heights below 1 m are offsets at the midpoint of each retaining unit.
WALLS = {
    "South 2622": (
        ((146.077,-278.753),(159.231,-282.146),86.638),
        ((146.047,-276.471),(146.077,-278.753),86.638),
        ((159.231,-282.146),(160.464,-278.210),86.638)),
    "West 2659": (
        ((137.05,-255.983),(137.056,-269.579),86.693),
        ((139.901,-255.983),(137.05,-255.983),86.693),
        ((137.05,-269.579),(139.86,-269.579),86.693)),
    "North 2659": (
        ((162.401,-246.272),(137.185,-252.582),.311),
        ((162.416,-254.045),(162.425,-246.372),.311)),
}
MARGINS = {
    "Lower 2635": ((173.237,-285.743),(187.77,-289.683)),
    "Lower 2639": ((199.79,-285.493),(207.106,-283.040)),
}
LOW = ((.038,.075,.019),(.045,.107,.032),(.078,.116,.023),(.056,.082,.042))
YOUNG = ((.144,.211,.038),(.193,.196,.043),(.146,.201,.079),(.221,.118,.039))


def spray(g, root, along, inside, coping, color):
    """Bent woody tips. Alternate short pairs of folded, tapered leaves."""
    r = g.rng
    spread = r.uniform(-.21,.20)
    lean = r.uniform(-.37,.149)
    end = root+along*spread+inside*lean
    end.z = max(coping+.078,root.z+.21)+r.uniform(-.027,.174)
    shoulder = root.lerp(end,.38)
    shoulder.z = max(coping+.09,end.z-.11)
    shoulder += inside*.068
    peak = shoulder.lerp(end,.53)+UP*r.uniform(.057,.177)
    pts = [root,shoulder,peak,end]
    first = r.random()*tau
    green = (.102,.054,.026) if r.random()>.32 else (.131,.048,.018)
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        axis = (b-a).normalized()
        flank = axis.cross(along).normalized()
        right = flank.cross(axis).normalized()
        w = (.006,.004,.0023)[i]
        stem = []
        for c,scale in ((a,w),(b,w*.71)):
            for j in range(3):
                angle = first+j*tau/3
                stem.append(c+(right*cos(angle)+flank*sin(angle))*scale)
        g.part(stem,[(0,1,3),(1,4,3),(1,2,4),(2,5,4),(2,0,5),(0,3,5)],
               green,[.47,.66,.74,.67,.79,.86])
        if i==0:
            continue
        for j in range(4):
            t = (j+.12+r.random()*.63)*.25
            centre = a.lerp(b,t)
            first += 2.427+r.uniform(-.171,.17)
            horizontal = along*cos(first)+inside*sin(first)
            length = r.uniform(.074,.128)*(1.1-.094*i)
            slope = r.uniform(-.71,.47)
            d = (horizontal+UP*slope)*length
            edge = (UP.cross(horizontal)+UP*r.uniform(-.44,.44))*length*r.uniform(.19,.35)
            mid = centre+.52*d+UP*.016
            lip = mid+UP*.008
            leaf = YOUNG[j] if i==2 and r.random()<.18 else color
            shade = r.uniform(.56,1.23)*(.71+.17*i)
            g.part([centre,lip-edge,mid,lip+edge,centre+d],
                   [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                   leaf,[.48*shade,.97*shade,.67*shade,1.11*shade,1.19*shade])
            g.leaves += 1
    g.shoots += 1


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    matrix = frame.matrix_world.copy()
    inv = matrix.inverted()
    mapped = {o["tree_id"]:o for o in scene.objects
              if str(o.get("tree_id","")).isdigit() and int(o["tree_id"]) in TREES}
    assert len(mapped)==10 and all(o["taxa"].strip()=="Prunus serrulata" for o in mapped.values())
    trunks = [(inv@o.matrix_world.translation).xy.copy() for o in mapped.values()]
    grade = Grade(scene)
    def hit(p):
        return grade.hit(*(matrix@p).xy)
    def plant(p):
        if any((p.xy-t).length<.30 for t in trunks):
            return None
        z,m,n = hit(p)
        if m!=6 or n<.78:
            return None
        return Vector((p.x,p.y,z-.012))
    col = group(scene,"128 | University Commons · Cherry beds",MODULE)
    col["source"] = "UBCV landscape_soft 2622,2659,2635,2639. AlumniMall wall edges."
    report = dict(cameras=list(VIEWS),tree_ids=list(TREES),beds={},triangles=0,meshes=0)
    def finish(label,g):
        if not g.faces:
            return
        obj = _mesh(col,frame,"Cherry beds",np.asarray(g.points),np.asarray(g.faces,"i"),
                    "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        obj.name = obj.data.name = "Alumni planting | "+label
        obj["ground_source"] = "UBCV landscape_soft "+label.split()[-1]+", class 6"
        assert not obj.data.validate()
        report["beds"][label] = dict(stems=g.shoots,leaves=g.leaves,blades=g.blades)
        report["triangles"] += len(g.faces)
        report["meshes"] += 1
    for index,(label,walls) in enumerate(WALLS.items()):
        g = Understory(10256+index)
        r = g.rng
        for start,stop,height in walls:
            a,b = Vector((*start,0)),Vector((*stop,0))
            d = (b-a).normalized()
            inward = UP.cross(d)
            length = (b-a).length
            pieces = max(1,round(length/1.84))
            for k in range(pieces):
                mid = a.lerp(b,(k+.5)/pieces)
                coping = height+.056
                if height<1.:
                    coping += hit(mid)[0]
                n = r.randint(4,6)
                for j in range(n):
                    p = a.lerp(b,(k+(j+r.uniform(.19,.81))/n)/pieces)
                    q = plant(p+inward*r.uniform(.213,.431))
                    if q is None or q.z<coping-.89:
                        continue
                    color = r.choice(LOW)
                    for _ in range(r.randint(7,12)):
                        spray(g,q,d,inward,coping,color)
                    for _ in range(r.randint(1,4)):
                        foot = plant(p+d*r.uniform(-.178,.183)+inward*r.uniform(.36,.98))
                        if foot is not None:
                            g.sedge(foot,r.uniform(.20,.37),r.uniform(.032,.18))
        assert g.shoots>0,label
        finish(label,g)
    for index,(label,(start,stop)) in enumerate(MARGINS.items()):
        g = Understory(2402+index)
        r = g.rng
        a,b = Vector((*start,0)),Vector((*stop,0))
        inside = UP.cross((b-a).normalized())
        for j in range(round((b-a).length*18)):
            p = a.lerp(b,r.uniform(.055,.945))+inside*r.uniform(.196,.595)
            q = plant(p)
            if q is not None:
                g.sedge(q,r.uniform(.085,.194),r.uniform(.11,.28))
        finish(label,g)
    for name,x,y,aim,lens in (
            (VIEWS[0],152.,-282.6,(156.17,-278.21,87.08),22.64),
            (VIEWS[1],153.,-247.3,(157.79,-251.32,87.67),22.29)):
        z,m,_ = hit(Vector((x,y,0)))
        assert m==17 and name not in scene.objects
        camera(col,name,(x,y,z+1.64),aim,lens).parent = frame
    bpy.context.view_layer.update()
    return report
