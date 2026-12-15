"""Northern end of Learners' Walk and approaches to Buchanan Block B.

Control is UBC GIS landscape_hard OBJECTID 692, paths 4000/4008, 4257/4258,
1088/6012, and the south facade of VSBL10026 in the existing garden frame.
All heights come from the v010 walkable TIN. Hardware sizes and positions are
visual estimates. Do not extend these surfaces through the building shell.
"""
import sys
from pathlib import Path
from math import cos,sin,tau
import numpy as np
import bpy
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Campus_Access import group,camera,Grade
from Mall_North import _mesh
from Maquette import Form
import Garden_Materials as gm


# Coordinates follow the surveyed lines inset by 1–2 cm into the paving.
# Adjacent cells share exact corners, including the two skew intersections.
# Each quad is SW, SE, NE, NW. Keep v010's 53 courses at the southern joint.
A,B=(23.74075,51.75),(30.32369,51.75)
C,D=(23.552,63.780),(30.193,63.951)
E,F=(23.602,68.645),(30.205,68.656)
G,H=(23.577,83.324),(30.186,83.574)
I,J=(7.926,83.315),(13.538,83.321)
K,L=(31.854,83.574),(38.030,83.574)
P,Q=(7.926,88.086),(13.538,88.096)
R,S=(23.577,88.105),(30.186,88.108)
T,U=(31.854,88.112),(38.030,88.110)
PATCHES=[
    # label, corners, east-west bond, concrete on low and high sides
    ('Learners', (A,B,D,C), False, (True,True)),
    ('Median', (E,F,H,G), False, (True,True)),
    ('Memorial SW', ((7.926,63.823),C,E,(7.926,68.650)), True, (True,True)),
    ('South crossing', (C,D,F,E), True, (False,False)),
    ('Memorial SE', (D,(38.030,63.961),(38.030,68.647),F), True, (True,True)),
    ('West turn', (I,J,Q,P), True, (True,False)),
    ('Memorial NW', (J,G,R,Q), True, (True,True)),
    ('North crossing', (G,H,S,R), True, (False,True)),
    ('Bed end', (H,K,T,S), True, (True,True)),
    ('East turn', (K,L,U,T), True, (True,False)),
    ('Passage', (P,Q,(13.562,100.894),(7.935,100.9)), False, (True,True)),
    ('Block B', (T,U,(38.030,100.858),(31.879,100.868)), False, (True,True)),
]
FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]


