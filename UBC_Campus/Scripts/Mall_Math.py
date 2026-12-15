"""1984 / 1986 Mathematics Road. v012 surveyed outer shells and UBC entrances.
C06 and two UBC Studios panoramas, July 2019, CIHM0ogKEICAgIDa_eGd5QE
and CIHM0ogKEICAgIDa_baiKA. Inferred openings and finishes, retained crowns.
https://commons.wikimedia.org/wiki/File:Mathematics_Building_UBC_02.jpg
https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/mathanx/
"""
import bpy,bmesh,random,math
from mathutils import Matrix,Vector
from Maquette import Form
from Campus_Access import Grade,group,camera
import Garden_Materials as gm

SCANS={'Math | Pebbledash':('Architecture/concrete_wall_007_base.jpg',[1.21,1.20,1.14]),
       'Math | Runoff':('Architecture/concrete_wall_007_base.jpg',[.83,.82,.73]),
       'Math | Patch asphalt':('Architecture/gravel_concrete_02_base.jpg',[.32,.305,.29])}
VIEWS=[('MathFront',-148.84,-21.91,(-156.92,-22.536,89.535),17.7),
       ('MathPath',-142.20,-63.64,(-142.533,-73.72,90.974),18.9)]

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    M=frame.matrix_world.copy()
    tin=Grade(scene)
    col=group(scene,'61 | Main Mall · Mathematics','MathMall')
    col['sources']='VBL10229 east / VBL10216 north. C06 + UBC Studios 2019-07'
    rng=random.Random(10229)
    def grade(p):return tin(*(M@Vector(p)).xy)
    def use(name,tile=1.):
        gm.materials[name]=bpy.data.materials[name]
        gm.meters[name]=tile
        return name
    for k in SCANS:
        asphalt=k.endswith('asphalt')
        m=bpy.data.materials['Garden | Grit' if asphalt else 'Garden | Coping'].copy()
        m.name=k
        bs=m.node_tree.nodes.get('Principled BSDF')
        inp=bs.inputs['Base Color']
        orig=inp.links[0].from_socket
        n=m.node_tree.nodes.new('ShaderNodeMixRGB')
        n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
        n.inputs[2].default_value=(*(v/s for v,s in zip(SCANS[k][1],(.95,1.,1.12) if asphalt else (1.03,1.11,1.36))),1)
        m.node_tree.links.new(orig,n.inputs[1]);m.node_tree.links.new(n.outputs[0],inp)
        use(k,2.085 if not asphalt else 1.8)
    stu,stain,pitch=SCANS
    def colour(k,c,r=.69,m=0.):
        gm.basic('Ma'+k,c,r,m,'Math | '+k)
        return 'Ma'+k
    ink=use('IBLC | Shadow')
    white=colour('Linseed paint',(.565,.552,.499),.51)
    green=colour('Oxidized flashing',(.134,.156,.119),.47,.41)
    oak=colour('Mahogany',(.078,.031,.019),.46)
    blind=colour('Canvas',(.327,.317,.259))
    sign=colour('Enamel',(.016,.022,.087),.31,.11)
    amber=colour('Porch lens',(1.,.392,.038),.28)
    metal=use('Garden | Aluminium')
    brass=use('IBLC | Brass')
    stone=use('Garden | Coping',2.16)
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    greens=[colour('Hedge '+str(i),c) for i,c in enumerate([(.044,.087,.012),(.082,.134,.019),(.112,.185,.033),(.158,.206,.045),(.205,.241,.062)])]
    litter=[colour('Leaf litter '+str(i),c) for i,c in enumerate([(.104,.054,.021),(.254,.156,.058),(.274,.218,.109)])]
    stats=dict(uids=['VBL10229','VBL10216'],frontages=[],window_groups=0,entrances=2,stair_risers=4,
        foliage=0,cameras=[v[0] for v in VIEWS])
    for annex,uid,prefix,roof,origin,turn,sides in [
        (False,'VBL10229','MATH',98.22,(-157.293,-22.536,0),.002114,
          [(0,-22.035,21.483), (3.013,-32.33,-22.026),(3.195,21.484,31.74)]),
        (True,'VBL10216','MATX',98.649,(-142.533,-73.929,0),math.pi/2-.00197,
          [(0,-14.125,12.336),(3.842,-22.015,-14.125),(3.777,12.33,20.39),
           (2.236,-25.39,-22.012),(2.231,20.39,23.694)])]:
        src=next(o for o in scene.objects if o.name.startswith('BLD_'+prefix+'_'))
        assert src['uid']==uid
        pm=M.inverted()@src.matrix_world
        assert abs(max((pm@v.co).z for v in src.data.vertices)-roof)<.004
        O=Vector(origin);R=Matrix.Rotation(turn,3,'Z')
        def p(d,t,z):return O+R@Vector((d,t,z))
        def box(f,d,t,z,depth,w,h,k,angle=0):
            assert min(depth,w,h)>0,(d,t,z,depth,w,h)
            f.box(p(d,t,z),(depth,w,h),k,R if angle==0 else R@Matrix.Rotation(angle,3,'Y'))
        def solid(name,d,t,z,depth,w,h,angle=0):
            o=bpy.data.objects.new(prefix+' | '+name,None)
            col.objects.link(o);o.parent=frame;o.location=p(d,t,z);o.rotation_euler=(0,angle,turn)
            o['collider']='box';o['size_m']=[depth,w,h];o.empty_display_size=.04
        def tube(f,a,b,r,k):f.stem(p(*a),p(*b),r,r,k,12)
        wall=Form();sash=Form();glass=Form();metalwork=Form();portal=Form()
        landing=Form();flora=Form();weather=Form()
        def window(d,t,lo,hi,w,count,tall=False):
            stats['window_groups']+=1
            z=(lo+hi)*.5;h=hi-lo
            box(wall,d+.349,t,lo-.049,.434,w+.298,.095,stain)
            box(metalwork,d+.505,t,lo-.006,.165,w+.303,.017,green)
            box(metalwork,d+.578,t,lo-.024,.017,w+.307,.042,green)
            module=w/count
            for j in range(count):
                u=t+(j-(count-1)*.5)*module
                span=module-(.166 if not annex else .084)
                box(glass,d+.242,u,z,.056,span+.061,h+.022,ink)
                cut=hi-(.99 if tall else h*.455)
                for a,b in [(lo,cut),(cut,hi)]:
                    cz=(a+b)/2
                    box(glass,d+.275,u,cz,.035,span-.07,b-a-.055,rng.choice(panes[:4]))
                    if not tall and a==lo and rng.random()<.29:
                        down=rng.uniform(.18,1.)*(b-a-.08)
                        box(glass,d+.296,u,b-.044-down*.5,.006,span-.096,down,blind)
                        for i in range(int(down/.066)):
                            box(sash,d+.302,u,b-.064-i*.066,.015,span-.107,.006,stone)
                    if a==cut or tall:
                        n=2 if annex or (tall and j!=1) else 3
                        for i in range(1,n):
                            box(sash,d+.313,u+(i/n-.5)*span,cz,.029,.022,b-a,white)
                        n=5 if tall and a==lo else 2
                        for i in range(1,n):
                            box(sash,d+.318,u,a+(b-a)*i/n,.032,span,.023,white)
                for s in (-1,1):
                    box(sash,d+.312,u+s*(span*.5-.034),z,.098,.069,h,white)
                    box(wall,d+.31,u+s*(span*.5+.037),z,.231,.073,h+.102,stu)
                for a in [lo+.033,cut,hi-.034]:
                    box(sash,d+.333,u,a,.106,span,.067,white)
                box(sash,d+.37,u,cut-.026,.113,span+.034,.033,white)
            box(wall,d+.318,t,hi+.066,.235,w+.09,.13,stu)
            for s in (-1,1):
                k=rng.uniform(.061,.345)
                box(weather,d+.204,t+s*w*.49,lo-.109-k*.5,.006,.049,k,stain)
        # All long faces run along the mapped edge. End returns face out over the short sides.
        base=88.137 if annex else 87.092
        for d,a,b in sides:
            w=b-a;t=(a+b)*.5
            box(wall,d+.046,t,(roof+85.)*.5,.312,w+.042,roof-85.,stu)
            solid('Rendered wall',d+.124,t,89.,.428,w,5.6)
            box(wall,d+.146,t,base-.661,.197,w,2.417,stain)
            box(wall,d+.168,t,base+.576,.216,w+.033,.147,stu,-.135)
            box(wall,d+.117,t,roof+.076,.429,w+.125,.154,stu)
            box(wall,d+.127,t,roof+.168,.471,w+.159,.048,green)
            if not d:
                box(wall,.089,0,roof+.234,.366,5.12,.226,stu)
                box(wall,.091,0,roof+.371,.404,5.187,.046,green)
                box(wall,.163,0,base+1.952,.29,4.151,4.131,stu)
            else:
                near=a if t>0 else b
                # Outer Annex bays step back 1.55 m at each corner.
                behind=0. if not annex or d>3. else (3.777 if t>0 else 3.842)
                mid=(d+behind)*.5
                run=abs(d-behind)
                box(wall,mid,near,(roof+85)*.5,run+.452,.409,roof-85.,stu)
                box(wall,mid,near,roof+.108,run+.479,.423,.216,stone)
                solid('Return',mid,near,89.,run+.406,.376,5.6)
            runs=[(a+.23,b-.23)] if d else [(a+.21,-2.356),(2.356,b-.21)]
            for start,end in runs:
                bays=max(1,round((end-start)/(3.556 if annex else 3.11)))
                step=(end-start)/bays
                for i in range(bays):
                    u=start+step*(i+.5)
                    span=min(step-.546,2.763 if annex else 2.12)
                    window(d,u,base+1.537,base+4.188,span,3 if annex else 2)
                    window(d,u,base+5.806,base+8.417,span,3 if annex else 2)
            if w>6:
                u=a+.143 if t<0 else b-.142
                tube(metalwork,(d+.354,u,85.9),(d+.354,u,roof+.13),.061,green)
                for j in range(6):tube(metalwork,(d+.354,u,86.81+j*1.93),(d+.354,u,86.9+j*1.93),.074,metal)
        window(0,0,base+4.47,base+8.417,3.082,3,True)
        # The opening is a four-centred arch with splayed jambs and staggered flashing.
        # Keep the rear plane clear of the retained glass. Recess depth is compressed.
        z=base
        for s in (-1,1):
            box(portal,.693,s*1.746,z+1.247,.931,.881,2.558,stu)
            box(portal,.481,s*2.15,z+2.615,.589,.547,5.47,stu)
            box(portal,.823,s*2.126,z+1.616,1.079,.586,3.203,stu)
            box(portal,.758,s*2.127,z+.094,1.313,.742,.213,stain)
            for x,h in [(1.151,3.234),(.618,5.393)]:
                box(portal,x,s*2.134,z+h,.534,.652,.077,stone,.43)
                box(metalwork,x,s*2.134,z+h+.044,.576,.672,.025,green,.43)
        curve=[(0,3.239),(.852,2.978),(1.001,2.922),(1.132,2.832),(1.226,2.708),
               (1.288,2.592),(1.316,2.487)]
        curve=[(-a,h) for a,h in curve[:0:-1]]+curve
        depth=1.159
        for (a,h),(b,k) in zip(curve,curve[1:]):
            vs=[p(x,u,z+v) for x in (.305,depth) for u,v in ((a,h),(b,k),(b,4.159),(a,4.159))]
            portal.add(vs,[(4,5,6,7),(0,1,5,4),(3,7,6,2)],stu)
        box(portal,.778,0,z+4.234,1.196,4.258,.156,stu)
        box(portal,.866,0,z+4.327,1.156,4.291,.042,green)
        box(portal,.346,0,z+1.627,.068,2.684,3.267,ink)
        box(portal,.752,0,z+3.021,.171,.251,.084,amber)
        leaves=3 if annex else 2
        for j in range(leaves):
            u=(j-(leaves-1)*.5)*.834
            box(portal,.397,u,z+1.106,.084,.823,2.211,oak)
            box(portal,.442,u,z+1.711,.019,.677,.868,ink)
            box(portal,.444,u,z+2.443,.023,.706,.402,panes[4])
            for i in (-1,0,1):
                box(portal,.475,u+i*.198,z+1.72,.043,.031,.922,oak)
                box(portal,.464,u+i*.212,z+2.453,.042,.031,.413,oak)
                box(portal,.445,u+i*.203,z+.714,.044,.17,.99,ink)
                box(portal,.471,u+i*.203,z+.714,.029,.137,.96,oak)
            for h in [1.703,2.461]:box(portal,.479,u,z+h,.036,.708,.03,oak)
            for s in (-1,1):box(portal,.453,u+s*.391,z+1.341,.12,.065,2.645,oak)
            box(portal,.466,u,z+.096,.033,.792,.142,green)
            h=u+(.311 if j==0 else -.311)
            tube(metalwork,(.599,h,z+.914),(.599,h,z+1.286),.016,brass)
            for level in (.927,1.275):tube(metalwork,(.46,h,z+level),(.603,h,z+level),.016,brass)
        solid('Door',.454,0,z+1.354,.342,4.527,2.738)
        for s in (-1,1):solid('Pier',.994,s*1.82,z+1.2,.746,1.043,2.62)
        def label(body,d,t,h,size):
            cv=bpy.data.curves.new('Lettering','FONT')
            cv.body=body;cv.align_x='CENTER';cv.align_y='CENTER'
            cv.size=size;cv.resolution_u=3;cv.extrude=.002
            temp=bpy.data.objects.new('Sign',cv);col.objects.link(temp)
            try:me=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            finally:
                bpy.data.objects.remove(temp,do_unlink=True);bpy.data.curves.remove(cv)
            me.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
            bm=bmesh.new();bm.from_mesh(me)
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES')
            bm.to_mesh(me);bm.free();me.update()
            me.materials.append(gm.materials[white])
            ob=bpy.data.objects.new(prefix+' | '+body,me);col.objects.link(ob)
            ob.parent=frame;ob.location=p(d,t,h);ob.rotation_euler.z=turn
        if not annex:
            for s in (-1,1):box(portal,1.189,s*.451,z+3.606,.061,.612,.263,ink)
            box(portal,1.23,0,z+3.602,.134,.129,.211,amber)
            label('1984',1.225,-.451,z+3.603,.243)
            label('Mathematics',1.225,.455,z+3.654,.091)
            label('Road',1.225,.293,z+3.55,.089)
        # First stair, landing and approach measured on the class 17 entrance apron.
        front=2.095
        box(landing,(front+.226)/2,0,z-.296,front-.226,4.824,.588,stone)
        box(landing,.961,0,z+.003,1.023,2.221,.011,ink)
        solid('Landing',(front+.26)/2,0,z-.169,front-.26,4.824,.338)
        toe=front
        if annex:
            step=.322
            toe=front+4*step
            rise=(z-grade(p(toe,0,0))-.012)/4
            assert .125<rise<.189
            for i in range(4):
                a=front+(i+.5)*step
                box(landing,a,0,z-rise*i-.367,step+.007,4.741,.703,stain)
                box(landing,a+.006,0,z-rise*i-.03,step+.03,4.767,.06,stone)
            angle=math.atan2(rise,step)
            solid('Stairs',front+1.63*step,0,z-2*rise-.043,math.hypot(step,rise)*4.316,4.707,.086,angle)
            for d,h in [(1.791,0.),(toe+.076,-4*rise)]:
                tube(metalwork,(d,0,z+h-.112),(d,0,z+h+.916),.022,metal)
                tube(metalwork,(d,0,z+h),(d,0,z+h+.037),.059,green)
                solid('Rail post',d,0,z+h+.414,.063,.055,.97)
            tube(metalwork,(1.791,0,z+.916),(toe+.076,0,z-4*rise+.916),.026,metal)
            solid('Rail',(1.791+toe+.076)/2,0,z-2*rise+.916,1.843,.057,.054,math.atan2(4*rise,toe+.076-1.791))
        else:
            box(landing,front-.053,0,z-.057,.137,4.849,.122,stain)
        dt,u=(3.49,-2.399) if annex else (2.648,3.298)
        foot=grade(p(dt,u,0))
        for s in (-1,1):box(metalwork,dt,u+s*.74,foot+.552,.102,.083,1.316,metal)
        box(metalwork,dt,u,foot+.879,.081,1.427,.612,sign)
        box(metalwork,dt,u,foot+.021,.39,1.79,.088,stone)
        label('Mathematics',dt+.045,u-.154,foot+1.034,.166)
        label('Annex' if annex else 'Building',dt+.045,u-.367,foot+.873,.164)
        label(('1986' if annex else '1984')+' Mathematics Road',dt+.045,u-.07,foot+.669,.101)
        solid('Wayfinding',dt,u,foot+.571,.112,1.59,1.244)
        # Short approach patch follows the TIN. Irregular debris accumulates along the joints.
        def on(d,t,rise=.011):return p(d,t,grade(p(d,t,0))+rise)
        for i in range(6):
            a=toe+i*.089;b=a+.089
            for j in range(24):
                c=-1.717+j*.143
                weather.add([on(x,y) for x,y in ((a,c),(b,c),(b,c+.143),(a,c+.143))],[(0,1,2,3)],pitch)
        for i in range(240):
            a=toe+rng.uniform(.025,.334)
            b=rng.uniform(-2.361,2.361)
            if abs(b)<.9 and rng.random()<.75:continue
            c=on(a,b,rng.uniform(.016,.025))
            v=R@Vector((rng.uniform(-.026,.026),.031,.002))
            w=Vector((-v.y,v.x,0))*.547
            weather.add([c-v,c-w,c+v,c+w,c+Vector((0,0,.012))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(litter))
        # Clipped hedges with an internal twig mass and rumpled leaf tips.
        for side in (-1,1):
            h0=1.234 if side<0 else .94
            for j in range(11):
                d=1.685+rng.uniform(-.116,.12)
                t=side*(3.248+j*.852)
                ground=grade(p(d,t,0))
                h=h0+rng.uniform(-.082,.101)
                c=p(d,t,ground+h*.526)
                flora.crown(c,(.707,.694,h*.517),greens[0],rng,2)
                for i in range(448):
                    a=rng.random()*math.tau
                    b=rng.uniform(-.771,1.)
                    n=math.sqrt(1.-b*b)
                    pt=c+R@Vector((n*math.cos(a)*.745,n*math.sin(a)*.717,b*h*.524))*rng.uniform(.925,1.11)
                    leaf=Vector((math.cos(a),math.sin(a),rng.uniform(-.35,.852)))*rng.uniform(.042,.092)
                    cross=Vector((-leaf.y,leaf.x,.018))*.53
                    flora.add([pt-leaf,pt-cross,pt+leaf,pt+cross,pt+Vector((0,0,.017))],
                              [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(greens[1:4] if b<.41 else greens[2:]))
                    stats['foliage']+=1
        for f,name,bev in [(wall,'Roughcast and reveals',0),(sash,'Painted sash windows',0),
            (glass,'Glass and blinds',0),(metalwork,'Weathered flashing and signs',0),
            (landing,'Entrance apron',.005),(portal,'Recessed entrance',0),
            (flora,'Hedges',0),(weather,'Splashback and leaf litter',0)]:
            ob=gm.asset(col,prefix+' | '+name,f,bev,p(0,0,90))
            ob.parent=frame
            if bev:ob.modifiers[0].segments=1
        stats['frontages'].append(dict(code=prefix,threshold_z=z,entry_xy=list(O.xy),width_m=sum(b-a for d,a,b in sides)))
    for name,x,y,target,lens in VIEWS:
        camera(col,name,(x,y,grade((x,y,0))+1.636),target,lens).parent=frame
    bpy.context.view_layer.update()
    stats['boxes']=sum('collider' in o for o in col.objects)
    return stats
