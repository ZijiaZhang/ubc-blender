"""Stores Road frontages and service lane. All coordinates in the Garden frame.

Replace the HORT, STRX and WDL surveys and their generic envelope meshes.
The three surveyed footprints remain the authoritative exterior outlines.
See Documentation/Research/WestStudies_Stores.md for visual estimates.
"""
from math import atan2, cos, sin, pi
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import prism, span


VIEWS = ('StoresGreenhouse','StoresAnnex','StoresLane')
SCANS = {
    'Stores | '+name: ('Architecture/'+slug+'_base.jpg',list(tint))
    for slug, finishes in [
        ('concrete_wall_007', {
            'Whitewash': (2.136,2.259,2.421), 'Warm stucco': (1.687,1.409,.959),
            'Red oxide': (.564,.218,.131), 'Old shingle': (.147,.154,.171),
            'Charcoal': (.183,.198,.219), 'Stained footing': (.647,.608,.537),
            'Portland': (1.021,1.039,1.037)}),
        ('fine_grained_wood', {
            'Door plywood': (2.873,2.066,1.174), 'Eave': (.354,.265,.177),
            'Fascia': (1.119,.886,.619)})
    ] for name,tint in finishes.items()
}
SURVEYS = {
    'HORT': ('VBL10362',91.2634,[
        (-234.469,-602.108),(-234.500,-592.855),(-279.027,-593.006),
        (-278.996,-602.199),(-273.396,-602.180),(-273.283,-635.312),
        (-237.548,-635.190),(-237.661,-602.119)]),
    'STRX': ('VBL10124',99.6798,[
        (-203.715,-609.586),(-203.696,-593.891),(-210.313,-593.883),
        (-210.311,-592.041),(-219.438,-592.030),(-219.440,-593.918),
        (-226.189,-593.911),(-226.208,-609.676),(-225.200,-609.676),
        (-225.271,-609.680),(-225.204,-612.723),(-218.560,-612.731),
        (-218.556,-609.498),(-217.792,-609.499),(-217.787,-605.239),
        (-212.253,-605.247),(-212.258,-609.576)]),
    'WDL': ('VBL10285',94.529,[
        (-210.805,-633.407),(-210.747,-614.926),(-225.959,-614.878),
        (-226.018,-633.358)]),
}
DOORS = {
    767: (-256.48068,-595.1513), 1233: (-267.19565,-593.59349),
    186: (-238.11407,-611.54345), 187: (-253.19142,-635.98455),
    768: (-214.45576,-593.48496), 142: (-210.23692,-628.99718),
    615: (-224.04386,-623.56938)
}


