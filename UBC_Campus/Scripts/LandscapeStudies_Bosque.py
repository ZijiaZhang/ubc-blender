"""Pin oak grove, shaded beds and the pedestrian avenue by the Life Building.

The registered trees and TIN remain the source of each root, trunk and lawn.
Local bark relief uses the two mesh surfaces where their profiles overlap.
The herb layer is a summer estimate. Pending user testing.
"""
from math import cos, pi, sin, tau
from random import Random
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from LandscapeStudies_Boulevard import flakes
import LandscapeStudies_SouthernRoots as roots
from Mall_North import _mesh
from Maquette import Form


MODULE = "BosqueBeds"
VIEWS = ("OakGlade","LifePines","AthletesGarden")
SCANS = roots.SCANS
UP = Vector((0.,0.,1.))
# campus_trees OBJECTID with diameter at breast height in cm.
OAK = {2122:67,2123:60,2124:62,2125:48,2126:56,2127:59,2128:72,2129:49,
       2130:37,2131:49,2139:54,2140:53,2141:49,2142:65,2143:51,2144:47,
       2145:51,2146:61,2147:63,2148:63,2149:58,2150:55,2151:50,2152:55,
       2164:59,2165:51,2166:39,2167:49}
PLANE = {5281:72,5282:51,5283:60,5284:70,5285:52,5286:57}
SHRUBS = (5278,5279,16739)
# Inset west beds and the two diagonal members of OBJECTID 12057.
SITES = (
    ("West return",2764,((182.823,-146.583),(186.946,-146.584),
                          (186.955,-132.892),(182.827,-132.897))),
    ("Redbud",2771,((181.755,-128.628),(186.958,-128.623),
                     (186.962,-123.911),(181.756,-123.917))),
    ("Pines",2818,((180.421,-99.362),(186.978,-99.353),
                    (187.005,-79.379),(180.379,-79.317))),
    ("East wedge",12057,((284.093,-93.512),(291.137,-93.579),(284.08,-82.393))),
    ("East taper",12057,((294.427,-93.532),(295.822,-93.545),
                          (295.855,-79.794),(286.188,-79.773))),
)
FERN = ((.058,.134,.033),(.129,.197,.063),(.075,.109,.039),(.038,.094,.031))
GROUND = ((.061,.144,.029),(.079,.143,.041),(.093,.129,.048),(.061,.113,.043))


def ground_strip(foot,side,extent,width,grade,details,rng,tilt):
    """One root shoulder. Its low flanks tuck beneath the soil across the fan."""
    p = foot.copy()
    left = UP.cross(side)
    tint = rng.choice(((.092,.061,.041),(.083,.044,.025),(.117,.082,.041)))
    stages = (0.,.18,.33,.51,.68,.84,1.)
    verts,weights,faces = [],[],[]
    phase = rng.random()*tau
    for j,t in enumerate(stages):
        p = foot+side*extent*t+left*(sin(phase+t*5.7)-sin(phase))*width*.57
        z,kind,n = grade.hit(p.x,p.y)
        if kind!=5 or n<.76:
            return False
        p.z=z
        half = width*(1.-t*.74)*rng.uniform(.88,1.10)
        crest = (.042+.127*tilt)*(1.-t)**1.6+.023-.042*t*t
        for i,k in enumerate((-1.,-.51,-.11,.16,.61,1.)):
            q=p+left*half*k
            if i in (0,5):
                q.z-=.042
            else:
                q.z+=crest*(1.-abs(k)**1.68)+rng.uniform(-.005,.004)
            verts.append(q)
            weights.append((.40,.72,.97,.81,.65,.31)[i]*rng.uniform(.81,1.08))
            if j and i:
                a=len(verts)-8
                faces.extend(((a,a+6,a+7),(a,a+7,a+1)))
    details.paint(verts,faces,tint,weights)
    return True


