"""Vancouver campus southwest Main Mall. Garden metres, exteriors only.

BARN / VBL10181. Replace the two archived box studies; preserve the v015
library objects for comparison. Gable section estimated from the UBC photos
and 105.452 m GIS ridge. East entry and switchback from campus paths 5902–05.
 https://childcare.ubc.ca/settings/owl-at-the-barn/
 https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/barncof/
 https://commons.wikimedia.org/wiki/File:The_Barn_UBC.jpg

MCML / VBL10060. Retain the existing 113.340 m mass and inferred elevations.
Wrap the east wall, brick gateway and courtyard faces. The glass stair entrance
is station 152 on the street; the main entrance 619 is 50 m further in.
 https://planning.ubc.ca/sites/default/files/2020-02/Architectural%20Drawings.pdf
 https://you.ubc.ca/ubc_programs/applied-animal-biology/
 https://www.landfood.ubc.ca/contact-us/
 https://ubyssey.ca/news/UBC-seismic-upgrade/
Bay spacing, timber section, roof pitch, steps and small fittings are estimates.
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

WOOD={'Douglas green':(.326,.523,.392),'Rain faded':(.388,.581,.475),
      'Spruce':(.244,.429,.308),'Eave':(.208,.31,.246),
      'Milk paint':(1.709,1.751,1.695),'Gable':(.867,1.165,.949),
      'Red enamel':(.811,.118,.065),'Cedar':(.523,.366,.227),
      'Beam':(.237,.189,.131),'Lichen':(.248,.271,.145)}
STONE={'Slate 1':(.132,.141,.152),'Slate 2':(.169,.178,.186),'Slate 3':(.201,.199,.197),
       'Ironspot':(.957,.467,.265),'Umber':(.713,.313,.167),'Kiln':(.839,.368,.182),
       'Salt':(1.184,.706,.45),'Mortar':(.701,.643,.56),'Soot':(.374,.283,.232),
       'Joint':(.226,.202,.167),'Sandset':(.722,.459,.306),'Cinnamon':(.59,.337,.222)}
SCANS={'WestGate | '+k:('Architecture/'+file+'_base.jpg',list(v))
       for group_,file in ((WOOD,'fine_grained_wood'),(STONE,'concrete_wall_007')) for k,v in group_.items()}
SCANS['Earth | Broom finish']=('Architecture/concrete_wall_007_base.jpg',[1.18,1.153,1.10])


def build(scene):
    col=group(scene,'72 | Main Mall · The Barn and H.R. MacMillan','WestGateMall')
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    tin=Grade(scene)
    def shell(code,uid):
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert ob['uid']==uid
        m=world.inverted()@ob.matrix_world
        return [m@v.co for v in ob.data.vertices]
    B=shell('BARN','VBL10181')
    M=shell('MCML','VBL10060')
    assert abs(B[0].y+628.96)<.005 and abs(M[95].x+102.661)<.005
    col['source']='UBCV buildings 10181 / 10060, entrances 770, 619, 152. Hardscape 692, bed 1867, lawns 1871/1930. UBC Child Care and Applied Animal Biology.'
    r=random.Random(1018110060)
    def g(x,y):return tin(*(world@Vector((x,y,0))).xy)
    def put(f,title,edge=0):
        o=gm.asset(col,'WestGate | '+title,f,edge,np.mean(f.v,axis=0))
        o.parent=frame
        if edge:o.modifiers[0].segments=2
        return o
    def solid(title,p,size,rot=0,axis='Z'):
        o=bpy.data.objects.new('WestGate | '+title,None)
        col.objects.link(o)
        o.parent=frame;o.location=p;o.empty_display_size=.031
        o['collider']='box';o['size_m']=list(size)
        o.rotation_euler=Matrix.Rotation(rot,3,axis).to_euler()
    def use(name,tile=1):
        key='wg_'+name
        gm.materials[key]=bpy.data.materials[name]
        gm.meters[key]=tile
        return key
    def tinted(source,name,tile):
        path='WestGate | '+name
        mat=bpy.data.materials.get(path)
        if mat is None:
            mat=bpy.data.materials[source].copy()
            mat.name=path
            mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            mx.inputs[2].default_value=(*SCANS[path][1],1)
        return use(path,tile)
    def finish(name,colour,rough,metal):
        key='wg_'+name
        mat,bs=gm.basic(key,colour,rough,metal,'WestGate | '+name)
        if rough<.3:bs.inputs['Coat Weight'].default_value=.39
        return key


    fir,fade,spruce,eave,milk,gable,vermilion,cedar,beam,lichen=[tinted('Garden | Cedar',k,2.28) for k in WOOD]
    slate1,slate2,slate3,rust,umber,kiln,salt,mortar,soot,joint,clay,clay2=[tinted('Garden | Coping',k,2.68) for k in STONE]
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


    blue=finish('UBC navy',(.009,.035,.117),.31,.15)
    copper=finish('Burnished bronze',(.196,.131,.071),.365,.54)
    steel=finish('Charcoal',(.046,.055,.064),.411,.631)
    purple=finish('Cycle enamel',(.115,.024,.061),.309,.229)
    gold=finish('Safety band',(.857,.461,.062),.44,.153)
    scarlet=finish('Valve red',(.401,.026,.021),.53,.197)
    pale=finish('Pale shade',(.197,.279,.283),.254,.129)
    def glass():return r.choice([panes[1],panes[0],panes[1],panes[3],panes[4]])
    def letters(body,x,y,z,width,mat):
        t=bpy.data.curves.new('WestGate temporary','FONT')
        t.body=body;t.align_x=t.align_y='CENTER'
        t.space_character=1.06;t.resolution_u=3;t.extrude=.012
        o=bpy.data.objects.new('WestGate temporary',t)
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
        obj=bpy.data.objects.new('WestGate | '+body,mesh)
        col.objects.link(obj);obj.location=(x,y,z);obj.parent=frame



    def box(f,x,y,z,w,d,h,k):f.box((x,y,z),(w,d,h),k)
    def pipe(f,p,q,rad,k=steel,n=8):f.stem(p,q,rad,rad,k,n)
    def beam3(f,p,q,wide,deep,k):
        p,q=Vector(p),Vector(q)
        f.box((p+q)/2,(wide,deep,(q-p).length),k,(q-p).to_track_quat('Z','Y').to_matrix())
    def incline(f,x1,y1,z1,x2,y2,z2,w,depth,k,label):
        a=Vector((x1,y1,z1));b=Vector((x2,y2,z2))
        dx=x2-x1;dy=y2-y1
        assert dx==0 or dy==0
        axis='Y' if dx else 'X'
        tilt=atan2((z1-z2 if dx else z2-z1)*(1 if (dx or dy)>0 else -1),abs(dx or dy))
        rot=Matrix.Rotation(tilt,3,axis)
        size=((b-a).length,w,depth) if dx else (w,(b-a).length,depth)
        c=(a+b)/2+rot@Vector((0,0,-depth*.5))
        if f is not None:f.box(c,size,k,rot)
        solid(label,c,size,tilt,axis)
    metrics=dict(roof_shingles=0,windows=0,paving=0,racks=0,bricks=0,screen_bays=0)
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
    def marker(x,y,z,lines):
        for off in (-.922,.922):box(way,x,y+off,z+.673,.074,.083,1.455,milk)
        box(way,x,y,z+.974,.065,1.794,.756,blue)
        for msg,h,w in lines:letters(msg,x+.044,y,z+h,w,white)
        box(way,x+.037,y,z+.836,.008,1.665,.009,white)
        solid('Marker',(x,y,z+.681),(.116,1.963,1.458))

    # ----- The Barn. East face axis x, north y. Two non-collinear wall runs.
    ridge=B[0].z
    cx=-121.722;cy=-618.295
    north=-607.625;south=-628.97
    sill=94.932
    eaves=98.37
    knee=102.806
    slopes=[(-6.806,98.201),(-4.094,knee),(0.,ridge),(4.094,knee),(6.806,98.201)]
    def peak(x):
        return ridge-(ridge-knee)*abs(x)/4.094 if abs(x)<4.094 else knee-(knee-98.201)*(abs(x)-4.094)/2.712
    # Sunk base, plus a wall cap spanning the real entrance recess.
    box(wall,cx,cy,94.072,12.36,21.35,1.278,stone)
    box(wall,-124.214,cy,96.628,7.483,21.332,3.751,eave)
    box(wall,-118.65,cy,98.098,6.311,21.334,.776,fir)
    for lo,hi,x in [(south,-619.864,-115.206),(-619.864,-618.925,-115.516),(-616.268,north,-115.512)]:
        box(wall,(-120.637+x)/2,(lo+hi)/2,96.245,x+120.637,hi-lo,3.891,eave)
        solid('Barn shell',(-120.572+(x+120.572)/2,(lo+hi)/2,96.447),(x+120.601,hi-lo,5.73))
        n=round((hi-lo)/.181)
        for j in range(n):
            y=lo+(hi-lo)*(j+.5)/n
            box(boards,x+.018,y,96.457,.045,(hi-lo)/n-.005,3.584,r.choice((fir,fade,fir,spruce)))
            box(boards,x+.046,y-(hi-lo)*.5/n,96.476,.032,.033,3.679,r.choice((fir,fade)))
            if j%3==0:box(boards,x+.047,y,94.717,.018,.068,r.uniform(.077,.236),eave)
        for z,h,k in [(94.581,.171,stone),(94.706,.084,milk),(98.144,.191,milk)]:
            box(trim,x+.068,(lo+hi)/2,z,.125,hi-lo,h,k)
    solid('West and centre',(-124.214,cy,96.4),(7.497,21.368,5.845))
    # Recess jambs; the mapped door is 1.54 m behind the exterior siding.
    for sign in (-1,1):
        y=-617.597+sign*1.328
        box(boards,-116.233,y,96.34,1.538,.087,3.042,fir)
        box(trim,-115.475,y,96.325,.157,.173,3.114,milk)
    box(wall,-116.236,-617.597,97.784,1.621,2.642,.139,milk)
    box(wall,-118.804,-617.595,96.322,3.474,2.696,3.697,beam)
    # Keep the door plane visible within the recess.
    box(trim,-117.023,-617.597,96.258,.115,2.53,2.729,milk)
    box(trim,-116.944,-617.597,96.108,.074,1.129,2.352,vermilion)
    for i in (-1,0,1):
        y=-617.597+i*.854
        box(windows,-116.894,y,96.43,.049,.719 if not i else .443,1.112 if not i else 1.781,glass())
        box(windows,-116.932,y,97.419,.059,.784,.239,glass())
        if not i:
            for h in (95.39,95.664):box(trim,-116.885,y,h,.04,.782,.185,vermilion)
        else:
            box(trim,-116.856,y,96.407,.06,.435,.04,milk)
    pipe(metal,(-116.803,-617.121,95.76),(-116.803,-617.121,96.188),.024,zinc)
    for z in (95.78,96.17):pipe(metal,(-116.95,-617.121,z),(-116.803,-617.121,z),.02,zinc)
    solid('Barn door',(-116.992,-617.597,96.289),(.201,2.628,2.78))
    box(way,-115.393,-617.597,97.974,.069,1.464,.311,blue)
    letters('2323  Main Mall',-115.35,-617.597,97.973,1.244,white)
    for y in (-616.034,-619.163):
        box(lights,-115.311,y,97.153,.199,.181,.242,opal)
        for z in (97.03,97.295):box(lights,-115.311,y,z,.232,.226,.044,steel)
    # White-painted small-pane sashes with broad weathered drip boards.
    def sash(x,y,z,w,h,angle,n=3):
        R=Matrix.Rotation(angle,3,'Z')
        def part(f,q,u,v,a,b,c,k):
            f.box(Vector((x,y,z))+R@Vector((q,u,v)),(a,b,c),k,R)
        part(trim,.039,0,0,.084,w+.224,h+.219,milk)
        part(windows,.091,0,0,.042,w,h,glass())
        for j in range(n):
            part(trim,.126,(j+.5-n/2)*w/n,0,.039,.026,h,milk)
        for j in range(n+1):
            part(trim,.118,(j-n/2)*w/n,0,.093,.068,h+.071,milk)
        part(trim,.122,0,.021,.082,w,.064,milk)
        part(trim,.134,0,-h/2-.068,.209,w+.354,.074,milk)
        part(trim,.134,0,h/2+.085,.158,w+.267,.056,gable)
        part(trim,.117,0,-h/2-.126,.102,w+.248,.043,eave)
        metrics['windows']+=n
    for y in (-626.54,-622.628,-614.54,-610.378):
        sash(-115.138 if y<-619.864 else -115.446,y,96.593,2.493,1.506,0)
        sash(-127.986,y,96.543,2.713,1.465,pi)
    for j in range(115):
        box(boards,-127.974,south+(j+.5)*(north-south)/115,96.432,.065,.179,3.772,r.choice((fir,fade,spruce)))
    for x in (-127.966,-115.219):
        for y in (north,south):
            xe=-115.441 if x>-120 and y==north else x
            box(trim,xe,y,96.345,.161,.164,3.914,milk)
            pipe(metal,(xe+(-.082 if x<-120 else .08),y,94.49),(xe+(-.082 if x<-120 else .08),y,98.27),.053,zinc)
    # Board and batten gables with a sealed loft opening over each end.
    for side,y in ((1,north),(-1,south)):
        for j in range(76):
            d=-6.33+(j+.5)*12.66/76
            x=cx+d;z=peak(d)
            box(boards,x,y+side*.045,(98.237+z)/2,.164,.12,z-98.237,r.choice((gable,gable,fade)))
            box(trim,x-.08,y+side*.11,(98.289+z)/2,.029,.041,z-98.324,gable)
        box(trim,cx,y+side*.141,98.248,12.974,.21,.186,milk)
        box(boards,cx,y+side*.161,99.868,3.054,.087,3.048,fade)
        for j in range(-9,10):box(trim,cx+j*.159,y+side*.214,99.884,.032,.024,2.962,gable)
        for dx in (-1.506,0,1.506):box(trim,cx+dx,y+side*.236,99.911,.127,.078,3.113,milk)
        for z in (98.399,101.357):box(trim,cx,y+side*.24,z,3.117,.079,.131,milk)
        sash(cx,y+side*.156,102.203,2.831,.781,side*pi/2,4)
        doorx=-123.555 if side>0 else -124.116
        for j in range(2):
            x=doorx+(j-.5)*1.022
            box(trim,x,y+side*.093,95.931,.987,.103,2.172,milk)
            box(windows,x,y+side*.164,96.133,.787,.053,1.558,glass())
            pipe(metal,(x+.33,y+side*.246,95.667),(x+.33,y+side*.246,96.039),.018,zinc)
        for x,w,n in [(-126.55,1.76,2),(-119.248,4.039,5)]:
            sash(x,y+side*.045,96.29,w,1.562,side*pi/2,n)
        box(wall,doorx,y+side*.61,94.622,3.172,1.104,.482,cast)
        solid('Porch',(doorx,y+side*.61,94.613),(3.191,1.139,.501))
        for j in range(4):
            q=y+side*(1.323+j*.32)
            box(wall,doorx,q,94.452-.075*j,3.162,.346,.551-.142*j,stone)
            box(trim,doorx,q+side*.157,94.716-.146*j,3.174,.053,.032,panel)
        incline(None,doorx,y+side*1.151,94.864,doorx,y+side*2.547,g(doorx,y+side*2.547),3.168,.13,stone,'End steps')
        for dx in (-1.496,1.496):
            x=doorx+dx
            for step in range(8):
                box(trim,x,y+side*(.167+step*.127),95.351,.054,.055,.995,milk)
            box(trim,x,y+side*.62,95.828,.093,1.151,.101,milk)
            for j in (0,1):
                yy=y+side*(1.151+j*1.366)
                box(trim,x,yy,95.367-j*.289,.123,.123,1.116,milk)
                pipe(metal,(x,yy,94.764-j*.572),(x,yy,95.843-j*.572),.025)
            pipe(metal,(x,y+side*1.139,95.869),(x,y+side*2.526,95.271),.031)
    # Gambrel purlins and staggered, overlapping asphalt tabs. Keep ridge
    # height on the surveyed datum, varying only the drip cap and trim.
    for (d1,z1),(d2,z2) in zip(slopes,slopes[1:]):
        length=hypot(z2-z1,d2-d1)
        R=Matrix.Rotation(-atan2(z2-z1,d2-d1),3,'Y')
        p=Vector((cx+d1,cy,z1))
        roof.box(p+R@Vector((length/2,0,-.109)),(length+.018,22.483,.212),slate1,R)
        n=round(length/.245)
        for i in range(n):
            for j in range(41+i%2):
                a=max(0.,j-i%2*.5)*22.47/41-11.235
                b=min(41.,j+1-i%2*.5)*22.47/41-11.235
                x0=i*length/n+.004;x1=(i+1)*length/n-.002
                roof.add([p+R@Vector((u,v,.009 if (u==x1)==(d1>=0) else .002))
                           for u,v in [(x0,a+.003),(x1,a+.003),(x1,b-.003),(x0,b-.003)]],
                         [(0,1,2,3)],r.choice((slate1,slate2,slate2,slate3)))
                metrics['roof_shingles']+=1
        for sign in (-1,1):
            trim.box(p+R@Vector((length/2,sign*11.259,-.103)),(length+.038,.104,.239),milk,R)
            roof.box(p+R@Vector((length/2,sign*11.318,.006)),(length+.051,.043,.058),zinc,R)
    box(roof,cx,cy,ridge+.026,.258,22.616,.106,slate1)
    for side in (-1,1):
        box(trim,cx+side*6.771,cy,98.117,.183,22.583,.205,milk)
        pipe(metal,(cx+side*6.861,south-.567,98.173),(cx+side*6.861,north+.567,98.173),.068,zinc)
        for y in (south+.068,north-.069):
            pipe(metal,(cx+side*6.861,y,98.173),(cx+side*6.246,y,97.774),.058,zinc)
    # Clerestory over the long elevation. Keep it outside the lower ramp.
    for side in (-1,1):
        x=cx+side*5.977
        box(roof,x-side*.761,cy,100.215,1.572,11.122,1.452,eave)
        box(roof,x-side*.772,cy,100.984,1.847,11.48,.159,slate2)
        for j in range(11):
            y=cy+(j-5)*.972
            box(trim,x+side*.041,y,100.237,.106,.968,1.101,milk)
            box(windows,x+side*.116,y,100.237,.054,.873,.976,glass())
            box(trim,x+side*.154,y,100.237,.042,.036,.997,milk)

    # Accessible dog-leg. Centre lines follow 5904; the graded decks and
    # collision surfaces meet at the same three elevations. The adjacent
    # direct approach uses three actual treads over one smooth collider.
    access=Form()
    def deck(name,x0,x1,y0,y1,z,d=.143,k=panel):
        p=((x0+x1)*.5,(y0+y1)*.5,z-d*.5)
        size=(x1-x0,y1-y0,d)
        access.box(p,size,k)
        solid(name,p,size)
    deck('Upper landing',-117.074,-114.806,-618.679,-616.414,sill,.388)
    deck('Turning landing',-115.466,-112.641,-629.502,-628.034,94.679,.327)
    incline(access,-113.4,-617.598,94.452,-113.4,-628.034,94.679,1.479,.225,stone,'Lower ramp')
    incline(access,-114.824,-628.034,94.679,-114.824,-618.679,sill,1.318,.234,panel,'Upper ramp')
    x0=-113.727
    for j in range(3):
        x=x0-(j+.5)*.36
        z=94.452+.16*(j+1)
        box(access,x,-617.54,z-.167,.364,2.176,.334,stone)
        box(trim,x+.17,-617.54,z-.012,.064,2.189,.038,panel)
        for off in (.014,.033):box(metal,x+.106+off,-617.54,z+.002,.008,2.166,.006,steel)
    incline(None,x0,-617.54,94.452,x0-1.08,-617.54,sill,2.172,.181,stone,'Entry steps')
    def guard(x,low,high,z0,z1,infill=True):
        pipe(metal,(x,low,z0+.931),(x,high,z1+.931),.033,steel)
        pipe(metal,(x,low,z0+.671),(x,high,z1+.671),.021,zinc)
        if infill:pipe(metal,(x,low,z0+.125),(x,high,z1+.125),.023,steel)
        count=round((high-low)/1.12)
        for i in range(count+1):
            y=low+(high-low)*i/count;z=z0+(z1-z0)*i/count
            pipe(metal,(x,y,z-.044),(x,y,z+.941),.032,steel)
            pipe(metal,(x,y,z-.009),(x,y,z+.023),.071,zinc)
        if infill:
            for t in np.linspace(0.,1.,count*8+1):
                y=low+(high-low)*t;z=z0+(z1-z0)*t
                pipe(metal,(x,y,z+.119),(x,y,z+.933),.011,steel,6)
        solid('Access guard',(x,(low+high)/2,(z0+z1)/2+.45),(.064,high-low+.042,.964))
    guard(-112.688,-629.426,-619.007,94.679,94.488)
    guard(-114.139,-627.991,-618.734,94.679,sill,False)
    for x in (-115.404,-114.09,-112.688):
        pipe(metal,(x,-629.444,94.673),(x,-629.444,95.611),.032)
    for z in (94.817,95.348,95.61):pipe(metal,(-115.425,-629.444,z),(-112.677,-629.444,z),.027)
    solid('South guard',(-114.05,-629.458,95.109),(2.801,.061,1.023))
    for y in (-618.71,-616.386):
        pipe(metal,(-113.559,y,95.406),(-114.919,y,95.901),.031)
        for x,z in ((-113.712,94.457),(-114.872,94.925)):
            pipe(metal,(x,y,z-.159),(x,y,z+.96),.03)
    pipe(metal,(-114.886,-616.386,95.891),(-115.512,-616.386,95.891),.033)
    # Light exposed aggregate path and a triangular sliver around surveyed
    # bed 1867. Leave the slightly irregular lawn perimeter visible.
    pavement(-109.022,-92.842,-613.151,-610.142,11,2,-7.084)
    pavement(-115.316,-109.097,-612.249,-607.78,4,3)
    pavement(-112.589,-110.965,-614.304,-612.249,1,2)
    pavement(-115.312,-109.801,-616.271,-614.304,4,1)
    pavement(-112.616,-109.801,-629.494,-616.271,2,9)
    pavement(-113.612,-112.616,-617.553,-616.271,1,1)
    marker(-108.998,-616.041,g(-108.998,-616.041),
           [('Owl at the Barn',1.182,1.488),('UBC Child Care',.973,1.321),('2323 Main Mall',.721,.984)])
    # Rain-stained wood bed with edge beads and pegged corners.
    for z in (94.346,94.479,94.613):
        for y in (-614.178,-612.438):box(site,-114.079,y,z,2.618,.12,.128,cedar)
        for x in (-115.371,-112.772):box(site,x,-613.305,z,.134,1.882,.127,cedar)
    for x in (-115.398,-112.731):
        for y in (-614.181,-612.413):
            box(site,x,y,94.449,.148,.162,.546,beam)
            for z in (94.35,94.61):pipe(metal,(x+.04,y,z),(x+.093,y,z),.015,zinc)
    box(site,-114.074,-613.283,94.414,2.47,1.625,.375,soot)
    solid('Raised bed',(-114.083,-613.293,94.495),(2.786,1.927,.456))
    put(wall,'Barn · cedar core and terraces')
    put(boards,'Barn · battens and faded paint',.002)
    put(roof,'Barn · shingles and clerestories')
    put(windows,'Barn · painted sash glazing')
    put(trim,'Barn · white joinery and partitions',.002)
    put(access,'Barn · entry and return ramp')

    # ----- H. R. MacMillan. Retain the tall survey mesh on every elevation.
    # The existing study's east silhouette lies 122 mm beyond the base.
    faces=Form();bond=Form();lintels=Form();glasswall=Form();entries=Form()
    pergola=Form();court=Form();steps=Form();cobbles=Form()
    top=M[95].z
    def brickface(x,y,distance,z0,z1,angle=0,close=True):
        # x,y are the mortar plane and the south end in east-facing space.
        # The material projection follows the cardinal wall axes in metres.
        R=Matrix.Rotation(angle,3,'Z')
        O=Vector((x,y,0))
        faces.box(O+R@Vector((-.102,distance/2,(z0+z1)/2)),(.204,distance,z1-z0),mortar,R)
        pitch=.091 if close else .106
        courses=round((z1-z0)/pitch)
        h=(z1-z0)/courses
        n=round(distance/(.254 if close else .282))
        dx=distance/n
        for row in range(courses):
            z=z0+h*row
            for i in range(n+row%2):
                start=(i-(row%2)*.5)*dx
                u=max(0.,start)+.0048;v=min(distance,start+dx)-.0048
                # Dark iron-rich patches, mortar efflorescence along edges
                # and irregular washed bands directly below the parapet.
                a=.5+.24*sin(u*3.31+.97*z)+.26*cos(z*1.64-.61*u)
                d=min(u,distance-v)
                near=min(z-z0,z1-z)
                k=r.choice((rust,rust,kiln,kiln,umber,kiln))
                if d<.47 and r.random()<.235+a*.38:k=salt
                if near<.199 and a>.57:k=umber
                if z1-z<.125+a**4*1.43 and r.random()<.36:k=soot
                if z<94.064 and r.random()<.5:k=soot
                q=r.uniform(.0058,.009)
                bond.add([O+R@Vector((q,b,t)) for b,t in ((u,z+.004),(v,z+.004),(v,z+h-.004),(u,z+h-.004))],
                         [(0,1,2,3)],k)
                metrics['bricks']+=1
    def pierwall(x,y,w,angle=0,close=True):
        R=Matrix.Rotation(angle,3,'Z')
        O=Vector((x,y,0))
        grid=[92.54,95.17,100.25,105.33,110.41,top+.069]
        for z,b in zip(grid,grid[1:]):
            brickface(x,y,w,z,b-.221,angle,close)
            lintels.box(O+R@Vector((-.062,w/2,b-.113)),(.185,w+.024,.239),stone,R)
    # South corner facing the covered court. Exposed returns of the long
    # laboratory wing, with light slab lines left legible through the brick.
    pierwall(-111.714,-726.67,9.348,-pi/2)
    pierwall(-121.642,-716.068,8.301,-pi/2,False)
    pierwall(-113.303,-726.455,10.54,0,False)
    # The tall east lab wing seen behind the trees on Main Mall.
    a=-726.67;b=-677.69
    x=-102.409
    n=24;pitch=(b-a)/n
    box(faces,-102.522,(a+b)/2,103.061,.292,b-a,20.691,joint)
    solid('MCML east',(-102.395,(a+b)/2,96.),(.546,b-a,6.39))
    for i in range(n):
        u=a+i*pitch;v=u+pitch/2
        # Deep brick fins cast oblique shadow across each ribbon.
        brickface(-102.066,u-.157,.314,93.427,top-.089,0,False)
        box(faces,-102.371,u,103.407,.457,.292,19.652,rust)
        box(lintels,-102.268,u,top+.042,.726,.377,.226,stone)
        for level,z in enumerate((95.17,100.25,105.33)):
            h=5.08
            metrics['screen_bays']+=1
            for sg in (-1,1):
                q=v+sg*pitch*.208
                box(glasswall,x+.041,q,z+2.315,.094,pitch*.422,2.847,glass())
                box(lintels,x+.092,q,z+3.046,.084,pitch*.419,.059,copper)
            for off in (-pitch*.441,0,pitch*.441):
                box(lintels,x+.115,v+off,z+2.371,.094,.066,3.034,copper)
            for dz,hh in ((.425,.858),(4.387,1.293)):
                box(faces,x+.091,v,z+dz,.136,pitch-.299,hh,r.choice((rust,kiln,umber)))
            box(lintels,x+.156,v,z+.869,.256,pitch-.21,.094,stone)
            box(lintels,x+.247,u,z-.085,.284,.35,.185,stone)
        box(glasswall,x+.064,v,94.485,.114,pitch-.261,1.203,panes[1])
        box(faces,x+.058,v,111.838,.159,pitch-.184,2.765,umber)
    brickface(-102.074,b-.298,.319,93.442,top-.126,0,False)
    box(lintels,-102.373,(a+b)/2,top+.012,.813,b-a+.35,.238,stone)
    for z in (95.064,100.147,105.24,110.32):
        box(lintels,-102.301,(a+b)/2,z,.218,b-a,.199,stone)
    # Narrow east entrance in the two offset full-height blades. GIS 152 is
    # inset 68 cm behind the face of the masonry at the street.
    pierwall(-109.362,-743.712,11.85,pi/2)
    pierwall(-121.078,-743.963,1.596,0)
    pierwall(-121.115,-742.37,3.878,pi/2)
    pierwall(-109.266,-746.972,.455,0)
    pierwall(-110.901,-749.408,1.997,0)
    pierwall(-112.056,-758.713,9.667,0,False)
    # Both the new glass and its transoms sit in front of the old frame.
    ax=-109.245;uy=-745.475
    for sign in (-1,1):
        y=uy+sign*1.516
        box(faces,-109.572,y,104.052,2.977,.312,21.048,rust)
        brickface(-108.073,y-.159,.318,93.634,114.519)
        brickface(-108.072 if sign>0 else -111.068,y+sign*.172,2.996,93.599,114.521,sign*pi/2)
        box(lintels,-109.557,y,114.558,3.147,.419,.212,stone)
        for z in (95.09,100.174,105.261,110.36):
            box(lintels,-109.547,y,z,3.078,.392,.187,stone)
        solid('MCML brick cheek',(-109.569,y,96.517),(3.113,.346,6.135))
    box(faces,ax-.094,uy,103.542,.191,2.843,19.782,steel)
    for lo,hi in ((96.165,99.55),(100.332,104.618),(105.457,109.703),(110.592,111.74)):
        for j in (-1,0,1):
            box(glasswall,ax+.062,uy+j*.902,(lo+hi)/2,.126,.887,hi-lo,r.choice((pale,panes[1],panes[2])))
        for j in (-1.5,-.5,.5,1.5):
            box(lintels,ax+.128,uy+j*.902,(lo+hi)/2,.132,.064,hi-lo+.049,copper)
    for h in (99.875,105.018,110.127):
        box(lintels,ax+.038,uy,h,.224,2.851,.721,copper)
        box(glasswall,ax+.186,uy,h,.071,2.519,.477,pale)
    brickface(ax+.166,uy-1.449,2.898,111.741,top+.033)
    box(lintels,ax+.047,uy,top+.03,.596,2.952,.177,stone)
    letters('H.R. MacMillan',ax+.227,uy,97.202,1.694,white)
    letters('Building',ax+.227,uy,96.918,1.027,white)
    letters('2357  Main Mall',ax+.227,uy,96.602,1.722,white)
    def pair(label,x,y,z,safety=False):
        box(entries,x,y,z+1.225,.124,2.782,2.462,steel)
        for sg in (-1,1):
            q=y+sg*.526
            box(entries,x+.085,q,z+1.202,.088,.956,2.201,panes[3])
            box(entries,x+.097,y+sg*1.214,z+1.177,.098,.269,2.184,glass())
            for off in (-.477,.477):box(entries,x+.153,q+off,z+1.201,.092,.074,2.372,copper)
            for h,rise in ((.132,.199),(.941,.081),(2.339,.122)):
                box(entries,x+.153,q,z+h,.098,.977,rise,copper)
            if safety:
                box(entries,x+.166,q,z+1.136,.067,.876,.293,gold)
                for h in (1.112,1.181):box(entries,x+.207,q,z+h,.018,.456,.019,dark)
            for h in (.615,1.064):
                pipe(metal,(x+.163,q-sg*.373,z+h),(x+.253,q-sg*.373,z+h),.017,copper)
            pipe(metal,(x+.255,q-sg*.373,z+.581),(x+.255,q-sg*.373,z+1.103),.021,copper)
        box(entries,x+.101,y,z+.012,.25,2.927,.047,zinc)
        solid(label,(x+.078,y,z+1.237),(.237,2.824,2.496))
    pair('MCML street doors',ax,uy,93.746,True)
    marker(-107.531,-749.643,g(-107.531,-749.643),
           [('H.R. MacMillan',1.185,1.412),('Building',.992,.748),('2357 Main Mall',.702,1.078)])
    # Main forecourt as seen through the pergola. Repeat the vertical lab
    # screen around the east-facing opening and interleave darker mullions.
    def courtyard(x,lo,hi,n):
        width=(hi-lo)/n
        box(faces,x-.116,(lo+hi)/2,103.53,.244,hi-lo,19.81,dark)
        for i in range(n):
            y=lo+(i+.5)*width
            for j in range(3):
                z=95.26+j*5.17
                box(glasswall,x+.055,y,z+2.16,.09,width-.085,4.117,glass())
                box(lintels,x+.092,y,z+2.931,.127,width,.063,copper)
                box(lintels,x+.102,y,z+4.654,.149,width,.793,rust)
            if i:
                box(faces,x+.198,y-width/2,104.161,.458,.289,17.957,rust)
            box(faces,x+.04,y,111.962,.151,width-.022,2.81,umber)
        box(lintels,x+.145,(lo+hi)/2,top+.095,.612,hi-lo+.212,.183,stone)
    courtyard(-158.764,-737.22,-717.301,10)
    courtyard(-161.603,-717.522,-707.436,5)
    # The old panel above Main 619 is enclosed by the new dark fascia.
    for y in (-735.864,-732.507,-729.15):
        z=g(-158.659,y)
        pair('MCML court doors',-158.618,y,z+.011)
    box(entries,-158.208,-732.51,97.713,1.337,9.809,.354,steel)
    box(entries,-157.558,-732.51,97.901,.085,9.882,.066,zinc)
    solid('MCML court wall',(-158.823,-727.266,97.015),(.431,19.918,6.453))
    # Brick piers and deep, water-stained timber ties across the court mouth.
    posts=(-740.547,-735.224,-730.132,-725.912)
    for x in (-123.896,-118.953):
        for y in posts:
            h=g(x,y)
            box(pergola,x,y,(h+98.726)/2,.534,.51,98.811-h,umber)
            brickface(x+.29,y-.279,.558,h-.037,98.806)
            brickface(x-.292,y+.279,.558,h-.037,98.806,pi)
            for sg in (-1,1):
                brickface(x+.287*sg,y+.294*sg,.574,h-.037,98.806,pi/2*sg)
            box(pergola,x,y,98.838,.654,.646,.162,stone)
            box(pergola,x,y,h+.086,.602,.607,.245,soot)
            solid('Pergola post',(x,y,(h+98.784)/2),(.599,.612,98.911-h))
            box(lights,x+.307,y,96.675,.094,.112,.141,dark)
            box(lights,x+.362,y,96.691,.033,.073,.078,opal)
        for j in range(6):
            box(pergola,x,-733.222,97.443+j*.136,.396,18.211,.134,r.choice((beam,beam,lichen)))
        box(pergola,x,-733.222,97.433,.407,18.184,.139,beam)
    for j in range(46):
        y=-742.208+j*.389
        box(pergola,-121.43,y,98.272,6.250,.141,.331,r.choice((beam,beam,cedar)))
        for x in (-118.317,-124.54):box(pergola,x,y,98.286,.084,.157,.297,lichen)
    box(way,-118.73,-732.638,97.746,.083,2.203,.341,blue)
    letters('2357  Main Mall',-118.669,-732.638,97.745,1.922,white)
    # 8 broad risers transition to the high court. The bypass follows
    # mapped ramp 2268, the steps use one continuous walker surface.
    sx=-132.231;sy=-729.527;sw=11.304;run=.434
    rise=.145;bottom=93.985;landing=bottom+8*rise
    for j in range(8):
        x=sx-(j+.5)*run
        h=bottom+(j+1)*rise
        box(steps,x,sy,(h+93.779)/2,run+.003,sw,h-93.779,stone)
        box(steps,x+run/2-.018,sy,h-.019,.077,sw+.022,.048,panel)
        for dy in (-sw/2+.383,sw/2-.383):
            box(steps,x,sy+dy,h+.003,run-.039,.019,.011,zinc)
    top_x=sx-8*run
    incline(None,sx,sy,bottom,top_x,sy,landing,sw,.124,stone,'Court stairs')
    access=Form()
    deck('Court landing',-141.06,top_x,sy-sw/2,sy+sw/2,landing,.971,panel)
    incline(steps,-141.06,sy,landing,-146.536,sy,95.284,sw,.498,stone,'Upper court')
    for y in (sy-sw/2-.097,sy+sw/2+.097):
        bar_top=landing+.255
        for x1,x2,z1,z2 in [(sx,top_x,bottom,landing),(top_x,-141.06,landing,landing),(-141.06,-146.49,landing,95.284)]:
            for h,thick in ((.94,.026),(.672,.019)):
                pipe(metal,(x1,y,z1+h),(x2,y,z2+h),thick,zinc)
            for t in np.linspace(0.,1.,5):
                xx=x1+t*(x2-x1);zz=z1+t*(z2-z1)
                pipe(metal,(xx,y,zz-.667),(xx,y,zz+.941),.025,zinc)
            high=bar_top if x1!=sx else landing+.096
            box(steps,(x1+x2)/2,y,(high+93.891)/2,abs(x2-x1),.176,high-93.891,stone)
            solid('Stair cheek',((x1+x2)/2,y,(high+93.897)/2),(abs(x1-x2),.185,high-93.897))
    put(access,'MacMillan · upper landing')

    # West-facing court return. Equal openings set behind deep rust piers.
    for j in range(14):
        x=-151.971+(j+.5)*1.921
        box(faces,x,-739.669,103.551,1.936,.157,19.60,umber)
        box(faces,x-.857,-739.512,103.482,.271,.506,19.796,kiln)
        for z in (95.16,100.18,105.32):
            box(glasswall,x,-739.516,z+2.416,1.632,.173,2.937,glass())
            box(lintels,x,-739.378,z+2.782,1.719,.117,.064,copper)
            box(lintels,x,-739.414,z+.819,1.693,.217,.186,stone)
    put(faces,'MacMillan · corner fins')
    put(bond,'MacMillan · ironspot brick and bloom')
    put(lintels,'MacMillan · reveals and cast bands')
    put(glasswall,'MacMillan · glass stair and lab windows')
    put(entries,'MacMillan · doors and head flashings',.002)
    put(pergola,'MacMillan · pergola')
    put(steps,'MacMillan · court steps')

    # Warm pavers lead into the pergola and give way to the existing court.
    pavement(-102.171,-92.802,-739.212,-733.281,5,3)
    pavement(-106.521,-102.171,-747.668,-739.212,2,4)
    pavement(-109.275,-106.521,-743.771,-739.212,2,2)
    pavement(-108.044,-106.521,-747.557,-743.771,1,2)
    pavement(-113.024,-102.171,-739.212,-726.745,6,7)
    pavement(-123.959,-109.275,-742.244,-739.212,8,2)
    pavement(-131.958,-124.627,-736.624,-724.582,5,8)
    for i in range(62):
        y=-739.184+i*.204
        for j in range(36+i%2):
            a=max(0,j-.5*(i%2))*.3217
            b=min(36,j+1-.5*(i%2))*.3217
            x=-124.611
            q=[(x+a+.0035,y+.004),(x+b-.0035,y+.004),(x+b-.0035,y+.20),(x+a+.0035,y+.20)]
            z=r.uniform(.011,.015)
            v=[(xx,yy,g(xx,yy)+z) for xx,yy in q]
            cobbles.add(v+[(xx,yy,h-.026) for xx,yy,h in v],
                     [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],r.choice((clay,clay,clay2,mortar)))
            metrics['paving']+=1
    put(cobbles,'MacMillan · court pavers')
    # Two distinct bike rows visible in the Land and Food Systems photos.
    for x0,y,num,colour in [(-110.88,-742.364,4,purple),(-105.522,-727.273,11,zinc)]:
        for j in range(num):
            x=x0-j*.717;z=g(x,y)
            pts=[(x,y-.378,z-.037),(x,y-.378,z+.502)]
            pts.extend((x,y-.378*cos(q*pi/12),z+.502+.383*sin(q*pi/12)) for q in range(1,13))
            pts.append((x,y+.378,z-.038))
            for a,b in zip(pts,pts[1:]):pipe(metal,a,b,.029,colour)
            for off in (-.378,.378):pipe(metal,(x,y+off,z-.043),(x,y+off,z+.05),.072,steel)
            solid('Bike stand',(x,y,z+.437),(.081,.847,.903))
            metrics['racks']+=1
    # A small public fixture at the corner of the landscaped verge.
    x=-101.732;y=-750.374;z=g(x,y)
    for z0,z1,h,k in [(0,.083,.173,steel),(.05,.776,.11,scarlet),(.639,.736,.142,scarlet),(.752,.861,.091,scarlet)]:
        pipe(site,(x,y,z+z0),(x,y,z+z1),h,k,14)
    pipe(site,(x,y-.196,z+.496),(x,y+.191,z+.496),.081,scarlet,12)
    solid('Hydrant',(x,y,z+.441),(.313,.409,.892))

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
            if i%19==0:pipe(site,p,p+Vector((0,0,height)),.006,beam,5)
            leaf(p+Vector((0,0,height)),ang+r.uniform(-1.7,1.7),r.uniform(.076,.209),tone)
    for xx in (-114.912,-114.079,-113.239):
        shrub(xx,-613.41,94.561,.51,.886,645)
    for xx in (-131.681,-130.56,-129.64,-128.764,-127.724,-126.541):
        yy=-738.265
        shrub(xx,yy,g(xx,yy)-.038,.81,1.379,637)
    for j in range(7):
        x=-108.867;y=-749.785-j*.826
        shrub(x,y,g(x,y)-.024,.659,.799,419)
    for i in range(19):
        y=-683.644-1.822*i
        x=-101.218
        shrub(x,y,g(x,y)-.022,.835,.774,251)
    # Mature climbing vines on the north side of the historic entry beams.
    for phase in (0.,.63,1.4):
        prev=None
        for i in range(26):
            h=93.834+.176*i
            p=Vector((-118.619+.202*sin(i*.364+phase),-729.728+.199*cos(i*.53+phase),h))
            if prev is not None:pipe(site,prev,p,.046-.0013*i,beam,7)
            prev=p
            for j in range(3 if i>11 else 1):
                leaf(p,r.uniform(0,tau),r.uniform(.112,.22),np.array([.052,.112,.018]))
    for _ in range(1153):
        x=r.uniform(-124.38,-118.462);y=r.uniform(-731.385,-724.617)
        leaf(Vector((x,y,r.uniform(98.193,98.501))),r.uniform(0,tau),r.uniform(.071,.159),np.array([.037,.078,.012]))
    o=_mesh(col,frame,'WestGate planting',np.asarray(v),np.asarray(f,'i'),'Wells | Summer foliage',{'Patina':np.asarray(c)})
    o.name=o.data.name='WestGate | Entry planting and wisteria'

    put(paving,'Approaches · cast panels')
    put(metal,'Weathered site metal and guards')
    put(way,'Wayfinding')
    put(lights,'Barn · weather lamps')
    put(site,'Planters and site fittings')
    for name,x,y,x1,y1,z,lens in [('WestGateFront',-100.451,-615.567,-115.481,-617.839,98.20,20.36),
                                 ('WestGatePath',-110.617,-626.213,-115.599,-617.161,96.955,20.11),
                                 ('MacMillanFront',-95.87,-737.436,-109.358,-743.971,98.947,19.7)]:
        camera(col,name,(x,y,g(x,y)+1.648),(x1,y1,z),lens).parent=frame
    return dict(uids=['VBL10181','VBL10060'],cameras=['WestGateFront','WestGatePath','MacMillanFront'],
                boxes=sum(o.get('collider')=='box' for o in col.objects),
                meshes=sum(o.type=='MESH' for o in col.objects),**metrics)
