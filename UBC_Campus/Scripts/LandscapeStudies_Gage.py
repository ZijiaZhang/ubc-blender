"""Walter Gage Plaza. Planting, plaza access and seating in Garden metres.

See UBC DP19001 materials plan and Documentation/Research/LandscapeStudies_Gage.md.
The architectural modules retain all thresholds. Pending user testing.
"""
from math import atan2,ceil,sin,cos,tau
from random import Random
import bpy
from mathutils import Matrix,Vector
import Garden_Materials as gm
from LandscapeStudies_Acadia import CEDAR,SCANS,IRON,rail
from LandscapeStudies_Bosque import frond,FERN,GROUND
from LandscapeStudies_Community import Garden,boulder,STONE
from LandscapeStudies_Crescent import UP,apron,EDGE,SLAB,ZINC,ALLOY
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial
from Maquette import Form
from WestStudies_Audain import letters


MODULE = "GageGardens"
VIEWS = ("GageGarden","GageBoulders","GagePromenade")
# Hardscape 710 joins 3527 and 3006 along a diagonal approaching Gage East.
PATH = ((392.685,50.314),(417.09,50.313),(417.578,50.136),(417.883,49.72),
        (417.978,49.231),(417.797,48.78),(391.184,21.251),(394.03,18.576),
        (396.471,20.482),(397.152,20.147),(397.15,14.47),(399.04,14.47),
        (399.037,23.329),(401.094,25.741),(422.04,47.182),(423.53,47.804),
        (435.714,47.706),(435.693,50.253),(424.435,50.269),(430.672,57.911),
        (430.654,80.967),(428.834,80.965),(428.888,61.272),(423.577,53.454),
        (400.562,53.315),(392.689,53.363))
COURT = ((366.01,39.997),(374.864,39.997),(374.092,50.335),(392.638,50.336),
         (392.638,53.362),(383.293,53.951),(377.37,59.983),(374.983,58.783),
         (380.727,53.37),(372.643,53.37),(372.643,57.251),(366.016,57.251))
SLABS = ((366.014,29.935),(375.649,30.943),(375.472,32.587),(366.014,32.587))


class Marker:
    @staticmethod
    def p(d,u,h):
        return Vector((u,-d,h))


def entrance(site):
    # Wide risers ease into an elevated landing at the north. Their
    # continuous contact profile follows the same endpoints at controller scale.
    treads=Form()
    rails=Form()
    start=32.602
    step=.766
    low=89.501
    rise=.132
    # Retain continuous paving under the west side of the new canopy.
    l,r=368.719,374.832
    site.put("Canopy walk",apron(((366.031,start),(368.701,start),
                                 (368.701,39.986),(366.031,39.986)),site.pt))
    for i in range(5):
        y=start+i*step
        z=low+(i+1)*rise
        for j in range(6):
            x=l+(j+.5)*(r-l)/6
            treads.box((x,y+step*.5,z-.087),((r-l)/6-.006,step,.174),SLAB)
            treads.box((x,y+.039,z+.003),((r-l)/6-.011,.029,.005),EDGE)
    top=low+rise*5
    end=start+step*5
    def landing(x,y,d):
        h=site.pt(x,y,d)
        h.z=top+(h.z-top)*max(.0,min(1.,(y-end)/(39.987-end)))
        return h
    flags=apron(((l,end),(r,end),(r,39.986),(l,39.986)),landing)
    site.put("North landing",flags,True)
    site.put("Entrance steps",treads)
    for x in (368.828,371.784,374.706):
        a,b=Vector((x,start,low+.982)),Vector((x,end,top+.982))
        rail(rails,[a+Vector((0.,-.326,-.172)),a+Vector((0.,-.326,.0)),a,
                    b,b+Vector((0.,.332,.0)),b+Vector((0.,.332,-.172))],.024,ALLOY,10)
        for t in (.06,.49,.94):
            p=a.lerp(b,t)
            rails.stem(p-UP, p,.026,.026,ZINC,9)
    site.put("Step rails",rails,True)
    # A single invisible sloped proxy avoids treads catching a capsule.
    slope=Matrix.Rotation(atan2(top-low,end-start),3,'X')
    ob=bpy.data.objects.new("Gage plaza | Entrance contact",None)
    site.col.objects.link(ob)
    ob.parent=site.frame
    ob.empty_display_size=.035
    ob.location=Vector(((l+r)*.5,(start+end)*.5,(low+top)*.5+.05))-slope.col[2]*.069
    ob.rotation_euler=slope.to_euler()
    ob["collider"]="box"
    ob["size_m"]=[r-l,((end-start)**2+(top-low)**2)**.5,.138]
    wall=Form()
    face=Form()
    wall.box((364.747,32.928,89.876),(2.351,.542,1.068),EDGE)
    wall.box((364.747,32.928,90.428),(2.405,.573,.056),SLAB)
    letters(face,site.col,Marker,"WALTER H. GAGE",-32.644,364.746,90.133,2.082,IRON)
    letters(face,site.col,Marker,"RESIDENCE",-32.644,364.746,89.884,1.513,IRON)
    site.put("Residential marker",wall,True)
    site.put("Marker letters",face)


