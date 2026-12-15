"""Ponderosa Commons East, VBL10311. Audain Art Centre and Spruce House.

Reconstruct each 2026 subbuilding separately. UBC's structure archive and
HRDEM distinguish the two roof heights. Ground routes 6723 to 6727 cross
inside the nominal tower outline beneath a steeply cut soffit.
"""
from math import pi, cos, sin
import random

import bpy
from mathutils import Vector, Matrix
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
import Audain_Glass
import Spruce_Passage
from Maquette import Form
from WestStudies_CIRS import span, prism


VIEWS = ('AudainUniversity','AudainWest','AudainSouth')
AUD = [(-209.903,-303.409),(-253.199,-303.435),(-253.212,-331.969),
       (-238.761,-331.950),(-238.770,-316.388),(-209.586,-316.382),
       (-209.580,-307.574),(-209.907,-307.571)]
SPR = [(-253.212,-331.969),(-253.219,-346.787),(-219.130,-346.840),
       (-219.122,-340.166),(-220.309,-340.170),(-220.309,-338.677),
       (-219.217,-338.678),(-219.223,-331.940),(-238.761,-331.950)]
SCANS = {'Audain | '+name: ('Architecture/'+file+'_base.jpg',list(rgb))
         for file,palette in [
             ('concrete_wall_007',{'Porcelain':(1.841,1.866,1.87),'Warm':(1.691,1.679,1.634),
                                   'Cool':(1.576,1.651,1.701),'Graphite':(.31,.335,.369),
                                   'Ice':(1.763,1.802,1.871),'Cement':(1.288,1.266,1.183),
                                   'Paving':(1.213,1.244,1.287),'Gravel':(.921,.913,.867)}),
             ('fine_grained_wood',{'Cedar':(2.848,1.242,.559),'Fir':(2.541,1.022,.402)})]
         for name,rgb in palette.items()}


def palette(prefix):
    def use(label,scale=1.):
        key = prefix+'_'+label
        gm.materials[key] = bpy.data.materials[label]
        gm.meters[key] = scale
        return key

    def tint(name):
        label = 'Audain | '+name
        source,rgb = SCANS[label]
        wood = 'wood' in source
        if not bpy.data.materials.get(label):
            m = bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
            m.name = label
            node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                        and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
            node.inputs[2].default_value = (*rgb,1)
        return use(label,2.192 if wood else 3.466)

    def coat(name,rgb,rough=.334,metal=.186):
        label = 'Audain | '+name
        if not bpy.data.materials.get(label):
            gm.basic(prefix+'_'+name,rgb,rough,metal,label)
        return use(label)

    white = [tint(n) for n in ('Porcelain','Warm','Cool','Ice')]
    blue = [coat('Glass '+str(i),rgb,.203,.415) for i,rgb in enumerate(
        [(.043,.093,.159),(.078,.169,.204),(.121,.215,.27),(.062,.136,.224),
         (.106,.177,.202),(.045,.086,.125)])]
    bright = [coat('Frit '+str(i),rgb,.241) for i,rgb in enumerate([
        (.042,.358,.282),(.945,.589,.053),(.125,.102,.342),(.237,.73,.723),
        (.721,.437,.496),(.538,.041,.093),(.464,.766,.912),(.785,.797,.729)])]
    other = [tint(k) for k in ('Graphite','Cement','Paving','Gravel','Cedar','Fir')]
    return (white,blue,bright,*other,use('Garden | Aluminium'),use('IBLC | Shadow'),
            coat('Mullions',(.035,.052,.061),.321,.446),
            coat('Letters',(.803,.812,.788),.354,.136),
            coat('Campus blue',(.009,.026,.098),.356,.141))