def _surface(col,frame,sample,rng):
    """Cut brick units and kerbs to the sloping grade. Native north-strip
    packing requires 12 points, a metric atlas and two colour ramps per unit."""
    edges=Form()
    cells=[];tints=[];areas={}
    def at(q,u,v):
        u,v=np.asarray(u)[...,None],np.asarray(v)[...,None]
        return (1-v)*((1-u)*q[0]+u*q[1])+v*((1-u)*q[3]+u*q[2])
    def slab(q):
        heights=[sample(x,y)+.009 for x,y in q]
        edges.add([(x,y,z-h) for h in [.079,0.] for (x,y),z in zip(q,heights)],FACES,'Cast')
    for label,corners,across,sides in PATCHES:
        q=np.asarray(corners)
        if across:q=q[[0,3,2,1]]
        length=np.linalg.norm(q[3:1:-1]-q[:2],axis=1).mean()
        width=np.linalg.norm(q[[1,2]]-q[[0,3]],axis=1).mean()
        lo=.15/width if sides[0] else 0.
        hi=1.-(.15/width if sides[1] else 0.)
        for u,w in [(0.,lo),(hi,1.)]:
            if w==u:continue
            n=round(length/1.25)
            for i in range(n):
                p=at(q,[u,w,w,u],(i+np.array([.002,.002,.998,.998]))/n)
                slab(p[[0,3,2,1]] if across else p)
        flags=label in ('Passage','Block B')
        nx=round(width*(hi-lo)/.602) if flags else (53 if label in ('Learners','Median') else round(width*(hi-lo)/.119))
        ny=round(length/(.602 if flags else .25))
        a,b=np.mgrid[0:nx,0:ny+1].reshape(2,-1)
        select=(b<ny) if flags else (b<ny)|(a%2==1)
        a,b=a[select],b[select]
        left=lo+(hi-lo)*a/nx
        right=lo+(hi-lo)*(a+1)/nx
        offset=0. if flags else (a%2)*.5
        near=np.maximum(0.,(b-offset)/ny)
        far=np.minimum(1.,(b+1-offset)/ny)
        tiles=at(q,np.stack([left,right,right,left],1),np.stack([near,near,far,far],1))
        if across:tiles=tiles[:,[0,3,2,1]]
        cells.append(tiles)
        t0,t1,t2,t3=tiles.transpose(1,0,2)
        area=np.cross(np.pad(t2-t0,((0,0),(0,1))),np.pad(t3-t1,((0,0),(0,1))))[:,2]*.5
        assert area.min()>.006
        areas[label]=round(float(area.sum()),3)
        # Compression marks along the edges, occasional iron-rich clay bands,
        # and a low-frequency change in surface wear across adjoining bricks.
        x,y=tiles.mean(1).T
        band=((x if across else y)-8.)%8.<1.65
        tone=np.clip(rng.normal(.726,.067,len(a)),.52,.94)*np.where(band&(a%2==0),.685,1.)
        mottled=.994+.034*np.sin(1.56*x+.66*y)+.039*np.sin(2.8*y-.91*x+.39*np.cos(2.4*x))
        gap=np.minimum(a if sides[0] else nx,nx-a-1 if sides[1] else nx)
        tone*=mottled*(1.-.197*np.exp(-np.asarray(gap)/1.5))
        warm=rng.normal(.0,.021,len(a))
        if flags:
            shade=np.clip(rng.normal(.969,.041,len(a)),.86,1.10)*mottled*(1.-.083*np.exp(-np.asarray(gap)/1.5))
            tints.append(np.stack([shade*1.015,shade,shade*.972],1))
        else:
            tints.append(np.stack([tone*1.064+warm,tone*.944,tone*.791-warm],1))
    xy=np.vstack(cells);n=len(xy)
    sign=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])
    xy+=sign*rng.uniform(.00165,.0021,(n,1,1))
    surface=np.array([sample(x,y,True) for x,y in xy.reshape(-1,2)]).reshape(-1,4)
    zc=np.array([sample(x,y,True) for x,y in xy.mean(1)])
    h=rng.uniform(.005,.0068,(n,1))+np.maximum(0.,zc-surface.mean(1))[:,None]
    pts=np.empty((n,12,3),'f')
    pts[:,:4,:2]=pts[:,4:8,:2]=xy
    pts[:,8:,:2]=xy+sign*.0019
    pts[:,:4,2]=surface-.015
    pts[:,4:8,2]=surface+h-.00195;pts[:,8:,2]=surface+h
    pattern=[[8,9,10],[8,10,11]]
    for offset in (0,4):
        for j in range(4):
            a=offset+j;b=offset+(j+1)%4
            pattern.extend(([a,b,b+4],[a,b+4,a+4]))
    faces=(12*np.arange(n,dtype='i')[:,None,None]+np.array(pattern,'i')).reshape(-1,3)
    square=np.array([[0,0],[1,0],[1,1],[0,1]])
    uv=(rng.integers(0,6,(n,1,2))+.032+np.vstack([square+.005,square,square+sign*.015])*.93)/6
    colors=np.repeat(np.vstack(tints)[:,None,:],12,axis=1)
    colors[:,:4]*=.245;colors[:,4:8]*=.66
    obj=_mesh(col,frame,'Memorial',pts.reshape(-1,3),faces,'Library Garden | Weathered plaza units',
        {'Batch tone':colors.reshape(-1,3),'Arris':np.tile([0.]*4+[1.]*4+[0.]*4,n)},uv.reshape(-1,2))
    obj.name=obj.data.name='BuchWalk | Memorial Road and Block B'
    obj['ground_source']='UBC landscape_hard 692. v010 TIN, class 17.'
    obj['field_units']=n;obj['border_units']=0
    obj['horizontal_area_m2']=sum(areas.values())
    return edges,dict(bricks=n,kerbs=len(edges.v)//8,fields_m2=areas,shoulders_tested=4*n,
                      over_grade_m=[round(float(h.min()),5),round(float(h.max()),5)])


