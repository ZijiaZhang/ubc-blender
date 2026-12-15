"""Michael Smith Laboratories, VBL10221, 2185 East Mall.

Calibrated in the local Garden frame. Source notes and uncertainty live in
Documentation/Research/ScienceStudies_Smith.md. Archive the MSL envelope
and the original BLD_MSL_* in the parent assembly. Keep the Bookstore.
"""
from math import atan2, cos, hypot, pi, sin
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Ocean import Face
import Garden_Materials as gm


UID = 'VBL10221'
MODULE = 'SmithMall'
VIEWS = ('SmithFront','SmithSouth')
SCANS = {
    **ESB_SCANS,
    'MSL | Buff brick': ('Architecture/stone_brick_wall_001_base.jpg',[1.957,1.812,1.619]),
    'MSL | Shuttered': ('Architecture/concrete_wall_007_base.jpg',[1.39,1.345,1.234]),
    'MSL | Splash': ('Architecture/concrete_wall_007_base.jpg',[.727,.714,.674]),
    'MSL | Cornice': ('Architecture/concrete_wall_007_base.jpg',[1.772,1.735,1.633]),
}
RING = (
    (51.372,-365.777),(48.737,-365.821),(48.741,-381.493),(51.209,-381.502),
    (51.201,-406.972),(52.796,-406.973),(52.793,-409.522),(51.211,-409.517),
    (51.197,-420.447),(88.356,-420.377),(88.353,-419.692),(91.872,-419.708),
    (91.880,-411.408),(93.578,-411.413),(93.577,-417.270),(100.688,-417.256),
    (100.694,-420.129),(103.835,-420.139),(103.782,-356.119),(101.350,-356.102),
    (101.357,-356.714),(95.715,-356.710),(95.720,-365.803))


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    survey = next(o for o in scene.objects if o.name.startswith('BLD_MSL_'))
    assert survey['uid']==UID and scene.unit_settings.scale_length==1.
    local = world.inverted()@survey.matrix_world
    crown = [local@v.co for v in survey.data.vertices if (local@v.co).z > 110.]
    assert len(crown)==len(RING)
    ring = [min(crown,key=lambda p:hypot(p.x-x,p.y-y)) for x,y in RING]
    error = max(hypot(p.x-x,p.y-y) for p,(x,y) in zip(ring,RING))
    assert error < .002 and abs(ring[0].z-113.8656)<.002, error
    xy = [tuple(p.xy) for p in ring]
    col = group(scene,'111 | East Mall · Michael Smith Laboratories',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBCV VBL10221, Michael Smith Laboratories, Henriquez, UBCPT, 2024 Street View, NRCan DSM'
    rng = random.Random(10221)
    stats = dict(uid=UID,views=VIEWS,gis_error_m=round(error,5),panes=0,doors={},pavers=0)

    def hit(x,y):
        return tin.hit(*(world@Vector((x,y,0))).xy)

    def ground(x,y):
        return hit(x,y)[0]

    def asset(name,f,edge=0.,solid=False):
        o=gm.asset(col,'MSL | '+name,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:
            o.modifiers[0].segments=2
        if solid:
            o['collider']='mesh'
        return o

    def collider(name,p,d,angle=0.):
        o=bpy.data.objects.new('MSL | '+name,None)
        col.objects.link(o)
        o.parent=frame
        o.location=p
        o.rotation_euler.z=angle
        o.empty_display_size=.033
        o['collider']='box'
        o['size_m']=list(d)

    def use(label,step=1.):
        key='msl_'+label
        gm.materials[key]=bpy.data.materials[label]
        gm.meters[key]=step
        return key

    def scan(name):
        label='MSL | '+name
        base,step=('IBLC | Ashlar',2.45) if name=='Buff brick' else ('Garden | Coping',3.154)
        m=bpy.data.materials[base].copy()
        m.name=label
        if name=='Buff brick':
            bs=m.node_tree.nodes.get('Principled BSDF')
            slot=bs.inputs['Base Color']
            source=slot.links[0].from_socket
            tint=m.node_tree.nodes.new('ShaderNodeMixRGB')
            tint.blend_type='MULTIPLY'
            tint.inputs[0].default_value=1.
            tint.inputs[2].default_value=(*(v/2.10 for v in SCANS[label][1]),1.)
            m.node_tree.links.new(source,tint.inputs[1])
            m.node_tree.links.new(tint.outputs[0],slot)
        else:
            tint=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                      and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            tint.inputs[2].default_value=(*SCANS[label][1],1.)
        return use(label,step)

    def paint(name,colour,rough=.42,metal=.22):
        key='msl_'+name
        gm.basic(key,colour,rough,metal,'MSL | '+name)
        return key

    buff,cast,splash,white=[scan(k) for k in ('Buff brick','Shuttered','Splash','Cornice')]
    walk=use('Earth | Broom finish',3.33)
    glulam,honey=[use('Earth | '+k,2.54) for k in ('Glulam','Honey')]
    zinc,alu,dark=[use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    porcelain=use('IBLC | Porcelain')
    opal=use('Barber | Opal')
    shadow=use('IBLC | Shadow')
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    sill=paint('Green ceramic frit',(.068,.174,.148),.198,.337)
    teal=paint('Tinted bronze',(.022,.054,.056),.302,.558)
    blue=paint('Campus enamel',(.009,.034,.119),.282,.285)
    red=paint('Oxide',(.534,.021,.008),.336)
    gold=paint('Ochre',(.808,.427,.062),.399)
    rail=paint('Aluminium caps',(.472,.504,.498),.316,.654)
    etched=paint('Etched lettering',(.385,.645,.534),.321,.195)
    sky=paint('Skylight',(.059,.143,.193),.153,.417)
    backing=paint('Aluminium rainscreen',(.321,.369,.371),.392,.46)

    # The survey follows the outer roof edge above a recessed pedestrian
    # arcade. The two main ground walls intersect on the mapped door axis.
    shell,roof,flashing,mechanical=Form(),Form(),Form(),Form()
    def mass(f,pts,lo,hi,k):
        n=len(pts)
        assert sum(x*q-y*p for (x,y),(p,q) in zip(pts,pts[1:]+pts[:1]))>0
        f.add([(x,y,z) for z in (lo,hi) for x,y in pts],
              [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],k)
        f.add([(x,y,hi) for x,y in pts],[tuple(range(n))],splash)
        f.add([(x,y,lo) for x,y in pts],[tuple(reversed(range(n)))],cast)

    # Roof elevations follow distinct NRCan raster plateaus. The office
    # edge includes an estimated 0.28 m parapet above the sampled median.
    lab_z,wing_z,top=104.499,104.877,ring[0].z
    mass(shell,xy[:14]+[(93.528,-365.802),xy[22]],86.82,lab_z,buff)
    mass(shell,[(95.732,-365.802),(101.984,-365.814),(101.985,-356.802),
                (95.736,-356.782)],86.82,95.182,cast)
    mass(shell,[xy[14],(102.773,-417.256),(102.727,-356.815),xy[21],xy[22],
                (93.539,-365.802)],95.184,104.713,buff)
    mass(roof,xy[13:]+[(93.544,-365.801)],104.647,wing_z,cast)

    for a,b in zip(xy,xy[1:]+xy[:1]):
        wall=Face(a,b)
        h=lab_z if a in xy[:13] or a==xy[22] else wing_z
        w=wall.length
        wall.box(flashing,w/2,0.,h-.122,w+.026,.193,.254,white)
        wall.box(flashing,w/2,.019,h+.018,w+.027,.226,.046,rail)
    # The rooftop mechanical penthouse follows the 109 m high shelf.
    # Model the ducts, slot skylight and two stack groups visible from above.
    roof.box((79.741,-392.137,106.781),(20.477,25.123,4.473),backing)
    roof.box((79.746,-392.137,109.031),(20.731,25.375,.133),zinc)
    roof.box((63.873,-392.02,105.093),(10.943,32.701,.991),zinc)
    for x in (69.47,90.03):
        for i in range(34):
            mechanical.box((x,-404.532+i*.745,106.859),(.062,.037,4.199),zinc)
    for y in (-404.75,-379.521):
        for i in range(26):
            mechanical.box((69.74+i*.792,y,106.76),(.057,.067,4.277),zinc)
    def duct(a,b,r):
        a,b=Vector(a),Vector(b)
        l=(b-a).length
        v=(b-a).normalized()
        mechanical.stem(a,b,r,r,rail,16)
        for c in np.linspace(.058,l-.058,2+int(l/2.527)):
            mechanical.stem(a+v*(c-.029),a+v*(c+.029),r+.042,r+.042,zinc,16)
    duct((61.62,-406.42,106.191),(61.62,-376.778,106.191),.598)
    for y in (-406.42,-376.778):
        duct((61.622,y,106.191),(88.36,y,106.191),.6)
        duct((88.361,y,106.191),(88.361,y,108.719),.6)
    for y in (-402.718,-380.968):
        roof.box((83.814,y,109.477),(5.308,3.12,.872),zinc)
        for i in range(4):
            x=81.876+i*1.262
            z=top-(i%2)*.18-.002
            mechanical.stem((x,y,109.751),(x,y,z-.526),.536,.436,porcelain,16)
            mechanical.stem((x,y,z-.526),(x,y,z),.445,.332,porcelain,16)
            mechanical.stem((x,y,z),(x,y,z+.002),.284,.284,shadow,16)
    roof.box((77.05,-392.417,109.359),(4.667,4.782,.557),teal)
    roof.box((77.05,-392.417,109.647),(4.569,4.679,.041),sky)
    roof.box((91.898,-392.516,105.048),(2.787,42.438,1.187),teal)
    for i in range(29):
        roof.box((91.898,-412.78+i*1.451,105.677),(2.611,1.409,.087),sky)
    asset('Recessed ground walls and upper offices',shell,solid=True)
    asset('Cantilevered eaves, penthouse and roof lights',roof)
    asset('Tapered white stacks and galvanized roof ducts',mechanical)
    asset('Parapet caps and drips',flashing)

    # East Mall office wall. Each double-height register has four upper
    # lights over a vented strip, with an independent concrete frame.
    lights,frames,fins,beams,stain=Form(),Form(),Form(),Form(),Form()
    def pane(wall,u,d,z,w,h,tone):
        wall.box(lights,u,d,z,w,.068,h,panes[tone%5])
        stats['panes']+=1

    x0,y0,y1=102.842,-413.456,-356.927
    dy=(y1-y0)/12
    facade=Face((x0,y0),(x0,y1))
    for j in range(13):
        y=y0+j*dy
        fins.box((103.324,y,100.113),(.972,.231,10.126),white)
        stain.box((103.793,y,100.22),(.042,.076,9.548),cast)
        stain.box((103.366,y,105.204),(.963,.225,.047),rail)
        if j!=12:
            beams.box((103.329,y+dy*.5,99.908),(.912,dy,.266),cast)
            beams.box((103.237,y+dy*.5,95.195),(1.193,dy,.276),cast)
        for z in (97.657,102.291):
            if j!=12:
                fins.box((103.319,y+.5*dy,z),(.844,dy,.122),rail)
                fins.box((103.744,y+.5*dy,z-.031),(.062,dy,.156),zinc)
    for i in range(-2,48):
        u=(i+.5)*dy/4
        w=dy/4
        for k in (0,1):
            z=95.34+k*4.644
            tone=(i//4+k*3+1)%5
            pane(facade,u,0.,z+1.417,w-.029,1.593,tone)
            pane(facade,u,0.,z+3.423,w-.029,2.278,tone)
            facade.box(frames,u,0.,z+.313,w-.022,.072,.617,sill)
            facade.box(frames,u-w/2,.042,z+2.277,.048,.113,4.584,rail)
            facade.box(frames,u,.042,z+.64,w,.129,.072,alu)
            facade.box(frames,u,.049,z+2.243,w,.136,.071,rail)
            facade.box(frames,u,.071,z+4.541,w,.184,.099,teal)
            if i%4==1:
                facade.box(frames,u,.089,z+1.371,w-.052,.105,.063,alu)
                facade.box(frames,u,.095,z+1.936,w-.047,.116,.061,alu)
                for d in (-.449,.449):
                    facade.box(frames,u+d*w,.099,z+1.662,.057,.135,.579,alu)
                if (i+3*k)%7<2:
                    # Small awnings propped open on the lower row.
                    frames.box(facade.pt(u,.164,z+1.651),(.047,w-.159,.531),teal,
                               Matrix.Rotation(-.294,3,'Y'))
                    facade.box(frames,u,.248,z+1.394,w-.113,.067,.065,rail)
    # An original colour study of the 36 m inscription in the glass.
    # Two broad sinuous films and fine coloured strokes sit behind caps.
    films=Form()
    ribbons=[paint('Film '+str(i),c,.192,.402) for i,c in enumerate([
        (.027,.074,.222),(.057,.215,.153),(.373,.236,.057),(.054,.156,.206)])]
    for k in range(2):
        def trace(t,side):
            u=-dy/2+36*t
            phase=t*pi*4.15+2.431+k*pi
            z=99.873+3.968*sin(phase)
            width=.125+.438*abs(cos(phase))
            return facade.pt(u,.039+.008*k,z+width*side)
        for j in range(240):
            a,b=j/240,(j+1)/240
            films.add([trace(a,-1),trace(b,-1),trace(b,1),trace(a,1)],[(0,1,2,3)],
                      ribbons[(j//51+2*k)%4])
    for j in range(12):
        u=-dy/2+1.5+3*j
        z=99.914+3.799*sin((j+.5)*pi*4.15/12+2.431)
        lo,hi=sorted([z,199.828-z])
        if hi-lo>.88:
            for i in range(2):
                facade.box(films,u+.115*i,.051,(lo+hi)/2,.068,.013,hi-lo,ribbons[(j+i)%4])
    asset('Two storey coloured ribbon glazing detail',films)

    # A narrow rail return and two small openings break the buff brick
    # end wall over the recessed entrance. Carry the front frame out to
    # the freestanding concrete pier observed at Biological Sciences Road.
    guards,soffit=Form(),Form()
    south=Face(xy[14],xy[15])
    for k in range(2):
        z=95.212+k*4.674
        pane(south,.952,.067,z+2.421,1.624,1.571,k+1)
        for u in (.105,.744,1.793):
            south.box(frames,u,.119,z+2.413,.062,.113,1.633,rail)
        for h in (1.597,3.235):
            south.box(fins,.945,.133,z+h,1.887,.301,.089,cast)
        fins.box((100.367,-418.415,z),(4.862,2.403,.163),cast)
        for a,b,n in [((98.077,-419.533),(102.698,-419.533),32),
                      ((102.698,-419.533),(102.697,-417.232),16)]:
            railface=Face(a,b)
            for i in range(n+1):
                u=i*railface.length/n
                railface.post(guards,u,0.,z+.061,z+1.116,.022 if i%8==0 else .013,rail,6)
            for h in (.175,1.092):
                railface.box(guards,railface.length/2,0.,z+h,railface.length,.056,.058,rail)
    beams.box((102.036,-419.723,97.073),(1.334,.424,16.268),cast)
    beams.box((102.035,-418.581,95.156),(1.376,3.115,.381),cast)
    collider('Corner post',(102.036,-419.723,97.073),(1.334,.444,16.268))
    # Six principal supports and one set back behind the main threshold.
    # Keep y=-409.13 open for the mapped pedestrian approach, route 6068.
    for i in range(6):
        y=y0+1.282+dy*(1+i*2)
        x=101.443
        z=ground(x,y)-.105
        beams.box((x,y,(z+95.041)/2),(.875,.639,95.041-z),cast)
        stain.box((x,y,z+.233),(.894,.657,.473),splash)
        for h in (1.24,2.52,3.8,5.08):
            stain.box((x,y,z+h),(.883,.647,.017),walk)
        collider('Arcade support',(x,y,(z+95.)/2),(.883,.651,95.-z))
    for j in range(14):
        y=-416.719+j*4.51
        beams.box((98.252,y,94.952),(9.52,.246,.579),cast)
        if j<13:
            for i in range(18):
                soffit.box((98.251,y+.125+(i+.5)*.237,95.121),(9.33,.232,.132),
                           honey if rng.random()<.243 else glulam)
            for x in (95.332,100.274):
                soffit.stem((x,y+2.252,95.015),(x,y+2.252,95.117),.137,.137,zinc,12)
                soffit.stem((x,y+2.252,95.003),(x,y+2.252,95.017),.109,.109,opal,12)
    # Continuous projecting sign rail on light rectangular outriggers.
    mast=Form()
    left=y0+dy
    right=y1-.056
    w=right-left
    for i in range(44):
        u=left+(i+.5)*w/44
        mast.box((102.845,u,94.314),(.071,w/44-.03,1.381),panes[(i//5)%5])
        mast.box((102.903,u-.5*w/44,94.315),(.088,.049,1.455),rail)
        mast.box((102.07,u,93.562),(3.384,w/44-.023,.093),sky)
        mast.box((102.074,u-.5*w/44,93.536),(3.4,.057,.176),rail)
    mast.box((103.746,(left+right)/2,93.529),(.223,w+.091,.324),rail)
    mast.box((103.783,(left+right)/2,93.657),(.196,w+.133,.07),zinc)
    for j in range(1,13):
        y=y0+j*dy
        mast.box((103.557,y,94.291),(.267,.211,1.698),rail)
        mast.box((102.889,y,93.493),(1.587,.211,.224),rail)
        mast.stem((103.732,y+.077,93.561),(102.781,y+.077,94.884),.019,.019,zinc,8)
    asset('Cantilever fascia and glazing bars',mast)
    asset('Glulam soffit with recessed lighting',soffit)
    asset('End platform guards',guards)
    asset('Pier bands and weathering',stain)
    asset('Arcade posts and beams',beams,.011)

    # South laboratory screens are held off the actual window line.
    # Their canopy rods rise to an aluminium louvre strip over the ground
    # windows. The southwest curtain continues on the service lane.
    sun,braces=Form(),Form()
    def labwall(a,b,count,cantilever=True):
        w=Face(a,b)
        d=w.length/count
        for i in range(count):
            u=i*d
            for k in range(2):
                level=95.26+k*4.609
                for j in range(3):
                    v=u+(j+.5)*d/3
                    pane(w,v,.069,level+2.303,d/3-.042,4.397,(j//2+i+k)%5)
                    w.box(frames,v-d/6,.143,level+2.319,.063,.114,4.535,rail)
                    w.box(frames,v,.154,level+.538,d/3,.106,.991,sill)
                    w.box(frames,v,.193,level+1.053,d/3,.203,.074,zinc)
                    w.box(frames,v,.173,level+2.532,d/3,.132,.078,alu)
                w.box(fins,u+d/2,.382,level,d,.913,.239,cast)
                w.box(fins,u+d/2,.754,level+2.54,d,.223,.119,rail)
                for j in range(3):
                    w.box(sun,u+d/2,.53,level+4.463-j*.183,d-.092,.556,.062,backing)
            for j in range(4):
                v=u+(j+.5)*d/4
                z=ground(*w.pt(v,.055,0.).xy)
                pane(w,v,.065,(z+93.64)/2+.28,d/4-.038,93.64-z-.578,(i+2)%5)
                w.box(frames,v-d/8,.123,(z+93.79)/2,.055,.142,93.83-z,rail)
                w.box(frames,v,.063,z+.187,d/4,.138,.756,splash)
                w.box(frames,v,.183,z+.551,d/4,.244,.106,cast)
                w.box(frames,v,.15,92.196,d/4,.129,.076,alu)
            w.box(frames,u+d/2,.069,94.315,d,.139,1.258,teal)
            for j in range(8):
                w.box(sun,u+d/2,.196,93.754+j*.154,d-.026,.219,.077,rail)
            if cantilever:
                for j in range(3):
                    v=u+(j+.5)*d/3
                    w.box(sun,v,.776,92.485,d/3-.031,1.535,.054,sky)
                    w.box(braces,v-d/6,.775,92.435,.072,1.543,.156,rail)
                w.box(braces,u+d/2,1.522,92.438,d,.115,.196,alu)
                for v in (u+.277,u+d-.277):
                    braces.stem(w.pt(v,1.484,92.534),w.pt(v,.153,94.741),.018,.018,zinc,8)
                    braces.stem(w.pt(v,1.478,92.478),w.pt(v,1.478,92.586),.055,.055,rail,10)
        for i in range(count+1):
            w.box(fins,i*d,.466,99.861,.216,.906,10.073,white)
            w.box(fins,i*d,.914,99.806,.093,.038,9.863,rail)
        w.box(fins,w.length/2,.436,104.561,w.length+.111,.987,.211,cast)

    labwall(xy[8],xy[9],8)
    labwall(xy[7],xy[8],2)
    labwall((51.203,-392.959),xy[4],3)
    labwall(xy[1],xy[2],3,False)
    # South link and tall stair glazing. The last corner has taller
    # vertical panes relative to the adjacent screened lab.
    def window_wall(a,b,n,levels):
        w=Face(a,b)
        d=w.length/n
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            for i in range(n):
                u=(i+.5)*d
                pane(w,u,.074,(lo+hi)/2,d-.041,hi-lo-.052,i//2+j)
                w.box(frames,u-d/2,.136,(lo+hi)/2,.062,.127,hi-lo,zinc)
            w.box(frames,w.length,.136,(lo+hi)/2,.062,.127,hi-lo,zinc)
        for h in levels:
            w.box(frames,w.length/2,.139,h,w.length+.116,.194,.092,rail)
    stair=(89.658,91.872,94.42,95.164,99.636,104.332)
    window_wall(xy[10],xy[11],3,stair)
    window_wall(xy[11],xy[12],5,stair)
    window_wall((99.156,-417.267),(102.751,-417.256),3,(95.33,99.814,104.424))
    window_wall((102.727,-356.805),(95.986,-356.775),5,(95.379,97.611,99.884,102.222,104.489))
    window_wall((101.991,-365.695),(101.976,-356.846),6,(89.172,91.974,94.737))
    window_wall((93.575,-407.791),(93.549,-396.968),7,(89.731,92.088,93.886,94.841))
    window_wall((93.545,-396.349),(93.54,-384.831),8,(89.628,92.106,93.817,94.844))
    window_wall((93.537,-384.183),(93.536,-370.679),9,(89.545,92.091,93.843,94.847))
    window_wall((93.542,-370.213),(93.54,-365.924),3,(89.48,92.139,93.838,94.829))
    window_wall((93.578,-410.989),(93.576,-407.823),3,(91.684,93.862,94.85))
    # The recessed west service door faces the service spine, with a
    # second leaf flanking the green glass wall in the SW panorama.
    window_wall((51.204,-388.997),(51.204,-391.591),2,(89.024,91.452,93.779))
    window_wall((51.206,-384.05),(51.206,-387.558),3,(89.024,91.448,93.779))
    window_wall((51.204,-387.708),(51.204,-388.867),1,(91.357,93.785))
    fins.box((50.024,-387.245,99.335),(2.374,11.516,10.657),buff)
    fins.box((50.024,-387.234,94.061),(2.521,11.556,.238),cast)
    beams2=Form()
    x,y=49.273,-392.471
    z=ground(x,y)
    beams2.box((x,y,(z+94.152)/2),(.599,.606,94.282-z),cast)
    collider('Service post',(x,y,(z+94.151)/2),(.612,.619,94.282-z))
    asset('Service landing pier',beams2,.009)
    asset('Office and laboratory glazing',lights)
    asset('Operable vents, spandrels and window caps',frames)
    asset('Projected screens and slabs',fins)
    asset('Louvres and canopy panes',sun)
    asset('Canopy rods and steel edge bars',braces)

    doors,hardware,plates=Form(),Form(),Form()
    def letters(text,x,y,z,span,ink=porcelain):
        font=bpy.data.curves.new('MSL temporary','FONT')
        font.body=text
        font.align_x=font.align_y='CENTER'
        font.resolution_u=3
        font.extrude=.018
        obj=bpy.data.objects.new(font.name,font)
        col.objects.link(obj)
        try:
            mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.curves.remove(font)
        factor=span/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        vertices=[(v.co.z*factor,v.co.x*factor,v.co.y*factor) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1e-10]
        mesh.clear_geometry()
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[ink])
        mesh.name='MSL | '+text
        obj=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(obj)
        obj.location=(x,y,z)
        obj.parent=frame

    def door(ref,x,y,angle,leaves,public=False):
        w=Face((x,y),(x-sin(angle),y+cos(angle)))
        z=ground(x,y)+.029
        width=leaves*1.051
        w.box(doors,0,.036,z+1.223,width+.164,.143,2.476,shadow)
        w.box(plates,0,.138,z,width+.238,.393,.042,zinc)
        for i in range(leaves):
            u=(i-(leaves-1)*.5)*1.051
            w.box(doors,u,.126,z+1.199,1.036,.052,2.345,panes[(i+1)%5])
            for d in (-.491,.491):
                w.box(hardware,u+d,.163,z+1.229,.072,.102,2.411,rail)
            for h,t in ((.128,.221),(.983,.087),(2.334,.116)):
                w.box(hardware,u,.162,z+h,1.005,.113,t,rail)
            handle=u+(.387 if i==0 else -.387)
            w.post(hardware,handle,.301,z+.789,z+1.312,.019,alu)
            for h in (.832,1.258):
                hardware.stem(w.pt(handle,.189,z+h),w.pt(handle,.301,z+h),.015,.015,alu)
            if public:
                w.box(plates,u,.164,z+1.463,.116,.012,.123,blue)
        w.box(hardware,0,.141,z+2.458,width+.204,.177,.152,rail)
        if public:
            for side in (-1,1):
                w.box(doors,1.276*side,.049,z+1.221,.389,.094,2.448,panes[1])
                w.box(hardware,1.499*side,.129,z+1.242,.091,.129,2.477,rail)
            w.box(hardware,1.525,.151,z+1.016,.159,.147,.268,teal)
            w.box(plates,1.525,.23,z+1.037,.109,.023,.164,opal)
        collider('Door '+ref,w.pt(0,.091,z+1.236),(.232,width+.202,2.498),angle)
        stats['doors'][ref]=[x,y,round(z,4)]

    door('676',93.5784,-409.1442,0.,2,True)
    door('230',51.2068,-388.3383,pi,1)
    door('west companion',51.204,-392.27,pi,1)
    letters('MICHAEL SMITH LABORATORIES',103.068,-401.137,94.31,12.276,etched)
    x,y=105.704,-400.019
    z=ground(x,y)
    plates.box((x,y,z+1.021),(.111,1.54,.931),blue)
    for v in (-.69,.69):
        plates.stem((x,y+v,z-.172),(x,y+v,z+1.482),.041,.041,zinc,8)
    letters('Michael Smith',x+.059,y,z+1.298,1.213)
    letters('Laboratories',x+.059,y,z+1.098,1.109)
    letters('2185 East Mall',x+.059,y,z+.771,.943)
    collider('Blue wayfinding sign',(x,y,z+.736),(.139,1.531,1.511))
    plates.box((93.771,-407.213,90.962),(.099,.729,.441),dark)
    letters('2185',93.827,-407.213,91.042,.476)
    letters('EAST MALL',93.827,-407.213,90.869,.539)
    asset('Main and service doors',doors)
    asset('Door extrusions and pulls',hardware,.003)
    asset('Sign plates, sills and actuators',plates)

    # Keep the active links into the shared BOOK deck, across Biological
    # Sciences Road and along East Mall at their original terrain heights.
    paving,drains=Form(),Form()
    for a,b,c,d,nx,ny in [(93.661,103.816,-417.326,-365.825,10,52),
                          (103.819,105.862,-417.326,-356.786,2,61),
                          (93.621,103.815,-420.089,-417.326,10,3),
                          (51.244,100.593,-421.73,-420.536,48,1),
                          (47.162,51.188,-392.959,-381.623,4,12),
                          (105.865,114.416,-406.254,-403.122,9,3)]:
        for i in range(nx):
            xa,xb=a+i*(b-a)/nx+.006,a+(i+1)*(b-a)/nx-.006
            for j in range(ny):
                ya,yb=c+j*(d-c)/ny+.006,c+(j+1)*(d-c)/ny-.006
                if hit((xa+xb)/2,(ya+yb)/2)[1] not in (0,12,16,17):
                    continue
                points=[(x,y,ground(x,y)+.018) for x,y in ((xa,ya),(xb,ya),(xb,yb),(xa,yb))]
                sides=[(k+4,(k+1)%4+4,(k+1)%4,k) for k in range(4)]
                paving.add(points+[(x,y,z-.061) for x,y,z in points],
                           [(0,1,2),(0,2,3)]+sides,rng.choice([walk]*6+[cast]))
                stats['pavers']+=1
    for y in (-413.089,-397.842,-376.192,-362.813):
        x=104.915
        z=ground(x,y)
        drains.box((x,y,z+.016),(.367,.683,.047),zinc)
        for i in range(11):
            drains.box((x,y-.269+i*.053,z+.042),(.298,.023,.011),shadow)
    asset('Jointed pedestrian apron',paving)
    asset('Walkway grates',drains)

    # Curved low concrete seat observed at the south end of the arcade.
    # Keep the opening to the west and the surveyed route clear to the east.
    street,bikes,guard=Form(),Form(),Form()
    x,y=106.697,-411.58
    z=ground(x,y)+.51
    for j in range(24):
        a=-.72*pi+1.44*pi*j/24
        b=-.72*pi+1.44*pi*(j+1)/24
        r=1.766
        px,py=x+r*cos((a+b)/2),y+r*sin((a+b)/2)
        t=(a+b)/2
        street.box((px,py,z-.407),(.626,.402,.777),cast,Matrix.Rotation(t,3,'Z'))
        street.box((px,py,z-.04),(.682,.399,.103),white,Matrix.Rotation(t,3,'Z'))
        if j%4==1:
            q=t+(b-a)*.5
            collider('Curved seat',(x+r*cos(q),y+r*sin(q),z-.285),(.682,1.375,.594),q)
    # The below-grade light well is capped at terrain level in this exterior.
    for a,b in [((92.102,-417.682),(93.451,-417.682)),
                ((93.451,-417.682),(93.451,-411.774))]:
        w=Face(a,b)
        z=ground(*a)
        w.box(guard,w.length/2,0.,z+.083,w.length,.372,.247,cast)
        w.box(guard,w.length/2,0.,z+1.164,w.length,.091,.066,rail)
        n=int(w.length/.121)
        for j in range(n+1):
            w.post(guard,w.length*j/n,0.,z+.142,z+1.167,.022 if j%8==0 else .014,alu,6)
        collider('Light well rail',w.pt(w.length/2,0.,z+.562),(.297,w.length,1.219),w.angle)
    for i in range(7):
        x,y=95.127,-389.228+i*.894
        z=ground(x,y)+.02
        pts=[(x-.336,y,z-.072)]+[(x-.336*cos(t*pi/12),y,z+.498+.336*sin(t*pi/12))
                                  for t in range(13)]+[(x+.336,y,z-.072)]
        for p,q in zip(pts,pts[1:]):
            bikes.stem(p,q,.026,.026,rail,8)
        for d in (-.336,.336):
            bikes.stem((x+d,y,z-.083),(x+d,y,z+.033),.077,.077,alu,10)
        collider('Bike stand',(x,y,z+.414),(.727,.068,.937))
    asset('Light well guard',guard)
    asset('Covered bike parking',bikes)
    asset('Arc seat and cap',street,.007)


    # Flowering hedges on municipal beds 11955 and 2382. Respect surveyed
    # lawn holes and the existing trees. The footpath and the sightline
    # from the zebra crossing stay open at the start of route 6068.
    foliage,fixtures=Form(),Form()
    leaf=[paint('Barberry '+str(i),c,.706,0.) for i,c in enumerate([
        (.039,.087,.021),(.067,.133,.031),(.144,.206,.046),
        (.211,.282,.071),(.417,.437,.103),(.597,.544,.208)])]
    count=0
    for line in [
        [(108.99,-401.023),(106.391,-399.387),(106.418,-370.112),(106.747,-369.138),(109.14,-369.13)],
        [(106.749,-420.617),(110.044,-419.72),(112.142,-418.83),(113.371,-417.685),(114.698,-415.138)],
        [(115.531,-407.41),(112.548,-407.469),(110.967,-408.345),(110.554,-410.965),(110.243,-412.966)]]:
        for a,b in zip(line,line[1:]):
            dx,dy2=b[0]-a[0],b[1]-a[1]
            n=max(1,int(hypot(dx,dy2)/.231))
            for i in range(n):
                t=(i+.5)/n
                x=a[0]+t*dx+rng.uniform(-.096,.096)
                y=a[1]+t*dy2+rng.uniform(-.096,.096)
                z=ground(x,y)
                h=rng.uniform(.434,.577)*(.93+.13*cos(.791*y))
                foliage.crown((x,y,z+h*.427),(.378,.381,h*.619),rng.choice(leaf[:3]),rng,1)
                for j in range(24):
                    th,rad=rng.random()*2*pi,rng.uniform(.092,.353)
                    p=Vector((x+rad*cos(th),y+rad*sin(th),z+h*(1.124-.441*rad)))
                    rot=Matrix.Rotation(th+rng.uniform(-.935,.935),3,'Z')
                    length=rng.uniform(.057,.128)
                    width=.268*length
                    pts=[p+rot@Vector(q) for q in ((-.029,0.,-.119),(.026,-width,.014),
                                                   (length,0.,.019),(.026,width,.019),(.025,0.,.041))]
                    foliage.add(pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
                                rng.choices(leaf,[1,2,6,4,4,2])[0])
                count+=1
    asset('Gold tipped hedges',foliage)
    stats['shrubs']=count
    for y in (-412.329,-398.248,-385.838,-373.69):
        x=105.044
        z=ground(x,y)
        fixtures.stem((x,y,z-.054),(x,y,z+.317),.144,.09,teal,16)
        fixtures.stem((x,y,z+.311),(x,y,z+3.31),.066,.046,teal,12)
        fixtures.stem((x,y,z+3.27),(x,y,z+3.428),.069,.179,teal,16)
        for i in range(10):
            a,b=-1.11+2.61*i/10,-1.11+2.61*(i+1)/10
            fixtures.stem((x,y,z+3.592+.208*sin(a)),(x,y,z+3.592+.208*sin(b)),
                          .209*cos(a),.209*cos(b),opal,12)
        collider('Globe light',(x,y,z+1.659),(.144,.144,3.418))
    x,y=106.948,-399.519
    z=ground(x,y)
    for a,b,u,v,k in [(-.06,.158,.169,.167,dark),(.151,.657,.129,.129,red),
                      (.641,.734,.177,.177,red),(.734,.834,.162,.094,gold),(.833,.899,.058,.058,gold)]:
        fixtures.stem((x,y,z+a),(x,y,z+b),u,v,k,16)
    for dy2 in (-1.,1.):
        fixtures.stem((x,y,z+.456),(x,y+dy2*.21,z+.456),.083,.089,red,12)
        fixtures.stem((x,y+dy2*.211,z+.456),(x,y+dy2*.253,z+.456),.099,.099,gold,12)
    collider('Hydrant',(x,y,z+.446),(.323,.497,.879))
    asset('Globe lamps and hydrant',fixtures)

    for name,x,y,target,lens in [
        ('SmithFront',126.182,-406.714,(102.924,-396.792,96.626),20.18),
        ('SmithSouth',88.146,-431.663,(82.467,-420.27,96.874),14.991)]:
        camera(col,name,(x,y,ground(x,y)+1.642),target,lens).parent=frame
    bpy.context.view_layer.update()
    return dict(**stats,roof_m=[lab_z,wing_z,109.031],stack_top_m=round(top,4),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))
