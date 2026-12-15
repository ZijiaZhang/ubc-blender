"""Spruce House through-stair, Garden coordinates in metres.

Alignment from UBC pedestrian GIS feature 6723 (zero-based), VBL10311
and the built model's existing piers and slope soffit. DP11020 Phase 1,
sheet A1.00, shows two flights to the court. The current SEC_004_011 TIN
and the platform levels from UBC survey 8613LD constrain the approaches.
Tread counts, benches, finishes and metalwork are illustrative choices.
No photographic pixels or measurements are used in this construction.
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector
import numpy as np

from Maquette import Form
import Garden_Materials as gm
import Passage_Export


OBJECT = "Audain | Passage"
STAMP = "spruce_6723_steps"
PATH = Path(__file__).resolve().parents[1] / "Godot/World/Street/SprucePassage.json"
PAVE, CAST, LIGHT, EDGE = ("Audain | "+k for k in ("Paving", "Cement", "Cool", "Warm"))
METAL, REVEAL, COLUMN = "Garden | Aluminium", "Audain | Graphite", "Audain | Porcelain"
MATERIALS = {
    PAVE: ((.262,.265,.259),.81,0.),
    CAST: ((.303,.292,.268),.77,0.),
    LIGHT: ((.368,.382,.385),.72,0.),
    EDGE: ((.386,.372,.345),.71,0.),
    METAL: ((.444,.461,.476),.32,.79),
    REVEAL: ((.085,.092,.096),.68,.04),
    COLUMN: ((.426,.437,.438),.68,0.),
}

# The top stops west of the sharp rise in the TIN so both the older
# draped pavement and the terrain are buried under every stair tread.
WEST, COURT = -248.05, -236.48
START, END = 85.75, 90.84
RISE = (END-START)/32
RUN = .333
LANDING = COURT-WEST-30*RUN
SOUTH, JOINT, NORTH = -346.594, -343.670, -340.374
WALL_S, WALL_N = -346.745, -340.252


def geometry():
    f = Form()

    def band(x, X, y, Y, z, Z, mat, skirts=True):
        # Top and east/west-running skirts. No hidden box tops at the
        # foot of the next step. The southern edge retains the low path.
        pts = [(x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z)]
        f.add(pts, [(0,1,2,3)],mat)
        if skirts:
            base = [(a,b,85.18) for a,b,_ in pts]
            f.add(pts+base,[(4,5,1,0),(7,3,2,6)],CAST)

    def end_face(x,y,Y,z,Z,mat,reverse=False):
        face = (0,1,2,3) if reverse else (0,3,2,1)
        f.add([(x,y,z),(x,Y,z),(x,Y,Z),(x,y,Z)],[face],mat)

    def rail(points,r=.023):
        for a,b in zip(points,points[1:]):
            f.stem(a,b,r,r,METAL,12)

    # Low plaza and high link. Expansion joints sit clear of the grade.
    anchors = [(-258.01,85.502),(-254.98,85.57),(-252.,85.643),(-249.,85.704),
               (WEST,START)]
    for (a,z),(b,Z) in zip(anchors,anchors[1:]):
        band(a,b,WALL_S,WALL_N,z,Z,PAVE)
    end_face(anchors[0][0],WALL_S,WALL_N,85.18,anchors[0][1],CAST)
    band(COURT,-230.80,WALL_S,WALL_N,END,END,PAVE)
    end_face(-230.80,WALL_S,WALL_N,85.18,END,CAST,True)
    for a,z in anchors[1:-1]+[(-234.72,END),(-232.76,END)]:
        band(a-.007,a+.007,WALL_S+.012,WALL_N-.012,z+.003,z+.003,REVEAL,False)

    def flight(x,z):
        for i in range(16):
            a = x+i*RUN
            h = z+i*RISE
            end_face(a,JOINT,NORTH,h,h+RISE,CAST)
            # Wide right tiers meet each pair of treads at a shared level.
            if i%2 == 0:
                end_face(a,SOUTH,JOINT,h,h+2*RISE,CAST)
            if i == 15:
                continue
            band(a,a+RUN,JOINT,NORTH,h+RISE,h+RISE,PAVE,False)
            band(a+.032,a+.069,JOINT+.031,NORTH-.031,h+RISE+.0025,h+RISE+.0025,REVEAL,False)
            if i%2 == 0:
                b = a+min(2,15-i)*RUN
                band(a,b,SOUTH,JOINT,h+2*RISE,h+2*RISE,LIGHT,False)
                f.add([(a,JOINT,h+RISE),(a,JOINT,h+2*RISE),
                       (a+RUN,JOINT,h+2*RISE),(a+RUN,JOINT,h+RISE)],[(0,1,2,3)],CAST)
                band(a,a+.058,SOUTH,JOINT,h+2*RISE+.003,h+2*RISE+.003,EDGE,False)
        # Return a slim metal rail down to each landing. Shift the top
        # of the handrail away from the end posts for a continuous return.
        for y in ((JOINT+NORTH)/2,NORTH-.089):
            a,b = x,x+15*RUN
            lo,hi = z+RISE+.901,z+16*RISE+.901
            rail([(a-.21,y,lo-.143),(a-.21,y,lo),(a,y,lo),
                  (b,y,hi),(b+.267,y,hi),(b+.267,y,hi-.143)])
            for i in (0,5,10,15):
                t = a+i*RUN+.074
                base = z+(i+1)*RISE
                f.stem((t,y,base-.006),(t,y,base+.936),.019,.019,METAL,10)
                f.stem((t,y,base-.006),(t,y,base+.013),.051,.051,METAL,12)

    mid = WEST+15*RUN
    half = START+16*RISE
    flight(WEST,START)
    band(mid,mid+LANDING,SOUTH,NORTH,half,half,PAVE,False)
    flight(mid+LANDING,half)
    # Side cheeks retain the stairs above the west pavement. The right
    # parapet continues along the top of the Kenny grade break.
    for y,Y,extra in ((WALL_S,SOUTH,.397),(NORTH,WALL_N,.162)):
        A,B,C,D = START+extra,half+extra,half+extra,END+extra
        pts = [(WEST,A+2*RISE),(mid,B+2*RISE),(mid+LANDING,C+2*RISE),(COURT,D+2*RISE)]
        if y==WALL_S:
            pts.append((-230.80,D+2*RISE))
        for (a,z),(b,Z) in zip(pts,pts[1:]):
            band(a,b,y,Y,z,Z,EDGE)
        end_face(WEST,y,Y,START,pts[0][1],CAST)
        end_face(pts[-1][0],y,Y,END,pts[-1][1],CAST,True)
        if y==WALL_S:
            line=[(a,(y+Y)/2,h+.34) for a,h in pts]
            rail(line)
            for (a,z),(b,Z) in zip(pts,pts[1:]):
                n = math.ceil((b-a)/1.48)
                for j in range(n):
                    h=z+(Z-z)*j/n
                    p=(a+(b-a)*j/n,(y+Y)/2)
                    f.stem((*p,h-.01),(*p,h+.34),.017,.017,METAL,10)
            f.stem(line[-1],(line[-1][0],line[-1][1],pts[-1][1]),.017,.017,METAL,10)

    # Circular concrete jackets enclose the existing square supports in
    # all three engines. Their upper rings follow the pitched soffit.
    n = 28
    for x in (-244.514,-237.156):
        ring = [(x+.461*math.cos(math.tau*i/n),-345.953+.461*math.sin(math.tau*i/n)) for i in range(n)]
        f.add([(a,b,85.28) for a,b in ring]+[(a,b,89.534+(a+246.092)*7.57/13.345) for a,b in ring],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],COLUMN)
    return f


def _mesh(form, local):
    keys = list(dict.fromkeys(form.m))
    for name in keys:
        gm.materials[name] = bpy.data.materials[name]
        gm.meters[name] = 3.466
    me = bpy.data.meshes.new(OBJECT+" 6723")
    me.from_pydata([local @ Vector(v) for v in form.v],[],form.f)
    me.update()
    gm.assign(me,keys,[keys.index(k) for k in form.m])
    return me


def _finish(ob):
    ob[STAMP] = True
    ob["collider"] = "mesh"
    ob["source"] = "UBC route 6723, VBL10311, DP11020 A1.00, Kenny 8613LD. Estimated step count."
    return {"risers":32,"landings":1,"seating_tiers":16}


def apply(scene):
    """Replace only the original draped paving. Do not modify the terrain."""
    ob = scene.objects[OBJECT]
    if ob.get(STAMP):
        return {"passage":"already installed"}
    if (ob.library or ob.data.library or ob.data.users != 1 or len(ob.data.polygons)!=336
            or not ob.parent.name.startswith("EPSG 32610 · Garden frame")):
        raise ValueError("Expected the v071 Audain passage")
    before = ob.data
    ob.data = _mesh(geometry(),(ob.matrix_parent_inverse @ ob.matrix_basis).inverted())
    if before.users == 0:
        bpy.data.meshes.remove(before)
    return _finish(ob)


def create(col, frame):
    """Build the same stair in new Audain studies."""
    from mathutils import Matrix
    origin = Vector((-244.407,-342.157,86.401123))
    ob = bpy.data.objects.new(OBJECT,_mesh(geometry(),Matrix.Translation(-origin)))
    col.objects.link(ob)
    ob.parent,ob.location = frame,origin
    return _finish(ob)


def export(scene, path=PATH):
    obj = scene.objects[OBJECT]
    if not obj.get(STAMP):
        raise ValueError("Apply Spruce_Passage before export")
    return Passage_Export.export([obj], MATERIALS, path)