def building(scene,frame,code):
    uid,roof,anchors = SURVEYS[code]
    old, = [o for o in scene.objects if o.name.startswith('BLD_'+code+'_')]
    assert old['uid'] == uid
    m = frame.matrix_world.inverted() @ old.matrix_world
    pts = [m@v.co for v in old.data.vertices]
    surveyed = [q.xy for q in pts if abs(q.z-roof)<.002]
    assert len(surveyed) == len(anchors)
    ring = [min(surveyed,key=lambda q:(q-Vector(a)).length) for a in anchors]
    err = max((q-Vector(a)).length for q,a in zip(ring,anchors))
    assert len(set(map(tuple,ring))) == len(ring) and err < .002
    return ring,max(q.z for q in pts),err


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    h,hz,eh = building(scene,frame,'HORT')
    a,az,ea = building(scene,frame,'STRX')
    b,bz,eb = building(scene,frame,'WDL')
    col = group(scene,'West | Stores Road and greenhouse lane','StoresMall')
    col['source'] = 'UBC GIS HORT STRX WDL, UBC Arts photographs, HRDEM, Maps 2018 and 2020.'
    tin = Grade(scene)
    rng = random.Random(10362)
    walls, glass, woodwork, roof, bars, site, steel, fixtures = [Form() for _ in range(8)]
    metrics = dict(glazing=0, drainpipes=0, roof_lights=0, vent_sections=0, paving=0)
    doors = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def collider(label,p,size,rot=None):
        o = bpy.data.objects.new('Stores | '+label,None)
        col.objects.link(o)
        o.parent = frame
        o.location = p
        o.empty_display_size = .024
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name,tile=1.):
        key = 'stores_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        label = 'Stores | '+name
        path,rgb = SCANS[label]
        wood = 'wood' in path
        mat = bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                    and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(label,2.75 if wood else 3.16)

    def colour(name,rgb,rough,metal=0.):
        key = 'stores_'+name
        gm.basic(key,rgb,rough,metal,'Stores | '+name)
        return key

    white,buff,red,shingle,grey,base,pave = [tint(k) for k in (
        'Whitewash','Warm stucco','Red oxide','Old shingle','Charcoal','Stained footing','Portland')]
    plywood,dark,faded = [tint(k) for k in ('Door plywood','Eave','Fascia')]
    metal = use('Garden | Aluminium')
    carbon = use('Garden | Carbon')
    black = use('IBLC | Shadow')
    panel = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    enamel = colour('White enamel',(.765,.752,.717),.328,.098)
    silver = colour('Oxidised frame',(.461,.487,.482),.292,.44)
    blue = colour('Sign blue',(.008,.027,.092),.293)
    binblue = colour('Blue cart',(.013,.075,.248),.42)
    glazing = [colour('Hothouse '+str(j),rgb,.224,.217) for j,rgb in enumerate([
        (.201,.270,.239),(.242,.294,.286),(.226,.282,.266),
        (.256,.302,.297),(.119,.173,.159),(.157,.214,.183)])]

    def draw(label,body,w,d,u,z,width,mat,spacing=1.038):
        font = bpy.data.curves.new('Temporary Stores lettering','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.space_character = spacing
        font.resolution_u = 4
        font.extrude = .013
        t = bpy.data.objects.new('Temporary Stores text',font)
        col.objects.link(t)
        try:
            mesh = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(t,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width / (max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        coords = [(v.co.z*scale,v.co.x*scale,v.co.y*scale) for v in mesh.vertices]
        faces = [tuple(tri.vertices) for tri in mesh.loop_triangles if tri.area*scale**2>1.e-11]
        mesh.clear_geometry()
        mesh.from_pydata(coords,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[mat])
        o = bpy.data.objects.new('Stores | '+label,mesh)
        col.objects.link(o)
        o.parent = frame
        o.location = w.p(d,u,z)
        o.rotation_euler = w.rot.to_euler()

    def pipe(w,u,top):
        z = grade(*w.p(.13,u,0).xy)
        pts = [(.337,z+.111),(.124,z+.314),(.124,top-.39),(.302,top-.221),(.302,top)]
        for (d0,t0),(d1,t1) in zip(pts,pts[1:]):
            steel.stem(w.p(d0,u,t0),w.p(d1,u,t1),.047,.047,silver,10)
        for t in np.arange(z+.498,top-.45,1.997):
            steel.stem(w.p(.124,u,t),w.p(.124,u,t+.031),.054,.054,metal,10)
            w.box(steel,.064,u,t+.015,.129,.135,.024,metal)
        metrics['drainpipes'] += 1

    def windows(w,l,r,lo,hi,n,m,mat,d=.073,hort=False):
        mid = (l+r)*.5
        w.box(woodwork,d-.028,mid,(hi+lo)*.5,.084,r-l+.107,hi-lo+.121,black)
        for j in range(n):
            x0,x1 = l+(r-l)*j/n,l+(r-l)*(j+1)/n
            for k in range(m):
                z0,z1 = lo+(hi-lo)*k/m,lo+(hi-lo)*(k+1)/m
                w.sheet(glass,d+.018,x0,x1,z0,z1,rng.choice(panel[:4]))
                metrics['glazing'] += 1
        for j in range(n+1):
            heavy = j in (0,n) or (hort and j%2==0) or (not hort and j%3==0)
            w.box(bars,d+.062,l+(r-l)*j/n,(lo+hi)*.5,.099 if heavy else .053,
                  .066 if heavy else .026,hi-lo+.089,mat)
        for j in range(m+1):
            outer = j in (0,m)
            w.box(bars,d+.068,mid,lo+(hi-lo)*j/m,.105 if outer else .048,
                  r-l+.079,.061 if outer else .026,mat)
        w.box(woodwork,d+.093,mid,lo-.079,.276,r-l+.257,.086,white if hort else dark)

    def door(w,number,z=None,d=.092,width=1.91,mat=silver):
        q = Vector(DOORS[number])
        u = (q-w.start).dot(w.axis)
        assert width*.5+.019 < u < w.span-width*.5-.019, (number,u,w.span)
        xy = w.p(d,u,0).xy
        if z is None:
            z = grade(*w.p(d+.171,u,0).xy)+.011
        double = width>1.61
        doors[str(number)] = [round(c,4) for c in (*xy,z,(xy-q).length)]
        w.box(woodwork,d-.042,u,z+1.18,.124,width+.184,2.472,black)
        for i in range(2 if double else 1):
            step = width*.5 if double else width
            v = u-width*.5+step*(i+.5)
            w.sheet(glass,d+.029,v-step*.5,v+step*.5,z,z+2.33,
                    plywood if number==615 else panel[1+i])
            for x in (v-step*.5+.026,v+step*.5-.026):
                w.box(bars,d+.069,x,z+1.172,.091,.051,2.354,mat)
            for hgt,thick in ((.13,.204),(2.306,.094),(.891,.092)):
                w.box(bars,d+.072,v,z+hgt,.116,step-.092,thick,mat)
            x = v+(1 if i==0 else -1)*(step*.5-.131)
            for ht in (.817,1.312):
                steel.stem(w.p(d+.127,x,z+ht),w.p(d+.218,x,z+ht),.014,.014,metal,8)
            steel.stem(w.p(d+.218,x,z+.787),w.p(d+.218,x,z+1.342),.017,.017,metal,9)
        for x in (u-width*.5-.03,u+width*.5+.03):
            w.box(steel,d+.084,x,z+1.192,.154,.067,2.426,mat)
        w.box(bars,d+.084,u,z+2.391,.153,width+.209,.072,mat)
        w.box(steel,d+.072,u,z+.019,.194,width+.169,.063,metal)
        return u

    # HORT reception. The GIS traces the outer edge of the 2.22 m portico.
    north = span(h[1],h[2])
    centre = (Vector(DOORS[767])-north.start).dot(north.axis)
    recess = [north.p(d,centre+u,0).xy for d,u in (
        (0,-1.789),(-2.317,-1.789),(-2.317,1.789),(0,1.789))]
    header = [*h[:2],*h[2:5],h[7]]
    prism(walls,[*h[:2],*recess,*h[2:5],h[7]],83.33,88.503,white)
    prism(walls,header,88.499,89.725,white)
    prism(roof,header,89.721,89.798,base)
    for i,q in enumerate(header):
        w = span(q,header[(i+1)%len(header)])
        w.box(steel,0,w.span*.5,89.796,.164,w.span+.077,.139,enamel)
    w = span(*recess[1:3])
    u = door(w,767)
    w.box(fixtures,.112,u,88.29,.081,.782,.289,blue)
    draw('6394 Stores Road','6394',w,.158,u,88.286,.498,enamel)
    windows(north,6.73,centre-2.172,86.648,88.458,22,4,enamel,.072,True)
    windows(north,centre+2.148,31.675,86.648,88.458,14,4,enamel,.072,True)
    windows(north,33.817,41.838,86.648,88.458,12,4,enamel,.072,True)
    door(north,1233,width=1.052)
    draw('Raised front letters','HORTICULTURE',north,.034,27.972,89.061,6.36,carbon,1.374)
    west = span(h[2],h[3])
    windows(west,.822,7.975,86.162,88.332,10,4,enamel,.074,True)
    for w,v in [(north,1.516),(north,42.73),(west,8.554),(span(h[0],h[1]),1.068)]:
        pipe(w,v,89.787)

    # Glass range. Ridgelines follow the east-west survey edges. The opened
    # cassettes are hinged independently above the dark rebate below.
    east = span(h[6],h[7])
    south = span(h[5],h[6])
    west = span(h[4],h[5])
    eave = 89.342
    prism(walls,h[4:],83.55,eave,glazing[4])
    for w,num,n in [(east,186,56),(south,187,60),(west,None,56)]:
        if num:
            door(w,num,d=.134)
        for j in range(n):
            u,v = j*w.span/n,(j+1)*w.span/n
            for k in range(7):
                lo,hi = 85.199+(eave-85.199)*k/7,85.199+(eave-85.199)*(k+1)/7
                mat = rng.choice(glazing[2:] if k<4 else glazing[:4])
                w.sheet(glass,.021,u,v,lo,hi,mat)
                metrics['glazing'] += 1
            heavy = j%4==0
            w.box(bars,.055,u,87.257,.067 if heavy else .042,
                  .054 if heavy else .031,4.213,silver)
        for j in range(8):
            w.box(bars,.059,w.span*.5,85.199+(eave-85.199)*j/7,.064,
                  w.span,.051 if j%2==0 else .025,silver)
        w.box(steel,.066,w.span*.5,eave,.192,w.span+.175,.158,silver)
        w.box(site,.036,w.span*.5,84.373,.142,w.span,2.039,base)
    bays = 7
    def row(t,x,z):
        e = h[6].lerp(h[7],t/bays)
        return Vector((*h[5].lerp(h[4],t/bays).lerp(e,x),z))
    def beam(f,q,r,size,mat):
        f.box((q+r)*.5,(size,size,(r-q).length),mat,(r-q).to_track_quat('Z','Y').to_matrix())
    for i in range(bays):
        for side in (0,1):
            base_y,peak_y = i+side,i+.5
            def point(x,s):
                return row(base_y+(peak_y-base_y)*s,x,eave+(hz-eave)*s)
            ends = [point(side,0),point(side,1),row(i+1-side,side,eave)]
            roof.add(ends,[(0,1,2)],glazing[1])
            beam(bars,ends[0],ends[1],.049,silver)
            beam(bars,ends[1],ends[2],.049,silver)
            for j in range(1,8):
                x = i+j/8
                beam(bars,row(x,side,eave),row(x,side,eave+(hz-eave)*(1-abs(2.*(x-i)-1.))),.034,silver)
            for j in range(60):
                x0,x1 = j/60,(j+1)/60
                for k in range(4):
                    vent = k==3 and side==0 and 2<=j%11<=7
                    corners = [point(x,t) for x,t in [
                        (x0,k/4),(x1,k/4),(x1,(k+1)/4),(x0,(k+1)/4)]]
                    face = [(0,1,2,3)] if side==0 else [(3,2,1,0)]
                    roof.add(corners,face,black if vent else rng.choice(glazing[:4]))
                    metrics['roof_lights'] += 1
                    if vent:
                        raised = [q+Vector((0,-.111,.301)) for q in corners[:2]]+corners[2:]
                        roof.add(raised,face,glazing[3])
                        for m in (0,1,3):
                            beam(bars,raised[m],raised[(m+1)%4],.032,silver)
                        if j%11 in (2,7):
                            beam(bars,corners[0],raised[0],.023,metal)
                        metrics['vent_sections'] += 1
                beam(bars,point(x0,0),point(x0,1),.037,silver)
            for k in range(1,4):
                beam(bars,point(0,k/4),point(1,k/4),.032,silver)
        for t,z,thick in [(i,eave,.143),(i+.5,hz,.098)]:
            beam(bars,row(t,0,z),row(t,1,z),thick,silver)
    for w in (east,west):
        for i in [1,3,5,6]:
            v = w.span*i/bays
            if w == west or abs(v-(Vector(DOORS[186])-east.start).dot(east.axis)) > 1.22:
                pipe(w,v,eave)

    # STRX. The U-shaped rear indentation and projecting entrance are both
    # in the footprint. The body steps back under the veranda at ground level.
    side = span(a[6],a[7])
    other = span(a[0],a[1])
    front = span(a[2],a[5])
    street = span(a[3],a[4])
    entrance = 89.981
    mass = a[:3]+a[5:]
    prism(walls,mass,86.687,90.359,red)
    prism(walls,mass,90.351,93.634,buff)
    rear = span(a[10],a[11])
    windows(rear,.924,5.579,90.94,92.977,9,4,enamel)
    for w in [span(a[1],a[2]),span(a[5],a[6]),span(a[16],a[0])]:
        windows(w,w.span*.5-1.86,w.span*.5+1.86,90.864,93.005,9,4,enamel)
        windows(w,w.span*.5-1.193,w.span*.5+1.193,89.364,90.127,6,2,enamel)
    for w in (side,other):
        for j in range(3):
            t = w.span*(j+.5)/3
            windows(w,t-1.648,t+1.648,90.843,92.975,9,4,enamel)
            windows(w,t-1.295,t+1.295,89.153,90.086,6,2,enamel)
        for j in (.256,w.span-.261):
            pipe(w,j,93.487)
    for i,v in enumerate(mass):
        edge = span(v,mass[(i+1)%len(mass)])
        if edge.span < .18:
            continue
        edge.box(woodwork,.043,edge.span*.5,90.347,.147,edge.span+.041,.084,dark)
        edge.box(woodwork,.01,edge.span*.5,93.468,.181,edge.span+.023,.228,dark)
    door(front,768,z=entrance,d=.197,mat=dark)
    for u in (1.57,7.392):
        windows(front,u-1.12,u+1.12,90.992,92.87,6,4,enamel)
    # Covered porch. Keep an unobstructed landing at the double entrance.
    porch = a[2:6]
    prism(site,porch,87.577,entrance,base)
    prism(woodwork,porch,93.171,93.46,dark)
    collider('Porch landing',(-214.874,-592.937,entrance-.184),(9.079,1.895,.368))
    for u in [.157,2.869,street.span-2.869,street.span-.157]:
        street.box(woodwork,-.115,u,91.592,.242,.239,3.341,dark)
        street.box(site,-.115,u,90.359,.342,.362,.871,red)
        street.box(woodwork,-.115,u,92.918,.326,.315,.162,faded)
        collider('Porch pier',street.p(-.116,u,91.348),(.319,.319,3.297),street.rot)
    for mid in (1.517,street.span-1.517):
        street.box(woodwork,-.119,mid,90.009,.191,2.58,1.728,red)
        street.box(woodwork,-.113,mid,90.907,.308,2.629,.101,dark)
        collider('Low wall',street.p(-.118,mid,90.119),(.198,2.627,2.066),street.rot)
        for k in range(12):
            street.box(woodwork,-.097,mid-1.166+k*.212,92.064,.047,.043,2.25,faded)
        for k in range(10):
            street.box(woodwork,-.109,mid,91.042+k*.215,.045,2.552,.04,faded)
    # Six visually separate risers share a single sloped pedestrian collider.
    x = -214.869
    y0,y1 = -589.802,-592.052
    z0 = grade(x,y0)-.009
    run,rise = y0-y1,entrance-z0
    for j in range(6):
        z = z0+rise*(j+1)/6
        y = y0-run*(j+.5)/6
        site.box((x,y,z-.644),(2.962,run/6+.008,1.288),pave)
        site.box((x,y+run/12-.026,z-.026),(2.97,.105,.052),base)
    rot = Matrix.Rotation(-atan2(rise,run),3,'X')
    centre = Vector((x,(y0+y1)*.5,(entrance+z0)*.5))+rot@Vector((0,0,-.137))
    collider('Entrance stair ramp',centre,(2.949,(run**2+rise**2)**.5+.064,.274),rot)
    for sign in (-1,1):
        v = x+1.337*sign
        for j in (0,1,2):
            y,z = y0-run*j/2,z0+rise*j/2
            steel.stem((v,y,z-.317),(v,y,z+.961),.026,.026,metal,10)
            steel.stem((v,y,z+.136),(v,y,z+.179),.072,.072,silver,10)
        for z in (.485,.965):
            steel.stem((v,y0,z0+z),(v,y1,entrance+z),.026,.026,metal,10)
            steel.stem((v,y0+.325,z0+z),(v,y0,z0+z),.026,.026,metal,10)
        collider('Entrance rail',(v,(y0+y1)*.5,entrance-.056),(.093,run+.327,2.239))

    # Four hipped planes, matching ridges, weathered shingles and shed dormer.
    eaves = [Vector((x,y,93.678)) for x,y in [
        (-203.095,-610.194),(-203.083,-593.267),(-226.827,-593.26),(-226.836,-610.287)]]
    ridge = [Vector((x,-601.744,98.411)) for x in (-210.36,-219.588)]
    for j in range(4):
        l,r = eaves[j],eaves[(j+1)%4]
        a0,a1 = ridge[1 if j>=2 else 0],ridge[1 if j in (1,2) else 0]
        plane = [l,r,a1] if a0==a1 else [l,r,a1,a0]
        roof.add(plane,[tuple(range(len(plane)))],shingle)
        edge = span(l.xy,r.xy)
        edge.box(woodwork,-.319,edge.span*.5,93.562,.816,edge.span+.014,.215,dark)
        edge.box(steel,.048,edge.span*.5,93.647,.097,edge.span+.068,.106,grey)
        beam(roof,l,a0,.153,grey)
        for k in range(1,32):
            x0 = l.lerp(a0,k/32)
            x1 = r.lerp(a1,k/32)
            beam(roof,x0,x1,.028,grey)
    beam(roof,*ridge,.168,grey)
    # Hip returns above the projecting rear bay.
    roof.box((-221.924,-611.29,93.646),(7.147,3.328,.193),dark)
    roof.add([(-225.529,-612.978,93.741),(-218.301,-612.978,93.741),
              (-218.301,-609.63,93.741),(-225.529,-609.63,93.741),(-221.915,-609.089,95.052)],
             [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],shingle)
    dormer = span((-210.198,-592.082),(-219.542,-592.071))
    for j in range(3):
        v = dormer.span*(j+.5)/3
        windows(dormer,v-1.18,v+1.18,94.081,95.724,6,4,enamel)
    dormer.box(woodwork,-1.489,dormer.span*.5,94.677,2.987,dormer.span,2.823,buff)
    dormer.box(woodwork,.017,dormer.span*.5,93.46,.278,dormer.span+.48,.356,dark)
    for u in (0,dormer.span):
        dormer.box(woodwork,.018,u,94.79,.124,.139,2.627,dark)
        roof.add([dormer.p(d,u,z) for d,z in [(-2.538,93.782),(-6.971,96.945),(-2.538,96.282)]],
                 [(0,1,2) if u>0 else (2,1,0)],buff)
    roof.box((-214.862,-595.195,96.578),(10.129,7.389,.198),shingle,Matrix.Rotation(-.138,3,'X'))
    roof.box((-214.862,-591.587,96.032),(10.17,.178,.309),dark)
    roof.box((-208.341,-601.435,97.51),(1.082,1.227,3.989),red)
    roof.box((-208.341,-601.435,az-.094),(1.227,1.342,.188),base)

    # WDL. Keep the loading apron open under the surveyed upper cladding.
    face = span(b[2],b[3])
    lane = span(face.p(-2.023,0,0).xy,face.p(-2.023,face.span,0).xy)
    apron = [b[0],b[1],lane.start,lane.p(0,lane.span,0).xy]
    prism(walls,apron,86.942,91.945,base)
    prism(walls,b,91.912,bz-.106,grey)
    prism(roof,b,bz-.118,bz,base)
    door(lane,615,mat=faded)
    door(span(b[0],b[1]),142,width=1.114,d=.119)
    for j in range(4):
        w = span(b[j],b[(j+1)%4])
        w.box(steel,.022,w.span*.5,bz-.025,.223,w.span+.117,.179,silver)
        w.box(steel,.024,w.span*.5,91.947,.209,w.span+.116,.186,grey)
        for k in range(19):
            w.box(bars,.036,w.span*.5,92.078+k*.123,.098,w.span+.063,.089,grey)
        for u in np.linspace(.152,w.span-.152,6):
            w.box(bars,.088,u,93.154,.052,.052,2.34,carbon)
    for w in [span(b[1],b[2]),span(b[3],b[0])]:
        pipe(w,w.span*.5,92.008)
        for u in np.arange(3.168,w.span-2.513,2.472):
            w.box(steel,.023,u,89.931,.082,.031,3.964,silver)
    for u in (.279,4.817,13.845,face.span-.308):
        face.box(woodwork,-.271,u,89.976,.417,.446,4.236,white)
        face.box(site,-.271,u,88.137,.499,.528,.783,base)
        collider('Loading column',face.p(-.272,u,89.982),(.435,.456,4.39),face.rot)
    for u in np.linspace(.292,face.span-.294,12):
        face.box(woodwork,-1.083,u,91.772,2.442,.163,.323,white)
    for u in (2.128,5.579,11.647,16.151):
        lane.box(fixtures,.076,u,90.947,.184,.477,.188,silver)
        lane.box(fixtures,.124,u,90.862,.152,.398,.057,enamel)
    for u in [2.534,3.262,4.016,15.372,16.109]:
        d = .533
        z = grade(*lane.p(d,u,0).xy)
        lane.box(fixtures,d,u,z+.587,.667,.583,.938,binblue)
        lane.box(fixtures,d,u,z+1.083,.713,.651,.086,blue)
        lane.box(fixtures,d+.355,u,z+.761,.067,.341,.123,enamel)
        for du in (-.248,.248):
            fixtures.stem(lane.p(d-.263,u+du-.05,z+.107),lane.p(d-.263,u+du+.05,z+.107),
                          .116,.116,carbon,10)
        collider('Cart',lane.p(d,u,z+.564),(.694,.592,1.098),lane.rot)

    # Walks are thin terrain-conforming finishes. Preserve the original TIN
    # and keep all edges off the existing Stores Road paving north of the lots.
    def walk(points,width,n):
        for l,r in zip(points,points[1:]):
            w = span(l,r)
            count = max(1,round(w.span/1.344))
            def q(d,u):
                x,y = w.p(d,u,0).xy
                return x,y,grade(x,y)+.017
            for i in range(n):
                t0 = width*(i/n-.5)+.004
                t1 = width*((i+1)/n-.5)-.004
                for j in range(count):
                    u0 = j*w.span/count+.004
                    u1 = (j+1)*w.span/count-.004
                    vs = [q(d,t) for d,t in ((t0,u0),(t1,u0),(t1,u1),(t0,u1))]
                    site.add(vs+[(x,y,z-.063) for x,y,z in vs],
                             [(0,1,2,3),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],pave)
                    metrics['paving'] += 1
    # Paired control points along opposite sides of hard landscape 860.
    # The western lawn is continuous. The fork is north of the camera.
    def ribbon(stations):
        for i,(q,r) in enumerate(zip(stations,stations[1:])):
            a,b,c,d = [Vector(v) for v in (*q,*r)]
            count = max(1,round(max((a-c).length,(b-d).length)/1.017))
            for k in range(count):
                def pt(u,t):
                    x,y = a.lerp(b,u).lerp(c.lerp(d,u),(k+t)/count)
                    return x,y,grade(x,y)+.015
                for u in (0.,.5):
                    vs = [pt(u+.001,.004),pt(u+.499,.004),pt(u+.499,.996),pt(u+.001,.996)]
                    site.add(vs,[(0,1,2,3)],pave)
                    metrics['paving'] += 1
    ribbon([((-247.091,-576.952),(-248.171,-574.842)),
            ((-247.968,-577.986),(-250.615,-577.934)),
            ((-250.367,-581.359),(-252.651,-580.751)),
            ((-252.849,-584.682),(-254.377,-583.164)),
            ((-253.806,-586.042),(-255.694,-585.315)),
            ((-254.319,-587.782),(-256.747,-587.285)),
            ((-254.319,-588.471),(-256.828,-588.131)),
            ((-254.317,-592.914),(-256.821,-592.932))])
    walk([(-256.482,-592.932),(-256.482,-595.051)],3.51,2)
    ribbon([((-214.417,-585.065),(-216.39,-586.169)),
            ((-214.171,-586.314),(-216.341,-586.858)),
            ((-213.846,-589.803),(-216.141,-589.801))])
    walk([(-226.892,-614.883),(-226.892,-633.359)],1.802,2)
    walk([(-235.521,-637.423),(-235.521,-614.271)],2.173,4)
    walk([(-235.52,-614.275),(-235.537,-611.697)],2.171,4)
    walk([(-237.487,-611.608),(-236.595,-611.608)],1.92,2)
    for x in (-236.594,-234.437):
        ys = np.linspace(-637.292,-614.392,15)
        zs = [grade(x,y) for y in ys]
        for y,z in zip(ys,zs):
            steel.stem((x,y,z-.131),(x,y,z+1.036),.026,.026,enamel,9)
            steel.stem((x,y,z-.048),(x,y,z+.084),.079,.079,metal,9)
        for y0,y1,z0,z1 in zip(ys,ys[1:],zs,zs[1:]):
            for t in (.217,.607,1.041):
                steel.stem((x,y0,z0+t),(x,y1,z1+t),.022,.022,enamel,9)
            v0,v1 = Vector((x,y0,z0)),Vector((x,y1,z1))
            ctr = (v0+v1)*.5
            rot = Matrix.Rotation(atan2(z1-z0,y1-y0),3,'X')
            site.box(ctr,(.158,(v1-v0).length+.002,.211),base,rot)
            collider('Ramp rail',ctr+Vector((0,0,.462)),(.112,(v1-v0).length,1.217),rot)
    # Campus plaque and sleeved path lights. The GIS bollard in the centre
    # of the service lane is already present in the inherited street layer.
    xx,yy = -218.047,-589.419
    z = grade(xx,yy)
    sign = span((xx+.712,yy),(xx-.712,yy))
    sign.box(fixtures,0,.712,z+.931,.202,1.421,1.708,blue)
    sign.box(site,0,.712,z+.077,.314,1.569,.306,base)
    for title,body,t,w in [('Name','Stores Road',1.16,1.082),('Suffix','Annex',.961,.549),
                            ('University','UBC',1.565,.454),('Number','6368',.519,.359)]:
        draw('Annex '+title,body,sign,.106,.713,z+t,w,enamel)
    collider('Annex sign',(xx,yy,z+.892),(1.438,.219,1.791))
    for x,y in [(-253.751,-587.862),(-249.112,-580.987),(-257.63,-587.257),
                (-213.107,-588.191)]:
        z = grade(x,y)
        for low,high,r,mat in [(-.086,.048,.121,base),(.039,.744,.099,grey),
                               (.738,.815,.096,enamel),(.808,.883,.106,carbon)]:
            fixtures.stem((x,y,z+low),(x,y,z+high),r,r,mat,16)
        collider('Walk light',(x,y,z+.415),(.194,.194,.938))

    for f,title in [(walls,'Survey and recessed bays'),(glass,'Exterior glazing'),
                    (bars,'Fenestration'),(roof,'Roofs and ventilation'),
                    (woodwork,'Timber and lintels'),(steel,'Metalwork and ramp'),
                    (fixtures,'Service furniture'),(site,'Concrete and paths')]:
        ob = gm.asset(col,'Stores | '+title,f,origin=np.mean(f.v,axis=0))
        ob.parent = frame
        if f is walls:
            ob['collider'] = 'mesh'
    for name,x,y,look,lens in [
        (VIEWS[0],-249.841,-577.724,(-257.814,-594.32,87.58),24.76),
        (VIEWS[1],-215.458,-575.594,(-214.894,-594.293,92.478),23.63),
        (VIEWS[2],-235.152,-639.554,(-225.952,-627.832,90.124),19.318)]:
        camera(col,name,(x,y,grade(x,y)+1.642),look,lens).parent = frame
    assert set(map(int,doors)) == set(DOORS)
    return dict(uids=[row[0] for row in SURVEYS.values()],cameras=list(VIEWS),
                source_points=len(h)+len(a)+len(b),outline_fit_m=round(max(eh,ea,eb),6),
                ridge_count=bays,doors=doors,meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
