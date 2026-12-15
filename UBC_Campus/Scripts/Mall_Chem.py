"""Chemistry D block, west front on Main Mall, part of VBL10328.
UBCV building entrances and v011 survey C04. Additional frontal source:
Jessica Ruth Aug 2016 CIHM0ogKEICAgIC44ZPDoAE. Reference photos:
https://science.ubc.ca/sites/default/files/news/images/UBC_Chemistry_Building_01.jpg
https://indigenous.landfood.ubc.ca/img_7924/
https://sustainableheritagecasestudies.ca/wp-content/uploads/2019/12/Chem-centre-590x590.jpg
Retain the full archival mass. Bay widths and heights are inferred.
"""
import bpy,bmesh,random,math
from math import sqrt,atan2,hypot,sin,cos,tau
from mathutils import Vector,Matrix
from Campus_Access import group,camera,Grade
from Maquette import Form
import Garden_Materials as gm

SCANS={'IBLC | Ashlar':('Architecture/stone_brick_wall_001_base.jpg',[2.10]*3),
       'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3)}
for i,k in enumerate((.79,.9,1.,1.07,1.17)):
    SCANS['CHEM | Granite '+str(i)]=('Architecture/granite_wall_base.jpg',[k*1.1,k*1.08,k*1.07])
CY=-161.479

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    tin=Grade(scene)
    M=frame.matrix_world.copy()
    shell=next(o for o in scene.objects if o.name.startswith('BLD_CHEM_'))
    assert shell['uid']=='VBL10328'
    P=M.inverted()@shell.matrix_world
    assert any(abs((P@v.co).x+41.848)<.006 and abs((P@v.co).y+154.396)<.01 for v in shell.data.vertices)
    col=group(scene,'56 | 2036 Main Mall · Chemistry D','ChemMall')
    col['source_uid']='VBL10328'
    col['main_entrance_xy']=[-41.825,CY]
    col['method']='Retained v011 envelope. Layered west elevation, estimated heights.'
    def ground(x,y):return tin(*(M@Vector((x,y,0))).xy)
    rng=random.Random(10328)
    def mat(k,old,tile=1.):
        gm.materials[k]=bpy.data.materials[old]
        gm.meters[k]=tile
        return k
    ash=mat('ca','IBLC | Ashlar',2.34)
    stone=mat('cs','Garden | Coping',2.16)
    dark=mat('cd','IBLC | Shadow')
    zinc=mat('cz','Garden | Pewter')
    oak=mat('co','IBLC | Oak',1.35)
    brass=mat('cb','IBLC | Brass')
    ivory=mat('ci','Garden | Aluminium')
    opal=mat('cl','Barber | Opal')
    cast=mat('cc','Garden | Cast',4.)
    glass=[mat('cg'+str(i),'Street | Reflected daylight '+str(i)) for i in range(5)]
    gm.basic('cp',(.089,.185,.149),.58,.32,'CHEM | Verdigris')
    gm.basic('cbronze',(.054,.041,.032),.46,.55,'CHEM | Oxidized bronze')
    gm.basic('cjoint',(.185,.17,.158),.91,0.,'CHEM | Lime joint')
    gm.basic('ctimber',(.116,.051,.019),.47,0.,'CHEM | Stained timber')
    granite=[]
    for i,gain in enumerate((.79,.9,1.,1.07,1.17)):
        key='cdg'+str(i)
        granite.append(key)
        m=bpy.data.materials['IBLC | Granite'].copy()
        m.name='CHEM | Granite '+str(i)
        gm.materials[key]=m
        gm.meters[key]=2.76
        nt=m.node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        dest=bs.inputs['Base Color']
        if dest.is_linked:
            orig=dest.links[0].from_socket
            n=nt.nodes.new('ShaderNodeMixRGB')
            n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
            n.inputs[2].default_value=(gain,gain*.986,gain*.968,1)
            nt.links.new(orig,n.inputs[1]);nt.links.new(n.outputs[0],dest)
    # u grows to the right in a frontal view, d increases towards the observer.
    def xyz(d,u,z):return (-d,CY-u,z)
    def box(f,d,u,z,depth,width,height,k,r=None):
        assert min(depth,width,height)>0,(d,u,z,depth,width,height)
        f.box(xyz(d,u,z),(depth,width,height),k,r)
    def emit(f,name,bevel=0):
        ob=gm.asset(col,'CHEM | '+name,f,bevel,(-41.85,CY,96.))
        ob.parent=frame
        if bevel:ob.modifiers[0].segments=1
        return ob
    def block(name,d,u,z,x,w,h,ry=0):
        o=bpy.data.objects.new('CHEM | '+name,None)
        col.objects.link(o);o.parent=frame;o.location=xyz(d,u,z)
        o['collider']='box';o['size_m']=[x,w,h]
        o.rotation_euler.y=ry;o.empty_display_size=.055
    wall=Form();blocks=Form();trim=Form();panes=Form();lead=Form()
    pipes=Form();arch=Form();door=Form();hardware=Form()
    count=dict(blocks=0,window_groups=0)
    def course(x,a,b,base,top):
        # Face blocks are individually coursed, with retained structural backing.
        n=max(1,round((top-base)/.323));h=(top-base)/n
        for j in range(n):
            lo=a
            while lo<b-.015:
                hi=min(b,lo+rng.uniform(.419,1.13))
                if b-hi<.31:hi=b
                box(blocks,x+rng.uniform(.003,.014),(lo+hi)*.5,base+(j+.5)*h,.061,hi-lo-.011,h-.011,rng.choices(granite,(1,3,5,3,1))[0])
                lo=hi;count['blocks']+=1
    def archband(f,d,u,z,w,h,th,deep,k,n=20,gap=.003):
        # Segmental arch, extruded wedge by wedge in wall-normal direction.
        r=(w*w*.25+h*h)/(2*h)
        alpha=math.asin(.5*w/r)
        for j in range(n):
            a=-alpha+2*alpha*j/n+gap*.5/r
            b=-alpha+2*alpha*(j+1)/n-gap*.5/r
            verts=[xyz(x,u+rad*sin(t),z+h-r+rad*cos(t)) for x in (d-deep*.5,d+deep*.5)
                   for t,rad in [(a,r),(b,r),(b,r+th),(a,r+th)]]
            f.add(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    def win(d,u,base,top,width,cols,rows=2,bow=False):
        count['window_groups']+=1
        z=(base+top)*.5;h=top-base
        box(panes,d+.051,u,z,.052,width+.1,h+.095,dark)
        for side in (-1,1):
            box(trim,d+.129,u+side*(width*.5+.093),z,.272,.192,h+.18,ash)
            box(lead,d+.169,u+side*(width*.5-.023),z,.081,.045,h,'cbronze')
        box(trim,d+.147,u,base-.092,.323,width+.52,.18,stone)
        box(trim,d+.115,u,base-.203,.23,width+.436,.067,ash)
        if bow:
            archband(arch,d+.13,u,top-.176,width+.18,.225,.155,.268,ash,11)
            # Glazed arch head in narrow fitted segments below outer stone ring.
            for j in range(19):
                off=(j-9)*width/19
                ht=.22*(1.-(off/(width*.5+.15))**2)
                box(lead,d+.105,u+off,top-ht*.5+.056,.111,width/19+.0006,ht+.022,stone)
        else:
            box(trim,d+.115,u,top+.203,.24,width+.40,.4,ash)
        step=width/cols
        for j in range(cols+1):
            y=u-width*.5+j*step
            if 0<j<cols:
                box(trim,d+.132,y,z,.205,.11,h+.018,ash)
                box(lead,d+.139,y,z,.073,.158,h-.014,zinc)
            if j==cols:continue
            cx=y+.5*step
            for r in range(rows):
                ch=h/rows
                cz=base+(r+.5)*ch
                box(panes,d+.096,cx,cz,.024,step-.099,ch-.088,rng.choice(glass))
                for sign in (-1,1):
                    box(lead,d+.131,cx+step*sign*.145,cz,.021,.016,ch-.065,'cbronze')
                for k in range(1,5):
                    box(lead,d+.136,cx,cz+ch*(k*.2-.5),.024,step-.099,.017,zinc)
                if r:
                    box(lead,d+.164,cx,cz-ch*.5,.052,step-.1,.164,zinc)
        if rows==2:box(trim,d+.145,u,z,.191,width,.103,stone)
    # Five bays per wing, alternating projecting five-light bays and flatter three-light ones.
    for sign,start,stop,x in [(-1,7.083,31.545,41.351),(1,6.84,31.334,41.202)]:
        mid=sign*(start+stop)*.5;span=stop-start;bw=span/5.
        box(wall,x-.25,mid,101.17,.5,span+.04,25.258,'cjoint')
        block('West wall',x-.21,mid,92.5,.66,span,6.6)
        course(x,mid-span/2,mid+span/2,91.25,113.79)
        for z,h,dep,k in [(90.13,2.35,.12,ash),(91.345,.19,.251,stone),(91.49,.085,.18,ash),
                           (103.76,.105,.162,ash),(103.91,.19,.269,stone),(113.83,.25,.24,stone)]:
            box(trim,x+.048,mid,z,dep,span+.02,h,k)
        for b in range(5):
            u=sign*(start+bw*(b+.5))
            large=b%2==0
            offset=.40 if large else .02
            width=3.59 if large else 2.47
            if large:
                box(wall,x+.186,u,96.507,.428,bw-.43,14.764,'cjoint')
                course(x+.397,u-bw*.5+.21,u+bw*.5-.21,91.39,103.8)
                for z,h in [(90.31,2.02),(91.41,.218),(103.79,.139),(104.02,.281)]:
                    box(trim,x+.294,u,z,.62,bw-.33,h,stone if h<1. else ash)
                for k in range(4):
                    box(lead,x+.616,u+(k-1.5)*.64,90.886,.026,.451,.605,dark)
                    for a in (-1,0,1):box(lead,x+.639,u+(k-1.5)*.64+a*.118,90.886,.04,.026,.608,zinc)
            else:
                for j in range(13):
                    for k in range(2):
                        if (j+k)%2:box(trim,x+.061,u+(j-6)*.327,103.162+k*.305,.112,.316,.30,stone)
            for bot,top in [(91.802,96.058),(97.511,101.914)]:
                win(x+offset,u,bot,top,width,5 if large else 3)
            win(x+.02,u,104.39,106.94,2.124,3,1,True)
            for k in (-1,1):
                box(trim,x+.08,u+k*1.38,112.215,.134,.221,.36,ash)
            if b==4:
                for side in (-1,1):
                    box(trim,x+.131,u+side*(bw*.5-.096),101.69,.4,.242,24.482,ash)
        # Narrow stone string and a slightly darker top course at the retained roof edge.
        box(trim,x+.069,mid,113.513,.21,span,.135,ash)
    # Central pavilion and two narrow vertical side lights.
    X=42.158
    box(wall,X-.285,-.121,101.305,.57,14.05,25.667,'cjoint')
    course(X,-7.155,6.914,89.13,114.036)
    block('Main pavilion',X-.221,0,92.3,.61,14.,6.1)
    for side in (-1,1):
        u=side*4.912
        for bot,top in [(91.802,96.058),(97.511,101.914)]:win(X+.026,u,bot,top,1.475,2)
        win(X+.025,u,104.993,107.023,2.052,3,1)
        box(trim,X+.131,u,107.573,.432,2.788,.159,stone)
        box(trim,X+.098,u,107.749,.353,2.499,.17,ash)
        box(trim,X+.1,u,91.117,.205,3.461,.42,ash)
        for z,h,w in [(89.92,2.01,3.4),(113.075,.182,3.86),(114.23,.245,3.98)]:
            box(trim,X+.096,u,z,.248,w,h,stone)
        for k in range(10):
            for j in (0,1):
                if (k+j)%2:box(trim,X+.073,u+(k-4.5)*.348,113.401+j*.342,.118,.341,.33,stone)
        pipe=u+side*1.81
        for bottom,top in [(89.55,103.669),(104.0,112.08)]:
            pipes.stem(xyz(X+.263,pipe,bottom),xyz(X+.263,pipe,top),.081,.081,'cp',12)
            for i in range(1,int((top-bottom)/2)+1):
                t=bottom+i*1.82
                pipes.stem(xyz(X+.263,pipe,t),xyz(X+.263,pipe,t+.087),.098,.1,'cp',12)
        for z in (103.68,112.09):
            for dz,size in [(0.,.368),(.155,.487),(.301,.561)]:
                box(pipes,X+.274,pipe,z+dz,.405,size,.165,'cp')
            for i in (-1,0,1):box(pipes,X+.479,pipe+i*.133,z+.181,.038,.06,.18,'cp')
    # Projecting centre, perimeter stone courses and twin shallow canopies.
    box(wall,X+.147,0,101.776,.326,6.423,25.944,'cjoint')
    course(X+.311,-3.196,3.196,89.223,114.695)
    for u in [-2.715,2.715]:
        for j in range(40):
            box(trim,X+.335,u,89.54+j*.628,.261,.818,.615,rng.choice((ash,ash,stone)))
        for z,w,h in [(114.702,1.173,.25),(114.972,.82,.296),(115.215,.86,.184)]:
            box(trim,X+.294,u,z,.814,w,h,stone)
    # Full depth oriel with bevelled cheeks, projecting sill and a tracery parapet.
    def chamfer(base,top,w1,w2,d1,d2,k):
        verts=[xyz(d,u,z) for z in [base,top] for d,u in
               [(d1,-w1*.5),(d2,-w2*.5),(d2,w2*.5),(d1,w1*.5)]]
        arch.add(verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    for z,h,w,v,d,k in [(95.477,.26,3.278,2.22,.955,ash),(95.71,.28,3.674,2.318,1.244,stone),
                         (95.986,12.647,3.782,2.465,1.366,ash),(96.917,.14,3.929,2.544,1.431,stone),
                         (103.684,.129,3.971,2.542,1.405,stone),(108.625,.24,4.079,2.692,1.506,stone),
                         (108.854,.161,3.973,2.615,1.4,ash)]:
        chamfer(z,z+h,w,v,X+.315,X+d,k)
    for base,top,rows in [(97.511,101.914,2),(104.993,107.023,1)]:
        win(X+1.37,0,base,top,2.11,3,rows)
        for sign in (-1,1):
            # Rotate the lights on the splayed returns around their own jambs.
            angle=sign*math.atan2(.654,1.05)
            R=Matrix.Rotation(sign*math.pi*.5-angle,3,'Z')
            pivot=Vector(xyz(X+1.37,0,(base+top)*.5))
            t=Vector(xyz(X+.845,sign*1.566,(base+top)*.5))
            parts=[panes,trim,lead]
            sizes=[len(f.v) for f in parts]
            win(X+1.37,0,base,top,.585,1,rows)
            for f,n in zip(parts,sizes):
                f.v[n:]=[t+R@(Vector(p)-pivot) for p in f.v[n:]]
    for base,top in [(97.085,97.303),(102.366,103.533),(104.0,104.724),(107.539,108.533)]:
        course(X+1.372,-1.16,1.16,base,top)
    box(trim,X+.348,0,114.663,.601,5.54,.206,stone)
    for i in range(5):
        u=(i-2)*.625
        box(trim,X+.399,u,113.71,.257,.587,1.64,ash)
        box(trim,X+.515,u,113.295,.138,.453,.17,zinc)
        archband(arch,X+.552,u,113.932,.556,.218,.089,.13,stone,7)
        box(trim,X+.531,u-.317,113.844,.14,.066,1.465,stone)
    # Stepped limestone portal. Coordinates measured from the evaluated walk.
    toe=47.0
    z0=ground(-toe,CY)+.011
    z1=z0+.78
    foot=Form();cap=Form()
    for j in range(5):
        z=z0+(j+1)*.156
        d=toe-.362*(j+.5)
        box(foot,d,0,z-.94,.366,5.988,1.79,ash)
        box(cap,d+.009,0,z-.047,.398,6.018,.094,stone)
        box(foot,d+.162,0,z-.104,.039,6.005,.016,'cjoint')
    rear=toe-5*.362
    box(foot,(rear+X)*.5,0,z1-.917,rear-X,6.04,1.816,ash)
    for i in range(7):
        box(cap,(rear+X)*.5,(i-3)*.862,z1-.042,rear-X-.006,.857,.084,stone)
    block('Stair landing',(rear+X)*.5+.16,0,z1-.22,rear-X+.32,5.996,.44)
    length=1.81
    block('Stair pitch',toe+.319-length*.5,0,z0+.39-.043,hypot(length,.78),5.96,.08,-atan2(.78,length))
    for side in (-1,1):
        u=side*3.157
        block('Cheek',44.679,u,z1-.56,4.74,.446,1.8)
        for j in range(7):
            h=z1+1.71-j*.107
            d=42.882+j*.584
            box(foot,d,u,(h+88.88)*.5,.583,.459,h-88.88,ash)
            box(cap,d,u,h+.083,.609,.563,.154,stone,Matrix.Rotation(-.181,3,'Y'))
        for d,h in [(43.49,2.146),(46.738,1.0)]:
            for j in range(8):
                ch=(z1+h-89.11)/8
                box(foot,d,u,89.11+ch*(j+.5),.673,.678,ch-.007,ash)
            box(cap,d,u,z1+h+.089,.765,.781,.186,stone)
            box(cap,d,u,z1+h+.227,.622,.642,.12,ash)
            if h>2:continue
            # Black six-sided lamp standards with open ribs, reflector and finial.
            x=46.74
            for a,b,r0,r1,m in [(1.277,1.363,.132,.129,'cbronze'),(1.362,1.522,.093,.076,'cbronze'),
                                    (1.516,2.608,.06,.042,'cbronze'),(2.585,2.679,.085,.085,'cbronze'),
                                    (2.679,2.835,.045,.09,'cbronze'),(2.831,3.189,.095,.181,opal),
                                    (3.187,3.232,.223,.223,'cbronze'),(3.231,3.403,.219,.035,'cbronze'),
                                    (3.401,3.544,.039,.006,'cbronze')]:
                hardware.stem(xyz(x,u,z1+a),xyz(x,u,z1+b),r0,r1,m,6 if a>2.65 else 16)
            for j in range(6):
                t=tau*j/6
                hardware.stem(xyz(x+.10*cos(t),u+.10*sin(t),z1+2.809),xyz(x+.188*cos(t),u+.188*sin(t),z1+3.208),.014,.015,'cbronze',8)
    # Segmental arch surround. The back of the opening sits in front of the old glass.
    D=X+.391
    box(door,D+.022,0,z1+1.34,.092,3.547,2.696,dark)
    block('Door recess',D-.118,0,z1+1.39,.346,5.822,2.822)
    for j in range(-8,9):
        u=j*.204
        h=sqrt(2.8**2-u*u)-2.106
        box(door,D+.008,u,z1+2.674+h*.5,.093,.206,h,ash)
    for r,w,h,d,k,n in [(3.378,.598,.286,.69,ash,17),(3.776,.708,.101,.754,stone,19),
                         (3.927,.771,.12,.816,ash,21),(4.14,.808,.115,.875,stone,23),
                         (4.312,.865,.076,.966,ash,23)]:
        archband(arch,D+d*.5,0,z1+2.651,r,w,h,d,k,n,.009)
    for side in (-1,1):
        for j in range(7):
            box(trim,D+.307,side*1.972,z1+(j+.5)*.386,.736,.627,.376,ash)
            box(trim,D+.671,side*1.873,z1+(j+.5)*.386,.121,.352,.375,stone)
        box(trim,D+.435,side*2.161,z1+2.654,.91,.408,.142,stone)
        u=side*.88
        box(door,D+.103,u,z1+1.296,.123,1.427,2.595,'ctimber')
        box(door,D+.168,u,z1+1.464,.044,1.221,1.722,dark)
        for j in range(4):box(door,D+.204,u+(j-1.5)*.409,z1+1.462,.065,.082,1.823,oak)
        for z in (.581,.973,1.961,2.356):
            box(door,D+.209,u,z1+z,.077,1.352,.084,oak)
        for k in (-1,1):box(door,D+.193,u+k*.653,z1+1.313,.082,.129,2.568,oak)
        box(door,D+.205,u,z1+.202,.055,1.418,.389,'cbronze')
        handle=side*.303
        for z in (.938,1.366):hardware.stem(xyz(D+.203,handle,z1+z),xyz(D+.375,handle,z1+z),.027,.027,brass,12)
        hardware.stem(xyz(D+.375,handle,z1+.926),xyz(D+.375,handle,z1+1.387),.027,.027,brass,14)
    for j in range(5):box(trim,D+.226,0,z1+(j+.5)*.536,.564,.308,.531,ash)
    for z in (.114,2.447,2.594):box(trim,D+.259,0,z1+z,.603,.392,.125,stone)
    for z,title,size in [(2.999,'2036',.196),(2.777,'Main Mall',.113)]:
        box(door,D+.378,0,z1+z,.094,.638,.204,dark)
        letter=bpy.data.curves.new('CHEM | 2036','FONT')
        letter.body=title;letter.align_x='CENTER';letter.align_y='CENTER'
        letter.extrude=.022;letter.resolution_u=4
        tmp=bpy.data.objects.new(title,letter);col.objects.link(tmp)
        try:
            dg=bpy.context.evaluated_depsgraph_get()
            me=bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True);bpy.data.curves.remove(letter)
        for v in me.vertices:
            a,b,c=v.co*size
            v.co=(-c,-a,b)
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context='FACES')
        bm.to_mesh(me);bm.free()
        me.update();me.materials.append(gm.materials[ivory])
        ob=bpy.data.objects.new('CHEM | '+title,me);col.objects.link(ob);ob.parent=frame
        ob.location=xyz(D+.431,0,z1+z)
    for f,title,bevel in [(wall,'West backing',0),(blocks,'Coursed granite',0),(arch,'Oriel and voussoirs',0),
        (trim,'Stone mullions and trim',.006),(lead,'Leaded glazing bars',0),(panes,'Reflected daylight',0),
        (door,'Timber leaves and panels',.003),(pipes,'Copper leaders and hoppers',0),
        (hardware,'Lanterns and fittings',0),(foot,'Granite steps',.008),(cap,'Cast nosings',.008)]:
        emit(f,title,bevel)
    for key,x,y,z,lens in [('ChemFront',-61.2,-161.41,96.91,18.9),('ChemPath',-53.9,-162.88,93.193,26.)]:
        camera(col,key,(x,y,ground(x,y)+1.647),(-42.74,CY,z),lens).parent=frame
    bpy.context.view_layer.update()
    return dict(uid='VBL10328',front_m=62.879,main_xy=[-41.825,CY],landing_z=z1,steps=5,lamps=2,
                doors=2,cameras=['ChemFront','ChemPath'],downpipes=2,**count)
