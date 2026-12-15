"""University Services and Building Operations shed. West Mall and Agronomy."""
from math import pi, sin, cos
import random

import bpy
import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_Audain import palette, letters
from WestStudies_Choi import SCANS
from WestStudies_CIRS import span, prism


VIEWS = ('ServicesWest','ServicesSouth','ServicesShed')
USB = [(-308.645,-543.008),(-298.499,-543.024),(-298.450,-511.747),
       (-355.985,-511.658),(-356.039,-546.497),(-349.197,-546.507),
       (-349.245,-577.703),(-347.397,-577.706),(-347.463,-620.006),
       (-352.958,-619.997),(-353.030,-665.743),(-318.060,-665.798),
       (-318.061,-666.657),(-316.369,-668.254),(-313.852,-668.258),
       (-312.222,-666.588),(-312.221,-665.569),(-298.153,-665.591),
       (-298.092,-626.719),(-308.613,-626.703),(-308.598,-617.473),
       (-301.127,-617.485),(-301.025,-552.697),(-308.661,-552.685)]
BOSS = [(-281.596,-478.536),(-290.596,-478.550),(-290.606,-472.550),
        (-311.605,-472.583),(-311.601,-475.583),(-335.601,-475.621),
        (-335.596,-478.621),(-366.596,-478.670),(-366.581,-484.670),
        (-311.581,-484.583),(-311.586,-481.583),(-290.586,-481.550),
        (-290.575,-488.550),(-281.575,-488.536)]


