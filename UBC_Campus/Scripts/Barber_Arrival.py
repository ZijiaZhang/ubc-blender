"""IKB west stair fittings, based on the UBC VPFO front view and the Ubyssey.
Keep Real_Barber's nine treads, all previous handrails, doors and lantern posts.
Dimensions are interpretations of exterior photos, relative to the same landing.
"""
import sys
from math import pi, tau, sin, cos
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import Garden_Materials as gm
from Campus_Access import group, camera
from Maquette import Form

Y=-17.08
UP=Vector((0.,0.,1.))
SOURCE='https://finance.ubc.ca/files/2024/12/50983136138_af3efcd1e7_k.jpg'


def _finishes():
    for key,color,rough,metal in [
        ('Black iron',(.034,.03,.026),.45,.48),('Burnished',(.193,.15,.085),.355,.76),
        ('Gunmetal',(.089,.095,.092),.43,.61),('Stainless',(.46,.479,.481),.276,.78),
        ('Seal',(.013,.013,.012),.78,0),('Ground edge',(.045,.107,.092),.245,.28),
        ('Opal',(.58,.53,.419),.37,.05),('Porcelain',(.83,.835,.817),.342,.12),
        ('Accessible',(.015,.064,.217),.42,.1),('Laminated glass',(.71,.857,.824),.09,0),
        ('Stained granite',(1.,1.,1.),.864,0)]:
        mat,bs=gm.basic('IKB '+key,color,rough,metal,'Arrival | '+key)
        if key=='Laminated glass':
            bs.inputs['Transmission Weight'].default_value=.98
            bs.inputs['IOR'].default_value=1.474
            bs.inputs['Alpha'].default_value=.68
        if key=='Stained granite':
            t=mat.node_tree
            attr=t.nodes.new('ShaderNodeAttribute')
            attr.attribute_name='Patina';attr.location=(-530,435)
            t.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
            noise=t.nodes.new('ShaderNodeTexNoise');noise.location=(-710,-150)
            noise.inputs['Scale'].default_value=126.
            geo=t.nodes.new('ShaderNodeNewGeometry');geo.location=(-990,-150)
            t.links.new(geo.outputs['Position'],noise.inputs['Vector'])
            bump=t.nodes.new('ShaderNodeBump');bump.location=(-394,-39)
            bump.inputs['Strength'].default_value=.41
            bump.inputs['Distance'].default_value=.004
            t.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            t.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
    gm.materials['IKB Dressing']=bpy.data.materials['Garden | Coping']
    gm.meters['IKB Dressing']=2.18


def _facings(publish):
    # Project onto the vertical exposed return only. Original tread widths,
    # gaps, bevels, horizontal faces and all walking/collision data survive.
    batch=Form()
    rgb=[]
    rng=np.random.default_rng(1961)
    for k in range(9):
        x=26.+.5*k
        z=86.4+(k+1)*1.6/9.
        half=8.26-.25*k
        n=round(half*2/1.27)
        for j in range(n):
            lo=-half+2*half*j/n+.011
            hi=-half+2*half*(j+1)/n-.011
            ys=np.linspace(lo,hi,28)
            for xoff,heights in [(.0026,[-.171,-.158,-.138,-.121,-.10,-.093]),
                                  (.0296,[-.068,-.055,-.038,-.026,-.012])]:
                for i,h in enumerate(heights):
                    for q,y in enumerate(ys):
                        blotch=.33*sin(5.25*y+1.04*k+9*h)+.26*cos(11*y+2.13*k-15*h)
                        blotch+=.39*sin(1.87*y-.32*k)+.127*cos(26.*y-.92*k)
                        tide=np.clip(.31+blotch*.47-1.63*h+rng.normal(0,.12),0.,1.)
                        val=(.365-.292*tide)*rng.uniform(.83,1.13)
                        rgb.append((val*1.04,val*.936,val*.816,1.))
                        batch.v.append((x-xoff,y,z+h))
                        if q and i:
                            b=len(batch.v)-1;w=len(ys)
                            batch.f.append((b-w-1,b-1,b,b-w))
                            batch.m.append('IKB Stained granite')
    ob=publish('Mineral washes on vertical returns',batch)
    attr=ob.data.color_attributes.new('Patina','FLOAT_COLOR','POINT')
    attr.data.foreach_set('color',np.asarray(rgb,'f').ravel())
    ob.data.update()


