"""Jack Bell Building, VBL10081. Renewed exterior, 2026 occupancy.

Use DP23013 A4.01, A4.02 and A5.01 for the new levels and stair profile.
The pre-renewal LiDAR and the previous building height describe an older roof.
"""
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_Audain import palette, letters, SCANS as BASE


VIEWS = ('JackBellWest','JackBellGarden')
RING = [(-234.393,-213.999),(-234.404,-210.724),(-245.802,-210.748),
        (-245.816,-213.321),(-250.146,-213.332),(-250.138,-214.776),
        (-254.039,-214.759),(-254.019,-236.496),(-253.592,-236.492),
        (-252.266,-241.394),(-252.582,-241.402),(-252.535,-251.163),
        (-245.962,-256.946),(-236.433,-258.222),(-236.454,-254.992),
        (-235.107,-254.966),(-235.077,-240.559),(-234.413,-240.532),
        (-234.395,-237.301),(-235.097,-237.298),(-235.076,-213.993)]
SCANS = dict(BASE)
for name,rgb in [('Rose',(1.478,1.242,1.143)),('Blush',(1.526,1.314,1.214)),
                 ('Putty',(1.365,1.134,1.066)),('Fog',(1.424,1.226,1.156)),
                 ('Charcoal',(.382,.376,.384)),('Pewter',(.491,.484,.491))]:
    SCANS['Jack Bell | '+name] = ('Architecture/concrete_wall_007_base.jpg',list(rgb))


