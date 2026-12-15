"""Supplementary garden-frame retaining returns for Stair C and two tree wells.
Dimensions inferred to contain the existing graded TIN. No edits to terrain,
surveyed tree wells or seat and stair meshes. PFS L201 / L501 planting context.
"""
from math import cos, sin, tau, ceil
from random import Random
from mathutils import Vector, Matrix
import bpy
from South_Grade import START, PITCH, EAST, SEATS, LEVEL
import Garden_Materials as gm
from Maquette import Form


def add(col,frame):
    rng=Random(201806)
    uniform=rng.uniform
    panels,trim,plants,ties=Form(),Form(),Form(),Form()
    for tag in ['Cast','Coping','Earth','Grit']:
        m=gm.materials[tag]=bpy.data.materials['Garden | '+tag]
        gm.meters[tag]=m.get('metres_per_tile',2.4)
    for i in range(6):
        tag='Leaves'+str(i)
        gm.materials[tag]=bpy.data.materials['Sedgewick | '+tag]
        gm.meters[tag]=1.
    def store(f,name,edge=0.,solid=False):
        o=gm.asset(col,'Stair C | '+name,f,edge,(-51,-48,84.5))
        o.parent=frame
        if edge:
            o.modifiers[0].segments=2
        if solid:o['collider']='mesh'
        return o

    # Drifts of glossy, folded evergreen leaves and a few older bronze tips.
    nz=0
    def rosette(root,radius,overhang,shade):
        nonlocal nz
        nz+=1
        phase=uniform(0,tau)
        for j in range(14):
            a=phase+j*2.39996
            d=Vector((cos(a),sin(a),0)); side=Vector((-sin(a),cos(a),0))
            length=radius*uniform(.67,1.22)
            fall=max(0.,d.dot(overhang))**2
            height=radius*uniform(.31,.83)
            p=root+Vector((0,0,.001))
            mid=p+d*(length*.55)+Vector((0,0,height))
            tip=p+d*length+Vector((0,0,height*uniform(.03,.82)-fall*length*uniform(.31,.82)))
            w=uniform(.034,.079)*length/.31
            hue=max(0,min(3,shade+rng.choice([-1,0,0,0,1])))
            if rng.random()<.034:hue=rng.choice([4,5])
            plants.add([p,mid-side*w,tip,mid+side*w,mid+Vector((0,0,.021))],
                       [(0,1,4),(4,1,2),(0,4,3),(3,4,2)],'Leaves'+str(hue))

    count=0
    def wall(start,end,normal,low,high,depth=.72,rows=2):
        nonlocal count
        # The two copings overhang the shadow recess. Break the exposed face
        # at formwork seams and keep the actual retaining slab behind them.
        a=Vector((*start,0.)); u=Vector((*end,0.))-a
        length=u.length; u.normalize()
        front=Vector((*normal,0.)); up=Vector((0,0,1))
        rot=Matrix((u,up.cross(u),up)).transposed()
        n=max(1,ceil(length/1.38))
        def piece(f,along,inset,z,w,d,h,mat):
            f.box(a+u*along-front*inset+up*z,(w,d,h),mat,rot)
        piece(panels,length/2,(depth+.038)*.5,(low+high-.12)*.5,
              length,depth-.038,high-.12-low,'Grit')
        piece(panels,length/2,(depth+.16)*.5,high-.079,length-.003,depth-.16,.108,'Earth')
        for i in range(n):
            mid=(i+.5)*length/n; w=length/n
            count+=1
            piece(panels,mid,.046,(low+high-.109)/2,w-.011,.095,high-.109-low,'Cast')
            piece(trim,mid,.066,high-.053,w-.008,.222,.106,'Coping')
            piece(trim,mid,.007,high-.14,w-.008,.032,.027,'Grit')
            for q in [-1,1]:
                p=a+u*(mid+q*(w*.5-.108))+front*.001+up*(high-.29)
                ties.stem(p,p+front*.005,.017,.014,'Grit',8)
        for row in range(rows):
            num=max(1,round(length/.26))
            for i in range(num):
                t=(i+.5+uniform(-.22,.22))*length/num
                inset=.226+row*.237+uniform(-.045,.04)
                if row>0 and rng.random()<.14:continue
                root=a+u*t-front*inset+up*(high-.034)
                shade=rng.choice([0,1,1,1,2,2,3])
                rosette(root,uniform(.242,.381) if row else uniform(.27,.437),
                        front if not row else Vector((0.,0.,0.)),shade)
    # A staggered L follows each seat end and the exposed back of the wider
    # seat below. The new faces fall on the original 225 mm concrete returns.
    heights=[86.47,86.994,87.423,88.072,88.37,88.677]
    for j,(x,high) in enumerate(zip(SEATS,heights)):
        y=-START-j*PITCH
        z=LEVEL+j*.495-.18
        wall((x-.076,y),(x-.076,y-PITCH-.018),(-1,0),z,high)
        if j:
            wall((x-.079,y+.019),(SEATS[j-1]-.082,y+.019),(0,1),z-.046,heights[j-1]-.012)
        else:
            # End return at the junction with the original sloping plaza wall.
            wall((x-.075,y+.025),(x+.59,y+.025),(0,1),z,high-.012,.56,1)
    y=-START-len(SEATS)*PITCH+.013
    for x0,x1,h in [(EAST+.006,-51.98,88.05),(-51.98,-50.16,88.38),
                    (-50.16,SEATS[-1]-.08,88.66)]:
        wall((x0,y),(x1,y),(0,1),87.223,h)

    # Well 74 to well 605. Three planted ledges cover the exposed diagonal
    # TIN shoulders. Front edges stop at the court boundary, rear edges tuck
    # into the slope. The narrow south return closes the old split triangle.
    for x,ys,yn,z,h,d in [
        (-62.408,-49.43,-41.19,84.33,86.118,1.32),
        (-63.666,-49.37,-41.91,85.82,87.538,1.52),
        (-65.091,-49.34,-41.98,87.13,89.104,1.65)]:
        wall((x,ys),(x,yn),(1,0),z,h,d,4)
    wall((-62.414,-49.41),(-61.17,-49.41),(0,1),84.34,86.103,.78)
    wall((-63.726,-49.358),(-62.361,-49.358),(0,1),85.86,87.528,.62)
    wall((-61.24,-49.421),(-61.24,-50.836),(1,0),84.33,86.106,.675)
    store(panels,'Stepped planting returns',.003,True)
    store(trim,'Retaining wall coping and drips',.003)
    store(ties,'Recessed form ties')
    store(plants,'Evergreen drifts on retaining ledges')
    return dict(planting_panels=count,evergreen_rosettes=nz,well_ledges=3,seat_returns=6)