def collar(tree,dbh,grade,earth,detail,rng,stats):
    """A clipped collar of disturbed soil. Omit any arc over a path."""
    p=tree.matrix_world.translation.copy()
    z,kind,n=grade.hit(p.x,p.y)
    if kind!=5 or n<.79:
        return
    p.z=z
    base = min(1.59,.67+.0112*dbh)*rng.uniform(.91,1.07)
    count = 42
    rings = (.09,.28,.51,.74,.91,1.)
    rotation=rng.uniform(0,tau)
    verts,faces=[p+UP*.044],[]
    edges=[]
    for j in range(count):
        angle=rotation+tau*j/count
        d=radial(angle)
        radius=base*(1.+.076*sin(angle*4+rotation)+.089*cos(angle*3)+rng.uniform(-.08,.08))
        while radius>.21:
            hits = [grade.hit(*(p+d*radius*t).xy) for t in (*rings,1.+.11/radius)]
            if all(m==5 and slope>.81 for _,m,slope in hits):
                break
            radius-=.086
        if radius<=.21:
            edges.append(None)
            continue
        edges.append(len(verts))
        for t,(h,_,_) in zip(rings,hits):
            q=p+d*(radius*t)
            q.z=h+(.041*(1.-t*t)+rng.uniform(-.005,.004) if t<1. else -.008)
            verts.append(q)
    for a,b in zip(edges,edges[1:]+edges[:1]):
        if a is None or b is None:
            continue
        faces.append((0,a,b))
        for j in range(len(rings)-1):
            u,v=a+j,b+j
            faces.extend(((u,u+1,v+1),(u,v+1,v)))
    if not faces:
        return
    earth.add(verts,faces,"Garden | Earth")
    stats["collars"]+=1
    lobes=rng.randrange(4,8)
    for j in range(lobes):
        side=radial(rotation+(j+rng.uniform(-.21,.21))*tau/lobes)
        if ground_strip(p,side,base*rng.uniform(.51,.89),dbh*.0025,grade,detail,rng,dbh*.0167):
            stats["root_shoulders"]+=1
    for j in range(53):
        d=radial(rng.uniform(0,tau))
        point=p+d*rng.uniform(.78,1.73)*base
        z,m,slope=grade.hit(*point.xy)
        if m!=5 or slope<.86 or grade.hit(*(point+d*.159).xy)[1]!=5:
            continue
        point.z=z+.004
        if j<13:
            detail.dry_leaf(point,rng)
            stats["leaves"]+=1
        else:
            detail.lump(point,d*rng.uniform(.009,.044),UP.cross(d)*rng.uniform(.003,.014),
                        UP,rng.uniform(.003,.014),rng.choice(((.104,.083,.044),(.063,.036,.014),
                        (.164,.133,.082),(.078,.041,.026))),rng)
            stats["chips"]+=1


def frond(g,p,d,scale,colour):
    """Recurved rachis and paired pinnae folding along its centre."""
    r=g.rng
    side=UP.cross(d)
    droop=r.uniform(.37,.72)
    twist=r.uniform(-.47,.47)
    q=p
    for j in range(1,12):
        t=j/11.
        rise=1.08*t-droop*t*t
        end=p+d*scale*(t*.71+t*t*.28)+UP*scale*rise+side*twist*t*t*scale*.24
        a=side*(.005-.002*t)
        g.part([q-a,q+a,end+a,end-a],[(0,3,1),(1,3,2)],(.17,.192,.07),[.68,.57,1.,.82])
        if j>2:
            for sign in (-1,1):
                root=q.lerp(end,.32+.17*sign)
                length=scale*.25*(sin(pi*(t-.147)*1.11)**.64)
                tip=root+(side*sign+d*(.37+.34*t)+UP*(.12+twist*sign))*length
                m=root.lerp(tip,.51)+UP*scale*.037
                w=d*scale*(.037-.016*t)
                ridge=m+UP*.005
                g.part([root,ridge-w,m,ridge+w,tip],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],
                       colour,[.43,.89,.61,1.04,r.uniform(.85,1.26)])
                g.leaves+=1
        q=end
    g.shoots+=1


