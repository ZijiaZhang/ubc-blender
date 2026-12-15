"""Exterior-only context in two Main Mall sightlines, within existing building shells."""
import bpy,math,random
from mathutils import Vector, Matrix
import Garden_Materials as gm
from Maquette import Form

def build(scene):
    col=bpy.data.collections.new('23 | Mall backdrop · glazing and reveals')
    scene.collection.children.link(col)
    rng=random.Random(78076)
    gm.basic('Painted reveal',(.126,.132,.128),.39,.51,'Street | Mullion shadow')
    gm.basic('Spandrel',(.252,.242,.22),.79,0.,'Street | Pale precast spandrel')
    gm.basic('Fascia',(.168,.175,.169),.72,0.,'Street | Pavilion slab edge')
    for i,base in enumerate([(.036,.062,.069),(.051,.069,.077),(.089,.107,.115),(.037,.047,.05),(.112,.127,.123)]):
        m,b=gm.basic('Tint'+str(i),base,.174,.39,'Street | Reflected daylight %d'%i)
        b.inputs['Coat Weight'].default_value=.42
    # Keep the original RSCU envelope, including its exact rotation and corner positions.
    # A glass shell under a concrete roof, seen from the lawn outside the garden.
    pavilion=next(o for o in scene.objects if o.name.startswith('BLD_RSCU_'))
    m,b=gm.basic('Pavilion',(.242,.37,.346),.087,.035,'Street | Glass pavilion · reflection')
    b.inputs['Transmission Weight'].default_value=.84
    b.inputs['IOR'].default_value=1.48
    b.inputs['Coat Weight'].default_value=.24
    for i,slot in enumerate(pavilion.data.materials):
        if 'Ivory' in slot.name:pavilion.data.materials[i]=m
        elif 'Roof' in slot.name:pavilion.data.materials[i]=gm.materials['Fascia']
    pivot=pavilion.matrix_world.translation
    pts=[pavilion.matrix_world@a.co for a in pavilion.data.vertices]
    z0=min(v.z for v in pts);z1=max(v.z for v in pts)
    top=sorted([v for v in pts if v.z>z1-.01],key=lambda v:math.atan2(v.y-pivot.y,v.x-pivot.x))
    assert len(top)==4
    form=Form()
    for start,end in zip(top,top[1:]+top[:1]):
        d=end-start
        L=d.length
        rot=Matrix.Rotation(math.atan2(d.y,d.x),3,'Z')
        def strip(t,z,w,r,h,key,offset=0):
            pos=Vector((start.x,start.y,z))+rot@Vector((t,offset,0))
            form.box(pos,(w,r,h),key,rot)
        strip(L/2,z1-.126,L+.14,.20,.25,'Fascia')
        strip(L/2,z1-.274,L,.145,.058,'Painted reveal')
        strip(L/2,z1-.012,L+.153,.227,.024,'Galvanized')
        strip(L/2,z0+.121,L,.12,.242,'Fascia')
        n=round(L/1.48)
        for j in range(n):
            strip(j*L/n,(z1+z0)*.5,L*.004,.07,z1-z0-.26,'Painted reveal')
        for j in (.093,.907):
            strip(L*j,(z0+z1)*.5,.16,.16,z1-z0-.287,'Fascia',.108)
    ob=gm.asset(col,'RSCU | Glazed perimeter and roof band',form,.002,pivot)
    ob['source']='UBC Reports, 4 September 2003. Estimated exterior only.'
    # Only relief visible from the plaza. Keep building UID, outline, roof and ground as built.
    spec={'CHEM':(3.87,3.12),'HENN':(3.6,3.24),'BUTO':(3.61,2.72),
          'BUCH':(3.65,3.1),'KLIB':(4.13,2.32),'OAB':(3.64,2.8),
          'LASR':(4.1,3.32),'AUDI':(4.12,3.56),'MATH':(3.68,2.69),'MATX':(3.64,2.63),
          'DLAM':(4.15,2.26),'SBUS':(4.24,2.32),'MUSC':(3.79,3.26),'BART':(4.1,4.32)}
    for key,(storey,module) in spec.items():
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+key+'_'))
        f=Form()
        # Tone the exposed blank returns to sit with the rain-darkened courses.
        # Material assignments stay local to these context shells.
        for i,slot in enumerate(ob.data.materials):
            if 'Roof' not in slot.name:
                ob.data.materials[i]=gm.materials['Fascia' if key=='KLIB' else 'Spandrel']
        # Find the actual roof boundary, even where the GIS ring has concavities.
        mesh=ob.data
        points=[ob.matrix_world@v.co for v in mesh.vertices]
        edges={}
        for face in mesh.polygons:
            if face.normal.z<.95:continue
            for i,j in face.edge_keys:
                edges[(i,j)]=edges.get((i,j),0)+1
        bays=0
        for edge,count in edges.items():
            if count!=1:continue
            start,end=[points[i] for i in edge]
            delta=end-start;L=delta.length
            if L<1.9 or abs(delta.z)>.01:continue
            wall=next((p for p in mesh.polygons if abs(p.normal.z)<.1 and edge in p.edge_keys),None)
            if wall is None:continue
            if wall.normal.dot(Vector((delta.y,-delta.x,0)))<0:
                start,end=end,start
                delta=-delta
            rot=Matrix.Rotation(math.atan2(delta.y,delta.x),3,'Z')
            def pan(x,y,z,w,r,h,k):
                f.box(start+rot@Vector((x,-y,z)),(w,r,h),k,rot)
            top=start.z
            n=max(1,round((L-.3)/module));w=(L-.3)/n
            levels=max(1,int((top-85.)/storey))
            for level in range(levels):
                z=-.54-storey*(.48+level)
                tall=storey*(.801 if key=='KLIB' else .528)
                pan(L*.5,.042,z-tall*.5-.063,L,.14,.111,'Spandrel')
                pan(L*.5,.046,z+tall*.5+.063,L,.095,.10,'Painted reveal')
                for j in range(n):
                    t=.15+w*(j+.5)
                    glass=rng.choices([0,1,2,3,4],weights=[29,25,13,23,10])[0]
                    pan(t,.026,z,w-.16,.049,tall,'Tint'+str(glass))
                    pan(t,.066,z,.052,.086,tall,'Painted reveal')
                    pan(t,.063,z+tall*.26,w-.14,.055,.049,'Painted reveal')
                    if j:pan(t-w*.5,.068,z,.156,.147,storey,'Spandrel')
                    bays+=1
            pan(L*.5,.063,-.14,L,.162,.27,'Spandrel')
        if bays:
            cladding=gm.asset(col,key+' | Distant bay study',f,0,ob.matrix_world.translation)
            cladding['window_bays']=bays
            cladding['uid_source']=ob['uid']
            cladding['status']='Approximate repeating exterior rhythm for street views, pending facade survey'
        print('Context bays',key,bays,flush=True)