def _verge(col,frame,sample,rng):
    """Small clumps break the turf cut beside the kerb. A few folded leaves
    concentrate around the four inventoried Catalpa in the Memorial median."""
    pts=[];faces=[];colors=[]
    leaves=tufts=0
    brown=np.array([.127,.069,.023])
    green=np.array([.073,.111,.021])
    for _,corners,across,sides in PATCHES:
        q=np.asarray(corners)
        if across:q=q[[0,3,2,1]]
        for k,worn in enumerate(sides):
            if not worn:continue
            start,end=q[k],q[3-k]
            length=np.linalg.norm(end-start)
            tangent=(end-start)/length
            inside=(q[1-k]-q[k])/np.linalg.norm(q[1-k]-q[k])
            for _ in range(round(length*1.08)):
                anchor=start+tangent*rng.uniform(.14,length-.14)
                for _ in range(rng.integers(2,8)):
                    xy=anchor+tangent*rng.normal(0,.078)-inside*rng.uniform(.009,.05)
                    x,y=xy
                    if y>88.1:continue # planting beds, not a lawn
                    z=sample(x,y)-.002
                    tufts+=1
                    for _ in range(rng.integers(3,7)):
                        a=rng.uniform(0,tau)
                        side=Vector((cos(a),sin(a),0))*rng.uniform(.0018,.0031)
                        tilt=Vector((-sin(a),cos(a),0))*rng.uniform(.006,.032)
                        h=rng.uniform(.018,.06)
                        root=Vector((x+rng.normal(0,.006),y+rng.normal(0,.006),z))
                        knee=root+Vector((0,0,h*.64))+tilt*.25
                        tip=root+Vector((0,0,h))+tilt
                        b=len(pts)
                        pts.extend((root-side,root+side,knee+side*.7,knee-side*.7,tip))
                        faces.extend([(b,b+1,b+2),(b,b+2,b+3),(b+3,b+2,b+4)])
                        c=(green if rng.random()<.88 else brown)*rng.uniform(.45,1.37)
                        colors.extend([c*.35,c*.39,c*.92,c,c*1.48])
            for _ in range(round(length*1.68)):
                xy=start+tangent*rng.uniform(.12,length-.12)+inside*(.022+min(.79,rng.exponential(.164)))
                if not 67.<xy[1]<89. or rng.random()<.23:continue
                a=rng.uniform(0,tau)
                h=rng.uniform(.036,.145)
                c=(brown if rng.random()<.8 else green)*rng.uniform(.52,1.35)
                along=h*np.array([cos(a),sin(a)])
                right=h*np.array([sin(a),-cos(a)])
                # Heart-shaped lobes, rolled shoulders and raised central ridge.
                profile=[(0,0,.02),(-.05,.16,.039),(.04,.275,.045),(.27,.34,.029),
                         (.55,.25,.016),(.87,.081,.025),(1,0,.075),
                         (.87,-.081,.019),(.55,-.25,.001),(.27,-.34,.012),
                         (.04,-.275,.023),(-.05,-.16,.024),(.414,0,.067)]
                b=len(pts)
                for u,v,rise in profile:
                    x,y=xy+along*u+right*v
                    pts.append((x,y,sample(x,y)+.0084+h*rise))
                    colors.append(c*rng.uniform(.83,1.14))
                for i in range(12):faces.append((b+i,b+(i+1)%12,b+12))
                leaves+=1
    obj=_mesh(col,frame,'Windblown verge',np.array(pts),np.array(faces,'i'),
              'Wells | Spent leaves and bark',{'Patina':np.array(colors)})
    obj.name=obj.data.name='BuchWalk | Windblown leaves and clipped grass'
    obj['ground_source']='Turf cut and median under Catalpa 1298,1299,1754,1755'
    return dict(leaf_litter=leaves,edge_tufts=tufts)


