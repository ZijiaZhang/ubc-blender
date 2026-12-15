"""6230 Thunderbird Boulevard. See Documentation/Research/ThunderbirdHomes_Tamarack.md.

The pedestrian axis ends inside the GIS eave. Rebuild the hanging porch
around the recorded door instead of moving the entrance out to the roof edge.
"""
from pathlib import Path
from math import sin, cos, tau, ceil
import json
import random
import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
from Maquette import Form
import Garden_Materials as gm


ROOT = Path(__file__).resolve().parents[1]
MODULE = 'TamarackMall'
VIEWS = ['TamarackEntry', 'TamarackCorner']
DOOR = (62.69460,-993.48267)
SCANS = {'Tamarack | '+k: ('Architecture/concrete_wall_007_base.jpg',tint) for k,tint in [
    ('Mortar',[1.066,.914,.85]), ('Masonry 0',[1.314,.682,.522]),
    ('Masonry 1',[1.262,.599,.482]), ('Masonry 2',[1.549,.74,.573]),
    ('Masonry 3',[1.092,.544,.457]), ('Smoke',[.75,.593,.491]),
    ('Shell',[1.759,1.657,1.408]), ('Flag',[.914,.955,1.084]), ('Soffit',[.896,.801,.72])]}


def setup():
    for label,(_,tint) in SCANS.items():
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = label
        mix = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and
                   n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mix.inputs[2].default_value = (*tint,1.)
        key = 'tk_'+label.split(' | ')[1]
        gm.materials[key] = m
        gm.meters[key] = 2.67
    for k,tag in [('rail','Street | Black gasket'), ('alum','Garden | Aluminium'),
                  ('roof','Garden | Slate'), ('shadow','IBLC | Shadow'), ('sash','Campus skin | White'),
                  ('light','Barber | Opal'), ('shade','IBLC | Blind'), ('stone','Garden | Coping')]:
        gm.materials['tk_'+k] = bpy.data.materials[tag]
        gm.meters['tk_'+k] = 2.18
    for j in range(5):
        gm.materials['tk_glass'+str(j)] = bpy.data.materials['Street | Reflected daylight '+str(j)]
        gm.meters['tk_glass'+str(j)] = 1.
    for k,rgb in [('weatherboard',(.233,.192,.176)), ('vent',(.101,.091,.084)),
                  ('frost',(.381,.489,.554)), ('leaf',(.051,.111,.017)),
                  ('olive',(.117,.171,.038)), ('fir',(.028,.062,.023)), ('flower',(.468,.067,.058))]:
        key = 'tk_'+k
        gm.basic(key,rgb,.591,title='Tamarack | '+k)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    inv = world.inverted()
    tin = Grade(scene)
    rng = random.Random(10159)
    door = Vector(DOOR)
    src, = [ob for ob in scene.objects if ob.name.startswith('BLD_TAMK_')]
    assert src['uid']=='VBL10159' and scene.unit_settings.scale_length==1.
    data, = [d for d in json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
             if d['code']=='TAMK']
    vertices = [inv@Vector(v) for v in data['vertices']]
    top = max(p.z for p in vertices)
    matrix = inv@src.matrix_world
    err = max(min((p-q).length for q in [matrix@v.co for v in src.data.vertices]) for p in vertices)
    assert abs(top-110.1308)<.002 and err<.002
    roof = Form()
    edges = {}
    for a,b,c in data['faces']:
        va,vb,vc = [vertices[i] for i in (a,b,c)]
        if va.z==vb.z<vc.z:
            edges[a] = b
        if va.z==vb.z==vc.z==top:
            roof.add([va,vb,vc],[(0,1,2)],'tk_roof')
    j = min(edges,key=lambda i:(vertices[i].xy-Vector((96.34,-1023.24))).length)
    ring = []
    while j in edges:
        ring.append(vertices[j].xy.copy())
        j = edges.pop(j)
    assert len(ring)==86 and (ring[17]-Vector((66.08,-991.74))).length<.03
    setup()
    col = group(scene,'96 | Thunderbird and East Mall · Tamarack House',MODULE)
    col['source_uid'] = 'VBL10159'
    col['sources'] = 'UBC buildings, entrances, routes, landscape_hard 469. UBC Properties Trust and Village Gate Homes 6230.'
    def ground(p):
        return tin(*(world@Vector((*p,0))).xy)
    base = ground(door)+.024
    toe = min(ground(p) for p in ring)-.52
    storey = (top-base-.523)/4
    stats = dict(uid='VBL10159',roof_m=round(top,4),max_xyz_m=round(err,6),
                 doors=0,windows=0,balconies=0,brick=0,boxes=0,cameras=VIEWS)
    body, masonry, frames, flashing, metal, doors, gardens, apron = (Form() for _ in range(8))

    def put(k,f,collide=False,bevel=0.):
        ob = gm.asset(col,'TAMK | '+k,f,bevel,(*door,base))
        ob.parent = frame
        if collide:
            ob['collider']='mesh'
        if bevel:
            ob.modifiers[0].segments=1
        return ob

    def solid(w,d,u,z,depth,span,h,label):
        ob = bpy.data.objects.new('TAMK | '+label,None)
        col.objects.link(ob)
        ob.parent,ob.location = frame,w.p(d,u,z)
        ob.rotation_euler.z = w.angle
        ob['collider'] = 'box'
        ob['size_m'] = [depth,span,h]
        ob.empty_display_size=.038
        stats['boxes'] += 1

    def quad(f,w,d,a,b,z,h,k):
        if b-a>.003 and h-z>.003:
            f.add([w.p(d,u,v) for u,v in ((a,z),(b,z),(b,h),(a,h))],[(0,1,2,3)],k)

    def window(w,t,z,span,h,lights,high=False):
        # These outlines sit inside individual architectural reveals.
        u,v = t-span*.5,t+span*.5
        quad(frames,w,.018,u-.025,v+.025,z-.025,z+h+.025,'tk_shadow')
        pitch = span/lights
        for j in range(lights):
            x = u+j*pitch
            quad(frames,w,.025,x+.014,x+pitch-.014,z,z+h,'tk_glass'+str(rng.randrange(5)))
            if rng.random()<.4:
                drop = rng.uniform(.13,.96)*h
                quad(frames,w,.029,x+.043,x+pitch-.043,z+h-drop,z+h,'tk_shade')
                w.box(frames,.034,x+.5*pitch,z+h-drop,.012,pitch-.074,.023,'tk_alum')
        for j in range(lights+1):
            w.box(frames,.074,u+pitch*j,z+h*.5,.123,.071,h+.092,'tk_sash')
        for level in (z,z+h):
            w.box(frames,.074,t,level,.123,span+.088,.077,'tk_sash')
        w.box(frames,.055,t,z+(h-.491 if high else .479),.061,span,.046,'tk_sash')
        w.box(frames,.12,t,z-.066,.22,span+.17,.064,'tk_stone')
        stats['windows'] += 1
        return u-.04,v+.04,z-.044,z+h+.044

    def brick(w,a,b,low,high,holes):
        for j in range(int((high-low)/.083)):
            z = low+j*.083
            cut = [(s,e) for s,e,h,k in holes if z+.075>h and z<k]
            start = a-.112*(j%2)
            while start<b-.015:
                u,v = max(a,start)+.004,min(b,start+.224)-.004
                for s,e in cut:
                    if u<e and v>s:
                        if u<s:
                            v=min(v,s)
                        else:
                            u=max(u,e)
                if v>u+.01:
                    mat = 'tk_Masonry '+str(rng.choice([0,0,1,1,2,3]))
                    if j<3 and rng.random()<.46:
                        mat='tk_Smoke'
                    quad(masonry,w,.156+rng.uniform(-.003,.003),u,v,z,z+.075,mat)
                    stats['brick'] += 1
                start += .224

    def gallery(w,t,z,width,depth):
        r = width*.5
        w.box(metal,depth*.5,t,z-.098,depth,width+.13,.187,'tk_Shell')
        w.box(metal,depth-.024,t,z-.032,.055,width+.159,.061,'tk_alum')
        for u in (t-r,t+r):
            w.box(metal,depth,u,z+.512,.051,.051,1.043,'tk_rail')
            for h in (.081,1.013):
                w.box(metal,depth*.5,u,z+h,depth,.041,.043,'tk_rail')
            for j in range(1,9):
                w.box(metal,depth*j/9,u,z+.545,.016,.016,.936,'tk_rail')
        for h in (.081,.914,1.013):
            w.box(metal,depth,t,z+h,.051,width+.05,.038,'tk_rail')
        n = round(width/.128)
        for j in range(1,n):
            w.box(metal,depth,t-r+width*j/n,z+.49,.017,.017,.827,'tk_rail')
        stats['balconies'] += 1

    # Levels 1 and 4 of the property plan locate the projecting apartment
    # bays. The court is inside the U-shaped outline on the south.
    bays = {0,4,9,13,21,25,30,34,36,43,52,61,70,75,77,82}
    decks = {7,27,39,45,57,65,79}
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        w=Wall(a,b)
        L=w.w
        if i in (16,17,18):
            # Keep the GIS eave above the inset street entrance. Ground level
            # returns and the courtyard-facing door are generated below.
            quad(body,w,0.,0.,L,base+storey-.32,top,'tk_Masonry 0')
            w.box(flashing,.102,L/2,top-.091,.358,L+.076,.19,'tk_Shell')
            continue
        quad(body,w,0.,0.,L,toe,top,'tk_shadow')
        roof_extra = .754 if i in bays|decks else .294
        w.box(flashing,roof_extra*.43,L/2,top-.18,roof_extra+.086,L+.145,.282,'tk_Soffit')
        w.box(flashing,roof_extra*.91,L/2,top-.119,.126,L+.177,.254,'tk_Shell')
        w.box(flashing,roof_extra*.89,L/2,top-.02,.211,L+.21,.054,'tk_roof')
        if L>4.3:
            for j in range(round(L/3.3)):
                u=(j+.5)*L/max(1,round(L/3.3))
                w.box(roof,-.544,u,top+.063,.163,.157,.129,'tk_alum')
                w.box(roof,-.544,u,top+.139,.208,.202,.046,'tk_stone')
        if L<2.63:
            quad(flashing,w,.149,0,L,toe,top,'tk_Shell' if L<1.95 else 'tk_Masonry 0')
            continue
        holes=[]
        count=max(1,round(L/4.689))
        pitch=L/count
        for level in range(4):
            z=base+level*storey
            for j in range(count):
                t=(j+.5)*pitch
                high=i in bays and level>=2
                balcony=i in decks and level>0
                if balcony:
                    width=min(pitch-.73,3.023)
                    gallery(w,t,z,width+.238,1.396)
                    sill=z+.063
                else:
                    width=pitch*(.863 if high else .667 if i in bays else .584)
                    sill=z+(.51 if high else .841)
                if level==0:
                    sill=max(ground(w.p(.27,t,0).xy)+.54,sill)
                h=z+storey-(.549 if high else .757)-sill
                if h>.61:
                    holes.append(window(w,t,sill,width,h,3 if width>2.42 else 2,high))
                if not high and pitch>3.4:
                    u=t+pitch*.426
                    w.box(flashing,.183,u,z+storey-.61,.126,.261,.126,'tk_vent')
                    for k in range(3):
                        w.box(flashing,.248,u,z+storey-.654+k*.039,.016,.234,.017,'tk_alum')
        # Narrow concrete band below the upper framed bays. Horizontal
        # weatherboards finish the recessed wings between the projections.
        split=base+(2 if i in bays else 1)*storey
        if i in bays:
            for j in range(count+1):
                w.box(flashing,.184,min(L-.05,max(.05,pitch*j)),(top+split)*.5,.16,.132,top-split,'tk_Shell')
            for y in (split,split+storey,top-.394):
                w.box(flashing,.192,L*.5,y,.194,L+.167,.186,'tk_Shell')
        brick(w,0.,L,base+.241,split,holes)
        levels=sorted({toe,base+.241,split,top,*[z for region in holes for z in region[2:]]})
        for low,high in zip(levels,levels[1:]):
            finish=('tk_Smoke' if low<base+.241 else 'tk_Mortar' if low<split
                    else 'tk_Shell' if i in bays else 'tk_weatherboard')
            u=0.
            for s,e,b0,b1 in sorted(holes)+[(L,L,low,high)]:
                if high<=b0 or low>=b1:
                    continue
                quad(flashing,w,.142,u,s,low,high,finish)
                if finish=='tk_weatherboard':
                    for n in range(ceil((low-split)/.153),ceil((high-split)/.153)):
                        y=split+n*.153
                        quad(flashing,w,.149,u,s,y,min(y+.011,high),'tk_vent')
                u=max(u,e)
        if L>7.6:
            u=.19
            h=ground(w.p(.263,u,0).xy)+.106
            w.rod(flashing,.25,u,h,.25,u,top-.167,.048,'tk_vent')
            for j in range(4):
                w.box(flashing,.248,u,h+.76+storey*j,.132,.124,.038,'tk_alum')
    for j,p in enumerate(ring):
        a,b = Wall(ring[j-1],p),Wall(p,ring[(j+1)%len(ring)])
        u,v = a.p(.143,a.w,0).xy,b.p(.143,0.,0).xy
        if (u-v).length>.004:
            quad(flashing,Wall(u,v),0.,0.,(u-v).length,base+storey-.32 if j in (16,17,18,19) else toe,top,'tk_Shell')

    # The project photo shows an asymmetric masonry frame, a translucent
    # three-light upper screen, and two open rail bays beside the lobby.
    north = Wall(door,door+Vector((-1.,0.)))
    B=north.box
    porch=base+storey-.32
    for a,b in ((ring[16],ring[19]),(ring[19],Vector((60.91,DOOR[1]))),
                (Vector((66.07,DOOR[1])),ring[16])):
        w=Wall(a,b)
        quad(body,w,0.,0.,w.w,toe,porch,'tk_shadow')
    B(doors,.014,0.,base+1.293,.096,2.547,2.662,'tk_rail')
    B(doors,.078,0.,base+1.249,.038,2.377,2.398,'tk_glass2')
    for u in (-1.17,-.59,.59,1.17):
        B(doors,.117,u,base+1.256,.083,.076,2.493,'tk_rail')
    for z in (.062,2.26,2.486):
        B(doors,.131,0,base+z,.081,2.402,.085,'tk_rail')
    north.rod(doors,.218,.456,base+.78,.218,.456,base+1.488,.021,'tk_alum')
    for z in (.831,1.442):
        north.rod(doors,.109,.456,base+z,.218,.456,base+z,.018,'tk_alum')
    for u in (-1.598,1.598):
        B(doors,.077,u,base+1.471,.108,.548,3.043,'tk_Masonry 1')
        B(doors,.198,u,base+2.091,.176,.126,.332,'tk_light')
    for u in (-4.31,-1.594,1.604,4.535):
        depth=2.05 if u<2. else 1.521
        B(doors,depth-.318,u,base+1.465,.638,.517,3.004,'tk_Masonry 0')
        solid(north,depth-.318,u,base+1.462,.639,.522,3.061,'Entrance pier')
    B(doors,1.107,.202,porch-.068,2.582,9.622,.173,'tk_Soffit')
    B(doors,2.41,.202,porch+.024,.134,9.698,.343,'tk_Shell')
    B(doors,2.449,.202,porch+.229,.199,9.739,.086,'tk_rail')
    for j in range(9):
        B(doors,1.56,-3.845+j,porch-.153,.165,.156,.032,'tk_light')
    for z in (base+storey,base+2*storey):
        # Dedicated panes and back wall tucked behind the deep front reveal.
        B(doors,1.832,0.,z+storey*.5,.307,3.38,storey,'tk_Shell')
        front=Wall(door+Vector((0,1.996)),door+Vector((-1,1.996)))
        window(front,0.,z+.759,2.323,1.985,3,False)
        gallery(north,-2.93,z,2.31,2.241)
        B(doors,1.853,-4.36,z+storey*.5,.531,.583,storey,'tk_Masonry 0')
    z=base+3*storey
    B(doors,1.892,-1.341,z-.15,.452,6.652,.481,'tk_Masonry 1')
    B(doors,1.857,0.,(top+z)*.5,.357,3.991,top-z,'tk_frost')
    for j in range(4):
        B(doors,2.09,-1.951+j*1.3,(top+z)*.5,.172,.099,4.024,'tk_Shell')
    for j in range(7):
        B(doors,2.089,0.,z+(top-z)*j/6,.089,3.98,.072,'tk_sash')
    B(doors,1.47,0.,top-.093,2.24,4.65,.201,'tk_rail')
    stats['entrance']=[*DOOR,round(base,4)]
    stats['doors']=1

    # Low stone address panel in the lawn island, inside the surveyed hard
    # surface 469 cutout. Lettering is separate from the black inset.
    sign_z=ground((62.72,-988.456))
    sign=Wall((62.72,-988.456),(61.72,-988.456))
    for j in range(5):
        for k in range(9):
            sign.box(doors,0,(k-4)*.479,sign_z+.112+j*.206,.511,.472,.198,
                     'tk_Flag' if (j+k)%3 else 'tk_stone')
    for s in (-1,1):
        sign.box(doors,0,s*1.941,sign_z+.546,.608,.454,1.212,'tk_stone')
        sign.box(doors,0,s*1.941,sign_z+1.174,.699,.526,.106,'tk_Flag')
    sign.box(doors,.277,0,sign_z+.647,.078,1.727,.426,'tk_rail')
    sign.box(doors,0,0,sign_z+1.032,.584,3.586,.105,'tk_Flag')
    solid(sign,0,0,sign_z+.502,.601,4.319,1.131,'Stone marker')
    for body_text,size,h in [('6230',.184,.732), ('THUNDERBIRD BOULEVARD',.094,.551)]:
        curve=bpy.data.curves.new('Address','FONT')
        curve.body,curve.size,curve.align_x,curve.align_y=body_text,size,'CENTER','CENTER'
        curve.resolution_u=3
        tmp=bpy.data.objects.new('Text',curve)
        col.objects.link(tmp)
        mesh=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(curve)
        mesh.transform((sign.rot@Matrix(((0,0,1),(1,0,0),(0,1,0)))).to_4x4())
        mesh.materials.append(gm.materials['tk_sash'])
        obj=bpy.data.objects.new('TAMK | '+body_text,mesh)
        col.objects.link(obj)
        obj.parent,obj.location=frame,sign.p(.324,0,sign_z+h)

    # Concrete approach slabs around planting bed 1328. Upper landings share
    # a short raised pad. The GIS stair leg crosses the smoothly sampled
    # grade. Use three shallow visual steps over a continuous collision plane.
    entry_walk = [(55.63,-986.56),(56.88,-987.976),(58.73,-989.45),(60.43,-990.509),(62.47,-990.75)]
    access = [(70.02,-986.53),(68.41,-988.517),(66.41,-989.959),(65.25,-990.88),(62.47,-990.75)]
    def path(points):
        for a,b in zip(points,points[1:]):
            w=Wall(a,b)
            n=ceil(w.w/.714)
            for j in range(n):
                t0,t1=w.w*j/n+.008,w.w*(j+1)/n-.008
                v=[w.p(d,t,0).xy for d,t in ((-.667,t0),(.667,t0),(.667,t1),(-.667,t1))]
                apron.add([Vector((*p,ground(p)+.008)) for p in v],[(0,1,2,3)],'tk_Flag')
    path(access)
    path(entry_walk[:2])
    path(entry_walk[3:])
    stair=Wall(entry_walk[1],entry_walk[3])
    low=ground(entry_walk[1])+.028
    high=ground(entry_walk[3])+.067
    h=(high-low)/3
    assert .047<h<.158
    stats['riser_m']=round(h,4)
    slope=Form()
    slope.add([stair.p(d,t,z) for d,t,z in ((-.744,0.,low),(.744,0.,low),(.744,stair.w,high),(-.744,stair.w,high))],
              [(0,1,2,3)],'tk_stone')
    put('Stair support',slope,True)
    for j in range(3):
        z=low+(j+1)*h
        stair.box(apron,0,(j+.5)*stair.w/3,z-.111,1.53,stair.w/3-.008,.222,'tk_Flag')
        stair.box(apron,0,j*stair.w/3+.048,z+.003,1.515,.031,.01,'tk_Smoke')
    for s in (-1,1):
        d=s*.683
        for t,z in ((0.,low),(stair.w,high)):
            stair.rod(metal,d,t,z-.082,d,t,z+.923,.022,'tk_rail')
        stair.rod(metal,d,-.174,low+.914,d,stair.w+.186,high+.937,.024,'tk_rail')
        solid(stair,d,stair.w/2,(low+high)*.5+.454,.063,stair.w+.261,1.031,'Step handrail')
    for j in range(8):
        for k in range(5):
            x,y=58.577+j*1.181,-993.296+k*.677
            apron.box((x,y,ground((x,y))-.053),(1.173,.668,.14),'tk_Flag')
    # Mixed clipped and loose foliage following the paired planting beds
    # and the face of the address marker. Thin folded leaves catch the sun.
    def shrub(x,y,h,r,flowers=False):
        z=ground((x,y))-.047
        for j in range(15):
            theta=j*2.4
            d=r*rng.uniform(.17,.81)
            stem=Vector((x+d*cos(theta),y+d*sin(theta),z+h*rng.uniform(.69,1.08)))
            foot=Vector((x,y,z))
            gardens.stem(foot,stem,.011,.004,'tk_Smoke',5)
            for k in range(12):
                p=foot.lerp(stem,.48+k*.046)
                t=rng.uniform(0,tau)
                blade=Vector((cos(t),sin(t),rng.uniform(-.18,.956)))*rng.uniform(.089,.224)
                across=Vector((-sin(t),cos(t),.067))*.048
                mid=p+blade*.53
                tag='tk_flower' if flowers and k>9 and j%2 else rng.choice(['tk_leaf','tk_olive','tk_fir'])
                gardens.add([p,mid+across,mid+Vector((0,0,.026)),mid-across,p+blade],
                            [(0,2,1),(0,3,2),(2,4,1),(3,4,2)],tag)
    for j in range(16):
        shrub(60.36+j*.314,-987.812,.383,.346,True)
    for j in range(21):
        for x in (43.72+.578*j,69.38+.578*j):
            shrub(x,-989.78+rng.uniform(-.142,.142),rng.uniform(.66,1.03),.576)
    put('GIS stepped roof and metal vents',roof)
    put('Recessed entry and two wings',body,True)['replaces_uid']='VBL10159'
    put('Stretcher courses',masonry)
    put('Eaves and weatherboards',flashing)
    put('Transoms and blind rails',frames)
    put('Apartment guards and handrails',metal)
    put('Address wall and main entrance',doors,bevel=.004)
    put('Aprons and landings',apron)
    put('Low planting and border',gardens)
    for key,eye,target,lens in [
            ('TamarackEntry',(63.562,-977.515),(62.798,-992.59,base+5.88),21.32),
            ('TamarackCorner',(113.25,-981.43),(92.59,-1002.05,base+6.11),27.41)]:
        camera(col,key,(*eye,ground(eye)+1.643),target,lens).parent=frame
    stats['walks']=[]
    for j,pts in enumerate((entry_walk[:2]+entry_walk[3:],access,[(62.47,-990.75),(62.66,-992.863)])):
        for k,(p,q) in enumerate(zip(pts,pts[1:])):
            stats['walks'].append([f'TAMK {j}.{k}',*p,*q,0.,round(ground(p),4),round(ground(q),4)])
    bpy.context.view_layer.update()
    return stats

