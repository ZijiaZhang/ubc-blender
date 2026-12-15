"""Replant the NineMall garden runs while keeping v018's colliders intact.

The parent build retires only the two v018 visual meshes after this pass.
Position and extent follow the earlier photo-fitted volumes. No survey IDs
or additional walking obstacles are assigned to the planting.
"""
from math import ceil, cos, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
from Mall_North import _mesh
from Maquette import Form
import Garden_Materials as gm


MODULE = 'EaglesHedges'
VIEWS = ('NineGardens',)
RETIRE = ('NINE | Hedge bodies', 'NINE | Clipped hebe tips')
UP = Vector((0., 0., 1.))
AXIS = Vector((0., 1., 0.))


class Clipped:
    """Shade, stems and folded, paired leaves on an irregular clipped habit."""
    def __init__(self):
        self.r = Random(6298)
        self.xyz, self.faces, self.rgb = [], [], []
        self.leaves = self.sprays = self.bushes = 0

    def part(self, pts, color, weights):
        i = len(self.xyz)
        self.xyz.extend(pts)
        self.rgb.extend(tuple(k*c for c in color) for k in weights)
        return i

    def shoot(self, pos, outward, side, value):
        r = self.r
        base = pos - .018*outward
        end = base+outward*r.uniform(.043,.109)+UP*r.uniform(.006,.073)
        if r.random() < .041:
            end += outward*.046+UP*.078
        u = side*.004
        first = self.part((base-u,base+u,end),(.061,.042,.018),(.36,.42,.93))
        self.faces.append((first,first+1,first+2))
        tang = outward.cross(side).normalized()
        az = r.uniform(0.,tau)
        count = r.choice((4,5,6))
        tone = r.choice(((.038,.092,.018),(.051,.091,.011),(.031,.078,.017),(.067,.117,.017)))
        # Brighter spring tips and darker leaf undersides. The same point
        # colours drive the packed Godot material and the Cycles shader.
        for k in range(count):
            az += 2.4+r.uniform(-.32,.32)
            at = base.lerp(end,(k+.87)/count)
            axis = side*cos(az)+tang*sin(az)
            length = r.uniform(.068,.134)
            dr = (axis+outward*r.uniform(.16,.87)+UP*r.uniform(-.36,.51)).normalized()*length
            cross = dr.cross(outward)
            if cross.length < .002:
                cross = side.copy()
            wing = cross.normalized()*length*r.uniform(.242,.372)
            mid = at+dr*.52
            ridge = mid+outward*r.uniform(.008,.021)
            tip = at+dr
            gain = value*r.uniform(.67,1.35)*(.71+.55*k/count)
            if k == count-1 and r.random() < .096:
                tone = (.17,.208,.041)
            j = self.part((at,mid-wing,tip,mid+wing,ridge),tone,
                          (.42*gain,.89*gain,1.23*gain,.74*gain,1.11*gain))
            self.faces.extend((j+t,j+(t+1)%4,j+4) for t in range(4))
            self.leaves += 1
        self.sprays += 1

    def run(self, center, extent):
        r = self.r
        x, y, z = center
        width, length, height = extent
        front = x < 0.
        bottom = z-height*.5
        # End curves turn back before the gate. Slight swells between plants
        # replace the straight silhouette of the early hedge proxies.
        steps = ceil(length/.112)
        profile = ((-.32,.0),(-.43,.095),(-.456,.259),(-.483,.463),
                   (-.476,.682),(-.464,.840),(-.402,.931),(-.254,.973),
                   (-.083,.975),(.143,.986),(.326,.956),(.427,.893),
                   (.469,.758),(.482,.53),(.461,.287),(.422,.093),(.31,.0))
        count = len(profile)
        phase = r.uniform(0,tau)
        clusters = max(2,round(length/.397))
        self.bushes += clusters
        prev = []
        for i in range(steps+1):
            s = i/steps
            bulge = sin(s*tau*clusters+phase)
            neck = 1.-.187*max(0.,1.-min(i,steps-i)*.54)
            tone = r.uniform(.78,1.05)*(1.+.122*cos(s*tau*2.83+phase))
            row = []
            for u,h in profile:
                a = x+neck*width*u*(1.+.044*bulge)+r.uniform(-.026,.026)
                b = y+(s-.5)*(length-.114)+r.uniform(-.023,.023)
                c = bottom+h*(height-.052)+.021*bulge+r.uniform(-.021,.021)
                if i in (0,steps):
                    c -= .059*h
                p = Vector((a,b,c))
                shade = (.27+.73*h)*tone*r.uniform(.63,1.37)
                row.append(self.part((p,),(.017,.042,.006),(shade,)))
            if prev:
                for j in range(count-1):
                    a,b,c,d = prev[j],prev[j+1],row[j+1],row[j]
                    self.faces.extend(((a,b,c),(a,c,d)))
                    p,q,u,v = (self.xyz[n] for n in (a,b,c,d))
                    normal = (q-p).cross(v-p).normalized()
                    if abs(normal.y) > .938:
                        continue
                    side = (AXIS-normal*normal.y).normalized()
                    exposure = -normal.x if front else normal.x
                    # Concentrate branchlets on the exposed faces. Avoid
                    # spending geometry on back faces screened by the row.
                    density = (66. if front else 33.) if exposure > .21 else (
                              (48. if front else 30.) if normal.z > .29 else 12.)
                    area = (q-p).length*(v-p).length
                    for _ in range(int(density*area+r.random())):
                        t = r.random()
                        pt = p.lerp(q,t).lerp(v.lerp(u,t),r.random())
                        value = tone*(.528+.64*(pt.z-bottom)/height)
                        self.shoot(pt,normal,side,value)
            if i in (0,steps):
                sign = -1 if i == 0 else 1
                mid = Vector((x,y+sign*(length*.5-.034),z))
                centre = self.part((mid,),(.013,.029,.004),(1.,))
                for j in range(count):
                    a,b = row[j],row[(j+1)%count]
                    self.faces.append((a,b,centre) if sign==1 else (b,a,centre))
                for _ in range(round(width*height*(33 if front else 17))):
                    at = mid+Vector((r.uniform(-.36,.36)*width,0,r.uniform(-.39,.389)*height))
                    self.shoot(at,sign*AXIS,Vector((1.,0.,0.)),tone*.91)
            prev = row


