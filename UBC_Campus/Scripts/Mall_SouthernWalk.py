"""Main Mall south, Stores Road to Thunderbird Boulevard (Garden metres).

TIN classes, UBCV routes, roads_simple, landscape_hard object 2881 and
campus_trees are the primary survey. Photos 10–12, campus observations
F02/F03/F04/F09, UBC Studios (Agronomy) and the Thunderbird street view
guide the estimates. Unmeasured furniture is independent of the terrain.
"""
import math
import random
from functools import lru_cache

import bpy
from mathutils import Vector, Matrix
from Campus_Access import Grade, group, camera
from Maquette import Form
from Mall_Science import SCANS as NORTH
import Garden_Materials as gm

SCANS = dict(NORTH)
TONES = ((.98,1.03,1.105),(.89,.946,1.015),(.783,.831,.89),
         (.62,.663,.737),(.50,.537,.598))
for i,tint in enumerate(TONES):
    SCANS['Southern | Aggregate '+str(i)] = ('Architecture/gravel_concrete_02_base.jpg',list(tint))

# Both local paths jog slightly east with distance. Coordinates below are
# knots fitted to class 5/17 changes in the v015 TIN, not centreline offsets.
KNOTS = [
    (554.6,-91.206,-85.683,-71.845,-65.813),
    (621.,-91.115,-85.493,-71.66,-65.664),
    (699.,-91.091,-85.248,-71.467,-65.488),
    (807.,-91.046,-84.986,-71.32,-65.246),
    (824.,-91.01,-85.162,-71.34,-65.215),
    (892.,-90.843,-85.075,-71.213,-65.062)]
