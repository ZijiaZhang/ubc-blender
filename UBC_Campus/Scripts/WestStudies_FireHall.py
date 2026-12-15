"""Old Fire Hall. Planned reinstatement at the DP25013 lower courtyard."""
from math import pi, sin, cos
import numpy as np
import bpy
from mathutils import Vector

from Campus_Access import Grade, camera, group
from Maquette import Form
import Garden_Materials as gm
from WestStudies_CIRS import span, prism
from WestStudies_LowerPodium import finishes, STATUS
from WestStudies_LowerBars import SCANS as BASE


VIEWS = ('FireHallSouth','FireHallNorth')
RING = [(-485.006,-338.758),(-485.027,-331.911),(-496.012,-331.902),
        (-496.062,-344.135),(-493.031,-344.178),(-493.048,-345.286),
        (-491.704,-345.306),(-491.759,-351.858),(-485.117,-351.925),
        (-485.095,-345.245),(-483.837,-345.230),(-483.838,-338.777)]
SCANS = dict(BASE)
SCANS['Old Fire Hall | Wine'] = ('Architecture/concrete_wall_007_base.jpg',[.736,.111,.108])


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_LMPF_'))
    assert shell['uid']=='VBL10139'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Old Fire Hall','FireHallMall')
    col['source'] = 'UBC VBL10139 and entrance 610. DP25013 A400 and A041. UBC News 2024'
    col['construction_status'] = STATUS
    pier,plinth,cap,pave,wood,bronze,taupe,stone,pearl,frost,dark,al,shadow,sky = finishes('lmfire')
    wine = 'Old Fire Hall | Wine'
    mat = bpy.data.materials['Garden | Coping'].copy()
    mat.name = wine
    node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
    node.inputs[2].default_value = (*SCANS[wine][1],1)
    gm.materials[wine] = mat
    gm.meters[wine] = 2.617
    gm.basic('fh_trim',(.729,.599,.396),.403,.14,'Old Fire Hall | Ochre trim')
    gm.basic('fh_cap',(.061,.054,.049),.693,.155,'Old Fire Hall | Slate')
    cream,slate = 'fh_trim','fh_cap'
    hull,gables,roofs,trim,windows,sash,spire,doors,site = [Form() for _ in range(9)]
    z = 80.028
    low,high,apex,peak = z+3.484,z+6.829,z+9.106,z+11.516
    details = dict(multi_lights=0,paired_doors=0)
    w = [span(a,b) for a,b in zip(RING,RING[1:]+RING[:1])]
    prism(hull,RING,78.426,low,wine)
    for wall in w:
        wall.box(trim,.036,wall.span/2,z+.027,.114,wall.span,.268,pier)
        wall.box(trim,.036,wall.span/2,z+.192,.126,wall.span,.061,cream)
    front = w[10]
    west = span(RING[2],RING[3])
    prism(hull,[RING[10],RING[11],(-496.039,-338.755),RING[3],
                RING[4],RING[5]],low,high,wine)

    def light(wall,u,sill,width,height,n,m,door=False):
        A,B = u-width/2,u+width/2
        wall.box(sash,.049,u,sill+height/2,.13,width+.167,height+.117,cream)
        wall.sheet(windows,.122,A,B,sill,sill+height,dark)
        for k in range(n+1):
            wall.box(sash,.146,A+k*width/n,sill+height/2,.061,.041,height+.049,bronze)
        for k in range(m+1):
            wall.box(sash,.148,u,sill+k*height/m,.059,width,.044,bronze)
        wall.box(trim,.084,u,sill-.051,.257,width+.231,.105,cream)
        if door:
            for sign in (-1,1):
                wall.box(doors,.157,u+sign*.092,sill+.997,.131,.059,.364,al)
            wall.box(doors,.173,u,sill+1.112,.094,width,.078,bronze)
            wall.box(doors,.371,u,sill-.033,.77,width+.254,.108,pave)
            details['paired_doors'] += 1
        else:
            details['multi_lights'] += 1

    # East gable. Four folding panels fill the former apparatus opening.
    for u in (2.386,4.072):
        light(front,u,z+4.51,1.079,1.467,3,4)
        light(front,u,z+.067,1.512,2.779,4,6,True)
    light(front,3.227,z+7.13,.39,.916,2,3)
    for u in (.786,5.661):
        spire.stem(front.p(.071,u,z+5.59),front.p(.457,u,z+5.59),.041,.041,bronze,8)
        spire.stem(front.p(.457,u,z+5.59),front.p(.457,u,z+5.407),.044,.164,bronze,10)
        spire.stem(front.p(.457,u,z+5.407),front.p(.457,u,z+5.314),.117,.094,cream,10)

    def gable(wall,depth,h,t,over=.24):
        L = wall.span
        for x,face in ((0,(0,1,2)),(-depth,(2,1,0))):
            gables.add([wall.p(x,0,h),wall.p(x,L,h),wall.p(x,L*.5,t)],[face],wine)
        for v in (-over,L+over):
            a = wall.p(.201,v,h-.091)
            b = wall.p(.201,L/2,t)
            c = wall.p(-depth-.191,L/2,t)
            d = wall.p(-depth-.191,v,h-.091)
            roofs.add([a,b,c,d],[(0,1,2,3),(3,2,1,0)],slate)
            for p,q in [(a,b),(d,c),(a,d)]:
                trim.stem(p,q,.088,.088,cream,6)
            for k in range(1,round(depth/.484)):
                x = .193-k*.484
                trim.stem(wall.p(x,v,h-.092),wall.p(x,L/2,t),.023,.023,bronze,5)

    gable(front,12.226,high,apex,.176)
    gable(w[7],6.576,low,z+5.895)
    gable(w[1],6.888,low,z+5.895)
    for u in (1.602,2.854,4.119,5.374):
        light(w[8],u,z+1.947,1.038,.963,3,2)
    for u in (1.816,3.341,4.869):
        light(w[7],u,z+1.773,1.146,1.066,3,2)
    for u in (1.173,3.064,4.986):
        light(w[0],u,z+.067,1.684,2.764,4,6,True)
    for u in (3.035,5.478):
        light(w[1],u,z+.396,1.987,2.323,5,5)
    light(w[1],4.252,z+3.557,.418,.917,2,3)
    for u in (1.251,3.356,5.427):
        light(west,u,z+.317,1.747,2.331,4,5)
    for u in (7.378,10.713):
        light(west,u,z+4.441,.742,1.487,2,4)
    # Hose tower, steep four-sided roof, corner parapets, brackets and vane.
    x,y = -494.396,-341.664
    base = [(x-1.666,y-1.557),(x+1.666,y-1.557),
            (x+1.666,y+1.557),(x-1.666,y+1.557)]
    prism(spire,base,high,peak-1.041,wine)
    for a,b in zip(base,base[1:]+base[:1]):
        f = span(a,b)
        L = f.span
        light(f,L/2,z+8.757,.511,1.091,2,4)
        light(f,L/2,z+4.112,.907,1.853,3,5)
        f.box(trim,.161,L/2,peak-1.069,.529,L+.626,.119,cream)
        for u in (.212,L-.212):
            spire.stem(f.p(.024,u,peak-1.788),f.p(.391,u,peak-1.044),.062,.062,cream,6)
        roofs.add([f.p(.32,-.314,peak-1.047),f.p(.32,L+.314,peak-1.047),
                   (x,y,peak)],[(0,1,2)],slate)
        spire.box((*a,peak-1.03),(.423,.423,1.044),wine)
        spire.box((*a,peak-.523),(.539,.539,.122),cream)
    spire.stem((x,y,peak-.073),(x,y,peak+1.137),.034,.023,bronze,8)
    spire.box((x,y,peak+.637),(.813,.041,.047),bronze)
    spire.add([(x-.621,y,peak+.628),(x-.314,y,peak+.498),(x-.314,y,peak+.761)],
              [(0,1,2),(2,1,0)],bronze)
    # Low patio ledge outside the three new northern door pairs.
    w[0].box(site,1.231,3.386,z-.083,2.417,6.816,.157,pave)
    for j in range(6):
        w[0].box(site,1.254,.582+j*1.101,z-.003,2.389,.015,.008,plinth)
    for f,title in [(hull,'Masonry'),(gables,'Gables'),(roofs,'Pitched roofs'),(trim,'Cream trim'),
                    (windows,'Heritage lights'),(sash,'Muntins'),(spire,'Hose tower'),
                    (doors,'Doors'),(site,'Threshold')]:
        o = gm.asset(col,'Old Fire Hall | Planned construction · '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        o['construction_status'] = STATUS
        if f is hull:
            o['collider'] = 'mesh'
    for name,X,Y,aim,lens in [
        (VIEWS[0],-477.366,-352.497,(-484.145,-342.391,84.271),21.382),
        (VIEWS[1],-480.283,-326.731,(-486.451,-334.066,83.094),21.671)]:
        t = tin(*(world@Vector((X,Y,0))).xy)
        camera(col,name,(X,Y,t+1.642),aim,lens).parent = frame
    return dict(uid='VBL10139',construction_status=STATUS,testing='pending',
                cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**details)