def build(scene):
    source, tips = [scene.objects[k] for k in RETIRE]
    assert source.parent == tips.parent and source.parent.name == 'NINE | UTM east wall datum'
    assert 'collider' not in source and 'collider' not in tips
    frame = source.parent
    col = group(scene,'102 | Eagles Drive · hedges and verge',MODULE)
    col['source'] = 'v018 NineMall extents, D13, University Homes IMG 9606 and IMG 9607'
    hedges = Clipped()
    wells = Form()
    mesh = source.data
    n = len(mesh.vertices)//8
    assert n == 38 and len(mesh.polygons) == n*6
    stats = dict(runs=0,wells=0)
    # The tree wells were part of the old mesh. Recreate their edging in
    # exactly the same place so replacing the planting never erases them.
    for i in range(n):
        slot = mesh.polygons[i*6].material_index
        mat = mesh.materials[slot]
        pts = np.asarray([tuple(source.matrix_basis @ mesh.vertices[8*i+j].co) for j in range(8)])
        centre, size = pts.mean(0),np.ptp(pts,axis=0)
        if mat.name == 'Nine | Hebe':
            hedges.run(centre,size)
            stats['runs'] += 1
        else:
            key = 'NINE hedge patch/'+mat.name
            gm.materials[key] = mat
            gm.meters[key] = 2.65
            wells.box(centre,size,key)
            if mat.name == 'Nine | Drip':
                stats['wells'] += 1
    assert stats['runs'] == 18 and stats['wells'] == 4
    ob = gm.asset(col,'NINE | Restored curb extension tree wells',wells,0.,(-9.,24.,94.52))
    ob.parent = frame
    ob = _mesh(col,frame,'Eagles hedging',np.asarray(hedges.xyz),np.asarray(hedges.faces,'i'),
               'Wells | Summer foliage',{'Patina':np.asarray(hedges.rgb)})
    ob.name = ob.data.name = 'NINE | Clipped evergreen sprays'
    stats.update(shrubs=hedges.bushes, shoots=hedges.sprays, folded_leaves=hedges.leaves)
    x,y = -31.247,38.03
    p = frame.matrix_world @ Vector((x,y,0))
    z = Grade(scene)(p.x,p.y)+1.64
    camera(col,VIEWS[0],(x,y,z),(-21.854,35.21,94.635),28.8).parent = frame
    bpy.context.view_layer.update()
    return stats