def bench(site,start,end,bow):
    """Custom slatted seating on paired concrete plinths."""
    f=Form()
    a,b=Vector(start),Vector(end)
    d=(b-a).normalized()
    side=Vector((-d.y,d.x))
    count=round((b-a).length/.087)
    def at(t,u,h):
        p=a.lerp(b,t)+side*(u+4*t*(1.-t)*bow)
        return site.pt(*p,h)
    for j in range(count):
        t=(j+.5)/count
        centre=at(t,.0,.436)
        angle=(at(t,.283,.436)-at(t,-.283,.436)).to_track_quat('Y','Z').to_matrix()
        f.box(centre,((b-a).length/count-.007,.538,.078),CEDAR,angle)
    for side_k in (-.183,.183):
        rail(f,[at(k/10,side_k,.352) for k in range(11)],.036,IRON,8)
    for t in (.103,.5,.897):
        f.box(at(t,.0,.124),(.227,.447,.471),EDGE,Vector((*d,0.)).to_track_quat('X','Z').to_matrix())
    return f


def gardens(site):
    trees=[]
    inverse=site.matrix.inverted()
    for ob in bpy.context.scene.objects:
        if "tree_id" not in ob:continue
        p=inverse@ob.matrix_world.translation
        if 360.<p.x<450. and 17.<p.y<90.:trees.append(p.xy.copy())
    rocks=Form()
    r=Random(3527)
    placements=[]
    for x,y,s in ((376.07,34.74,.589),(375.913,35.56,.412),(376.31,37.188,.636),
                  (376.003,43.106,.514),(376.661,43.586,.471),(383.184,49.17,.499),
                  (386.311,49.073,.634),(389.77,49.108,.478),(402.566,38.992,.779),
                  (405.737,40.82,.599),(412.489,46.19,.621),(410.86,45.113,.47),
                  (421.112,46.98,.429),(427.782,51.349,.764),(428.381,52.323,.512),
                  (430.285,53.491,.667),(433.744,52.188,.441),(433.324,53.314,.576)):
        z,m,_=site.hit(x,y)
        p=Vector((x,y,z-.063))
        if m!=6 or any((p.xy-o).length<s+.281 for o in trees):continue
        boulder(rocks,r,p,s,r.choice((STONE,STONE,EDGE)))
        placements.append((p.xy.copy(),s))
    site.put("Local boulders",rocks,True)
    for code,x0,y0,x1,y1,step in (
            ("3527 south",375.11,22.08,400.,40.32,.692),
            ("3527 north",374.67,40.34,417.82,50.18,.666),
            ("3006",402.51,25.641,436.36,47.664,.614),
            ("3027",425.05,50.424,440.81,68.793,.63),
            ("3039 south",400.75,53.68,424.97,56.094,.517),
            ("3039 east",425.03,56.155,428.62,82.043,.746)):
        g=Understory(1493+int(x0)+int(y0))
        for j in range(ceil((y1-y0)/step)):
            for i in range(ceil((x1-x0)/step)):
                x=x0+(i+r.uniform(.219,.781))*step
                y=y0+(j+r.uniform(.219,.781))*step
                if (x>411.97 and 27.97<y<36.29) or (x>420.1 and 35.8<y<43.941):continue
                if (x>417.44 and 36.168<y<40.331):continue
                p=Vector((x,y))
                if any((p-u).length<s+.139 for u,s in placements):continue
                if any((p-t).length<.478 for t in trees):continue
                if any(site.hit(x+u,y+v)[1]!=6 for u,v in ((0.,0.),(0.,.221),(.221,0.),(-.221,0.),(0.,-.221))):continue
                q=site.pt(x,y,-.028)
                hue=cos(.584*x+.374*y)+sin(.426*x-.346*y)
                if hue>.873:
                    for k in range(4):frond(g,q,radial(tau*k/4),r.uniform(.431,.673),r.choice(FERN))
                elif hue<-.407:g.sedge(q,r.uniform(.288,.496),.126)
                else:
                    for _ in range(3):
                        g.shoot(q,r.uniform(.318,.617),.263,r.choice(GROUND))
        site.planting("Understory "+code,g)
    return len(placements)


def build(scene):
    site=Garden(scene,"268 | Gage · Plaza",MODULE,"Gage plaza",
                "UBC landscape DP19001, UBCV 710, 3006, 3027, 3039 and 3527")
    gm.materials[STONE]=bpy.data.materials[STONE]
    gm.meters[STONE]=1.41
    for label,plan in (("East promenade",PATH),("Gage court",COURT),("South approach",SLABS)):
        site.put(label,apron(plan,site.pt))
    entrance(site)
    rocks=gardens(site)
    for i,(a,b,k) in enumerate((((382.38,50.864),(387.81,50.86),-.221),
                                ((402.63,50.912),(406.915,50.86),-.226),
                                ((374.19,44.834),(374.44,41.11),.095),
                                ((426.414,48.229),(430.77,48.241),-.063))):
        site.put("Slatted bench "+str(i+1),bench(site,a,b,k),True)
    site.view(VIEWS[0],(370.66,51.837),(378.762,45.748,.932),24.861)
    site.view(VIEWS[1],(411.59,41.731),(406.081,45.072,.671),22.912)
    site.view(VIEWS[2],(368.946,28.782),(366.478,36.938,1.316),23.058)
    return dict(cameras=list(VIEWS),boulders=rocks,custom_benches=4,treads=5)
