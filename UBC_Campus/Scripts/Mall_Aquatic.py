"""AERL, UBCV VBL10087. Western approach and shared sheltered court, exterior.
Roof from the retained eight-point GIS massing. The west and south glazing
are compressed against that mass. Entrance IDs 536, 18, 183 are projected
onto it, campus paths 692, lawns 2159, 2206 and 2223. Garden frame in metres.
Photographic checks:
 https://planning.ubc.ca/news/8-iconic-green-buildings-ubc
 https://www.patkau.ca/projects/ubc-aquatic-ecosystems-research-laboratory
 https://bikeep.com/news/ubc-campus-bike-parking-security-network/
F11 faces the neighbouring Beaty entrance. F10 is unconfirmed on the service
side. The bay pitch, visor spans, canopy, furniture and wear are estimates.
"""
from math import sin,cos,pi,tau
import random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

TINTS={'Limestone':(1.83,1.77,1.63),'Warm white':(1.97,1.908,1.773),
       'Chalk':(2.014,1.968,1.885),'Sill drip':(1.369,1.345,1.286),
       'Splashed base':(.875,.843,.749),'Lime joint':(1.172,1.149,1.085)}
SCANS={'Aquatic | '+k:('Architecture/concrete_wall_007_base.jpg',list(v)) for k,v in TINTS.items()}
SCANS['Earth | Broom finish']=('Architecture/concrete_wall_007_base.jpg',[1.18,1.153,1.10])