def plant(col,frame,grade,label,oid,outline,key,trunks):
    # The interior lies left of every directed boundary on these convex beds.
    rows=[Vector((x,y)) for x,y in outline]
    edges=[(a,(b-a).normalized()) for a,b in zip(rows,rows[1:]+rows[:1])]
    x0,y0=np.min(outline,axis=0)
    x1,y1=np.max(outline,axis=0)
    g=Understory(88230+key)
    rng=g.rng
    occupied=[]
    for _ in range(round((x1-x0)*(y1-y0)*6)):
        x,y=rng.uniform(x0,x1),rng.uniform(y0,y1)
        clear=min((y-a.y)*d.x-(x-a.x)*d.y for a,d in edges)
        if clear<.199 or any((x-u)**2+(y-v)**2<.365**2 for u,v in trunks):
            continue
        pos=frame.matrix_world@Vector((x,y,0.))
        z,m,n=grade.hit(*pos.xy)
        if m!=6 or n<.74:
            continue
        tall=clear>.54 and sin(x*1.84-y*.29)+.6*cos(y*1.127)>.12
        radius=.67 if tall else .48
        if any((x-u)**2+(y-v)**2<max(r,radius)**2 for u,v,r in occupied):
            continue
        occupied.append((x,y,radius))
        p=Vector((x,y,z-.011))
        if tall and (oid==2818 or rng.random()<.46):
            first=rng.random()*tau
            tint=rng.choice(FERN)
            for j in range(rng.randint(4,7)):
                frond(g,p,radial(first+2.4*j),rng.uniform(.36,.597),tint)
        elif tall or rng.random()<.32:
            hue=rng.choice(GROUND)
            h=rng.uniform(.402,.698) if tall else rng.uniform(.17,.29)
            for j in range(5 if tall else 3):
                g.shoot(p,h*rng.uniform(.66,1.17),min(clear-.16,.27),hue)
        else:
            g.sedge(p,rng.uniform(.122,.24),rng.uniform(.07,.25))
    if g.faces:
        ob=_mesh(col,frame,"Life understory",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        ob.name=ob.data.name="Bosque | "+label
        ob["ground_source"]="UBCV landscape_soft "+str(oid)+", TIN class 6"
    return dict(groups=len(occupied),shoots=g.shoots,leaflets=g.leaves,blades=g.blades)


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    inv=frame.matrix_world.inverted()
    grade=Grade(scene)
    col=group(scene,"148 | University Commons · Pin oak roots and Life beds",MODULE)
    col["source"]="UBCV campus_trees and landscape_soft 2761,2766,2804,2764,2771,2818,12057,2862."
    gm.materials[roots.FLECK]=bpy.data.materials[roots.FLECK]
    gm.meters[roots.FLECK]=1.
    gm.materials["Garden | Earth"]=bpy.data.materials["Garden | Earth"]
    gm.meters["Garden | Earth"]=1.43
    proxies=roots.trunks(bpy.data.meshes[roots.PROXY])
    sizes={**OAK,**PLANE}
    trees={int(o["tree_id"]):o for o in scene.objects if str(o.get("tree_id","")).isdigit()
           and (int(o["tree_id"]) in sizes or int(o["tree_id"]) in SHRUBS)}
    stats=dict(cameras=list(VIEWS),tree_ids=sorted(trees),collars=0,root_shoulders=0,
               bark_flecks=0,max_bark_offset_m=0.,leaves=0,chips=0,understory={})
    groups={}
    for uid,dbh in sizes.items():
        ob=trees.get(uid)
        if ob is None:
            continue
        location=inv@ob.matrix_world.translation
        key="East" if uid in PLANE else "Oak row "+str(round(-location.y/9.))
        if key not in groups:
            groups[key]=Form(),roots.Flecks()
        soil,detail=groups[key]
        rng=Random(231201+uid)
        collar(ob,dbh,grade,soil,detail,rng,stats)
        if ob.data.name==roots.PROXY:
            if uid in OAK:
                roots.crust(detail,ob,proxies,rng,stats)
            else:
                flakes(ob,proxies,detail,rng,stats)
    for key,(soil,detail) in groups.items():
        if soil.f:
            ob=gm.asset(col,"Bosque | Worn turf "+key,soil,origin=np.mean(soil.v,axis=0))
            for poly in ob.data.polygons:
                poly.use_smooth=True
        if detail.f:
            detail.finish(col,"Bosque | Windblown roots and patina "+key,np.mean(detail.v,axis=0))
    trunks=[tuple((inv@ob.matrix_world.translation).xy) for ob in trees.values()]
    for i,(label,oid,outline) in enumerate(SITES):
        stats["understory"][label]=plant(col,frame,grade,label,oid,outline,i,trunks)
    def eye(x,y,h):
        z=grade(*(frame.matrix_world@Vector((x,y,0))).xy)
        return (x,y,z+h)
    for name,start,aim,mm in (
            (VIEWS[0],(173.83,-112.581),(168.896,-110.289,.64),21.7),
            (VIEWS[1],(179.30,-85.67),(182.73,-83.65,.74),22.36),
            (VIEWS[2],(282.31,-89.65),(286.22,-90.21,.89),23.1)):
        camera(col,name,eye(*start,1.645),eye(*aim),mm).parent=frame
    bpy.context.view_layer.update()
    return stats
