"""First Nations Longhouse and Xwi7xwa Library. Exterior in Garden metres.

One local axis follows the built south facade. The ruled roof changes pitch
along the clerestory. The adjacent library is partly below existing terrain.
"""
from math import cos, sin, pi, tau
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('LonghouseArrival','LonghouseGable','LonghouseCourt')
PLAN = [(67.430,30.021),(61.411,30.001),(61.167,36.133),(-21.669,36.142),
        (-21.669,30.022),(-25.691,30.004),(-25.691,19.262),(-6.588,19.288),
        (-6.588,9.459),(-.053,9.406),(0.,0.),(23.733,0.),(23.782,17.746),
        (30.759,17.741),(30.664,19.276),(52.534,19.281),(52.509,20.369),
        (67.502,20.781)]
SCANS = dict(BASE)
TIMBER = [('Hewn',(1.158,.829,.547)),('Iron grey',(.771,.618,.534)),
          ('Split',(.856,.715,.653)),('Silver',(1.366,1.189,1.013)),
          ('End grain',(2.057,1.536,1.121)),('Rib',(1.186,.826,.572))]
for name,rgb in TIMBER:
    SCANS['Longhouse | '+name] = ('Architecture/fine_grained_wood_base.jpg',list(rgb))


def xy(x,y):
    return (-354.095+.88294755*x+.46947164*y,-59.507-.46947164*x+.88294755*y)