def build(scene):
    col=group(scene,'67 | Main Mall · Aquatic Ecosystems','AquaticMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    shell=next(o for o in scene.objects if o.name.startswith('BLD_AERL_'))
    assert shell['uid']=='VBL10087'
    m=world.inverted()@shell.matrix_world
    V=[m@v.co for v in shell.data.vertices]
    assert abs(V[13].x+51.537)<.005 and abs(V[1].y+433.563)<.005
    col['source_uid']=shell['uid']
    col['source']='UBCV building_entraces 536, 18, 183, pedestrian 692. UBC Planning, Patkau, Bikeep.'
    r=random.Random(10087)
    def g(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(f,title,edge=0):
        o=gm.asset(col,'AERL | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,rot=0):
        o=bpy.data.objects.new('AERL | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler.z=rot
    def use(name,tile=1):
        key='aerl_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        path='Aquatic | '+name
        mat=bpy.data.materials.get(path)
        if mat is None:
            mat=bpy.data.materials[source].copy()
            mat.name=path
            mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mx.inputs[2].default_value=(*SCANS[path][1],1)
        return use(path,tile)
    def finish(name,colour,rough,metal):
        key='aerl_'+name
        mat,bs=gm.basic(key,colour,rough,metal,'Aquatic | '+name)
        if rough<.3:bs.inputs['Coat Weight'].default_value=.39
        return key

    brick,buff,ivory,streak,soil,joint=[tinted('Garden | Coping',k,3.01) for k in TINTS]
    panel=use('Earth | Broom finish',3.33)
    stone=use('Garden | Coping',3.4)
    cast=use('Garden | Cast',3.82)
    white=use('IBLC | Porcelain')
    dark=use('Garden | Slate')
    black=use('IBLC | Shadow')
    zinc=use('Learners | zinc')
    alu=use('Garden | Aluminium')
    opal=use('Barber | Opal')
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]

    bronze=finish('Solar mesh',(.267,.302,.322),.397,.558)
    white_metal=finish('Powder coated',(.477,.495,.511),.34,.286)
    teal=finish('Green frit',(.126,.234,.264),.222,.268)
    blue=finish('Marine',(.009,.029,.104),.34,.163)
    yellow=finish('Dock yellow',(.987,.739,.042),.36,.308)
    red=finish('Hydrant',(.584,.018,.017),.459,.427)
    def letters(body,x,y,z,width,mat,west=False):
        t=bpy.data.curves.new('AERL temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('AERL temporary',t)
        col.objects.link(o)
        try:
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        for v in mesh.vertices:
            u,h,q=v.co*scale
            v.co=(-q,-u,h) if west else (u,-q,h)
        # Tessellate once here to eliminate the collinear font-cap triangles
        # before the scene or Godot exporter sees them.
        mesh.update()
        vertices=[tuple(v.co) for v in mesh.vertices]
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-11]
        mesh.clear_geometry()
        mesh.from_pydata(vertices,[],faces)
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('AERL | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame


    roof=V[0].z
    X=-51.53;Y=-454.16
    brickwork=Form();mass=Form();metal=Form();glazing=Form();blades=Form()
    portal=Form();canopy=Form();piers=Form();site=Form();sign=Form();slabs=Form()
    metrics=dict(face_bricks=0,solar_screens=0,north_lights=0,south_lights=0,paving=0,docks=0)
    def box(f,x,y,z,w,d,h,k):f.box((x,y,z),(w,d,h),k)
    def bar(f,a,b,radius,k,n=10):f.stem(a,b,radius,radius,k,n)
    def pane():return r.choice([panes[0],panes[1],panes[1],panes[3],panes[4]])
    def masonry(x,y,w,z0,z1,west=False):
        # Individual stretcher faces with open grey mortar joints, staggered
        # half bonds, sill drips, edge wetting and splashback at paving level.
        def pos(u,z,d):return (x-d,y-u,z) if west else (x+u,y-d,z)
        size=(.22,w,z1-z0) if west else (w,.22,z1-z0)
        mass.box(pos(w*.5,(z0+z1)/2,-.11),size,joint)
        n=round((z1-z0)/.087)
        pitch=(z1-z0)/n
        j=round(w/.254)
        step=w/j
        for row in range(n):
            z=z0+row*pitch
            for i in range(j+row%2):
                a=(i-.5*(row%2))*step
                u=max(0,a)+.004
                v=min(w,a+step)-.004
                wet=((z1-z)<.21+max(0.,sin(13*u+3*x))**10*.32 or
                     (z1-z)<1.1 and (u<.25 or v>w-.26))
                if z0<94 and z<93.21+.12*sin(u*1.368):k=soil
                elif wet and r.random()<.784:k=streak
                else:k=r.choice((brick,brick,buff,buff,buff,ivory))
                d=r.uniform(.0049,.0076)
                brickwork.add([pos(a1,z1_,d) for a1,z1_ in [(u,z+.004),(v,z+.004),
                    (v,z+pitch-.004),(u,z+pitch-.004)]],[(0,1,2,3)],k)
                metrics['face_bricks']+=1
    # West elevation. A projecting clear stair slot joins two white end walls.
    masonry(-50.081,-433.389,11.59,92.71,111.823,True)
    masonry(-51.762,-447.69,6.77,98.68,111.823,True)
    masonry(-51.762,-447.69,2.58,92.773,98.68,True)
    box(mass,-51.003,-444.611,102.765,2.116,.177,19.253,dark)
    box(mass,-51.695,-446.097,102.562,.164,3.10,19.714,dark)
    for i in range(8):
        z=92.993+2.425*(i+.5)
        for j in range(2):
            box(glazing,-51.797,-444.606-(j+.5)*1.55,z,.075,1.532,2.398,teal if i==7 else pane())
        box(glazing,-50.922,-444.485,z,1.823,.101,2.403,pane())
        box(metal,-51.852,-446.16,z+1.21,.059,3.135,.036,alu)
        box(metal,-50.931,-444.429,z+1.21,1.864,.043,.036,alu)
    for y in (-444.592,-446.156,-447.691):
        box(metal,-51.846,y,102.702,.084,.071,19.54,alu)
    for x,y,w,d in [(-51.76,-447.72,2.057,6.824),(-50.083,-433.388,1.69,11.259)]:
        box(metal,x+w/2,y-d/2,111.85,w,d,.094,alu)
    box(metal,-50.936,-446.091,112.445,1.903,3.391,.129,alu)
    for j in range(4):
        y=-450.287-(j+.5)*1.028
        box(glazing,-51.799,y,95.849,.081,1.015,5.798,pane())
        box(metal,-51.843,y+.509,95.853,.143,.056,5.813,alu)
    box(metal,-51.845,-452.367,95.634,.141,4.242,.114,zinc)
    solid('West end',(-50.019,-439.023,95.32),(.362,11.24,5.045))
    solid('Atrium end',(-51.772,-449.472,95.32),(.277,9.927,5.045))
    solid('Atrium corner',(-50.899,-444.648,95.32),(1.868,.325,5.045))
    # Long north ribbon. Two inset sash types alternate under a narrow cap.
    for level in range(4):
        low=93.454+4.519*level
        btm=90.345 if not level else low-1.481
        box(mass,-16.749,-433.432,(btm+low)*.5,66.522,.243,low-btm,stone if not level else white_metal)
        box(metal,-16.754,-433.286,low,66.59,.134,.103,zinc)
        for j in range(44):
            pitch=66.49/44
            x=-50.01+(j+.5)*pitch
            box(glazing,x,-433.357,low+1.525,pitch-.019,.083,3.084,pane())
            box(metal,x-pitch/2,-433.289,low+1.533,.064,.116,3.129,alu)
            box(metal,x,-433.298,low+(1.142 if j%2 else 2.135),pitch,.064,.065,alu)
            if not j%2:box(glazing,x,-433.297,low+2.589,pitch-.084,.044,.824,teal)
            metrics['north_lights']+=1
    box(mass,-16.749,-433.423,111.018,66.602,.263,1.639,white_metal)
    box(metal,-16.749,-433.377,111.837,66.665,.408,.119,zinc)
    solid('North curtain',(-16.771,-433.423,93.461),(66.527,.355,6.541))
    # The southern glazed arcade is shallower than in the photographs:
    # keep both the solid survey base and the former envelope inside it.
    lo=-51.776;hi=18.142
    span=hi-lo
    bay=span/24
    box(mass,(lo+hi)/2,Y-.116,97.62,span,.181,15.099,black)
    solid('South curtain',((lo+hi)/2,-454.368,93.461),(span,.379,6.629))
    for i in range(48):
        x=lo+(i+.5)*bay/2
        top=98.723 if i<11 else 96.48
        box(glazing,x,-454.416,(top+90.24)/2,bay/2-.012,.082,top-90.24,pane())
        box(metal,x-bay*.25,-454.457,(top+90.24)/2,.061,.127,top-90.24,alu)
        box(metal,x,-454.454,top-.452,bay/2,.11,.052,alu)
    # The atrium end terminates flush with the shared shelter. The long run
    # beyond it has a deeper reveal and its own slender exposed concrete fins.
    for a,b,depth in [(lo,-35.756,-454.573),(-35.756,hi,-455.735)]:
        width=b-a
        x=(a+b)*.5
        box(mass,x,(depth+Y)*.5,103.985,width,Y-depth,15.597,white_metal if a>lo else brick)
        if a==lo:
            # This header clears the taller glazed entrances.
            for j in range(8):
                box(glazing,a+(j+.5)*width/8,depth-.052,97.356,width/8-.038,.082,2.805,pane())
        else:
            for i in range(10):
                q=a+(b-a)/10*(i+.5)
                box(metal,q,depth-.076,96.998,width/10-.014,.163,1.278,white_metal)
                lamp=(q,depth+.512,96.137)
                bar(metal,lamp,(q,lamp[1],96.198),.095,opal,12)
        for z in (99.089,103.32,107.551):
            if z>100:masonry(a,depth-.181,width,z-1.729,z-.006)
            elif a>lo:masonry(a,depth-.181,width,97.66,99.078)
            top=z+2.516
            box(metal,x,depth-.161,z,width,.243,.089,zinc)
            box(metal,x,depth-.14,top,width,.251,.115,alu)
            n=round(width/2.87)
            for j in range(n):
                lane=width/n
                q=a+lane*(j+.5)
                metrics['south_lights']+=1
                for frac,w in ((-.197,.592),(.291,.373)):
                    box(glazing,q+frac*lane,depth-.135,z+1.261,lane*w,.069,2.479,pane())
                for shift in (-.5,.104,.481):
                    box(metal,q+shift*lane,depth-.185,z+1.25,.068,.127,2.516,white_metal)
                box(metal,q+lane*.295,depth-.171,z+.18,lane*.37,.08,.056,alu)
                # Ribbed metal solar screen and tension rod under each sill.
                metrics['solar_screens']+=1
                for step in range(9):
                    box(blades,q,depth-.287-step*.116,top-.069,lane-.023,.082,.032,bronze)
                box(blades,q,depth-1.238,top-.064,lane,.08,.088,dark)
                box(blades,q-lane/2,depth-.711,top-.084,.054,1.13,.101,alu)
                bar(blades,(q-lane/2,depth-1.19,top),(q-lane/2,depth-.173,top+1.012),.015,zinc,6)
        masonry(a,depth-.181,width,110.071,111.794)
        box(metal,x,depth-.104,111.831,width,.336,.109,alu)
    for i in range(11):
        x=-35.612+i*5.35
        z=g(x,-455.555)
        box(piers,x,-455.046,(96.218+z)/2,.298,1.436,96.391-z,cast)
        box(piers,x,-455.083,z+.065,.303,1.424,.176,soil)
        solid('Arcade pier',(x,-455.046,(96.218+z)/2),(.311,1.427,96.339-z))
    # Two pairs on the south plaza. One separate north service entrance.
    for label,x,y,signum,n in [('Main doors',-37.436,-454.52,-1,2),
                                ('Exit',-46.06,-454.52,-1,2),
                                ('North side',-43.28,-433.201,1,1)]:
        z=g(x,y+signum*.127)
        def door_box(dx,offset,h,w,d,rise,k):
            box(portal,x+dx,y+offset*signum,z+h,w,d,rise,k)
        door_box(0,0,1.247,n+1.187,.115,2.545,dark)
        for i in range(n):
            a=i-(n-1)*.5
            door_box(a,.075,1.236,.936,.079,2.292,panes[3])
            for u in (-.471,.471):door_box(a+u,.106,1.23,.067,.087,2.439,alu)
            for dz,dh in ((.143,.212),(.944,.093),(2.382,.119)):
                door_box(a,.107,dz,.944,.102,dh,alu)
            h=a+(.358 if not i else -.358)
            bar(portal,(x+h,y+.248*signum,z+.657),(x+h,y+.248*signum,z+1.271),.021,alu)
            for dz in (.692,1.232):door_box(h,.188,dz,.041,.125,.041,alu)
        for sg in (-1,1):
            door_box((n*.5+.271)*sg,.068,1.212,.521,.072,2.334,pane())
            door_box((n*.5+.533)*sg,.107,1.23,.06,.103,2.435,alu)
        door_box(0,.08,2.454,n+1.185,.221,.126,white_metal)
        door_box(0,.063,.026,n+1.159,.274,.052,zinc)
        solid(label,(x,y+.055*signum,z+1.235),(n+1.209,.208,2.482))
    # Fully cover the archival inferred entrance visor and both hangers.
    box(portal,-37.436,-454.937,95.622,3.383,.941,.302,dark)
    box(portal,-37.436,-455.403,95.774,3.44,.047,.053,alu)
    letters('2202  MAIN MALL',-37.436,-455.418,95.612,1.704,white)
    for text,z,w in [('Aquatic Ecosystems',94.631,.635),('Research Laboratory',94.552,.641),('(AERL)',94.469,.237)]:
        letters(text,-37.97,-454.648,z,w,white)
    # Broad shared shelter to the adjacent Beaty entrance. It remains open
    # for the north/south and east/west pedestrian axes through the columns.
    for a in (-49.30,-43.48,-36.18):
        for y in (-457.70,-466.30):
            z=g(a,y)
            box(piers,a,y,(98.541+z)/2,.371,.406,98.713-z,cast)
            box(piers,a,y,z+.099,.377,.412,.264,soil)
            box(metal,a,y,98.345,.422,.456,.156,zinc)
            solid('Shelter post',(a,y,(98.36+z)/2),(.379,.415,98.48-z))
        box(canopy,a,-461.91,98.489,.264,15.247,.286,alu)
    for y in (-457.7,-466.3):
        box(canopy,-43.64,y,98.452,15.903,.237,.248,zinc)
    box(canopy,-43.604,-461.932,98.821,15.981,15.373,.356,dark)
    for i in range(14):
        x=-51.574+(i+.5)*1.138
        for j in range(8):
            y=-469.59+(j+.5)*1.911
            box(canopy,x,y,98.632,1.124,1.892,.093,bronze if i in (0,13) else zinc)
            if i%3==1 and j%2:
                bar(canopy,(x,y,98.524),(x,y,98.615),.118,dark,12)
                bar(canopy,(x,y,98.512),(x,y,98.532),.098,opal,12)
    for x in (-51.613,-35.587):
        box(canopy,x,-461.928,98.855,.068,15.424,.321,white_metal)
        box(canopy,x,-461.928,98.659,.068,15.424,.059,zinc)
    letters('AQUATIC ECOSYSTEMS',-51.67,-457.669,98.855,3.267,dark,True)
    letters('BEATY BIODIVERSITY CENTRE',-51.67,-465.761,98.855,4.923,dark,True)
    box(sign,-51.789,-449.519,96.134,.064,.851,.327,dark)
    letters('2202',-51.83,-449.519,96.145,.604,white,True)
    # Pedestrian 692, only the northern half of the shared plaza. Saw cuts
    # and edge thickness on the sampled TIN, the original walk collider stays.
    def slab(x0,x1,y0,y1,skew=0.):
        a=x0+.004;b=x1-.004
        c=y0+.004;d=y1-.004
        q=[(a,c),(b,c+skew),(b,d+skew),(a,d)]
        top=[(x,y,g(x,y)+.015) for x,y in q]
        slabs.add(top+[(x,y,z-.065) for x,y,z in top],
                  [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],r.choice((panel,panel,stone)))
        metrics['paving']+=1
    xs=[-65.5,-63.15,-60.85]+[-58.55+2.3*i for i in range(10)]+[-35.65,-33.35,-31.05,-28.75,-26.45,-25.49]
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        ys=[-462.,-460.215]
        if 3<=i<=12:
            ys.extend([-458.4,-456.60,-454.261])
            if i<6:ys.extend([-452.422,-450.341])
        for c,d in zip(ys,ys[1:]):slab(a,b,c,d)
    for j in range(5):
        a=-65.488+1.383*j
        z=-449.778-.552*(a+65.5)
        for step in (0,1):slab(a,a+1.383,z+1.152*step,z+1.152*(step+1),-.7634)
    for j in range(13):
        x=-65.475+1.922*j
        for y in (-433.492,-431.878):slab(x,x+1.922,y,y+1.614)
    # Bike parking in the concrete apron west of the stair slot.
    for i in range(6):
        x=-54.96+.518*i
        y=-451.105
        z=g(x,y)
        pts=[(x,y-.37,z-.03),(x,y-.37,z+.677)]
        pts.extend((x,y-.37*cos(j*pi/12),z+.677+.245*sin(j*pi/12)) for j in range(1,13))
        pts.append((x,y+.37,z-.03))
        for p,q in zip(pts,pts[1:]):bar(site,p,q,.027,zinc,8)
        solid('Cycle stand',(x,y,z+.445),(.07,.79,.95))
    # Ten solar lock loops shown in Bikeep's plaza photograph.
    for i in range(10):
        x=-35.173+.966*i
        y=-460.693
        z=g(x,y)
        box(site,x,y,z+.498,.123,.153,1.038,dark)
        box(site,x+.08,y,z+.047,.344,.203,.074,zinc)
        box(site,x,y,z+1.032,.115,.16,.03,teal)
        box(site,x,y-.083,z+.797,.056,.013,.067,white)
        pts=[(0,.39),(.177,.392),(.238,.47),(.238,.903),(.203,.977),(.131,.981),(0,.925)]
        for (dx,h),(u,k) in zip(pts,pts[1:]):
            bar(site,(x+dx,y,z+h),(x+u,y,z+k),.019,yellow,8)
        solid('Cycle dock',(x+.091,y,z+.524),(.337,.195,1.04))
        metrics['docks']+=1
    # Red hydrant and the two-leg UBC address marker face Main Mall.
    x,y=-58.1,-459.76
    z=g(x,y)
    for a,b,rad,k in [(-.03,.097,.173,dark),(.058,.766,.121,red),(.669,.771,.162,yellow),
                       (.756,.882,.134,red),(.868,.935,.058,yellow)]:
        bar(site,(x,y,z+a),(x,y,z+b),rad,k,14)
    bar(site,(x,y-.193,z+.519),(x,y+.193,z+.519),.082,red)
    bar(site,(x-.194,y,z+.462),(x,y,z+.462),.091,red)
    solid('Hydrant',(x,y,z+.455),(.381,.39,.961))
    x,y=-56.73,-448.922
    z=g(x,y)
    for d in (-.89,.89):box(sign,x,y+d,z+.622,.059,.065,1.356,zinc)
    box(sign,x,y,z+.864,.072,1.744,.748,blue)
    for msg,d,w in [('Aquatic Ecosystems',1.072,1.368),('Research Laboratory',.89,1.443),('2202  Main Mall',.619,.827)]:
        letters(msg,x-.048,y,z+d,w,white,True)
    box(sign,x-.041,y,z+.753,.009,1.565,.013,white)
    solid('Address',(x,y,z+.639),(.116,1.878,1.347))
    for f,name,edge in [(mass,'End walls and shadow joints',0),(brickwork,'White running bond',0),
          (metal,'Anodized rails and sills',0),(glazing,'Clerestory and atrium slot',0),
          (blades,'Sun screens and stays',0),(portal,'Glazed entrances',.002),
          (canopy,'Shelter and soffit lights',0),(piers,'Concrete piers',.005),
          (slabs,'Paved approach and north passage',0),(site,'Cycle parking and hydrant',0),
          (sign,'Wayfinding',0)]:
        put(f,name,edge)
    # Strip of irregular tips at the mapped lawn edges. Keep the existing
    # surveyed trees and the rest of the streaming sward untouched.
    verts=[];colors=[];faces=[]
    for j in range(1548):
        if j<650:x,y=r.uniform(-65.37,-58.64),-460.169+r.random()*.139
        elif j<1040:x,y=r.uniform(-58.425,-51.832),-450.279+r.random()*.146
        else:x,y=r.uniform(-35.53,-25.58),-460.091+r.random()*.144
        z=g(x,y)-.015
        for p in range(2):
            a=r.uniform(0,tau)
            h=r.uniform(.041,.108)
            v=Vector((.011*cos(a),.011*sin(a),0))
            origin=Vector((x,y,z));k=len(verts)
            verts.extend([origin-v,origin+v,origin+Vector((.029*sin(a),-.029*cos(a),h))])
            faces.append((k,k+1,k+2))
            tone=np.array(r.choice([(.061,.091,.014),(.101,.138,.029),(.155,.172,.05)]))*r.uniform(.66,1.26)
            colors.extend([tone*.32,tone*.57,tone*1.39])
    o=_mesh(col,frame,'Aquatic verge',np.asarray(verts),np.asarray(faces,'i'),
            'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    o.name=o.data.name='AERL | Lawn edges'
    for key,x,y,u,v,h,lens in [('AquaticFront',-42.81,-463.51,-37.436,-454.55,95.725,22.1),
                               ('AquaticPath',-63.16,-461.77,-51.73,-449.63,98.22,20.9)]:
        camera(col,key,(x,y,g(x,y)+1.648),(u,v,h),lens).parent=frame
    return dict(uid=shell['uid'],south_m=69.45,north_m=66.21,west_m=20.61,
                boxes=sum('collider' in o for o in col.objects),doors=5,shared_posts=6,
                cameras=['AquaticFront','AquaticPath'],**metrics)
