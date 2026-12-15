"""VBL10377, 2371 Main Mall. Landscape Architecture Annex, formerly Agronomy Barn.
UBC Archives /campus-buildings/biores/ (Sharp & Thompson, 1920–1925).
West elevation: https://planning.ubc.ca/sites/default/files/2019-11/Tree%20Removal%20Notice%20Archive%202014.pdf#page=6
UBCV building entrances 573, 620, 1337 and routes 404, 3622, 5483.
Outdoor shell only. Proportions from the west photograph; east/ends, individual
lights, roof pitch and dormer depths estimated. Distinct from The Barn at 2323.
"""
from math import sin,cos,pi,tau,atan2
import random
import bpy
import numpy as np
from mathutils import Vector,Matrix
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

SCANS={
    'Annex | Pebble stucco':('Architecture/concrete_wall_007_base.jpg',[1.492,1.312,1.057]),
    'Annex | Damp base':('Architecture/concrete_wall_007_base.jpg',[.853,.729,.543]),
    'Annex | Washed lime':('Architecture/concrete_wall_007_base.jpg',[1.213,1.078,.857]),
    'Annex | Sandstone':('Architecture/concrete_wall_007_base.jpg',[1.201,1.153,1.062]),
    'Annex | Red sill':('Architecture/concrete_wall_007_base.jpg',[.687,.252,.142]),
}
for _i,_t in enumerate((.235,.257,.305,.327,.353)):
    SCANS['Annex | Mineral shingle '+str(_i)]=('Architecture/gravel_concrete_02_base.jpg',[_t*.914,_t,_t*.975])


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    src=next(o for o in scene.objects if o.name.startswith('BLD_LAX_'))
    assert src['uid']=='VBL10377'
    local=world.inverted()@src.matrix_world
    v=[local@p.co for p in src.data.vertices]
    assert len(v)==8 and abs(v[0].x+115.056)<.005 and abs(v[2].y+792.164)<.005
    col=group(scene,'74 | Main Mall · Landscape Architecture Annex','AnnexMall')
    col['source_uid']='VBL10377'
    col['sources']='UBC 2014 Tree Removal Notice p6, UBC Archives Bioresource Engineering Annex, UBCV routes 404/3622/5483'
    rng=random.Random(10377)
    tin=Grade(scene)
    def hit(x,y):return tin.hit(*(world@Vector((x,y,0))).xy)
    def g(x,y):return hit(x,y)[0]
    # Work in a frame fitted to the four original GIS corners, with local
    # +X pointing out at Main Mall and the original survey high point kept.
    O=(v[0]+v[1]+v[2]+v[6])*.25
    W=(v[0]-v[1]).length*.5
    L=(v[1]-v[2]).length*.5
    top=O.z;O.z=0
    turn=atan2(v[0].y-v[1].y,v[0].x-v[1].x)
    R=Matrix.Rotation(turn,3,'Z')
    def point(x,y,z):return O+R@Vector((x,y,z))
    def project(x,y):return (R.transposed()@(Vector((x,y,0))-O)).xy
    corners=[point(x,y,top) for x,y in ((W,L),(-W,L),(-W,-L),(W,-L))]
    error=max((p-v[i]).length for p,i in zip(corners,[0,1,2,6]))
    assert error<.003
    def put(key,f,edge=0.,solid=False):
        obj=gm.asset(col,'LAX | '+key,f,edge,np.mean(f.v,axis=0))
        obj.parent=frame
        if edge:obj.modifiers[0].segments=2
        if solid:obj['collider']='mesh'
        return obj
    def mat(k,tile=1.):
        tag='LAX '+k
        gm.materials[tag]=bpy.data.materials[k];gm.meters[tag]=tile
        return tag
    def scan(tag,tile):
        key='Annex | '+tag
        grit=tag.startswith('Mineral')
        m=bpy.data.materials['Garden | Grit' if grit else 'Garden | Coping'].copy()
        m.name=key
        bs=m.node_tree.nodes.get('Principled BSDF')
        inp=bs.inputs['Base Color'];orig=inp.links[0].from_socket
        n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.
        n.inputs[2].default_value=(*(v/s for v,s in zip(SCANS[key][1],(.95,1.,1.12) if grit else (1.03,1.11,1.36))),1.)
        m.node_tree.links.new(orig,n.inputs[1]);m.node_tree.links.new(n.outputs[0],inp)
        return mat(key,tile)
    def paint(tag,rgb,rough=.45,metal=.09):
        k='LAX '+tag
        gm.basic(k,rgb,rough,metal,'Annex | '+tag)
        return k
    stucco=scan('Pebble stucco',2.887);damp=scan('Damp base',2.061);wash=scan('Washed lime',2.305)
    stone=scan('Sandstone',2.074);brick=scan('Red sill',1.283)
    shingle=[scan('Mineral shingle '+str(i),1.96) for i in range(5)]
    salt=paint('Old oil paint',(.583,.546,.463),.626)
    ivory=paint('Enamel',(.702,.693,.636),.443)
    grey=paint('Weatherboard',(.177,.192,.166),.583)
    door=paint('Storm blue',(.065,.096,.124),.415,.16)
    copper=paint('Verdegris',(.143,.156,.126),.4,.389)
    tinroof=paint('Galvanized cap',(.232,.271,.275),.468,.575)
    buff=paint('Mortar',(.229,.196,.167),.81)
    oxid=paint('Iron oxide',(.178,.068,.022),.667)
    black=mat('Street | Black gasket');slate=mat('Garden | Slate')
    metal=mat('Garden | Aluminium');brass=mat('IBLC | Brass');opal=mat('Barber | Opal')
    navy=mat('Arts | UBC navy');cast=mat('Garden | Cast',2.72)
    glass=[mat('Street | Reflected daylight '+str(k)) for k in range(5)]
    def basis(ang):
        Q=R@Matrix.Rotation(ang,3,'Z')
        def p(x,u,z):return O+Q@Vector((x,u,z))
        def box(f,x,u,z,w,t,h,m):f.box(p(x,u,z),(w,t,h),m,Q)
        return p,box
    P,B=basis(0)
    # Route 404 penetrates the nominal footprint by 2.04 m. The original
    # path material also continues under this bay; model the recessed porch.
    dx,dy=project(-117.13358,-785.48298)
    rx=dx-.076;radius=1.177
    eave=98.843;head=96.149
    body=Form()
    def prism(coords,z0,z1):
        n=len(coords)
        body.add([point(x,y,z) for z in (z0,z1) for x,y in coords],
                 [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],stucco)
        body.add([point(x,y,z1) for x,y in coords],[tuple(range(n))],stucco)
        body.add([point(x,y,z0) for x,y in coords],[tuple(reversed(range(n)))],damp)
    prism([(W,-L),(W,dy-radius),(rx,dy-radius),(rx,dy+radius),(W,dy+radius),
           (W,L),(-W,L),(-W,-L)],91.2174,head)
    prism([(W,-L),(W,L),(-W,L),(-W,-L)],head,eave)
    obj=put('Agronomy barn · recessed entry',body,solid=True)
    obj['replaces_uid']='VBL10377'
    # Hipped roof. The roof is battened in 34 staggered courses with a
    # clipped perimeter. Each tile has a dark leading edge overlapping below.
    roof=Form();tabs=Form();ridge=Form();gutter=Form();leaders=Form()
    cupola=Form();louvers=Form()
    X=W+.372;Y=L+.379;peak=top-1.564;run=Y-7.18
    shingle_count=0
    def clip(poly,sign,length):
        out=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            r=length-sign*a[0]-a[1];s=length-sign*b[0]-b[1]
            if r>0:out.append(a)
            if (r>0)!=(s>0):
                t=r/(r-s)
                out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        return out
    for side in range(4):
        p,box=basis(side*pi/2)
        end=side%2==1
        depth=Y if end else X
        dist=run if end else X
        half=X if end else Y
        nip=X if end else run
        def rp(u,d,offset):
            return p(depth-d*dist/nip,u,eave+(peak-eave)*d/nip+offset)
        poly=[rp(-half,0,0),rp(half,0,0),rp(half-nip,nip,0)]
        if not end:poly.append(rp(nip-half,nip,0))
        roof.add(poly,[tuple(range(len(poly)))],slate)
        # Stagger the vertical keyways by half a shingle.
        for i in range(34):
            t0=nip*i/34;t1=min(nip,nip*(i+1.02)/34)
            j=0;start=-half-.211*(i%2)
            while start<half:
                span=.422 if j%4 else .417
                loop=[(start,t0),(start+span-.006,t0),(start+span-.006,t1),(start,t1)]
                loop=clip(clip(loop,-1,half),1,half)
                j+=1;start+=span
                if len(loop)<3:continue
                area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(loop,loop[1:]+loop[:1])))*.5
                if area<.00036:continue
                vtx=[rp(u,d,.033-.019*(d-t0)/(t1-t0)) for u,d in loop]
                m=rng.choices(shingle,weights=[2,5,9,4,1])[0]
                tabs.add(vtx,[tuple(range(len(vtx)))],m)
                if abs(loop[0][1]-t0)<1.e-5 and abs(loop[1][1]-t0)<1.e-5:
                    tabs.add([vtx[0],vtx[0]-Vector((0,0,.018)),vtx[1]-Vector((0,0,.018)),vtx[1]],[(0,1,2,3)],slate)
                shingle_count+=1
        box(gutter,depth-.167,0,eave-.134,.449,2*half,.243,salt)
        box(gutter,depth+.039,0,eave-.061,.133,2*half+.087,.137,copper)
        box(gutter,depth+.081,0,eave-.005,.058,2*half+.109,.031,tinroof)
        for i in range(round(2*half/1.24)):
            box(gutter,depth+.103,i*1.24-half+.285,eave-.086,.032,.048,.151,tinroof)
        box(gutter,depth-.251,0,eave-.268,.196,2*half-.321,.056,grey)
    for s in (-1,1):
        for t in (-1,1):
            a=P(s*X,t*Y,eave+.014);b=P(0,t*7.18,peak+.017)
            ridge.stem(a,b,.078,.08,shingle[1],8)
    ridge.stem(P(0,-7.19,peak+.016),P(0,7.19,peak+.016),.091,.091,shingle[2],10)
    # Louvered cupola with a tapered apron and weathered metal cap.
    def square_taper(z,a,h,b,m):
        points=[P(x*r,y*r,z0) for z0,r in ((z,a),(z+h,b)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        cupola.add(points,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
    square_taper(peak-.774,1.047,.879,.697,tinroof)
    square_taper(peak+.097,.696,.748,.677,grey)
    square_taper(peak+.843,.894,.518,.085,shingle[1])
    B(cupola,0,0,peak+.826,1.765,1.765,.084,copper)
    cupola.stem(P(0,0,peak+1.297),P(0,0,top),.095,.048,tinroof,12)
    for side in range(4):
        p,box=basis(side*pi/2)
        box(louvers,.702,0,peak+.461,.068,1.058,.562,black)
        for j in range(5):
            box(louvers,.762,0,peak+.233+j*.102,.163,1.108,.048,tinroof)
        for u in (-.612,.612):box(louvers,.713,u,peak+.457,.118,.147,.723,salt)
    put('Hipped roof planes',roof,solid=True)
    put('Overlapping mineral shingles',tabs)
    put('Hip rolls and ridge cap',ridge)
    put('Gutter, straps and eaves',gutter,.003)
    put('Ridge ventilator and finial',cupola)
    put('Baffled cupola louvers',louvers)

    # Four architectural elevations. Facing the west side, local u increases
    # from the tall arched bay at the left towards the accessible south door.
    dorm=Form();dormcap=Form();openings=Form();bars=Form();ledges=Form()
    plinth=Form();aging=Form();service=Form();workshop=Form();leaf=Form();hardware=Form()
    num=0
    for i in range(4):
        p,box=basis(i*pi/2)
        east=i==0;west=i==2
        d=W if east or west else L
        half=L if east or west else W
        def level_u(x,u):return g(*p(x,u,0).xy)
        def window(x,u,z,n,high=1.448,width=.768,rows=3,red=True):
            nonlocal num
            total=n*width
            box(openings,x+.034,u,z,.079,total+.124,high+.131,wash)
            box(openings,x+.086,u,z,.052,total+.025,high+.061,black)
            for k in range(n):
                v=u-.5*total+(k+.5)*width
                box(openings,x+.121,v,z,.039,width-.074,high-.094,rng.choice(glass))
                for j in range(1,rows):
                    box(bars,x+.149,v,z+high*(j/rows-.5),.033,width-.059,.029,salt)
                box(bars,x+.148,v,z,.039,.034,high-.073,salt)
                for side in (-1,1):
                    box(bars,x+.146,v+side*(width/2-.022),z,.089,.044,high,salt)
                num+=1
            for sign in (-1,1):
                box(bars,x+.166,u,z+sign*(high/2-.023),.083,total+.103,.074,ivory)
                box(bars,x+.14,u+sign*(total/2+.031),z,.146,.087,high+.106,ivory)
            if red:
                box(ledges,x+.099,u,z-high*.5-.114,.233,total+.391,.132,buff)
                count=round((total+.399)/.148)
                w=(total+.399)/count
                for j in range(count):
                    box(ledges,x+.119,u+(j-(count-1)/2)*w,z-high*.5-.108,.251,w-.009,.128,brick)
                for e in (-1,1):
                    box(aging,x+.004,u+e*(total/2+.095),z-high*.5-.312,.012,.081,.427,wash)
            else:
                box(ledges,x+.154,u,z-.5*high-.064,.254,total+.323,.103,grey)
        if west or east:
            # Flat, very shallow shed dormers fitted into the long hips.
            for u,n in [(-5.779,2),(0.,5),(5.779,2)]:
                width=.762*n+.581
                box(dorm,3.157,u,101.091,2.624,width,1.762,salt)
                box(dormcap,3.297,u,101.973,2.882,width+.384,.176,grey)
                box(dormcap,3.319,u,102.067,2.969,width+.468,.114,tinroof)
                box(dormcap,4.785,u,102.043,.058,width+.474,.117,salt)
                box(dormcap,4.597,u,100.303,.349,width+.111,.093,copper)
                window(4.47,u,101.072,n,1.012,.762,2,False)
                for e in (-1,1):box(dormcap,4.492,u+e*(width/2-.042),101.08,.172,.113,1.481,salt)
            # Projected upper-floor mullion rhythm taken from west façade.
            rhythm=[(-5.916,1),(-2.872,3),(.118,3),(3.672,3),(6.414,1),(9.22,3)]
            if east:
                rhythm=[(-9.23,3),(-6.02,2),(-3.079,3),(.032,3),(3.174,3),(6.163,2),(9.371,3)]
            for u,n in rhythm:window(d,u,97.476,n,1.324,.764)
            ground_lights=[(-.188,1),(3.918,2),(6.561,1)] if west else [
                (-9.259,2),(-3.136,2),(.131,3),(3.311,3),(6.282,2),(9.342,2)]
            for u,n in ground_lights:
                window(d,u,94.476,n,1.195,.738)
            for u in ([-7.472,7.488] if west else [-10.949,8.311]):
                z=level_u(d+.224,u)
                path=[p(d+.423,u,eave-.1),p(d+.411,u,eave-.359),p(d+.109,u,eave-.628),
                      p(d+.109,u,z+.569),p(d+.489,u,z+.226)]
                for a,b in zip(path,path[1:]):leaders.stem(a,b,.061,.061,ivory,12)
                for h in (z+.755,95.54,97.868):
                    leaders.stem(p(d+.109,u,h),p(d+.109,u,h+.068),.067,.067,tinroof,12)
        else:
            for u,n in [(-3.619,2),(-.041,3),(3.616,2)]:
                window(d,u,97.472,n,1.324,.754)
                window(d,u,94.527,n,1.217,.713)
            box(service,d+.074,0,95.816,.17,1.219,.467,wash)
            for j in range(7):box(service,d+.179,0,95.631+j*.056,.086,1.072,.021,copper)
        # Rubble footing, broken blocks, mortar lines, moisture and patched plaster.
        count=round(half*2/.622)
        for j in range(count):
            width=2*half/count
            u=-half+(j+.5)*width
            if east and abs(u-dy)<radius+width*.5:continue
            if west and (u<-1.242 or abs(u-9.673)<1.532):continue
            z=level_u(d+.062,u)
            h=max(.176,93.433-z)
            box(plinth,d+.011,u,z+.343*h,.117,width+.001,h+.069,buff)
            for k in range(2):
                box(plinth,d+.046,u,z+h*(.25+k*.5)-.062,.132,width-.015,h*.5-.017,rng.choice([stone,damp,stone]))
            for k in range(rng.randrange(2,6)):
                w=rng.uniform(.021,.127)
                a=rng.uniform(.109,.373)
                box(aging,d+.004,u+rng.uniform(-.24,.24),z+h+a*.181,.008,w,a,wash)
        if west:
            # North vehicle bay with the shallow segmental arch and two closed
            # service shutters. A solid inset gives this weathered passage depth.
            x=W;u=-9.779;floorz=92.849
            box(workshop,x+.054,u,95.129,.113,3.866,4.784,grey)
            for side in (-1,1):
                box(workshop,x+.179,u+side*1.953,95.236,.492,.348,5.165,stucco)
            for j in range(24):
                a=-1.+j/12;b=a+1/12
                def arc(f,v):return p(x+.427,u+v*1.807,97.453-v*v*.679+f)
                workshop.add([arc(0,a),arc(0,b),arc(.114,b),arc(.114,a)],[(0,1,2,3)],wash)
                workshop.add([arc(.114,a),arc(.114,b),p(x+.427,u+b*1.807,eave-.157),p(x+.427,u+a*1.807,eave-.157)],[(0,1,2,3)],stucco)
                workshop.add([arc(0,a),arc(0,b),arc(0,b)-Vector((-0.37,0,0)),arc(0,a)-Vector((-0.37,0,0))],[(0,3,2,1)],grey)
            for u,z,w,h,palette in [(-9.779,floorz,3.114,2.216,False),(-2.799,92.317,3.165,2.114,True)]:
                box(workshop,d+.147,u,z+h/2,.166,w+.185,h+.214,wash)
                for k in range(6):
                    box(workshop,d+.287,u,z+(k+.5)*h/6,.124,w,h/6-.015,ivory)
                for e in (-1,1):
                    box(workshop,d+.272,u+e*(w*.5+.067),z+h/2,.225,.118,h+.145,salt)
                if palette:
                    for k in range(8):
                        for h0 in (1.141,1.577):
                            box(service,d+.367,u+(k-3.5)*.321,z+h0,.043,.272,.397,glass[k%5])
                box(service,d+.375,u,z+.589,.069,.145,.057,metal)
                box(service,d+.269,u,z+h+.168,.336,w+.269,.082,tinroof)
    put('Dormer cheeks',dorm)
    put('Dormer roofs and lead aprons',dormcap,.005)
    put('Painted wood sections and glass',openings)
    put('Divided lights and sash stops',bars)
    put('Red brick sill courses',ledges,.002)
    put('Plinth blocks',plinth)
    put('Weather at base and sills',aging)
    put('Leader pipes and galvanized collars',leaders)
    put('Workshop arch and folding doors',workshop,solid=True)
    put('Shutter panes and ventilation',service)

    # Three distinct door axes. The east entry sits under the upper floor,
    # while the two west points project just beyond the mapped wall.
    doors=[]
    for ax,ay,east in [(-117.13358,-785.48298,True),(-127.49089,-789.19389,False),(-127.97393,-772.81503,False)]:
        x,u=project(ax,ay)
        if not east:x,u=-x,-u
        p,box=basis(0 if east else pi)
        z=g(ax,ay)+.012
        doors.append([round(ax,4),round(ay,4),round(z,3)])
        if not east:
            box(leaf,(x-.047+W)*.5,u,z+1.109,x-W-.029,1.377,2.278,wash)
            box(leaf,(x+.122+W)*.5,u,z+2.254,x+.185-W,1.561,.082,tinroof)
        box(leaf,x-.029,u,z+1.047,.082,1.047,2.142,door)
        for sign in (-1,1):
            box(leaf,x+.019,u+.585*sign,z+1.068,.147,.123,2.231,ivory)
            box(hardware,x+.069,u+.496*sign,z+1.043,.044,.037,2.076,grey)
        box(leaf,x+.021,u,z+2.146,.164,1.279,.123,ivory)
        box(leaf,x+.012,u,z+.003,.234,1.223,.048,metal)
        box(hardware,x+.041,u,z+1.468,.066,.599,.886,black)
        box(hardware,x+.08,u,z+1.468,.022,.542,.832,glass[0])
        box(hardware,x+.049,u,z+.155,.014,.991,.236,tinroof)
        hardware.stem(p(x+.014,u-.381,z+1.012),p(x+.114,u-.381,z+1.012),.046,.046,brass,12)
        hardware.stem(p(x+.114,u-.384,z+1.012),p(x+.114,u-.247,z+1.012),.018,.018,brass,10)
        box(hardware,x+.088,u-.751,z+1.124,.066,.126,.287,black)
        box(hardware,x+.127,u-.751,z+1.174,.018,.079,.073,metal)
        if east:box(leaf,x-.022,u,z+2.527,.108,1.314,.605,glass[2])
        if not east:
            box(hardware,x+.074,u,z+2.447,.194,.242,.135,opal)
            box(hardware,x+.064,u,z+2.531,.261,.297,.046,grey)
    put('Blue doors and west vestibules',leaf,.003,True)
    put('Latches, mail plates and entrance lights',hardware)
    porch=Form();trim=Form()
    B(porch,(rx+W)/2,dy,head-.016,W-rx,2*radius,.058,salt)
    for j in range(14):
        B(trim,rx+.077+j*.143,dy,head-.054,.012,2*radius,.019,grey)
    B(trim,W-.816,dy,head-.076,.271,.641,.071,opal)
    B(porch,W+.091,dy,head+.121,.347,2.722,.234,wash)
    for sign in (-1,1):
        B(porch,W+.073,dy+sign*(radius+.054),94.633,.204,.138,3.068,stone)
    B(trim,W+.139,dy-.05,head+.247,.288,2.887,.057,tinroof)
    B(trim,W+.067,dy+1.878,94.8,.133,.971,.362,door)
    B(trim,W+.069,dy+1.878,94.451,.131,.975,.272,door)
    B(trim,W+.036,dy-1.619,94.291,.092,.26,.516,metal)
    trim.stem(P(W+.072,dy-1.619,94.29),P(W+.104,dy-1.619,94.29),.094,.094,navy,16)
    put('Porch · stone jambs and soffit',porch,.005,True)
    put('Porch · joints and address plaques',trim)

    def text(body,x,u,z,width,m):
        t=bpy.data.curves.new('Annex outline','FONT')
        t.body=body;t.align_x=t.align_y='CENTER';t.space_character=1.054
        t.resolution_u=3;t.extrude=.018
        o=bpy.data.objects.new('Annex outline',t);col.objects.link(o)
        try:me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
        for vertex in me.vertices:
            h,k,q=vertex.co*scale
            vertex.co=R@Vector((q,h,k))
        me.update()
        verts=[tuple(v.co) for v in me.vertices]
        faces=[tuple(t.vertices) for t in me.loop_triangles if t.area>1.e-11]
        me.clear_geometry();me.from_pydata(verts,[],faces);me.update()
        me.materials.append(gm.materials[m])
        ob=bpy.data.objects.new('LAX | '+body,me)
        col.objects.link(ob);ob.location=P(x,u,z);ob.parent=frame
    text('2371',W+.139,dy+1.878,94.785,.744,ivory)
    text('Main Mall',W+.139,dy+1.878,94.449,.796,ivory)
    # Campus directory in the lawn, clear of the north-south walkway.
    signs=Form();x=11.399;u=-4.313;z=g(*P(x,u,0).xy)
    B(signs,x,u,z+1.233,.091,1.932,1.108,navy)
    for side in (-1,1):
        signs.stem(P(x,u+side*.995,z-.144),P(x,u+side*.995,z+1.875),.059,.059,metal,12)
        signs.stem(P(x,u+side*.995,z-.057),P(x,u+side*.995,z+.044),.096,.096,tinroof,12)
    B(signs,x+.047,u,z+1.035,.012,1.878,.013,metal)
    text('Landscape Architecture',x+.054,u,z+1.522,1.661,ivory)
    text('Annex',x+.054,u-.604,z+1.269,.466,ivory)
    text('2371 Main Mall',x+.054,u-.328,z+.863,1.043,ivory)
    put('Garden directory',signs,.002,True)

    path=Form();details=Form();garden=Form()
    def unit(x0,x1,y0,y1):
        vs=[(x,y,g(x,y)+.013) for x,y in ((x0+.006,y0+.006),(x1-.006,y0+.006),(x1-.006,y1-.006),(x0+.006,y1-.006))]
        path.add(vs+[(x,y,z-.033) for x,y,z in vs],[(0,1,2),(2,3,0),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],
                 rng.choice([cast,stone,stone]))
    for j in range(14):
        y=-788.227+j*1.594
        for i in range(2):
            x=-115.018+i*1.802
            unit(x,x+1.802,y,y+1.594)
    for j in range(3):
        x=-117.036+j*.669
        unit(x,x+.669,-786.473,-784.537)
    put('Jointed east walk and threshold',path)
    for j in range(22):
        x=-116.737+j*.033
        details.box((x,-785.483,g(x,-785.483)+.024),(.023,1.379,.022),grey)
    for x,y in [(-111.328,-770.935),(-111.345,-784.563)]:
        h=g(x,y)
        details.box((x,y,h+.005),(.321,.646,.066),tinroof)
        for j in range(13):details.box((x,y-.266+j*.044,h+.039),(.238,.021,.009),black)
    put('Door mat and gully grilles',details)
    # The cited 2014 notice shows the since-removed tulip tree. Leave
    # current campus inventory positions intact and keep both west paths clear.
    for j in range(12):
        x=-129.55;y=-784.861+j*.515
        h=g(x,y)
        garden.box((x,y,h+.068),(.169,.504,.287),stone)
    for x,y in [(-127.606,-781.312),(-127.811,-780.364)]:
        z=g(x,y)
        garden.stem((x,y,z-.065),(x,y,z+.119),.296,.315,stone,12)
    put('West shrub bed · interrupted kerb',garden,.007)
    xyz=[];colours=[];tris=[]
    def shoots(x,y,h,n):
        origin=Vector((x,y,g(x,y)-.017))
        for j in range(n):
            a=rng.uniform(0,tau)
            v=Vector((cos(a),sin(a),0))
            base=origin+v*rng.uniform(.012,h*.413)
            tip=base+v*h*rng.uniform(.091,.549)+Vector((0,0,h*rng.uniform(.29,1.132)))
            width=Vector((-v.y,v.x,rng.uniform(-.35,.35)))*h*rng.uniform(.019,.067)
            middle=base.lerp(tip,.54)+Vector((0,0,.074*h))
            k=len(xyz);xyz.extend([base,middle-width,tip,middle+width])
            tris.extend([(k,k+1,k+2),(k,k+2,k+3)])
            c=np.array(rng.choice([(.061,.128,.037),(.089,.117,.027),(.115,.081,.035),(.145,.161,.058)]))*rng.uniform(.6,1.252)
            colours.extend([c*.29,c*.829,c*1.148,c*.884])
    for j in range(45):
        shoots(rng.uniform(-129.205,-127.605),rng.uniform(-784.994,-778.475),rng.uniform(.276,.883),54)
    for j in range(745):
        x=rng.uniform(-111.282,-111.024);y=rng.uniform(-788.223,-766.008)
        if hit(x,y)[1]==5:shoots(x,y,rng.uniform(.057,.139),5)
    for j in range(34):shoots(rng.uniform(-125.891,-116.318),rng.uniform(-793.184,-792.487),rng.uniform(.234,.61),49)
    o=_mesh(col,frame,'Agronomy greenery',np.asarray(xyz),np.asarray(tris,'i'),
            'Wells | Summer foliage',{'Patina':np.asarray(colours)})
    o.name=o.data.name='LAX | Lawn margin, mixed sedge and shrubs'
    x,y=-96.975,-781.765
    camera(col,'AnnexFront',(x,y,g(x,y)+1.64),(-115.09,-779.535,97.516),20.97).parent=frame
    return dict(uid='VBL10377',corners_max_error_m=round(error,5),peak_m=round(top,4),
                corners_m=[round(2*W,3),round(2*L,3)],recess_m=round(W-dx,3),doors=doors,
                dormers=6,sashes=num,shingles=shingle_count,foliage_triangles=len(tris),
                colliders=sum('collider' in o for o in col.objects),cameras=['AnnexFront'])
