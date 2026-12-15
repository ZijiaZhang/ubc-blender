"""Old Barn Community Centre, 6308 Thunderbird Blvd. UBCV VBL10157.
Exterior in the Garden survey frame. The main door is in the lower lap-clad
east wing, with a second gable and post-and-beam porch at the cafe to the
south. Inferred profiles and bay sizes from RLA's paired front photos (15–16)
and UNA front/rear aerials. The 12.3 m GIS elevation includes the cupola.
 https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf
 https://www.myuna.ca/assets/media/2020/05/OldBarn02-hero-min.jpg
 https://www.myuna.ca/assets/media/2020/05/OldBarn03-hero-min-1917x1080.jpg
 https://ubcproperties.com/project/old-barn-community-centre/
"""
from math import sin,cos,pi,tau,hypot,atan2
import random
import bpy
import numpy as np
from mathutils import Vector,Matrix
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

WOOD={'Ironbark':(.301,.171,.124),'Weathered lap':(.479,.322,.237),'Cedar':(.427,.274,.203),
      'Sunning':(.568,.392,.297),'Glulam':(.394,.217,.131),'Red knot':(.277,.138,.084),
      'Damp shake':(.204,.151,.125),'Silvered':(.308,.235,.191),'Shake':(.258,.186,.143)}
STONE={'Salt':(1.046,1.042,1.039),'Mica':(.725,.776,.889),'Char':(.418,.473,.585),
       'Burnt':(.807,.429,.246),'Cinnamon':(.64,.355,.195),'Pewter':(.835,.761,.675)}
SCANS={'Old Barn | '+k:('Architecture/'+file+'_base.jpg',list(v))
       for group_,file in ((WOOD,'fine_grained_wood'),(STONE,'concrete_wall_007')) for k,v in group_.items()}
SCANS['Earth | Broom finish']=('Architecture/concrete_wall_007_base.jpg',[1.18,1.153,1.10])


