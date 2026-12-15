"""Planting for the podium in UniversityStudies_Residence. Pending user testing."""
from math import ceil,cos,sin,tau
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector
from LandscapeStudies_College import inside
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk
from LandscapeStudies_Village import GROUND
from Mall_North import _mesh


SOIL = 97.004
UP = Vector((0.,0.,1.))
BEDS = {
    3319: ((403.66,-52.85),(403.76,-57.39),(416.57,-60.15),(416.58,-161.92),
           (433.05,-178.84),(452.32,-178.85),(452.32,-175.18),(441.64,-174.6),
           (431.,-168.17),(431.64,-163.64),(425.94,-158.79),(427.91,-139.76),
           (422.08,-132.01),(427.05,-115.71),(420.17,-79.52),(422.39,-68.72),
           (419.32,-56.23)),
    3320: ((442.18,-169.76),(442.35,-128.68),(439.89,-128.77),(436.36,-163.13)),
}
# Cornus, Malus and Acer, campus tree labels 8224 to 8243 in sequence.
ATLAS = ((434.48,-173.8),(431.91,-172.32),(418.83,-157.93),(419.31,-151.83),
         (419.7,-143.89),(420.56,-139.79),(418.13,-136.7),(418.46,-132.68),
         (418.,-124.77),(420.03,-117.57),(419.,-113.19),(420.83,-111.77),
         (418.21,-108.82),(419.34,-103.54),(418.48,-97.93),(416.53,-90.78),
         (416.95,-87.29),(416.71,-72.18),(416.59,-65.64),(407.78,-54.49))


def raise_podium_trees(scene):
    """Copy only the tree collection path and affected instance transforms.

    The linked v014 objects and tree meshes must stay untouched. Tree IDs
    are OBJECTIDs, distinct from the labels used on the planting plan.
    The same UTM-offset target positions feed Godot's NorthTerrain.
    """
    data=Path(__file__).with_name("ExchangePodium.json")
    positions={str(row["id"]):row for row in json.loads(data.read_text(encoding="utf-8"))}
    lifted=[]
    def lift(obj):
        row=positions.get(str(obj.get("tree_id","")))
        if row is None:return None
        source=Vector(row["from"])
        matrix=obj.matrix_world.copy()
        if (matrix.translation.xy-source.xy).length>.125:return None
        if abs(matrix.translation.z-row["to"][2])<.001:return None
        host=obj.copy()
        host.name="Exchange podium | "+obj.name
        matrix.translation=Vector(row["to"])
        host.matrix_world=matrix
        host["former_terrain_m"]=source.z
        host["podium_support"]="UBCV 3319" if row["to"][2]==SOIL else "UBCV 849"
        lifted.append(row["id"])
        return host

    def replace(source):
        children=[]
        for child in source.children:
            if child.name.startswith("SEC_006_013"):
                updated=replace(child)
                if updated is not None:children.append((child,updated))
        objects=[]
        for obj in source.objects:
            host=lift(obj)
            if host is not None:objects.append((obj,host))
        if not (objects or children):return None
        local=source.copy()
        for old,new in children:
            local.children.unlink(old)
            local.children.link(new)
        for old,new in objects:
            local.objects.unlink(old)
            local.objects.link(new)
        return local

    branches=scene.collection.children
    for collection in list(branches):
        if not collection.name.startswith("16 | Campus tree instances"):continue
        local=replace(collection)
        if local is not None:
            branches.unlink(collection)
            branches.link(local)
    bpy.context.view_layer.update()
    return sorted(lifted)


def rooftop(col,frame):
    """Build summer clumps over the surveyed beds at the supplied podium level."""
    report={"lifted_tree_ids":raise_podium_trees(bpy.context.scene)}
    for oid,ring in BEDS.items():
        x0,y0=map(min,zip(*ring))
        x1,y1=map(max,zip(*ring))
        pitch=.651 if oid==3319 else .517
        g=Understory(oid)
        rng=g.rng
        for i in range(ceil((x1-x0)/pitch)):
            for j in range(ceil((y1-y0)/pitch)):
                x=x0+(i+rng.uniform(.16,.84))*pitch
                y=y0+(j+rng.uniform(.16,.84))*pitch
                if not all(inside(ring,x+u,y+v) for u,v in ((0.,0.),(.247,0.),(-.247,0.),(0.,.247),(0.,-.247))):
                    continue
                if any((x-a)**2+(y-b)**2<.223 for a,b in ATLAS):continue
                p=Vector((x,y,SOIL-.018))
                strip=.5*sin(.519*x+.386*y)+.5*cos(.221*y-.412*x)
                if strip>.163:
                    height=.349+.264*strip
                    shade=rng.choice(GROUND)
                    for _ in range(3):
                        g.shoot(p,rng.uniform(.681,1.12)*height,.267,shade)
                else:
                    g.sedge(p,rng.uniform(.224,.468),.241)
                if strip<-.529:
                    h=rng.uniform(.407,.691)
                    b=p+radial(rng.uniform(0.,tau))*.081+UP*h
                    stalk(g,p,b,.005,(.141,.143,.038))
                    for k in range(5):
                        d=radial(k*2.37)
                        u=b+UP*(k*.016)
                        tip=u+d*.038+UP*.069
                        side=UP.cross(d)*.008
                        g.part((u,tip-side,tip+side),[(0,1,2)],
                               (.319,.264,.109),[.43,.86,1.137])
        if g.faces:
            ob=_mesh(col,frame,"Exchange roof",np.asarray(g.points),np.asarray(g.faces,"i"),
                     "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
            ob.name=ob.data.name="Exchange | Roof garden "+str(oid)
            ob["source"]="UBCV on-structure landscape "+str(oid)
        report[str(oid)]=dict(leaves=g.leaves,blades=g.blades,shoots=g.shoots)
    return report
