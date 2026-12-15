"""Physical window-plane coordinates and packed, layered exterior glazing.
Applies to editable exterior modules only. Never touches the linked v014.
R = deep shade and transom bounce, G = roller/venetian blinds, B = scrim.
All masks are original deterministic procedural textures in linear space.
"""
from pathlib import Path
import bpy
import numpy as np
import zlib, math, json, struct

BASE=Path(__file__).resolve().parents[1]
ATLAS=BASE/'Textures/Architecture/WindowLayers.png'
PREFIX='Street | Reflected daylight '
LABEL='Parallax | Window '
N=256

def texture():
    # Tiles have a 12 px guard band. Keep the virtual optical planes behind
    # the glass even as the pedestrian crosses the edge of the reveal.
    data=np.ones((4*N,4*N,4),dtype=np.float32)
    rng=np.random.default_rng(14561)
    v,u=np.mgrid[:N,:N].astype('f')
    x=(u+.5-12)/(N-24)
    y=(v+.5-12)/(N-24)
    def ease(z):return np.clip(z,0,1)
    for k in range(16):
        home=k>=8
        px=k%4*N;py=k//4*N
        tile=data[py:py+N,px:px+N]
        sky=.22+.24*y+.08*np.cos(3*x+k)
        upper=rng.uniform(.62,.88)
        seam=rng.uniform(.16,.83)
        # Dim reflected ceiling and sill, edge shade and indirect light.
        back=sky*(.47+.31*np.sin(math.pi*x)+.21*y)
        back+=.22*ease((y-upper)*40)
        back*=1.-.52*ease((.14-y)*19)
        back*=.88+.12*ease(abs(x-seam)*38)
        if not home:
            back+=.32*ease((.012-abs(y-upper-.078))*145)*ease((.29-abs(x-.49))*70)
            back*=1.-.19*ease((.009-abs(x-seam))*200)
        else:
            back+=.28*np.exp(-((x-seam)**2*11+(y-.35)**2*12))
        # Different stopping heights and louvre pitch. No furniture or room.
        hem=[1.06,.75,.52,.26,.88,.42,.075,.68,1.07,.95,.52,.83,.36,.67,.13,.99][k]
        turns=rng.uniform(36,57)
        thread=(np.cos(2*math.pi*turns*y)+1)*.5
        blind=(.76-.28*thread**3 if k in (1,2,4,5,7,10,13) else .57+.07*np.cos(x*6+k))
        blind=blind*ease((y-hem)*220)*(.74+.26*ease((y-hem-.014)*135))
        blind*=1.-.31*ease((.0045-abs(x-.825))*230)
        left,right=rng.uniform(.06,.33,2) if home else (-.1,-.1)
        if k in (8,10,14):right=-.05
        folds=x*76+.62*np.sin(x*51+y*.7+k)+.23*np.cos(x*115)
        veil=(.5+.18*np.sin(folds)+.092*np.sin(2*folds)+.045*np.cos(3*folds))
        veil*=ease(np.maximum(left-x-.049*np.sin(y*3),x-1+right-.035*np.sin(y*3))*110)
        # Density falls to black beyond the virtual jamb, preventing tile bleed.
        edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
        weight=ease((edge+.031)*28)
        tile[:,:,0]=back*weight
        tile[:,:,1]=blind*weight
        tile[:,:,2]=veil*weight
        tile[:,:,:3]*=1.+rng.normal(0,.023,(N,N,1))
    img=bpy.data.images.new('Window layers | 16 shade patterns',4*N,4*N,alpha=False,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.clip(data,0.,1.).ravel())
    img.update()
    ATLAS.parent.mkdir(exist_ok=True,parents=True)
    img.filepath_raw=str(ATLAS)
    img.file_format='PNG'
    img.save()
    img.pack()
    return img

