"""Georeferenced 1:1 football studies, exterior only. Run Athletic_Plan.py first.

The UBC landscape outlines, site grade and existing surface mesh are retained.
Stripe offsets, net styles and the junior layout are visual estimates.
"""
from pathlib import Path
import json, math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from Maquette import Form

BASE = Path(__file__).resolve().parents[1] / 'Build/Athletic'


def _finish(name, colour, rough, noise=0., metallic=0.):
    m = bpy.data.materials.new('Field | '+name)
    m.use_nodes = True
    m.diffuse_color = (*colour,1.)
    tree = m.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = m.diffuse_color
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    if noise:
        # Paint wear follows the ground underneath rather than stretching in UV.
        def node(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(x,y)
            return n
        link=tree.links.new
        geo=node('NewGeometry',-1310,230)
        grain=node('TexNoise',-1070,230)
        grain.inputs['Scale'].default_value=noise
        grain.inputs['Detail'].default_value=4.
        grain.inputs['Roughness'].default_value=.72
        link(geo.outputs['Position'],grain.inputs['Vector'])
        level=node('ValToRGB',-822,270)
        level.label='Disturbed fibres and weathered paint'
        for elem,p,tone in zip(level.color_ramp.elements,[.29,.625],[.34,1.07]):
            elem.position=p
            elem.color=(*(v*tone for v in colour),1.)
        link(grain.outputs[0],level.inputs[0])
        link(level.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump',-475,-170)
        bump.inputs['Distance'].default_value=.0021
        bump.inputs['Strength'].default_value=.49
        link(grain.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],bs.inputs['Normal'])
    return m


def _object(col,parent,name,data):
    o=bpy.data.objects.new(name,data)
    col.objects.link(o)
    o.parent=parent
    return o


def _mesh(col,parent,name,v,f,mats,index=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    for m in mats:
        me.materials.append(m)
    if index is not None:
        me.polygons.foreach_set('material_index',np.asarray(index,dtype='i'))
    me.update()
    return _object(col,parent,name,me)


def _net(col,parent,label,mat):
    curve=bpy.data.curves.new(label,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=.0027
    curve.bevel_resolution=0
    curve.resolution_u=1
    curve.materials.append(mat)
    _object(col,parent,label,curve)
    def strand(points):
        a=np.asarray(points,'f')
        s=curve.splines.new('POLY')
        s.points.add(len(a)-1)
        s.points.foreach_set('co',np.ascontiguousarray(np.c_[a,np.ones(len(a))],'f').ravel())
    return strand


def _goal(kit,strand,q,z):
    x,y,dx,dy,small=q
    radius=.042 if small else .054
    half=(2.44 if small else 3.66)+radius
    height=(1.83 if small else 2.44)+radius
    depth=1.45 if small else 1.91
    hood=.62 if small else .855
    def xy(t,u):
        return x+dx*t-dy*u,y+dy*t+dx*u
    def point(t,u,h):
        return (*xy(t,u),h)
    z0,z1=[z(*xy(0.,half*k)) for k in (-1,1)]
    top=(z0+z1)*.5+height
    def bar(p,q,r,slot,sides=12):
        kit.stem(p,q,r,r,slot,sides)
    bar(point(0.,-half,top),point(0.,half,top),radius,0,16)
    for sign,h in [(-1,z0),(1,z1)]:
        u=sign*half
        back=z(*xy(depth,u))
        bar(point(0,u,h-.04),point(0,u,top),radius,0,16)
        bar(point(0,u,h+.035),point(depth,u,back+.035),.034,2)
        bar(point(0,u,top),point(hood,u,top-.045),.023,2)
        bar(point(depth,u,back+.035),point(hood,u,top-.045),.021,2)
        bar(point(0,u,h+.02),point(0,u,h+.12),radius+.003,2)
        # Tie sleeves show on the back corners of each goal.
        for t in (.18,.85):
            bar(point(t,u,h+.015),point(t,u,h+.068),.042,0,8)
    bar(point(depth,-half,z(*xy(depth,-half))+.025),point(depth,half,z(*xy(depth,half))+.025),.024,2)
    # Intersecting longitudinal and transverse cords share the same sag surface.
    # Above the goal the net drapes back, then hangs almost vertically.
    def fabric(u,t):
        mid=1.-(u/half)**2
        if t<=0:
            v=t+1
            return point(hood*v,u,top-.045*v-.085*mid*v-.046*math.sin(math.pi*v))
        d=hood+t*(depth-hood)+.113*math.sin(math.pi*t)*mid
        h=z(*xy(depth,u))+.018
        return point(d,u,(1-t)*(top-.045-.085*mid)+t*h)
    across=np.linspace(-half,half,1+round(2*half/.121))
    levels=np.r_[np.linspace(-1.,0.,1+round(hood/.121)),np.linspace(0.,1.,1+round(height/.121))[1:]]
    for u in across:
        strand([fabric(u,t) for t in levels])
    for t in levels[1:]:
        points=[fabric(u,t) for u in np.linspace(-half,half,19)]
        if t>=0:
            points=[point(0.,-half,points[0][2]),*points,point(0.,half,points[-1][2])]
        strand(points)
    for u in (-half,half):
        for d in np.linspace(.12,depth-.11,round(depth/.125)-1):
            t=(d-hood)/(depth-hood) if d>hood else d/hood-1.
            strand([fabric(u,t),point(d,u,z(*xy(d,u))+.02)])


def _flag(kit,x,y,h):
    kit.stem((x,y,h-.075),(x,y,h+1.58),.017,.013,0,9)
    kit.stem((x,y,h+1.58),(x,y,h+1.602),.022,.017,2,9)
    points=[]
    for k in range(10):
        t=k/9
        for side in (0,1):
            wave=t*math.sin(6.4*t+x+y+.6*side)
            points.append((x-.413*t,y+.106*t+.056*wave,h+1.569-.268*side-.045*t+.029*wave))
    kit.add(points,[(i,i+1,i+3,i+2) for i in range(0,18,2)],3)


def _camera(col,name,eye,target,lens):
    data=bpy.data.cameras.new(name)
    cam=_object(col,None,name,data)
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    data.clip_start=.055
    data.clip_end=12000
    data.lens=lens
    return cam.name


def build(scene):
    rows=json.loads((BASE/'Fields.json').read_text(encoding='utf8'))
    assert len(rows)==7 and scene.unit_settings.scale_length==1
    assert not any(c.name.startswith('34 | Athletic') for c in scene.collection.children)
    root=bpy.data.collections.new('34 | Athletic fields · Thunderbird Park, Wesbrook and MacInnes')
    scene.collection.children.link(root)
    white=_finish('Faded chalk',(.77,.765,.706),.86,67.)
    junior=_finish('Cross-field amber',(.815,.506,.043),.86,67.)
    net=_finish('Tied cord',(.51,.547,.537),.74)
    kitm=[_finish('Painted frame',(.737,.735,.713),.39,33.,.08),
          net,_finish('Support tube',(.193,.204,.223),.48,13.,.62),
          _finish('Corner pennant',(.689,.082,.006),.74)]
    cameras=[]
    report=[]
    probes=0
    for item in rows:
        name=item['title']
        col=bpy.data.collections.new('Football | '+name)
        root.children.link(col)
        frame=_object(col,None,name+' | Survey centre',None)
        frame.empty_display_size=.35
        frame.location=(*item['centre'],0.)
        frame.rotation_euler.z=math.atan2(item['axis'][1],item['axis'][0])
        frame['ubc_landscape_soft']=item['id']
        frame['pitch_metres']=[item['length'],item['width']]
        frame['size_source']=item['size_basis']
        with np.load(BASE/(str(item['id'])+'.npz')) as src:
            ground=src['surface']
            surface=BVHTree.FromPolygons(ground.reshape(-1,3).tolist(),
                    np.arange(ground.size//3).reshape(-1,3).tolist(),all_triangles=True)
            def z(x,y):
                pos=surface.ray_cast((x,y,130.),(0.,0.,-1.),80.)[0]
                if pos is None: raise ValueError((name,x,y,'outside turf'))
                return pos.z
            for key,mat in [('white',white),('junior',junior)]:
                a=src[key]
                if not len(a):continue
                # Physically follow each terrain facet with 2.4 mm paint relief.
                for x,y,h in a[::11].mean(1):
                    assert abs(z(x,y)-h)<.001
                    probes+=1
                a[:,:,2]+=.0024
                ink=_mesh(col,frame,name+' | '+key+' lines',a.reshape(-1,3).tolist(),
                          np.arange(len(a)*3).reshape(-1,3).tolist(),[mat])
                ink['ground_offset_m']=.0024
                ink.visible_shadow=False
            poles=Form()
            strand=_net(col,frame,name+' | Goal mesh',net)
            for goal in item['goals']:
                _goal(poles,strand,goal,z)
            for a in [-1,1]:
                for b in [-1,1]:
                    x=a*item['length']/2
                    y=b*item['width']/2
                    _flag(poles,x,y,z(x,y))
            _mesh(col,frame,name+' | Goals and flags',poles.v,poles.f,kitm,poles.m)
            if item['id']==3644:
                bpy.context.view_layer.update()
                def site(x,y,h):
                    return frame.matrix_world@Vector((x,y,z(x,y)+h))
                cameras.append(_camera(col,'WesbrookGoal',site(-43.,-8.1,1.18),site(-51.,1.22,1.28),24.))
                cameras.append(_camera(col,'WesbrookLayout',site(21.,-31.,88.),site(0.,0.,0.),19.))
        report.append(dict(ubc_id=item['id'],name=name,goals=len(item['goals']),marks=item['paint_triangles']))
    cameras.append(_camera(root,'ThunderbirdFields',(1043.,-1238.,269.),(891.,-1023.,91.),23.))
    bpy.context.view_layer.update()
    assert all(scene.objects[key].type=='CAMERA' for key in cameras)
    assert sum(d['goals'] for d in report)==18
    result=dict(full_pitches=7,junior_cross_pitches=2,goals=18,flags=28,
                cameras=cameras,paint_height_tests=probes,fields=report)
    print('Athletic fields',result,flush=True)
    return result
