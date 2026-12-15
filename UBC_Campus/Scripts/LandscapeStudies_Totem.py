"""Totem Park landscape at the northern lawn and the West Mall infill.

UBCV landscape_hard 446 and 472, landscape_soft 1099, 1137, 1154, 1162,
1169, 3673 and 10551. PWL landscape drawings inform planting, joints and
the custom slat seats. Pending user testing.
"""
from functools import lru_cache
from math import cos, pi, sin, tau
from random import Random
import bpy
import numpy as np
from mathutils import Matrix,Vector
from Campus_Access import Grade,camera,group
import Garden_Materials as gm
from LandscapeStudies_Engineering import Understory
from LandscapeStudies_Nest import radial,stalk,leaf
from LandscapeStudies_Bosque import frond,FERN,GROUND
from Mall_North import _mesh
from Maquette import Form
from UniversityStudies_Nest import SCANS


MODULE = "TotemBeds"
VIEWS = ("OakSquare","BeechWalk","CedarGrove")
UP = Vector((0,0,1))
SEAT = "Totem Grove | Powder coat"
CEDAR = "Garden | Cedar"
FIR = "Nest | Fir"
ZINC = "Garden | Pewter"
STEEL = "Garden | Aluminium"
CAST = "Nest | Precast"
WET = "Nest | Weathered"
PALE = "Nest | Satin concrete"
FIELD = "Nest | Paving"


def paving(form,hit,rng,report):
    """Interpolate the two surveyed sides of each walk and drape each panel.

    Keep the existing TIN as continuous pedestrian contact. A folded perimeter
    lip closes the small gap at the expansion joints and bed edges.
    """
    def rows(y0,y1,x0,x1,x2=None,x3=None,span=1.22,kind="walk"):
        if x2 is None:x2=x0
        if x3 is None:x3=x1
        n=max(1,round((x1+x3-x0-x2)*.5/span))
        m=max(1,round((y1-y0)/span))
        def location(s,t):
            lo=x0+(x2-x0)*t
            hi=x1+(x3-x1)*t
            return lo+(hi-lo)*s,y0+(y1-y0)*t
        for j in range(m):
            for i in range(n):
                k=rng.choice((CAST,FIELD,FIELD,FIELD,PALE) if kind=="walk"
                             else (CAST,CAST,CAST,FIELD,PALE))
                rise=rng.uniform(.014,.018)
                points=[]
                for v in range(4):
                    for u in range(4):
                        gx=(.004 if i%5 else .006)/((x1+x3-x0-x2)*.5/n)
                        gy=(.004 if j%4 else .006)/((y1-y0)/m)
                        x,y=location((i+gx+u*(1.-2.*gx)/3.)/n,(j+gy+v*(1.-2.*gy)/3.)/m)
                        points.append((x,y,hit(x,y)[0]+rise))
                faces=[]
                for v in range(3):
                    for u in range(3):
                        base=v*4+u
                        faces.extend(((base,base+1,base+5),(base,base+5,base+4)))
                form.add(points,faces,k)
                border=(0,1,2,3,7,11,15,14,13,12,8,4)
                edge=[points[j] for j in border]
                form.add(edge+[(x,y,z-.069) for x,y,z in edge],
                         [(u,u+12,12+(u+1)%12,(u+1)%12) for u in range(12)],WET)
                report["panels"]+=1
    # 446. Leave the rectangular tree well around 9982 intact.
    rows(-897.98,-895.431,-438.54,-419.745,span=1.29)
    rows(-900.454,-895.423,-419.736,-415.71,span=1.23)
    rows(-900.454,-889.925,-415.69,-399.474,span=1.16,kind="square")
    rows(-889.921,-887.132,-415.69,-411.78,span=1.27,kind="square")
    rows(-889.921,-887.132,-408.97,-399.474,span=1.27,kind="square")
    rows(-887.128,-883.20,-415.69,-399.474,span=1.21,kind="square")
    rows(-890.797,-883.20,-399.397,-371.115,span=1.27)
    rows(-892.137,-883.851,-371.096,-367.13,span=1.29)
    # 472. The two boundaries of the diagonal walk have different bearings.
    # Work from control points on the actual triangular beech bed.
    def diagonal(y):
        return -355.058+(y+904.554)*(12.266/16.973)+.039
    cross=[(-904.51,-348.471),(-902.53,-348.12),(-897.076,-344.966),
           (-895.12,-344.157),(-890.65,-340.96),(-887.635,-338.747)]
    for (a,lo),(b,hi) in zip(cross,cross[1:]):
        rows(a,b,diagonal(a),lo,diagonal(b),hi,1.04)
    rows(-896.93,-895.291,-344.111,-335.919,span=.847)
    rows(-897.68,-895.291,-335.855,-335.141,span=.8)
    rows(-898.421,-895.299,-335.079,-334.33,span=.8)
    rows(-899.197,-895.299,-334.265,-333.545,span=.8)
    rows(-900.713,-895.299,-333.484,-331.91,span=.8)
    rows(-900.712,-899.491,-331.873,-324.743,span=1.16)
    rows(-899.38,-887.28,-324.535,-322.25,span=1.17)
    rows(-900.682,-899.387,-324.535,-322.25,span=1.17)
    rows(-900.682,-896.935,-322.209,-307.263,span=1.21)


