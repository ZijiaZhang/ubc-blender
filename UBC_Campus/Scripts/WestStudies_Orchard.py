"""UBC Orchard Commons. DP13034 and the 2023 split roof footprints.
Exterior only. The broad garden stair belongs to LandscapeStudies_Orchard.
"""
from math import sin, cos, pi
from random import Random

import bpy
import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_Audain import palette, letters, SCANS
from WestStudies_CIRS import span, prism


VIEWS = ('OrchardWest','OrchardSouth','OrchardNorth')
BRAEBURN = [(-261.191,-712.638),(-197.691,-712.696),(-197.706,-710.037),
            (-194.835,-710.020),(-194.843,-696.025),(-261.209,-695.938),
            (-261.202,-699.487),(-258.445,-699.482),(-258.510,-705.167),
            (-261.181,-705.169)]
SERVICE = [BRAEBURN[5],BRAEBURN[4],(-194.241,-696.011),(-194.239,-687.486),
           (-227.928,-687.49),(-227.927,-686.507),(-261.225,-686.472)]
BARTLETT = [(-212.524,-741.673),(-212.548,-789.211),(-212.478,-806.240),
            (-209.619,-806.241),(-209.622,-808.653),(-202.097,-808.621),
            (-202.089,-806.599),(-202.288,-801.08),(-195.244,-800.865),
            (-195.526,-787.716),(-196.919,-787.664),(-196.672,-781.210),
            (-193.617,-781.353),(-193.760,-742.238)]
KITCHEN = [(-220.151,-724.364),(-220.168,-787.660),(-220.139,-789.314),
           BARTLETT[1],BARTLETT[0],BARTLETT[-1],(-193.840,-721.504),
           (-219.121,-721.562),(-219.117,-720.979),(-221.653,-720.975),
           (-221.648,-724.354)]
VANTAGE = [(-259.514,-787.585),(-259.512,-808.113),(-221.392,-807.979),
           (-221.416,-806.237),BARTLETT[2],BARTLETT[1],KITCHEN[2],KITCHEN[1]]
HUMMINGBIRD = [BARTLETT[6],(-196.904,-806.582),(-196.894,-808.486),
               (-153.432,-808.552),(-153.423,-793.173),(-155.403,-793.167),
               (-155.407,-792.229),(-154.730,-792.226),(-154.728,-787.356),
               (-162.761,-787.330),(-162.761,-788.058),(-166.468,-788.058),
               (-166.47,-787.281),(-183.373,-787.303),(-183.375,-787.926),
               (-185.832,-787.935),(-185.816,-781.287),*BARTLETT[11:6:-1]]