def _rails(publish):
    panes,trim,bolts,lights=Form(),Form(),Form(),Form()
    for side in [-1,1]:
        # Follow the precise flare of the old nickel rails. Keep the glass
        # clear of each existing tube. Seat brackets in the posts.
        for landing in (False,True):
            normal=Vector((0,side,0)) if landing else Vector((.5,side,0)).normalized()
            def p(u,h):
                if landing:return Vector((30.73+1.073*u,side*5.866,88.+h))
                return Vector((26.+.5*u,side*(8.047-.25*u),86.40+(1.+u)*1.6/9+h))
            steps=7 if landing else 4
            for i in range(steps):
                start=i if landing else i*2
                end=i+1 if landing else i*2+2
                start+=.01
                end-=.01
                if landing and i==0:start+=.42
                if landing and i==steps-1:end-=.19
                pts=[p(u,h)+normal*.064 for u,h in [
                    (start,.171 if landing else .046),(end,.171 if landing else .046),
                    (end,.984 if landing else .88),(start,.984 if landing else .88)]]
                if side>0:pts.reverse()
                panes.add([q+normal*z for z in [-.006,.006] for q in pts],
                          [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],
                          'IKB Laminated glass')
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    trim.stem(a,b,.0041,.0041,'IKB Ground edge',6)
                for u in (start+.115,end-.115):
                    for h in ([.38,.696] if landing else [.379,.877]):
                        # Standoff, gasket, machined seat and socket head.
                        c=p(u,h if h!=.877 else .82)
                        if h==.877:
                            bolts.stem(c,p(u,.90),.011,.011,'IKB Stainless',10)
                        for d,e,r,m in [(.012,.055,.017,'Gunmetal'),(.053,.058,.031,'Seal'),
                                        (.07,.074,.032,'Seal'),(.074,.085,.028,'Stainless'),
                                        (.085,.089,.010,'Gunmetal')]:
                            bolts.stem(c+normal*d,c+normal*e,r,r,'IKB '+m,16 if r>.011 else 6)
        # Secondary grip follows four sloped panels. Short horizontal brackets
        # take load at each upright; all of the original upper rails stay.
        # The original upper return already has two mid-rails.
        def rail(t):
            return Vector((26+.5*t,side*(8.047-.25*t),86.40+(t+1)*1.6/9+.708))
        inward=Vector((-.5,-side,0.)).normalized()
        trim.stem(rail(0)+.112*inward,rail(8)+.112*inward,.021,.021,'IKB Stainless',20)
        for k in range(0,9,2):
            pt=rail(k+.075)
            trim.stem(pt,pt+inward*.112,.012,.012,'IKB Stainless',12)
        for k in range(9):
            # Rim, gasket, opal centre and opposing screws, every other riser.
            if k%2:continue
            centre=Vector((26.+k*.5,2.91*side,86.4+(k+1)*1.6/9-.089))
            def lens(depth,dz=0):
                return centre+Vector((-depth,0,dz))
            for d,e,r,q,m in [(-.006,.028,.064,.065,'Seal'),(.028,.035,.065,.059,'Stainless'),
                                  (.035,.037,.053,.052,'Burnished'),(.037,.038,.046,.046,'Opal')]:
                lights.stem(lens(d),lens(e),r,q,'IKB '+m,32)
            for v in (-.056,.056):
                lights.stem(lens(.035,v),lens(.037,v),.0022,.0022,'IKB Gunmetal',8)
    glass=publish('Green edged balustrade panels',panes)
    glass.visible_shadow=False
    glass['collider']='mesh'
    publish('Laminated edges and grips',trim)
    publish('Stainless standoffs',bolts)
    publish('Recessed stair lenses',lights)


def _lanterns(publish):
    stone,iron,lamps=Form(),Form(),Form()
    for side in (-1,1):
        x=36.98
        y=3.391*side
        # A weathered stone shoe above the retained granite foot.
        for z,w,h in [(.397,.607,.036),(.439,.591,.046),(.681,.562,.436),
                      (.919,.57,.034),(.953,.603,.028),(.986,.51,.036)]:
            stone.box((x,y,88.+z),(w,w,h),'IKB Dressing')
        for z,w,t in [(1.008,.241,.021),(1.035,.195,.042),(1.061,.156,.018),(1.36,.096,.041),
                      (1.913,.091,.046),(2.156,.242,.029),(2.188,.231,.014),(2.58,.263,.024)]:
            iron.stem((x,y,88+z-t*.5),(x,y,88+z+t*.5),w,w*.97,'IKB Black iron',8)
        # Mirrored iron scroll brackets and little beaded ends on each post.
        for s in (-1,1):
            for flip in (-1,1):
                def vec(t):
                    rad=.164*(1.-t)**1.12+.007
                    return Vector((x-.002,y+s*(.17-rad*cos(2.75*pi*t)),89.494+flip*(.201+rad*sin(2.75*pi*t))))
                tail=Vector((x,y+s*.057,89.494+flip*.067))
                for t in np.linspace(0,1,34):
                    q=vec(t)
                    iron.stem(tail,q,.009,.009,'IKB Black iron',7)
                    tail=q
                iron.stem(tail-UP*.016,tail+UP*.016,.019,.016,'IKB Burnished',10)
        for j in range(8):
            def rim(angle,h,r):
                return (x+r*cos(angle),y+r*sin(angle),88.+h)
            t=tau*j/8
            for h,r in [(2.278,.222),(2.515,.237)]:
                iron.stem(rim(t,h,r),rim(t+pi/4,h,r),.008,.008,'IKB Black iron')
            iron.stem(rim(t,2.164,.217),rim(t,2.604,.246),.010,.010,'IKB Black iron')
            iron.stem(rim(t,2.591,.273),rim(t,2.843,.046),.009,.009,'IKB Burnished')
        # Small pitched lanterns, mounted directly on the projecting bay ribs.
        q=side*7.80
        lamps.box((36.448,q,87.37),(.054,.302,.435),'IKB Black iron')
        lamps.box((36.329,q,87.371),(.196,.254,.343),'IKB Opal')
        for z in (87.18,87.224,87.378,87.548):
            lamps.box((36.322,q,z),(.256,.315,.019 if z!=87.18 else .036),'IKB Black iron')
        for j in [-1,0,1]:
            lamps.box((36.219,q+j*.137,87.37),(.024,.023,.36),'IKB Black iron')
        for sign in [-1,1]:
            lamps.box((36.319,q+sign*.081,87.625),(.263,.247,.025),'IKB Black iron',Matrix.Rotation(-sign*.733,3,'X'))
        lamps.stem((36.32,q,87.69),(36.32,q,87.742),.019,.008,'IKB Burnished')
    publish('Lantern masonry shoes',stone,.003)
    publish('Scrollwork and lantern beads',iron)
    publish('Bay lanterns',lamps,.0014)