def furniture(wood,steel,hit,proxy):
    """Timber seat, galvanised rods, wraparound steel bands and end tables."""
    def seat(x,y,length,angle,table=0):
        rot=Matrix.Rotation(angle,3,'Z')
        base=Vector((x,y,hit(x,y)[0]+.016))
        def p(u,v,w):return base+rot@Vector((u,v,w))
        def box(f,u,v,z,a,b,h,tag):
            f.box(p(u,v,z),(a,b,h),tag,rot)
        for j in range(8):
            box(wood,0,(j-3.5)*.054,.392,length,.044,.087,CEDAR if j%4 else FIR)
        proxy("Cedar bench",p(0,0,.204),(length,.441,.486),rot)
        for i in range(4):
            u=(length-.248)*(i/3-.5)
            w=.152 if i in (0,3) else .078
            for v in (-.219,.219):
                q=p(u,v,0.)
                lo=hit(q.x,q.y)[0]-base.z-.019
                box(steel,u,v,(lo+.446)*.5,w,.013,.446-lo,SEAT)
                box(steel,u,v*.70,lo+.011,w,.139,.023,ZINC)
            box(steel,u,0,.441,w,.448,.011,SEAT)
            box(steel,u,0,.338,w,.429,.017,SEAT)
            steel.stem(p(u,-.229,.389),p(u,.229,.389),.009,.009,STEEL,8)
            for side in (-1,1):
                steel.stem(p(u,side*.227,.389),p(u,side*.235,.389),.014,.014,ZINC,6)
        if table:
            u=table*(length*.5+.234)
            box(steel,u,0,.456,.44,.44,.014,SEAT)
            for v in (-.208,.208):
                box(steel,u,v,.209,.44,.017,.49,SEAT)
                box(steel,u,.74*v,.022,.44,.122,.018,ZINC)
            proxy("End table",p(u,0,.21),(.44,.44,.506),rot)
    # Along the shaded edge of the existing pedestrian plaza, clear of
    # routes 1987, 2167 and 1314. Exact seating stations are estimated.
    for x,y,length,angle,table in (
            (-412.04,-883.72,4.496,.0091,1),(-405.07,-883.67,4.496,.0091,0),
            (-395.93,-883.608,3.11,.0091,-1),(-389.57,-883.53,3.11,.0091,1),
            (-381.36,-883.455,4.47,.0091,0),(-403.53,-899.846,3.11,pi,1)):
        seat(x,y,length,angle,table)


