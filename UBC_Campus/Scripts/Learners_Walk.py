"""IKB south wing sidewalk. Street panoramas establish sequence and counts,
not exact hardware dimensions. Local axes are those of the Library Garden.
The original west-side seats, standard lamps, planting and steps stay in situ.
"""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Campus_Access import group, camera, Grade
from Maquette import Form
from Mall_North import _lay
import Garden_Materials as gm

SCANS={'Learners | Silvered cedar':('Architecture/fine_grained_wood_base.jpg',[.71,.66,.57])}


def finishes():
    for key,m in [('Cedar',1.64),('Cast',4.08),('Coping',2.18)]:
        gm.materials['LW '+key]=bpy.data.materials['Garden | '+key]
        gm.meters['LW '+key]=m
    for key,c,r,metal in [
        ('zinc',(.44,.467,.46),.352,.78),
        ('collar',(.225,.246,.264),.507,.82),
        ('iron',(.064,.058,.049),.705,.49),
        ('black',(.019,.024,.029),.493,.38),
        ('void',(.003,.004,.005),.98,0.)]:
        gm.basic('LW '+key,c,r,metal,'Learners | '+key)


def hoop(f,x,y,base):
    """Continuous 48 mm bent tube with two rolled shoulders."""
    spine=[(-.41,.009,0.)]
    for i in range(9):
        a=i*pi/16
        spine.append((-.29-.12*cos(a),.7+.12*sin(a),a))
    for i in range(9):
        a=(8+i)*pi/16
        spine.append((.29-.12*cos(a),.7+.12*sin(a),a))
    spine.append((.41,.009,pi))
    pts=[];faces=[]
    for i,(u,h,t) in enumerate(spine):
        for j in range(16):
            a=tau*j/16
            pts.append((x+u+.024*cos(a)*cos(t),y+.024*sin(a),base+h-.024*cos(a)*sin(t)))
            k=16*i+j
            b=16*i+(j+1)%16
            if i:faces.append((k-16,b-16,b,k))
    f.add(pts,faces,'LW zinc')
    f.stem((x-.41,y,base+.368),(x+.41,y,base+.368),.018,.018,'LW zinc',14)


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=group(scene,'49 | IKB · Learners Walk','Learners')
    finishes()
    terrain=Grade(scene)
    rng=np.random.default_rng(2532058)
    M=frame.matrix_world.copy()
    def ground(x,y):
        return terrain.hit(*(M@Vector((x,y,0))).xy)[0]
    def grade(_,xy):
        return np.asarray([ground(x,y) for x,y in xy.reshape(-1,2)]).reshape(xy.shape[:-1])
    def add(name,f,edge=0.):
        ob=gm.asset(col,'Learners | '+name,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        return ob
    def shape(name,p,size):
        ob=bpy.data.objects.new('Learners | '+name,None)
        col.objects.link(ob);ob.parent=frame
        ob.location=p;ob['collider']='box';ob['size_m']=list(size)
        ob.empty_display_size=.055
    # Western widening of hardscape 692. Leave the brick field on its
    # original graded datum and run the concrete apron up to the border.
    units=_lay(col,frame,(-74.315,-36.,26.02,32.32,25.84,32.32),'IKB south',grade,rng)
    field=col.objects[0]
    field.name=field.data.name='Learners | South running bond'
    field['ground_source']='UBC 692 graded walkway'
    a=field.data.color_attributes['Batch tone']
    vals=np.empty(4*len(a.data),'f')
    a.data.foreach_get('color',vals)
    vals.reshape(-1,4)[:,:3]*=[1.05,.993,.875]
    a.data.foreach_set('color',vals)
    def pad(x,y):
        return ground(x,y)+.023
    concrete=Form()
    for j in range(6):
        y0=-42.055+1.148*j
        corners=[(23.345,y0),(25.837,y0),(25.837,y0+1.143),(23.345,y0+1.143)]
        concrete.add([(x,y,pad(x,y)+dz) for dz in (-.087,0) for x,y in corners],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'LW Cast')
    panels=add('Six cream apron panels',concrete,.003)
    # Each flange follows its own contact point. The walk rises to the south.
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    contact=[]
    for o in [scene.objects['Paving | Plaza · cut to grade'],field,panels]:
        contact.append((o.location.copy(),BVHTree.FromObject(o,dg)))
    def top(x,y):
        z=ground(x,y)
        for p,bvh in contact:
            q=bvh.ray_cast(Vector((x,y,96))-p,(0,0,-1))[0]
            if q:z=max(z,p.z+q.z)
        return z
    bolts=Form()
    # The eastern banks span the walk at right angles. Set the last bank
    # in the southern margin of hardscape 692 above magnolia 4305, clear
    # of surveyed static post 093. The western bank follows the walk.
    contacts=[]
    for name,x0,y0,n,space in [('Stair',30.1,-26.92,5,.96),
                               ('West',24.565,-35.72,8,.822),
                               ('Wing',30.42,-73.65,7,1.02)]:
        racks=Form()
        transverse=name!='West'
        for i in range(n):
            x,y=(x0+i*space,y0) if transverse else (x0,y0-i*space)
            feet=[(x,y+d) if transverse else (x+d,y) for d in (-.41,.41)]
            z=min(top(*p) for p in feet)
            if transverse:
                local=Form()
                hoop(local,0,0,z)
                racks.add([(x-b,y+a,h) for a,b,h in local.v],local.f,'LW zinc')
            else:
                hoop(racks,x,y,z)
            shape('Loop '+name,(x,y,z+.409),(.062,.866,.818) if transverse else (.866,.062,.818))
            for u,v in feet:
                assert terrain.hit(*(M@Vector((u,v,0))).xy)[1]==17,(name,u,v)
                h=top(u,v)+.011
                contacts.append(h-.011)
                bolts.stem((u,v,h-.029),(u,v,h),.073,.073,'LW collar',20)
                bolts.stem((u,v,h),(u,v,h+.024),.038,.028,'LW zinc',16)
                for t in [pi/2,pi*7/6,pi*11/6]:
                    a,b=u+.052*cos(t),v+.052*sin(t)
                    bolts.stem((a,b,h),(a,b,h+.008),.009,.009,'LW zinc',6)
        o=add(name+' · hoop rails',racks)
        for poly in o.data.polygons:
            if len(poly.vertices)==4:poly.use_smooth=True
    add('Anchor plates and bolts',bolts)
    # Black vertical strap basket with an open rolled rim and recessed liner.
    x,y=33.44,-25.638
    z=top(x,y)
    f=Form()
    for d,h,rad,m in [(-.024,.067,.245,'black'),(.04,.742,.274,'void'),
                      (.062,.103,.309,'black'),(.764,.817,.314,'black')]:
        f.stem((x,y,z+d),(x,y,z+h),rad,rad,'LW '+m,40)
    f.stem((x,y,z+.813),(x,y,z+.82),.24,.24,'LW void',40)
    for j in range(32):
        a=tau*j/32
        f.box((x+.29*cos(a),y+.29*sin(a),z+.439),(.023,.04,.694),'LW black',Matrix.Rotation(a,3,'Z'))
    add('Steel litter basket',f,.0018)
    shape('Basket',(x,y,z+.406),(.584,.584,.812))
    # Four coupled two-metre bays of slatted backrest, and two table settings.
    timber=Form();stone=Form();steel=Form()
    tones=[]
    def slat(p,size,rot=None):
        timber.box(p,size,'LW Cedar',rot)
        tone=rng.uniform(.64,1.)
        tones.extend([(tone*.88,tone*.95,tone,1.)]*8)
    def slab(x,y,width,length,h,wood=True):
        z=top(x,y)
        th=.054 if wood else .151
        for d in [-.31,.31]:
            b=y+d*length
            bottom=ground(x,b)-.045
            h0=z+h-th
            stone.box((x,b,(bottom+h0)/2),(width*.765,.155,h0-bottom),'LW Cast')
            if wood:steel.box((x,b,h0-.022),(width*.95,.175,.044),'LW collar')
        if wood:
            n=round(width/.091)
            for i in range(n):
                slat((x+width*((i+.5)/n-.5),y,z+h-th/2),(width/n-.009,length,th))
        else:
            stone.box((x,y,z+h-th/2),(width,length,th),'LW Coping')
        shape('Seat' if h<.6 else 'Top',(x,y,z+h/2),(width,length,h))
        return z
    for j in range(4):
        x,y=31.855,-30.613-j*1.93
        z=slab(x,y,.519,1.912,.451)
        lean=Matrix.Rotation(.137,3,'Y')
        for d in [-.593,.593]:
            steel.box((x+.348,y+d,z+.655),(.049,.062,.716),'LW black',lean)
            steel.box((x+.272,y+d,z+.34),(.123,.062,.061),'LW black')
        for k in range(6):
            slat((x+.277+k*.0125,y,z+.517+k*.091),(.041,1.912,.082),lean)
        shape('Back',(x+.31,y,z+.708),(.122,1.912,.598))
    for y in [-31.42,-35.53]:
        slab(30.948,y,.623,2.181,.748)
        slab(30.12,y,.38,2.181,.447)
    for y in [-39.063,-41.364,-43.665]:
        slab(31.863,y,.52,2.015,.457,False)
    wood=add('Silvered boards',timber,.0037)
    attr=wood.data.color_attributes.new('Patina','FLOAT_COLOR','POINT')
    attr.data.foreach_set('color',np.asarray(tones,'f').ravel())
    # Tint only this copy of the cedar scan. Godot reads Patina directly.
    cedar=wood.data.materials[0].copy()
    wood.data.materials[0]=cedar
    cedar.name='Learners | Silvered cedar'
    t=cedar.node_tree
    slot=t.nodes.get('Principled BSDF').inputs['Base Color']
    tint=t.nodes.new('ShaderNodeMixRGB')
    tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
    colors=t.nodes.new('ShaderNodeVertexColor');colors.layer_name='Patina'
    t.links.new(slot.links[0].from_socket,tint.inputs[1])
    t.links.new(colors.outputs['Color'],tint.inputs[2]);t.links.new(tint.outputs[0],slot)
    add('Back irons and brackets',steel,.003)
    add('Paired supports and stone benches',stone,.009)
    # Flush square cast-iron gully at the break between the tables.
    x,y=30.487,-33.48
    z=ground(x,y)+.019
    f=Form()
    f.box((x,y,z-.015),(.518,.518,.026),'LW void')
    for s in [-1,1]:
        f.box((x+s*.245,y,z),(.029,.52,.012),'LW iron')
        f.box((x,y+s*.245,z),(.46,.029,.012),'LW iron')
    for a in range(-5,6):
        f.box((x+a*.042,y,z),(.021,.46,.011),'LW iron')
    for b in [-.116,.116]:
        f.box((x,y+b,z-.003),(.456,.018,.009),'LW iron')
    add('Square gully and grate',f,.0015)
    f=Form()
    for j in range(3):
        x,y=26.121,-46.39-2.055*j
        z=top(x,y)
        f.add([(x+a,y+b,z+h) for a,b,h in [
            (-.212,-.231,-.055),(.212,-.231,-.055),(.212,.231,-.055),(-.212,.231,-.055),
            (-.133,-.156,.457),(.107,-.156,.293),(.107,.156,.293),(-.133,.156,.457)]],
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'LW Cast')
        shape('Stop',(x,y,z+.19),(.367,.408,.38))
    add('Sloped precast stops',f,.016)
    for key,x,y,u,v in [('LearnersWalk',27.08,-25.42,29.,-37.34),
                         ('LearnersReturn',28.31,-76.75,33.38,-65.36)]:
        camera(col,key,(x,y,top(x,y)+1.638),(u,v,ground(u,v)+.72),19.4).parent=frame
    return dict(hoops=[5,8,7],seat_bays=4,tables=2,table_benches=2,stone_benches=3,
                sloped_stops=3,bin=1,grate=1,pavers=units,
                clear_x_m=[26.45,29.88],apron_panels=6,flanges_on_class17=len(contacts),
                contact_range_m=[round(min(contacts),4),round(max(contacts),4)])


if __name__=='__main__':
    import io
    from Export_Street_Details import Stream
    scene=bpy.context.scene
    print(build(scene))
    dg=bpy.context.evaluated_depsgraph_get()
    stream=Stream(io.BytesIO())
    for o in next(c for c in scene.collection.children if c.get('godot_module')=='Learners').objects:
        if o.type=='MESH':
            m=o.evaluated_get(dg).data
            assert not m.validate(),o.name
            assert min(p.area for p in m.polygons)>1e-12,o.name
            assert stream.regular(m),o.name
    print('Learners geometry and Godot vertex stream OK')