def _hedges(col,frame,sample,box,rng):
    """Bank of stippled green cores with folded, independently tilted shoots.
    Footprints are inset within planting beds 2886 and 2897 around the walks.
    """
    runs=[(7.50,88.71,7.50,99.94,.655,.84),
          (13.97,88.62,13.97,99.93,.679,.85),
          (14.33,88.57,31.05,88.57,.69,.72),
          (31.405,88.59,31.405,99.87,.677,.75)]
    pts=[];rgb=[];faces=[];leaves=0
    for x0,y0,x1,y1,width,height in runs:
        a=Vector((x0,y0,0));b=Vector((x1,y1,0))
        u=(b-a).normalized();v=Vector((-u.y,u.x,0.))
        count=round((b-a).length/.104)
        mid=a.lerp(b,.5)
        box('Hedge',mid.x,mid.y,sample(mid.x,mid.y)-.033,abs(x1-x0) or width,abs(y1-y0) or width,height)
        prev=[]
        for i in range(count+1):
            p=a.lerp(b,i/count)
            p.z=sample(p.x,p.y)
            shade=rng.uniform(.78,1.15)*(.9+.10*sin(i*.27))
            row=[]
            for j,(side,ht) in enumerate([(-.44,0),(-.5,.37),(-.49,.86),(-.39,.98),(0,1.),
                                          (.39,.98),(.49,.86),(.5,.37),(.44,0)]):
                pt=p+v*(side*width+rng.uniform(-.022,.022))
                pt.z+=ht*height+rng.uniform(-.013,.013)
                row.append(len(pts));pts.append(tuple(pt))
                c=np.array([.027,.051,.009])*shade*(.26+.8*ht)
                rgb.append(c)
                if i and j:
                    faces.extend([(prev[j-1],row[j-1],row[j]),(prev[j-1],row[j],prev[j])])
            if i==0 or i==count:
                cap=row if i==0 else row[::-1]
                faces.extend([(cap[0],cap[k],cap[k+1]) for k in range(1,len(row)-1)])
            if i:
                for j in range(1,len(row)):
                    le=Vector(pts[row[j-1]]);ri=Vector(pts[row[j]])
                    back=Vector(pts[prev[j-1]]);far=Vector(pts[prev[j]])
                    for _ in range(round((ri-le).length*19)):
                        t=rng.random()
                        pos=le.lerp(ri,t).lerp(back.lerp(far,t),rng.random())
                        normal=u.cross(ri-le).normalized()
                        pos+=normal*rng.uniform(-.007,.039)
                        h=rng.uniform(.045,.095);angle=rng.uniform(-1.38,1.38)
                        long=(u*sin(angle)+normal*.68+Vector((0,0,rng.uniform(.12,1.1)))).normalized()*h
                        wing=long.cross(v+u*.7).normalized()*h*.258
                        base=len(pts)
                        pts.extend(tuple(q) for q in [pos,pos+long*.48-wing,pos+long,pos+long*.48+wing,
                                                     pos+long*.53+Vector((0,0,h*.106))])
                        for k in range(4):faces.append((base+k,base+(k+1)%4,base+4))
                        col0=np.array([.045,.087,.011])*shade*rng.uniform(.56,1.8)*(.47+.75*(pos.z-p.z))
                        rgb.extend((col0*.46,col0*.75,col0*1.14,col0*.94,col0))
                        leaves+=1
            prev=row
    ob=_mesh(col,frame,'Hedges',np.asarray(pts),np.asarray(faces,'i'),'Wells | Summer foliage',{'Patina':np.asarray(rgb)})
    ob.name=ob.data.name='BuchWalk | Clipped evergreen hedges'
    ob['ground_source']='Planting beds 2886 and 2897'
    return dict(hedge_runs=len(runs),folded_leaves=leaves)


