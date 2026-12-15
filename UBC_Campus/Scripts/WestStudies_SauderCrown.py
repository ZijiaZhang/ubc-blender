"""Henry Angus Building. Replace the tall uniform shell with stepped roofs.

Recover grade, ground plan and previous v052 detail before the assembly retires
the superseded mesh objects. No alteration of the Main Mall arcade or DLAM.
"""
from random import Random
import bpy
from mathutils import Matrix, Vector
import numpy as np
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, SCANS
from WestStudies_Angus import RING

MODULE = 'SauderCrown'
MASSES = (('ANGU','VBL10067'),)
VISUALS = ('Business | ANGU · market glass and fins',)+tuple(
    'Henry Angus court | '+k for k in ('Return walls','Office glass','Frames','Roof edges',
                                      'Sills','Ribbed precast','Diamond lights','Shallow arc'))
VIEWS = ('SauderGlass','SauderProfile')
LOW,COURT,TOWER = 107.44,110.94,118.89


def pieces(mesh):
    """Each independently drawn box or sheet has its own vertex island."""
    root = list(range(len(mesh.vertices)))
    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for face in mesh.polygons:
        v = list(face.vertices)
        a = find(v[0])
        for i in v[1:]:
            root[find(i)] = a
    groups = {}
    for face in mesh.polygons:
        groups.setdefault(find(face.vertices[0]),[]).append(face)
    for group in groups.values():
        ids = sorted({v for f in group for v in f.vertices})
        ix = {v:i for i,v in enumerate(ids)}
        yield ids,[tuple(ix[v] for v in f.vertices) for f in group],group[0].material_index


