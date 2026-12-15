"""VBL10082 FNH, 2205 East Mall. Exterior surfaces in Garden coordinates.

Keep the neighbouring Beaty survey and the original shared wall.
See Documentation/Research/ScienceStudies_Food.md for photo evidence.
"""
from math import atan2, cos, hypot, pi, sin
import random
import bpy
import numpy as np
from mathutils import Matrix, Vector

from Campus_Access import Grade, camera, group
from ScienceStudies_Ocean import Face
from Mall_Earth import SCANS as ESB_SCANS
from Maquette import Form
import Garden_Materials as gm


UID = 'VBL10082'
MODULE = 'FoodMall'
VIEWS = ('FoodFront','FoodAnnex')
TINT = {'Pour':(1.511,1.478,1.421),'Overhang':(1.285,1.266,1.191),
        'Tie recess':(.397,.437,.391),'Splash':(.736,.716,.704),
        'Weather':(.918,.941,.889),'Landing':(1.203,.916,.796)}
SCANS = {**ESB_SCANS,
         **{'FNH | '+k:('Architecture/concrete_wall_007_base.jpg',list(v)) for k,v in TINT.items()}}
RING = (
    (38.014,-459.789),(42.918,-459.800),(44.967,-457.839),(77.478,-457.886),
    (77.475,-459.780),(78.763,-459.782),(78.750,-468.166),(77.454,-468.164),
    (77.451,-469.540),(75.397,-469.537),(75.395,-470.879),(70.845,-475.480),
    (70.837,-481.792),(72.632,-483.808),(77.711,-483.814),(77.706,-487.954),
    (75.897,-487.952),(75.886,-495.623),(99.525,-495.657),(99.535,-488.058),
    (97.305,-488.055),(97.310,-484.901),(96.297,-484.899),(96.298,-484.030),
    (96.641,-484.030),(96.642,-483.346),(95.347,-483.345),(95.399,-446.811),
    (96.766,-445.568),(96.772,-440.909),(95.935,-440.908),(95.938,-439.302),
    (43.738,-439.228),(43.729,-445.300),(37.988,-450.838))


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    survey=next(o for o in scene.objects if o.name.startswith('BLD_FNH_'))
    assert survey['uid']==UID and scene.unit_settings.scale_length==1.
    local=world.inverted()@survey.matrix_world
    crown=[local@v.co for v in survey.data.vertices if (local@v.co).z>106.]
    assert len(crown)==len(RING)
    ring=[min(crown,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    error=max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(ring,RING))
    peak=ring[0].z
    assert error<.002 and abs(peak-107.2049)<.002
    xy=[tuple(p.xy) for p in ring]
    col=group(scene,'126 | East Mall · Food, Nutrition and Health',MODULE)
    col['source_uid']=UID
    col['sources']='UBC Facilities 44900, UBCPT annex, UBC Admissions, LFS, NRCan DSM and UBCV'
    stats=dict(uid=UID,views=VIEWS,gis_error_m=round(error,5),doors={},windows=0,pavers=0)
    rng=random.Random(10082)

    def ground(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def asset(title,f,edge=0.,solid=False):
        obj=gm.asset(col,'FNH | '+title,f,edge,np.mean(f.v,axis=0))
        obj.parent=frame
        if edge:
            obj.modifiers[0].segments=2
        if solid:
            obj['collider']='mesh'
        return obj

    def solid(title,p,d,angle=0.,axis='Z'):
        obj=bpy.data.objects.new('FNH | '+title,None)
        col.objects.link(obj)
        obj.parent=frame
        obj.location=p
        obj.rotation_euler=Matrix.Rotation(angle,3,axis).to_euler()
        obj.empty_display_size=.033
        obj['collider']='box'
        obj['size_m']=list(d)

    def use(label,step=1.):
        key='fnh_'+label
        gm.materials[key]=bpy.data.materials[label]
        gm.meters[key]=step
        return key

    def scan(k):
        label='FNH | '+k
        m=bpy.data.materials['Garden | Coping'].copy()
        m.name=label
        tint=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                  and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        tint.inputs[2].default_value=(*TINT[k],1.)
        return use(label,3.456)

    def paint(k,c,rough=.424,metal=.12):
        key='fnh_'+k
        gm.basic(key,c,rough,metal,'FNH | '+k)
        return key

    pale,cast,plug,splash,wet,tile=map(scan,TINT)
    walk=use('Earth | Broom finish',3.74)
    glulam,honey=[use('Earth | '+k,2.54) for k in ('Glulam','Honey')]
    zinc,alu,dark=[use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    soil=use('Garden | Earth',1.51)
    white=use('IBLC | Porcelain')
    opal=use('Barber | Opal')
    gap=use('IBLC | Shadow')
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    enamel=paint('Campus blue',(.007,.027,.128),.289,.238)
    bronze=paint('Dark anodized frames',(.083,.072,.059),.308,.637)
    blue=paint('Cerulean shadowbox',(.122,.229,.351),.239,.427)
    azure=paint('Annex shadowbox',(.142,.244,.341),.241,.428)
    marine=paint('Steel blue caps',(.052,.115,.178),.298,.614)
    ivory=paint('Aluminium sunshades',(.514,.536,.552),.323,.514)
    sky=paint('Wired glass',(.063,.144,.186),.193,.432)

    # The 1982 footprint contains three overhangs at entrances and two
    # light wells. Separate lower walls leave the entrance approaches open.
    shell,slabs,roof,head=Form(),Form(),Form(),Form()
    def mass(f,pts,a,b,k):
        n=len(pts)
        assert sum(x*q-y*p for (x,y),(p,q) in zip(pts,pts[1:]+pts[:1]))>0
        f.add([(x,y,z) for z in (a,b) for x,y in pts],
              [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],k)
        f.add([(x,y,b) for x,y in pts],[tuple(range(n))],wet)
        f.add([(x,y,a) for x,y in pts],[tuple(reversed(range(n)))],cast)

    # The south extension has a slightly higher roof and its own penthouse.
    base=xy[:16]+[xy[20]]+xy[21:27]
    lower=base+[(95.377,-461.613),(91.809,-461.612),(91.806,-449.383),
                (95.393,-449.379)]+xy[27:32]+[(78.979,-439.278),(78.977,-441.687),
                (74.879,-441.686),(74.882,-439.273)]+xy[32:34]+[
                (41.371,-447.588),(41.885,-448.143),(39.152,-450.759),
                (38.624,-450.227),xy[34]]
    upper=base[:]
    upper[-1]=(94.561,-483.344)
    upper += [(94.601,-446.817)]+xy[28:31]+[(95.939,-439.827),(43.734,-439.751)]+xy[33:]
    mass(shell,lower,86.845,94.213,cast)
    mass(shell,upper,94.158,102.819,cast)
    mass(shell,xy[15:21],88.252,103.278,marine)
    original=base+xy[27:]
    mass(roof,original,102.762,102.943,pale)
    for a,b in zip(original,original[1:]+original[:1]):
        wall=Face(a,b)
        wall.box(roof,wall.length/2,.013,102.957,wall.length+.041,.202,.065,zinc)
    roof.box((88.452,-486.327,104.401),(16.519,4.912,2.816),ivory)
    roof.box((88.453,-486.328,105.847),(16.721,5.092,.122),zinc)
    for i in range(12):
        head.box((88.45,-488.803,103.416+i*.209),(16.56,.056,.039),zinc)
    for i in range(4):
        x=92.315+i*.601
        head.stem((x,-486.109,105.823),(x,-486.109,peak),.081,.081,ivory,12)
        head.stem((x,-486.109,peak-.132),(x,-486.109,peak-.094),.091,.091,zinc,12)
    for x,y in ((64.695,-450.548),(84.022,-470.688)):
        head.box((x,y,103.439),(2.331,2.123,1.063),zinc)
        head.box((x,y,104.019),(2.433,2.215,.113),alu)
        for i in range(4):
            xx=x+(i-1.5)*.517
            head.stem((xx,y,104.074),(xx,y,105.191),.109,.109,ivory,12)
    asset('Surveyed shell with three ground recesses',shell,solid=True)
    asset('Main roof, parapets and annex penthouse',roof)
    asset('White flues and standing seams',head)

    lights,frames,screens,weather,plugs=Form(),Form(),Form(),Form(),Form()
    def pane(w,u,d,z,width,height,tone):
        w.box(lights,u,d,z,width,.067,height,glass[tone%5])
        stats['windows']+=1

    def band(w,lo,hi,depth,mat,edge=.156,formwork=True):
        width=w.length
        h=hi-lo
        w.box(slabs,width*.5,depth-edge/2,(lo+hi)*.5,width,edge,h,mat)
        w.box(weather,width*.5,depth+.008,lo+.023,width,.035,.057,wet)
        if not formwork:return
        n=max(1,round(width/2.463))
        for i in range(n):
            u=i*width/n
            if i:
                w.box(weather,u,depth+.005,(lo+hi)/2,.009,.013,h-.063,splash)
            for t in (.188,.812):
                v=u+t*width/n
                for z in (lo+.231,hi-.207):
                    plugs.stem(w.pt(v,depth-.001,z),w.pt(v,depth+.012,z),.019,.018,plug,7)
            if i%3==1 or rng.random()<.229:
                # Rain marks taper away from selected joints.
                top=hi-.019
                bottom=top-rng.uniform(.174,min(.871,h-.093))
                weather.add([w.pt(u+.039,depth+.006,top),w.pt(u+.135,depth+.006,top),
                             w.pt(u+.057,depth+.006,bottom)],[(0,2,1)],wet)

    def ribbon(w,n,lo,hi,d=.047,k=bronze,operable=True):
        pitch=w.length/n
        for j in range(n):
            u=(j+.5)*pitch
            pane(w,u,d,(lo+hi)/2,pitch-.036,hi-lo-.032,(j//3+int(lo))%5)
            w.box(frames,u-pitch/2,d+.071,(lo+hi)/2,.054,.147,hi-lo,k)
            if operable and j%5==2:
                w.box(frames,u+pitch*.245,d+.077,(lo+hi)/2,.058,.147,hi-lo,k)
                w.box(frames,u+pitch*.39,d+.061,lo+.443,pitch*.227,.134,.071,k)
        w.box(frames,w.length,d+.071,(lo+hi)/2,.053,.147,hi-lo,k)
        for z in (lo,hi):
            w.box(frames,w.length/2,d+.069,z,w.length,.159,.082,k)

    east=Face((94.577,-483.314),(94.621,-446.822))
    north=Face((95.921,-439.819),(43.773,-439.744))
    courtyard=Face((44.986,-457.851),(77.461,-457.891))
    west=Face((70.829,-475.509),(70.826,-481.767))
    for wall,n,projection in [(east,28,.789),(north,38,.563),(courtyard,24,.379),(west,5,.272)]:
        band(wall,94.149,95.792,projection,pale,projection+.063)
        band(wall,97.774,99.378,projection,pale,projection+.064)
        ribbon(wall,n,95.792,97.773)
        ribbon(wall,n,99.377,101.396)
        # A narrow daylight slot separates the upper spandrel from its
        # outer concrete edge. Horizontal return webs cast deep shadows.
        band(wall,101.394,102.876,.119,pale,.166)
        if wall is east or wall is north:
            band(wall,102.096,102.897,projection,pale,.167)
            for j in range(n//2+1):
                wall.box(screens,j*wall.length/(n//2),projection/2,102.487,
                         .077,projection+.092,.825,cast)
        else:
            band(wall,102.438,102.91,projection,cast,projection+.072,False)
    # Ground ribbons and basement clerestories on the downhill side.
    for a,b,n,lo,hi in [
        ((95.363,-482.98),(95.379,-462.273),15,92.125,93.643),
        ((95.394,-448.971),(95.402,-447.009),2,91.738,93.727),
        ((95.852,-439.283),(79.347,-439.269),12,92.049,93.705),
        ((74.612,-439.269),(44.242,-439.24),23,91.945,93.671),
        ((90.853,-439.29),(79.49,-439.259),8,88.86,90.524),
        ((74.327,-439.26),(61.552,-439.249),9,89.259,90.527),
        ((45.156,-457.872),(75.71,-457.876),22,92.072,93.788),
        ((70.837,-475.693),(70.843,-481.554),4,92.089,93.675)]:
        w=Face(a,b)
        ribbon(w,n,lo,hi)
        w.box(slabs,w.length/2,.13,lo-.071,w.length+.089,.336,.123,splash)
    return_wall=Face(xy[33],xy[34])
    for lo in (95.792,99.377):
        ribbon(return_wall,6,lo,lo+1.951)
        band(return_wall,lo-1.55,lo,.241,pale,.269)
    for x in (46.229,48.762,51.297):
        niche=Face((x+.677,-439.229),(x-.677,-439.228))
        ribbon(niche,1,90.503,91.457,.062,bronze,False)
        niche.box(slabs,.677,.093,90.439,1.526,.267,.126,splash)


    # The 2006 annex is a separate light blue curtain wall. Two narrow
    # external blades run above each upper vision band and turn the corners.
    for edge,n in [(16,5),(17,15),(18,5)]:
        w=Face(xy[edge],xy[edge+1])
        pitch=w.length/n
        for lo,hi in [(91.967,94.367),(95.961,97.821),(99.636,101.688)]:
            ribbon(w,n,lo,hi,.083,marine,False)
        for i in range(n):
            u=pitch*(i+.5)
            for lo,hi in [(90.932,91.958),(94.358,95.972),(97.813,99.629),(101.683,103.243)]:
                w.box(frames,u,.081,(lo+hi)/2,pitch-.024,.093,hi-lo-.026,azure if i%5==1 else blue)
                w.box(screens,u-.5*pitch,.141,(lo+hi)/2,.033,.042,hi-lo,marine)
                w.box(screens,u,.147,lo,pitch,.079,.041,ivory)
            for z in (97.769,101.611):
                w.box(screens,u,.551,z,pitch,.944,.049,ivory)
                w.box(screens,u,.516,z-.584,pitch,.869,.044,ivory)
                for d0,d1 in ((.179,.912),(.912,.179)):
                    screens.stem(w.pt(u-pitch/2,d0,z),w.pt(u-pitch/2,d1,z-.584),
                                 .022,.022,ivory,6)
        for z in (94.329,95.088,98.634,99.669,103.273):
            w.box(frames,w.length/2,.157,z,w.length+.138,.239,.063,ivory)
        w.box(frames,w.length/2,.093,91.035,w.length,.226,.159,marine)
    # The inset courtyard connector has a glazed, sloped roof. The two
    # visible upper elevations frame the west-facing entrance under it.
    bridge=Face((78.748,-459.785),(78.749,-468.157))
    ribbon(bridge,6,94.216,98.061,.097,bronze)
    ribbon(bridge,6,98.051,101.371,.098,bronze)
    for j in range(6):
        u=bridge.length*(j+.5)/6
        for k in range(2):
            d=.391+.591*k
            a=bridge.pt(u,d,102.412-.518*d)
            screens.box(a,(.667,bridge.length/6-.044,.061),sky,Matrix.Rotation(.478,3,'Y'))
            screens.box(a+Vector((0.,bridge.length/12,0.)),(.699,.063,.109),alu,
                        Matrix.Rotation(.478,3,'Y'))
    for h in (94.19,98.074,101.426,101.804):
        bridge.box(frames,bridge.length/2,.127,h,bridge.length,.219,.121,alu)
    asset('Formed concrete slab edges and sills',slabs)
    asset('Ribbons and annex vision panels',lights)
    asset('Projection fins and roof glass',screens)
    asset('Spandrels, caps and operable vents',frames)
    asset('Tie pockets and grout joints',plugs)
    asset('Rain streaks and discoloured drips',weather)

    doors,hardware,posts,soffit,signs=Form(),Form(),Form(),Form(),Form()
    def letters(text,x,y,z,span,ink=white):
        font=bpy.data.curves.new('FNH temporary','FONT')
        font.body=text
        font.align_x=font.align_y='CENTER'
        font.resolution_u=3
        font.extrude=.018
        obj=bpy.data.objects.new(font.name,font)
        col.objects.link(obj)
        try:
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        factor=span/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        vertices=[(v.co.z*factor,v.co.x*factor,v.co.y*factor) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        mesh.clear_geometry()
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[ink])
        mesh.name='FNH | '+text
        obj=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(obj)
        obj.location=(x,y,z)
        obj.parent=frame

    def door(key,x,y,angle,level,leaves=1):
        w=Face((x,y),(x-sin(angle),y+cos(angle)))
        z=level
        width=1.041*leaves
        w.box(doors,0.,.061,z+1.206,width+.121,.124,2.424,bronze)
        w.box(doors,0.,.071,z+.003,width+.19,.373,.041,alu)
        for i in range(leaves):
            u=(i-(leaves-1)/2)*1.041
            w.box(doors,u,.126,z+1.196,.98,.061,2.216,bronze if key=='194' else glass[(i+2)%5])
            for v in (-.482,.482):
                w.box(hardware,u+v,.17,z+1.179,.096,.116,2.342,bronze)
            for h,t in [(.113,.189),(.911,.084),(2.287,.115)]:
                w.box(hardware,u,.162,z+h,.977,.123,t,bronze)
            handle=u+(.339 if i==0 else -.339)
            w.post(hardware,handle,.291,z+.871,z+1.294,.022,alu,10)
            for h in (.906,1.263):
                hardware.stem(w.pt(handle,.179,z+h),w.pt(handle,.295,z+h),.014,.014,alu)
            w.box(hardware,u,.163,z+1.533,.092,.018,.124,enamel)
        w.box(hardware,0.,.152,z+2.414,width+.171,.151,.162,bronze)
        w.box(hardware,-width/2-.108,.193,z+1.018,.126,.165,.239,zinc)
        w.box(hardware,-width/2-.108,.284,z+1.039,.089,.022,.136,opal)
        solid('Door '+key,w.pt(0.,.13,z+1.245),(.217,width+.149,2.507),angle)
        stats['doors'][key]=[x,y,round(z,4)]
    landing=91.071
    door('677',91.8786,-457.6048,0.,landing,2)
    door('948',91.8492,-452.657,0.,landing,2)
    door('115',78.7684,-462.214,pi,91.067,2)
    door('193',76.9425,-441.5747,pi/2,88.876)
    door('194',39.928,-450.0535,2.342,91.069)
    for lo,hi in [(-461.479,-458.767),(-456.502,-453.798),(-451.537,-449.478)]:
        n=max(1,round(hi-lo))
        for i in range(n):
            y=lo+(hi-lo)*(i+.5)/n
            d=(hi-lo)/n
            doors.box((91.887,y,92.333),(.081,d-.038,2.477),glass[1 if i<2 else 0])
            hardware.box((91.97,y-d/2,92.397),(.126,.073,2.647),bronze)
            hardware.box((91.953,y,91.867),(.141,d,.106),bronze)
    for i in range(10):
        y=-460.928+1.187*i
        doors.box((91.888,y,93.806),(.091,1.129,.546),glass[1])
        hardware.box((91.965,y-.589,93.809),(.102,.062,.552),bronze)
    for z in (93.558,94.069):
        hardware.box((91.939,-455.473,z),(.172,11.902,.096),bronze)
    # A rounded concrete pier separates the two door groups. Keep its
    # opening on the terrain route from the southern, level approach.
    for x,y,r in [(92.672,-455.113,.632),(92.539,-460.594,.472)]:
        posts.stem((x,y,90.778),(x,y,94.211),r,r,cast,32)
        solid('Recess post',(x,y,92.478),(1.798*r,1.798*r,3.449))
    for i in range(88):
        y=-461.512+(i+.5)*.136
        soffit.box((93.571,y,94.086),(3.574,.129,.113),glulam if i%7 else honey)
    for i in range(8):
        y=-470.414+i*3.657
        if -461.60<y<-449.49:
            soffit.stem((94.103,y,93.994),(94.103,y,94.056),.134,.134,zinc,16)
            soffit.stem((94.103,y,93.989),(94.103,y,94.004),.095,.095,opal,16)
    for i in range(259):
        y=-483.237+(i+.5)*.14
        soffit.box((94.979,y,97.749),(.787,.135,.059),glulam if i%4 else honey)
    signs.box((95.442,-452.737,94.627),(.061,1.253,.249),dark)
    signs.box((95.446,-452.708,94.627),(.072,.021,.255),alu)
    letters('2205',95.482,-453.03,94.626,.498)
    letters('East Mall',95.482,-452.418,94.629,.474)
    x,y=98.437,-459.642
    z=ground(x,y)
    for d in (-.937,.937):
        signs.box((x,y+d,z+.781),(.147,.154,1.734),ivory)
    for h,t in [(1.361,.524),(.969,.213),(.728,.192)]:
        signs.box((x,y,z+h),(.112,1.751,t),enamel)
    letters('Food, Nutrition',x+.066,y-.005,z+1.466,1.287)
    letters('& Health Building',x+.066,y,z+1.253,1.424)
    letters('2205 East Mall',x+.066,y-.194,z+.719,1.011)
    solid('Building directory',(x,y,z+.812),(.156,2.016,1.793))
    asset('Five surveyed entrance groups',doors)
    asset('Door rails, access plates and pulls',hardware,.003)
    asset('Concrete entrance piers',posts)
    asset('Stripwood soffits and recessed lights',soffit)
    asset('Building directory and address plates',signs)


    # The existing terrain is higher toward the courtyard. The south
    # walk at mapped entrance 677 can stay continuous alongside the steps.
    stairs,grade,finish,retaining=Form(),Form(),Form(),Form()
    def deck(a,b,c,d,nx,ny,sample,mat=walk,support=True):
        for i in range(nx):
            for j in range(ny):
                xa,xb=a+i*(b-a)/nx,a+(i+1)*(b-a)/nx
                ya,yb=c+j*(d-c)/ny,c+(j+1)*(d-c)/ny
                if support:
                    v=[(x,y,sample(x,y)) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
                    faces=[(0,1,2),(2,3,0)]
                    for k,e in enumerate((j==0,i+1==nx,j+1==ny,i==0)):
                        if e:
                            q=(k+1)%4
                            faces.append((k+4,q+4,q,k))
                    grade.add(v+[(x,y,z-1.22) for x,y,z in v],faces,cast)
                xa+=.005
                xb-=.005
                ya+=.005
                yb-=.005
                v=[(x,y,sample(x,y)+.013) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
                sides=[(k+4,(k+1)%4+4,(k+1)%4,k) for k in range(4)]
                finish.add(v+[(x,y,z-.044) for x,y,z in v],[(0,1,2),(0,2,3)]+sides,
                           mat if rng.random()<.94 else cast)
                stats['pavers']+=1
    hi=94.355
    low=96.271
    south=-455.594
    end=-449.467
    toe=90.503
    depth=(low-hi)/4
    rise=(landing-toe)/4
    for i in range(4):
        z=landing-i*rise
        x=hi+(i+.5)*depth
        central=(south+end)/2
        width=end-south
        stairs.box((x,central,z-.598),(depth,width,1.196),tile)
        stairs.box((x+depth/2-.039,central,z+.003),(.077,width-.019,.019),alu)
        stairs.box((x+depth/2,central,z-.064),(.012,width-.045,.083),wet)
    angle=atan2(rise,depth)
    solid('Continuous inclined support',((low+hi)/2-.058*sin(angle),central,(toe+landing)/2-.058*cos(angle)),
          (hypot(low-hi,landing-toe),width,.116),angle,'Y')
    def level(x,y):
        return landing
    def ramp(x,y):
        f=(x-hi)/(99.247-hi)
        return max(ground(x,y)+.003,landing*(1-f)+f*(ground(99.247,y)+.003))
    def base_apron(x,y):
        f=(x-low)/(99.247-low)
        return max(ground(x,y)+.003,toe*(1-f)+f*(ground(99.247,y)+.003))
    deck(91.872,hi,-459.102,end,6,22,level,tile)
    deck(hi,99.247,-459.102,south,7,6,ramp)
    deck(low,99.247,south,end,5,10,base_apron)
    deck(99.247,107.917,-457.781,end,10,10,ground,walk,False)
    deck(73.77,78.739,-465.42,-461.727,7,5,ground,walk,False)
    deck(75.248,78.669,-441.617,-436.745,4,7,
         lambda x,y:max(ground(x,y)+.003,88.876-(y+441.617)*.109))
    deck(76.034,99.549,-496.641,-495.717,26,1,ground,wet,False)
    endwall=Face((96.362,end),(92.161,end))
    endwall.box(retaining,endwall.length/2,0.,90.451,endwall.length,.243,1.391,cast)
    endwall.box(retaining,endwall.length/2,.017,91.158,endwall.length,.273,.069,pale)
    asset('Four concrete steps with metal nosings',stairs)
    asset('Entrance landings and accessible approach',grade,solid=True)
    asset('North landing edge',retaining,solid=True)
    asset('Jointed forecourt and threshold pavers',finish)



    # Decorative planting at the edge of the existing GIS beds. The
    # hedge stops south of route 6881 and surrounds the sign. Individual
    # low fern fronds break the edge near the path and the marker stone.
    shrubs,fronds,stone=Form(),Form(),Form()
    leaf=[paint('Laurel '+str(i),c,.698,.0) for i,c in enumerate([
        (.019,.048,.012),(.027,.072,.019),(.051,.113,.033),(.096,.161,.052),
        (.163,.241,.084),(.234,.267,.104)])]
    brick=paint('Granite marker',(.219,.223,.189),.819,.013)
    x,y=99.74,-461.684
    z=ground(x,y)
    stone.crown((x,y,z+.317),(.45,.336,.541),brick,rng,2)
    stone.box((x+.759,y,z+.113),(.175,.257,.063),bronze,Matrix.Rotation(.43,3,'Y'))
    stone.box((x+.755,y,z+.141),(.153,.229,.015),zinc,Matrix.Rotation(.43,3,'Y'))
    solid('Marker stone',(x,y,z+.366),(.828,.663,.842))
    for a,b,n,h in [
        ((96.561,-461.137),(98.371,-458.574),10,.745),
        ((96.877,-461.61),(96.817,-482.22),65,.74),
        ((97.873,-462.004),(97.855,-481.26),44,.554),
        ((45.508,-458.606),(72.657,-458.645),56,.634),
        ((46.518,-438.574),(71.969,-438.627),52,.576),
        ((81.515,-437.726),(94.572,-437.723),26,.773),
        ((77.057,-496.916),(98.745,-496.924),45,.314)]:
        for j in range(n):
            t=(j+.5)/n
            x=a[0]+t*(b[0]-a[0])+rng.uniform(-.128,.128)
            y=a[1]+t*(b[1]-a[1])+rng.uniform(-.123,.123)
            z=ground(x,y)
            size=h*rng.uniform(.817,1.229)
            shrubs.crown((x,y,z+size*.416),(.46,.43,size*.628),rng.choice(leaf[:3]),rng,1)
            for i in range(25):
                a0=rng.random()*2*pi
                d=rng.uniform(.103,.397)
                length=rng.uniform(.061,.178)
                p=Vector((x+cos(a0)*d,y+sin(a0)*d,z+size*(1.13-d*.672)))
                r=Matrix.Rotation(a0+rng.uniform(-.821,.821),3,'Z')
                w=length*.21
                v=[p+r@Vector(q) for q in ((-.071,0.,-.122),(.018,-w,.009),
                    (length,0.,.014),(.018,w,.009),(.021,0.,.039))]
                shrubs.add(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choices(leaf,[2,4,6,3,2,1])[0])
    for i in range(43):
        x=97.981+rng.uniform(-.296,.314)
        y=-459.19-.374*i
        z=ground(x,y)
        for j in range(6):
            theta=j*pi/3+rng.uniform(-.391,.391)
            length=rng.uniform(.392,.697)
            w=length*.078
            r=Matrix.Rotation(theta,3,'Z')
            o=Vector((x,y,z-.081))
            pts=[]
            for t in (0.,.243,.596,.839,1.):
                width=w*(.137+.881*sin(pi*t))
                for d in (-1,0,1):
                    pts.append(o+r@Vector((length*t*t,width*d,
                        length*(1.533*t-.687*t*t*t)-width*abs(d)*.456)))
            fronds.add(pts,[(k,k+3,k+4,k+1) for k in range(11) if k%3!=2],rng.choice(leaf[2:]))
    asset('Laurel hedge and low planting',shrubs)
    asset('Arching fern fronds',fronds)
    asset('Garden stone and marker',stone)

    for name,x,y,target,lens in [
        ('FoodFront',106.201,-455.194,(94.396,-455.289,95.419),15.872),
        ('FoodAnnex',74.611,-509.229,(87.951,-495.629,97.271),18.691)]:
        camera(col,name,(x,y,ground(x,y)+1.639),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(**stats,roof_m=[102.943,103.278,105.847],stack_top_m=round(peak,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))