def _facade(put,box):
    """Exterior portals just in front of the existing massing and bay study.
    The survey's east door centre is 1.8 m behind the sealed blockout face.
    Preserve that shell and give the front elevation a shallow canopy return.
    """
    beam=Form();skin=Form();details=Form();door=Form();letters=Form()
    # Match the survey's four floor lines; retain every glazed sash.
    for level in [89.39,93.04,96.69]:
        for i in range(22):
            x=38.035-(i+.5)*1.583
            y=100.692+(38.035-x)*.0014
            skin.box((x,y,level-.017),(1.575,.061,1.617),'BW bronze' if i%4!=1 else 'BW cocoa')
            for d in [-.808,.807]:details.box((x,y-.034,level+d),(1.58,.044,.029),'BW dark')
            details.box((x+.786,y-.038,level-.017),(.029,.044,1.601),'BW dark')
    for i in range(11):
        x=38.035-(i+.5)*3.166
        y=100.636+(38.035-x)*.0014
        beam.box((x,y,88.914),(3.156,.16,.756),'BW plaster')
    for x0,x1 in [(7.68,13.79),(31.65,38.03)]:
        xc=(x0+x1)*.5
        beam.box((xc,99.595,88.923),(x1-x0,2.027,.715),'BW plaster')
        beam.box((xc,99.564,89.295),(x1-x0+.054,2.122,.048),'Coping')
        details.box((xc,98.588,88.583),(x1-x0,.058,.025),'BW dark')
        # The soffit and return columns are visible from street level.
        for x in [x0+.236,x1-.236]:
            beam.box((x,99.048,86.982),(.441,.537,3.195),'Cast')
            box('Portal column',x,99.048,85.414,.442,.54,3.155)
            beam.box((x,99.048,85.695),(.46,.565,.286),'Coping')
        for x in [xc-1.5,xc,xc+1.5]:
            details.stem((x,99.755,88.539),(x,99.755,88.569),.134,.134,'BW dark',20)
            details.stem((x,99.755,88.538),(x,99.755,88.541),.106,.106,'Cast',20)
    # The through-route remains closed at the original building collider.
    door.box((10.73,100.651,87.034),(6.06,.089,3.094),'BW dark')
    for x in [8.145,13.318]:
        beam.box((x,100.,87.018),(.251,1.31,3.09),'Cast')
    for z in [85.83,86.015,88.22]:
        details.box((10.73,100.579,z),(4.949,.054,.028),'BW bronze')
    x0=34.7
    door.box((x0,100.645,87.043),(6.067,.129,3.098),'BW dark')
    for x,w in [(32.296,.875),(37.104,.876)]:
        door.box((x,100.561,86.99),(w,.048,2.761),'BW glass')
        for z in [85.72,87.892]:door.box((x,100.5,z),(w,.103,.053),'BW teak')
    for j in range(4):
        x=x0+(j-1.5)*.982
        door.box((x,100.55,86.895),(.907,.06,2.613),'BW glass')
        for d in (-.439,.439):
            door.box((x+d,100.479,86.743),(.089,.104,2.307),'BW teak')
        for h,k in [(85.704,.228),(87.826,.141),(88.432,.137)]:
            door.box((x,100.477,h),(.902,.112,k),'BW teak')
        door.box((x,100.417,85.673),(.927,.02,.137),'Pewter')
        door.box((x,100.48,87.19),(.804,.077,.054),'BW teak')
        u=x+(.37 if j%2==0 else -.37)
        for z in [86.458,86.813]:
            details.stem((u,100.44,z),(u,100.348,z),.016,.016,'Pewter',10)
        details.stem((u,100.347,86.433),(u,100.347,86.838),.017,.017,'Pewter',12)
    box('Closed door line',x0,100.537,85.529,5.998,.19,3.006)
    box('Passage backstop',10.73,100.639,85.552,6.008,.095,3.006)
    # Convert raised Bfont outlines to local mesh data for both renderers.
    data=bpy.data.curves.new('Buchanan portal','FONT')
    data.body='BUCHANAN B';data.align_x='CENTER';data.align_y='CENTER'
    data.space_character=1.19;data.resolution_u=7;data.extrude=.028
    temp=bpy.data.objects.new(data.name,data)
    me=bpy.data.meshes.new_from_object(temp);me.calc_loop_triangles()
    verts=[Vector((x0+v.co.x*.51,98.563-v.co.z*.51,88.944+v.co.y*.51)) for v in me.vertices]
    tris=[]
    for p in me.loop_triangles:
        a,b,c=p.vertices
        if (verts[b]-verts[a]).cross(verts[c]-verts[a]).length>1e-8:tris.append((a,b,c))
    letters.add(verts,tris,'BW type')
    bpy.data.meshes.remove(me);bpy.data.objects.remove(temp);bpy.data.curves.remove(data)
    put(beam,'Cream band and square pilotis',.006)
    put(skin,'Umber spandrel panels',.003)
    put(details,'Soffit trim and pulls',.001)
    put(door,'Four timber leaves and west recess',.0023)
    put(letters,'BUCHANAN B')
    return dict(portal_columns=4,wood_doors=4,spandrel_panels=66,door_offset_m=-1.86)


