"""Additive exterior layers in an existing survey or Garden datum."""
from random import Random
import bpy
from mathutils import Vector
from Campus_Access import Grade, group
from RecreationStudies_Fabric import Site, Form


class Addition(Site):
    def __init__(self,scene,code,uid,number,title,module,source,origin,
                 frame='EPSG 32610 · Garden frame'):
        self.code=code
        self.col=group(scene,str(number)+' | '+title,module)
        self.col['sources']=source
        self.frame=scene.objects[frame]
        self.M=self.frame.matrix_world.copy()
        self.tin=Grade(scene)
        self.rng=Random(int(uid[3:])+number)
        self.origin=Vector(origin)
        self.stats=dict(uid=uid,panes=0,doors=0,door_fits={},controller_legs=[],additive=True)
        self.shell,self.trim,self.lights,self.glass,self.entries=(Form() for _ in range(5))
        self.site,self.bars,self.letters,self.walk=(Form() for _ in range(4))
        self.finishes()

