"""Civil & Mechanical Laboratories, the enclosed ridge and EERF.

One parent footprint with four very different roof levels. The Applied
Science Lane bridge south of the wall belongs to v021 CivilMall.
See Documentation/Research/EastEngineering_Laboratories.md.
"""
from math import atan2, ceil, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
from EastEngineering_Design import Face
from EastEngineering_Brimacombe import _lettering, _volume
from Maquette import Form
import Garden_Materials as gm


MODULE = 'LaboratoryMall'
UID = 'VBL10330'
VIEWS = ('LaboratoryNorth','LaboratoryEast','LaboratorySouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CEML | Powdery oxide': (CAST,[.853,.301,.126]),
    'CEML | Iron brown': (CAST,[.554,.202,.116]),
    'CEML | Weathering steel': (CAST,[.717,.256,.134]),
    'CEML | Base wash': (CAST,[.461,.183,.077]),
    'CEML | Scuffed plinth': (CAST,[1.131,1.088,.997]),
    'CEML | Wood canopy': ('Architecture/fine_grained_wood_base.jpg',[2.187,1.352,.653]),
}
P = [(107.2594,-534.3442),(107.2763,-521.1382),(96.5118,-521.1115),
     (96.5220,-534.5073),(87.6722,-534.5265),(87.7147,-555.1911),
     (80.3042,-555.1849),(80.3061,-555.8379),(79.2312,-555.8375),
     (79.2363,-552.2843),(83.7196,-552.2995),(83.7233,-539.8553),
     (79.4690,-539.8600),(79.5471,-520.9976),(65.7358,-521.0149),
     (65.7436,-555.4902),(62.2563,-555.4816),(62.2564,-548.1586),
     (49.8578,-548.1456),(49.8607,-551.1219),(44.1466,-551.1206),
     (44.1447,-548.5277),(36.9545,-548.5322),(36.9536,-545.4023),
     (33.8983,-545.4020),(33.8957,-551.2277),(7.3421,-551.3336),
     (7.3685,-548.2380),(-5.0701,-548.2115),(-5.1337,-586.5099),
     (97.3120,-586.4476),(97.2961,-573.7717),(93.1382,-573.7741),
     (93.1379,-570.9356),(104.9591,-570.9424),(104.9273,-555.2261),
     (107.9277,-555.2261),(107.9440,-534.3475)]


