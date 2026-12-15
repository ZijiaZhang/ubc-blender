"""6385 and 6395 Hawthorn Lane. Exterior work in garden metres.

The surveyed roof outlines wrap cross-gabled, four-storey blocks. Do not
extrude the fifth GIS floor as a fifth row of windows. Source register in
Documentation/Research/ThunderbirdHomes_Hawthorn.md.
"""
from math import cos, sin, tau
from pathlib import Path
import json
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix
from Campus_Access import group, Grade, camera
from Mall_North import _mesh
from Mall_Residence import Wall
from Maquette import Form
import Garden_Materials as gm


ROOT=Path(__file__).resolve().parents[1]
MODULE='HawthornMall'
VIEWS=['CascaraLane','SumacWest','HawthornCourt']
SITES={
    'CSCA': ('VBL10347',6385,(-213.68715,-1030.54605),99.51,96.27),
    'SUMA': ('VBL10041',6395,(-249.62411,-1040.71226),98.53,95.31)
}
SCANS={'Hawthorn | '+k: ('Architecture/concrete_wall_007_base.jpg',t) for k,t in [
    ('Burnt 0',[.839,.318,.221]), ('Burnt 1',[1.038,.414,.326]),
    ('Burnt 2',[.927,.409,.311]), ('Burnt 3',[.813,.299,.235]),
    ('Joint',[.854,.745,.661]), ('Lime',[1.943,1.811,1.539]),
    ('Flue',[1.555,1.316,1.045]), ('Shingle',[.218,.231,.259]),
    ('Brown slate',[.203,.158,.127]), ('Basalt',[.724,.766,.810])]}


