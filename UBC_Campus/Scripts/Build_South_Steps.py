"""Rebuild the south end of Library Garden on a copy of UBC v009, in metres.
PFS L201, L806, L807. World mapping and landings in South_Grade.py.
"""
from pathlib import Path
import bpy,sys,json,random,runpy,math
from mathutils import Vector
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from South_Grade import ROOT,STORE,START,WEST,EAST,PITCH,RISE,SEATS,LEVEL,apply
from Campus_Access import camera,group,Grade
from Street_Views import args
from Maquette import Form
import Garden_Materials as gm
import Export_Mall_South as export
import importlib
EXTRA=dict(BarberFine="Barber_Enrichment",Arrival="Barber_Arrival",BuckDetail="Buck_Enrichment",
           Learners="Learners_Walk", NorthWalk="IKB_North")
plugins={tag:importlib.import_module(script) for tag,script in EXTRA.items()}
for plugin in plugins.values():export.SCANS.update(getattr(plugin,'SCANS',{}))
from Check_Street import read_terrain
S=bpy.context.scene
opt=args()
F=S.objects['EPSG 32610 · Garden frame']
TARGET=ROOT/'Blender/UBC_Phase2_v010.blend'
OUT=ROOT/'Documentation/Previews/v010'
OUT.mkdir(parents=True,exist_ok=True)
NAME='45 | Library Garden · Stair C and south amphitheatre'
rng=random.Random(21016)
def cameras(col):
    shots=[('SouthSteps',(-62.6,-24.,92.),(-49,-44,86.6),29),
           ('UpperWalk',(-37.9,-37.9,86.22),(-53.,-45,87.45),22),
           ('SeatApproach',(-49.1,-35.15,86.15),(-48.1,-49.9,86.55),22),
           ('StairC',(-54.82,-43.3,86.12),(-53.7,-53.,86.55),20.5),
           ('StairHead',(-55.55,-63.57,91.02),(-52.05,-48.1,84.7),23),
           ('CedarJoint',(-53.27,-46.24,85.63),(-51.96,-48.78,85.17),35),
           ('MallLook',(-68.632785,-9.662508,91.07071),(-36.68,-33.74,93.98),14.10),
           ('SouthPlan',(-25.5,-9.5,133.),(-49.,-43.25,85.),53)]
    for name,p,q,lens in shots:
        c=camera(col,name,p,q,lens);c.parent=F
    bpy.context.view_layer.update()
    return [r[0] for r in shots]

def material_bank():
    for k in ['Cedar','Cast','Coping','GreenPatina','Grit','Earth','Pewter','Aluminium']:
        m=gm.materials[k]=bpy.data.materials['Garden | '+k]
        gm.meters[k]=float(m.get('metres_per_tile',2.75))
    gm.basic('Slip',(.088,.082,.077),.9,0.,'Stair C | worn mineral insert')
    gm.basic('JointC',(.052,.043,.035),.91,0.,'Stair C | recessed joints')
    gm.basic('Powder',(.086,.107,.111),.38,.54,'Stair C | graphite rail')
    for idx,c in enumerate([(.75,.76,.79),(.85,.87,.925),(.98,.957,.93),(1.045,.99,.88),(.79,.81,.88)]):
        name='C'+str(idx)
        mat=gm.materials['Cedar'].copy()
        mat.name='South steps | weathered yellow cedar '+str(idx)
        gm.materials[name]=mat;gm.meters[name]=2.2
        bs=mat.node_tree.nodes.get('Principled BSDF')
        socket=bs.inputs['Base Color']
        prev=socket.links[0].from_socket
        tint=mat.node_tree.nodes.new('ShaderNodeMixRGB')
        tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
        tint.inputs[2].default_value=(*(v*1.55 for v in c),1)
        mat.node_tree.links.new(prev,tint.inputs[1]);mat.node_tree.links.new(tint.outputs[0],socket)
        export.SCANS[mat.name]=('Architecture/fine_grained_wood_base.jpg',[a*b for a,b in zip(c,(.93,.878,.764))])
    export.SCANS['Garden | Grit']=('Architecture/gravel_concrete_02_base.jpg',[.67,.68,.72])

def put(col,f,title,edge=0.,solid=False,seg=2):
    o=gm.asset(col,'Stair C | '+title,f,edge,(-49,-48,84.5))
    o.parent=F
    if edge:o.modifiers[0].segments=seg
    if solid:o['collider']='mesh'
    return o

