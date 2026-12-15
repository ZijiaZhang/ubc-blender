"""Layer the observed running bond over the two Main Mall approaches only."""
import bpy

def build(scene):
    targets=[o for o in scene.objects if o.get('sector_id') in {'SEC_004_013','SEC_004_012'}]
    old=next(m for m in targets[0].data.materials if m.get('surface_index')==17)
    mat=old.copy()
    mat.name='Street | Main Mall granite strip and square court'
    mat['bond_m']=[.28,.14]
    mat['reference']='UBC Studios July 2019 · sizes estimated, core court retained'
    tree=mat.node_tree
    link=tree.links.new
    def node(k,x,y,label=''):
        n=tree.nodes.new('ShaderNode'+k);n.location=(x,y);n.label=label
        return n
    def plug(v,slot):
        if isinstance(v,bpy.types.NodeSocket):link(v,slot)
        else:slot.default_value=v
    def scalar(op,a,b,x,y):
        n=node('Math',x,y)
        n.operation=op;plug(a,n.inputs[0]);plug(b,n.inputs[1])
        return n.outputs[0]
    def mix(a,b,mask,x,y,label,op='MIX'):
        n=node('MixRGB',x,y,label);n.blend_type=op
        for a0,slot in zip([mask,a,b],n.inputs):plug(a0,slot)
        return n.outputs[0]
    def bylabel(k):
        return next(n for n in tree.nodes if n.label==k)
    local=bylabel('Fountain centre').inputs[0].links[0].from_socket
    axes=node('SeparateXYZ',-5710,1280,'Metres, local to the plaza')
    link(local,axes.inputs[0])
    x,y=axes.outputs[:2]
    def interval(v,a,b,loc):
        lo=scalar('GREATER_THAN',v,a,-5490,loc)
        hi=scalar('LESS_THAN',v,b,-5490,loc-165)
        return scalar('MULTIPLY',lo,hi,-5280,loc)
    north=interval(y,26.77,104.,2030)
    south=interval(y,-94.55,-65.6,1510)
    narrow=interval(x,-83.96,-75.30,1040)
    band=scalar('MAXIMUM',north,south,-5060,1780)
    main=scalar('MULTIPLY',band,narrow,-4850,1710)
    # Local concrete walks have long expansion joints, unlike the inset brick spine.
    walk_n=interval(y,27.0,39.2,670)
    walk_s=interval(y,-65.60,-62.17,220)
    walk_x=interval(x,-75.275,-57.38,-200)
    sn=scalar('MULTIPLY',walk_n,walk_x,-5020,590)
    ss=scalar('MULTIPLY',walk_s,interval(x,-82.56,-55.42,-620),-5020,160)
    walk=scalar('MAXIMUM',sn,ss,-4820,430)
    # A continuous keyed joint on the building side of the concrete ribbon.
    line=scalar('ABSOLUTE',scalar('ADD',y,62.17,-5160,-1010),0.,-4940,-1020)
    trench=scalar('MULTIPLY',line,60.,-4720,-1020)
    stain=scalar('MINIMUM',1.,scalar('ADD',trench,.19,-4500,-1020),-4280,-1020)
    seam=scalar('MULTIPLY',interval(x,-82.56,-62.14,-1420),scalar('LESS_THAN',line,.016,-4480,-1350),-4120,-1280)
    # Shift alternate courses by half a unit. Keep the grid continuous over X/Y=0.
    course=scalar('MULTIPLY',y,1/.14,-5400,2730)
    ident=scalar('FLOOR',course,0.,-5190,2710)
    half=scalar('MULTIPLY',ident,.5,-5000,2710)
    u=scalar('MULTIPLY',x,1/.28,-4990,2930)
    st=node('CombineXYZ',-4560,2800,'Half-lap')
    link(scalar('ADD',u,half,-4770,2890),st.inputs[0]);link(course,st.inputs[1])
    panel=node('VectorMath',-4530,730,'Side paths')
    panel.operation='MULTIPLY';link(local,panel.inputs[0]);panel.inputs[1].default_value=(1/1.72,1/1.72,0.)
    grid=bylabel('Metric grid').outputs[0]
    users=[l.to_socket for l in grid.links]
    blend=mix(grid,st.outputs[0],main,-2670,2530,'Small units')
    result=mix(blend,panel.outputs[0],walk,-2420,2540,'In-place concrete')
    for socket in users:link(result,socket)
    # Keep the actual edge distance for the smaller units, including their chamfer.
    dist=bylabel('Distance to seam in metres')
    uv=bylabel('Within unit').outputs[0]
    sep=node('SeparateXYZ',-3260,-1780)
    link(uv,sep.inputs[0])
    widths=[]
    for i,scale in enumerate((.28,.14)):
        t=-1660-i*410
        rev=scalar('SUBTRACT',1.,sep.outputs[i],-3050,t)
        off=scalar('MINIMUM',sep.outputs[i],rev,-2840,t)
        widths.append(scalar('MULTIPLY',off,scale,-2630,t))
    ds=scalar('MINIMUM',*widths,-2410,-1700)
    dst=scalar('MULTIPLY',ds,1.54,-2160,-1690)
    destinations=[a.to_socket for a in dist.outputs[0].links]
    scaled=scalar('MULTIPLY',dist.outputs[0],2.85,-1700,-2600)
    def lerp(a,b,f,x,y):
        inv=scalar('SUBTRACT',1.,f,x,y)
        p=scalar('MULTIPLY',a,inv,x+210,y)
        q=scalar('MULTIPLY',b,f,x+210,y-175)
        return scalar('ADD',p,q,x+422,y)
    near=lerp(dist.outputs[0],dst,main,-1400,-2020)
    end=lerp(near,scaled,walk,-550,-1990)
    for sock in destinations:link(end,sock)
    b=tree.nodes.get('Principled BSDF')
    slot=b.inputs['Base Color']
    oldcol=slot.links[0].from_socket
    tone=mix((.83,.82,.797,1),(.584,.559,.566,1),main,1945,995,'Traffic discolouration')
    tone=mix(tone,(.97,.979,.97,1),walk,2130,1140,'Washed walk')
    col=mix(oldcol,tone,1.,2430,940,'Local stone','MULTIPLY')
    col=mix(col,stain,seam,2660,940,'Mortar in expansion joint','MULTIPLY')
    link(col,slot)
    for o in targets:
        for i,m in enumerate(o.data.materials):
            if m==old:o.data.materials[i]=mat
    return mat