def restore(scene,inv,outline,out,oldtop,glass):
    # v052 rear assemblies consist of separate boxes and window lights. Keep
    # complete units below the new roofs, without cutting through their faces.
    walls = [span(a,b) for a,b in zip(outline,outline[1:])]
    def nearest(q):
        def distance(i):
            w = walls[i]
            t = max(0,min(w.span,(q-w.start).dot(w.axis)))
            return (w.start+t*w.axis-q).length
        return min(range(21),key=distance)

    saved = 0
    for objname in VISUALS[1:]:
        source = scene.objects[objname]
        label = objname.split(' | ')[1]
        pose = inv@source.matrix_world
        me = source.data
        for ids,faces,idx in pieces(me):
            pts = [pose@me.vertices[i].co for i in ids]
            p = sum(pts,Vector((0.,0.,0.)))/len(pts)
            edge = nearest(p.xy)
            # The south end of the east wing gets the same wraparound
            # detailing as the corner in Acton Ostry's south elevation.
            if edge in (19,20) and label != 'Shallow arc':
                continue
            limit = TOWER if 12<=edge<=18 else COURT if 5<=edge<=11 else LOW
            if label=='Roof edges':
                for v in pts:
                    v.z += limit-oldtop
            elif label=='Return walls':
                for v in pts:
                    if v.z>oldtop-.3:
                        v.z += limit-oldtop
            elif limit==TOWER:
                for v in pts:
                    if v.z>94.:
                        v.z = 94.+(v.z-94.)*(TOWER-94.)/(oldtop-94.)
            elif max(v.z for v in pts)>limit+.015:
                continue
            if label=='Office glass':
                mat = glass[(edge+int(p.z))%len(glass)]
            else:
                m = me.materials[idx]
                mat = 'angus_reuse_'+m.name
                gm.materials[mat] = m
                gm.meters[mat] = 2.38
            out.add(pts,faces,mat)
            saved += 1
    return saved


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    inv = world.inverted()
    tin = Grade(scene)
    original = next(o for o in scene.objects if o.name.startswith('BLD_ANGU_'))
    pose = inv@original.matrix_world
    verts = [pose@v.co for v in original.data.vertices]
    oldtop = max(p.z for p in verts)
    bottom = min(p.z for p in verts)
    P = [tuple(min(verts,key=lambda p:(p.xy-Vector(point)).length).xy) for point in RING]
    col = group(scene,'624 | Henry Angus · Main Mall and stepped roofs',MODULE)
    col['source'] = 'VBL10067, VBST10068, VBST10598, VBST10599, VBST10693, UBC Studios, Acton Ostry'
    col['prior'] = 'BusinessMall and AngusCourtMall'
    rng = Random(10067)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,seal,white,navy = palette('SauderCrown')
    def use(key,tile=1.):
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = tile
        return key
    metal = use('Garden | Pewter')
    clear = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    def coat(name,colour):
        key = 'Sauder | '+name
        _,b = gm.basic(key,colour,.152,.382,key)
        b.inputs['Coat Weight'].default_value = .48
        b.inputs['Coat Roughness'].default_value = .116
        return key
    yellow = coat('Yellow green',(.578,.722,.056))
    lime = coat('Acid',(.344,.526,.038))
    bluegreen = coat('Glazed turquoise',(.027,.244,.295))
    cobalt = coat('Pacific',(.018,.206,.379))
    leaf = coat('Green',(.092,.265,.076))
    mint = coat('Aqua',(.277,.509,.483))
    core,back,rear,panes,trim,fins,slab,roof = [Form() for i in range(8)]
    saved = restore(scene,inv,P,rear,oldtop,clear)

    # In the source inventory one 31.27 m height was assigned to all 23
    # corners. Retain the 2026 perimeter and project only the interior
    # breaks from the UBC structures service. Ground under the south
    # cantilever returns 2.8 m, matching the architect's end photograph.
    south = list(P)
    for i in (20,21):
        south[i] = P[i][0],P[i][1]+2.80
    upper_base = 99.361
    parapet = LOW-.312
    prism(core,south,bottom,parapet,cast)
    prism(core,[P[20],P[21],south[21],south[20]],upper_base,parapet,cast)
    tower = P[12:20]+[(-132.734,-239.641),(-135.061,-239.641)]
    court = [(-131.271,-182.833),(-142.686,-182.833),*P[5:12],
             (-135.061,-232.637),(-131.271,-232.637)]
    prism(core,court,parapet-.051,COURT-.158,cast)
    prism(core,tower,parapet-.073,TOWER-.181,pale[1])

    def coping(poly,z):
        for a,b in zip(poly,poly[1:]+poly[:1]):
            w = span(a,b)
            w.box(roof,-.117,w.span/2,z-.153,.277,w.span+.017,.356,pale[2])
            w.box(roof,-.107,w.span/2,z+.043,.322,w.span+.032,.056,al)
    coping(P,LOW-.067)
    coping(court,COURT-.064)
    coping(tower,TOWER-.075)

    def small_window(w,u,width,a,b,index):
        w.box(back,.048,u,(a+b)/2,.16,width,b-a,seal)
        w.sheet(panes,.133,u-width/2+.064,u+width/2-.064,a+.056,b-.066,clear[index%5])
        w.box(trim,.174,u,(a+b)/2,.092,.044,b-a-.009,al)
        w.box(trim,.151,u,a-.027,.273,width+.071,.082,pale[2])

    # High inward-facing tower and its slit around the mechanical penthouse.
    # The original yard detail supplies south, north and ribbed rear walls.
    for i in (7,8,9):
        w = span(tower[i],tower[(i+1)%len(tower)])
        count = max(1,round(w.span/2.54))
        for j in range(count):
            u = w.span*(j+.5)/count
            w.box(trim,.094,u-w.span/(2*count),113.062,.316,.213,11.256,pale[2])
            for k in range(3):
                small_window(w,u,w.span/count-.334,108.014+k*3.52,110.428+k*3.52,j+k)
    for i in (0,1,9,10):
        w = span(court[i],court[(i+1)%len(court)])
        n = max(1,round(w.span/2.672))
        for j in range(n):
            small_window(w,w.span*(j+.5)/n,w.span/n-.217,108.007,110.38,j)
    for y,L in ((-174.28,6.37),(-213.86,38.069),(-252.599,8.32)):
        roof.box((-120.577,y,108.352),(6.488,L,2.486),grey)
        roof.box((-120.577,y,109.617),(6.696,L+.208,.137),al)
        for sign in (-1,1):
            x = -120.577+sign*3.267
            n = round(L/2.442)
            for j in range(n):
                roof.box((x,y+L*((j+.5)/n-.5),108.356),(.106,L/n-.073,2.177),metal)
                for k in range(13):
                    roof.box((x+sign*.087,y+L*((j+.5)/n-.5),107.433+k*.156),
                             (.114,L/n-.084,.045),al)
    # A fine ridge over the central atrium between the 107.44 and 110.94 m
    # volumes. Hand-drawn facets receive a separate non-room glass finish.
    roof.box((-128.514,-209.49,107.643),(4.597,32.736,1.128),cast)
    for y in (-225.844,-193.143):
        roof.add([(-130.806,y,108.191),(-126.222,y,108.191),(-128.514,y,110.126)],
                 [(0,1,2),(2,1,0)],pale[2])
    for sign in (-1,1):
        x = -128.514
        for i in range(26):
            y = -225.844+1.258*i
            a = Vector((x,y,110.126))
            b = Vector((x+sign*2.292,y,108.199))
            r = Vector((0,1.251,0))
            roof.add([a,b,b+r,a+r],[(0,1,2,3),(0,3,2,1)],blue[4])
            roof.stem(a,b,.053,.053,al,7)
            roof.stem(b,b+r,.078,.078,al,7)
    roof.box((-128.514,-209.49,110.161),(.218,32.841,.117),metal)
    # Restore original low shadow wall, concrete belt and address backing.
    lo,hi = P[21][1],P[22][1]
    for x,h,depth,H,key in [(-109.099,93.02,.353,5.04,black),(-108.901,95.008,.774,.592,cast),
                             (-108.837,95.282,.92,.112,al)]:
        slab.box((x,(lo+hi)/2,h),(depth,hi-lo,H),key)

    # Clear lights get the same room reflection treatment as other campus
    # façades. Back-painted strips, seals and glass fins use separate finishes.
    edge = span(P[21],P[22])
    end = span(P[20],P[21])
    lower = span(south[20],south[21])
    end_return = span(P[19],P[20])
    nlight = ncolour = nshades = 0
    bands = (95.343,99.437,103.437,107.026)
    sequence = (None,None,lime,cobalt,None,None,leaf,None,bluegreen,None,None,cobalt,
                None,lime,None,None,bluegreen,leaf,None,None,cobalt,None,None,lime)
    def facade(w,n,floors,kind,d):
        nonlocal nlight,ncolour,nshades
        pitch = w.span/n
        for level in floors:
            z,Z = bands[level:level+2]
            H = Z-z
            w.box(back,(d-.04)/2,w.span/2,(z+Z)/2,d+.008,w.span,H,rubber)
            for j in range(n):
                a,b = pitch*j,pitch*(j+1)
                mid = (a+b)*.5
                cursor = n-1-j if kind in ('east','south') else j
                centre = kind=='east' and -235.8<w.p(0,mid,0).y<-192.9
                k = sequence[cursor%len(sequence)]
                if centre:
                    k = (None,None,yellow,None,bluegreen,None,None,lime,None,
                         None,mint,None,None,yellow,None,None)[j%16]
                # Backpainted strips run unbroken through the transom.
                # Paired clear panes share a thinner charcoal intermediate line.
                if k:
                    w.sheet(panes,d,a+.023,b-.023,z+.021,Z-.021,k)
                    ncolour += 1
                else:
                    shade = rng.choice((0,1,1,2,3,4))
                    cut = z+.727 if level>0 else z+.39
                    w.sheet(panes,d,a+.023,b-.023,cut+.014,Z-.021,clear[shade])
                    w.sheet(panes,d+.002,a+.023,b-.023,z+.021,cut-.015,
                            mint if level>0 else blue[4])
                    w.box(trim,d+.032,mid,cut,.081,pitch-.034,.029,seal)
                    nlight += 1
                slim = j%3==1
                w.box(trim,d+.026,a,(z+Z)/2,.083,.046,H-.011,rubber)
                w.box(trim,d+.074,a,(z+Z)/2,.033,.022 if slim else .048,H-.013,
                      seal if slim else al)
                if centre and not k:
                    # The archive view shows alternating pale and citrus deep
                    # vertical returns. Leave the centre of the clear light free.
                    q = a+.134 if j%2 else b-.134
                    angle = .12 if j%2 else -.12
                    r = w.rot@Matrix.Rotation(angle,3,'Z')
                    t = yellow if j%5 in (1,4) else pale[3] if j%2 else al
                    fins.box(w.p(d+.172,q,(z+Z)/2),(.314,.036,H-.129),t,r)
                    fins.box(w.p(d+.172,q,(z+Z)/2)+r@Vector((.159,0,0)),
                             (.017,.041,H-.128),al,r)
                    for h in (z+.111,Z-.112):
                        w.box(fins,d+.122,q,h,.239,.071,.041,metal)
                    nshades += 1
                if j%4==0:
                    for h in (z+.079,Z-.079):
                        trim.stem(w.p(d+.087,a,h),w.p(d+.098,a,h),.012,.011,metal,7)
            w.box(trim,d+.067,w.span,(z+Z)/2,.107,.053,H-.012,al)
            w.box(trim,d+.062,w.span/2,z+.021,.152,w.span+.038,.055,al)
            w.box(trim,d+.052,w.span/2,Z-.036,.173,w.span+.037,.041,seal)
        if 2 in floors:
            w.box(slab,d-.058,w.span/2,107.229,.423,w.span+.131,.394,pale[0])
            w.box(trim,d+.127,w.span/2,107.071,.118,w.span+.156,.098,al)
            w.box(trim,d+.066,w.span/2,107.428,.241,w.span+.16,.041,white)

    opal = use('Barber | Opal')
    rubber = use('Business | Anodized charcoal') if bpy.data.materials.get('Business | Anodized charcoal') else seal
    facade(edge,83,(0,1,2),'east',.61)
    facade(end,24,(1,2),'south',.383)
    facade(lower,24,(0,),'south',.28)
    facade(end_return,10,(1,2),'west',.308)
    low_return = span(P[19],south[20])
    facade(low_return,7,(0,),'west',.302)
    # Southern soffit and return. Inner two rows are recessed over the
    # ground-floor lecture room, behind the same two concrete blade piers.
    lower.box(slab,.148,lower.span/2,95.062,.664,lower.span+.273,.538,pale[1])
    lower.box(trim,.431,lower.span/2,95.299,.158,lower.span+.337,.092,al)
    lower.box(slab,.067,lower.span/2,90.811,.287,lower.span,2.547,cast)
    for i in range(3):
        u = .413+(lower.span-.826)*i/2
        lower.box(slab,.228,u,92.847,.577,.835,4.221,pale[1])
    for i in range(2):
        total = lower.span/2-.974
        for j in range(6):
            u = .902+i*lower.span/2+total*(j+.5)/6
            small_window(lower,u,total/6-.022,92.105,94.612,i+j)
    for j in range(14):
        w = end.span/14
        u = (j+.5)*w
        end.box(slab,-1.183,u,99.319,2.986,w-.016,.112,pale[1+j%2])
        if j%2:
            for z,R,k in ((99.252,.093,seal),(99.243,.066,opal)):
                slab.stem(end.p(-1.121,u,z),end.p(-1.121,u,z+.014),R,R,k,14)
    end.box(slab,.231,end.span/2,99.224,.414,end.span+.107,.347,pale[0])
    end.box(trim,.431,end.span/2,99.314,.107,end.span+.194,.059,al)
    for w in (edge,end_return):
        u = 1.392 if w==edge else w.span-1.392
        w.box(slab,.214,u,99.207,.468,2.866,.367,pale[0])

    for f,title in ((core,'Three connected volumes'),(rear,'Trimmed Henry Angus court'),
                    (back,'Shadow panels'),(panes,'Insulated glazing'),(trim,'Seals and mullions'),
                    (fins,'Citrus shading'),(slab,'Overhang and concrete belt'),(roof,'Atrium and screens')):
        obj = gm.asset(col,'Sauder elevations | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        obj['uid_source'] = 'VBL10067'
        if f is core:
            obj['collider'] = 'mesh'
            obj['replaces_uid'] = 'VBL10067'
    for name,x,y,aim,lens in ((VIEWS[0],-91.42,-225.876,(-108.658,-213.192,99.17),25.257),
                              (VIEWS[1],-97.738,-276.938,(-118.776,-250.618,99.58),22.348)):
        z = tin(*(world@Vector((x,y,0))).xy)
        camera(col,name,(x,y,z+1.676),aim,lens).parent = frame
    return dict(uid='VBL10067',cameras=list(VIEWS),testing='pending',meshes=8,colliders=1,
                old_top_m=oldtop,roof_limits_m=[LOW,COURT,TOWER],rear_pieces=saved,
                clear_lights=nlight,backpainted=ncolour,shades=nshades)