def _sign(publish):
    # West-facing sign. Screen right is local -Y.
    f=Form()
    axis=Vector((36.695,-3.391,88.697))
    def pt(u,v,depth=0.):
        return axis+Vector((-depth,-u,v))
    def line(a,b,r=.006):
        f.stem(pt(*a,.011),pt(*b,.011),r,r,'IKB Porcelain',9)
    f.box(pt(0,0),(.011,.377,.365),'IKB Porcelain')
    f.box(pt(0,0,.006),(.004,.364,.353),'IKB Accessible')
    for a,b in [((.035,.081),(.151,.081)),((.147,.081),(.09,.137)),((.147,.081),(.09,.025)),
                ((-.002,.0),(-.002,.164)),((-.114,.10),(-.102,.054)),((-.102,.054),(-.058,.054)),
                ((-.058,.054),(-.038,.013)),((-.038,.013),(-.024,.02)),((-.103,.084),(-.064,.084))]:
        line(a,b)
    f.stem(pt(-.116,.129,.009),pt(-.116,.129,.015),.017,.017,'IKB Porcelain',20)
    for i in range(20):
        def ring(t):
            a=1.97+4.03*t
            return (-.105+cos(a)*.053,.049+sin(a)*.048)
        line(ring(i/20),ring((i+1)/20),.0056)
    for word,y in [('Entrance on',-.058),('East Mall',-.129)]:
        data=bpy.data.curves.new('East Mall direction','FONT')
        data.body=word;data.align_y='CENTER';data.resolution_u=5
        ob=bpy.data.objects.new(data.name,data)
        me=bpy.data.meshes.new_from_object(ob)
        scale=.316/max(v.co.x for v in me.vertices) if word.startswith('Entrance') else .057
        coords=[pt(-.157+v.co.x*scale,y+v.co.y*scale,.010) for v in me.vertices]
        faces=[]
        # Font contours may yield collinear triangles at very small sizes.
        for face in me.polygons:
            i,j,k=face.vertices
            area=(coords[j]-coords[i]).cross(coords[k]-coords[i]).length
            if area>1.e-9:faces.append((i,j,k))
        f.add(coords,faces,'IKB Porcelain')
        bpy.data.meshes.remove(me);bpy.data.objects.remove(ob);bpy.data.curves.remove(data)
    publish('East Mall accessible entrance direction',f)


def build(scene):
    assert scene.unit_settings.scale_length==1
    frame=scene.objects['EPSG 32610 · Garden frame']
    assert any('fan stair and paving' in o.name and o.parent==frame for o in scene.objects)
    col=group(scene,'47 | IKB · West arrival','Arrival')
    col['reference']=SOURCE
    col['secondary']='https://ubyssey.ca/news/ikb-reopens-for-bookable-study-space/'
    _finishes()
    def publish(label,f,edge=0):
        origin=np.asarray(f.v).mean(0)
        ob=gm.asset(col,'Arrival | '+label,f,edge,origin)
        ob.parent=frame
        ob.location.y+=Y
        return ob
    _facings(publish)
    _rails(publish)
    _lanterns(publish)
    _sign(publish)
    eye=(21.89,Y+1.55,88.012)
    cam=camera(col,'BarberStair',eye,(35.81,Y,90.455),21.8)
    cam.parent=frame
    bpy.context.view_layer.update()
    result=dict(retained_steps=9,stair_lenses=10,side_panels=22,lantern_shoes=2,
                bay_lanterns=2,meshes=len(col.objects)-1,cameras=['BarberStair'])
    print('Arrival',result,flush=True)
    return result


if __name__=='__main__':
    build(bpy.context.scene)
    dg=bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.collection.children['47 | IKB · West arrival'].objects:
        if obj.type!='MESH':continue
        mesh=obj.evaluated_get(dg).data
        print(obj.name,len(mesh.vertices),min(f.area for f in mesh.polygons))
        assert mesh.uv_layers.active and all(f.area>1.e-13 for f in mesh.polygons)