def iris(g,p):
    """Iris-like flowers with three standards, recurved falls and a warm signal."""
    r=g.rng
    h=r.uniform(.31,.51)
    first=r.uniform(0,tau)
    tip=p+UP*h+radial(first)*r.uniform(.013,.061)
    stalk(g,p,tip,.005,(.125,.196,.031))
    blue=r.choice(((.101,.076,.296),(.231,.178,.501),(.222,.146,.296)))
    for j in range(3):
        d=radial(first+j*tau/3)
        inward=radial(first+(j+.5)*tau/3)
        side=UP.cross(d)*.019
        bend=tip+d*.033+UP*.005
        g.part([tip,bend-side,bend+UP*.002,bend+side,tip+d*.054-UP*.019],
               [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],blue,[.68,1.16,.91,1.12,.78])
        g.part([tip+UP*.002,bend-side*.21+UP*.003,bend+side*.21+UP*.003],
               [(0,1,2)],(.75,.461,.079),[.59,.88,1.03])
        leaf(g,tip,inward,.041,.022,.023,blue)
    for j in range(5):
        d=radial(first+j*2.38)
        w=UP.cross(d)*r.uniform(.006,.013)
        m=p+UP*h*r.uniform(.33,.58)+d*.036
        g.part([p-w,p+w,m-w,m+w,p+d*.154+UP*(h*r.uniform(.53,.89))],
               [(0,2,1),(1,2,3),(2,4,3)],r.choice(GROUND),[.26,.35,.86,1.04,1.12])


def groundcover(col,frame,hit,anchors,report):
    # Restrict the phase to the surveyed edge beds at the new entrances.
    # The terrain classification supplies concave boundaries within each crop.
    strips=(
        (1099,-411.748,-889.903,-409.011,-887.16,"sedge"),
        (1137,-415.61,-883.135,-376.96,-879.41,"fern"),
        (1137,-434.92,-895.327,-415.8,-890.19,"fern"),
        (1162,-355.02,-884.108,-347.09,-877.15,"fern"),
        (3673,-355.031,-904.501,-342.817,-887.623,"sedge"),
        (1154,-344.08,-899.4,-324.613,-887.20,"sedge"),
        (1169,-321.929,-896.81,-307.66,-892.46,"shrub"),
        (10551,-348.39,-907.59,-326.98,-896.97,"fern"),
        (10551,-322.47,-910.87,-313.51,-900.81,"fern"),
    )
    for key,(oid,x0,y0,x1,y1,kind) in enumerate(strips):
        seed=9712+key
        g=Understory(seed)
        r=g.rng
        cells={}
        spacing=.338 if kind=="sedge" else .539
        def inside(x,y):
            if oid==3673 and x> -355.03+(y+904.55)*.7227:
                return False
            if oid==1154 and x< -340.903+(y+890.65)*.723:
                return False
            if oid==10551 and y> -897.014 and x> -345.:
                return False
            return True
        for _ in range(round((x1-x0)*(y1-y0)*5.7)):
            x,y=r.uniform(x0+.115,x1-.115),r.uniform(y0+.115,y1-.115)
            if not inside(x,y):
                continue
            cell=int((x-x0)/spacing),int((y-y0)/spacing)
            if cell in cells:
                continue
            z,m,n=hit(x,y)
            if m!=6 or n<.74:
                continue
            if any((x-u)**2+(y-v)**2<.305**2 for u,v in anchors):
                continue
            tall=kind!="sedge" and (sin(1.54*x+y*.74)+cos(x*.53+y*1.186))>-.25
            margin=.43 if tall else .20
            if any(hit(x+margin*u,y+margin*v)[1]!=6 for u,v in ((1,0),(0,1),(-1,0),(0,-1))):
                continue
            if any((x-u)**2+(y-v)**2<(.68*spacing)**2
                   for a in range(cell[0]-1,cell[0]+2) for b in range(cell[1]-1,cell[1]+2)
                   for u,v in cells.get((a,b),())):
                continue
            cells[cell]=((x,y),)
            foot=Vector((x,y,z-.012))
            if tall and kind=="fern" and r.random()<.43:
                phase=r.random()*tau
                colour=r.choice(FERN)
                for j in range(r.randint(4,6)):
                    frond(g,foot,radial(phase+2.41*j),r.uniform(.318,.578),colour)
            elif tall or (kind!="sedge" and r.random()<.45):
                colour=r.choice(GROUND)
                h=r.uniform(.37,.75) if tall else r.uniform(.14,.29)
                for _ in range(4):
                    g.shoot(foot,h*r.uniform(.79,1.12),.157 if tall else .093,colour)
            else:
                g.sedge(foot,r.uniform(.14,.31),r.uniform(.046,.278))
                if kind=="sedge" and oid!=1099 and r.random()<.077:
                    iris(g,foot)
                    report["flowering_iris"]+=1
        if not g.faces:
            continue
        ob=_mesh(col,frame,"Totem beds",np.asarray(g.points),np.asarray(g.faces,"i"),
                 "Wells | Summer foliage",{"Patina":np.asarray(g.color)})
        label=f"Bed {oid} strip {key+1}"
        ob.name=ob.data.name="Totem Grove | "+label
        ob["ground_source"]="UBCV landscape_soft "+str(oid)
        report["beds"][label]=dict(clumps=len(cells),leaflets=g.leaves,blades=g.blades)


