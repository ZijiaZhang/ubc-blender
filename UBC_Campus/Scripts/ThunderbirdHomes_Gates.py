"""Additive gate finishes for v019, leaving the v018 HomesMall source intact.

Photo controls: UBC Housing's 6335 Thunderbird Crescent street and gateway
images. See Documentation/Research/ThunderbirdHomes.md. No imported imagery.
"""
from math import ceil
import bpy
from mathutils import Vector
import Garden_Materials as gm
from Campus_Access import Grade, group, camera
from Maquette import Form
from Mall_Residence import Wall
from ThunderbirdHomes_Blocks import HOUSES, SCANS as HOME_SCANS, outlines
import json
from pathlib import Path


ROOT=Path(__file__).resolve().parents[1]
MODULE='GateDetailMall'
VIEWS=['SelkirkReturn']
SCANS={k:v for k,v in HOME_SCANS.items() if k in (
    'Homes | Float finish','Homes | Walk units','Homes | Buff 1','Homes | Rain shadow')}


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    inv=world.inverted()
    tin=Grade(scene)
    data=json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    assert scene.unit_settings.scale_length==1. and 'THR5 | Paved walk' in scene.objects
    col=group(scene,'97 | Thunderbird Residence · gateway finishes',MODULE)
    col['sources']='UBC Housing exterior 6335 Thunderbird Crescent, September 2026. UBCv routes and building plans.'
    for key,label in [('plane','Homes | Float finish'),('stone','Homes | Walk units'),
                      ('base','Homes | Rain shadow'),('buff','Homes | Buff 1'),('alum','Garden | Aluminium'),
                      ('trim','Campus skin | White'),('glass','Street | Reflected daylight 2'),
                      ('dark','Street | Black gasket'),('blind','IBLC | Blind'),('sill','Garden | Coping')]:
        gm.materials['gate_'+key]=bpy.data.materials[label]
        gm.meters['gate_'+key]=2.367
    def terrain(xy):
        return tin(*(world @ Vector((*xy,0.))).xy)
    report={}
    for code,(uid,name,_,_,entry,left,right,aim) in HOUSES.items():
        rec,=[o for o in data if o['code']==code]
        assert rec['attributes']['uid']==uid
        loops,_,top=outlines(rec,inv)
        ring=min(loops,key=lambda ps:min((p-Vector(left)).length for p in ps))
        j=min(range(len(ring)),key=lambda i:(ring[i]-Vector(left)).length)
        ring=ring[j:]+ring[:j]
        end=min(range(len(ring)),key=lambda i:(ring[i]-Vector(right)).length)
        arcs=[ring[round(end*i/4)] for i in range(5)]
        origin=Vector(entry)
        front=(Vector(aim)-origin).normalized()
        side=Vector((-front.y,front.x))
        plinth=terrain(origin)
        ledge=plinth+(top-plinth)*.465
        pitch=(top-ledge)*.5
        fill,frames,walk,apron=Form(),Form(),Form(),Form()
        def loc(d,t):
            return origin+d*front+t*side
        def put(label,f,solid=False):
            obj=gm.asset(col,code+' | '+label,f,0.,(*origin,plinth))
            obj.parent=frame
            if solid:
                obj['collider']='mesh'
            return obj
        for i,(a,b) in enumerate(zip(arcs,arcs[1:])):
            w=Wall(a,b)
            length=w.w
            # Expose the opening and its original glazing. Cover only the
            # dark-backed infill between the pale reveal and the fascia.
            w.box(fill,.089,length*.5,ledge+.476,.085,length+.033,.607,'gate_plane')
            for u in (.072,length-.072):
                w.box(fill,.091,u,ledge+pitch*.583,.083,.154,pitch*.785,'gate_plane')
            # A second plane uses the full-height clerestory proportions.
            # It sits clear of the earlier sash and within a projected lip.
            z=ledge+pitch+.425
            height=top-.397-z
            mid=z+height*.5
            w.box(fill,.18,length*.5,mid,.118,length+.052,height+.14,'gate_plane')
            width=length-.108
            w.box(frames,.247,length*.5,mid,.046,width,height,'gate_dark')
            w.box(frames,.279,length*.5,mid,.016,width-.039,height-.038,'gate_glass')
            if (i+int(code[-1]))%3==0:
                drop=height*(.341 if i<2 else .631)
                w.box(frames,.292,length*.263,z+height-drop*.5,.008,width*.475,drop,'gate_blind')
                w.box(frames,.299,length*.263,z+height-drop,.018,width*.488,.021,'gate_alum')
            for u in (.058,length*.5,length-.058):
                w.box(frames,.304,u,mid,.084,.062,height+.074,'gate_trim')
            for h in (z,top-.396):
                w.box(frames,.31,length*.5,h,.094,width,.057,'gate_trim')
            w.box(frames,.266,length*.5,z-.061,.296,length+.088,.075,'gate_sill')
            w.box(frames,.323,length*.5,top-.167,.514,length+.172,.174,'gate_alum')
            w.box(frames,.48,length*.5,top-.288,.156,length+.124,.077,'gate_trim')
        # Wrap the two exposed joints adjacent to the passage, including
        # the lower end of each riser along the front wing.
        for j in (0,end,end+1,len(ring)-1):
            p=ring[j]
            before,after=Wall(ring[j-1],p),Wall(p,ring[(j+1)%len(ring)])
            x,y=before.p(.131,before.w,0).xy,after.p(.131,0,0).xy
            if (x-y).length<.01:
                continue
            w=Wall(x,y)
            z=terrain(p)-.11
            w.box(fill,.004,w.w*.5,(ledge+z)*.5,.063,w.w+.052,ledge-z+.041,'gate_buff')
        for p in (ring[-1],ring[end+1]):
            z=terrain(p)
            fill.stem((*p,z+.129),(*p,ledge),.122,.125,'gate_alum',12)

        # Replace the grass patch below the roof with close-set concrete
        # panels. A continuous underlay spans the narrow paving joints.
        station=max((p-origin).dot(front) for p in ring[:end+1])
        start=min((p-origin).dot(front) for p in (arcs[0],arcs[-1]))-4.92
        last=min(station+1.18,{'THR4':22.095,'THR5':22.451}.get(code,100.))
        n=ceil((last+1.25)/.49)
        length=(last+1.25)/n
        def hit(d,t,rise):
            p=loc(d,t)
            return Vector((*p,terrain(p)+rise))
        for j in range(n):
            a=-1.25+j*length
            b=a+length
            # Three lanes share edges so collision never follows individual
            # material transitions or paver joints under the arch.
            for i in range(3):
                u=-1.369+i*(2.738/3)
                v=u+2.738/3
                walk.add([hit(d,t,.024) for d,t in ((a,u),(b,u),(b,v),(a,v))],[(0,1,2,3)],'gate_base')
                apron.add([hit(d,t,.032) for d,t in ((a+.006,u+.006),(b-.006,u+.006),
                           (b-.006,v-.006),(a+.006,v-.006))],[(0,1,2,3)],'gate_stone')
        n=ceil((last-start)/.534)
        for side_sign,end_p in ((-1,arcs[0]),(1,arcs[-1])):
            width=abs((end_p-origin).dot(side))-.215
            lanes=max(1,round((width-1.372)/.742))
            for j in range(n):
                a=start+j*(last-start)/n+.004
                b=start+(j+1)*(last-start)/n-.004
                for i in range(lanes):
                    u=side_sign*(1.372+i*(width-1.372)/lanes+.005)
                    v=side_sign*(1.372+(i+1)*(width-1.372)/lanes-.005)
                    xy=[(a,u),(b,u),(b,v),(a,v)]
                    if side_sign<0:
                        xy.reverse()
                    apron.add([hit(d,t,.028) for d,t in xy],[(0,1,2,3)],'gate_sill' if i==lanes-1 else 'gate_stone')
        put('Roughcast returns',fill)
        put('High corner lights',frames)
        put('Gateway path support',walk,True)
        put('Entrance pavement',apron)
        report[code]=dict(path_start_m=-1.25,path_end_m=round(last,4),panels=len(apron.f),
                          glass_height_m=round(pitch-.822,4))
        if code=='THR3':
            eye=loc(station+13.881,-1.28)
            target=loc(station-.13,.297)
            camera(col,'SelkirkReturn',(*eye,terrain(eye)+1.648),(*target,ledge+.462),18.484).parent=frame
    bpy.context.view_layer.update()
    return report
