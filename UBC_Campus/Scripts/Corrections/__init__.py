"""Exterior updates on the assembled v071 scene.

Author modules use: from Corrections import common as C
Each module defines apply(scene), called once per clean scene.
Common functions:
 C.edit(obj) -> obj      REQUIRED before changes to existing object, localizes
                          linked data, single user mesh, records for export.
 C.hide(obj)             retires existing object from display + export.
 C.objects(scene, prefixes) -> list of render-visible mesh objects with
                          prefix string or tuple. Includes new objects.
 C.matrix(obj, space='garden') -> mathutils.Matrix local to 'garden' or 'world'
 C.coords(obj, space='garden') -> N x 3 numpy float64 of vertex positions
 C.set_coords(obj, xyz, space='garden') after edit, writes N x 3 positions
 C.material(name, rgb, rough=.65, metal=0.) -> existing or new bpy material
 C.add(scene, name, verts, faces, materials, indices=None, space='garden',
       collision=False) -> new registered mesh. xyz in Garden or World, CCW,
       materials=list of material objects or existing names, indices per polygon.
 C.register(obj, collision=False) -> register a new object created manually.
For hiding ANY object incl empty collider call C.hide(obj). Please explicitly
report *all* affected collider names. No need to implement export. If a collider
needs removing/replacing use C.hide and add walkable surfaces via C.add with
collision=True. Don't rename existing objects. No saves, no changing the scene.
Vars bpy, numpy available. Use shapel(y) only in external pre-computation.
"""