def volume(f,x0,x1,d0,d1,z0,z1,depth,mat):
    # d increases up the stair to garden south. Keep outward normals.
    v=[(x,-START-d,z-offset) for offset in [depth,0] for x,d,z in
       [(x0,d1,z1),(x1,d1,z1),(x1,d0,z0),(x0,d0,z0)]]
    f.add(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

def plaza_return(col):
    # Existing survey TIN exposes a vertical soil edge against the lower court.
    # Follow its top line with drained, segmented precast and sloping capstones.
    wall=Form();caps=Form();ties=Form()
    a=-39.69
    b=-48.165
    for i in range(8):
        yn=a+(b-a)*i/8-.004
        ys=yn+(b-a)/8+.008
        zn=84.844+(-yn-39.69)*.194;zs=84.844+(-ys-39.69)*.194
        def lift(f,left,right,bottom,t1,t2,mat):
            pts=[(x,y,z) for low in [True,False] for x,y,top in
                [(left,ys,t2),(right,ys,t2),(right,yn,t1),(left,yn,t1)]
                for z in [bottom(top) if low else top]]
            f.add(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
        lift(wall,-37.836,-37.536,lambda _:84.32,zn-.082,zs-.082,'Cast')
        lift(caps,-37.878,-37.477,lambda t:t-.087,zn,zs,'Coping')
        lift(caps,-37.841,-37.799,lambda t:t-.017,zn-.092,zs-.092,'JointC')
        for j in range(2):
            y=yn-.19-j*.68;z=zn+.194*(yn-y)-.235
            ties.stem((-37.841,y,z),(-37.816,y,z),.013,.013,'Grit',12)
    put(col,wall,'IRSHDC court return panels',.003,True)
    put(col,caps,'Sloping return coping',.002)
    put(col,ties,'Return form ties')
    return 8

def construct(col):
    steps=Form(); details=Form(); boards=Form(); support=Form(); rails=Form()
    sides=Form(); kerb=Form(); stud=Form()
    # Three risers to a seating tier. Outward edge of the upper flight is
    # contained by a low concrete cheek above the narrower GIS footprint.
    west=WEST+.182
    east=EAST-.18
    top=LEVEL+30*RISE
    def rail(x,d,z,e,h,r=.019):
        rails.stem((x,-START-d,z),(x,-START-e,h),r,r,'Powder',16)
    for j in range(10):
        d=PITCH*j
        foot=LEVEL+3*RISE*j
        for a,(start,end) in enumerate([(0.,.29),(.29,.58),(.58,PITCH)]):
            finish=foot+(a+1)*RISE
            volume(steps,west,east,d+start,d+end,finish,finish,.79,'Coping')
            volume(details,west+.052,east-.052,d+start+.032,d+start+.068,finish+.001,finish+.001,.0045,'Slip')
            volume(details,west+.011,east-.011,d+start-.001,d+start+.005,finish-.033,finish-.033,.009,'Grit')
        for x0,x1 in [(WEST,west),(east,EAST)]:
            z0=foot+.241
            z1=z0+.495
            # Timber side sits flush to the same concrete stair nosing.
            if x0==east and j<6:
                volume(kerb,x0,x1,d,d+PITCH,foot+.488,foot+.488,.98,'Coping')
            else:
                volume(kerb,x0,x1,d,d+PITCH,z0,z1,1.03,'Coping')
        a=d+.095
        x=WEST+.094
        h=foot+.165+.91
        rail(x,a,foot+.154,a,h,.022)
        rails.stem((x,-START-a,foot+.269),(x,-START-a,foot+.286),.057,.055,'Pewter',16)
        rail(x,a,h,a+PITCH,h+.495)
        if j==0:
            rail(x,a-.393,h,a,h)
            rail(x,a-.393,h-.192,a-.393,h)
    rail(x,a+PITCH,top+.12,a+PITCH,h+.495,.022)
    rail(x,a+PITCH,h+.495,a+PITCH+.33,h+.495)
    rail(x,a+PITCH+.33,h+.304,a+PITCH+.33,h+.495)
    # Header provides a gentle transition from the last landing to the path.
    volume(steps,west,east,14.58,16.43,top,89.394,.78,'Coping')
    for side in [WEST,east]:
        volume(kerb,side,side+.18,14.58,15.42,top+.241,top+.035,.70,'Coping')
    put(col,steps,'Thirty cast treads and header',.0045,True)
    put(col,details,'Recessed anti-slip nosings',.001,False,1)
    put(col,kerb,'Retaining cheeks',.006,True)
    put(col,rails,'West steel handrail',.001,True,1)
    # The seats are separate solids from the circulation stair. Battens are
    # 38 x 75 on an 81 mm pitch. Retain the joint recess behind each vent.
    n=0
    for j,edge in enumerate(SEATS):
        d=PITCH*j
        h=LEVEL+3*RISE*(j+1)
        right=edge-.12
        volume(support,EAST+.001,right,d+.021,d+PITCH+.021,h-.018,h+.011,1.42,'JointC')
        volume(sides,right,edge+.105,d,d+PITCH,h+.017,h+.046,1.62,'Cast')
        if j:
            volume(sides,edge+.10,SEATS[j-1]+.105,d,d+.167,h-.444,h-.444,1.52,'Cast')
        if j==5:
            volume(sides,EAST,edge+.105,d+PITCH,d+PITCH+.176,h+.055,h+.055,1.52,'Cast')
        panels=round((right-EAST)/2.)
        for k in range(panels):
            length=(right-EAST)/panels
            xm=EAST+length*(k+.5)
            x0=xm-length/2+.004;x1=xm+length/2-.004
            for b in range(18):
                u=b*.081+.002
                v=u+.075
                weather='C'+str(rng.choice([0,1,1,2,2,2,2,3,3,4]))
                volume(boards,x0,x1,d+u,d+v,h+u*.02,h+v*.02,.038,weather)
                n+=1
            for b in range(6):
                z=h-.042-b*.080
                volume(boards,x0,x1,d+.002,d+.041,z,z,.074 if b<5 else .05,'C'+str(rng.randint(0,4)))
                n+=1
            for off in [-.72,.72]:
                if abs(off)>length*.46:continue
                for b in [0,6,12,17]:
                    u=b*.081+.038
                    z=h+u*.02
                    a=(xm+off,-START-d-u,z-.002)
                    stud.stem(a,(a[0],a[1],z+.0009),.005,.005,'Pewter',7)
            if k:
                volume(stud,x0-.01,x0+.003,d+.006,d+.087,h+.006,h+.007,.017,'Pewter')
    put(col,support,'Cedar substructure',0,True)
    put(col,sides,'Planted bank end walls',.004,True)
    timber=put(col,boards,'Cedar seats and fascia',.0026,False,1)
    timber['battens']=n
    # Stagger the scan origin between boards while preserving grain direction.
    uv=timber.data.uv_layers.active.data
    for k in range(n):
        offset=Vector((rng.random(),rng.random()))
        for i in range(k*24,(k+1)*24):uv[i].uv+=offset
    put(col,stud,'Stainless fittings')
    return dict(treads=30,flights=10,tiers=6,boards=n,wood_pitch=PITCH,walking_width_m=east-west,
                lower_m=LEVEL,upper_m=top,end_x=SEATS)

def run():
    assert S.unit_settings.scale_length==1 and (S['Easting'],S['Northing'])==(481536,5457152)
    if S['ground_version']=='v009':
        if opt.save:assert not TARGET.exists()
        col=group(S,NAME,'Steps')
        material_bank()
        stats=dict(height_changes=apply(S),cameras=cameras(col))
        stats.update(construct(col))
        stats['court_return_panels']=plaza_return(col)
        import Stair_Planting
        stats.update(Stair_Planting.add(col,F))
        for key,plugin in plugins.items():
            stats[key]=plugin.build(S)
            print(key,{k:v for k,v in stats[key].items() if k!='stations'},flush=True)
        bpy.context.view_layer.update()
        S['ground_version']='v010'
        S['Read me']='Documentation/South_Steps.md'
        S.camera=S.objects['BarberFacade']
        S.render.filepath='//../Documentation/Previews/v010/'
        print('Stair C',stats['treads'],stats['tiers'],flush=True)
        if opt.save:
            bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,relative_remap=True)
            (OUT/'Build.json').write_text(json.dumps(stats,indent=2))
    else:
        assert S['ground_version']=='v010' and Path(bpy.data.filepath)==TARGET
        col=S.collection.children[NAME]
        data=json.loads((OUT/'Build.json').read_text())
        for k in range(5):
            name='South steps | weathered yellow cedar '+str(k)
            c=[(.75,.76,.79),(.85,.87,.925),(.98,.957,.93),(1.045,.99,.88),(.79,.81,.88)][k]
            export.SCANS[name]=('Architecture/fine_grained_wood_base.jpg',[a*b for a,b in zip(c,(.93,.878,.764))])
        export.SCANS['Garden | Grit']=('Architecture/gravel_concrete_02_base.jpg',[.67,.68,.72])
        assert len([o for o in S.objects if 'tree_id' in o])==14887
        assert len([o for o in S.objects if 'sector_id' in o])==266
        for ob in S.objects:
            key=ob.get('sector_id')
            if key in data['height_changes']:
                a,b,c=read_terrain(ob)
                with np.load(ROOT/'Build/Campus'/(key+'.npz')) as f:
                    assert np.array_equal(f['xyz'],a) and np.array_equal(f['tri'],b)
                assert ob.data.shape_keys.key_blocks[1].value==1.
        assert all(im.packed_file for im in bpy.data.images if im.users and im.source=='FILE')
        assert not bpy.data.libraries
        print('Reopen OK',flush=True)
    if opt.quick:
        export.DEST=STORE
        modules=['Steps',*plugins]
        for tag in modules:
            c=next(c for c in S.collection.children if c.get('godot_module')==tag)
            export.export_module(tag,c,bpy.context.evaluated_depsgraph_get())
        (STORE/'Modules.json').write_text(json.dumps(modules,indent=2))
    if opt.views:
        runpy.run_path(str(ROOT/'Scripts/Preview_Overcast.py'),run_name='__main__')
if __name__=='__main__':run()