def build(scene):
    frame=scene.objects["EPSG 32610 · Garden frame"]
    matrix=frame.matrix_world.copy()
    inv=matrix.inverted()
    site=Grade(scene)
    col=group(scene,"158 | Totem Park · Northern square and beech walk",MODULE)
    col["source"]="UBCV landscape_hard 446 and 472. DP12013 Totem landscape plan."
    report=dict(cameras=list(VIEWS),panels=0,flowering_iris=0,beds={},fixtures=0)
    @lru_cache(maxsize=73000)
    def hit(x,y):
        return site.hit(*(matrix@Vector((x,y,0))).xy)
    def proxy(label,p,dims,rot):
        ob=bpy.data.objects.new("Totem Grove | "+label,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=p
        ob.rotation_euler=rot.to_euler()
        ob.empty_display_size=.023
        ob["collider"]="box"
        ob["size_m"]=list(dims)
        report["fixtures"]+=1
    for tag in (CEDAR,FIR,ZINC,STEEL,CAST,WET,PALE,FIELD):
        gm.materials[tag]=bpy.data.materials[tag]
        gm.meters[tag]=1.81 if tag in (CEDAR,FIR) else 2.418
    gm.basic(SEAT,(.066,.079,.083),.46,.451,SEAT)
    slab,wood,steel=Form(),Form(),Form()
    paving(slab,hit,Random(12013),report)
    furniture(wood,steel,hit,proxy)
    for label,f in (("Control joints and slabs",slab),("Cedar slats",wood),("Bands and end tables",steel)):
        ob=gm.asset(col,"Totem Grove | "+label,f,.0018 if f is wood else 0.,np.mean(f.v,axis=0))
        ob.parent=frame
    trees=[]
    for ob in scene.objects:
        if "tree_id" not in ob:
            continue
        p=inv@ob.matrix_world.translation
        if -438.<p.x< -305. and -912.<p.y< -876.:
            trees.append((p.x,p.y))
    groundcover(col,frame,hit,trees,report)
    def point(x,y,h):
        return (x,y,hit(x,y)[0]+h)
    for name,start,aim,mm in (
            (VIEWS[0],(-413.61,-893.36),(-410.43,-888.22,.76),21.754),
            (VIEWS[1],(-350.83,-902.71),(-349.52,-894.26,.83),22.22),
            (VIEWS[2],(-324.03,-896.86),(-322.76,-902.43,.97),21.47)):
        camera(col,name,point(*start,1.646),point(*aim),mm).parent=frame
    bpy.context.view_layer.update()
    return report