def edge(i):
    x,y = P[i]
    a,b = P[(i+1)%len(P)]
    return Face(x,y,atan2(b-y,a-x)),hypot(b-y,a-x)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'Engineering | Rusty Hut and earthquake research',MODULE)
    col['source_uid'] = UID
    col['sources'] = 'UBCV CEML, VSBL10204 and VSBL10205, HRDEM 1 m, UBC Archives, Ramsey Worden'
    stats = dict(uid=UID,doors={},cameras=list(VIEWS),ribs=0,glass_lights=0)
    rng = Random(10330)

    def ground(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,scale=1.):
        key = 'ceml_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = scale
        return key

    def coat(name,rgb,rough=.443,metal=.312):
        key = 'ceml_'+name
        gm.basic(key,rgb,rough,metal,'CEML | '+name)
        return key

    for tag,(source,tint) in SCANS.items():
        mat = bpy.data.materials['Garden | Cedar' if 'wood' in source else 'Garden | Coping'].copy()
        mat.name = tag
        mult = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mult.inputs[2].default_value = (*tint,1.)
        if 'plinth' not in tag and 'wood' not in source:
            bs = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Metallic'].default_value = .228
    red,brown,rust,stain,cast,timber = [use(tag,3.04) for tag in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    zinc,alum,slate,gasket,white,light = [use(n) for n in (
        'Learners | zinc','Garden | Aluminium','Garden | Slate','Street | Black gasket',
        'IBLC | Porcelain','Barber | Opal')]
    alloy = coat('Glacier grey',(.445,.468,.472),.383,.486)
    steel = coat('Blue black steel',(.035,.047,.058),.34,.452)
    navy = coat('Campus sign',(.005,.025,.112),.437,.091)
    lacquer = coat('Painted steel',(.268,.042,.019),.517,.263)
    dust = coat('Mottled putty',(.266,.234,.181),.537,.245)
    flashing = coat('Folded oxide',(.129,.041,.019),.551,.291)
    bodies,roof,skin,weather,flash,openings,panes,portal,signs = (Form() for _ in range(9))
    doors,vent,curved,canopy,braces,fixtures,paving,hort = (Form() for _ in range(8))

    def mesh(label,form,collision=False):
        ob = gm.asset(col,'CEML | '+label,form,0.,np.mean(form.v,axis=0))
        ob.parent = frame
        if collision:
            ob['collider'] = 'mesh'

    def stop(label,xyz,size):
        ob = bpy.data.objects.new('CEML | '+label,None)
        col.objects.link(ob)
        ob.parent = frame
        ob.location = xyz
        ob.empty_display_size = .07
        ob['collider'] = 'box'
        ob['size_m'] = size

    def span(form,a,b,width,height,mat):
        p,q = Vector(a),Vector(b)
        d = q-p
        axis = Matrix.Rotation(atan2(d.y,d.x),3,'Z') @ Matrix.Rotation(-atan2(d.z,d.xy.length),3,'Y')
        form.box((p+q)*.5,(d.length,width,height),mat,axis)

    def skin_run(f,a,b,lo,hi,finish=None,spacing=.151,offset=.027):
        """Bent trapezoidal sheet with a deep shadow at each return."""
        n = max(1,round((b-a)/spacing))
        step = (b-a)/n
        mat = finish
        for j in range(n):
            if j%7==0 and not finish:
                mat = rng.choice((brown,rust,rust,rust,red))
            x = a+j*step
            pts = ((0.,0.),(.46,0.),(.565,.044),(.892,.044),(1.,0.))
            coords = [f.point(x+u*step,offset+d,z) for z in (lo,hi) for u,d in pts]
            skin.add(coords,[(k,k+1,k+6,k+5) for k in range(4)],mat)
            if not finish and rng.random()<.13:
                t = rng.uniform(.074,.64)
                f.put(weather,x+.746*step,offset+.044,hi-.5*t,step*.206,.005,t,stain)
            stats['ribs'] += 1
        f.put(flash,(a+b)/2,offset+.029,hi,b-a+.063,.162,.105,alloy if finish else flashing)
        f.put(flash,(a+b)/2,offset+.021,lo,b-a+.017,.117,.063,alloy if finish else stain)

    def wall(i,h,mat=None,start=93.188):
        f,L = edge(i)
        f.put(flash,L/2,.002,92.704,L,.075,.974,cast)
        skin_run(f,0.,L,start,h,mat)
        for j in range(ceil(L/2.935)):
            u = j*2.935+.022
            if u<L:
                f.put(flash,u,.072,(start+h)/2,.048,.044,h-start,alloy if mat else flashing)

    def light_panel(f,u,d,z,width,height,clear=False):
        form = portal if clear else panes
        form.add([f.point(u+x*width/2,d,z+y*height/2) for x,y in
                  ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],glass[rng.choice((0,0,1,2,3,4))])
        stats['glass_lights'] += 1

    def windows(f,a,b,lo,hi,n,rows=1,d=.14,mat=None,clear=False):
        finish = mat or alloy
        w,h = (b-a)/n,(hi-lo)/rows
        f.put(openings,(a+b)/2,d-.041,(lo+hi)/2,b-a+.069,.072,hi-lo+.094,gasket)
        for i in range(n):
            for j in range(rows):
                light_panel(f,a+(i+.5)*w,d+.012,lo+(j+.5)*h,w-.052,h-.061,clear)
        for i in range(n+1):
            f.put(openings,a+i*w,d+.056,(lo+hi)/2,.059,.118,hi-lo+.104,finish)
        for j in range(rows+1):
            f.put(openings,(a+b)/2,d+.045,lo+j*h,b-a+.083,.119,.069,finish)
        f.put(flash,(a+b)/2,d+.086,lo-.062,b-a+.104,.247,.06,zinc)

    def grille(f,u,z,w,h,n,d=.158):
        f.put(vent,u,d-.031,z,w,.098,h,gasket)
        for i in range(n):
            f.put(vent,u,d+.014,z+(i+.5-n*.5)*h/n,w-.028,.122,h/n*.475,zinc)
        for sign in (-1,1):
            f.put(vent,u+sign*.5*w,d+.035,z,.065,.157,h+.085,alloy)

    def door(idx,x,y,angle,mat=None,view=True):
        f = Face(x,y,angle)
        z = ground(x,y)+.018
        finish = mat or lacquer
        stats['doors'][str(idx)] = [x,y,round(float(z),4)]
        f.put(doors,0.,.081,z+1.119,1.098,.129,2.258,finish)
        for s in (-1,1):
            f.put(openings,s*.542,.138,z+1.129,.089,.15,2.286,steel)
        f.put(openings,0.,.132,z+2.297,1.176,.176,.111,steel)
        f.put(flash,0.,.235,z+2.365,1.302,.356,.051,alloy)
        if view:
            f.put(openings,.012,.155,z+1.571,.612,.059,.849,steel)
            light_panel(f,.012,.197,z+1.571,.536,.787,True)
        f.put(flash,0.,.159,z+.169,.932,.051,.244,zinc)
        for j in range(3):
            f.put(flash,-.473,.201,z+.309+j*.773,.037,.056,.112,alloy)
        f.put(flash,.368,.183,z+1.104,.096,.064,.328,alum)
        for dz in (.969,1.235):
            f.put(flash,.367,.214,z+dz,.03,.15,.031,zinc)
        flash.stem(f.point(.365,.282,z+.954),f.point(.365,.282,z+1.249),.021,.021,alum,10)
        f.put(fixtures,.767,.158,z+1.273,.151,.103,.256,steel)
        f.put(fixtures,.767,.215,z+1.32,.108,.016,.055,light)
        return f,z

    # The workshop roof changes height along the south wall, and again
    # at the narrow spine immediately north of the glazed CEME bridge.
    base = 92.168
    _volume(bodies,P[5:36],base,95.726,brown)
    _volume(bodies,[P[28],(-5.107,-571.431),(47.277,-571.409),
                    (47.268,-569.87),(93.138,-569.852)]+P[33:36]+P[5:28],95.704,96.962,stain)
    _volume(bodies,[(-5.108,-571.397)]+P[29:33]+[(93.138,-569.86),
                    (47.271,-569.87),(47.268,-571.398)],95.69,99.708,rust)
    _volume(bodies,P[8:16]+[(65.746,-555.839)],96.951,100.294,brown)
    _volume(bodies,[(79.24,-570.933)]+P[33:36]+P[5:9],96.931,97.626,stain)
    _volume(bodies,[P[22],P[23],P[24],(33.91,-586.371),
                    (37.199,-586.382)],95.724,102.714,stain)
    # Low bays and metal parapets. Maintain the footprint's small set-ins.
    for i in (5,6,7,15,16,17,18,19,20,21,25,26,27):
        wall(i,97.033)
    for i in (8,9,10,11,12,13,14):
        wall(i,100.326)
    for i in (22,23,24):
        wall(i,102.713)
    for i in (29,30,31,32):
        wall(i,99.784)
    for i in (33,34,35):
        wall(i,97.694)
    west,L = edge(28)
    skin_run(west,0.,L,93.193,96.998)
    skin_run(west,23.195,L,96.995,99.783)
    west.put(flash,L/2,.046,92.813,L,.125,.765,cast)
    # Narrow continuous roof strips step up to the high hall.
    def deck(x0,x1,y0,y1,z):
        roof.box(((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.086),slate)
        for i in range(1,ceil((x1-x0)/2.433)):
            roof.box((x0+i*2.433,(y0+y1)/2,z+.049),(.032,y1-y0,.031),zinc)
        for y in (y0,y1):
            roof.box(((x0+x1)/2,y,z+.047),(x1-x0,.1,.102),alloy)
    deck(-5.044,97.272,-586.414,-573.849,99.741)
    deck(-5.056,93.115,-573.847,-571.421,99.744)
    deck(47.361,93.128,-571.42,-569.877,99.745)
    deck(-5.051,47.223,-571.387,-551.393,96.988)
    deck(47.224,79.234,-569.836,-555.548,96.991)
    deck(79.241,104.903,-570.869,-555.308,97.665)
    deck(65.809,79.397,-555.497,-521.102,100.317)
    deck(34.032,37.041,-586.252,-545.518,102.794)
    # North wall of the high shed, clerestories and rooftop monitors.
    for x0,x1,y in ((-5.097,33.881,-571.407),(37.232,47.27,-571.415),(47.271,93.121,-569.848)):
        f = Face(x1,y,pi)
        L = x1-x0
        skin_run(f,.017,L-.012,97.054,99.742)
        windows(f,.306,L-.368,98.272,99.299,round(L/2.68),1,.113,steel)
    for x0,x1,y,n in ((-4.,33.,-560.19,7),(38.,76.,-562.61,7),
                       (-4.,33.,-578.11,7),(38.,90.,-577.114,9)):
        h = 99.794 if y < -572. else 97.041
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n
            roof.box((x,y,h+.142),(1.369,3.721,.296),alloy)
            roof.box((x,y,h+.326),(1.238,3.618,.107),glass[1])
            for j in range(3):
                roof.box((x,y+(j-1)*1.74,h+.383),(1.275,.044,.04),alum)
    # The south run of the glazed bridge ends within the ridge wall.
    for x,y,a in ((37.188,-586.39,pi/2),(33.922,-551.237,-pi/2)):
        f = Face(x,y,a)
        skin_run(f,.02,35.19,99.118,102.718)
        windows(f,.187,35.039,100.124,102.146,25,1,.114,alloy,True)
        f.put(flash,17.618,.081,99.248,35.162,.204,.214,zinc)
    # VSBL10205. Split the base at the pair of short access routes on the
    # south end of MAL. Neither the wall nor its collision fills the lobby.
    _volume(bodies,[(104.928,-534.424),(104.921,-529.412),(107.266,-529.421)]
                    +P[1:4],base,96.508,alloy)
    _volume(bodies,P[:4],96.506,103.069,alloy)
    for i in (1,2):
        wall(i,103.129,alloy)
    mal,L = edge(0)
    skin_run(mal,.01,4.943,96.503,103.144,alloy)
    skin_run(mal,4.943,L,93.196,103.144,alloy)
    deck(96.57,107.223,-534.308,-521.167,103.108)
    roof.box((101.48,-525.291,104.498),(3.864,4.421,2.89),alloy)
    roof.box((101.48,-525.291,105.993),(4.019,4.598,.141),zinc)
    grille(Face(103.423,-527.52,pi/2),2.218,104.467,3.816,1.923,23,.031)
    mal.put(flash,9.128,.094,93.999,8.267,.132,2.566,slate)
    for j in range(4):
        windows(mal,5.678+j*1.96,6.237+j*1.96,94.372,94.928,1,1,.184,steel)
    windows(mal,6.081,11.982,96.412,101.93,4,3,.122,steel)
    windows(edge(1)[0],2.219,8.954,95.361,101.821,4,3,.125,steel)
    door(136,96.511,-533.809,-pi/2,dust,False)
    # VSBL10204. HRDEM elevation profile on the 1 m grid is convex
    # perpendicular to the two east-west end walls, with the ridge at x97.
    _volume(bodies,P[3:6]+P[36:]+[P[0]],base,104.231,alloy)
    def vault(x):
        return 106.586-.01479*(x-97.292)**2
    for j in range(55):
        x0 = 86.77+j*.414
        x1 = x0+.414
        z0,z1 = vault(x0),vault(x1)
        span(curved,(x0,-544.236,z0),(x1,-544.236,z1),21.87,.193,alloy)
        curved.box((x0,-544.236,z0+.104),(.045,21.85,.08),zinc)
        for y in (-533.312,-555.16):
            span(curved,(x0,y,z0-.067),(x1,y,z1-.067),.136,.342,steel)
        for y,xdir in ((-534.451,1),(-555.198,-1)):
            if x0<87.581 or x1>108.16:
                continue
            pts = [(x0,y,104.121),(x1,y,104.121),(x1,y,z1-.076),(x0,y,z0-.076)]
            curved.add(pts,[(0,1,2,3) if xdir<0 else (3,2,1,0)],alloy)
    for i in (3,4):
        wall(i,104.237,alloy)
    southlab = Face(87.708,-555.19,0.)
    skin_run(southlab,0.,20.192,97.702,104.252,alloy)
    windows(southlab,.652,19.621,101.032,103.992,10,2,.128)
    grille(southlab,12.415,99.438,4.706,1.657,19)
    door(174,91.954,-534.51,pi,alloy)
    for i,y in ((1230,-548.9495),(1231,-544.1629)):
        door(i,87.695,y,-pi/2,steel)

    # East Mall. The upper black frame is exposed, with steel X bracing
    # in front of the window band and a corrugated roof projecting above.
    east,L = edge(36)
    skin_run(east,.012,L-.016,93.216,104.253,alloy,.119)
    windows(east,.2,L-.191,101.241,104.073,10,2,.119,alloy)
    for j in range(42):
        east.put(skin,L*.5,.084,93.252+j*.094,L,.052,.066,alloy)
    windows(east,5.079,11.98,93.617,96.871,4,2,.163,steel,True)
    windows(east,16.782,18.958,93.401,97.041,2,2,.161,steel,True)
    for j in range(11):
        u = .142+j*(L-.292)/10
        east.put(braces,u,.318,101.061,.168,.234,6.593,steel)
        east.put(braces,u,.748,104.318,.173,1.533,.214,steel)
        span(braces,east.point(u,.343,102.883),east.point(u,1.242,104.226),.102,.139,steel)
        east.put(braces,u,.466,102.711,.213,.045,.35,zinc)
        for shift in (-.053,.053):
            braces.stem(east.point(u+shift,.475,102.687),east.point(u+shift,.512,102.687),
                        .022,.022,alum,6)
    for a,b in ((.142,4.25),(8.373,12.511),(16.62,L-.15)):
        for lo,hi in ((101.093,104.199),(104.199,101.093)):
            span(braces,east.point(a,.216,lo),east.point(b,.216,hi),.143,.157,steel)
    for u in (.19,L-.22):
        east.put(braces,u,.139,95.353,.388,.447,5.315,cast)
    for j in range(101):
        u = j*.218
        span(braces,(107.97,-555.157+u,vault(107.97)-.127),
                    (109.459,-555.157+u,vault(109.459)-.129),.109,.078,zinc)

    # Smaller bowed canopy. Cedar boards run back from the rim. The
    # timber struts stand on round concrete footings short of route 6499.
    def brow(u):
        return 98.524-.0094*(u-10.461)**2
    for j in range(128):
        a,b = j*L/128,(j+1)*L/128
        p,q = east.point(a,1.524,brow(a)),east.point(b,1.524,brow(b))
        span(canopy,p,q,3.09,.229,alloy)
        span(canopy,p-Vector((0.,0.,.151)),q-Vector((0.,0.,.151)),3.014,.091,timber)
        span(canopy,east.point(a,3.081,brow(a)),east.point(b,3.081,brow(b)),.085,.446,alloy)
        span(canopy,east.point(a,3.119,brow(a)+.202),
                    east.point(b,3.119,brow(b)+.202),.079,.074,zinc)
    for u in (2.594,7.751,12.966,18.17):
        pt = east.point(u,1.623,0.)
        h = ground(pt.x,pt.y)
        foot = Vector((pt.x,pt.y,h-.203))
        top = Vector((pt.x,pt.y,h+1.188))
        canopy.stem(foot,top,.35,.324,cast,24)
        canopy.stem(top-Vector((0.,0.,.076)),top+Vector((0.,0.,.058)),.337,.337,zinc,24)
        stop('Canopy post',(pt.x,pt.y,(brow(u)+h)*.5),(.514,.532,brow(u)-h))
        for d in (.312,1.642,2.841):
            span(canopy,top,east.point(u,d,brow(u)-.223),.207,.197,timber)
        east.put(canopy,u,1.565,brow(u)-.244,.207,2.947,.179,timber)
        east.put(fixtures,u+.423,2.632,brow(u)-.231,.294,.162,.08,light)

    # North entrance on route 1050 and the secondary exterior doors.
    main,z = door(360,41.0776,-548.5296,pi,steel)
    main.put(signs,0.,.181,z+2.827,3.654,.113,.671,navy)
    _lettering(col,signs,main,'CIVIL AND MECHANICAL',0.,.252,z+2.968,2.742,white)
    _lettering(col,signs,main,'ENGINEERING LABORATORIES',0.,.252,z+2.702,3.188,white)
    main.put(signs,1.697,.174,z+1.873,.731,.127,.337,slate)
    _lettering(col,signs,main,'2275',1.697,.252,z+1.878,.535,white)
    for i,x,y in ((147,63.3353,-586.466),(148,44.8576,-586.478),(1198,90.9282,-586.449),
                  (1199,49.6556,-586.476),(1200,39.5921,-586.485),(1197,94.4473,-570.938),
                  (1203,81.6928,-552.307)):
        door(i,x,y,0.,None,i not in (1197,1198,1200))
    door(175,79.231,-553.767,pi/2,dust,False)
    door(1204,79.232,-555.193,pi/2,dust,False)
    door(223,-5.132,-582.155,-pi/2,steel,False)
    door(1201,-5.083,-555.7816,-pi/2,steel)
    door(1202,78.136,-521.022,pi,steel)
    # Local hardware. The TIN remains the continuous walking surface.
    def flags(x0,x1,y0,y1,n,m):
        step,run = (x1-x0)/n,(y1-y0)/m
        for i in range(n):
            for j in range(m):
                xx = np.linspace(x0+i*step+.005,x0+(i+1)*step-.005,4)
                yy = np.linspace(y0+j*run+.005,y0+(j+1)*run-.005,4)
                pts = [(x,y,ground(x,y)+.019) for x in xx for y in yy]
                paving.add(pts,[(k,k+4,k+5,k+1) for k in range(12) if k%4<3],cast)
    flags(39.701,42.487,-548.483,-542.036,2,5)
    flags(45.163,55.477,-588.305,-586.518,8,1)
    flags(107.962,110.018,-550.504,-534.352,2,12)
    flags(110.023,111.589,-570.811,-521.232,1,35)
    flags(107.293,110.013,-534.34,-529.461,2,3)
    flags(105.037,107.289,-534.324,-529.472,2,3)
    for x,y in ((43.605,-587.71),(41.06,-542.799),(110.562,-551.147),(110.729,-531.651)):
        h = ground(x,y)+.025
        fixtures.box((x,y,h),(.434,.55,.026),slate)
        for j in range(9):
            fixtures.box((x-.198+.05*j,y,h+.019),(.021,.532,.017),zinc)
    # Dense foliage under the north planter and central East Mall walk.
    leaf = coat('Evergreen',(.025,.075,.021),.773,.026)
    tip = coat('New growth',(.13,.229,.052),.808,.01)
    for x0,x1,y0,y1,count in ((105.319,109.446,-569.144,-556.378,182),
                              (107.597,108.528,-528.581,-521.427,51),
                              (37.39,39.11,-548.06,-543.426,55),
                              (42.991,45.254,-547.813,-543.255,58)):
        for i in range(count):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            h = ground(x,y)
            p = Vector((x,y,h-.032))
            q = Vector((x+rng.uniform(-.092,.092),y+rng.uniform(-.124,.124),h+rng.uniform(.275,.756)))
            hort.stem(p,q,.011,.005,brown,5)
            for j in range(10):
                R = Matrix.Rotation(2.399*j+i,3,'Z')
                a = p.lerp(q,.216+.082*j)
                v = R @ Vector((rng.uniform(.09,.264),0.,rng.uniform(-.067,.129)))
                w = R @ Vector((0.,rng.uniform(.038,.078),.019))
                hort.add([a,a+v*.436-w,a+v,a+v*.452+w],[(0,1,2),(0,2,3)],
                         tip if j>=8 and i%2 else leaf)

    # Paired glazed leaves at the north court, flanking the mapped point.
    for shift in (-.523,.523):
        main.put(openings,shift,.192,z+1.2,1.021,.13,2.373,alloy)
        light_panel(main,shift,.272,z+1.229,.887,2.063,True)
        main.put(flash,shift,.31,z+1.048,.873,.094,.069,alum)
        main.put(flash,shift,.319,z+.132,.949,.083,.178,zinc)
        u = .158 if shift>0. else -.158
        flash.stem(main.point(u,.384,z+.738),main.point(u,.384,z+1.451),.023,.023,alum,10)
        main.put(doors,shift,.103,z+1.227,1.021,.152,2.298,steel)
    core,tall = edge(23)
    core.put(flash,tall/2,.099,97.416,tall+.121,.238,10.605,cast)
    for h in (94.728,97.499,100.214):
        core.put(flash,tall/2,.214,h,tall+.121,.024,.019,slate)
    # South loading door, smaller shutters, weatherhead and paired lamps.
    blue = coat('Roller blue',(.038,.123,.281),.415,.218)
    pale = coat('Faded blue',(.184,.347,.446),.487,.162)
    lane = Face(0.,-586.49,0.)
    lane.put(openings,42.182,.126,95.149,3.842,.158,4.881,steel)
    for j in range(37):
        lane.put(flash,42.184,.205,92.817+j*.127,3.621,.064,.115,blue)
    lane.put(flash,42.19,.322,97.611,4.029,.462,.509,blue)
    lane.put(flash,42.19,.548,97.834,4.157,.097,.075,zinc)
    for u in (39.592,44.858,49.656):
        lane.put(flash,u,.18,93.837,.879,.052,2.137,pale)
        lane.put(flash,u+.365,.216,93.805,.093,.066,.243,alum)
    for u in (39.411,44.943):
        lane.put(fixtures,u,.331,96.369,.237,.602,.166,steel)
        lane.put(fixtures,u,.461,96.291,.198,.259,.058,light)
    for a,b,d,h in ((37.522,39.108,.121,96.726),(39.114,45.369,.158,98.241),
                    (45.369,52.217,.123,96.628)):
        fixtures.stem(lane.point(a,d,h),lane.point(b,d,h),.038,.038,steel,9)
        fixtures.stem(lane.point(b,d,h),lane.point(b,d,93.092),.038,.038,steel,9)
    for a,b in ((-5.041,34.188),(37.28,97.324)):
        lane.put(flash,(a+b)*.5,.083,99.797,b-a,.3,.167,white)
    for j in range(6):
        x,y = 45.766+j*1.513,-588.279
        z0 = ground(x,y)
        fixtures.stem((x,y,z0-.037),(x,y,z0+.962),.027,.027,brown,9)
        if j:
            for h in (.462,.961):
                fixtures.stem((x-1.513,y,ground(x-1.513,y)+h),(x,y,z0+h),.025,.025,brown,10)
    stop('Loading guard',(49.549,-588.279,ground(49.549,-588.279)+.478),(7.579,.045,.96))
    # Long gridded lights at the southeast end. Horizontal lapped sheets
    # catch the light along East Mall. Piers stay on the GIS corners.
    eastlow,W = edge(34)
    for i in range(26):
        eastlow.put(skin,W*.5,.077,93.272+i*.166,W,.077,.133,rust if i%8 else brown)
    windows(eastlow,.531,9.543,93.521,95.877,7,3,.17,steel)
    windows(edge(33)[0],3.43,11.542,93.547,95.901,7,3,.146,steel)
    for u in (9.85,14.391):
        grille(eastlow,u,96.561,1.672,.756,9,.202)
    # West face. Short shed, canopy, ID strip and the blue service door.
    wc = Face(-5.115,-552.736,-pi/2)
    wc.put(signs,0.,.179,95.906,2.774,.101,.321,navy)
    _lettering(col,signs,wc,'ENGINEERING LABORATORIES',0.,.248,95.913,2.479,white)
    for j in range(35):
        u = .141*j
        span(canopy,wc.point(u,.092,96.101),wc.point(u,1.926,95.72),.137,.09,alloy)
    for u in (0.,2.394,4.788):
        span(canopy,wc.point(u,.013,95.228),wc.point(u,1.738,95.756),.071,.091,steel)
    west.put(flash,33.942,.184,93.856,.881,.054,2.137,pale)
    # Entrance inset at the join of the 2003 EERF and the smaller north
    # building. Timber soffit below an arched metal fascia on twin posts.
    lab = Face(104.961,-532.285,pi/2)
    lab.put(doors,0.,.054,94.511,4.836,.096,3.791,steel)
    for sign in (-1,1):
        u = sign*.526
        lab.put(openings,u,.119,93.964,1.046,.148,2.383,steel)
        light_panel(lab,u,.216,94.009,.906,2.039,True)
        lab.put(flash,u,.263,93.841,.952,.08,.066,steel)
        lab.put(flash,sign*.147,.339,93.936,.044,.076,.637,alum)
        windows(lab,min(sign*1.119,sign*1.626),max(sign*1.119,sign*1.626),
                92.852,95.174,1,1,.214,steel,True)
        u = sign*1.911
        p = lab.point(u,3.651,0.)
        h = ground(p.x,p.y)
        canopy.stem((p.x,p.y,h-.102),(p.x,p.y,96.084),.16,.16,cast,16)
        stop('Entry column',(p.x,p.y,(96.084+h)/2),(.29,.29,96.084-h))
    for i in range(31):
        u0,u1 = -2.089+i*.157,-2.089+(i+1)*.157
        a0,a1 = 96.437-.082*u0*u0,96.437-.082*u1*u1
        span(canopy,lab.point(u0,2.174,a0),lab.point(u1,2.174,a1),4.389,.141,alloy)
        span(canopy,lab.point(u0,4.378,a0),lab.point(u1,4.378,a1),.123,.347,white)
    lab.put(signs,.228,3.673,95.761,3.886,.134,.501,steel)
    _lettering(col,signs,lab,'2225',.228,3.758,95.765,.93,white)

    mesh('Four workshop volumes',bodies,True)
    mesh('Door leaves',doors,True)
    mesh('Standing and horizontal seams',skin)
    mesh('Panel weathering',weather)
    mesh('Drips and hardware',flash)
    mesh('Pressure frames',openings)
    mesh('Workshop glazing',panes)
    mesh('Entry and bridge glass',portal)
    mesh('Identification',signs)
    mesh('Roofs and monitors',roof)
    mesh('EERF barrel vault',curved)
    mesh('Timber and metal canopies',canopy)
    mesh('Expressed framing',braces)
    mesh('Mechanical louvers',vent)
    mesh('Loading area and drains',fixtures)
    mesh('Concrete approaches',paving)
    mesh('Foundation foliage',hort)
    for label,x,y,target,lens in (
            (VIEWS[0],43.337,-538.069,(40.877,-548.528,95.599),23.641),
            (VIEWS[1],116.859,-529.871,(107.838,-537.209,97.299),19.338),
            (VIEWS[2],48.612,-595.704,(40.504,-586.393,96.471),21.047)):
        camera(col,label,(x,y,ground(x,y)+1.64),target,lens).parent = frame
    stats['colliders'] = sum('collider' in o for o in col.objects)
    return stats