def build(scene):
    shell, = [o for o in scene.objects if o.name.startswith('BLD_SOWK_')]
    assert shell['uid']=='VBL10081'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Jack Bell School of Social Work · 2026','JackBellMall')
    col['source'] = 'UBC VBL10081, 2026 reopening, DP23013 and Heatherbrae project photos'
    pale,blue,frit,grey,cast,pave,gravel,cedar,fir,al,black,mullion,letter,navy = palette('jack')
    rng = random.Random(10081)
    hull,cement,glass,sash,stair,ceiling,entry,trim,sky,plant,site = [Form() for _ in range(11)]
    counts = dict(fibre_cement_panels=0,windows=0,stair_lights=0,frit_stripes=0)
    entrances = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(i):
        return span(RING[i],RING[(i+1)%len(RING)])

    def tint(name):
        key = 'Jack Bell | '+name
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = key
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[key][1],1)
        gm.materials[key] = m
        gm.meters[key] = 3.466
        return key

    pink = [tint(k) for k in ('Rose','Blush','Putty','Fog')]
    dark = [tint(k) for k in ('Charcoal','Pewter')]
    gm.basic('jack_mist',(.213,.354,.379),.247,.284,'Jack Bell | Translucent')
    gm.basic('jack_lines',(.232,.342,.346),.451,.128,'Jack Bell | Ceramic frit')
    lo = RING.copy()
    # Undercut the entrance. The stair and its sloping glass return project
    # out to the GIS upper envelope above the ground-level vestibule.
    lo[12] = (-245.843,-256.115)
    lo[13] = (-236.439,-257.426)
    prism(hull,lo,82.29,90.207,grey)
    prism(hull,RING,90.207,98.876,grey)
    prism(plant,RING,98.867,98.913,gravel)
    for i in range(len(RING)):
        w = wall(i)
        w.box(trim,.106,w.span/2,98.859,.413,w.span+.052,.161,mullion)
        w.box(trim,.118,w.span/2,98.937,.451,w.span+.04,.026,al)

    def plate(w,l,r,z,h,shade):
        # Two canted returns make a shallow sawtooth at each glazed slot.
        x = (l+r)/2
        mat = rng.choice(dark if shade else pink)
        for i,(a,b) in enumerate(((l,x),(x,r))):
            for low,high in ((z,z+(h-z)*.61),(z+(h-z)*.61,h)):
                d = .211 if not i else .262
                w.box(cement,d/2,(a+b)/2,(low+high)/2,d+.013,b-a-.012,high-low-.013,mat)
                counts['fibre_cement_panels'] += 1
                if not shade and b-a>.376:
                    for v in (a+.044,b-.044):
                        for H in (low+.058,high-.058):
                            w.sheet(trim,d+.009,v-.005,v+.005,H-.005,H+.005,grey)

    def bay(w,l,r,z,h,side,shade=False):
        width = min(1.208,(r-l)*.463)
        m = (r+l)/2+side*(r-l)*.104
        a,b = m-width*.5,m+width*.5
        plate(w,l,a,z,h,shade)
        plate(w,b,r,z,h,shade)
        divs = [z,z+.241*(h-z),z+.381*(h-z),z+.622*(h-z),h]
        for j,(low,high) in enumerate(zip(divs,divs[1:])):
            w.sheet(glass,.067,a,b,low,high,
                    'jack_mist' if j in (0,3) else rng.choice(blue))
            w.box(sash,.102,m,low+.013,.103,width,.067,mullion)
        for u in (a+.027,b-.027):
            w.box(sash,.147,u,(z+h)/2,.225,.062,h-z,mullion)
        if rng.random()<.263:
            low,high = divs[1],divs[2]
            glass.add([w.p(d,u,H) for d,u,H in ((.329,a+.032,low),(.329,b-.032,low),
                       (.131,b-.032,high),(.131,a+.032,high))],[(0,1,2,3)],blue[5])
            w.box(sash,.327,m,low,.064,width,.057,mullion)
        counts['windows'] += 1

    def store(w,z,h,n):
        for i in range(n):
            l,r = w.span*i/n,w.span*(i+1)/n
            w.sheet(glass,.104,l,r,z,h,rng.choice(blue[1:5]))
            w.box(sash,.153,l,(z+h)/2,.143,.057,h-z,mullion)
            for j in range(15):
                u = l+(j+.5)*(r-l)/15
                w.sheet(trim,.114,u-.007,u+.007,z+.094,h-.026,'jack_lines')
                counts['frit_stripes'] += 1
        for H in (z,z+.692,h-.024):
            w.box(sash,.134,w.span/2,H,.217,w.span,.071,mullion)

    # A4.01. The western teaching-office slots shift by roughly half a pane
    # between levels 2 and 3. Much of the rear wall has wider, darker panels.
    for i in range(len(RING)):
        w = wall(i)
        n = {1:4,3:2,5:1,6:7,8:2,10:4,11:4,12:4,13:1,15:5,17:1,19:8}.get(i)
        for level,(z,h) in enumerate(((90.42,94.23),(94.23,98.791))):
            if n and not (i==12 and level==0):
                for j in range(n):
                    bay(w,j*w.span/n,(j+1)*w.span/n,z,h,-1 if not level else 1,i==19)
            else:
                plate(w,0,w.span,z,h,i in (16,17,18,19))
            w.box(trim,.213,w.span/2,z,.113,w.span,.037,mullion)
        if i in (11,12):
            continue
        if i in (1,3,5,6,8,10):
            store(w,85.779,90.422,max(2,round(w.span/1.326)))
            w.box(cement,.033,w.span/2,84.109,.144,w.span,3.381,cast)
        elif i in (15,19):
            for j in range(n):
                if j in (2,3) and i==19:
                    plate(w,j*w.span/n,(j+1)*w.span/n,86.601,90.422,True)
                else:
                    bay(w,j*w.span/n,(j+1)*w.span/n,86.601,90.422,1,i==19)
        else:
            plate(w,0,w.span,85.377,90.418,i in (16,17,18,19))

    def beam(f,a,b,width,depth,mat):
        delta = b-a
        f.box((a+b)*.5,(width,depth,delta.length),mat,
              delta.to_track_quat('Z','Y').to_matrix())

    # Glass ramp on the oblique southwest face. Rising black head, thin
    # mullions, translucent apron, narrow rails and vertical ceramic lines.
    w = wall(11)
    for i in range(12):
        l,r = i*w.span/12,(i+1)*w.span/12
        z0,z1 = 86.267+i*3.81/12,86.267+(i+1)*3.81/12
        for a,b,mat in ((0,.833,'jack_mist'),(.833,4.083,rng.choice(blue[1:5]))):
            stair.add([w.p(.471,t,h) for t,h in ((l,z0+a),(r,z1+a),(r,z1+b),(l,z0+b))],
                      [(0,1,2,3)],mat)
        w.box(stair,.494,l,z0+2.074,.172,.052,4.159,mullion)
        for j in range(7):
            t = (j+.5)/7
            u = l+(r-l)*t
            z = z0+(z1-z0)*t
            w.sheet(trim,.48,u-.007,u+.007,z+.853,z+4.051,'jack_lines')
        counts['stair_lights'] += 1
    for z,H in ((86.259,.131),(87.098,.064),(90.36,.213)):
        beam(stair,w.p(.494,0,z),w.p(.494,w.span,z+3.81),H,.157,mullion)
    store(wall(12),90.078,94.226,8)
    entry_w = span(lo[12],lo[13])
    store(entry_w,86.646,90.111,7)
    for i in range(62):
        w = wall(12)
        w.box(ceiling,-.219,(i+.5)*w.span/62,90.117,1.332,w.span/62-.012,.079,
              rng.choice((cedar,fir)))

    def door(w,x,y,idx,pair=False):
        u = (Vector((x,y))-w.start).dot(w.axis)
        pt = w.p(.217,u,0)
        z = grade(*pt.xy)+.036
        entrances[str(idx)] = [round(v,3) for v in (pt.x,pt.y,z)]
        count = 2 if pair else 1
        for j in range(count):
            c = u+(j-.5*(count-1))*.983
            w.sheet(entry,.311,c-.474,c+.474,z,z+2.533,rng.choice(blue[:3]))
            for v in (c-.456,c+.456):
                w.box(entry,.352,v,z+1.271,.109,.077,2.546,mullion)
            for H in (.109,1.061,2.491):
                w.box(entry,.344,c,z+H,.106,.955,.091 if H>.15 else .197,mullion)
            handle = c+(.346 if not j else -.346)
            for H in (.817,1.458):
                w.box(entry,.415,handle,z+H,.177,.034,.03,al)
            entry.stem(w.p(.486,handle,z+.692),w.p(.486,handle,z+1.596),.021,.021,al,8)
        w.box(entry,.289,u,z+.012,.487,count*1.032,.047,al)
        if pair:
            w.box(entry,.252,u,z+2.811,.114,2.119,.353,navy)
            letters(entry,col,w,'2080 West Mall',.32,u,z+2.816,1.736,letter)
        for i in range(5):
            for j in range(3):
                vs = []
                for d0,u0 in ((0,0),(.592,0),(.592,.597),(0,.597)):
                    v = w.p(.393+j*.602+d0,u-1.506+.607*i+u0,0)
                    vs.append((v.x,v.y,grade(*v.xy)+.037))
                site.add(vs,[(0,1,2),(0,2,3)],pave)

    door(entry_w,-239.1605,-257.0745,386,True)
    door(wall(1),-241.572,-210.8282,387)
    door(wall(3),-247.0447,-213.476,388)
    door(wall(1),-239.9951,-210.9397,843)
    door(wall(17),-235.0432,-240.4244,844)

    # DP23013 A2.04 and A5.01. Sloping clerestory strip, central equipment
    # screen and three independently louvred heat-recovery enclosures.
    x0,x1,y0,y1 = -247.903,-245.311,-237.456,-221.746
    sky.box(((x0+x1)/2,(y0+y1)/2,99.434),(x1-x0,y1-y0,1.062),grey)
    for i in range(11):
        a,b = y0+(y1-y0)*i/11,y0+(y1-y0)*(i+1)/11
        sky.add([(x0,a,99.93),(x1,a,101.731),(x1,b,101.731),(x0,b,99.93)],[(0,1,2,3)],blue[i%5])
        beam(sky,Vector((x0,a,99.949)),Vector((x1,a,101.748)),.073,.054,al)
        sky.box((x1,(a+b)/2,100.821),(.067,b-a-.019,1.792),blue[(i+1)%5])
    for y in (y0,y1):
        sky.add([(x0,y,99.929),(x1,y,99.929),(x1,y,101.725)],[(0,1,2)],cast)
    for y in (-217.931,-225.697,-233.616):
        plant.box((-243.173,y,99.621),(3.353,6.204,1.574),grey)
        plant.box((-243.173,y,100.461),(3.467,6.256,.119),al)
        for s in (-1,1):
            for j in range(13):
                plant.box((-243.173+s*1.694,y,99.027+j*.097),(.092,5.773,.052),cast)
    for f,title in [(hull,'Shell'),(cement,'Fibre cement'),(glass,'Spandrels and panes'),
                    (sash,'Mullions'),(stair,'Inclined stair glazing'),(ceiling,'Soffit'),
                    (entry,'Entrances'),(trim,'Frit and fasteners'),(sky,'Clerestory'),
                    (plant,'Roof equipment'),(site,'Landings')]:
        obj = gm.asset(col,'Jack Bell | '+title,f,origin=np.mean(f.v,axis=0))
        obj.parent = frame
        if f is hull:
            obj['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-261.843,-260.774,(-247.061,-245.912,92.777),22.537),
        (VIEWS[1],-230.029,-262.669,(-241.253,-255.973,91.712),20.036)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(uid='VBL10081',testing='pending',renewed=2026,roof_top_m=101.768,
                entries=entrances,cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**counts)