def _fittings(col,frame,sample,put,box,rng):
    for name,c,r,m in [('bronze',(.067,.037,.024),.61,.22),('cocoa',(.052,.028,.021),.63,.19),
        ('teak',(.191,.079,.024),.51,.02),('glass',(.036,.075,.083),.17,.62),
        ('dark',(.011,.014,.015),.72,.18),('type',(.026,.022,.017),.42,.73),
        ('plaster',(.556,.527,.449),.81,.02)]:
        gm.basic('BW '+name,c,r,m,'BuchWalk | '+name)
    stats=_hedges(col,frame,sample,box,rng)
    stats.update(_facade(put,box))
    # Keep Access 081 precisely where registered. The second post is estimated.
    src=bpy.context.scene.objects['Access | 081 · Fixed']
    post=src.copy();col.objects.link(post);post.parent=frame
    post.name='BuchWalk | Passage post'
    post.location=(12.232,88.88,sample(12.232,88.88,True)+.007)
    post.rotation_euler.z-=.48869219
    for key in ('reference','access_ref','asset_state_2020'):
        if key in post:del post[key]
    post['source']='Second post visible from B03, estimated spacing'
    frames=Form();feet=Form()
    gm.materials['LW zinc']=bpy.data.materials['Learners | zinc'];gm.meters['LW zinc']=1.
    gm.materials['LW collar']=bpy.data.materials['Learners | collar'];gm.meters['LW collar']=1.
    from Learners_Walk import hoop
    for i in range(5):
        x=37.202;y=91.21+i*.911
        z=sample(x,y,True)+.006
        hoop(frames,x,y,z)
        box('Hoop',x,y,z,.867,.057,.833)
        for u in (x-.41,x+.41):
            h=sample(u,y,True)+.017
            feet.stem((u,y,h-.033),(u,y,h),.072,.072,'LW collar',20)
            feet.stem((u,y,min(h-.01,z)),(u,y,max(h+.023,z+.046)),.03,.029,'LW zinc',16)
            for j in range(3):
                a=tau*j/3
                p=(u+.049*cos(a),y+.049*sin(a))
                feet.stem((*p,h),(*p,h+.009),.009,.009,'LW zinc',6)
    o=put(frames,'Cycle parking tubes')
    for p in o.data.polygons:
        if len(p.vertices)==4:p.use_smooth=True
    put(feet,'Flanges and anchors')
    stats.update(post=1,hoops=5)
    return stats


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=group(scene,'51 | Learners’ Walk · Memorial Road and Buchanan B','BuchWalk')
    terrain=Grade(scene)
    transform=frame.matrix_world.copy()
    rng=np.random.default_rng(26814035)
    for key in ('Coping','Cast','Cedar','Bronze','Pewter','Damp','GreenPatina','Grit'):
        m=gm.materials[key]=bpy.data.materials['Garden | '+key]
        gm.meters[key]=float(m.get('metres_per_tile',2.4))
    def sample(x,y,paved=False):
        z,kind,_=terrain.hit(*(transform@Vector((x,y,0))).xy)
        if paved and kind!=17:raise ValueError(('off hardscape',kind,x,y,z))
        return z
    def put(f,label,edge=0.,solid=False):
        ob=gm.asset(col,'BuchWalk | '+label,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def box(label,x,y,z,w,d,h):
        ob=bpy.data.objects.new('BuchWalk | '+label,None)
        col.objects.link(ob);ob.parent=frame;ob.location=(x,y,z+h*.5)
        ob['collider']='box';ob['size_m']=[w,d,h]
        ob.empty_display_size=.045
        return ob
    edges,stats=_surface(col,frame,sample,rng)
    put(edges,'Segmented concrete mowing strips',.0024)
    stats.update(_verge(col,frame,sample,rng))
    stats.update(_fittings(col,frame,sample,put,box,rng))
    views=[('BuchRoute',26.84,53.65,26.69,79.32,22.5,-1.55),
           ('BuchTurn',26.71,85.27,35.74,89.34,20.5,-.37)]
    for name,x,y,tx,ty,lens,dz in views:
        eye=sample(x,y,True)+1.642
        camera(col,name,(x,y,eye),(tx,ty,eye+dz),lens).parent=frame
    bpy.context.view_layer.update()
    stats['cameras']=[row[0] for row in views]
    return stats


if __name__=='__main__':
    import io
    from Export_Street_Details import Stream
    from Export_Mall_North import paving
    scene=bpy.context.scene
    stats=build(scene)
    print(stats,flush=True)
    dg=bpy.context.evaluated_depsgraph_get()
    stream=Stream(io.BytesIO())
    col=next(c for c in scene.collection.children if c.get('godot_module')=='BuchWalk')
    for ob in col.objects:
        if ob.type!='MESH':continue
        mesh=ob.evaluated_get(dg).data
        assert not mesh.validate(),ob.name
        assert min(p.area for p in mesh.polygons)>1e-12,ob.name
        if 'field_units' in ob:
            assert sum(surf['triangles'] for _,surf in paving(stream,mesh))==10*stats['bricks']
        else:
            assert stream.regular(mesh),ob.name
    print('BuchWalk geometry and Godot streams OK')