def palette():
    for tag,(_,tint) in SCANS.items():
        mat=bpy.data.materials['Garden | Coping'].copy()
        mat.name=tag
        n=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY'
               and not n.inputs[2].is_linked)
        n.inputs[2].default_value=(*tint,1.)
        key='hw_'+tag.split(' | ')[1]
        gm.materials[key]=mat
        gm.meters[key]=2.48
    for key,tag in [('oak','Garden | Cedar'),('seal','Street | Black gasket'),
                    ('lamp','Barber | Opal'),('paint','Campus skin | White'),
                    ('lead','Garden | Pewter'),('shade','IBLC | Blind'),
                    ('sill','Garden | Coping'),('metal','Garden | Aluminium')]:
        gm.materials['hw_'+key]=bpy.data.materials[tag]
        gm.meters['hw_'+key]=1.72
    for j in range(5):
        gm.materials['hw_lite'+str(j)]=bpy.data.materials['Street | Reflected daylight '+str(j)]
        gm.meters['hw_lite'+str(j)]=1.


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    inv=world.inverted()
    tin=Grade(scene)
    col=group(scene,'111 | Hawthorn Lane · Cascara and Sumac',MODULE)
    col['sources']='UBC buildings VBL10347 VBL10041, entrances, routes, hardscape 64 and 450, HRDEM, UBCPT, Village Gate Homes, W24'
    survey=json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    rng=random.Random(63856395)
    palette()
    stats=dict(walks=[],cameras=VIEWS)

    def ground(p):
        return tin(*(world@Vector((*p,0.))).xy)

    def put(label,f,solid=False,edge=0.):
        ob=gm.asset(col,label,f,edge,origin)
        ob.parent=frame
        if solid:
            ob['collider']='mesh'
        if edge:
            ob.modifiers[0].segments=1
        return ob

    def box_stop(label,w,d,u,z,depth,span,h):
        ob=bpy.data.objects.new(label,None)
        col.objects.link(ob)
        ob.parent,ob.location=frame,w.p(d,u,z)
        ob.rotation_euler.z=w.angle
        ob.empty_display_size=.033
        ob['collider']='box'
        ob['size_m']=[depth,span,h]

    def quad(f,w,d,a,b,z,h,k):
        if b-a>.004 and h-z>.004:
            f.add([w.p(d,t,v) for t,v in ((a,z),(b,z),(b,h),(a,h))],[(0,1,2,3)],k)

    def slab(f,xy,thick,k):
        # Roof quads are ordered CCW from above.
        points=[Vector(p) for p in xy]
        if (points[1]-points[0]).cross(points[2]-points[0]).z<0:
            points.reverse()
        f.add(points+[p-Vector((0,0,thick)) for p in points],
              [(0,1,2,3),(7,6,5,4),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],k)

    def record(label,p,q):
        stats['walks'].append([label,*p,*q,0.,round(ground(p),4),round(ground(q),4)])

    def sign(w,d,u,z,text,height):
        cv=bpy.data.curves.new(text,'FONT')
        cv.body,cv.size,cv.align_x,cv.align_y=text,height,'CENTER','CENTER'
        cv.resolution_u=3
        tmp=bpy.data.objects.new(text,cv)
        col.objects.link(tmp)
        me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(cv)
        me.transform((w.rot@Matrix(((0,0,1),(1,0,0),(0,1,0)))).to_4x4())
        me.materials.append(gm.materials['hw_paint'])
        ob=bpy.data.objects.new('Hawthorn | '+text,me)
        col.objects.link(ob)
        ob.parent,ob.location=frame,w.p(d,u,z)

    for code,(uid,number,entrance,ridge,eave) in SITES.items():
        casc=code=='CSCA'
        src,=[ob for ob in scene.objects if ob.name.startswith('BLD_'+code+'_')]
        assert src['uid']==uid and scene.unit_settings.scale_length==1.
        rec,=[r for r in survey if r['code']==code]
        pts=[inv@Vector(p) for p in rec['vertices']]
        old=[inv@src.matrix_world@v.co for v in src.data.vertices]
        delta=max(min((p-q).length for q in old) for p in pts)
        assert delta<.002
        highest=max(p.z for p in pts)
        edges={a:b for a,b,c in rec['faces'] if pts[a].z==pts[b].z<pts[c].z}
        k=next(iter(edges))
        ring=[]
        while k in edges:
            ring.append(pts[k].xy.copy())
            k=edges.pop(k)
        assert not edges and len(ring)==(16 if casc else 32)
        west,east=min(p.x for p in ring),max(p.x for p in ring)
        south,north=min(p.y for p in ring),max(p.y for p in ring)
        mid=(west+east)/2
        base=ground(entrance)+.026
        origin=(*entrance,base)
        toe=min(ground(p) for p in ring)-.499
        datum=85.13 if casc else 83.83
        pitch=(eave-datum-.341)/4
        s=stats[code]=dict(uid=uid,max_xyz_m=round(delta,6),ridge_m=ridge,eave_m=eave,
                           highest_cap_m=round(highest,4),entry=origin,window_groups=0,bricks=0,guards=0)
        shell,faces,stone,trim,roof,metal,porch=(Form() for _ in range(7))
        tile='hw_Shingle' if casc else 'hw_Brown slate'

        def light(w,u,z,width,h,n,divider=True):
            start=u-width*.5
            quad(faces,w,.019,start-.033,start+width+.033,z-.031,z+h+.031,'hw_seal')
            module=width/n
            for j in range(n):
                v=start+j*module
                quad(faces,w,.028,v,v+module,z,z+h,'hw_lite'+str(rng.randrange(5)))
                if rng.random()<.41:
                    drop=rng.uniform(.09,.88)*h
                    quad(faces,w,.034,v+.027,v+module-.027,z+h-drop,z+h,'hw_shade')
                    w.box(faces,.038,v+module*.5,z+h-drop,.013,module-.053,.026,'hw_metal')
                if divider and (j==0 or j==n-1):
                    w.box(faces,.071,v+.5*module,z+h*.54,.072,module,.042,'hw_paint')
            for j in range(n+1):
                w.box(faces,.082,start+module*j,z+h*.5,.126,.057,h+.044,'hw_paint')
            for zz in (z,z+h):
                w.box(faces,.09,u,zz,.14,width+.055,.061,'hw_paint')
            w.box(faces,.108,u,z-.059,.229,width+.154,.068,'hw_sill')
            s['window_groups']+=1
            return start-.034,start+width+.034,z-.044,z+h+.041

        def balcony(w,u,z,width,depth):
            w.box(metal,depth/2,u,z-.091,depth,width+.124,.192,'hw_Lime')
            for end in (-1,1):
                t=u+end*width*.5
                w.box(metal,depth,t,z+.484,.053,.053,1.028,'hw_seal')
                for h in (.089,.979):
                    w.box(metal,depth/2,t,z+h,depth,.052,.044,'hw_seal')
                n=max(1,round(depth/.129))
                for j in range(1,n):
                    w.box(metal,depth*j/n,t,z+.53,.014,.018,.89,'hw_seal')
            for h in (.089,.891,.979):
                w.box(metal,depth,u,z+h,.054,width,.048,'hw_seal')
            n=round(width/.119)
            for j in range(1,n):
                w.box(metal,depth,u+width*(j/n-.5),z+.488,.019,.017,.803,'hw_seal')
            s['guards']+=1

        def courses(w,z0,z1,holes):
            for j in range(int((z1-z0)/.082)):
                z=z0+j*.082
                gaps=[(a,b) for a,b,low,high in holes if z+.074>low and z<high]
                x=-.111*(j%2)
                while x<w.w-.019:
                    a,b=max(0.,x)+.004,min(x+.222,w.w)-.004
                    for p,q in gaps:
                        if a<q and b>p:
                            if a<p:
                                b=p
                            else:
                                a=q
                    if b>a+.011:
                        quad(stone,w,.149+rng.uniform(-.002,.003),a,b,z,z+.073,
                             'hw_Burnt '+str(rng.choice([0,1,1,2,2,3])))
                        s['bricks']+=1
                    x+=.222

        # End gables are perpendicular to the central ridge. The dormer
        # fascia and chimney caps break up the two long roof silhouettes.
        qnorth=north-5.23
        qsouth=south+(7.68 if casc else 6.91)
        for edge in (west-.477,east+.477):
            slab(roof,[(edge,qsouth,eave),(edge,qnorth,eave),(mid,qnorth,ridge),(mid,qsouth,ridge)],.157,tile)
            trim.box((edge,(qnorth+qsouth)/2,eave-.103),(.097,qnorth-qsouth,.218),'hw_Lime')
        for end,peak,far in ((south-.504,qsouth,qsouth+5.701),(north+.526,qnorth,qnorth-5.72)):
            for y,h in ((end,eave-2.259),(far,eave-.072)):
                slab(roof,[(west-.639,y,h),(east+.639,y,h),(east+.639,peak,ridge),(west-.639,peak,ridge)],
                     .165,tile)
                trim.box((mid,y,h-.092),(east-west+1.432,.107,.208),'hw_Lime')
                for x in (west-.62,east+.62):
                    trim.stem((x,y,h-.083),(x,peak,ridge-.075),.114,.114,'hw_Lime',6)
            for x in (west,east):
                pts=[(x,end,eave-2.259),(x,peak,ridge-.08),(x,far,eave-.072),(x,far,eave-2.26)]
                if (x==east)==(end<peak):
                    pts.reverse()
                roof.add(pts,[(0,1,2,3)],'hw_Lime')
            # Shed across the short elevation, with a recessed top band.
            sign_y=-1 if end<peak else 1
            shed=end-sign_y*1.173
            cap=eave-.083
            slab(roof,[(west+3.03,shed+.31*sign_y,cap),(east-3.03,shed+.31*sign_y,cap),
                       (east-3.03,peak,ridge+.017),(west+3.03,peak,ridge+.017)],.105,tile)
            roof.box((mid,shed,(cap+eave-2.667)/2),(east-west-6.236,.127,2.621),'hw_Flue')
            for x in (west+3.115,east-3.115):
                face=(0,1,2) if ((x<mid)==(end>peak)) else (2,1,0)
                roof.add([(x,shed,eave-2.641),(x,peak,ridge-.098),(x,shed,cap)],[face],'hw_Flue')
            edge=Wall((mid,shed+sign_y*.073),(mid-sign_y,shed+sign_y*.073))
            for j in range(4):
                light(edge,(j-1.5)*3.206,eave-2.156,2.221,1.739,3 if j in (0,3) else 2)
            for t in (-4.809,4.809):
                balcony(edge,t,eave-2.234,2.33,.31)

        for j in range(4 if casc else 5):
            y=qsouth+(qnorth-qsouth)*(j+.34)/(3.68 if casc else 4.68)
            for side in (-1,1):
                x=mid+side*4.991
                crown=highest-(.32 if (j+side)%3 else 0)
                lo=ridge-2.44
                roof.box((x,y,(lo+crown)/2-.146),(.721,1.163,crown-lo-.292),'hw_Flue')
                roof.box((x,y,crown-.28),(.846,1.264,.117),'hw_sill')
                for u in (-.301,.301):
                    roof.box((x,y+u,crown-.147),(.538,.481,.175),'hw_seal')
                    roof.box((x,y+u,crown-.037),(.642,.545,.074),'hw_lead')
        for a,b in zip(ring,ring[1:]+ring[:1]):
            w=Wall(a,b)
            L=w.w
            ends=max(a.y,b.y)<south+.521 or min(a.y,b.y)>north-.53
            lobby=ends and min(a.y,b.y)<south+1 and min(a.x,b.x)<entrance[0]<max(a.x,b.x)
            garage=not casc and a.x<west+.14 and b.x<west+.14 and max(a.y,b.y)<-1029
            terminal=min(min(a.y,b.y)-south,north-max(a.y,b.y))<.55
            extent=eave-1.758 if terminal else eave-.003
            floor=datum
            cut=[]
            gaps=[]
            if lobby:
                t=(Vector(entrance)-a).dot((b-a).normalized())
                inset=(w.rot.transposed()@(Vector((*entrance,0))-w.o)).x
                s['recess_m']=round(-inset,4)
                gaps.append((t-1.573,t+1.573,base+2.803))
                for u in (t-1.573,t+1.573):
                    w.box(shell,inset*.5,u,(base+2.813+toe)*.5,-inset+.071,.121,base+2.813-toe,'hw_Burnt 1')
                w.box(shell,inset,t,base+1.337,.092,3.123,2.996,'hw_seal')
                w.box(porch,inset+.081,t,base+1.228,.047,2.827,2.334,'hw_lite2')
                for u in (-1.392,-.523,.523,1.392):
                    w.box(porch,inset+.139,t+u,base+1.232,.109,.096,2.475,'hw_oak')
                for h in (.124,2.313,2.509):
                    w.box(porch,inset+.148,t,base+h,.11,2.879,.098,'hw_oak')
                w.rod(porch,inset+.234,t+.42,base+.795,inset+.234,t+.42,base+1.462,.021,'hw_metal')
                w.box(porch,inset*.5,t,base+2.791,-inset+.53,3.543,.132,'hw_sill')
                for u in (-1.81,1.81):
                    w.box(porch,.225,t+u,base+2.176,.104,.132,.254,'hw_lamp')
                sign(w,.264,t,base+2.786,str(number),.149)
            if garage:
                # The original driveway ends at the west wall. The dark
                # overhead gate closes the service recess at the back.
                center=(Vector((-255.17,-1035.21))-a).dot((b-a).normalized())
                z=ground(w.p(.23,center,0).xy)
                gaps.append((center-3.145,center+3.145,z+2.771))
                w.box(shell,-1.845,center,z+1.33,.088,6.421,3.027,'hw_seal')
                for u in (center-3.16,center+3.16):
                    w.box(shell,-.852,u,z+1.22,2.058,.139,3.188,'hw_Burnt 1')
                for j in range(14):
                    w.box(trim,-1.795,center,z+.109+j*.184,.044,6.212,.137,'hw_lead')
                w.box(trim,-.779,center,z+2.733,2.37,6.526,.153,'hw_Burnt 2')
            private=[]
            if not casc and max(a.x,b.x)<west+.45 and L>13.:
                # Six short entrance paths appear in pedestrian polygon 450.
                # The sidewalk starts west of the foot of these flights.
                for y in (-993.94,-1000.6,-1006.21,-1012.62,-1018.83,-1024.84):
                    if not min(a.y,b.y)+.56<y<max(a.y,b.y)-.56:
                        continue
                    t=(Vector((-254.90,y))-a).dot((b-a).normalized())
                    private.append(t)
                    z=max(ground(w.p(.391,t,0).xy)+.093,datum)
                    w.box(porch,.097,t,z+1.164,.12,1.305,2.396,'hw_seal')
                    w.box(porch,.167,t,z+1.126,.081,1.122,2.172,'hw_oak')
                    w.box(porch,.214,t,z+1.639,.031,.792,.843,'hw_lite2')
                    w.box(porch,.259,t+.41,z+.99,.105,.062,.391,'hw_metal')
                    w.box(porch,.702,t,z+2.451,1.355,1.829,.136,'hw_lead')
                    dmax=3.465
                    end_z=ground(w.p(dmax,t,0).xy)+.029
                    n=max(2,round((z-end_z)/.147))
                    for k in range(n):
                        d=.19+(dmax-.19)*(k+.5)/n
                        h=z+(end_z-z)*k/n
                        w.box(porch,d,t,h-.185,(dmax-.19)/n-.005,1.27,.363,'hw_Basalt')
                    shell.add([w.p(d,t+u,h) for d,u,h in ((.19,-.634,z),(dmax,-.634,end_z),
                               (dmax,.634,end_z),(.19,.634,z))],[(0,1,2,3)],'hw_Basalt')
                    for offset in (-.599,.599):
                        for d,h in ((.357,z),(dmax,end_z)):
                            w.rod(metal,d,t+offset,h-.125,d,t+offset,h+.941,.023,'hw_seal')
                        w.rod(metal,.357,t+offset,z+.941,dmax,t+offset,end_z+.941,.023,'hw_seal')
                        box_stop('SUMA | Stoop rails',w,1.819,t+offset,(z+end_z)*.5+.437,3.213,.062,1.036)
                    s['stoops']=1+s.get('stoops',0)
            left=0.
            for low,high,z in gaps+[(L,L,toe)]:
                quad(shell,w,0,left,low,toe,extent,'hw_seal')
                quad(shell,w,0,low,high,z,extent,'hw_seal')
                cut.append((low,high,toe,z))
                left=high
            if L>3.51:
                n=max(1,round(L/(4.62 if ends else 3.788)))
                span=L/n
                for level in range(3 if ends else 4):
                    for j in range(n):
                        t=span*(j+.5)
                        bottom=floor+pitch*level
                        if level==0 and any(abs(t-v)<1.932 for v in private):
                            continue
                        if any(l-span*.38<t<r+span*.38 and bottom<h for l,r,h in gaps):
                            continue
                        deck=not ends and level>0 and (j%3==0 if L>12. else j==n//2)
                        width=min(2.408,span-.611)
                        sill=bottom+(.12 if deck else .69)
                        if level==0:
                            sill=max(sill,ground(w.p(.193,t,0).xy)+.452)
                        height=min(bottom+pitch-.358,extent-.202)-sill
                        if height<.633:
                            continue
                        cut.append(light(w,t,sill,width,height,3 if width>1.88 else 2))
                        if deck:
                            balcony(w,t,bottom+.039,width+.156,1.174 if casc else 1.04)
                        if level<3:
                            w.box(trim,.139,t,sill+height+.098,.095,width+.172,.116,'hw_Burnt 0')
                        if not casc and level==1 and not deck and L>12. and a.x<mid:
                            slab(trim,[w.p(d,t+u,sill+height+.098-d*.207) for d,u in
                                 ((.192,-1.394),(1.033,-1.394),(1.033,1.394),(.192,1.394))],.063,'hw_lead')
                h=ground(w.p(.226,.105,0).xy)+.155
                w.rod(trim,.223,.109,h,.223,.109,extent,.042,'hw_lead')
            start=max(toe+.047,min(ground(a),ground(b))+.181)
            bound=min(extent,start+(4.282 if ends else 3.317))
            if L>.16:
                courses(w,start,bound,cut)
            heights=sorted({toe,start,bound,extent,*[h for region in cut for h in region[2:] if toe<h<extent],
                            min(extent,datum+pitch*3)})
            for z,h in zip(heights,heights[1:]):
                if z>=extent:
                    continue
                mat=('hw_Basalt' if z<start else 'hw_Joint' if z<bound else
                     'hw_Lime' if z>=datum+3*pitch else 'hw_Burnt 1')
                u=0.
                for p,q,low,high in sorted(cut)+[(L,L,z,h)]:
                    if z>=high or h<=low:
                        continue
                    quad(trim,w,.134,u,p,z,h,mat)
                    u=max(u,q)
            w.box(trim,.084,L*.5,extent-.041,.261,L+.07,.134,'hw_Lime')
            # Thin vertical returns close the joints on the exposed corners.
            w.box(trim,.059,.011,(extent+toe)*.5,.186,.158,extent-toe,'hw_Burnt 0')
        put(code+' | Cross gables dormers and flues',roof,True)
        put(code+' | Recessed openings and shell',shell,True)['replaces_uid']=uid
        put(code+' | Fired brick relief',stone)
        put(code+' | Siding trims and gutters',trim)
        put(code+' | Punched windows and sash',faces)
        put(code+' | Guards and decks',metal)
        put(code+' | Glazed entrance',porch,edge=.003)

    # Photo of 6385, stone gateway, dark square pergola bars and stair.
    origin=(-220.,-1030.,84.)
    hardware,entries,footings,plant=Form(),Form(),Form(),Form()
    axis=Wall((-211.11,-1036.33),(-213.29,-1031.402))
    low=ground(axis.o.xy)+.025
    high=ground(axis.p(0,axis.w,0).xy)+.076
    rise=(high-low)/5
    assert .106<rise<.197
    stats['stairs_m']=[5,round(rise,4)]
    footings.add([axis.p(d,t,z) for d,t,z in ((-1.145,0,low),(1.145,0,low),
                  (1.145,axis.w,high),(-1.145,axis.w,high))],[(0,1,2,3)],'hw_Basalt')
    for j in range(5):
        z=low+(j+1)*rise
        axis.box(entries,0,axis.w*(j+.5)/5,z-.186,2.36,axis.w/5-.007,.372,'hw_Basalt')
        axis.box(entries,0,axis.w*j/5+.034,z-.026,2.36,.081,.063,'hw_sill')
    for side in (-1,1):
        for j in range(3):
            t=axis.w*j*.5
            h=low+(high-low)*j*.5
            axis.rod(hardware,side*1.077,t,h-.089,side*1.077,t,h+1.041,.025,'hw_seal')
        axis.rod(hardware,side*1.077,-.174,low+1.011,side*1.077,axis.w+.166,high+1.067,.027,'hw_seal')
        box_stop('CSCA | Handrail',axis,side*1.077,axis.w*.5,(high+low)*.5+.53,.079,axis.w+.31,1.015)
    gate=Wall((-211.104,-1036.24),(-211.104,-1035.24))
    # A cross-beam rests on the two piers flanking the stair.
    for s in (-1,1):
        d=s*1.985
        z=ground(gate.p(d,.33,0).xy)
        gate.box(entries,d,.33,(z+low+2.421)*.5,.797,.822,low+2.912-z,'hw_Basalt')
        for j in range(10):
            gate.box(entries,d,.33,low+.134+j*.253,.819,.847,.239,
                     'hw_Burnt 0' if j==8 else 'hw_sill' if j%3 else 'hw_Basalt')
        gate.box(entries,d,.33,low+2.599,1.015,.977,.134,'hw_Lime')
        box_stop('CSCA | Stone pier',gate,d,.33,(low+z)*.5+1.192,.825,.842,low+2.926-z)
    gate.box(hardware,0,.33,low+2.713,5.247,.217,.243,'hw_seal')
    for j in range(9):
        gate.box(hardware,(j-4)*.576,.33,low+2.886,.117,1.745,.141,'hw_seal')
    marker=Wall((-209.119,-1036.352),(-208.119,-1036.352))
    marker.box(entries,.021,0,low+1.458,.063,.586,.645,'hw_lead')
    for text,h,size in [('6385',1.619,.149),('Hawthorn',1.454,.078),('Lane',1.341,.082)]:
        sign(marker,.061,0,low+h,text,size)
    record('CSCA entry',(-211.11,-1036.33),(-213.29,-1031.402))
    record('SUMA entry',(-249.62,-1044.43),(-249.62,-1041.39))
    record('West Mall',(-259.57,-983.38),(-259.49,-1042.91))
    record('Hawthorn court',(-224.31,-1034.15),(-224.29,-999.625))
    # The two roughly parallel paths, hard surface polygon 450, enclose
    # a long planted lawn. Keep the TIN as the physics mesh.
    for x,width in ((-224.304,.915),(-233.275,1.348)):
        for j in range(42):
            y=-1035.289+j*.901
            pts=[(x+d,y+t) for d,t in ((-width/2,0),(width/2,0),(width/2,.893),(-width/2,.893))]
            entries.add([Vector((*p,ground(p)+.008)) for p in pts],[(0,1,2,3)],'hw_sill')
    for y in (-1033.83,-1015.86,-998.71):
        x=-228.755
        z=ground((x,y))
        entries.box((x,y,z+.154),(2.198,.541,.486),'hw_Burnt 1')
        entries.box((x,y,z+.449),(2.267,.616,.116),'hw_Basalt')
        wall=Wall((x,y),(x,y+1))
        box_stop('Hawthorn | Garden bench',wall,0,0,z+.203,2.226,.594,.61)
    # The owner photograph shows flowering trees absent from the local
    # tree census. Locations and branching are estimates inside the lawn.
    leaves,tri,tint=[],[],[]
    for j,(x,y) in enumerate([(x,y) for y in (-1032.14,-1023.48,-1014.74,-1005.24,-998.27)
                              for x in (-231.106,-226.873)]):
        x+=rng.uniform(-.287,.287)
        y+=rng.uniform(-.248,.248)
        z=ground((x,y))
        trunk=Vector((x,y,z-.077))
        joint=trunk+Vector((.067,-.105,rng.uniform(1.77,2.16)))
        plant.stem(trunk,joint,.117,.068,'hw_oak',10)
        wall=Wall((x,y),(x,y+1))
        box_stop('Hawthorn | Orchard stem',wall,0,0,z+.872,.205,.213,1.889)
        for i in range(7):
            a=i*2.4+j
            elbow=joint+Vector((.686*cos(a),.686*sin(a),rng.uniform(.28,1.27)))
            plant.stem(joint,elbow,.054,.031,'hw_oak',7)
            for t in range(4):
                b=a+rng.uniform(-1.12,1.12)
                d=rng.uniform(.411,1.256)
                twig=elbow+Vector((d*cos(b),d*sin(b),rng.uniform(.121,1.009)))
                plant.stem(elbow,twig,.027,.009,'hw_oak',5)
                for k in range(42):
                    r=k*2.39+b
                    spread=rng.uniform(.035,.531)
                    p=twig+Vector((spread*cos(r),spread*sin(r),rng.uniform(-.348,.391)))
                    blade=Vector((cos(r),sin(r),rng.uniform(-.195,.733)))*rng.uniform(.108,.228)
                    across=Vector((-sin(r),cos(r),.24))*rng.uniform(.039,.074)
                    m=len(leaves)
                    leaves.extend([p,p+blade*.48+across,p+blade,p+blade*.47-across])
                    tri.extend([(m,m+2,m+1),(m,m+3,m+2)])
                    c=np.array(rng.choice([(.057,.126,.022),(.158,.211,.044),(.092,.167,.034),(.153,.141,.041)]))
                    if k%16==0:
                        c=np.array((.692,.557,.525))
                    tint.extend([c*.67,c*.87,c*1.21,c])
    # Clip hedges to the garden side of the sidewalk and leave breaks for
    # the private entries. Heights, density and individual stems are estimates.
    def hedge(x,y,h,r):
        z=ground((x,y))
        for j in range(9):
            t=j*2.46
            height=h*rng.uniform(.72,1.097)
            root=Vector((x,y,z-.138))
            end=root+Vector((cos(t)*r*.71,sin(t)*r*.71,height+.07))
            plant.stem(root,end,.018,.005,'hw_oak',5)
            for k in range(13):
                p=root.lerp(end,.491+k*.044)
                theta=t+k*2.38
                blade=Vector((cos(theta),sin(theta),rng.uniform(.061,.946)))*rng.uniform(.116,.234)
                across=Vector((-sin(theta),cos(theta),.089))*.071
                m=len(leaves)
                leaves.extend([p,p+blade*.48+across,p+blade,p+blade*.48-across])
                tri.extend([(m,m+2,m+1),(m,m+3,m+2)])
                c=np.array(rng.choice([(.044,.085,.021),(.082,.129,.023),(.052,.071,.016)]))
                tint.extend([c*.58,c*.86,c*1.149,c])
    for y in np.arange(-1030.,-985.,.422):
        if min(abs(y-u) for u in (-993.94,-1000.6,-1006.21,-1012.62,-1018.83,-1024.84))>1.153:
            hedge(-257.61,y,.788,.511)
    for x in np.arange(-220.67,-199.97,.429):
        if abs(x+212.644)>2.429:
            hedge(x,-1033.943,rng.uniform(.694,.929),.541)
            hedge(x,-1033.25,rng.uniform(.934,1.367),.58)
    foliage=_mesh(col,frame,'Hawthorn flowering trees',np.array(leaves),np.array(tri,'i'),
                  'Wells | Summer foliage',{'Patina':np.array(tint)})
    foliage.name=foliage.data.name='Hawthorn | Orchard foliage'
    put('Hawthorn | Trunks and forked branches',plant)
    put('Hawthorn | Granite gateway and path',entries)
    put('Hawthorn | Pergola and stair rails',hardware,edge=.002)
    put('Hawthorn | Stair support',footings,True)
    for name,p,q,lens in [
            ('CascaraLane',(-211.93,-1049.86),(-211.04,-1031.17,90.461),19.48),
            ('SumacWest',(-272.61,-1042.38),(-253.415,-1023.427,89.033),22.84),
            ('HawthornCourt',(-228.772,-1036.37),(-227.721,-1019.446,86.711),20.317)]:
        camera(col,name,(*p,ground(p)+1.667),q,lens).parent=frame
    bpy.context.view_layer.update()
    return stats
