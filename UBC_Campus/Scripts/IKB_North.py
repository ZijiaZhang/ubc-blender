"""North run of Learners' Walk. UBC 692 controls the width. The row sequence
and material changes follow N1–N10. Small item stations are estimates in metres.
"""
import bpy, math, random, numpy as np
from mathutils import Vector,Matrix
from Maquette import Form
import Garden_Materials as gm
from Campus_Access import group,camera,Grade
from Mall_North import _mesh

def east(y):return 30.88-.01075*y
def west(y):return 24.47-.011*y-.16*min(1,max(0,(y-16.2)/5.8))

def bricks(col,frame,ground):
    # Longitudinal brick rows. The darker transverse bands use alternating
    # courses of sand-colour and iron-rich clay, as visible looking north.
    rng=np.random.default_rng(53789)
    boxes=[]
    for i in range(53):
        a=8.
        while a<51.74:
            b=min(51.75,a+(.125 if a==8. and i%2 else .25))
            boxes.append((i,a,b))
            a=b
    i,a,b=np.array(boxes).T
    n=len(i)
    y=np.stack([a,a,b,b],axis=1)
    x0=np.array([west(v) for v in y.ravel()]).reshape(-1,4)+.15
    x1=east(y)-.15
    x=x0+(x1-x0)*(i[:,None]+[0,1,1,0])/53
    pts=np.stack([x,y],axis=2)
    sign=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])
    shoulders=pts+sign*rng.uniform(.00165,.0021,(n,1,1))
    z=np.array([ground(x,y) for x,y in shoulders.reshape(-1,2)]).reshape(-1,4)
    xyz=np.empty((n,12,3),'f')
    xyz[:,:4,:2]=xyz[:,4:8,:2]=shoulders
    xyz[:,8:,:2]=shoulders+sign*.0019
    xyz[:,:4,2]=z-.015
    lift=rng.uniform(.005,.0068,(n,1))
    xyz[:,4:8,2]=z+lift-.00195
    xyz[:,8:,2]=z+lift
    pattern=[[8,9,10],[8,10,11]]
    for s in (0,4):
        for j in range(4):
            u=s+j;v=s+(j+1)%4
            pattern.extend(([u,v,v+4],[u,v+4,u+4]))
    faces=(np.arange(n,dtype='i')[:,None,None]*12+np.asarray(pattern,'i')).reshape(-1,3)
    square=np.array([[0,0],[1,0],[1,1],[0,1]])
    uv=(rng.integers(0,6,(n,1,2))+.032+np.vstack([square+.005,square,square+sign*.015])*.93)/6
    band=(a-8.)%8.<1.65
    value=np.clip(rng.normal(.726,.069,n),.53,.93)*np.where(band&(i%2==0),.685,1.)
    tint=np.stack([value*1.064,value*.944,value*.791],axis=1)
    colors=np.repeat(tint[:,None,:],12,axis=1)
    colors[:,:4]*=.245;colors[:,4:8]*=.66
    ob=_mesh(col,frame,'IKB north bond',xyz.reshape(-1,3),faces,'Library Garden | Weathered plaza units',
        {'Batch tone':colors.reshape(-1,3),'Arris':np.tile([0.]*4+[1.]*4+[0.]*4,n)},uv.reshape(-1,2))
    ob.name=ob.data.name='West walk | Umber and buff brick'
    ob['ground_source']='UBC 692, from v009 plaza edge toward north crossing'
    ob['north_field_units']=n;ob['north_border_units']=0
    ob['horizontal_area_m2']=float(((x[:,1]-x[:,0]+x[:,2]-x[:,3])*.5*(b-a)).sum())
    return n

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    col=group(scene,'50 | IKB · North reading tables','NorthWalk')
    rng=random.Random(6411)
    g=Grade(scene);M=frame.matrix_world.copy()
    def ground(x,y):
        return g(*(M@Vector((x,y,0))).xy)
    for key in ('Coping','Cast','Grit','Cedar','Pewter','Aluminium','GreenPatina','Damp','Bronze'):
        mat=gm.materials[key]=bpy.data.materials['Garden | '+key]
        gm.meters[key]=float(mat.get('metres_per_tile',2.4))
    gm.basic('NW slat',(.123,.098,.080),.76,0.,'North Walk | sun bleached larch')
    gm.basic('NW iron',(.05,.064,.072),.455,.48,'North Walk | slate iron')
    gm.basic('NW crack',(.023,.021,.019),.93,0.,'North Walk | recess')
    num=bricks(col,frame,ground)
    def put(form,label,edge=0.,solid=False):
        ob=gm.asset(col,'West walk | '+label,form,edge,np.mean(form.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def bounds(label,x,y,z,w,d,h):
        ob=bpy.data.objects.new('West walk | '+label,None)
        col.objects.link(ob);ob.parent=frame;ob.location=(x,y,z+h*.5)
        ob['collider']='box';ob['size_m']=[w,d,h];ob.empty_display_size=.07
    # Continuous concrete edging follows both grades. No curb across the diagonal spur.
    f=Form()
    for edge,side in [(west,1),(east,-1)]:
        for i in range(35):
            y0=8+i*1.25+.002;y1=y0+1.246
            if side==1 and y0<22 and y1>16.36:continue
            ends=[(edge(y)+d*side,y) for d,y in [(0,y0),(.148,y0),(.148,y1),(0,y1)]]
            if side<0:ends=ends[::-1]
            f.add([(x,y,ground(x,y)+v) for v in (-.081,.009) for x,y in ends],
                [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Cast')
    put(f,'Kerb sections',.002)
    benches=Form();slats=Form();fix=Form()
    for y in [5.35,24.85,32.65]:
        x=east(y)-.365;z=ground(x,y)+.008
        def box(f,u,v,h,a,b,c,m,r=None):f.box((x+u,y+v,z+h),(a,b,c),m,r)
        for s in (-1,1):
            box(benches,.02,s*1.147,.18,.623,.13,.534,'Coping')
            box(benches,.252,s*1.147,.702,.148,.13,.79,'Cast',Matrix.Rotation(.087,3,'Y'))
            box(benches,-.723,s*.857,.336,.333,.112,.797,'Coping')
            box(benches,-.723,s*.857,.70,.395,.12,.053,'Pewter')
        box(benches,.004,0,.237,.455,2.23,.32,'Cast')
        box(benches,-.72,0,.688,.326,1.88,.061,'NW iron')
        for idx in range(13):
            box(slats,.185+idx*.0048,0,.479+idx*.048,.053,2.163,.043,rng.choice(['Cedar','NW slat','Cedar']),Matrix.Rotation(.097,3,'Y'))
            for s in [-1,1]:
                a=x+.156+idx*.0048;v=y+s*.995;h=z+.479+idx*.048
                fix.stem((a-.002,v,h),(a+.007,v,h),.005,.005,'Pewter',7)
        for j in range(8):box(slats,-.28+.059*j,0,.422,.055,2.19,.05,'Cedar')
        for j in range(7):box(slats,-.915+j*.064,0,.748,.06,2.064,.064,rng.choice(['NW slat','Cedar']))
        bounds('Seat',x,y,z,.627,2.417,1.09)
        bounds('Table',x-.72,y,z,.438,2.064,.78)
    put(benches,'Precast reading desks',.006)
    put(slats,'Table and backrest boards',.002)
    put(fix,'Seat pins')
    stone=Form()
    benches=[(8.51,3.37),(12.82,3.36),(17.52,3.71),(28.84,4.19),(35.73,2.72),(39.81,1.8),(42.49,1.8),(45.22,1.8)]
    for y,l in benches:
        x=east(y)-.324;z=ground(x,y)
        stone.box((x,y,z+.206),(.603,l,.448),'Coping')
        stone.box((x,y,z+.032),(.615,l+.006,.069),'Damp')
        bounds('Stone seat',x,y,z,.603,l,.433)
    put(stone,'Segmented seating blocks',.009)
    # Chamfered stop blocks terminate on either side of the diagonal walk.
    ends=Form()
    for y,l in [(3.58,1.36),(14.73,1.31),(22.95,1.26),(29.67,1.27)]+[(35.56+1.79*i,1.78) for i in range(6)]:
        x=west(y)+.093
        pts=[]
        for v in [-l*.5,l*.5]:
            q=x-.011*v;z=ground(q,y+v)
            pts.extend([(q+a,y+v,z+b) for a,b in [(-.18,-.067),(.18,-.067),(.092,.32),(-.17,.32)]])
        ends.add(pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'Cast')
    put(ends,'Battered concrete verge stops',.007,True)
    # Metal bench at the grass edge. Looped arms and slotted backrest.
    seat=Form();x=west(26)+.024;y=26.;z=ground(x,y)
    for s in [-1,1]:
        for u in [-.217,.199]:
            seat.stem((x+u,y+s*.814,z-.058),(x+u,y+s*.814,z+.426),.017,.019,'NW iron',12)
        seat.stem((x-.246,y+s*.814,z+.351),(x-.337,y+s*.814,z+.841),.015,.019,'NW iron',12)
        last=None
        for i in range(17):
            a=i*math.pi/16
            p=(x+.215*math.cos(a),y+s*.814,z+.41+.214*math.sin(a))
            if last:seat.stem(last,p,.018,.018,'NW iron',12)
            last=p
    for j in range(6):
        seat.box((x-.184+j*.074,y,z+.429),(.067,1.858,.031),'GreenPatina')
    for j in range(3):
        seat.box((x-.27-.018*j,y,z+.625+.075*j),(.035,1.858,.066),'GreenPatina')
    put(seat,'Metal park bench',.002)
    bounds('Park bench',x-.05,y,z,.551,1.858,.82)
    drains=Form()
    for y in [3.18,22.47,35.86,46.74]:
        for x in [west(y)+.77,east(y)-1.04]:
            z=ground(x,y)+.014
            drains.box((x,y,z-.017),(.493,.515,.036),'Grit')
            if x<27:
                drains.stem((x,y,z),(x,y,z+.007),.199,.199,'Bronze',32)
                drains.stem((x,y,z+.006),(x,y,z+.009),.173,.173,'NW iron',32)
                for j in range(-5,6):
                    w=2*math.sqrt(.158**2-(j*.027)**2)
                    drains.box((x,y+.027*j,z+.009),(w,.012,.003),'Bronze')
            else:
                drains.box((x,y,z+.003),(.33,.348,.009),'NW crack')
                for j in range(-6,7):
                    drains.box((x+j*.025,y,z+.007),(.012,.337,.006),'NW iron')
    put(drains,'Cast gratings and manholes')
    # Existing disc-light fixture mapped to the shoulder. Copy its source, not the north plaza.
    template=scene.objects['N Mall | Pedestrian light W1']
    for y in (-4.76,15.79,34.27,48.98):
        x=west(y)-.008;z=ground(x,y)+.005
        lamp=template.copy();col.objects.link(lamp);lamp.parent=frame
        lamp.location=(x,y,z);lamp.name='West walk | Pedestrian light'
        lamp['collider']='cylinder';lamp['radius_m']=.113;lamp['height_m']=4.13
        lamp['method']='North walk west verge, approximate photo station'
    racks=Form()
    for i in range(5):
        x=30.11+.849*i;y=-2.42
        z=ground(x,y)+.009
        path=[(x,y-.396,z)]
        for j in range(17):
            a=math.pi*j/16
            path.append((x,y-.396*math.cos(a),z+.442+.396*math.sin(a)))
        path.append((x,y+.396,z))
        for p,q in zip(path,path[1:]):racks.stem(p,q,.025,.025,'LW zinc',12)
        racks.stem((x,y-.396,z+.356),(x,y+.396,z+.356),.018,.018,'LW zinc',12)
        for q in (path[0],path[-1]):
            racks.stem((x,q[1],z-.026),(x,q[1],z+.012),.075,.075,'LW collar',20)
            for j in range(3):
                a=math.tau*j/3
                u=x+.055*math.cos(a);v=q[1]+.055*math.sin(a)
                racks.stem((u,v,z+.01),(u,v,z+.022),.008,.008,'LW zinc',6)
        bounds('Hoop',x,y,z,.058,.836,.864)
    put(racks,'North parking court')
    views=[('ReadNorth',27.6,.16,27.12,17.3,21.6,-.99),('ReadReturn',27.59,30.88,30.38,1.,21.,.14),
           ('ReadDesk',27.31,21.79,29.69,25.39,29.,-1.035),('BuckBack',26.01,-17.3,7.2,-17.7,24.,-.84)]
    for name,x,y,tx,ty,lens,dz in views:
        eye=ground(x,y)+1.641
        camera(col,name,(x,y,eye),(tx,ty,eye+dz),lens).parent=frame
    import IKB_Stations
    from pathlib import Path
    stations=IKB_Stations.add(col,frame,ground,Path(__file__).resolve().parents[1]/'Documentation')
    bpy.context.view_layer.update()
    return dict(stations=stations,brick_count=num,desks=3,solid_seats=len(benches),park_bench=1,gratings=8,
        western_lights=4,hoops=5,cameras=[r[0] for r in views])
