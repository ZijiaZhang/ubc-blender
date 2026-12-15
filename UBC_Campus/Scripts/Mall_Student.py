"""2335 Engineering Road, VBL10073, ESC. Garden metres; no interiors.
UBCV GIS entrances 479, 1153, 1154, 1180–85. UBC Campus Planning
https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_ESCC.pdf
https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf#page=6
Urban Arts Architecture (MKPhoto-3053, 3211 and 3618).
The outer survey perimeter follows the eaves. Structural bays, stair, service
side and landscape proportions are photographic estimates. Retain GIS datum.
"""
from math import sin,cos,pi,tau,atan2
import random
import bpy
from mathutils import Matrix,Vector
import numpy as np
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

SCANS={
    'ESC | Weathered walk':('Architecture/concrete_wall_007_base.jpg',[1.113,1.094,1.014]),
    'ESC | Court grey':('Architecture/concrete_wall_007_base.jpg',[.895,.882,.827]),
    'ESC | Exposed gravel':('Architecture/concrete_wall_007_base.jpg',[.439,.448,.395]),
    'ESC | Service block':('Architecture/concrete_wall_007_base.jpg',[1.237,1.162,.985]),
    'ESC | Stucco':('Architecture/concrete_wall_007_base.jpg',[1.613,.071,.041]),
    'ESC | Fir soffit':('Architecture/fine_grained_wood_base.jpg',[2.322,1.375,.701]),
    'ESC | Timber':('Architecture/fine_grained_wood_base.jpg',[1.75,.978,.426]),
    'ESC | Grey deck':('Architecture/fine_grained_wood_base.jpg',[1.13,.814,.526]),
}


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    old=next(o for o in scene.objects if o.name.startswith('BLD_ESC_'))
    assert old['uid']=='VBL10073'
    local=world.inverted()@old.matrix_world
    V=[local@v.co for v in old.data.vertices]
    assert len(V)==20 and abs(V[2].y+674.189)<.005
    col=group(scene,'78 | Engineering Road · Engineering Student Centre','StudentMall')
    col['source_uid']=old['uid']
    col['sources']='ESC Courtyard site photos; UBC Mass Timber profiles p.6; UBCV entrance 479, 1153-54, 1180-85'
    rng=random.Random(10073)
    tin=Grade(scene)
    def ground(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(title,f,edge=0.,solid=False):
        ob=gm.asset(col,'ESC | '+title,f,edge,np.mean(f.v,axis=0));ob.parent=frame
        if solid:ob['collider']='mesh'
        if edge:ob.modifiers[0].segments=2
        return ob
    def use(tag,tile=1.):
        k='esc_'+tag
        gm.materials[k]=bpy.data.materials[tag];gm.meters[k]=tile
        return k
    def scanned(name,tile=2.83):
        tag='ESC | '+name
        m=bpy.data.materials['Garden | Cedar' if 'wood_' in SCANS[tag][0] else 'Garden | Coping'].copy()
        m.name=tag
        mx=next(n for n in m.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mx.inputs[2].default_value=(*SCANS[tag][1],1.)
        return use(tag,tile)
    def finish(name,rgb,rough,metal):
        key='ESC '+name;gm.basic(key,rgb,rough,metal,'ESC | '+name)
        return key
    red=scanned('Stucco',3.85);wood=scanned('Timber');fir=scanned('Fir soffit')
    deck=scanned('Grey deck');stone=scanned('Weathered walk');grey=scanned('Court grey')
    block=scanned('Service block');gravel=scanned('Exposed gravel')
    alum=use('Garden | Aluminium');dark=use('Street | Black gasket')
    shade=use('IBLC | Shadow');slate=use('Garden | Slate');opal=use('Barber | Opal')
    zinc=use('Garden | Pewter');soil=use('Garden | Earth',.83)
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    white=finish('Powder coated silver',(.691,.702,.722),.377,.344)
    mist=finish('Pearl cladding',(.534,.563,.614),.363,.327)
    rim=finish('Graphite fascia',(.111,.139,.157),.386,.515)
    rust=finish('Rain stain',(.191,.131,.073),.64,.192)
    # Align to the surveyed long axis with origin at the main entrance.
    O=Vector((9.874519,-672.443769,0.))
    theta=atan2(V[16].y-V[2].y,V[16].x-V[2].x)
    R=Matrix.Rotation(theta,3,'Z')
    def p(x,y,z):return O+R@Vector((x,y,z))
    def back(v):return R.transposed()@(v-O)
    def height(x,y):return ground(*p(x,y,0).xy)
    def B(f,x,y,z,a,b,c,k):f.box(p(x,y,z),(a,b,c),k,R)
    def bar(f,a,b,r,k,n=8):f.stem(p(*a),p(*b),r,r,k,n)
    H=V[2].z
    crown=[back(V[i]) for i in [2,16,17,12,13,6,7,8,0,1]]
    skin=Form();roof=Form();trim=Form();lining=Form();slats=Form()
    def mass(f,x0,x1,y0,y1,z0,z1,k):
        B(f,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,k)
    # A clear cantilever down the west side and a lower masonry service bar
    # along Engineering Road. Rebuild the body inside the former roof extrusion.
    mass(skin,-9.912,3.844,.163,31.006,93.261,97.469,shade)
    mass(skin,-10.865,3.864,-.795,31.566,97.469,H-.343,shade)
    mass(skin,3.78,6.091,-.832,8.03,93.261,H-.35,red)
    mass(skin,6.091,8.202,-.832,8.03,96.961,H-.35,red)
    mass(skin,6.091,8.202,1.153,8.03,93.261,96.961,red)
    mass(skin,3.81,10.379,1.072,33.59,93.262,97.873,block)
    mass(skin,3.81,4.589,7.914,31.206,97.813,H-.352,red)
    mass(skin,-9.786,4.389,30.858,34.464,93.264,H-.361,red)
    obj=put('Two storey volumes and red stair core',skin,solid=True)
    obj['replaces_uid']='VBL10073'
    n=len(crown)
    roof.add([p(v.x,v.y,z) for z in (H-.389,H-.018) for v in crown],
             [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],rim)
    roof.add([p(v.x,v.y,H-.018) for v in crown],[tuple(range(n))],slate)
    roof.add([p(v.x,v.y,H-.389) for v in crown],[tuple(reversed(range(n)))],fir)
    for a,b in zip(crown,crown[1:]+crown[:1]):
        d=b-a;Q=R@Matrix.Rotation(atan2(d.y,d.x),3,'Z')
        for z,w,h,k in ((H-.029,.088,.063,zinc),(H-.109,.053,.027,dark),(H-.365,.047,.052,alum)):
            trim.box(p((a.x+b.x)/2,(a.y+b.y)/2,z),(d.length+.034,w,h),k,Q)
        for j in range(1,round(d.length/2.09)):
            v=a.lerp(b,j/round(d.length/2.09))
            trim.box(p(v.x,v.y,H-.217),(.011,.058,.221),dark,Q)
    for j in range(136):
        x=-11.977+j*.171
        B(lining,x,-1.247,H-.397,.166,.843,.027,fir if j%6 else wood)
    for j in range(168):
        y=-.736+j*.167
        B(lining,-11.553,y,H-.397,1.049,.162,.033,fir if j%8 else wood)
    mass(lining,-11.075,3.891,-.924,31.586,97.403,97.473,wood)
    for j in range(152):B(slats,-10.396,j*.179,97.395,1.332,.173,.032,fir)
    put('Original ten-point roof and soffit',roof,solid=True)
    put('Parapet flashing and butt joints',trim)
    put('Nail laminated timber soffit',lining)
    put('West overhang plank ends',slats)
    # Cassettes, truss ends and glazing on the south and western elevations.
    # Timber behind the glass line is represented by exterior reveal depth.
    panels=Form();stops=Form();sills=Form();louvers=Form();lights=Form()
    windows=Form();woodwork=Form();posts=Form();hardware=Form()
    for south in [True,False]:
        def at(u,d,z):return p(u,-d,z) if south else p(-d,-u,z)
        def face(f,u,d,z,w,t,h,k):
            f.box(at(u,d,z),(w,t,h) if south else (t,w,h),k,R)
        a,b,d,count=(-10.984,3.806,.82,8) if south else (-30.94,.884,10.917,16)
        pitch=(b-a)/count
        for j in range(count):
            u=a+(j+.5)*pitch
            for row in range(2):
                face(panels,u,d+.104,97.806+row*.686,pitch-.021,.176,.669,white if row==0 else mist)
            opaque=not south and (j<2 or j>10)
            if opaque:
                for k in range(3):
                    face(panels,u,d+.106,98.917+k*1.015,pitch-.019,.176,.998,white if k%2 else mist)
                continue
            face(windows,u,d+.041,100.009,pitch-.027,.064,2.909,glass[rng.choice([0,1,2,2,3])])
            face(stops,u-pitch/2,d+.159,100.011,.066,.184,2.983,alum)
            if j%3==1:
                face(stops,u+.032,d+.138,100.009,.069,.13,2.941,alum)
                face(stops,u-.418,d+.147,100.683,.875,.135,.075,alum)
                face(windows,u-.403,d+.086,99.605,.761,.039,2.025,glass[4])
            for z in (98.551,101.336):face(stops,u,d+.175,z,pitch,.124,.114,alum)
            if j in (1,3,6,8):
                face(louvers,u,d+.197,98.197,1.342,.053,.588,dark)
                for k in range(7):
                    face(louvers,u,d+.257,97.961+.077*k,1.351,.127,.042,alum)
            if j not in (1,4,7):
                sign=-1 if j%2 else 1
                v=at(u+.692*sign,d+.089,101.221)-at(u-.692*sign,d+.089,98.647)
                Q=R@Matrix.Rotation(0 if south else -pi/2,3,'Z')@Matrix.Rotation(sign*atan2(1.384,2.574),3,'Y')
                woodwork.box(at(u,d+.099,99.934),(.18,.042,v.length),fir,Q)
            else:face(woodwork,u-.721,d+.095,99.952,.146,.038,2.743,wood)
        # Glazed ground floor held back beneath the upper box.
        a,b,d,count=(-9.913,3.832,-.134,10) if south else (-30.95,-.003,9.943,20)
        pitch=(b-a)/count
        for j in range(count):
            u=a+(j+.5)*pitch
            open_bay=abs(u)<2.39 if south else abs(u+15.23)<.84
            face(windows,u,d+.026,95.721,pitch-.024,.054,3.234,rng.choice(glass))
            face(stops,u-pitch/2,d+.091,95.729,.056,.116,3.254,alum)
            if not open_bay:
                face(sills,u,d+.121,94.372,pitch-.009,.339,.814,stone)
                face(stops,u,d+.176,94.803,pitch,.109,.127,white)
                face(stops,u,d+.121,96.677,pitch,.119,.071,alum)
            if j%5==1:
                face(stops,u+.042,d+.153,95.784,.053,.123,1.768,alum)
        if not south:
            for j in range(11):
                u=-.423-2.98*j
                face(posts,u,10.931,95.934,.234,.224,2.976,fir if j%3 else wood)
                face(posts,u,10.931,94.315,.163,.152,.381,zinc)
                face(hardware,u,10.931,94.151,.253,.233,.059,alum)
                for h in (94.547,97.187):
                    face(hardware,u,11.049,h,.191,.01,.279,zinc)
                    for k in (-.073,.073):face(hardware,u,11.062,h+k,.04,.022,.034,alum)
                face(lights,u+.263,10.476,97.369,.112,.117,.043,opal)
    put('Silver cassette bands',panels)
    put('External glass surfaces',windows)
    put('Pressure plates and awning vents',stops)
    put('Concrete sill seats',sills,.006)
    put('Diagonal brace reveals',woodwork)
    put('Integrated slot louvers',louvers)
    put('West glulam posts',posts,.005,True)
    put('Galvanized post shoes and bolts',hardware)
    # The 2024 courtyard view shows four pale frames. GIS labels the
    # opening as three doors. Retain a fourth fixed panel.
    entry=Form();latches=Form();families=[]
    def portal(x,y,z,angle,n):
        Q=R@Matrix.Rotation(angle,3,'Z');origin=p(x,y,z)
        def pos(u,d,h):return origin+Q@Vector((u,-d,h))
        def box(f,u,d,h,w,t,H,m):f.box(pos(u,d,h),(w,t,H),m,Q)
        for i in range(n):
            u=(i-.5*(n-1))*.979
            box(entry,u,0,1.159,.952,.064,2.287,glass[(i+2)%5])
            for sign in (-1,1):
                box(entry,u+.441*sign,.038,1.136,.086,.119,2.313,white)
            for h,a in ((.157,.279),(2.245,.13)):
                box(entry,u,.039,h,.816,.123,a,white)
            if i!=3:
                v=u+(.316 if i%2==0 else -.316)
                for t in (.868,1.256):
                    latches.stem(pos(v,.077,t),pos(v,.169,t),.016,.016,alum,10)
                latches.stem(pos(v,.169,.824),pos(v,.169,1.297),.023,.023,alum,10)
                box(latches,u,.038,1.396,.163,.009,.16,opal)
        box(entry,0,.012,2.339,n*.979+.128,.178,.103,white)
        box(entry,0,.035,.008,n*.979+.103,.218,.037,zinc)
        box(latches,n*.49+.124,.044,1.074,.117,.066,.262,dark)
        box(latches,n*.49+.124,.078,1.136,.069,.017,.084,alum)
        families.append(tuple(round(v,4) for v in origin))
    portal(0,0,94.129,0,4)
    portal(-10.045,15.25,94.123,-pi/2,1)
    portal(.14,34.553,94.137,pi,1)
    for y in (7.31,11.926,18.437):portal(10.54,y,94.128,pi/2,1)
    portal(6.896,1.021,94.166,0,1)
    portal(4.674,7.846,97.989,pi/2,1)
    put('Public and service doors',entry,.004,True)
    put('Satin handles and automatic sensors',latches)
    # Low east masonry band and service terrace, with the offset second
    # storey of the red stair enclosure behind the balustrade.
    masonry=Form();balcony=Form();redtrim=Form()
    for j in range(20):
        B(masonry,10.383,17.282,94.212+j*.181,.013,32.399,.012,grey)
        for i in range(71):
            y=1.331+i*.45+.225*(j%2)
            B(masonry,10.383,y,94.302+j*.181,.015,.01,.172,grey)
    for i in range(18):
        y=2.669+i*1.774
        B(balcony,10.234,y,98.422,.067,.071,1.099,zinc)
        if i<17:
            B(balcony,10.234,y+.887,98.956,.074,1.774,.065,zinc)
            B(balcony,10.234,y+.887,98.39,.036,1.676,.797,mist)
    for y in (6.12,10.65,15.824,24.62,31.446):
        B(masonry,10.411,y,96.712,.127,1.223,.729,shade)
        for j in range(8):B(masonry,10.529,y,96.431+j*.081,.17,1.193,.045,zinc)
    for y in (12.671,16.732,20.8,24.88,28.945):
        B(redtrim,4.644,y,99.888,.122,3.034,2.641,glass[rng.randrange(5)])
        for d in (-1,0,1):B(redtrim,4.729,y+d*1.53,99.888,.072,.072,2.66,alum)
    for z in (95.214,97.429,99.953):
        B(redtrim,5.991,-.835,z,4.402,.012,.013,red)
    for x in (4.361,5.481,6.599,7.723):
        B(lights,x,-.877,100.958,.089,.11,.097,opal)
        B(lights,x,-.877,101.025,.131,.129,.037,alum)
    put('Service terrace · mortar and grilles',masonry)
    put('Terrace railing and infill',balcony)
    put('Red core and east clerestory',redtrim)
    put('Soffit lights',lights)

    # External concrete flight rising east to an independent landing.
    treads=Form();rail=Form();mesh=Form()
    start=2.954;run=.286;rise=.164;count=23
    end=start+count*run;deck_z=94.119+count*rise
    for j in range(count):
        x=start+(j+.5)*run;z=94.119+(j+1)*rise
        B(treads,x,-1.671,z-.149,run,1.567,.298,grey)
        B(mesh,x-.105,-1.671,z+.001,.031,1.539,.004,gravel)
    B(treads,end+.779,-1.671,deck_z-.133,1.56,1.567,.266,stone)
    B(treads,end+.779,.113,deck_z-.133,1.56,2.014,.266,stone)
    Q=R@Matrix.Rotation(-atan2(rise,run),3,'Y')
    treads.box(p((start+end)*.5,-1.671,96.006-.293),((end-start)/cos(atan2(rise,run)),1.565,.188),grey,Q)
    def rise_at(x):return 94.201+(x-start)*rise/run
    for j in range(6):
        x=start+(end-start)*j/5
        bar(rail,(x,-2.46,rise_at(x)-.209),(x,-2.46,rise_at(x)+1.019),.031,alum)
    for y in (-2.46,-.912):
        h=.932 if y> -1. else 1.021
        bar(rail,(start,y,rise_at(start)+h),(end,y,rise_at(end)+h),.028,alum,12)
        for j in range(6):
            x=start+(end-start)*j/5
            bar(rail,(x,y,rise_at(x)+h-.091),(x,y+.103,rise_at(x)+h-.091),.014,zinc)
    for j in range(18):
        h=.012+.057*j
        bar(mesh,(start,-2.456,rise_at(start)+h),(end,-2.456,rise_at(end)+h),.009,alum,5)
    for j in range(95):
        x=start+(end-start)*j/94
        bar(mesh,(x,-2.452,rise_at(x)),(x,-2.452,rise_at(x)+1.),.008,alum,5)
    for x,y in ((end+1.506,-2.455),(end+1.506,-.863),(end+1.506,.964)):
        bar(rail,(x,y,deck_z-.118),(x,y,deck_z+1.102),.031,alum)
    for j in range(17):
        h=deck_z+.054+j*.065
        bar(mesh,(end,-2.454,h),(end+1.498,-2.454,h),.012,alum,6)
        bar(mesh,(end+1.498,-2.454,h),(end+1.498,.962,h),.012,alum,6)
    put('East return flight and landing',treads,solid=True)
    put('Stair top rails and balusters',rail,solid=True)
    put('Woven infill and nosings',mesh)
    # Site photos 1–4: dark perimeter channel, grey and pale paving field,
    # low stepped west seat and the raised wood platform against Engineering Rd.
    paving=Form();strip=Form();seats=Form();boards=Form();joints=Form()
    def tile(x,y,w,h,k,pad=.005,offset=.017):
        vs=[p(a,b,height(a,b)+offset) for a,b in
            ((x+pad,y+pad),(x+w-pad,y+pad),(x+w-pad,y+h-pad),(x+pad,y+h-pad))]
        paving.add(vs+[u-Vector((0,0,.048)) for u in vs],
                   [(0,1,2),(2,3,0),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],k)
    for i in range(14):
        for j in range(16):
            x=-10.885+i*1.005;y=-15.922+j*.989
            k=stone
            if 2<=i<=11 and 2<=j<=11:
                k=grey if i in (2,3,10,11) or j in (2,3,10,11) else stone
            tile(x,y,1.005,.989,k)
    for j in range(14):
        for x in (-9.075,1.195):
            y=-14.161+j*.764
            B(strip,x,y,height(x,y)+.022,.147,.762,.019,gravel)
    for i in range(14):
        for y in (-14.465,-3.915):
            x=-8.685+i*.732
            B(strip,x,y,height(x,y)+.022,.731,.159,.018,gravel)
    for x,y in ((.979,-14.252),(1.52,-3.362)):
        z=height(x,y)
        bar(strip,(x,y,z-.034),(x,y,z+.025),.201,zinc,20)
        for j in range(9):B(joints,x,y+(j-4)*.035,z+.029,.326-.011*(j-4)**2,.009,.008,dark)
    for j in range(7):
        B(seats,-11.604,-1.893-2.054*j,94.172,.648,2.047,.652,grey)
        if j<5:B(seats,-12.237,-1.893-2.054*j,94.377,.679,2.047,.973,stone)
    for j in range(56):
        B(boards,5.684,-4.494-j*.149,94.559,4.847,.142,.117,deck if j%6 else wood)
        for x in (3.49,7.893):
            B(joints,x,-4.494-j*.149,94.619,.021,.021,.008,zinc)
    for x in (3.392,5.68,7.944):
        B(boards,x,-8.596,94.362,.168,8.259,.305,wood)
    put('Court · cast panels',paving)
    put('Court · gravel lines and access covers',strip)
    put('Court · west seating steps',seats,.005,True)
    put('Court · timber platform',boards,.004,True)
    put('Court · drain slots and deck pins',joints)
    pts=[];faces=[];colors=[]
    for j in range(77):
        if j<28:x,y=rng.uniform(-11.929,-11.438),rng.uniform(.591,5.327)
        elif j<58:x,y=rng.uniform(10.95,11.374),rng.uniform(2.177,5.453)
        else:x,y=rng.uniform(-12.907,-12.486),rng.uniform(-14.678,-9.487)
        base=p(x,y,height(x,y)-.03)
        h=rng.uniform(.273,.814) if x>0 else rng.uniform(.094,.283)
        for i in range(38):
            a=rng.random()*tau;dr=Vector((cos(a),sin(a),0))
            w=Vector((-dr.y,dr.x,0))*h*.039
            tip=base+dr*h*rng.uniform(.135,.652)+Vector((0,0,h*rng.uniform(.372,1.124)))
            mid=tip.lerp(base,.482)+Vector((0,0,h*.119))
            n=len(pts);pts.extend((base,mid+w,tip,mid-w))
            faces.extend([(n,n+1,n+2),(n,n+2,n+3)])
            tone=np.array([.112,.183,.033])*rng.uniform(.399,1.216)
            colors.extend((tone*.27,tone*.85,tone*1.398,tone))
    ob=_mesh(col,frame,'ESC plantings',np.asarray(pts),np.asarray(faces,'i'),
             'Wells | Summer foliage',{'Patina':np.asarray(colors)})
    ob.name=ob.data.name='ESC | Sedge and understory'
    x,y=2.078,-687.798
    camera(col,'StudentFront',(x,y,ground(x,y)+1.64),(9.764,-672.664,97.22),19.34).parent=frame
    return dict(uid=old['uid'],main_door=families[0],door_groups=len(families),stairs=count,
                glulam_posts=11,roof_m=round(H,4),camera='StudentFront',cameras=['StudentFront'],
                colliders=sum('collider' in ob for ob in col.objects))