def letters(form,col,w,body,d,u,z,width,mat):
    curve = bpy.data.curves.new('Ponderosa type','FONT')
    curve.body = body
    curve.align_x = curve.align_y = 'CENTER'
    curve.space_character = 1.046
    curve.resolution_u = 3
    curve.extrude = .024
    source = bpy.data.objects.new('Ponderosa type',curve)
    col.objects.link(source)
    try:
        me = bpy.data.meshes.new_from_object(source.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        try:
            scale = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
            vs = [w.p(d+v.co.z*scale,u+v.co.x*scale,z+v.co.y*scale) for v in me.vertices]
            form.add(vs,[tuple(t.vertices) for t in me.loop_triangles if t.area>1.e-11],mat)
        finally:
            bpy.data.meshes.remove(me)
    finally:
        bpy.data.objects.remove(source,do_unlink=True)
        bpy.data.curves.remove(curve)


def build(scene):
    shell, = [o for o in scene.objects if o.name.startswith('BLD_PCE_')]
    assert shell['uid']=='VBL10311'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Audain Art Centre and Spruce House','AudainMall')
    col['source'] = 'VBL10311, VSBL10072, VSBL10094, UBC DP11020, HRDEM, KPMB, hcma and UBC Studios'
    rng = random.Random(10311)
    white,blue,frit,grey,cast,pave,gravel,cedar,fir,al,black,frame_m,letter,navy = palette('audain')
    hull,columns,slabs,panes,colours,tower,window,edge,canopy,door,sign,plant = [
        Form() for _ in range(12)]
    entrances = {}
    counts = dict(precast=0,art_glass=0,frit=0,roof_fans=0)
    north,west,court,back = [span(AUD[i],AUD[i+1]) for i in (0,1,3,4)]
    tw = span(SPR[0],SPR[1])
    south = span(SPR[1],SPR[2])
    tn = span(SPR[7],SPR[0])

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def panels(w,l,r,z,h,n,blocks,offset=.058):
        for j in range(n):
            u,v = l+(r-l)*j/n,l+(r-l)*(j+1)/n
            w.box(tower,offset,(u+v)/2,(z+h)/2,.159,v-u-.018,h-z-.018,rng.choice(blocks))
            counts['precast'] += 1

    def entrance(w,x,y,row,title,pair):
        u = (Vector((x,y))-w.start).dot(w.axis)
        pt = w.p(.227,u,0)
        z = grade(*pt.xy)+.034
        entrances[str(row)] = [round(c,3) for c in (pt.x,pt.y,z)]
        count = 2 if pair else 1
        for j in range(count):
            c = u+(j+.5-count/2)*1.026
            w.sheet(door,.191,c-.501,c+.501,z,z+2.549,blue[0])
            for y0 in (c-.481,c+.481):
                w.box(door,.231,y0,z+1.271,.101,.065,2.554,frame_m)
            for zz,rise in ((.103,.186),(1.028,.045),(2.508,.09)):
                w.box(door,.237,c,z+zz,.097,1.008,rise,frame_m)
            pull = c+(.348 if not j else -.348)
            door.stem(w.p(.354,pull,z+.736),w.p(.354,pull,z+1.657),.019,.019,al,10)
            for zz in (.831,1.568):
                w.box(door,.301,pull,z+zz,.123,.035,.032,al)
        w.box(door,.197,u,z+2.583,.214,count*1.026+.111,.127,frame_m)
        w.box(door,.217,u,z+.029,.418,count*1.026+.083,.045,al)
        if title:
            w.box(sign,.21,u,z+2.831,.104,1.572,.364,navy)
            letters(sign,col,w,title,.267,u,z+2.832,1.419,letter)

    prism(hull,AUD,82.81,103.876,grey)
    prism(plant,AUD,103.872,103.931,gravel)
    for a,b in zip(AUD,AUD[1:]+AUD[:1]):
        w = span(a,b)
        w.box(edge,.028,w.span/2,104.024,.253,w.span,.339,grey)
        w.box(edge,.034,w.span/2,104.202,.281,w.span,.056,al)

    # University Boulevard. The coloured strips alternate with slim operable
    # lights in a black four-storey curtain wall. The top fascia is dark blue.
    distribution = [(6,1,0,3,2,4,1,5,2,3,0,7,2),
                    (1,4,6,3,2,0,1,5,6,3,7,3,0),
                    (3,1,4,7,6,0,1,2,5,4,1,6,0),
                    (2,6,5,3,3,2,4,6,0,2,1,0,7)]
    levels = Audain_Glass.STOREYS

    def curtain(w,count,art):
        for floor,(z,h) in enumerate(zip(levels,levels[1:])):
            for j in range(count):
                u,v = j*w.span/count,(j+1)*w.span/count
                frac = .241 if art else .166
                slim = .439 if art else .314
                side = u+frac*(v-u)
                cuts = [u,side,side+slim,v]
                if not floor:
                    cuts = [u,(u+v)/2,v]
                for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
                    if art and k==1 and floor and ((floor+j)%3!=0 or floor==4):
                        mat = frit[distribution[floor-1][j%13]]
                        colours.add([w.p(.081,y,H) for y,H in ((a,z),(b,z),(b,h),(a,h))],
                                    [(0,1,2,3)],mat)
                        counts['frit'] += 1
                    else:
                        w.sheet(panes,.072,a,b,z,h,blue[0] if floor==4 else rng.choice(blue[1:5]))
                        if floor in (1,2,3) and k==1:
                            for H in (z+.682,h-.764):
                                w.box(edge,.116,(a+b)/2,H,.071,b-a,.046,frame_m)
                            if (j+floor)%4==1:
                                panes.add([w.p(d,y,H) for d,y,H in (
                                    (.338,a,z+.69),(.338,b,z+.69),(.124,b,h-.76),(.124,a,h-.76))],
                                          [(0,1,2,3)],blue[5])
                    w.box(edge,.096,a,(h+z)/2,.146,.054,h-z,frame_m)
                    counts['art_glass'] += 1
            w.box(edge,.098,w.span/2,z,.186,w.span,.087,frame_m)
            if 1<floor<4:
                w.sheet(panes,.086,.014,w.span-.012,z,z+.511,blue[1])
                w.box(edge,.115,w.span/2,z+.524,.157,w.span,.082,frame_m)
        w.box(edge,.109,w.span/2,104.064,.171,w.span,.116,frame_m)

    curtain(north,13,True)
    curtain(west,9,False)
    curtain(span(AUD[5],AUD[6]),3,False)
    curtain(span(AUD[7],AUD[0]),1,False)
    # White vertical fins and clear entrance skirt along West Mall.
    for k in range(32):
        u = (k+.38)*west.span/32
        west.box(edge,.344,u,96.957,.472,.061,13.361,white[k%4])
    for w in (north,west):
        for k in range(round(w.span/3.752)):
            u = (k+.5)*w.span/round(w.span/3.752)
            w.box(slabs,.03,u,85.521,.105,w.span/round(w.span/3.752),1.127,cast)
    for w in (court,back):
        for j in range(round(w.span/4.123)):
            u = (j+.5)*w.span/round(w.span/4.123)
            width = w.span/round(w.span/4.123)
            w.box(slabs,.037,u,92.292,.112,width-.012,4.187,cast)
            w.sheet(panes,.123,u-width/2,u+width/2,90.572,94.299,rng.choice(blue))
            for y in (u-width/2,u,u+width/2):
                w.box(edge,.148,y,92.44,.121,.059,3.804,frame_m)
            for i in range(2):
                z = 94.262+i*4.431
                u0 = u+(.651 if (j+i)%2 else -.651)
                w.box(tower,.062,u,z+2.205,.194,width-.011,4.396,white[j%4])
                w.sheet(panes,.169,u0-.611,u0+.611,z+.357,z+4.071,rng.choice(blue))
                w.box(edge,.203,u0,z+3.184,.111,1.235,.085,frame_m)
        w.box(slabs,.069,w.span/2,103.602,.181,w.span,1.012,cast)

    # Retain the tower footprint overhead. The inclined bottom rises from
    # West Mall to the art court. No full-height wall across route 6723.
    door_x = -238.761
    core = [SPR[0],(-253.216,-340.226),(door_x,-340.219),SPR[8]]
    prism(hull,core,83.136,97.992,cast)
    prism(hull,SPR,97.102,139.579,grey)
    for a,b,z,h in [(-253.217,-246.092,89.534,89.534),(-246.092,-232.747,89.534,97.104)]:
        pts = [(x,y,H) for x,H in ((a,z),(b,h)) for y in (-346.795,-331.964)]
        hull.add(pts+[(x,y,97.314) for x,y,H in pts],
                 [(0,1,3,2),(4,6,7,5),(0,2,6,4),(2,3,7,6),(3,1,5,7),(1,0,4,5)],grey)
        for j in range(16):
            x,X = a+(b-a)*j/16,a+(b-a)*(j+1)/16
            Z,H = z+(h-z)*j/16,z+(h-z)*(j+1)/16
            slabs.add([(x,-346.795,Z-.032),(x,-331.966,Z-.032),
                       (X,-331.966,H-.032),(X,-346.795,H-.032)],[(0,1,2,3)],al)
    for x in (-244.514,-237.156,-230.589,-222.349):
        for y in (-345.953,-332.695):
            if y>-340 and x<-238.76:
                continue
            high = 89.534+max(0,min(1,(x+246.092)/13.345))*7.57
            columns.box((x,y,(84.17+high)/2),(.626,.656,high-84.17),white[0])
    # 11 primary bays in each long elevation. The observed staggered narrow
    # side lights are additional to those shown on the preliminary elevation.
    for i,w in enumerate((south,tn)):
        for j in range(11):
            u,v = w.span*j/11,w.span*(j+1)/11
            for k in range(7):
                z = 97.12+6.063*k
                h = z+6.063
                left = (k+i)%2
                widths = [.197,.362,.202,.239] if left else [.314,.16,.337,.189]
                start = u
                for m,ratio in enumerate(widths):
                    end = start+(v-u)*ratio
                    if m%2==0:
                        panels(w,start,end,z,h,1,white,.097 if m==0 else .137)
                    else:
                        for level in range(2):
                            lo = z+3.0315*level
                            w.sheet(window,.061,start,end,lo,lo+3.03,rng.choice(blue))
                            w.box(edge,.081,(start+end)/2,lo+.246,.089,end-start,.485,frame_m)
                            w.box(edge,.098,(start+end)/2,lo+.852,.077,end-start,.055,frame_m)
                            if ratio>.25:
                                w.box(edge,.079,start+.253,lo+1.652,.063,.044,2.598,frame_m)
                    start = end
            if not i:
                x = south.p(0,(u+v)/2,0).x
                z = 89.572+max(0,min(1,(x+246.092)/13.345))*7.53
                if z<96.76:
                    panels(w,u,v,z,97.113,3,white)
                    if z<95:
                        w.sheet(window,.167,u+.767,u+1.545,z+.272,96.961,blue[j%5])
                        w.box(edge,.181,u+1.156,z+1.092,.087,.794,.071,frame_m)
    for j in range(8):
        z = 89.517 if not j else 97.117+(j-1)*6.063
        h = 97.117 if not j else z+6.063
        for a,b in ((0,6.69),(8.152,tw.span)):
            panels(tw,a,b,z,h,5,white)
        tw.sheet(window,.068,6.69,8.152,z,h,blue[j%5])
        for v in (z+.052,z+(h-z)/2):
            tw.box(edge,.095,7.419,v,.081,1.482,.087,frame_m)
    for j in range(2,7):
        w = span(SPR[j],SPR[j+1])
        if j==4:
            for k in range(14):
                z = 97.12+k*3.0315
                w.sheet(window,.033,0,w.span,z,z+3.032,rng.choice(blue))
                w.box(edge,.098,w.span/2,z+.206,.123,w.span,.413,grey)
        else:
            for k in range(7):
                panels(w,0,w.span,97.12+k*6.063,97.12+(k+1)*6.063,max(1,round(w.span/1.371)),white)

    # Entrances, freestanding lettering and the wood-lined northwest canopy.
    for k in range(5):
        tw.sheet(panes,.055,k*1.639,(k+1)*1.639,85.408,89.51,blue[k])
        tw.box(edge,.104,k*1.639,87.452,.129,.068,4.112,frame_m)
    entrance(north,-249.8428,-303.5921,523,'6398  University Blvd',True)
    entrance(tw,-253.2119,-332.165,660,'Spruce House',False)
    entrance(court,-239.17,-328.2668,288,None,False)
    canopy.box((-250.463,-302.217,90.226),(9.727,2.667,.379),grey)
    canopy.box((-254.113,-305.463,90.226),(2.421,4.021,.379),grey)
    for j in range(76):
        canopy.box((-255.231+j*.127,-302.224,90.002),(.117,2.61,.096),rng.choice((cedar,fir)))
    for j in range(31):
        canopy.box((-254.116,-303.575-j*.126,90.002),(2.386,.117,.093),rng.choice((cedar,fir)))
    letters(sign,col,north,'AUDAIN ART CENTRE',2.359,north.span-3.642,90.737,6.813,letter)
    for d in (-2.601,-1.612):
        north.box(sign,1.725,north.span+d+1.391,86.182,.071,.078,1.502,al)
    north.box(sign,1.728,north.span-.706,86.582,.103,1.231,.755,navy)
    letters(sign,col,north,'Audain Art Centre',1.787,north.span-.706,86.588,1.097,letter)

    # Gravel strip and the dark mechanical field visible on the tower roof.
    prism(plant,SPR,139.56,139.678,gravel)
    for a,b in zip(SPR,SPR[1:]+SPR[:1]):
        w = span(a,b)
        w.box(plant,.026,w.span/2,139.774,.259,w.span,.352,white[0])
        w.box(plant,.019,w.span/2,139.948,.296,w.span,.064,al)
    plant.box((-236.437,-339.233,139.748),(28.751,10.127,.151),grey)
    stone_m = white[2]
    plant.box((-236.817,-339.219,140.219),(9.695,4.542,.811),stone_m)
    for j in range(5):
        for k in (-1,1):
            x,y = -240.648+1.918*j,-339.2+k*1.082
            plant.stem((x,y,140.611),(x,y,140.789),.831,.831,al,16)
            plant.stem((x,y,140.781),(x,y,140.811),.762,.762,black,16)
            for i in range(6):
                a = pi*i/3
                plant.box((x+.371*cos(a),y+.371*sin(a),140.841),(.641,.138,.059),
                          stone_m,Matrix.Rotation(a+.165,3,'Z'))
            plant.stem((x,y,140.807),(x,y,140.917),.178,.174,al,10)
            counts['roof_fans'] += 1
    for x,y,l,b in [(-247.266,-341.239,4.65,.715),(-247.266,-337.053,4.65,.715),
                    (-249.295,-339.181,.734,4.189),(-245.216,-339.181,.734,4.189),
                    (-246.701,-318.475,5.832,16.15)]:
        z = 140.326 if y<-331 else 104.387
        plant.box((x,y,z),(l,b,1.03),stone_m)

    counts["passage"] = Spruce_Passage.create(col,frame)
    for f,title in [(hull,'Studio and suspended tower'),(columns,'Piers'),(slabs,'Soffit'),
                    (panes,'Studio glass'),(colours,'Coloured strips'),(tower,'Precast panels'),
                    (window,'Spruce windows'),(edge,'Fins and transoms'),(canopy,'Entrance eave'),
                    (door,'Entrances'),(sign,'Address and name'),(plant,'Roof plant')]:
        obj = gm.asset(col,'Audain | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        if f in (hull,columns):
            obj['collider'] = 'mesh'
    counts["glazing"] = Audain_Glass.apply(scene)
    for name,x,y,aim,lens in [
        (VIEWS[0],-256.56,-287.228,(-241.312,-304.66,94.954),21.612),
        (VIEWS[1],-264.483,-315.488,(-251.886,-322.472,94.046),17.689),
        (VIEWS[2],-258.108,-360.709,(-235.491,-344.771,99.784),16.849)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10311',subbuildings={'VSBL10072':104.23,'VSBL10094':139.98},
                cameras=list(VIEWS),entrances=entrances,testing='pending',
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)