def finish(img,tone,depth_map=None,background=None):
    """Cycles ray offset in the physical pane tangent frame, metres."""
    mat=bpy.data.materials.get(LABEL+str(tone)) or bpy.data.materials.new(LABEL+str(tone))
    mat.use_nodes=True
    mat.diffuse_color=(.038,.067,.091,1)
    tree=mat.node_tree
    nodes=tree.nodes
    nodes.clear()
    counts={}
    def node(kind,x,label=''):
        n=nodes.new('ShaderNode'+kind)
        n.location=(x*225, -counts.get(x,0)*326)
        counts[x]=counts.get(x,0)+1
        if label:n.label=label
        return n
    def wire(source,socket):
        if isinstance(source,bpy.types.NodeSocket):tree.links.new(source,socket)
        else:socket.default_value=source
    def vec(op,a,b=None,x=0):
        n=node('VectorMath',x);n.operation=op
        wire(a,n.inputs[0])
        if b is not None:wire(b,n.inputs[1])
        return n.outputs[1 if op=='DOT_PRODUCT' else 0]
    def scalar(op,a,b,x):
        n=node('Math',x);n.operation=op
        wire(a,n.inputs[0]);wire(b,n.inputs[1])
        return n.outputs[0]
    def join(a,b,c,x):
        n=node('CombineXYZ',x)
        for i,q in enumerate((a,b,c)):wire(q,n.inputs[i])
        return n.outputs[0]
    geom=node('NewGeometry',-7)
    eye=geom.outputs['Incoming'];normal=geom.outputs['True Normal']
    up=(0,0,1)
    tangent=vec('CROSS_PRODUCT',up,normal,-6)
    facing=scalar('MAXIMUM',vec('DOT_PRODUCT',normal,eye,-5),.26,-4)
    ray=join(vec('DOT_PRODUCT',tangent,eye,-5),vec('DOT_PRODUCT',up,eye,-5),0.,-4)
    # Width and height are quantized in eighths of a metre. The integer
    # part modulo 4 identifies the tile. Unmodified metric UVs elsewhere.
    uv=node('UVMap',-7);uv.uv_map='Metric'
    raw=uv.outputs[0]
    dims=vec('FLOOR',vec('MULTIPLY',raw,(.25,.25,0),-6),x=-5)
    size=vec('MAXIMUM',vec('MULTIPLY',dims,(.125,.125,1),-4),(.4,.4,1),-3)
    tile=vec('SUBTRACT',vec('FLOOR',raw,x=-6),vec('MULTIPLY',dims,(4,4,0),-4),-3)
    coord=vec('FRACTION',raw,x=-5)
    slope=vec('DIVIDE',vec('DIVIDE',ray,facing,-3),size,-2)
    layers=[]
    for i,depth in enumerate((.46,.145,.066)):
        q=vec('SUBTRACT',coord,vec('MULTIPLY',slope,(depth*.90625,)*3,-1),0)
        q=vec('MINIMUM',vec('MAXIMUM',q,(.006,.006,0),1),(.994,.994,0),2)
        atlas=vec('MULTIPLY',vec('ADD',tile,q,3),(.25,.25,0),4)
        tex=node('TexImage',5,'%.0f mm from pane'%(depth*1000))
        tex.image=img;tex.extension='EXTEND'
        wire(atlas,tex.inputs['Vector'])
        split=node('SeparateXYZ',6)
        wire(tex.outputs[0],split.inputs[0])
        layers.append(split.outputs[i])
    # Physical top coat reflects the actual sky and nearby architecture.
    back,blind,veil=layers
    if depth_map:
        from Window_Recess import project
        room,light,photo,weight=project(depth_map,coord,tile,slope,size,(node,wire,scalar,vec),background)
        shade=scalar('MULTIPLY',room,.59,22)
    else:
        shade=scalar('MULTIPLY',back,.48,7)
    if background:
        detail=vec('DOT_PRODUCT',photo,(.2126,.7152,.0722),26)
        detail=scalar('ADD',.08,scalar('MULTIPLY',detail,1.3,27),28)
        shade=scalar('ADD',shade,scalar('MULTIPLY',weight,scalar('SUBTRACT',detail,shade,29),30),31)
    for j,plane in enumerate((blind,veil)):
        shade=scalar('ADD',scalar('MULTIPLY',shade,scalar('SUBTRACT',1.,plane,8+j*3),9+j*3),plane,10+j*3)
    tint=[(.093,.16,.197),(.091,.132,.155),(.12,.172,.184),(.104,.147,.174),(.16,.186,.19)][tone]
    albedo=vec('ADD',vec('MULTIPLY',shade,tint,14),(.009,.017,.023),15)
    shader=node('BsdfPrincipled',16)
    wire(albedo,shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value=.102+.012*tone
    shader.inputs['Metallic'].default_value=.13
    shader.inputs['IOR'].default_value=1.51
    shader.inputs['Coat Weight'].default_value=.13
    shader.inputs['Coat Roughness'].default_value=.088
    if depth_map:
        # Only the lamp and bounced radiance vary with occupancy. Keep
        # structural masks, louvres and drawn curtains in silhouette.
        night=node('Value',22,'Day 0 · Night 1')
        night.name='Window night'
        night.outputs[0].default_value=0.
        def channel(a,i,x):
            n=node('SeparateXYZ',x);wire(a,n.inputs[0]);return n.outputs[i]
        def mul(a,b,x):return scalar('MULTIPLY',a,b,x)
        def add(a,b,x):return scalar('ADD',a,b,x)
        kind=add(mul(channel(tile,0,21),.4331,22),mul(channel(tile,1,21),.7697,22),23)
        choice=scalar('FRACT',kind,0.,24)
        lit=mul(scalar('GREATER_THAN',choice,.47,25),night.outputs[0],26)
        delayed=int(bpy.context.scene['ground_version'][1:])>=23
        if delayed:
            delay=add(vec('DOT_PRODUCT',size,(.179,.283,0.),23),mul(choice,3.173,24),25)
            order=scalar('FRACT',delay,0.,26)
            begin=scalar('SUBTRACT',night.outputs[0],mul(order,.43,26),27)
            phase=scalar('MINIMUM',1.,scalar('MAXIMUM',0.,mul(begin,1.8,27),28),28)
            lit=mul(mul(phase,add(.72,mul(order,.43,26),27),28),scalar('GREATER_THAN',choice,.47,25),29)
        home=scalar('GREATER_THAN',channel(tile,1,23),1.5,24)
        warm=vec('ADD',(1.,.812,.613),vec('MULTIPLY',home,(0.,-.285,-.368),25),26)
        daylight=mul(.034,scalar('SUBTRACT',1.,night.outputs[0],26),27) if delayed else .034
        roof=mul(light,add(daylight,mul(lit,.48,27),28),29)
        bounce=add(mul(mul(room,room,26),.42,27),.008,28)
        glow=add(roof,mul(bounce,lit,29),30)
        for i,screen in enumerate((blind,veil)):
            transmitted=scalar('SUBTRACT',1.,mul(screen,.946,30+i*3),31+i*3)
            diffuse=mul(mul(lit,screen,30+i*3),.026,31+i*3)
            glow=add(mul(glow,transmitted,32+i*3),diffuse,33+i*3)
        emission=vec('MULTIPLY',warm,glow,37)
        sky=vec('MULTIPLY',albedo,scalar('SUBTRACT',.083,mul(night.outputs[0],.079,34),35),36)
        if background:
            # The photo already has lamp colour. Apply a single attenuation
            # for glass and the existing physical blinds and sheer layers.
            energy=mul(lit,add(.38,mul(home,.39,32),33),34)
            for i,screen in enumerate((blind,veil)):
                energy=mul(energy,scalar('SUBTRACT',1.,mul(screen,.946,32+i),34+i),35+i)
            energy=mul(energy,weight,37)
            spill=scalar('SUBTRACT',1.,mul(weight,.94,36),37)
            emission=vec('ADD',vec('MULTIPLY',photo,energy,38),vec('MULTIPLY',emission,spill,38),39)
        wire(vec('ADD',emission,sky,40),shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value=1.
        shader.location=(8850,0)
    else:
        wire(albedo,shader.inputs['Emission Color'])
        shader.inputs['Emission Strength'].default_value=.106
    wire(shader.outputs[0],node('OutputMaterial',41 if depth_map else 18).inputs['Surface'])
    return mat

def backdrops():
    name='Window detail | 16 backdrops'
    image=bpy.data.images.get(name)
    if image is None:
        image=bpy.data.images.load(str(ATLAS.with_name('WindowBackdrops.png')))
        image.name=name
        image.colorspace_settings.name='sRGB'
        image.pack()
    return image


def enrich():
    masks=bpy.data.images['Window layers | 16 shade patterns']
    walls=bpy.data.images['Window depth | structural light masks']
    photo=backdrops()
    return [finish(masks,i,walls,photo) for i in range(5)]


def exterior_finish(materials):
    """Add weathering to the local panes without rebuilding their driven nodes."""
    for material in materials:
        if material.library or material.get("glass_weathering"):continue
        tree=material.node_tree
        shader=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if not shader or shader.inputs['Roughness'].is_linked:continue
        def add(kind,x,y):
            n=tree.nodes.new('ShaderNode'+kind)
            n.location=(shader.location.x+x,shader.location.y+y)
            return n
        def feed(source,slot):
            if isinstance(source,bpy.types.NodeSocket):tree.links.new(source,slot)
            else:slot.default_value=source
        def op(kind,a,b,x,y):
            n=add('Math',x,y)
            n.operation=kind
            feed(a,n.inputs[0]);feed(b,n.inputs[1])
            return n.outputs[0]
        def fade(a,width,x,y):
            n=add('MapRange',x,y)
            n.clamp=True
            n.interpolation_type='SMOOTHSTEP'
            for i,v in enumerate((a,0.,width,1.,0.)):feed(v,n.inputs[i])
            return n.outputs[0]
        # Packed corner UVs use a 12 texel margin, with pane width and
        # height in eighths of a metre and the tile in the two low bits.
        metric=add('UVMap',-3050,-3200)
        metric.uv_map='Metric'
        axes=add('SeparateXYZ',-2830,-3200)
        feed(metric.outputs[0],axes.inputs[0])
        margins=[]
        for axis in range(2):
            raw=axes.outputs[axis]
            y=-3200-axis*530
            dims=op('FLOOR',op('MULTIPLY',raw,.25,-2610,y),0.,-2390,y)
            span=op('MULTIPLY',dims,.125*256/232,-2170,y)
            u=op('FRACT',raw,0.,-2610,y-238)
            other=op('SUBTRACT',1.,u,-2390,y-238)
            nearest=op('MINIMUM',u,other,-2170,y-238)
            margin=op('SUBTRACT',nearest,12/256,-1950,y-238)
            margins.append(op('MULTIPLY',margin,span,-1730,y))
            if axis==1:
                sill=op('MULTIPLY',op('SUBTRACT',u,12/256,-1950,y-495),span,-1730,y-495)
        edge=fade(op('MINIMUM',*margins,-1510,-3200),.034,-1290,-3200)
        low=fade(sill,.066,-1290,-3740)
        rim=op('MULTIPLY',edge,.094,-1070,-3200)
        base=op('MULTIPLY',low,.065,-1070,-3740)
        film=op('ADD',op('ADD',rim,base,-850,-3470),.015,-635,-3470)
        pos=add('NewGeometry',-1290,-4320)
        wash=add('TexNoise',-1070,-4320)
        wash.label="Glass | Rinse marks"
        wash.inputs['Scale'].default_value=3.4
        wash.inputs['Detail'].default_value=2.2
        feed(pos.outputs['Position'],wash.inputs['Vector'])
        strength=op('ADD',op('MULTIPLY',wash.outputs['Fac'],.66,-850,-4250),.50,-635,-4250)
        wear=op('MULTIPLY',film,strength,-418,-3730)
        for i,(slot,gain) in enumerate((('Roughness',1.),('Coat Roughness',.65))):
            port=shader.inputs[slot]
            if port.is_linked:continue
            value=wear if not i else op('MULTIPLY',wear,gain,-418,-4040)
            feed(op('ADD',value,port.default_value,-205,-3530-i*510),port)
        material["glass_weathering"]=1


def apply(scene):
    upgrade=scene.get('ground_version')=='v018'
    if upgrade:
        import Window_Recess
        img=bpy.data.images['Window layers | 16 shade patterns']
        depth_map=Window_Recess.atlas()
    else:
        img=bpy.data.images.get('Window layers | 16 shade patterns') or texture()
        depth_map=bpy.data.images.get('Window depth | structural light masks')
    if "Exterior night" in scene:
        # Do not restore defaults or remove the user's keyed light controls.
        materials=[bpy.data.materials[LABEL+str(i)] for i in range(5)]
        if scene.get("ground_version","")>="v051":
            exterior_finish(materials)
    else:
        materials=enrich() if depth_map and not upgrade else [finish(img,i,depth_map) for i in range(5)]
        if int(scene["ground_version"][1:])>=23:
            from Exterior_Light import install
            install(scene,materials)
    counts={};used=set()
    housing=bytearray()
    restore_homes = scene.get('ground_version')=='v037'
    updated_homes = {'SitkaMall','FraserMall','VistaMall'}
    wings={'Audain | Spruce windows','Arbutus | Panes','Ponderosa North | Glazing'}
    for col in scene.collection.children:
        tag=col.get('godot_module')
        if not tag or col.library or col.hide_render:continue
        if tag in {'NitobeGarden','ParkadeMall','HealthParkade','ThunderbirdGarage','NorthParkadeMall'} and int(scene['ground_version'][1:])>=23:
            from Exterior_Light import diffuse_glass
            diffuse_glass(scene,col,tag=='NitobeGarden')
            continue
        home=col.get('residential_windows',tag in {'HomesMall','NineMall','TamarackMall','HawthornMall','LarkinMall','GreenwayMall','LoganMall','TotemMall','TotemWestMall','SouthCourtMall','LowerTowerMall',
            'LegacyMall','FocalMall','LowerBarsMall','PromontoryMall','CentralBlvd','ArbutusMall','CedarMall','GreenParkMall','AcadiaHomeMall','TennisLaneMall','MelfaMall',
            'GrahamMall','GreenCollegeMall','ExchangeMall','VanierNorth','GreenEastMall',
            'VanierSouth','VanierWest','WesbrookHomeMall','AcademyMall','BinningMall',
            'SitkaMall','FraserMall','VistaMall','GreenwoodMall','TallwoodMall','AxisMall',
            'PanhellenicMall','BrockNorthMall','ArgyllMall','FraternityMall','BrockSouthMall',
            'CorusMall','StratfordMall','FairviewMall','MarineHouses','HampsteadMall',
            'FairviewTwoMall','ThamesMall','GreyMall','FolioHall','MarineOneMall','RegencyMall',
            'CoastApartments','MarineCommonsMall','BalmoralMall','RitsMall','Westpoint','MarineWestMall',
            'ChancellorHall','JamesMall','HamptonHomesMall',
            'RevelstokeMall','AcadiaStreet','OsoyoosEast','OsoyoosSouth','AcadiaRoadside',
            'OrchardWestMall','WebberMall','WordsworthMall','VirtuosoMall','GeorgiaOakMall',
            'ResidencesEastMall','EchoMall'})
        for ob in col.all_objects:
            if ob.type!='MESH' or ob.library or ob.data.library or ob.hide_render:continue
            me=ob.data
            glass={i:int(m.name[-1]) for i,m in enumerate(me.materials)
                if m and m.name.startswith(PREFIX) and m.name[-1] in '01234'}
            relight = restore_homes and tag in updated_homes
            if relight:
                glass={i:int(m.name[-1]) for i,m in enumerate(me.materials)
                       if m and m.name.startswith(LABEL) and m.name[-1] in '01234'}
            if ob.name in wings and int(scene["ground_version"][1:])==31:
                # Ponderosa has six custom glass tones. Keep coloured frit,
                # studio showcases, doors and horizontal balustrades intact.
                glass={i:int(m.name[-1])%5 for i,m in enumerate(me.materials)
                       if m and m.name.startswith('Audain | Glass ') and m.name[-1].isdigit()}
                if glass and 'Metric' not in me.uv_layers:me.uv_layers.new(name='Metric')
            if not glass or 'Metric' not in me.uv_layers:continue
            if any(k in ob.name.lower() for k in ('railing','skylight','guard','balustrade')):continue
            uv=me.uv_layers['Metric']
            faces=0
            for face in me.polygons:
                if face.material_index not in glass:continue
                ids=list(face.loop_indices)
                # Assign a dark outer guard texel to narrow box edges and
                # transoms, so no false aperture appears on a glass return.
                for j in ids:uv.data[j].uv=(8.008,8.008)
                if face.loop_total!=4 or abs(face.normal.z)>.075:continue
                loc=np.array([me.vertices[k].co[:] for k in face.vertices])
                right=np.array([-face.normal.y,face.normal.x,0.])
                right/=np.linalg.norm(right)
                values=np.column_stack([loc@right,loc[:,2]])
                size=values.max(0)-values.min(0)
                if size[0]<.23 or size[1]<.34:continue
                residential=(home or 'Spruce windows' in ob.name) and not any(k in ob.name.lower() for k in ('retail','storefront','shopfront','lobby'))
                code=zlib.crc32((ob.name+':'+str(face.index)).encode())%8+(8 if residential else 0)
                if any(k in ob.name.lower() for k in ('door','portal','entry')):code=0
                used.add(code)
                shift=np.clip(np.rint(size*8),3,96)*4+[code%4,code//4]
                st=shift+12/256+(values-values.min(0))/size*(232/256)
                for j,q in zip(ids,st):uv.data[j].uv=q
                faces+=1
            if faces:
                for slot,tone in glass.items():me.materials[slot]=materials[tone]
                me.update()
                if ob.name in wings or relight:
                    # Keep the published surface order and loop numbering.
                    from Export_Street_Details import array
                    me.calc_loop_triangles()
                    slots=array(me.loop_triangles,'material_index',1,'i')[:,0]
                    loops=array(me.loop_triangles,'loops',3,'i')
                    raw=array(me.uv_layers['Metric'].data,'uv',2)
                    for number,slot in enumerate(np.unique(slots)):
                        if slot not in glass:continue
                        ids=np.unique(loops[slots==slot])
                        src=(tag+'\t'+ob.name+'\t'+str(number)).encode('utf8')
                        housing.extend(struct.pack('<II',len(src),len(ids)))
                        housing.extend(src)
                        housing.extend(raw[ids].astype('<f4').tobytes())
                counts[tag]=counts.get(tag,0)+faces
    if housing:
        name = 'HousingUV.bin' if restore_homes else 'PonderosaUV.bin'
        (BASE/'Godot/World/Street'/name).write_bytes(housing)
    if scene.get('ground_version')=='v017':
        assert len(used)==16 and 'HomesMall' in counts and 'DesignMall' in counts,counts
    print('Parallax faces',counts,flush=True)
    linked={}
    if int(scene['ground_version'][1:])>=22:
        import Window_Frontages
        linked=Window_Frontages.attach(scene,materials)
    return dict(variants=16,linked=linked,depth_m=[2.70,1.04,.145,.066] if depth_map else [.46,.145,.066],faces=counts)


def previous(scene):
    """Transfer only the new window coordinates to the earlier packed meshes.

    The Blender Stream.regular loop ordering is checked against every existing
    position. A different export cannot accidentally consume the lookup.
    """
    from Export_Street_Details import array,axis
    dg=bpy.context.evaluated_depsgraph_get()
    buf=bytearray()
    for edition in ('v015','v016','v017'):
        folder=BASE/'Exports/Central'/edition
        for tag in json.loads((folder/'Modules.json').read_text()):
            if tag=='ResidenceMall':continue
            model=json.loads((folder/tag/(tag+'.json')).read_text(encoding='utf8'))
            with (folder/tag/(tag+'.bin')).open('rb') as file:
                for item in model['geometry']:
                    if not any(row['mat'].startswith(PREFIX) for row in item['layers']):continue
                    obj=scene.objects.get(item['label'])
                    if not obj:continue
                    me=obj.evaluated_get(dg).data
                    if not any(m.name.startswith(LABEL) for m in me.materials):continue
                    me.calc_loop_triangles()
                    slots=array(me.loop_triangles,'material_index',1,'i')[:,0]
                    loops=array(me.loop_triangles,'loops',3,'i')
                    vi=array(me.loops,'vertex_index',1,'i')[:,0]
                    loc=array(me.vertices,'co',3)
                    uv=array(me.uv_layers['Metric'].data,'uv',2)
                    for number,row in enumerate(item['layers']):
                        if not row['mat'].startswith(PREFIX):continue
                        slot=me.materials.find(LABEL+row['mat'][-1])
                        assert slot>=0
                        ids=np.unique(loops[slots==slot])
                        ofs,size=row['xyz']
                        file.seek(ofs)
                        old=np.frombuffer(file.read(size),dtype='<f4').reshape(-1,3)
                        assert np.allclose(axis(loc[vi[ids]]),old,atol=.0002),(tag,obj.name)
                        name=(tag+'\t'+obj.name+'\t'+str(number)).encode('utf8')
                        buf.extend(struct.pack('<II',len(name),len(ids)))
                        buf.extend(name)
                        buf.extend(uv[ids].astype('<f4').tobytes())
    assert len(buf)>10000
    (BASE/'Godot/World/Street/PaneUV.bin').write_bytes(buf)
    print('Window coordinates',len(buf),'bytes',flush=True)


if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    assert bpy.context.scene['ground_version']=='v018'
    previous(bpy.context.scene)