def build(scene):
    raw = next(o for o in scene.objects if o.name.startswith('BLD_ORCH_'))
    assert raw['uid']=='VBL10013'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Orchard Commons and Vantage College','OrchardWestMall')
    col['source'] = 'UBC VBL10013. VBST10018 and VBST10689-92. DP13034, GHL, UBC Studios.'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('orch')
    gm.basic('orch_tint',(.159,.334,.317),.185,.427,'Orchard | Teal atrium')
    gm.basic('orch_lift',(.103,.224,.231),.213,.4,'Orchard | Lift shaft')
    gm.basic('orch_cool',(.259,.418,.342),.199,.32,'Orchard | Insulated spandrel')
    gm.basic('orch_dark',(.097,.107,.12),.569,.278,'Orchard | Metal soffit')
    daylight = ['Street | Reflected daylight '+str(j) for j in range(5)]
    for key in daylight:
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = 1.
    hull,towers,panel,room,sash,caps,recess,display,framebars,doors,signs,plant,shades = [
        Form() for _ in range(13)]
    r = Random(10013)
    stats = dict(precast_units=0,room_windows=0,curtain_lights=0,roof_fans=0)
    entries = {}

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    def walls(ring):
        return [span(a,b) for a,b in zip(ring,ring[1:]+ring[:1])]

    def platform(ring,z,material=grey):
        prism(hull,ring,83.286,z-.189,material)
        prism(caps,ring,z-.191,z-.014,gravel)
        for w in walls(ring):
            w.box(caps,.061,w.span/2,z-.239,.319,w.span+.131,.489,'orch_dark')
        return walls(ring)

    north = platform(BRAEBURN,94.50)
    loading = platform(SERVICE,93.24)
    south = platform(BARTLETT,94.50)
    kitchen = platform(KITCHEN,94.614)
    college = platform(VANTAGE,103.86)
    east = platform(HUMMINGBIRD,104.15)
    # Levels 03–19 and 03–20. Each strip is a sequence of sloped three-
    # dimensional precast panels. Phase varies continuously along the wall.
    def ribbons(w,start,end,n,levels,phase):
        step = (end-start)/n
        for j in range(n):
            u = start+j*step
            def profile(t):
                twist = sin(2*pi*(t/levels+j/(n*1.94))+phase)
                mid = u+.335*step+twist*.119
                pitch = .304*step+.081*cos(phase+t/levels*2*pi)
                return (mid-pitch,mid+pitch,.249-.127*twist,.249+.127*twist)
            for i in range(levels):
                z = 94.5+i*2.65
                h = z+(3.65 if i==levels-1 else 2.65)
                a,b,x,y = profile(i)
                p,q,X,Y = profile(i+1)
                pts = [w.p(d,v,t) for t,coords in
                       [(z+.007,[(.027,a),(.027,b),(y,b),(x,a)]),
                        (h-.007,[(.027,p),(.027,q),(Y,q),(X,p)])]
                       for d,v in coords]
                panel.add(pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),
                               (2,6,7,3),(3,7,4,0)],pale[(j+int(phase))%2])
                stats['precast_units'] += 1
                left,right = u+.546*step,min(end,u+step+.144*step)
                k = u+.843*step
                w.sheet(room,.041,left,right,z+.215,h-.227,r.choice(daylight))
                w.box(sash,.064,(left+right)/2,z+.061,.074,right-left,.373,al)
                w.box(sash,.069,(left+right)/2,h-.187,.078,right-left,.172,letter)
                w.box(sash,.083,k,(z+h)/2,.086,.069,h-z-.208,letter)
                w.box(sash,.078,k+.196,z+.827,.071,.422,.046,al)
                stats['room_windows'] += 1

    def glass(w,a,b,z,h,n,mat=None,d=.13):
        for k in range(n):
            l,u = a+k*(b-a)/n,a+(k+1)*(b-a)/n
            w.sheet(display,d,l,u,z,h,mat or r.choice([blue[5],blue[1],'orch_lift','orch_tint']))
            w.box(framebars,d+.043,l,(z+h)/2,.106,.062,h-z,al)
            stats['curtain_lights'] += 1
        for t in (z+.037,h-.037):
            w.box(framebars,d+.047,(a+b)/2,t,.119,b-a,.073,al)
        w.box(framebars,d+.042,b,(z+h)/2,.112,.067,h-z,al)

    def curtain(w,a,b,z,h,n,m):
        for j in range(m):
            low,high = z+j*(h-z)/m,z+(j+1)*(h-z)/m
            glass(w,a,b,low,high,n,'orch_cool' if j%6==4 else 'orch_lift')
            if j%3==2:
                w.box(framebars,.164,(a+b)/2,high-.094,.142,b-a,.184,pale[1])

    for ring,h in ((BRAEBURN,140.55),(BARTLETT,143.20)):
        prism(towers,ring,94.474,h,grey)
        prism(caps,ring,h-.017,h+.067,gravel)
        for w in walls(ring):
            w.box(caps,.034,w.span/2,h+.208,.209,w.span,.497,al)
            w.box(caps,.057,w.span/2,h+.468,.279,w.span+.107,.054,letter)
    ribbons(north[0],2.826,60.641,16,17,.0)
    ribbons(north[4],3.112,51.574,14,17,1.8)
    curtain(north[0],.043,2.827,94.5,140.55,2,17)
    curtain(north[0],60.642,north[0].span,94.5,140.55,2,17)
    curtain(north[4],0,3.114,94.5,140.55,2,17)
    curtain(north[4],62.71,north[4].span,94.5,140.55,2,17)
    curtain(north[7],0,north[7].span,86.074,140.55,4,20)
    curtain(north[3],.109,3.946,94.5,140.55,3,17)
    west = span(BARTLETT[0],BARTLETT[2])
    ribbons(west,2.891,52.2,14,18,2.0)
    curtain(west,.054,2.891,94.5,143.2,2,18)
    curtain(west,61.357,west.span,103.932,143.2,2,15)
    ribbons(south[12],.432,36.477,10,18,3.1)
    ribbons(south[8],.487,12.006,3,18,3.4)
    curtain(south[4],0,south[4].span,89.961,143.2,5,20)
    curtain(south[13],.162,8.811,98.204,143.2,5,17)
    for w in (north[3],south[13],south[12],south[4]):
        w.box(caps,.081,w.span/2,141.775,.176,w.span,1.321,'orch_cool')
        for j in range(6):
            w.box(shades,.172,w.span/2,141.284+j*.193,.274,w.span,.056,al)
    # Fans and long screens follow the high returns in HRDEM.
    for x,y,w,d,z in [(-253.348,-704.098,10.29,10.703,140.55),
                      (-206.066,-790.426,8.594,11.548,143.2)]:
        plant.box((x,y,z+2.152),(w,d,4.299),'orch_dark')
        plant.box((x,y,z+4.316),(w+.177,d+.193,.141),al)
        for sign in (-1,1):
            for k in range(14):
                plant.box((x+sign*w/2,y,z+.653+k*.222),(.216,d-.386,.082),'orch_cool')
    for x,y,count,step in [(-242.172,-704.241,11,0),(-202.939,-782.021,7,1)]:
        z = 143.2 if step else 140.55
        for k in range(count):
            for j in (-1,1):
                X,Y = (x+2.144*j,y+k*3.457) if step else (x+k*3.457,y+j*1.944)
                plant.box((X,Y,z+.673),(3.027,3.061,1.234),al)
                plant.stem((X,Y,z+1.297),(X,Y,z+1.44),1.182,1.189,mullion,12)
                for t in range(9):
                    plant.box((X+.236*(t-4),Y,z+1.461),(.044,2.198,.041),al)
                stats['roof_fans'] += 1
    # Two ground floor elevations. The taller hall on the north end
    # houses the lift and the two glazed walls of the sunken commons.
    w = north[0]
    for a,b,n in ((.28,9.641,6),(9.641,38.839,19),(38.839,63.152,14)):
        glass(w,a,b,85.621,90.481,n)
        glass(w,a,b,90.481,94.254,n)
        for i in range(5):
            u = a+i*(b-a)/5
            lo = grade(w.p(.18,u,0).xy)
            w.box(recess,.265,u,(lo+94.163)*.5,.523,.437,94.546-lo,cast)
    w.box(recess,.616,32.779,94.287,1.512,60.765,.372,grey)
    for i in (1,2,3,5,6,8,9):
        w = north[i]
        if w.span>2:
            glass(w,.117,w.span-.138,88.193,94.164,max(1,round(w.span/1.52)))
    for i in (3,5,6):
        w = loading[i]
        n = round(w.span/1.914)
        for j in range(n):
            # Retain the rear at -.015. The glass at .130 and liner at
            # .094 both need to clear the graphite backing at .077.
            w.box(recess,.031,(j+.5)*w.span/n,89.334,.092,w.span/n-.017,7.305,grey)
        glass(w,.591,w.span-.562,90.648,91.073,n)
    lift = [(-221.656,-724.348),(-218.725,-724.338),(-218.708,-720.958),(-221.647,-720.968)]
    prism(hull,lift,85.434,99.146,mullion)
    for w in walls(lift):
        curtain(w,0,w.span,86.291,98.876,2,6)
        w.box(recess,.073,w.span/2,99.088,.294,w.span+.164,.422,al)
    for w,n in ((kitchen[0],40),(kitchen[5],13),(kitchen[6],15)):
        glass(w,.061,w.span-.077,85.467,89.621,n)
        glass(w,.061,w.span-.077,89.621,90.261,n)
        glass(w,.061,w.span-.077,90.261,94.218,n)
        w.box(recess,.624,w.span/2,90.192,1.531,w.span,.159,'orch_dark')
        w.box(recess,.561,w.span/2,94.318,1.311,w.span,.472,grey)
    w = kitchen[0]
    for j in range(30):
        w.box(recess,.197,14.258+j*1.416,91.838,.163,1.401,3.024,pale[j%2])
    for j,c in enumerate('OPEN KITCHEN'):
        if c!=' ':
            letters(signs,col,w,c,.236,1.058+j*1.663,88.195,1.017 if c!='I' else .207,'orch_cool')
    for k in range(2):
        for j in range(12):
            t = 88.778+k*1.481
            w.box(signs,.186,24.564+2.103*j,t,.119,1.904,.042,al)
    caps.box((-205.673,-731.479,97.163),(17.402,16.657,5.193),grey)
    caps.box((-205.675,-731.477,99.854),(17.618,16.89,.237),al)
    # Vantage College at the south end. Dark masonry webs, grouped
    # classroom bays, broad horizontal shading and a long metal visor.
    def classroom(w,a,b,n):
        for z,h in ((89.898,94.453),(94.563,98.432),(98.601,102.536)):
            glass(w,a,b,z+.239,h-.269,n)
            for i in range(5):
                t = z+.827+i*.326
                w.box(shades,.51,(a+b)/2,t,.937,b-a+.211,.063,al)
                w.box(shades,.941,(a+b)/2,t+.042,.079,b-a+.214,.084,mullion)
            for j in range(n+1):
                w.box(shades,.621,a+j*(b-a)/n,z+1.487,.606,.06,1.617,mullion)
            w.box(recess,.158,(a+b)/2,z+.137,.322,b-a,.31,cast)

    for w,bays in [(college[0],[(3.169,18.902,9)]),
                   (college[1],[(12.862,19.647,4),(22.088,28.321,4),(30.947,37.47,4)]),
                   (college[7],[(2.713,17.305,8),(19.828,33.165,8)]),
                   (east[2],[(2.612,8.646,4),(11.446,17.503,4),(20.099,23.246,2)]),
                   (east[3],[(2.787,14.992,7)]),
                   (east[12],[(1.227,14.979,8)])]:
        # Same .077 front plane as the service strip, rear at -.010.
        w.box(recess,.0335,w.span/2,96.742,.087,w.span,13.491,grey)
        for a,b,n in bays:
            classroom(w,a,b,n)
        w.box(recess,.563,w.span/2,90.041,1.201,w.span,.312,'orch_dark')
        w.box(recess,.417,w.span/2,103.571,1.016,w.span,.46,pale[2])
        glass(w,.172,w.span-.141,85.171,89.811,max(3,round(w.span/1.862)))
    for w in (east[0],east[8],east[15],college[3]):
        glass(w,.114,w.span-.114,89.19,94.025,max(2,round(w.span/1.677)))
    fall = span((-221.394,-807.979),(-210.226,-807.954))
    for i in range(36):
        fall.box(shades,.307,(i+.5)*fall.span/36,96.716,.676,.109,12.922,mullion)
    fall.box(recess,.269,fall.span/2,96.715,.416,fall.span,12.918,grey)
    # Entrance axes from UBC's survey. Interior-only doors in the loading
    # court and daycare are omitted. Handles, kick plates and flush sills.
    def entrance(w,u,row,pair=True):
        z = grade(w.p(.577,u,0).xy)+.046
        entries[str(row)] = [round(v,3) for v in w.p(.33,u,z)]
        width = 2.148 if pair else 1.099
        w.box(doors,.286,u,z+1.434,.186,width+.132,2.873,letter)
        w.sheet(doors,.386,u-width/2,u+width/2,z+2.311,z+2.778,'orch_tint')
        for i in ((-1,1) if pair else (0,)):
            v = u+i*.536
            w.sheet(doors,.394,v-.481,v+.481,z+.179,z+2.245,blue[5])
            w.box(doors,.469,v+.376*(-i if pair else 1),z+1.174,.137,.038,.641,al)
            w.box(doors,.414,v,z+1.001,.058,1.021,.059,letter)
        w.box(doors,.352,u,z-.052,.741,width+.334,.126,pave)

    entrance(south[4],3.763,'570-left')
    entrance(east[0],2.563,570)
    entrance(north[0],6.994,871)
    entrance(north[0],2.872,872,False)
    entrance(north[3],5.463,1244,False)
    for n,u in ((1245,12.272),(1246,21.119),(1247,32.34),(868,43.056),(1248,53.607)):
        entrance(kitchen[0],u,n)
    for n,u in ((1249,9.095),(1250,18.942),(1251,31.338)):
        entrance(college[7],u,n,False)
    for n,u in ((1239,5.588),(1240,7.843),(1241,10.407),(1242,17.013)):
        entrance(loading[5],u,n,False)
    entrance(south[12],14.445,302,False)
    entrance(south[12],32.519,1286,False)
    entrance(east[10],2.213,1290,False)
    w = east[0]
    w.box(recess,1.237,w.span/2,93.266,2.914,w.span+.613,.188,grey)
    w.box(signs,2.676,w.span/2,93.339,.126,w.span+.162,.654,'orch_dark')
    letters(signs,col,w,'Orchard Commons',2.757,w.span/2,93.343,4.126,letter)
    north[0].box(signs,.613,8.791,88.124,.141,1.667,.742,navy)
    letters(signs,col,north[0],'Braeburn',.694,8.791,88.14,1.336,letter)
    letters(signs,col,college[1],'VANTAGE  COLLEGE',.196,6.46,95.742,8.072,letter)
    for f,title in [(hull,'Shared plinths'),(towers,'Residence cores'),(panel,'Cast ribbons'),
                    (room,'Study bedroom glazing'),(sash,'Openers'),(caps,'Membrane'),
                    (recess,'Covered entrances'),(display,'Curtain wall'),(framebars,'Mullions'),
                    (doors,'Thresholds'),(signs,'Addresses'),(plant,'Roof fans'),(shades,'Sunshades')]:
        o = gm.asset(col,'Orchard | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (hull,towers):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-249.22,-751.441,(-219.85,-725.877,102.527),20.133),
        (VIEWS[1],-212.41,-821.642,(-204.272,-808.295,94.976),20.122),
        (VIEWS[2],-266.032,-718.024,(-256.429,-712.546,90.249),22.137)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10013',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)