def build(scene):
    col=group(scene,'75 | Main Mall · Old Barn Community Centre','OldBarnMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    def shell(code,uid):
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert ob['uid']==uid
        m=world.inverted()@ob.matrix_world
        return [m@v.co for v in ob.data.vertices]
    O=shell('OBCC','VBL10157')
    assert abs(O[1].y+1017.238)<.012 and abs(O[1].z-103.744)<.012
    col['source']='UBC VBL10157. Entrances 648 / 234 / 554. Hardscape 458. UBC RLA 2006, UNA aerials, archived surveys D12, D15.'
    r=random.Random(10157)
    def g(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(f,title,edge=0):
        o=gm.asset(col,'Old Barn | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,rot=0,axis='Z'):
        o=bpy.data.objects.new('Old Barn | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler=Matrix.Rotation(rot,3,axis).to_euler()
    def use(name,tile=1):
        key='ob_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        path='Old Barn | '+name
        mat=bpy.data.materials.get(path)
        if mat is None:
            mat=bpy.data.materials[source].copy()
            mat.name=path
            mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mx.inputs[2].default_value=(*SCANS[path][1],1)
        return use(path,tile)
    def finish(name,colour,rough,metal):
        key='ob_'+name
        mat,bs=gm.basic(key,colour,rough,metal,'Old Barn | '+name)
        if rough<.3:bs.inputs['Coat Weight'].default_value=.39
        return key


    bark,lap,cedar,sun,glulam,knot,damp,silver,shake=[tinted('Garden | Cedar',k,2.55) for k in WOOD]
    salt,mica,char,clay,clay2,sand=[tinted('Garden | Coping',k,2.32) for k in STONE]
    panel=use('Earth | Broom finish',3.33)
    stone=use('Garden | Coping',3.4)
    cast=use('Garden | Cast',3.82)
    white=use('IBLC | Porcelain')
    dark=use('Garden | Slate')
    black=use('IBLC | Shadow')
    zinc=use('Learners | zinc')
    alu=use('Garden | Aluminium')
    opal=use('Barber | Opal')
    panes=[use('Street | Reflected daylight '+str(i)) for i in range(5)]


    steel=finish('Baked charcoal',(.062,.078,.093),.418,.512)
    seam=finish('Tin roof',(.307,.343,.375),.438,.581)
    chalk=finish('Powder coat',(.686,.677,.608),.391,.273)
    plaque=finish('Weathered oxidized plaque',(.049,.152,.102),.54,.315)
    red=finish('Pennant red',(.554,.043,.019),.654,0.)
    gold=finish('Pennant orange',(.718,.383,.026),.621,0.)
    blue=finish('Pennant blue',(.037,.145,.32),.632,0.)
    def glass():return r.choice([panes[1],panes[0],panes[1],panes[3],panes[4]])
    def letters(body,x,y,z,width,mat):
        t=bpy.data.curves.new('Old Barn temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('Old Barn temporary',t)
        col.objects.link(o)
        try:
            mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(o,do_unlink=True)
            bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        for v in mesh.vertices:
            u,h,q=v.co*scale
            v.co=(q,u,h)
        mesh.update()
        coords=[tuple(v.co) for v in mesh.vertices]
        faces=[tuple(t.vertices) for t in mesh.loop_triangles if t.area>1.e-11]
        mesh.clear_geometry();mesh.from_pydata(coords,[],faces)
        mesh.update();mesh.materials.append(gm.materials[mat])
        obj=bpy.data.objects.new('Old Barn | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame



    def box(f,x,y,z,w,d,h,k):f.box((x,y,z),(w,d,h),k)
    def pipe(f,p,q,rad,k=steel,n=8):f.stem(p,q,rad,rad,k,n)
    def beam3(f,p,q,wide,deep,k):
        p,q=Vector(p),Vector(q)
        f.box((p+q)/2,(wide,deep,(q-p).length),k,(q-p).to_track_quat('Z','Y').to_matrix())
    metrics=dict(panes=0,paving=0,hewn_blocks=0,cedar_shakes=0,bolt_heads=0)
    paving=Form();metal=Form();lights=Form();site=Form();way=Form()
    windows=Form();trim=Form();wall=Form();roof=Form();boards=Form()
    def pavement(x0,x1,y0,y1,n,m,skew=0.):
        # Individual saw-cut panels. The existing collision terrain is
        # continuous below this 13 mm nominal finish.
        def P(i,j,s,t):
            x=x0+(x1-x0)*i/n+s
            y=y0+(y1-y0)*j/m+skew*i/n+t
            return x,y,g(x,y)+.013
        for i in range(n):
            for j in range(m):
                pts=[P(i,j,.004,.004),P(i+1,j,-.004,.004),P(i+1,j+1,-.004,-.004),P(i,j+1,.004,-.004)]
                k=r.choice((stone,panel,panel))
                paving.add(pts+[(x,y,z-.073) for x,y,z in pts],
                   [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
                metrics['paving']+=1

    # East-facing entrance wing. The GIS projects its fascia and canopy,
    # with the actual doors recessed on the survey line 648.
    porches=Form();hardware=Form();shakes=Form();masonry=Form()
    def mass(name,x1,x2,y1,y2,z,k):
        h=89.539
        box(wall,(x1+x2)/2,(y1+y2)/2,(z+h)/2,x2-x1,y2-y1,z-h,k)
        solid(name,((x1+x2)/2,(y1+y2)/2,(z+h)/2),(x2-x1,y2-y1,z-h))
    def line(x,y,z,angle=0.):
        R=Matrix.Rotation(angle,3,'Z')
        def add(f,p,u,h,a,b,c,k):
            f.box(Vector((x,y,z))+R@Vector((p,u,h)),(a,b,c),k,R)
        return add
    def screen(x,y,z,w,h,n,m,angle=0.,col=chalk):
        add=line(x,y,z,angle)
        add(wall,.033,0,h/2,.147,w+.195,h+.194,bark)
        add(wall,.106,0,h/2,.064,w+.047,h+.053,black)
        for i in range(n):
            for j in range(m):
                add(windows,.145,(i+.5-n/2)*w/n,(j+.5)*h/m,.036,w/n-.043,h/m-.042,glass())
                metrics['panes']+=1
        for j in range(m+1):
            add(trim,.172,0,j*h/m,.107,w+.051,.049 if 0<j<m else .062,col)
        for i in range(n+1):
            add(trim,.164,(i/n-.5)*w,h/2,.115,.051 if 0<i<n else .066,h+.056,col)
        add(trim,.158,0,-.054,.185,w+.198,.049,zinc)
        add(trim,.167,0,h+.075,.141,w+.211,.045,bark)
    def door(x,y,z,w,label,angle=0.):
        a=line(x,y,z,angle)
        a(trim,.029,0,1.085,.117,w+.051,2.185,chalk)
        for side in (-1,1):
            a(windows,.088,side*w/4,1.131,.056,w/2-.174,1.937,glass())
            a(trim,.105,side*w/4,.122,.074,w/2-.016,.176,alu)
            a(trim,.117,side*w/4,2.059,.048,w/2-.028,.135,chalk)
            a(hardware,.143,side*.109,1.082,.033,.033,.279,steel)
            for h in (.955,1.216):
                a(hardware,.108,side*.109,h,.102,.034,.03,steel)
            for h in (.203,1.034,1.923):
                a(hardware,.127,side*(w/2-.021),h,.039,.027,.103,zinc)
        a(trim,.106,0,1.111,.017,.011,2.108,dark)
        a(metal,.144,0,.007,.378,w+.095,.023,zinc)
        solid(label,(x,y,z+1.089),(.203,w,2.18),angle)
    def rake(x,y,lo,hi,l,angle=0):
        a=line(x,y,lo,angle)
        n=round((hi-lo)/.148)
        for j in range(n):
            k=r.choice([cedar,lap,lap,lap,cedar,sun])
            a(boards,.013,0,(hi-lo)*(j+.5)/n,.047,l,(hi-lo)/n-.007,k)
            a(boards,.039,0,(hi-lo)*j/n+.01,.012,l,.021,k)
    def pin(x,y,z):
        pipe(hardware,(x,y,z),(x+.041,y,z),.028,zinc,6)
        pipe(hardware,(x+.039,y,z),(x+.051,y,z),.019,steel,6)
        metrics['bolt_heads']+=1
    def fixture(x,y,z):
        box(lights,x,y,z,.199,.176,.341,steel)
        box(lights,x+.066,y,z-.046,.151,.188,.183,opal)
        for h in (-.132,.037):box(lights,x+.092,y,z+h,.211,.204,.019,dark)
    entry=-1001.883
    mX=-92.697
    mass('Lap wing',-96.302,mX-.171,-1009.952,-989.635,98.642,bark)
    rake(mX-.171,-999.794,91.312,98.657,20.301)
    rake(-94.507,-989.629,91.468,98.631,3.185,pi/2)
    rake(-94.507,-1009.952,91.521,98.635,3.185,-pi/2)
    for y in (-1009.927,-989.651):
        box(trim,mX-.094,y,94.909,.188,.124,7.524,knot)
        pipe(metal,(mX-.031,y,91.349),(mX-.031,y,98.721),.059,zinc)
    # Two double-height stacks, upper pairs and a bank of glazed lights.
    for y in (-1006.692,-993.643):screen(mX-.165,y,91.729,2.557,6.307,3,7)
    for y in (entry-1.399,entry+1.399):screen(mX-.162,y,95.296,2.413,2.749,3,3)
    screen(mX-.169,entry,91.548,5.206,2.795,5,3)
    door(mX+.049,entry,91.538,1.967,'Main doors · 648')
    for dy in (-.981,.981):
        box(trim,mX+.143,entry+dy,92.604,.103,.154,2.133,chalk)
    box(way,mX+.083,entry,94.049,.083,2.839,.538,chalk)
    letters('Old Barn Community Centre',mX+.142,entry,94.048,2.61,black)
    box(way,mX+.055,entry-2.152,94.05,.056,1.391,.399,plaque)
    letters('6308',mX+.089,entry-2.152,94.047,.551,chalk)
    box(wall,mX-.096,-997.712,92.638,.131,.918,2.153,steel)
    box(boards,mX-.013,-997.711,92.632,.063,.829,2.062,silver)
    box(trim,mX+.036,-997.997,92.453,.041,.168,.089,zinc)
    pipe(way,(mX-.082,-998.984,92.91),(mX+.081,-998.984,92.91),.258,plaque,16)
    for dy in (-3.018,3.018):
        box(porches,mX+.092,entry+dy,93.048,.303,.251,3.202,glulam)
        box(wall,mX+.095,entry+dy,91.688,.382,.392,.411,stone)
        for h in (91.947,94.311):pin(mX+.229,entry+dy,h)
        fixture(mX+.173,entry+dy*.95,97.986)
        pipe(hardware,(mX+.263,entry+dy,93.756),(-90.829,entry+dy,94.632),.053,steel)
    # Thin steel coping, timber soffit, porch and perforated gutter.
    for x,y,z,a,b,h,k in [(-91.736,entry,94.732,2.463,7.936,.183,steel),(-91.725,entry,94.851,2.523,8.025,.063,zinc),
                         (-93.634,-999.79,98.744,6.245,21.427,.343,steel),(-93.615,-999.79,98.953,6.287,21.593,.103,zinc)]:
        box(roof,x,y,z,a,b,h,k)
    for x,y,z,w,n in [(-91.721,entry,94.613,2.293,49),(-91.795,-999.79,98.547,2.486,128)]:
        for j in range(n):
            box(boards,x,y+(j+.5-.5*n)*.161,z,w,.154,.065,r.choice((cedar,lap,bark)))
    for dy in (-2.131,0.,2.131):
        pipe(lights,(-91.607,entry+dy,94.573),(-91.607,entry+dy,94.604),.103,opal,12)
    box(wall,-91.579,entry,91.481,2.751,6.117,.119,panel)
    solid('Approach',(-91.579,entry,91.468),(2.741,6.114,.134))
    for y in (entry+1.199,entry-1.199):
        box(metal,-91.603,y,91.544,2.547,.014,.007,char)

    # A gambrel parallel to Larkin Drive, with a lower flat-roofed wing.
    # The west dormer runs above the long exposed-masonry elevation.
    def cap(f,x,y,profile,k,angle=0):
        v=Vector((x,y,0));R=Matrix.Rotation(angle,3,'Z')
        mid=R@Vector((0,0,profile[0][1]))+v
        for p,q in zip(profile,profile[1:]):
            f.add([mid,v+R@Vector((0,*q)),v+R@Vector((0,*p))],[(0,1,2)],k)
    def slope(x1,x2,y,profile,k,angle=0.,rib=0.):
        # Cross-section station x is measured along the ridge parallel to
        # east (0) or north (pi/2). Perpendicular station v is leftward.
        R=Matrix.Rotation(angle,3,'Z')
        def p(x,v,h):return R@Vector((x,y+v,h))
        for (u,h),(v,q) in zip(profile,profile[1:]):
            length=hypot(v-u,q-h);tilt=atan2(q-h,v-u)
            rot=R@Matrix.Rotation(tilt,3,'X')
            roof.box(p((x1+x2)/2,(u+v)/2,(h+q)/2)+rot@Vector((0,0,-.082)),(x2-x1,length+.061,.169),k,rot)
            for x in (x1+.06,x2-.06):
                roof.box(p(x,(u+v)/2,(h+q)/2)+rot@Vector((0,0,-.097)),(.145,length+.102,.249),zinc,rot)
            if rib:
                n=round((x2-x1)/rib)
                for j in range(1,n):roof.box(p(x1+(x2-x1)*j/n,(u+v)/2,(h+q)/2),(.035,length+.013,.064),k,rot)
            else:
                n=round(length/.215)
                for j in range(n):
                    z=(j+.5)/n
                    roof.box(p((x1+x2)/2,u+z*(v-u),h+z*(q-h)),(x2-x1-.306,length/n-.016,.044),r.choice((damp,shake,damp)),rot)
    west=-108.397;north=-988.513;south=-1011.006;mid=-102.131
    mass('West barn',west,-95.872,south,north,94.829,stone)
    box(wall,mid,-999.795,96.441,9.854,22.47,5.884,damp)
    gambrel=[(-6.829,94.467),(-6.221,95.017),(-4.924,99.431),(0,101.567),
             (4.924,99.431),(6.221,95.017),(6.829,94.467)]
    slope(-1011.608,-987.888,-mid,gambrel,damp,pi/2)
    for y,ang in ((north,pi/2),(south,-pi/2)):
        cap(wall,mid,y,gambrel,damp,ang)
        ori=line(mid,y,0,ang)
        for j in range(34):
            h=94.862+j*.191
            w=max(0.,6.248-(h-94.86)*1.324/4.57 if h<99.43 else (101.566-h)*4.924/2.136)
            n=max(1,round(w*2/.194))
            for i in range(n):
                ori(shakes,.009,(i+.5)*2*w/n-w,h,.052,2*w/n-.006,r.uniform(.178,.189),r.choice((damp,silver,shake,shake)))
                metrics['cedar_shakes']+=1
    screen(mid,north+.018,95.382,2.827,3.185,3,4,pi/2)
    screen(mid,north+.015,99.881,.647,1.272,1,1,pi/2)
    for j in range(13):box(trim,mid,north+.212,99.905+.092*j,.609,.047,.061,zinc)
    screen(mid,north+.019,91.836,2.82,2.627,3,3,pi/2)
    # North arbour outside the stone base. Behind it, taller windows.
    for x in (mid-1.42,mid+1.42):
        box(wall,x,north+.973,92.814,.413,.4,2.659,stone)
        box(trim,x,north+.973,94.164,.523,.506,.166,mica)
        solid('Arbour pier',(x,north+.973,92.84),(.444,.457,2.805))
    for y in (north+.151,north+.993):
        box(boards,mid,y,94.328,3.839,.121,.216,bark)
    for j in range(11):
        box(boards,mid+(j-5)*.351,north+.645,94.493,.098,1.854,.177,glulam)
    # Central shed dormer on the tree-lined west edge.
    box(wall,-107.43,-999.733,96.497,2.026,13.238,4.781,damp)
    slope(-1006.781,-992.726,-mid,[(3.596,100.013),(6.831,98.641)],damp,pi/2)
    for y in (-1004.785,-1001.381,-997.984,-994.657):
        screen(west-.03,y,91.359,2.484,2.644,3,3,pi)
        screen(west-.095,y,95.191,2.494,3.097,3,3,pi)
    # Split-faced masonry with broken horizontal joints and dark base.
    def split(x,y,length,lo,hi,angle):
        a=line(x,y,lo,angle)
        n=round((hi-lo)/.236)
        for j in range(n):
            p=-length*.5
            while p<length*.5-.023:
                w=min(length*.5-p,r.uniform(.368,.765))
                k=r.choice((salt,mica,mica,sand)) if j>2 else r.choice((mica,char))
                a(masonry,.016,p+w*.5,(j+.5)*(hi-lo)/n,r.uniform(.051,.087),w-.012,(hi-lo)/n-.012,k)
                p+=w
                metrics['hewn_blocks']+=1
    split(west,-999.761,22.484,90.122,94.826,pi)
    split(mid,north,12.474,90.443,94.798,pi/2)
    # White-louvred octagonal cupola. Absolute height anchored to the GIS.
    def octagon(z1,z2,r1,r2,k):roof.stem((mid,-999.771,z1),(mid,-999.771,z2),r1,r2,k,8)
    octagon(100.93,101.98,1.483,1.213,shake)
    octagon(101.952,102.067,1.295,1.266,chalk)
    octagon(102.008,102.671,1.103,1.103,dark)
    for j in range(8):
        a=tau*j/8
        box(trim,mid+1.102*cos(a),-999.771+1.102*sin(a),102.329,.127,.128,.657,chalk)
    octagon(102.642,102.699,1.361,1.349,steel)
    octagon(102.696,103.566,1.346,.137,damp)
    octagon(103.443,O[1].z,.141,.081,zinc)

    # Low glazed link between the north reception and cafe wing.
    mass('Link',-105.213,-93.857,-1017.357,-1010.972,94.887,knot)
    mass('Link return',-95.834,-93.868,-1011.104,-1009.924,94.873,cedar)
    for j in range(3):
        screen(-93.861,-1016.075+2.457*j,91.735,2.321,2.998,3,3)
    for j in range(2):screen(-105.235,-1015.751+3.097*j,91.631,2.702,2.735,3,3,pi)
    slope(-1019.444,-1010.141,99.588,[(-6.516,94.786),(0.,98.482),(6.497,94.786)],seam,pi/2,.427)
    # Slope intersection kept under the large cafe roof.
    cap(wall,-99.588,-1017.253,[(-6.516,94.786),(0.,98.482),(6.497,94.786)],cedar,-pi/2)
    C=-1024.564;X=-82.492
    mass('Cafe wing',-108.284,-84.589,-1032.033,-1018.678,95.237,cedar)
    mass('Porch',-84.623,X-.162,-1029.013,-1020.227,96.353,bark)
    mass('Cafe return',-93.864,-92.379,-1018.741,-1017.289,94.897,cedar)
    mass('Cafe return',-90.024,-84.631,-1018.741,-1017.289,94.897,cedar)
    # Deliberate recess for the tertiary doorway under the north eave.
    screen(-91.198,-1018.678,91.556,2.118,2.865,2,3,pi/2)
    door(-91.198,-1018.463,91.531,1.864,'Link door · 234',pi/2)
    screen(-88.671,-1017.273,91.664,2.107,2.819,2,3,pi/2)
    for y in (-1017.281,-1032.031):
        angle=pi/2 if y>-1020 else -pi/2
        for j in range(3 if y>-1020 else 7):
            x=-86.153-j*3.368
            if y>-1020 and j in (1,2):continue
            screen(x,y,91.679,2.934,2.844,3,3,angle)
            box(trim,x-1.625,y,93.016,.198,.266,3.583,knot)
    # Fenestration on the garden side is behind the broad undercroft.
    for off in (1,-1):
        screen(-84.593,C+off*5.872,91.622,2.594,2.901,3,3)
        for j in range(4):
            y=C+off*4.329
            box(trim,-83.579+.462*j,y,93.201,.127,.145,3.599,knot)
        screen(-83.567,C+off*4.427,91.621,1.671,2.814,2,3,off*pi/2)
    ridge=101.427
    span=[(-7.961,94.642),(0.,ridge),(7.961,94.642)]
    slope(-109.046,-80.912,C,span,seam,0.,.452)
    slope(-105.867,-83.494,C,[(-.951,100.99),(0.,101.839),(.951,100.99)],seam,0.,.444)
    for dy in (-.894,.894):
        box(wall,-94.719,C+dy,100.798,22.178,.101,.533,knot)
        for j in range(17):screen(-105.115+j*1.295,C+dy,100.643,1.162,.339,2,1,pi/2 if dy>0 else -pi/2)
    cap(wall,-108.307,C,span,knot,pi)
    cap(wall,-84.602,C,span,knot)
    cap(wall,X-.147,C,[(-4.384,97.373),(0.,101.367),(4.384,97.373)],cedar)
    # Sawn joints and staggered boards back the projecting post-and-beam bay.
    for j in range(37):
        z=95.449+.151*j
        w=min(4.384,(101.363-z)*1.172-.049)
        box(boards,X-.125,C,z,.06,2*w,.145,r.choice((cedar,lap,lap,bark)))
    for y in (C-2.386,C,C+2.386):
        screen(X-.155,y,91.617,2.102,2.953,2,3)
        screen(X-.155,y,95.223,2.092,2.026,2,2)
    door(X+.05,C,91.426,2.071,'Cafe pair · 554')
    # Exposed glulam columns with paired steel fixing plates and bolt heads.
    face=-81.444
    for dy in (-3.778,-1.378,1.378,3.778):
        y=C+dy;h=ridge-abs(dy)*.854-.327
        box(porches,face,y,(91.457+h)/2,.367,.311,h-91.442,glulam)
        solid('Glulam column',(face,y,94.427),(.364,.304,6.134))
        box(metal,face,y,91.481,.393,.365,.251,steel)
        box(porches,-83.843,y,h-.019,6.014,.269,.533,knot)
        for z in [91.812,94.737,94.995,96.994,97.269]:
            pin(face+.183,y,z)
    for z,w in [(94.862,7.863),(97.135,7.862),(98.995,2.647)]:
        box(porches,face-.075,C,z,.268,w,.473,glulam)
        for sg in (-1,1):
            for off in (.838,1.035):
                for h in (-.14,.133):pin(face+.053,C+sg*off,z+h)
        if w>4:
            for dy in (-3.778,3.778,-1.378,1.378):
                for sg in (-1,1):
                    if abs(dy+sg*.419)<w*.5:
                        for k in (.32,.512):
                            for h in (-.152,.137):pin(face+.055,C+dy+sg*k,z+h)
    box(porches,-83.801,C,101.002,6.108,.251,.524,knot)
    box(porches,face-.115,C,99.774,.243,.183,1.637,glulam)
    for off in (-1,1):
        for x in (-81.002,-82.449,-83.593):
            beam3(porches,(x,C,101.116),(x,C+off*7.796,94.461),.187,.274,glulam)
        for j in range(7):
            y=C+off*(.55+j*.751)
            box(porches,-82.795,y,101.202-abs(y-C)*.854,3.461,.137,.163,knot)
    # Gooseneck light in the middle of the transverse beam.
    pipe(metal,(face-.014,C,94.887),(face+.333,C,94.887),.032,steel)
    pipe(metal,(face+.333,C,94.887),(face+.37,C,94.721),.031,steel)
    lights.stem((face+.366,C,94.538),(face+.366,C,94.741),.192,.035,steel,14)
    pipe(lights,(face+.366,C,94.502),(face+.366,C,94.588),.115,opal)
    # Continuous roof-edge drain and chain of courtyard light sockets.
    for sg in (-1,1):
        y=C+7.849*sg
        pipe(metal,(-108.914,y,94.525),(-81.017,y,94.525),.079,zinc)
        for x in (-107.755,-85.107):
            pipe(metal,(x,y,94.528),(x,C+7.437*sg,94.238),.046,zinc)
            pipe(metal,(x,C+7.437*sg,94.238),(x,C+7.437*sg,91.17),.046,zinc)
        for j in range(24):
            y=C+sg*(.244+j*.321)
            z=101.232-abs(y-C)*.853
            pipe(lights,(-80.92,y,z),(-80.831,y,z-.024),.021,steel,6)
            pipe(lights,(-80.836,y,z-.025),(-80.834,y,z-.101),.024,opal,6)

    # Courtyard walks: individual running-bond units and contrasting joints,
    # following the street mesh and the two branches of UNA's main path.
    pavement(-86.321,-82.781,-996.188,-984.785,3,9)
    pavement(-90.208,-82.781,-1003.128,-996.188,6,6)
    pavement(-92.457,-90.208,-998.788,-996.188,2,2)
    pavement(-89.135,-83.063,-1017.275,-1003.128,5,12)
    pavement(-92.344,-89.135,-1018.328,-1016.104,3,2)
    pavement(-83.063,-77.193,-1017.294,-1004.071,5,11)
    pavement(-83.063,-78.191,-1004.071,-1003.128,4,1)
    pavement(-81.347,-76.937,-1031.881,-1017.294,4,12)
    pavement(-84.531,-81.347,-1020.249,-1017.294,3,3)
    pavement(-84.531,-81.347,-1031.881,-1029.138,3,3)
    pavement(-82.406,-81.347,-1025.862,-1023.287,1,2)
    for i in range(28):
        for j in range(4):
            x=-87.101+j*.109
            y=-1003.031+(i+.25*(j%2))*.239
            h=g(x,y)
            box(paving,x,y,h+.014,.106,.234,.021,r.choice((clay,clay2,sand,clay)))
            metrics['paving']+=1
    # Keep the entrance branch running from the end of path 4077 open.
    for y in (entry-.565,entry+.565):
        for i in range(16):
            x=-90.097+i*.212
            box(paving,x,y,g(x,y)+.018,.204,.213,.019,clay2)
    # The three timber seats look across the court.
    for x,y in ((-90.594,-1006.51),(-90.594,-1008.713),(-90.526,-995.286)):
        h=g(x,y)
        for u in (-.684,.684):
            for p0 in (-.154,.152):
                pipe(site,(x+p0,y+u,h-.078),(x+p0,y+u,h+.415),.023,steel)
            pipe(site,(x-.193,y+u,h+.376),(x+.203,y+u,h+.376),.021,steel)
            pipe(site,(x-.158,y+u,h+.293),(x-.292,y+u,h+.817),.024,steel)
        for i in range(5):box(site,x-.202+i*.098,y,h+.434,.086,1.865,.054,r.choice((knot,glulam,cedar)))
        for i in range(3):box(site,x-.197-i*.031,y,h+.591+.086*i,.063,1.847,.079,r.choice((glulam,cedar,lap)))
        solid('Seat',(x,y,h+.323),(.518,1.863,.662))
    # Seasonal courtyard pennants at the south return, as in survey D15.
    prev=None
    for j in range(32):
        t=j/31
        v0=Vector((-104.342+t*20.005,-1032.523,94.359-.695*sin(pi*t)))
        if prev is not None:
            pipe(site,prev,v0,.009,steel,5)
            p0=prev.lerp(v0,.11);p1=prev.lerp(v0,.83)
            p2=(p0+p1)*.5+Vector((.016,-r.uniform(.026,.199),-.397))
            site.add([p0,p1,p2],[(0,1,2)],r.choice((red,blue,gold,white)))
        prev=v0
    # Site planting. Actual tree origins remain untouched. Leaf colour is
    # kept in the Patina attribute for both renderers.
    v=[];f=[];c=[]
    def leaf(p,angle,size,tone):
        tangent=Vector((cos(angle),sin(angle),.417))*size
        b=Vector((-sin(angle),cos(angle),.035))*size*.27
        i=len(v)
        v.extend([p,p+tangent*.47-b,p+tangent,p+tangent*.47+b])
        f.extend([(i,i+1,i+2),(i,i+2,i+3)])
        c.extend([tone*.6,tone*.78,tone*1.24,tone])
    def shrub(x,y,z,radius,h,density):
        for i in range(density):
            ang=r.uniform(0,tau);d=r.random()**.52
            p=Vector((x+radius*d*cos(ang),y+radius*d*sin(ang),z))
            height=h*r.uniform(.295,1.041)*(1.-.52*d)
            tone=np.array(r.choice([(.038,.064,.011),(.072,.131,.023),(.081,.119,.019)]))*r.uniform(.561,1.331)
            if i%19==0:pipe(site,p,p+Vector((0,0,height)),.006,bark,5)
            leaf(p+Vector((0,0,height)),ang+r.uniform(-1.7,1.7),r.uniform(.076,.209),tone)

    def bed(x,y,w,d,h):
        z=g(x,y)
        box(wall,x,y,z+h*.5-.036,w,d,h+.025,stone)
        box(masonry,x,y,z+h-.046,w-.093,d-.108,.089,damp)
        for side in (-1,1):
            for u,vv,a,b in ((x+w*.5*side,y,.139,d+.123),(x,y+side*d*.5,w-.081,.147)):
                box(masonry,u,vv,z+h,a,b,.091,salt)
        solid('Stone planter',(x,y,z+h*.5),(w+.121,d+.112,h))
        for j in range(max(1,round(d/.745))):
            yp=y-d*.5+(j+.5)*d/max(1,round(d/.745))
            shrub(x,yp,z+h-.043,min(w*.42,.473),r.uniform(.714,1.077),442)
        for j in range(int(d*42)):
            xp=x+w*.33
            yp=r.uniform(y-.443*d,y+.443*d)
            petal=np.array(r.choice([(.72,.43,.051),(.624,.082,.091),(.773,.511,.069)]))
            p=Vector((xp,yp,z+h+.04))
            for a in range(4):leaf(p,pi*a/2,.057,petal)
    for side in (-1,1):bed(-80.572,C+side*2.887,1.335,3.004,.269)
    bed(-90.933,-1012.809,2.286,5.227,.299)
    bed(-90.004,-990.641,1.566,2.183,.285)
    for j in range(18):
        y=-1009.446+j*1.164
        shrub(-109.447,y,g(-109.447,y)-.069,.844,1.327,412)
    for x in (-107.665,-106.733,-105.655,-104.628,-99.971,-98.904,-97.893,-96.914,-96.126,-94.971,-93.962):
        shrub(x,-987.644,g(x,-987.644)-.047,.691,1.182,445)
    o=_mesh(col,frame,'Old Barn planting',np.asarray(v),np.asarray(f,'i'),'Wells | Summer foliage',{'Patina':np.asarray(c)})
    o.name=o.data.name='Old Barn | Flowering shrubs'
    put(wall,'Masonry, gables and backing')
    put(roof,'Gambrel, cupola and standing seam')
    put(porches,'Glulam bents and projecting ties',.006)
    put(boards,'Weathered lap siding and soffits')
    put(shakes,'Hand split shingles')
    put(masonry,'Split face stonework')
    put(windows,'Glazing')
    put(trim,'Sill, sash and coping')
    put(hardware,'Through bolts and pulls')
    put(metal,'Thresholds and drainage')
    put(lights,'Porch lights')
    put(paving,'Garden walks')
    put(site,'Furniture and planting')
    put(way,'Entry panels')
    camera(col,'OldBarnFront',(-77.774,-1006.997,g(-77.774,-1006.997)+1.659),(-92.812,-1002.697,95.034),18.48).parent=frame
    return dict(uid='VBL10157',camera='OldBarnFront',boxes=sum(o.get('collider')=='box' for o in col.objects),
                meshes=sum(o.type=='MESH' for o in col.objects),**metrics)