def pt(x,y,z):
    return Vector((*xy(x,y),z))


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_FNLH_'))
    assert shell['uid']=='VBL10386'
    col = group(scene,'West | First Nations Longhouse and library','LonghouseMall')
    col['source'] = 'UBC VBL10386 + VSBL10042, VBST10649, 10650 and 10754, HRDEM'
    col['terrain_note'] = 'Library door and part of the north arcade obscured by DTM'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('lh')
    gm.basic('lh_patina',(.241,.274,.269),.457,.408,'Longhouse | Zinc')
    gm.basic('lh_rose',(.541,.228,.167),.398,.491,'Longhouse | Copper')
    gm.basic('lh_sea',(.167,.311,.296),.198,.371,'Longhouse | Sea')
    gm.basic('lh_pine',(.039,.112,.098),.187,.436,'Longhouse | Pine')
    rng = random.Random(10386)
    hull,slab,roof,seam,rounds,planks,glass,bars,doors,library,poles,guards,site = [
        Form() for _ in range(13)]
    windows = (blue[5],blue[1],'lh_pine','lh_pine',blue[4])
    entrances = {}
    counts = dict(rafters=0,planks=0,curtain_panes=0,library_sectors=0)

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def wall(i):
        return span(xy(*PLAN[i]),xy(*PLAN[(i+1)%len(PLAN)]))

    def timber(name):
        label = 'Longhouse | '+name
        m = bpy.data.materials['Garden | Cedar'].copy()
        m.name = label
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[label][1],1)
        gm.materials[label] = m
        gm.meters[label] = 2.762
        return label

    hewn,iron,split,silver,endgrain,rib = [timber(k) for k,_ in TIMBER]
    logs = [hewn,iron,split,iron,silver]
    zinc,copper = 'lh_patina','lh_rose'
    prism(hull,[xy(x,y) for x,y in PLAN],75.717,80.937,iron)

    def patch(f,points,material,depth=.2,under=None):
        # Several roof strips are ruled surfaces with a genuinely twisted
        # profile. Use the same diagonal on both skins of each strip.
        vs = [pt(x,y,z+d) for d in (-depth,0.) for x,y,z in points]
        f.add(vs,[(4,5,6),(4,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
        f.add(vs[:4],[(0,2,1),(0,3,2)],under or material)

    def height(x,y):
        # DSM y=19 global ridge, full pitch west of the entrance. The
        # low copper flank reverses the eave slope beyond the saddle.
        t = min(1.,max(0.,(x-20.5)/32.))
        s = t*t*(3.-2.*t)
        front = 88.433-5.617*s+.098*max(0.,x-53.)
        back = 81.329+1.113*s
        high = front+(back-front)*(y-19.28)/16.86
        return high+1.753*s*sin(pi*(y-19.28)/16.86)

    strips = 103
    for j in range(strips):
        x = -26.338+j*94.556/strips
        b = x+94.556/strips
        start = 17.738 if x<52.5 else 18.894
        last = 30.882 if x<-21.669 or x>61.168 else 36.966
        # Continuous narrow rooflight on the back pitch.
        cut = min(29.619,last-1.662)
        for y,t,material in [(start,22.51,zinc),(22.51,25.93,zinc),
                             (25.93,cut,zinc),(cut,cut+.913,blue[4]),(cut+.913,last,zinc)]:
            if x>52.45 and material==zinc:
                material = copper
            patch(roof,[(u,v,height(u,v)) for u,v in ((x,y),(b,y),(b,t),(x,t))],
                  material,.231,wood)
            seam.stem(pt(x,y,height(x,y)+.016),pt(x,t,height(x,t)+.016),.027,.027,al,5)
        # Long peeled rafters are visible beyond the edge of the cladding.
        y0 = start-1.636
        y1 = start+3.622
        rounds.stem(pt(x,y0,height(x,y0)-.392),pt(x,y1,height(x,y1)-.392),.144,.163,rib,10)
        rounds.stem(pt(x,y0-.015,height(x,y0-.015)-.392),pt(x,y0,height(x,y0)-.392),
                    .145,.145,endgrain,10)
        counts['rafters'] += 1

    def hall(y):
        return 81.98+.175*y

    for x,X,y in [(-6.622,.011,9.362),(-.082,23.918,-.134)]:
        patch(roof,[(u,v,hall(v)) for u,v in ((x,y),(X,y),(X,19.364),(x,19.364))],
              zinc,.203,hewn)
        for u in np.arange(x,X,.874):
            seam.stem(pt(u,y,hall(y)+.013),pt(u,19.364,hall(19.364)+.013),.023,.023,al,5)

    def post(w,u,top,depth=.19,r=.105,mat=hewn):
        bottom = grade(w.p(depth,u,0).xy)
        rounds.stem(w.p(depth,u,bottom-.122),w.p(depth,u,top),r*1.072,r,mat,10)
        rounds.stem(w.p(depth,u,top),w.p(depth,u,top+.041),r,r,endgrain,10)

    def curtain(w,a,b,low,high,n,m,accent=False,offset=0.):
        for i in range(n):
            u = a+i*(b-a)/n
            v = a+(i+1)*(b-a)/n
            h,H = high(u),high(v)
            for j in range(m):
                pts = [(u,low+(h-low)*j/m),(v,low+(H-low)*j/m),
                       (v,low+(H-low)*(j+1)/m),(u,low+(h-low)*(j+1)/m)]
                tint = 'lh_sea' if accent and i%4==2 else rng.choice(windows)
                glass.add([w.p(.074+offset,t,z) for t,z in pts],[(0,1,2,3)],tint)
                bars.stem(w.p(.106+offset,*pts[3]),w.p(.106+offset,*pts[2]),.039,.039,al,4)
                counts['curtain_panes'] += 1
            w.box(bars,.097+offset,u,(low+h)/2,.108,.057,h-low,al)
        w.box(bars,.097+offset,b,(low+high(b))/2,.108,.057,high(b)-low,al)

    def side(w,H,n,low=76.672):
        for i in range(n):
            u,v = i*w.span/n,(i+1)*w.span/n
            top = H((u+v)/2)
            m = max(3,round((top-low)/.384))
            for j in range(m):
                face = [(t,low+(H(t)-low)*(j+k)/m-.012*k)
                        for t,k in ((u,0),(v,0),(v,1),(u,1))]
                d = rng.uniform(.068,.104)
                planks.add([w.p(d+.024*(1-k),t,z) for (t,z),k in zip(face,(0,0,1,1))],
                           [(0,1,2,3)],rng.choice(logs))
                planks.add([w.p(.06,t,z) for t,z in face],[(0,1,2,3)],black)
                counts['planks'] += 1

    w = wall(11)
    side(w,hall,6)
    for j in range(7):
        u = j*w.span/6
        post(w,u,hall(u)+1.764,.215,.086,iron)
    w = wall(10)
    # The long south lights have lower vent pairs and five clerestory strips.
    for i in range(8):
        a,b = i*w.span/8,(i+1)*w.span/8
        post(w,a,83.796,.267,.147,hewn)
        curtain(w,a+.153,b-.147,79.02,lambda _:81.83,1,5)
        curtain(w,a+.153,b-.147,77.969,lambda _:79.021,2,1,True)
        w.box(slab,.11,(a+b)*.5,77.681,.239,b-a,.593,cast)
    post(w,w.span,83.796,.267,.143,hewn)
    for i in (7,8,9):
        w = wall(i)
        side(w,lambda u,i=i:hall((19.285-u,9.437,9.405-u)[i-7]),3)
    # Concealed high strip behind the low roof and the vestibule.
    w = span(xy(-6.588,19.288),xy(23.782,19.289))
    curtain(w,0,w.span,85.336,lambda u:height(u-6.588,19.288)-.224,21,2)
    w = wall(6)
    curtain(w,0,w.span,80.955,lambda u:height(u-25.691,19.277)-.22,12,4)
    side(w,lambda u:80.932,6)
    w = wall(2)
    side(w,lambda u:height(61.167-u,36.137)-.202,24)
    for j in range(23):
        a,b = j*w.span/23,(j+1)*w.span/23
        z = grade(w.p(.172,(a+b)*.5,0).xy)
        curtain(w,a+.419,b-.441,z+.692,lambda u:80.886,2,2,True,.072)
        post(w,b,height(61.167-b,36.137)-.197,.188,.141,silver)
    for i in (0,1,3,4,5,15,17):
        w = wall(i)
        a,b = PLAN[i],PLAN[(i+1)%len(PLAN)]
        def end(u):
            return height(*(v+(t-v)*u/w.span for v,t in zip(a,b)))-.214
        side(w,end,max(1,round(w.span/3.155)))
        if i in (5,17):
            for t in range(5):
                post(w,(t+.174)*w.span/5,end((t+.174)*w.span/5),.204,.133,silver)

    w = span(xy(23.782,19.275),xy(52.534,19.281))
    curtain(w,0,w.span,81.498,lambda u:height(u+23.782,19.275)-.224,17,3)
    for i,a,b,n in [(12,0,6.977,4),(13,0,1.535,1),(14,0,21.87,13),(16,0,14.999,9)]:
        w = wall(i)
        curtain(w,a,b,78.432,lambda u:80.939,n,1,True)
        w.box(bars,.085,(a+b)*.5,81.206,.106,b-a,.537,pale[2])
        w.box(planks,.084,(a+b)*.5,78.122,.148,b-a,.621,silver)
        for j in range(n):
            if j%3==1:
                for k in range(1,4):
                    w.box(bars,.131,a+(j+.5)*(b-a)/n,78.442+.619*k,.078,(b-a)/n,.069,al)
    w = wall(16)
    for j in range(6):
        post(w,j*w.span/5,82.788,.312,.196,silver)
    curtain(w,0,w.span,81.475,lambda u:height(u+52.509,20.448)-.214,10,1)
    w = wall(12)
    patch(roof,[(x,y,81.523+(y-16.756)*.23) for x,y in
                ((23.749,16.756),(30.981,16.756),(30.981,19.317),(23.749,19.317))],
          blue[2],.066,blue[1])
    for j in range(6):
        x = 23.749+j*1.4464
        bars.stem(pt(x,16.747,81.523),pt(x,19.328,82.114),.049,.049,al,4)

    def door(w,u,idx,n=1,solid=False,z=None):
        if z is None:
            z = grade(w.p(.423,u,0).xy)+.039
        W = .982*n
        entrances[str(idx)] = [round(v,3) for v in w.p(.279,u,z)]
        w.box(doors,.165,u,z+1.198,.117,W+.149,2.449,iron if solid else al)
        for j in range(n):
            v = u+(j-(n-1)/2)*.982
            w.sheet(doors,.232,v-.444,v+.444,z+.082,z+2.336,hewn if solid else blue[5])
            if not solid:
                for h in (.487,1.061,1.637):
                    w.box(doors,.244,v,z+h,.058,.905,.062,al)
            w.box(doors,.304,v+(.33 if j==0 else -.33),z+1.072,.138,.047,.352,al)
        w.box(doors,.261,u,z+.022,.504,W+.212,.051,pave)

    for i,u,idx,n in [(10,6.74,141,2),(10,22.054,1108,2),(10,14.112,1109,1),
                      (11,8.364,1107,1),(12,2.128,456,1),(13,.765,1081,1),
                      (9,1.384,1110,1),(2,74.68,1078,1),(2,49.522,1079,1),
                      (2,36.764,1080,1),(6,12.17,515,1),(6,1.051,1111,1)]:
        door(wall(i),u,idx,n,i in (6,9,11))
    # 496 is just inside the old structure line at the end of the link.
    w = span(xy(52.514,20.369),xy(52.536,30.011))
    door(w,7.194,496,1,z=78.113)
    for j in range(26):
        y = 12.442+j*.198
        z = grade(xy(25.911,y))
        site.box(pt(27.011,y,z+.007),(5.531,.191,.04),silver,wall(11).rot)
    for x,y,r in [(30.26,15.582,.68),(31.036,14.682,.214),(29.741,14.77,.163)]:
        site.crown(pt(x,y,grade(xy(x,y))), (r*1.137,r,.749*r),gravel,rng,2)

    # Xwi7xwa. The DTM includes the upper plaza. Below it, the glazed
    # sector faces the foot of the approach from the Longhouse.
    centre = (-284.361,-86.562)
    def radial(t,r,z):
        return Vector((centre[0]+r*cos(t),centre[1]+r*sin(t),z))

    n = 56
    for j in range(n):
        a,b = j*tau/n,(j+1)*tau/n
        R = 12.257+.21*cos(a-.445)
        S = 12.257+.21*cos(b-.445)
        w = span(radial(a,R,0).xy,radial(b,S,0).xy)
        ring = [radial(a,R,0).xy,radial(b,S,0).xy,radial(b,4.49,0).xy,radial(a,4.49,0).xy]
        prism(library,ring,81.537,82.624,cast)
        prism(library,ring,82.624,82.681,pave)
        arc = [radial(a,R-.424,0).xy,radial(b,S-.424,0).xy,
               radial(b,4.524,0).xy,radial(a,4.524,0).xy]
        if 12<=j<=16:
            arc[0],arc[1] = radial(a,8.622,0).xy,radial(b,8.622,0).xy
        prism(hull,arc,76.229,81.541,cast)
        if 17<=j<32 or 4<=j<12:
            W = span(arc[0],arc[1])
            curtain(W,0,W.span,78.475,lambda u:80.763,1,1,True)
            curtain(W,0,W.span,80.763,lambda u:81.527,1,1)
        if 7<=j<=31:
            guards.stem(w.p(-.193,0,82.65),w.p(-.193,0,83.729),.028,.027,mullion,6)
            for z in (82.93,83.184,83.463,83.737):
                guards.stem(w.p(-.193,0,z),w.p(-.193,w.span,z),.021,.021,mullion,6)
        counts['library_sectors'] += 1
    # Recess below the plaza. Both side openings are below the inherited
    # ground surface. Preserve their surveyed XY instead of lifting the doors.
    for a,b,i in [((-283.821,-78.216),(-285.021,-78.619),100),
                  ((-284.916,-79.918),(-285.961,-80.523),1113),
                  ((-280.799,-81.466),(-282.228,-82.238),1114)]:
        w = span(a,b)
        door(w,w.span/2,i,z=78.172)
    # Exposed timber superstructure. Four raking frames crossing around
    # the central opening and an inclined centre pole.
    def beam(x,y,z):
        return pt(74.261+x,8.836+y,z)
    for k in range(4):
        c,s = cos(k*pi/2),sin(k*pi/2)
        def corner(x,y,z):
            return beam(x*c-y*s,y*c+x*s,z)
        poles.stem(corner(-4.246,3.587,82.51),corner(-1.353,1.013,86.128),
                   .209,.172,silver,12)
        poles.stem(corner(-3.593,-3.593,82.624),corner(-3.593,-3.593,83.073),
                   .203,.187,hewn,10)
        for j in range(3):
            T = j/3
            h = 82.947+T*3.041
            r = 3.632-T*2.438
            poles.stem(corner(-r-.652,-r,h),corner(r+.692,-r,h),.15,.162,
                       hewn if j==1 else silver,12)
    poles.stem(beam(1.836,-1.416,82.223),beam(-.816,.619,87.024),.202,.15,hewn,12)
    for y in (4.356,8.237):
        z = grade(xy(87.535,y))
        site.stem(pt(87.535,y,z-.102),pt(87.535,y,z+.783),.094,.076,mullion,10)
        site.stem(pt(87.535,y,z+.784),pt(87.535,y,z+.851),.077,.078,letter,10)
    plaque = span(xy(87.189,9.196),xy(87.189,11.423))
    z = grade(plaque.p(0,1.08,0).xy)
    for u in (.157,2.071):
        plaque.box(site,0,u,z+.713,.109,.074,1.457,al)
    plaque.box(site,0,1.115,z+.942,.095,1.884,.957,navy)
    letters(site,col,plaque,'First Nations Longhouse',.054,1.115,z+1.191,1.659,letter)
    letters(site,col,plaque,'1985 West Mall',.054,1.115,z+.889,1.176,letter)
    letters(site,col,plaque,'Library',.054,1.115,z+.664,.474,letter)
    for f,title in [(hull,'Solid walls'),(slab,'Base'),(roof,'Ruled roof and canopy'),
                    (seam,'Seamed metal'),(rounds,'Projecting cedar rounds'),
                    (planks,'Horizontal boards'),(glass,'Clerestory and curtain wall'),
                    (bars,'Glazing caps'),(doors,'Thresholds'),(site,'Arrival'),
                    (library,'Xwi7xwa plaza'),(poles,'Library timbers'),(guards,'Plaza rails')]:
        o = gm.asset(col,'Longhouse | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (hull,library,poles):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],40.,4.,(25.624,17.75,81.984),27.652),
        (VIEWS[1],16.216,-11.43,(10.192,.0,81.409),23.051),
        (VIEWS[2],83.319,6.482,(74.261,8.836,84.337),23.871)]:
        camera(col,name,pt(x,y,grade(xy(x,y))+1.642),pt(*aim),lens).parent = frame
    return dict(uid='VBL10386',library='VSBL10042',testing='pending',cameras=list(VIEWS),
                doors=entrances,meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)
