"""C.K. Choi Building, Institute of Asian Research at 1855 West Mall.

Five distinct curved clerestories rise from the red-brick wings around the
concrete entrance. The kink in the southern wing follows UBC's plan.
"""
import random
from math import sin, cos, pi

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('ChoiWest','ChoiSouth','ChoiCourt')
RING = [(-277.676,182.055),(-277.673,184.610),(-284.991,184.621),
        (-285.036,174.474),(-283.916,174.473),(-283.945,144.130),
        (-286.097,144.132),(-286.106,134.048),(-287.417,134.049),
        (-287.420,130.903),(-284.332,130.899),(-284.343,119.937),
        (-285.447,119.939),(-285.450,116.694),(-284.059,116.692),
        (-285.946,95.727),(-279.652,95.206),(-279.437,97.450),
        (-276.380,97.189),(-274.769,115.943),(-273.474,115.891),
        (-273.440,119.532),(-272.615,119.541),(-272.596,138.305),
        (-274.842,138.307),(-274.807,182.041)]
SCANS = dict(BASE)
KILN = {'Reclaimed':(1.182,.374,.297),'Dark red':(.942,.241,.192),
        'Russet':(1.363,.512,.316),'Rose':(1.409,.711,.633)}
for name,rgb in KILN.items():
    SCANS['Choi | '+name] = ('Architecture/stone_brick_wall_001_base.jpg',list(rgb))


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_CHOI_'))
    assert shell['uid']=='VBL10338'
    frame = scene.objects['EPSG 32610 · Garden frame']
    col = group(scene,'West | C.K. Choi and the five atria','ChoiMall')
    col['source'] = 'VBL10338, VBST10423 + VBST10645. UBC Archives, SPPGA, TCLF photos, HRDEM.'
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('choi')
    rng = random.Random(10338)
    hull,brick,course,flash,panes,frames,piers,skin,soffit,seams,balcony,portal,entry,site = [
        Form() for _ in range(14)]
    stats = dict(atria=0,roof_strips=0,window_bays=0,balconies=0,brick_faces=0)
    entries = {}

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def wall(i):
        return span(RING[i],RING[(i+1)%len(RING)])

    def tint(name):
        label = 'Choi | '+name
        m = bpy.data.materials['IBLC | Ashlar'].copy()
        m.name = label
        socket = m.node_tree.nodes.get('Principled BSDF').inputs['Base Color']
        src = socket.links[0].from_socket
        rgb = m.node_tree.nodes.new('ShaderNodeMixRGB')
        rgb.blend_type = 'MULTIPLY'
        rgb.inputs[0].default_value = 1.
        rgb.inputs[2].default_value = (*(v/2.10 for v in KILN[name]),1.)
        m.node_tree.links.new(src,rgb.inputs[1])
        m.node_tree.links.new(rgb.outputs[0],socket)
        gm.materials[label] = m
        gm.meters[label] = 1.281
        return label

    red,dark,rust,rose = [tint(name) for name in KILN]
    variation = (red,red,red,red,red,dark,rust,red,rose)
    gm.basic('choi_alloy',(.627,.688,.762),.314,.492,'Choi | Folded metal')
    gm.basic('choi_stone',(.177,.188,.172),.814,.014,'Choi | Carved stone')
    zinc = 'choi_alloy'
    office = ['Street | Reflected daylight '+str(i) for i in range(5)]
    for key in office:
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = 1.

    # The lower north staircase is a separate structure in the height archive.
    end = (-274.815,171.844)
    back = (-283.919,171.848)
    tall = [back,*RING[5:25],end]
    low = [end,*RING[25:],*RING[:4],RING[4],back]
    prism(hull,RING,78.608,89.327,red)
    prism(hull,tall,89.317,90.312,red)
    prism(flash,tall,90.303,90.361,grey)
    prism(flash,low,89.307,89.427,grey)
    for ring,h in [(tall,90.437),(low,89.532)]:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            w = span(a,b)
            w.box(flash,-.067,w.span/2,h-.122,.219,w.span,.233,red)
            w.box(flash,-.051,w.span/2,h,.316,w.span,.058,zinc)

    def bond(w,d,a,b,low,top):
        # Explicit running bond at close distances. Use the scan on returns.
        m = max(1,round((top-low)/.086))
        n = max(2,round((b-a)/.241))
        for j in range(m):
            z,h = low+(top-low)*j/m,low+(top-low)*(j+1)/m
            for k in range(n+j%2):
                first = a+(b-a)*(k-.5*(j%2))/n
                left,right = max(a,first)+.006,min(b,first+(b-a)/n)-.006
                w.sheet(course,d+rng.uniform(.001,.004),left,right,z+.005,h-.004,rng.choice(variation))
                stats['brick_faces'] += 1

    def light(w,d,a,b,z,h,n,material=None,transom=False):
        for j in range(n):
            u,v = a+j*(b-a)/n,a+(j+1)*(b-a)/n
            w.sheet(panes,d,u,v,z,h,material or rng.choice(office))
            w.box(frames,d+.029,u,(z+h)/2,.087,.056,h-z,letter)
        w.box(frames,d+.029,b,(z+h)/2,.087,.061,h-z,letter)
        for t in ([z,h-.468,h] if transom else [z,h]):
            w.box(frames,d+.039,(a+b)/2,t,.107,b-a+.077,.063,letter)
        stats['window_bays'] += 1

    def bay(w,u,width,n=2,d=.076,side=False,short=False):
        a,b = u-width/2,u+width/2
        w.box(brick,d-.046,u,85.654,.126,width+.106,9.056,cast)
        for j,(z,H) in enumerate([(81.121,83.607),(84.545,86.978),(87.843,90.044)]):
            if short and j==2:
                H = 89.178
            light(w,d+.043,a,b,z,H,n,transom=side and j==1)
            w.box(frames,d+.063,u,z-.056,.239,width+.128,.116,pale[1])
        h = 89.227 if short else 90.122
        N = max(1,round((width+.102)/.081))
        for i in range(N):
            v = u+(i-(N-1)/2)*(width+.102)/N
            w.sheet(brick,d+.082,v-.037,v+.037,h,h+.194,rng.choice(variation))

    def rail(w,u,W):
        w.box(balcony,.61,u,83.939,1.568,W+.197,.39,pale[1])
        w.box(balcony,1.412,u,84.083,.084,W+.264,.113,zinc)
        N = round(W/.152)
        for i in range(N+1):
            v = u+W*(i/N-.5)
            balcony.stem(w.p(1.361,v,84.107),w.p(1.361,v,85.064),.019,.019,al,7)
        for t in (84.207,85.056):
            balcony.stem(w.p(1.362,u-W/2,t),w.p(1.362,u+W/2,t),.034,.034,al,8)
        for s in (-1,1):
            v = u+s*W/2
            balcony.stem(w.p(.192,v,85.056),w.p(1.369,v,85.056),.039,.039,al,8)
            for j in range(8):
                a = .267+j*.143
                balcony.stem(w.p(a,v,84.087),w.p(a,v,85.057),.021,.021,al,7)
        stats['balconies'] += 1

    def atrium(w,u,depth):
        """Transverse zinc standing seams, tip up on the north side."""
        radius = 4.918
        def curve(t):
            return 97.361-(radius**2-(t+1.309)**2)**.5
        H = 90.357
        # Eaves at the front and back of each atrium are open below the lips.
        for j in range(26):
            a = -3.019+6.038*j/26
            b = -3.019+6.038*(j+1)/26
            A,B = curve(a),curve(b)
            vs = [w.p(d,u+t,h+dz) for dz in (-.183,0.) for d,t,h in
                  ((-depth,a,A),(1.213,a,A),(1.213,b,B),(-depth,b,B))]
            skin.add(vs,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],zinc)
            soffit.add(vs[:4],[(0,3,2,1)],pale[1])
            for d in (1.189,-depth+.025):
                seams.stem(w.p(d,u+a,A-.067),w.p(d,u+b,B-.067),.102,.102,al,8)
            for k in range(16):
                d = -depth+(k+.5)*(depth+1.215)/16
                seams.stem(w.p(d,u+a,A+.009),w.p(d,u+b,B+.009),.018,.018,letter,5)
            stats['roof_strips'] += 1
        # Projecting brick jambs, full-height vertical glass and vent.
        bay(w,u,2.663,3,.387)
        for s in (-1,1):
            v = u+s*1.78
            top = curve(s*1.78)-.112
            w.box(piers,.284,v,(top+80.094)/2,.832,.827,top-80.094,red)
            bond(w,.701,v-.411,v+.411,80.391,84.304)
            w.box(piers,-depth*.431,v,(top+H)/2,depth-.282,.491,top-H,cast)
            for j in range(9):
                w.box(piers,-depth*.476,v+s*.262,91.054+j*.086,
                      depth-1.723,.109,.052,al)
        light(w,.421,u-1.346,u+1.346,90.102,90.843,3,blue[4])
        for d,rev in ((.416,False),(-depth+.391,True)):
            for j in range(9):
                a,b = -1.346+j*2.692/9,-1.346+(j+1)*2.692/9
                vs = [w.p(d,u+t,h) for t,h in ((a,90.817),(b,90.817),
                                                (b,curve(b)-.18),(a,curve(a)-.18))]
                panes.add(vs,[(3,2,1,0) if rev else (0,1,2,3)],blue[3])
                if j%3==0:
                    frames.stem(vs[0],vs[3],.048,.048,letter,4)
                frames.stem(vs[2],vs[3],.101,.101,letter,4)
        stats['atria'] += 1

    # DSM maxima at Garden y about 105, 115, 151, 160 and 170.
    for i,places,depth in [(18,[5.316,14.719],9.774),(24,[10.247,19.815,29.384],9.583)]:
        w = wall(i)
        bond(w,.005,0,w.span,80.405,81.093)
        for u in places:
            atrium(w,u,depth)
        for j,(a,b) in enumerate(zip(places,places[1:])):
            c = (a+b)/2
            bay(w,c-1.309,1.941,side=True)
            bay(w,c+1.309,1.941,side=True)
            rail(w,c,4.723)
            flash.stem(w.p(.199,c,80.388),w.p(.199,c,90.174),.051,.054,al,8)
        if i==18:
            bay(w,1.423,1.918,side=True)
            bay(w,17.791,1.297,1)
        else:
            for v in (1.437,4.432,7.079):
                bay(w,v,1.898,side=True)
            for v in (32.744,35.931,39.006,42.119):
                bay(w,v,1.926,side=True,short=v>33.5)
            rail(w,34.226,4.784)
    for i,n in ((1,2),(2,3),(4,9),(6,3),(10,3),(14,6)):
        w = wall(i)
        for j in range(n):
            v = (j+.5)*w.span/n
            bay(w,v,1.681 if i in (2,6,10) else 2.083,2,
                short=i in (1,2) or (i==4 and j==0))
    for i in (12,15,16,20):
        w = wall(i)
        w.box(piers,.057,w.span/2,85.482,.128,w.span,9.971,pale[1])
        for u in (.168,w.span-.168):
            w.box(piers,.134,u,85.482,.038,.048,9.973,grey)
    # Entrance with projecting concrete surround and upper meeting-room box.
    w = wall(22)
    for c in (1.964,5.307,8.63,16.407):
        bay(w,c,2.093,side=True)
    bond(w,.007,0,w.span,80.467,81.106)
    rail(w,5.394,6.982)
    u = 12.075
    z = grade(w.p(.393,u,0).xy)
    for s in (-1,1):
        c = u+s*2.246
        w.box(piers,.438,c,z+1.441,.942,.758,2.966,red)
        bond(w,.914,c-.378,c+.378,z,z+2.882)
        w.box(portal,.612,c,z+3.081,1.431,.796,.677,pale[1])
        w.box(portal,.617,c,87.497,1.446,.619,7.789,pale[1])
        post = u+s*1.737
        w.box(portal,1.146,post,83.711,.221,.127,.292,al)
        portal.stem(w.p(.736,post,z+2.649),w.p(.736,post,z+2.882),
                    .114,.174,letter,10)
    for a,b in ((83.683,84.396),(87.299,88.231),(90.871,91.489)):
        w.box(portal,.641,u,(a+b)/2,1.467,4.91,b-a,pale[1])
    for a,b in ((84.38,87.312),(88.212,90.862)):
        light(w,1.276,u-1.931,u+1.931,a,b,3,blue[4],True)
    w.box(portal,.672,u,91.589,1.579,5.17,.224,zinc)
    # The upper glazing caps a square meeting room with an octagonal light.
    w.box(portal,-2.247,u,91.524,5.419,5.174,.322,pale[2])
    apex = w.p(-2.123,u,92.975)
    for k in range(8):
        a,b = pi*(k+.5)/4,pi*(k+1.5)/4
        pts = [w.p(-2.123+2.462*cos(t),u+2.462*sin(t),z)
               for t,z in ((a,91.668),(b,91.668),(b,91.972),(a,91.972))]
        flash.add(pts,[(0,1,2,3)],al)
        seams.stem(pts[2],pts[3],.048,.048,letter,8)
        seams.stem(pts[2],apex,.047,.047,letter,8)
        panes.add([pts[3],pts[2],apex],[(0,1,2)],blue[2])
    w.box(portal,1.387,u,84.015,.088,2.351,.296,navy)
    letters(portal,col,w,'1855  West Mall',1.444,u,84.018,2.075,letter)

    def door(w,u,idx,n=1,d=.196):
        z = grade(w.p(d+.211,u,0).xy)+.041
        W = n*.958
        entries[str(idx)] = [round(c,3) for c in w.p(d,u,z)]
        w.box(entry,d,u,z+1.235,.142,W+.118,2.495,letter)
        for j in range(n):
            v = u+(j-(n-1)*.5)*.958
            for a,b in ((.253,.786),(1.008,2.162)):
                w.sheet(entry,d+.085,v-.387,v+.387,z+a,z+b,blue[5])
            w.box(entry,d+.124,v+(.386 if j==0 else -.386),z+.98,.136,.076,.315,al)
        w.sheet(entry,d+.083,u-W/2,u+W/2,z+2.264,z+2.451,blue[4])
        w.box(entry,d+.219,u,z,.461,W+.126,.071,pale[1])

    light(w,.173,u-1.838,u+1.838,z+.045,z+2.784,4,blue[5],True)
    door(w,u,757,2,.324)
    for i,c,idx in ((15,5.661,1122),(17,1.844,1123),(0,.655,1124),
                    (8,1.337,1125),(9,2.266,1126)):
        door(wall(i),c,idx)
    w = wall(23)
    for z in (81.782,85.341,88.338):
        light(w,.049,1.08,1.376,z,z+1.162,1,blue[4])
    w = wall(15)
    light(w,.147,1.648,4.943,88.474,89.019,3,blue[5])
    w = wall(24)
    for k in range(4):
        u = 1.429+1.023*k
        z = grade(w.p(.841,u,0).xy)
        for d in (.423,1.263):
            site.stem(w.p(d,u,z-.069),w.p(d,u,z+.503),.032,.032,al,7)
        for j in range(10):
            arc = [w.p(.843+.42*cos(t),u,z+.503+.42*sin(t))
                   for t in (j*pi/10,(j+1)*pi/10)]
            site.stem(*arc,.032,.032,al,7)
    w = wall(22)
    u = 12.075
    # Approximate silhouette at either side of the entrance. No scanned art.
    for s in (-1,1):
        v = u+s*2.157
        h = grade(w.p(1.258,v,0).xy)
        for depth,width,H,a in [(.739,.664,.167,.089),(.653,.598,.424,.381),
                                (.777,.685,.119,.635)]:
            w.box(site,1.308,v,h+a,depth,width,H,'choi_stone')
        for d,t,H,a,b,c in [(1.26,0.,.938,.301,.272,.416),
                             (1.452,-.018,1.245,.247,.253,.264),
                             (1.646,-.027,1.198,.161,.173,.131),
                             (1.497,.159,.857,.124,.126,.164),
                             (1.497,-.159,.857,.124,.126,.164)]:
            site.crown(w.p(d,v+t,h+H),(a,b,c),'choi_stone',rng,2)
    for f,title in [(hull,'Masonry wings'),(brick,'Sandstone bands'),(course,'Running bond'),
                    (flash,'Roof membrane'),(panes,'Office glazing'),(frames,'Window frames'),
                    (piers,'Atria walls'),(skin,'Curved roofs'),(soffit,'Eave lining'),
                    (seams,'Standing seams'),(balcony,'Balconies'),(portal,'Entrance tower'),
                    (entry,'Doors'),(site,'Stone pedestals')]:
        o = gm.asset(col,'Choi | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (hull,piers,site):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-254.937,119.287,(-274.983,142.831,86.461),25.919),
        (VIEWS[1],-260.158,89.104,(-275.041,108.096,86.261),25.671),
        (VIEWS[2],-262.338,130.519,(-272.588,131.612,85.194),19.714)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10338',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)
