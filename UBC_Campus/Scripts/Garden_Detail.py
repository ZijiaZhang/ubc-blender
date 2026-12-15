"""Small-scale exterior elements. Construction details estimated from the UBC garden drawings and photographs."""
from Garden_Materials import Form,asset
from mathutils import Vector,Matrix
import numpy as np
from math import pi,tau,sin,cos,atan2
import random
def build(col,d):
    r=random.Random(1306)
    f=Form()
    # Cut stone flights. Interpolate the centre TIN gradient separately at each run.
    for j,stations in enumerate(d['profile']):
        if j==1:continue
        start=stations[5 if j==0 else 0,1];end=stations[-1,1]
        vec=end-start;ang=atan2(vec[1],vec[0])
        steps=round(vec[2]/.159)
        pitch=np.linalg.norm(vec[:2])/steps
        width=np.linalg.norm((stations[0,0]-stations[0,2])[:2])
        for k in range(steps):
            x,y,z=start+vec*((k+.5)/steps)
            top=z+vec[2]/steps*.5+.044
            rot=Matrix.Rotation(ang,3,'Z')
            f.box((x,y,top-.196),(pitch-.004,width+r.uniform(.04,.17),.392),'Coping',rot)
            f.box((x-.493*pitch*cos(ang),y-.493*pitch*sin(ang),top-.024),(.028,width,.036),'Grit',rot)
    asset(col,'Bowl | stone stair flights',f,.007)
    # Continuous tubular rails with understated darkened galvanizing and saddles.
    def rail(x,y1,y2,z,step,n,typ):
        f=Form()
        def rod(a,b,rad,m='GreenPatina'):f.stem(a,b,rad,rad,m,16)
        for i in range(n+1):
            y=y1+(y2-y1)*i/n
            rod((x,y,z-.13),(x,y,z+1.01),.037)
            rod((x,y,z+.022),(x,y,z+.045),.098,'Pewter')
            for s in [-1,1]:rod((x+s*.065,y,z+.04),(x+s*.065,y,z+.056),.012,'Aluminium')
            if i<n:rod((x,y,z+1.024),(x,y+(y2-y1)/n,z+1.024),.044)
            rod((x,y-.041,z+1.024),(x,y+.041,z+1.024),.048,'Pewter')
        for i in range(1,step+1):rod((x,y1,z+.925*i/(step+.33)),(x,y2,z+.925*i/(step+.33)),.014)
        asset(col,typ,f)
    rail(-66.78,-32.96,-2.44,89.47,3,15,'Main Mall | tubular guard')
    f=Form()
    for i in range(15):
        f.box((-66.74,-32.96+(i+.5)*30.52/15,89.402),(.34,30.52/15-.011,.218),'Coping')
    for z in [84.64,85.04,85.44]:
        dy=(z-84.64)*1.88
        f.box((-45.22,-27.68-dy,z-.514),(12.32,.813,1.028),'Coping')
        for j in range(6):
            for k in range(5):
                f.box((-50.36+2.06*j,-27.362-dy-.146*k,z+.018),(2.044,.138,.043),'Cedar')
    asset(col,'Terrace | slatted timber tiers and coping',f,.006)
    for i,(x,y,z,a) in enumerate([(-67.71,-5.02,89.45,0),(-67.71,-28.2,89.45,0),(-67.71,-25.76,89.45,0),(18.21,-17.98,86.405,0),(20.71,-29.88,86.4,pi/2),(20.71,-32.52,86.4,pi/2),(-5.86,1.23,86.8,0)]):
        f=Form();r0=Matrix.Rotation(a,3,'Z')
        def part(t,s,m):f.box(Vector((x,y,z))+r0@Vector(t),s,m,r0)
        for u in [-.79,.79]:
            part((0,u,.152),(.49,.194,.501),'Coping')
            part((0,u,.387),(.59,.225,.052),'Pewter')
        for k in range(6):
            part((-.254+k*.101,0,.439),(.094,2.144,.065),'Cedar')
            for u in [-.79,.79]:
                p=Vector((x,y,z))+r0@Vector((-.254+k*.101,u,.47))
                f.stem(p,p+Vector((0,0,.004)),.008,.008,'Pewter',8)
        asset(col,'Seat %02d | cedar and stone'%(i+1),f,.001)
    # Low-profile plaza fixtures
    f=Form()
    for x,y,z in [(3.62,-26.6,86.37),(18.3,-7.3,86.4),(18.2,-27.74,86.4),(21.6,-36.1,86.4),(-3.8,5.9,86.75)]:
        for a,b,w,v,m in [(-.35,.124,.154,.154,'Pewter'),(.121,.64,.091,.071,'Pewter'),(.62,4.25,.065,.046,'Pewter'),(4.23,4.318,.186,.242,'Dial'),(4.31,4.37,.319,.319,'Pewter'),(4.37,4.41,.32,.058,'Pewter')]:
            f.stem((x,y,z+a),(x,y,z+b),w,v,m,20)
    asset(col,'Plaza | pedestrian lights',f)
    # Three modest vertical fountain jets, photographed as a frozen instant.
    f=Form();drops=Form()
    for j,y in enumerate([-20.55,-17.97,-15.37]):
        x=12.18;h=[.48,.62,.52][j]
        f.stem((x,y,86.63),(x,y,86.708),.071,.041,'Bronze',14)
        for k in range(15):
            a=tau*k/15;rad=r.uniform(.04,.27)
            last=Vector((x,y,86.7))
            for i in range(1,16):
                t=i/15;stride=rad*t
                z=86.695+4*h*t*(1-t)-.05*t
                pos=Vector((x+stride*cos(a),y+stride*sin(a),z))
                if i<8 and k%2==0:f.stem(last,pos,.008,.007,'Water spray',6)
                else:
                    for _ in range(3):
                        p=pos+Vector(tuple(r.uniform(-.03,.03) for _ in range(3)))
                        drops.stem(p,p+Vector((0,0,.013)),.005,.004,'Water spray',5)
                last=pos
            for i in range(8):
                angle=r.random()*tau;d0=r.uniform(.067,.38)
                p=(x+d0*cos(angle),y+d0*sin(angle),86.639)
                drops.stem(p,(p[0],p[1],p[2]+r.uniform(.004,.035)),.015,.005,'Water spray',5)
    asset(col,'Buck Fountain | nozzles and water',f);asset(col,'Buck Fountain | spray',drops)