def build(scene):
    uids = dict(USB='VBL10150',BOSS='VBL10207')
    for code,uid in uids.items():
        assert next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))['uid']==uid
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | University Services and storage shed','ServicesWestMall')
    col['source'] = 'UBC VBL10150, VBL10207. University Archives, 2025 Facilities, HRDEM'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('usb')
    shell,parapet,panels,brick,glass,frames,doors,roof,loading,signs,lights = [
        Form() for _ in range(11)]
    rng = random.Random(10150)
    stats = dict(loading_bays=0,window_panes=0,lamps=0)
    entries = {}

    def walls(ring):
        return [span(a,b) for a,b in zip(ring,ring[1:]+ring[:1])]

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def finish(n):
        s = 'Choi | '+n
        gm.materials[s] = bpy.data.materials[s]
        gm.meters[s] = 1.281
        return s

    red,rose,rust = [finish(n) for n in ['Reclaimed','Rose','Russet']]
    gm.basic('usb_coat',(.416,.461,.462),.393,.319,'Services | Ribbed steel')
    gm.basic('usb_dark',(.122,.176,.193),.294,.341,'Services | Flashing')
    gm.basic('usb_light',(.941,.801,.567),.398,.06,'Services | Exterior luminaire')
    gm.basic('usb_yellow',(.862,.537,.041),.398,.25,'Services | Dock bollard')
    gm.basic('usb_ridge',(.122,.294,.241),.214,.381,'Services | Green rooflight')
    gm.basic('usb_tar',(.177,.126,.094),.875,.056,'Services | Shed membrane')

    def lamp(w,u,z):
        w.box(lights,.238,u,z,.298,.491,.266,'usb_dark')
        w.box(lights,.263,u,z-.142,.229,.415,.086,'usb_light')
        w.box(lights,.409,u,z-.058,.061,.416,.153,'usb_light')
        stats['lamps'] += 1

    def body(poly,z,brick_edges):
        prism(shell,poly,79.831,z-.244,cast)
        prism(roof,poly,z-.251,z-.119,gravel if brick_edges else 'usb_tar')
        for i,w in enumerate(walls(poly)):
            low = 85.819 if i in brick_edges else 80.393
            h = z-low
            w.box(panels,.042,w.span/2,(z+low)/2,.095,w.span,h,'usb_coat')
            if i in brick_edges:
                w.box(brick,.065,w.span/2,83.105,.134,w.span,5.427,red)
                w.box(brick,.088,w.span/2,85.785,.192,w.span,.167,cast)
                for k in range(28):
                    zz = 82.939+k*.099
                    w.sheet(brick,.134,0,w.span,zz,zz+.008,rose)
            w.box(parapet,.038,w.span*.5,z-.111,.183,w.span,.236,'usb_dark')
            w.box(parapet,.052,w.span*.5,z+.027,.259,w.span+.151,.079,al)
            n = max(1,round(w.span/.325))
            for j in range(n):
                w.box(panels,.102,j*w.span/n,.5*(z+low),.048,.049,h-.093,al)
            if w.span>5:
                n = max(1,round(w.span/9.464))
                for k in range(n):
                    lamp(w,(k+.5)*w.span/n,z-1.155)
        return walls(poly)

    def strip(w,a,b,z,h,n):
        w.box(frames,.139,.5*(a+b),.5*(z+h),.124,b-a+.184,h-z+.174,'usb_dark')
        for j in range(n):
            x,y = a+(b-a)*j/n,a+(b-a)*(j+1)/n
            w.sheet(glass,.207,x,y,z,h,rng.choice(blue[:4]))
            w.box(frames,.233,x,(z+h)/2,.093,.075,h-z+.136,al)
            stats['window_panes'] += 1
        w.box(frames,.227,b,(z+h)/2,.098,.076,h-z+.138,al)
        w.box(frames,.202,(a+b)/2,z-.059,.212,b-a+.234,.112,cast)
        w.box(frames,.197,(a+b)/2,h+.052,.181,b-a+.158,.104,'usb_dark')

    def threshold(w,u,idx,pair=False):
        z = grade(w.p(.376,u,0).xy)+.053
        entries[str(idx)] = [round(v,3) for v in w.p(.216,u,z)]
        width = 1.971 if pair else .998
        w.box(doors,.209,u,z+1.277,.191,width+.15,2.577,'usb_dark')
        w.sheet(doors,.314,u-width/2,u+width/2,z+2.221,z+2.494,blue[3])
        for k in ([0,1] if pair else [0]):
            c = u+(.984*k-.492 if pair else 0)
            w.sheet(doors,.32,c-.451,c+.451,z+.175,z+2.123,blue[5])
            w.box(doors,.342,c,z+.984,.061,.957,.049,al)
            w.box(doors,.406,c+(.386 if k==0 else -.386),z+1.132,.156,.041,.488,letter)
        w.box(doors,.377,u,z-.063,.819,width+.241,.144,pave)
        lamp(w,u,z+2.918)

    def rollup(w,u,width,h):
        z = grade(w.p(.473,u,0).xy)
        w.box(loading,.153,u,z+h/2,.159,width+.236,h+.216,mullion)
        n = round(h/.549)
        for k in range(n):
            mid = z+(k+.5)*h/n
            w.box(loading,.242,u,mid,.096,width,h/n-.024,pale[2])
            if k==min(3,n-1):
                for i in (-1,0,1):
                    c = u+i*width/3
                    w.sheet(loading,.301,c-width*.143,c+width*.143,mid-.169,mid+.169,blue[5])
        for a in (-1,1):
            x = u+a*(width*.5+.237)
            loading.stem(w.p(.707,x,z-.217),w.p(.707,x,z+1.058),.079,.079,'usb_yellow',8)
        stats['loading_bays'] += 1

    main = body(USB,90.34,{0,1,10,11,12,13,14,15,16,17,18,19,20,21,22,23})
    shed = walls(BOSS)
    body(BOSS[4:11],86.207,set())
    body([BOSS[1],BOSS[2],BOSS[3],BOSS[4],BOSS[10],BOSS[11]],87.052,set())
    # Open east shelter. Retain the whole roof outline over the end posts.
    end = [BOSS[0],BOSS[1],BOSS[11],BOSS[12],BOSS[13]]
    prism(roof,end,86.859,87.225,'usb_tar')
    for x in (-290.215,-281.941):
        shell.box((x,-481.719,85.321),(.459,2.122,3.213),cast)
        shell.box((x,-488.136,85.321),(.437,.448,3.213),cast)
    roof.box((-285.514,-484.819,87.335),(1.351,1.48,.273),al)
    for w,u,idx,pair in [(main[23],5.378,752,True),(main[19],5.204,588,True),
                         (main[13],1.031,760,True),(main[9],20.491,197,False),
                         (main[5],1.126,196,False),(shed[8],31.252,334,False)]:
        threshold(w,u,idx,pair)
    # Workshop yard and shed. Openings toward the apron follow the long
    # steel frame, with the central door occupying a narrow independent bay.
    for k,us in {3:[5.33,12.18,19.056,25.884],5:[8.27,14.925,21.513,28.019],
                 7:[4.559,12.94,21.284,29.673,37.867],9:[5.366,12.598,26.348,33.38,40.563],
                 2:[11.214,20.074,28.934,37.793,46.63]}.items():
        w = main[k]
        for u in us:
            rollup(w,u,4.246,4.62)
            strip(w,u-2.143,u+2.143,87.402,88.932,4)
    for j in range(10):
        u = 2.819+j*5.449
        if abs(u-31.252)>3:
            rollup(shed[8],u,4.563,3.373)
    for j in range(4):
        rollup(shed[10],2.614+j*5.213,4.223,3.081)
    # Aerial view resolves the raised returns in the DSM as the two
    # circular junctions in a continuous system of glazed rooflights.
    def ridge(a,b,n):
        w = span(a,b)
        for side in (-1,1):
            for j in range(n):
                u,v = j*w.span/n,(j+1)*w.span/n
                p,q = w.p(0,u,91.377),w.p(0,v,91.377)
                r,s = w.p(side*1.209,v,90.199),w.p(side*1.209,u,90.199)
                roof.add([p,q,r,s],[(0,3,2,1) if side==1 else (0,1,2,3)],'usb_ridge')
                roof.stem(p,s,.041,.041,al,5)
        w.box(roof,0,w.span/2,91.381,.111,w.span,.116,al)
    ridge((-315.72,-665.18),(-315.72,-512.09),115)
    for y in (-547.751,-621.544):
        ridge((-349.03,y),(-308.746,y),32)
        for z,h,r,s,m in [(90.219,93.583,3.417,3.417,'usb_ridge'),
                          (93.582,94.258,3.461,2.316,'usb_coat'),
                          (94.256,94.416,2.341,2.343,al)]:
            roof.stem((-315.72,y,z),(-315.72,y,h),r,s,m,24)
        for j in range(24):
            t = j*pi/12
            x0,y0 = -315.72+3.395*cos(t),y+3.395*sin(t)
            roof.stem((x0,y0,90.216),(x0,y0,93.619),.064,.064,al,6)
    for x in (-343.843,-328.131):
        for y in (-523.033,-536.523,-578.641,-598.123,-632.237,-655.126):
            roof.box((x,y,90.449),(2.714,1.562,.487),al)
            roof.box((x,y,90.733),(2.412,1.232,.118),'usb_ridge')
    for w,n in ((main[1],5),(main[21],10),(main[17],6),(main[10],5),(main[16],2)):
        for j in range(n):
            pitch = w.span/n
            a,b = (j+.169)*pitch,(j+.834)*pitch
            strip(w,a,b,86.887,88.87,3)
            strip(w,a,b,83.936,85.403,3)
    for i in (23,19):
        w = main[i]
        strip(w,.299,w.span-.242,86.355,89.862,8)
        for j in (0,w.span-3.161):
            strip(w,j+.23,j+2.79,83.216,85.662,2)
        w.box(parapet,2.053,w.span/2,86.169,4.302,w.span+.191,.211,'usb_dark')
        for x in (.717,w.span-.717):
            z = grade(w.p(3.942,x,0).xy)
            doors.stem(w.p(3.942,x,z-.093),w.p(3.942,x,86.092),.121,.121,al,12)
        w.box(signs,4.259,w.span/2,86.143,.169,6.162,.524,navy)
        letters(signs,col,w,'University Services Building',4.353,w.span/2,86.149,5.718,letter)
    w = main[23]
    w.box(signs,.246,6.976,84.821,.197,1.181,.52,navy)
    letters(signs,col,w,'2329',.357,6.976,84.821,.784,letter)
    for i in (12,13,14):
        w = main[i]
        strip(w,.141,w.span-.141,86.107,89.136,2)
    for f,title in [(shell,'Hall and storage shed'),(parapet,'Folded metal'),(panels,'Cladding'),
                    (brick,'Masonry base'),(glass,'Windows'),(frames,'Jambs'),(doors,'Entrances'),
                    (roof,'Mechanical spine'),(loading,'Workshop doors'),(signs,'West Mall signs'),
                    (lights,'Exterior lighting')]:
        o = gm.asset(col,'Services | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f is shell:
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-287.021,-549.151,(-308.642,-547.371,86.569),24.771),
        (VIEWS[1],-320.362,-679.281,(-314.873,-667.251,85.881),21.241),
        (VIEWS[2],-341.122,-498.532,(-332.481,-484.665,84.114),22.316)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uids=list(uids.values()),testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)