# Two routes ending on Thunderbird. Stations from GIS,
# adjusted within the path at Agronomy to clear surveyed posts 208–212.
WALKS = {
    'east':[(-69.25,-554.),(-69.25,-805.),(-67.25,-811.5),(-67.25,-893.),
            (-67.25,-903.),(-58.7,-911.),(-55.8,-918.5),(-55.8,-952.),
            (-57.5,-958.),(-62.,-962.2),(-68.,-964.9),(-68.,-975.),(-68.,-983.8)],
    'west':[(-88.60,-554.),(-88.60,-903.5),(-97.,-910.9),(-100.,-918.),
            (-100.,-956.5),(-98.,-962.2),(-89.2,-964.5),(-68.,-964.9)],
    'west crossing':[(-86.53,-964.55),(-86.53,-975.),(-85.62,-979.4),(-85.62,-983.87)]
}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    M = frame.matrix_world.copy()
    inv = M.inverted()
    tin = Grade(scene)
    rand = random.Random(160731)
    col = group(scene,'73 | Main Mall · Southern walk','SouthernWalk')
    col['reference'] = 'UBC Main Mall 10–12 / Agronomy Rd / Thunderbird Blvd'
    stats = dict(pavers=0,crossing_panels=0,edge_m=0.,tufts=0,leaves=0,seats=0,
                 lamp_sites=[],globe_sites=[],signs=0,catch_basins=0,access_refs=[])
    @lru_cache(maxsize=275000)
    def hit(x,y):
        return tin.hit(*(M@Vector((x,y,0))).xy)

    def floor(x,y,h=0.):
        return Vector((x,y,hit(x,y)[0]+h))

    def existing(k,w=1.):
        gm.materials[k] = bpy.data.materials[k]
        gm.meters[k] = w
        return k

    def sw(name,c,r=.68,m=.0):
        k='Southern | '+name
        gm.basic(k,c,r,m,k)
        return k

    def mesh(name,f,bevel=0.,pivot=(-78.,-760.,94.)):
        ob=gm.asset(col,'Southern | '+name,f,bevel,pivot)
        ob.parent=frame
        if bevel:ob.modifiers[0].segments=1
        return ob

    def box(name,x,y,z,w,l,h):
        o=bpy.data.objects.new('Southern | '+name,None)
        col.objects.link(o)
        o.parent=frame
        o.location=(x,y,z)
        o['collider']='box'
        o['size_m']=[w,l,h]
        o.empty_display_size=.05
        return o

    def rod(f,a,b,r,k,n=10):
        f.stem(a,b,r,r,k,n)

    # Reuse the already packed material library. No image imports. Southern
    # concrete is deliberately darker than new concrete on the X crossings.
    tile=[]
    for i,tint in enumerate(TONES):
        k='Southern | Aggregate '+str(i)
        m=bpy.data.materials['Garden | Grit'].copy()
        m.name=k
        nt=m.node_tree
        inp=nt.nodes.get('Principled BSDF').inputs['Base Color']
        n=nt.nodes.new('ShaderNodeMixRGB')
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.
        n.inputs[2].default_value=(*[t*1.08 for t in tint],1.)
        nt.links.new(inp.links[0].from_socket,n.inputs[1])
        nt.links.new(n.outputs[0],inp)
        tile.append(existing(k,1.91+i*.033))
    cast=existing('Science | Pale aggregate',1.74)
    patch=existing('Science | Patched concrete',1.61)
    cedar=existing('Science | Aged seat',1.54)
    postwood=existing('Garden | Cedar',2.27)
    stone=existing('Garden | Coping',1.36)
    metal=existing('Science | Galvanized tube')
    iron=existing('Science | Iron')
    zinc=existing('Garden | Aluminium')
    seam=existing('Garden | Joint')
    grey=existing('Science | Silvered slat')
    steel=existing('Street | Graphite')
    navy=sw('Porcelain blue',(.011,.025,.097),.449,.19)
    ocean=sw('Glacial blue',(.024,.191,.253),.48)
    azure=sw('Telephone blue',(.018,.175,.404),.46,.23)
    yellow=sw('Reflective yellow',(.91,.57,.039),.48)
    red=sw('Rust red',(.514,.029,.013),.535,.23)
    brick=sw('Fire clay',(.269,.087,.046),.82)
    white=sw('Ivory enamel',(.784,.818,.772),.437,.12)
    glass=sw('Lamp glass',(.673,.689,.632),.251,.07)
    opal=sw('Opal globe',(.697,.638,.474),.34)
    dirt=[existing('Science | '+s) for s in ('Dry shoulder','Packed earth')]
    blades=[existing('Science | Bent grass '+str(i)) for i in range(5)]
    ochre=[existing('Science | Fallen oak '+str(i)) for i in range(4)]
    trunks=[]
    for o in list(scene.objects):
        if 'tree_id' in o:
            p=inv@o.matrix_world.translation
            if -106<p.x<-49 and -977<p.y<-550:trunks.append(p.xy.copy())
        if o.get('access_ref') in (161,162,163,164,165,166,168,169,170,171,198,199,208,209,210,211,212):
            # Original remote collection is not in Street. A second membership
            # exposes the same bollard (no second mesh or duplicate in Blender).
            col.objects.link(o)
            stats['access_refs'].append(int(o['access_ref']))
    assert len(stats['access_refs'])==17

    # Individual sand-set pavers, 3.5 mm arris. Bottom lips are at the
    # ground. Inset top corners follow all four independent TIN heights.
    def unit(f,xy,k,offset=.012):
        c=sum((Vector(p) for p in xy),Vector((0.,0.)))*.25
        pts=[floor(*p,offset) for p in xy]
        if max(p.z for p in pts)-min(p.z for p in pts)>.146:return False
        if abs(sum(p.z for p in pts)*.25-offset-hit(*c)[0])>.009:return False
        low=[]
        for i,p in enumerate(pts):
            a=(p-pts[i-1]).normalized()
            b=(p-pts[(i+1)%4]).normalized()
            low.append(p+(a+b)*.0035-Vector((0,0,.005)))
        f.add(pts+low,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
        return True

    @lru_cache(maxsize=32000)
    def bounds(y):
        idx=next((j for j in range(len(KNOTS)-1) if -y<=KNOTS[j+1][0]),len(KNOTS)-2)
        a,b=KNOTS[idx:idx+2]
        t=min(1,max(0,(-y-a[0])/(b[0]-a[0])))
        return [u+(v-u)*t for u,v in zip(a[1:],b[1:])]

    def band(f,x0,x1,y0,y1,shift=0.,cut=False):
        x=x0
        while x<x1-.1:
            w=min(x1-x,rand.choice((.271,.394,.541,.541,.685,.813,.813)))
            if x1-x-w<.211:w=x1-x
            pts=[(x+.006,y0+.006),(x+w-.006,y0+.006),
                 (x+w-.006+shift,y1-.006),(x+.006+shift,y1-.006)]
            x+=w
            if cut and any(hit(*p)[1]!=17 for p in pts):continue
            mat=tile[rand.choice((0,0,0,1,1,1,1,1,2,2,2,3,3,4))]
            if unit(f,pts,mat,rand.uniform(.010,.012)):
                stats['pavers']+=1

    # Retain the survey layer through every crossing. Cover only class 17.
    # At Kaiser the entrance apron already extends to -65.34. Leave it alone.
    for title,lo,hi in [('Stores',-620.,-554.612),('Cairn',-675.,-620.),
            ('MacLeod',-733.2,-675.),('ICCS',-810.32,-739.37),
            ('Agronomy north',-815.34,-810.32),('Agronomy south',-827.,-822.53),
            ('Forestry',-890.,-827.),('Pole square',-904.75,-890.)]:
        f=Form()
        n=round((hi-lo)/.291)
        h=(hi-lo)/n
        for i in range(n):
            y=lo+i*h
            if title in ('Pole square','Agronomy north','Agronomy south'):
                band(f,-90.86,-65.089,y,y+h,cut=True)
            else:
                for side in (0,2):
                    L,R=bounds(y)[side:side+2]
                    if side==2 and -633.<y<-627.4:R=min(R,-65.36)
                    band(f,L+.047,R-.047,y,y+h,bounds(y+h)[side]-L,True)
        mesh(title+' pavers',f,0.,(-78.,(lo+hi)*.5,94.))

    # Crossings follow the measured path axes, including the asymmetric
    # pair of diagonals in front of MacMillan. Stop at the paver edge.
    panels=Form()
    def cross(a,b,w,rows,span=False):
        start=Vector(a)
        v=Vector(b)-start
        u=v.normalized()
        r=Vector((-u.y,u.x))
        n=round(v.length/1.09)
        for i in range(n):
            c=start+v*((i+.5)/n)
            for j in range(rows):
                p=c+r*w*((j+.5)/rows-.5)
                d=u*(v.length/n*.5-.0055)
                e=r*(w/rows*.5-.0055)
                pts=[p-d-e,p+d-e,p+d+e,p-d+e]
                if any(hit(*q)[1]!=17 for q in pts):continue
                if not span and any(not bounds(q.y)[1]+.009<q.x<bounds(q.y)[2]-.009 for q in pts):continue
                if unit(panels,pts,cast if rand.random()>.157 else patch):
                    stats['crossing_panels']+=1
    for a,b,w,n in [
        ((-85.65,-583.4),(-71.5,-570.9),3.51,4),
        ((-86.,-621.2),(-71.,-627.8),2.23,2),
        ((-82.27,-693.25),(-71.1,-677.),1.78,2),
        ((-81.89,-694.14),(-71.35,-708.55),1.76,2),
        ((-85.33,-689.13),(-83.33,-690.47),1.44,1),
        ((-85.33,-697.9),(-83.17,-695.89),1.54,1),
        ((-85.23,-777.65),(-70.93,-790.73),2.21,2),
        ((-83.57,-859.65),(-71.,-850.34),2.16,2),
        ((-83.25,-860.35),(-70.92,-875.4),1.94,2)]:
        cross(a,b,w,n)
    cross((-91.,-736.32),(-65.31,-736.32),5.91,6,True)
    mesh('Concrete crossings',panels)
    # Trace the actual border instead of leaving a strip at a constant width.
    # Never run the lip across a path intersection or a driveway.
    def edge(x,y,sign):
        a,b=x-.58*sign,x+.58*sign
        if hit(a,y)[1]!=5 or hit(b,y)[1]!=17:return None
        for i in range(9):
            m=.5*(a+b)
            if hit(m,y)[1]==5:a=m
            else:b=m
        return (a+b)*.5

    def leaf(f,x,y):
        c=floor(x,y,.016)
        a=rand.uniform(0,math.tau)
        d=Vector((math.cos(a),math.sin(a),0))*rand.uniform(.024,.072)
        r=Vector((-d.y,d.x,0))
        pts=[c+d*j+r*k for j,k in ((-.87,0),(-.34,-.41),(-.12,-.27),(.29,-.48),
               (.42,-.23),(1.,0),(.29,.47),(-.12,.29),(-.36,.43))]
        pts.append(c+Vector((0,0,.011)))
        f.add(pts,[(i,(i+1)%9,9) for i in range(9)],rand.choice(ochre))
        stats['leaves']+=1

    def edge_run(j,sgn,y0,y1,nominal=None):
        offsets=round((y1-y0)/.119)
        last=None
        for k in range(offsets+1):
            y=y0+(y1-y0)*(k/offsets)
            x=edge(nominal if nominal is not None else bounds(y)[j],y,sgn)
            if x is None or hit(x-sgn*.215,y)[1]!=5:
                last=None
                continue
            gap=max(.014,.061+.026*math.sin(y*2.57)+.017*math.sin(y*8.77)+rand.uniform(-.016,.025))
            a=[floor(x+.006*sgn,y,.006),floor(x-sgn*gap,y,.009)]
            if last and abs(x-last[0].x)<.062:
                faces=[(0,2,3,1)] if sgn>0 else [(1,3,2,0)]
                lip.add(last+a,faces,dirt[int(rand.random()>.21)])
                stats['edge_m']+=(y1-y0)/offsets
            last=a
            if rand.random()<(.225 if j in (0,3) else .074):
                leaf(scatter,x+sgn*rand.uniform(.045,.92),y)
            for i in range(rand.choice((0,1,1,1,2,2))):
                c=floor(x-sgn*(gap+rand.uniform(-.018,.136)),y+rand.uniform(-.038,.044),.003)
                for n in range(4):
                    a=rand.uniform(0,math.tau)
                    d=Vector((math.cos(a),math.sin(a),rand.uniform(.62,1.92)))*rand.uniform(.011,.032)
                    r=Vector((-d.y,d.x,0))*.145
                    b=c+d.xy.to_3d()*.475
                    tips.add([b-r,b+r,b+d*.62+r*.54,b+d*.62-r*.54,b+d-Vector((0,0,.009))],
                        [(0,1,2,3),(3,2,4)],rand.choice(blades))
                stats['tufts']+=1

    for sector,y0,y1 in [('Kaiser',-670.,-554.61),('MacMillan',-800.,-670.),
                         ('Forest',-890.,-800.),('Common',-953.,-918.7)]:
        lip,tips,scatter=Form(),Form(),Form()
        if sector=='Common':
            edge_run(1,-1,y0,y1,-98.32)
            edge_run(2,1,y0,y1,-57.36)
        else:
            for j,sgn in enumerate([1,-1,1,-1]):
                edge_run(j,sgn,y0,y1)
        for f,title in [(lip,'soil seam'),(tips,'ruffled grass'),(scatter,'Windblown oak')]:
            mesh(sector+' '+title,f,0.,(-78.,(y0+y1)*.5,94.))
    stats['edge_m']=round(stats['edge_m'],2)

    seats,fix,furniture,drain,lamps,lenses,flags=[Form() for _ in range(7)]
    def clear(x,y,rad):
        return all((Vector((x,y))-p).length>rad for p in trunks)

    # Group benches in short connected rows under the mature trees. Front
    # and rear timber and galvanised steel use separate grain and wear.
    def seat(x,y,s):
        z=hit(x,y)[0]
        if not clear(x,y,1.56):return
        if any(hit(x,y+a)[1]!=5 for a in (-.96,0.,.96)):return
        for j in range(7):
            seats.box((x+s*(j-3)*.073,y,z+.426),(.065,2.014,.052),cedar if j%4 else grey)
        for j in range(5):
            seats.box((x-s*(.263+.015*j),y,z+.53+j*.079),(.049,2.014,.068),
                      grey if j%3==0 else cedar,Matrix.Rotation(-s*.195,3,'Y'))
        for side in (-1,1):
            t=y+side*.822
            for q in (-.20,.205):
                p=floor(x+s*q,t)
                fix.stem(p-Vector((0,0,.045)),p+Vector((0,0,.015)),.099,.089,iron,12)
                for w in (-.055,.055):
                    c=p+Vector((0,w,.014))
                    rod(fix,c,c+Vector((0,0,.015)),.011,zinc,6)
            for shape in [[(-.20,-.1),(-.20,.34),(-.309,.862)],[(.205,-.105),(.205,.575),
                       (.192,.639),(.149,.662),(-.262,.662)],[(-.235,.381),(.201,.381)]]:
                for (a,b),(c,d) in zip(shape,shape[1:]):
                    rod(fix,(x+s*a,t,z+b),(x+s*c,t,z+d),.026,metal)
            for j in range(5):
                a=Vector((x-s*(.24+.015*j),t,z+.53+j*.079))
                rod(fix,a,a+Vector((s*.011,0,0)),.009,zinc,8)
        box('Bench',x-s*.044,y,z+.415,.624,2.016,.953)
        stats['seats']+=1

    for y0,count in [(-563.,3),(-594.8,4),(-638.,3),(-654.6,6),(-681.6,2),
                     (-722.1,3),(-745.,3),(-788.,6),(-831.5,2),(-872.,3)]:
        for j in range(count):
            y=y0-2.184*j
            seat(bounds(y)[0]-.51,y,1)
    for y0,count in [(-674.,2),(-747.,4),(-770.,4),(-862.,2)]:
        for j in range(count):
            y=y0-2.184*j
            seat(bounds(y)[3]+.48,y,-1)

    # Catch basins and flush utility lids sit within the paved margin.
    for y in (-586.7,-631.78,-680.,-712.8,-732.,-740.47,-776.25,-809.,-829.7,-889.3):
        for x in (bounds(y)[1]-.34,bounds(y)[2]+.34):
            if hit(x,y)[1]!=17:continue
            z=hit(x,y)[0]
            drain.box((x,y,z+.007),(.364,.635,.024),steel)
            for s in (-1,1):
                drain.box((x+s*.185,y,z+.019),(.017,.67,.022),iron)
                drain.box((x,y+s*.321,z+.019),(.355,.026,.022),iron)
            for i in range(15):
                drain.box((x,y+(i-7)*.041,z+.021),(.349,.018,.016),iron if i%6 else seam)
            drain.box((x,y,z+.019),(.022,.624,.019),iron)
            stats['catch_basins']+=1
    for x,y in [(-81.1,-804.8),(-78.83,-813.06),(-67.8,-669.12),(-87.31,-581.04),
                (-76.7,-826.55),(-68.4,-914.9),(-87.4,-964.48)]:
        if hit(x,y)[1] not in (5,17):continue
        z=hit(x,y)[0]
        for a,b,r,k in [(-.038,.022,.191,steel),(.022,.025,.171,iron)]:
            rod(drain,(x,y,z+a),(x,y,z+b),r,k,28)
        for a in (-.079,.079):drain.box((x+a,y,z+.026),(.02,.072,.004),steel)

    # Main Mall planning photos 10–12: curved spandrel, shallow bell lamp,
    # two suspended clamps and a hanging fabric banner under the bracket.
    def post(x,y,s,i,globe=False):
        z=hit(x,y)[0]
        assert clear(x,y,.95),(x,y)
        for h,H,r,R,k in [(-.127,.046,.206,.196,stone),(.046,.122,.161,.126,iron),
                (.122,.582,.126,.122,steel),(.582,.67,.122,.094,iron),
                (.67,4.082 if globe else 5.43,.094,.059,steel)]:
            lamps.stem((x,y,z+h),(x,y,z+H),r,R,k,16)
        for h in (.112,.605,2.36 if globe else 2.795,3.77 if globe else 4.24):
            rod(lamps,(x,y,z+h),(x,y,z+h+.024),.128 if h<1 else .092,metal,12)
        if globe:
            for u in range(12):
                a,b=math.pi*u/12,math.pi*(u+1)/12
                lamps.stem((x,y,z+4.31-.267*math.cos(a)),(x,y,z+4.31-.267*math.cos(b)),
                           max(.012,.304*math.sin(a)),max(.012,.304*math.sin(b)),opal,20)
            rod(lamps,(x,y,z+4.296),(x,y,z+4.316),.309,iron,24)
            box('Globe post',x,y,z+1.72,.208,.208,3.64)
            stats['globe_sites'].append([x,y,round(z+4.31,4)])
        else:
            arc=[(0.,5.119),(.21,5.208),(.408,5.251),(.61,5.271),(1.1,5.248)]
            for (d,h),(e,H) in zip(arc,arc[1:]):
                rod(lamps,(x+s*d,y,z+h),(x+s*e,y,z+H),.036,steel)
            u=x+s*1.1
            for h,H,r,R in [(5.044,5.079,.277,.279),(5.079,5.158,.279,.19),
                             (5.158,5.187,.19,.08),(5.187,5.254,.082,.061)]:
                lamps.stem((u,y,z+h),(u,y,z+H),r,R,steel,20)
            # Exactly one downward quad per head for the Godot light pass.
            lenses.add([(u+a,y+b,z+5.04) for a,b in [(-.195,-.16),(-.195,.16),
                       (.195,.16),(.195,-.16)]],[(0,1,2,3)],glass)
            box('Light base',x,y,z+1.72,.212,.212,3.64)
            stats['lamp_sites'].append([round(u,4),y,round(z+5.04,4)])
        if i%3!=2 or globe:
            h=2.389 if globe else 2.825
            for j in (0,1):
                rod(lamps,(x,y,z+h+j*1.434),(x+.939*s,y,z+h+j*1.434),.017,steel)
            for j in range(8):
                a,b=j/8.,(j+1)/8.
                pts=[(x+s*(.135+.75*k),y+.037*math.sin(k*5.8+i)*math.sin(t*math.pi),
                      z+h+.03+t*1.373) for k,t in ((a,0.),(b,0.),(b,1.),(a,1.))]
                pts[1]=(pts[1][0],y+.018*math.sin(b*5.8+i),pts[1][2])
                pts[0]=(pts[0][0],y+.018*math.sin(a*5.8+i),pts[0][2])
                flags.add(pts,[(0,1,2,3)],navy if i%3==0 else ocean)
            # A restrained campus wordmark with silver bars, facing both ways.
            for q in (-1,1):
                for j in range(4):
                    flags.box((x+s*.51,y+q*.021,z+h+.321+j*.055),(.328+j*.061,.005,.02),white)
                label('UBC',x+s*.51,y+q*.022,z+h+.761,.49,-q)

    # Font outlines are generated once per string and baked into one mesh.
    words=Form()
    glyphs={}
    def label(body,x,y,z,width,direction=1):
        if body not in glyphs:
            t=bpy.data.curves.new('Southern temporary','FONT')
            t.body=body
            t.align_x=t.align_y='CENTER'
            t.space_character=1.045
            t.resolution_u=3
            obj=bpy.data.objects.new('Southern temporary',t)
            col.objects.link(obj)
            try:
                me=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                verts=[v.co.copy() for v in me.vertices]
                faces=[tuple(f.vertices) for f in me.loop_triangles if f.area>1.e-10]
                glyphs[body]=(verts,faces,max(v.x for v in verts)-min(v.x for v in verts))
                bpy.data.meshes.remove(me)
            finally:
                bpy.data.objects.remove(obj,do_unlink=True)
                bpy.data.curves.remove(t)
        verts,faces,length=glyphs[body]
        scale=width/length
        words.add([(x+direction*v.x*scale,y,z+v.y*scale) for v in verts],faces,white)

    for i,y in enumerate((-573.,-616.,-646.,-672.,-702.3,-731.,-763.,-789.,-832.5,-869.,-886.3)):
        post(bounds(y)[0]+.165,y,1,i)
    for i,y in enumerate((-650.,-688.,-715.4,-746.1,-777.2,-799.,-833.3,-854.,-885.5)):
        post(bounds(y)[3]-.203,y,-1,i+1)
    for i,(x,y,s) in enumerate([(-102.,-921.,1),(-102.,-942.5,1),(-95.9,-961.6,1),
                              (-54.,-920.2,-1),(-54.,-943.7,-1),(-60.8,-967.4,-1),(-74.7,-967.6,-1)]):
        post(x,y,s,i,True)
    # The Agronomy group in ubcv_bollards contains one point per group.
    # Seven additional posts visibly protect the strip of grass in the
    # UBC Studios July 2019 panorama. Retain the old survey posts unchanged.
    def sleeve(x,y):
        z=hit(x,y)[0]
        for a,b,r,k in [(-.072,.044,.101,iron),(.044,.756,.073,steel),
                        (.756,.788,.075,white),(.788,.837,.074,iron),(.837,.845,.067,zinc)]:
            rod(furniture,(x,y,z+a),(x,y,z+b),r,k,16)
        furniture.box((x,y-.076,z+.597),(.092,.008,.151),white)
        rod(furniture,(x,y-.081,z+.618),(x,y-.086,z+.618),.034,red,16)
        furniture.box((x,y-.087,z+.618),(.046,.003,.013),white)
        box('Agronomy post',x,y,z+.413,.15,.15,.867)

    for j in range(7):
        sleeve(-84.672+j*2.202,-810.84-.054*j)
    stats['infill_posts']=7

    def hydrant(x,y):
        z=hit(x,y)[0]
        for a,b,r,R,k in [(-.075,.04,.159,.159,iron),(.04,.104,.144,.144,red),
                           (.104,.68,.104,.109,red),(.68,.719,.142,.142,yellow),
                           (.719,.819,.126,.059,yellow),(.819,.873,.039,.039,yellow)]:
            furniture.stem((x,y,z+a),(x,y,z+b),r,R,k,18)
        for a,b in [(-1,0),(1,0),(0,-1)]:
            v=Vector((a,b,0))
            p=Vector((x,y,z+.485))
            for r,l,h,k in [(.062,.072,.208,red),(.074,.195,.214,iron),(.047,.212,.254,red)]:
                rod(furniture,p+v*l,p+v*h,r,k,12)
        box('Hydrant',x,y,z+.404,.455,.355,.912)
    for x,y in [(-80.46,-804.71),(-64.21,-692.24),(-91.47,-966.99)]:
        hydrant(x,y)
    stats['hydrants']=3

    # Emergency call box with rain hood, handset panel and blue indicator.
    x,y=-91.711,-809.481
    z=hit(x,y)[0]
    furniture.box((x,y,z+1.12),(.277,.259,2.304),azure)
    furniture.box((x,y-.136,z+1.313),(.191,.02,.357),steel)
    furniture.box((x,y-.152,z+1.377),(.122,.026,.075),metal)
    rod(furniture,(x,y-.14,z+1.241),(x,y-.17,z+1.241),.032,red,16)
    furniture.box((x,y,z+2.291),(.258,.237,.083),ocean)
    furniture.box((x,y,z+2.346),(.303,.297,.06),steel)
    label('HELP',x,y-.132,z+1.781,.201)
    box('Call station',x,y,z+1.15,.286,.303,2.4)

    # Porcelain direction blades aligned with each street. A freestanding
    # campus directory at Thunderbird includes a small schematic, generated
    # from the two walk axes and cross streets, with no borrowed map imagery.
    def blade(x,y,name):
        z=hit(x,y)[0]
        rod(furniture,(x,y,z-.099),(x,y,z+3.098),.046,metal,14)
        rod(furniture,(x,y,z),(x,y,z+.109),.121,steel,16)
        w=max(1.36,len(name)*.129)
        for j,(k,width) in enumerate(((name,w),('Main Mall',1.26))):
            a=z+2.87-j*.239
            if j==0:
                furniture.box((x,y,a),(width,.055,.202),navy)
                for q in (-1,1):label(k,x,y-.031*q,a,width*.82,q)
            else:
                furniture.box((x,y,a),(.055,width,.202),navy)
                start=len(words.v)
                for q in (-1,1):label(k,x,y-.031*q,a,width*.82,q)
                for index in range(start,len(words.v)):
                    u,v,h=words.v[index]
                    words.v[index]=(x-v+y,y+u-x,h)
        box('Street blade',x,y,z+1.535,.11,.11,3.13)
        stats['signs']+=1
    blade(-91.723,-581.97,'Stores Rd')
    blade(-91.303,-813.51,'Agronomy Rd')
    blade(-65.183,-824.18,'Agronomy Rd')
    blade(-64.113,-969.12,'Thunderbird Blvd')

    x,y=-65.82,-965.59
    z=hit(x,y)[0]
    for a,h,w,b,k in [(.022,.189,.826,.249,metal),(1.139,2.071,.814,.137,navy),
                     (2.217,.115,.835,.143,ocean),(.928,.748,.76,.009,white)]:
        furniture.box((x,y-(.072 if k==white else 0),z+a),(w,b,h),k)
    for q in (-1,1):
        furniture.box((x+q*.407,y,z+1.116),(.028,.166,2.192),metal)
    label('UBC',x-.275,y-.074,z+2.22,.19)
    for j,(text,w) in enumerate([('Main Mall',.52),('Forest Sciences',.382),
                ('Computer Science',.427),('Library Garden',.349),('Rose Garden',.305)]):
        label(text,x-.308+w*.5,y-.072,z+1.997-.131*j,w)
    for j in range(13):
        u=x+(-.285+j*.047)
        h=.579+rand.random()*.094
        furniture.box((u,y-.079,z+.949),(.038,.003,h),stone)
    for j in range(4):
        furniture.box((x,y-.081,z+.715+j*.143),(.719,.004,.019),white)
    for q in (-1,1):
        furniture.box((x+q*.031,y-.084,z+.942),(.019,.005,.651),navy)
    rod(furniture,(x,y-.084,z+.636),(x,y-.09,z+.636),.028,red,14)
    box('Map directory',x,y,z+1.093,.854,.26,2.373)
    stats['signs']+=1

    # Flush road markings, inset brick crossings and tactile studs. Ground
    # collision stays on the original continuous surveyed surface.
    surfacing=Form()
    def rectangle(x,y,w,d,grade=0.):
        return [(x+j,y+k+j*grade) for j,k in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
    for x,y in [(-87.73,-969.763),(-69.005,-970.951)]:
        for i in range(25):
            for j in range(4):
                u=(i-12)*.221
                unit(surfacing,rectangle(x+u,y-u*.079+(j-1.5)*.117,.211,.107,-.079),brick,.016)
        for i in range(16):
            u=(i-7.5)*.345
            unit(surfacing,rectangle(x+u,y-u*.079-.451,.334,.323,-.079),cast,.012)
        for s in (-1,1):
            for j in range(9):
                xx=x+s*2.949
                yy=y-.652-.822*j-s*.227
                pts=[floor(a,b,.009) for a,b in rectangle(xx,yy,.107,.826,-.079)]
                surfacing.add(pts,[(0,1,2,3)],white)
        for i in range(3):
            for j in range(20):
                u=(j-9.5)*.252
                unit(surfacing,rectangle(x+u,y-u*.079-1.308-2.162*i,.242,.726,-.079),tile[3],.012)
    for x in (-87.987,-68.275):
        for y in (-815.76,-822.021):
            for i in range(37):
                for j in range(3):
                    u=x+(i-18)*.11
                    v=y+(j-1)*.101
                    p=floor(u,v,.006)
                    furniture.stem(p,p+Vector((0,0,.009)),.025,.02,yellow,8)
        for i in range(8):
            for j in range(4):
                unit(surfacing,rectangle(x+(j-1.5)*1.08,-816.248-.762*i,1.068,.38),cast,.011)
    # Slab joints at the east and west edges of the open lawn. The tighter
    # return arcs remain on the survey, away from the loaded buildings.
    for x in (-100.,-55.76):
        for i in range(29):
            for j in (-1,0,1):
                pts=rectangle(x+j*.981,-918.96-i*1.194,.97,1.182)
                if all(hit(*p)[1]==17 for p in pts):
                    unit(surfacing,pts,patch if i%5 else cast)
    for j in range(2):
        for i in range(34):
            pts=rectangle(-97.87+1.104*i,-964.31-.98*j,1.093,.967)
            if all(hit(*p)[1]==17 for p in pts):unit(surfacing,pts,patch if i%5 else cast)
    mesh('Thunderbird and Agronomy surfacing',surfacing,0.,(-78.,-899.,93.))
    # Approximate silhouette only, not a copy of James Hart's carving.
    # UBC Planning reports 17m and 1.7m diameter. The independent circular
    # concrete feature 2881 is centred at (-77.85,-882.04) in the GIS.
    proxy,pebbles=Form(),Form()
    x,y=-77.85,-882.04
    z=hit(x,y)[0]
    rod(proxy,(x,y,z-.076),(x,y,z+.46),1.092,stone,44)
    for h,H,r,R,k in [(.46,4.72,.85,.726,postwood),(4.72,4.94,.748,.721,postwood),
                      (4.94,6.73,.719,.675,postwood),(6.73,7.52,.989,.915,postwood),
                      (7.52,9.68,.668,.649,postwood),(9.68,11.92,.672,.619,postwood),
                      (11.92,13.83,.623,.581,postwood),(13.83,15.26,.49,.44,postwood),
                      (15.26,16.73,.372,.316,postwood)]:
        proxy.stem((x,y,z+h),(x,y,z+H),r,R,k,28)
    for s in (-1,1):
        proxy.box((x+.625*s,y,z+14.389),(.158,.221,1.25),postwood,Matrix.Rotation(s*.191,3,'Y'))
        for j in range(6):
            proxy.box((x+s*(.122+.207*j),y,z+16.842+.014*j),
                      (.231,.727-j*.089,.178-j*.011),steel,Matrix.Rotation(-s*.051,3,'Y'))
    marker=mesh('Reconciliation Pole massing',proxy,0.,(x,y,z))
    marker['description']='Envelope study only. No interpreted carvings.'
    marker['source']='https://planning.ubc.ca/news/monument-reconciliation'
    box('Cedar massing',x,y,z+8.47,1.744,1.744,17.)
    stats['pole_xy']=[x,y]
    for j in range(838):
        a=rand.uniform(0,math.tau)
        r=rand.uniform(1.115,2.701)
        c=floor(x+math.sin(a)*r,y+math.cos(a)*r,.021)
        pebbles.crown(c,(rand.uniform(.053,.136),rand.uniform(.039,.126),rand.uniform(.041,.104)),
                      rand.choice([patch,cast,stone]),rand,1)
    mesh('Pale river gravel',pebbles,0.,(x,y,z))
    # Twin rows of low seat kerbs on the sloping lawn. Short, independently
    # graded segments with a bevelled leading edge and the full step riser.
    ledges=Form()
    for i in range(2):
        for j in range(16):
            x=-66.72+i*.828
            y=-931.6-j*1.285
            xy=rectangle(x,y,.588,1.271)
            low=[floor(*p,-.055) for p in xy]
            high=[floor(*p,.123) for p in xy]
            ledges.add(low+high,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],stone)
    ledge=mesh('Lawn seating returns',ledges,0.,(-66.,-942.,93.))
    ledge['collider']='mesh'

    for name,f,b in [('Silvered seats',seats,.004),('Rails and fixings',fix,0),
                     ('Campus hardware',furniture,0),('Drainage',drain,.0014),
                     ('Posts and luminaires',lamps,0),('Diffusers',lenses,0),
                     ('Cloth flags',flags,0),('Wayfinding text',words,0)]:
        mesh(name,f,b)

    # Pano centres reprojected through EPSG:32610. Adopt a common 1.64 m eye
    # height. Headings use the same ~28.19 degree local correction as F04.
    # At widescreen aspect the plaza view needs a steeper pitch than the
    # pano's 9 degrees to retain the top of the cedar and its plinth.
    for name,x,y,bearing,pitch in [
            ('SouthernNorth',-78.4948,-815.48072,332.,0.),
            ('SouthernSouth',-78.607143,-897.89705,332.,19.5),
            ('ThunderbirdWalk',-69.98796,-975.26794,321.,1.)]:
        assert name not in scene.objects
        a=math.radians(bearing+28.19)
        p=floor(x,y,1.64)
        d=Vector((math.sin(a),math.cos(a),math.tan(math.radians(pitch))))
        camera(col,name,p,p+d*53.,18/math.tan(math.radians(42.))).parent=frame
    bpy.context.view_layer.update()
    stats['colliders']=sum('collider' in o for o in col.objects)
    stats['meshes']=sum(o.type=='MESH' for o in col.objects)
    return stats
