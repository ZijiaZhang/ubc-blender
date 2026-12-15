"""University Boulevard and South Street, DP25013 Buildings 1 and 3.

Planned and unoccupied. Exterior only, including two full-depth pedestrian
passages. Each local plan is interpolated across its own GIS quadrilateral.
"""
from math import pi, sin, cos
import random

import bpy
from mathutils import Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span, prism
from WestStudies_LowerPodium import finishes
from WestStudies_LowerTower import SCANS as TOWER, STATUS


VIEWS = ('LowerUniversity','LowerPatio','LowerSouth','LowerPortal')
SCANS = dict(TOWER)
for label,rgb in [('Salmon',(1.502,.857,.695)),('Kiln',(1.24,.595,.443)),
                  ('Sunlit',(1.381,.753,.607)),('Buff',(1.588,1.366,1.152)),
                  ('Sand',(1.392,1.183,1.022)),('Bisque',(1.51,1.285,1.133))]:
    SCANS['Lower bars | '+label] = ('Architecture/concrete_wall_007_base.jpg',list(rgb))
SITES = {
    'LMP1': ('VBL10468',62.5,[(-457.445,-336.136),(-394.692,-336.038),
                             (-394.610,-319.871),(-457.432,-320.052)]),
    'LMP3': ('VBL10467',58.8,[(-487.264,-399.449),(-428.083,-399.289),
                             (-427.990,-383.092),(-487.159,-383.281)])}


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Lower Mall housing','LowerBarsMall')
    col['source'] = 'UBC VBL10468 and VBL10467, DP25013 A101, A200, A201, A206 and A207'
    col['construction_status'] = STATUS
    pier,plinth,roof,pave,timber,bronze,taupe,stone,pearl,frost,dark,al,shadow,sky = (
        finishes('lowerbars'))
    reports = {}
    rng = random.Random(1046810467)

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def tint(label):
        name = 'Lower bars | '+label
        m = bpy.data.materials['Garden | Coping'].copy()
        m.name = name
        gm.materials[name] = m
        gm.meters[name] = 3.466
        node = next(n for n in m.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*SCANS[name][1],1)
        return name

    for code,(uid,length,points) in SITES.items():
        shell, = [o for o in scene.objects if o.name.startswith('BLD_'+code+'_')]
        assert shell['uid']==uid
        one = code=='LMP1'
        colours = [tint(n) for n in (('Salmon','Kiln','Sunlit') if one else ('Buff','Sand','Bisque'))]
        sw,se,ne,nw = [Vector(q) for q in points]
        hull,posts,clay,frames,lights,porch,soffit,entry,walk,rails,plant = [
            Form() for _ in range(11)]
        doors = {}
        metrics = dict(residential_bays=0,residential_windows=0,bike_hoops=0)
        top = 120.8 if one else 114.8
        a,b = (16.999,24.069) if one else (39.442,46.182)

        def xy(x,y):
            return sw.lerp(se,x/length).lerp(nw.lerp(ne,x/length),y/16)

        def pt(x,y,z):
            X,Y = xy(x,y)
            return Vector((X,Y,z))

        def rect(x0,x1,y0,y1):
            return [xy(x0,y0),xy(x1,y0),xy(x1,y1),xy(x0,y1)]

        def edge(x,y,X,Y):
            return span(xy(x,y),xy(X,Y))

        def block(form,x,y,X,Y,z,H,mat):
            prism(form,rect(x,X,y,Y),z,H,mat)

        def casement(w,l,r,z,h,left):
            split = l+.573 if left else r-.573
            w.sheet(lights,.045,l,r,z,h,rng.choice(sky))
            for u in (l+.031,split,r-.031):
                w.box(frames,.081,u,(z+h)/2,.113,.061,h-z,bronze)
            for height in (z+.034,h-.034):
                w.box(frames,.089,(l+r)/2,height,.121,r-l,.068,bronze)
            w.box(frames,.099,l+.277 if left else r-.277,z+.598,.096,.562,.047,bronze)
            metrics['residential_windows'] += 1

        def residential(w,count,k,z,rows,left,reverse):
            # A200 and A206. The two long sides mirror the wider family bay.
            weights = [1.]*count
            if count>5:
                weights[2 if k>=2 else 3] = 1.294
                if k==0:
                    weights[0] = 1.35
                    if one:
                        weights[-1] = 1.35
                if reverse:
                    weights.reverse()
            height = sum(rows)
            band = rng.choice(colours)
            w.box(clay,.151,w.span/2,z+.156,.339,w.span+.231,.308,band)
            w.box(clay,.139,w.span/2,z+height-.097,.351,w.span+.238,.194,band)
            for j,weight in enumerate(weights):
                l = w.span*sum(weights[:j])/sum(weights)
                r = l+w.span*weight/sum(weights)
                x,y = l+.231,r-.231
                width = min(1.594,(y-x)*.572)
                u,v = (x,x+width) if left else (y-width,y)
                m,n = (v,y) if left else (x,u)
                low,high = z+.292,z+height-.188
                mat = rng.choice(colours)
                w.box(clay,.153,l+.012,(low+high)/2,.327,.481,high-low,band)
                if j==count-1:
                    w.box(clay,.155,r-.021,(low+high)/2,.331,.459,high-low,band)
                # Shallow return beside the glazing and offset horizontal joints.
                w.box(clay,.096,(m+n)/2,(low+high)/2,.237,n-m,high-low,mat)
                courses = round((high-low)/.174)
                for t in range(1,courses):
                    zz = low+(high-low)*t/courses
                    w.sheet(clay,.216,m,n,zz-.005,zz+.005,taupe)
                w.box(frames,.165,(u+v)/2,low+.017,.356,v-u,.039,bronze)
                w.box(frames,.15,(u+v)/2,high-.035,.313,v-u,.072,shadow)
                for i,rise in enumerate(rows):
                    lo = z+sum(rows[:i])
                    if i:
                        w.box(frames,.091,(u+v)/2,lo,.135,v-u,.811,taupe)
                    casement(w,u,v,lo+(.407 if i else .304),
                             lo+rise-(.411 if i<len(rows)-1 else .243),left)
                metrics['residential_bays'] += 1

        # Height schedules from sections A300, A301, A302. The east end of
        # Building 3 stays fixed. Only the west end retreats toward the roof.
        bands = ([(0,[3,3,3]),(1.555,[3,3]),(1.555,[3,3]),(4.26,[3,3]),(4.26,[3,4])]
                 if one else [(0,[3])]*3+[(1.555,[3])]*4+[(4.26,[3])]*2+[(4.26,[4])])
        z = 86.8 if one else 83.8
        for j,(setback,rows) in enumerate(bands):
            k = 0 if not setback else (1 if setback<2 else 2)
            left = setback
            right = length-setback if one else length
            ring = rect(left,right,0,16)
            h = z+sum(rows)
            prism(hull,ring,z,h,colours[0])
            for i,(A,B) in enumerate(zip(ring,ring[1:]+ring[:1])):
                w = span(A,B)
                count = 4 if i%2 else (14 if k==2 else (16 if one else 15))
                first = (j%2==0) if one else (j%2==1)
                if i in (0,3):
                    first = not first
                residential(w,count,k,z,rows,first,i==2)
                if h==top or (j<len(bands)-1 and bands[j+1][0]!=setback and
                              (i==3 or (one and i==1))):
                    w.box(plant,.128,w.span/2,h+.104,.326,w.span+.182,.207,colours[0])
                    w.box(plant,.127,w.span/2,h+.232,.372,w.span+.209,.053,al)
            z = h
        right = length-(4.26 if one else 0)
        block(plant,4.26,0,right,16,top,top+.046,roof)
        A,B = 8.5,right-(4.24 if one else 3.)
        block(plant,A,3.17,B,12.862,top+.036,top+4,pearl)
        block(plant,A-.09,3.082,B+.082,12.938,top+3.962,top+4.054,al)
        for y in (3.166,12.878):
            w = edge(A,y,B,y) if y<8 else edge(B,y,A,y)
            for j in range(round(w.span/1.172)):
                w.box(plant,.013,j*1.172,top+2,.029,.029,3.89,stone)
            w.box(plant,.059,w.span*.57,top+1.83,.134,7.973,1.976,shadow)
            for r in range(19):
                w.box(plant,.139,w.span*.57,top+.936+r*.098,.132,8.018,.054,stone)
        block(plant,B-3.732,9.311,B,15.92,top+.035,top+4.033,pearl)

        # Room envelopes respect the recessed perimeter and open ground cuts.
        # Leave all space between a and b free at pedestrian height.
        def shop(w,n,doors_at=None,upper=False):
            doors_at = doors_at or {}
            low,high = (83.791,86.627) if upper else (79.924,83.589)
            for i in range(n):
                x,y = w.span*i/n,w.span*(i+1)/n
                c = (x+y)/2
                w.sheet(lights,.054,x,y,low,high,rng.choice([dark,frost,sky[2],sky[1]]))
                w.box(porch,.093,x,(low+high)/2,.138,.074,high-low,bronze)
                if i not in doors_at:
                    w.box(porch,.104,c,(low+high)/2,.141,.064,high-low,bronze)
                else:
                    label = doors_at[i]
                    q = w.p(.188,c,0)
                    Z = max(79.8,grade(*q.xy)+.024)
                    doors[label] = [round(v,3) for v in (q.x,q.y,Z)]
                    width = 1.861 if y-x>2.31 else 1.62
                    for sign in (-1,1):
                        mid = c+sign*width/4
                        w.sheet(entry,.157,mid-width/4,mid+width/4,Z,Z+2.455,dark)
                        for off in (-1,1):
                            w.box(entry,.187,mid+off*(width/4-.032),Z+1.237,.112,.064,2.475,bronze)
                        for h0,H in ((.096,.182),(1.04,.062),(2.41,.104)):
                            w.box(entry,.19,mid,Z+h0,.113,width*.5,H,bronze)
                        u = c+sign*.114
                        for h0 in (.891,1.364):
                            w.box(entry,.242,u,Z+h0,.167,.035,.035,al)
                        entry.stem(w.p(.323,u,Z+.814),w.p(.323,u,Z+1.443),.018,.018,al,8)
                    w.box(entry,.185,c,Z+2.509,.227,width+.121,.139,bronze)
                    w.box(entry,.224,c,Z+.017,.371,width+.08,.036,al)
            w.box(porch,.079,w.span,(low+high)/2,.125,.071,high-low,bronze)
            for h0 in (low+.023,high-.057):
                w.box(porch,.114,w.span/2,h0,.198,w.span,.123,bronze)
            if not upper:
                w.box(porch,.104,w.span/2,79.645,.216,w.span,.566,plinth)

        if one:
            block(hull,2.991,2.661,a,16,78.27,83.574,shadow)
            block(hull,b,2.661,length,16,78.27,83.574,shadow)
            block(hull,34.222,0,length,2.661,78.27,83.574,shadow)
            block(hull,0,0,length,16,83.574,86.8,shadow)
            shop(edge(2.991,2.661,a,2.661),4,{3:'Residence'})
            shop(edge(a,16,2.991,16),4,{1:'West stair'})
            shop(edge(length,16,b,16),10,{0:'Dining',2:'East stair'})
            shop(edge(b,2.661,34.222,2.661),3)
            shop(edge(2.991,16,2.991,2.661),4)
            shop(edge(length,0,length,16),4)
            shop(edge(a,2.661,a,16),4)
            shop(edge(b,16,b,2.661),4)
            shop(edge(0,0,34.222,0),9,upper=True)
            shop(edge(length,16,0,16),16,upper=True)
            shop(edge(length,0,length,16),4,upper=True)
            shop(edge(0,16,0,0),4,upper=True)
            xs = [0,4.636,8.289,11.933,a,b,27.768,31.464,35.165,38.865,42.56,
                  46.26,49.962,53.651,57.381,length]
        else:
            block(hull,2.909,0,16.91,13.27,78.27,83.605,shadow)
            block(hull,16.91,2.833,a,16,78.27,83.605,shadow)
            block(hull,b,0,length,16,78.27,83.605,shadow)
            block(hull,0,0,length,16,83.605,83.8,pier)
            shop(edge(2.909,0,16.91,0),4,{2:'West stair',3:'Exit'})
            shop(edge(16.91,2.833,a,2.833),6,{1:'West office',4:'East office'})
            shop(edge(b,0,length,0),3,{0:'East stair',2:'Staff'})
            shop(edge(a,16,16.91,16),6)
            shop(edge(16.91,13.27,2.909,13.27),4,{0:'Residence'})
            shop(edge(length,16,b,16),3)
            shop(edge(2.909,13.27,2.909,0),4)
            shop(edge(a,2.833,a,16),4)
            shop(edge(b,16,b,0),5)
            xs = [0,4.637,8.346,12.045,16.91,20.662,24.411,28.166,31.924,35.69,
                  a,b,49.877,53.596,length]
        for x in xs:
            for y in (.221,15.779):
                if one and x>34 and y<1:
                    continue
                posts.box(pt(x,y,81.611),(.349,.417,4.011),pier)
                posts.box(pt(x,y,79.827),(.381,.451,.489),plinth)
                posts.box(pt(x,y,83.492),(.425,.485,.278),pier)
        for y in (6.021,9.024):
            posts.box(pt(.17,y,81.607),(.388,.384,4.074),pier)
        for Y in (0,16):
            w = edge(0,Y,length,Y) if not Y else edge(length,Y,0,Y)
            w.box(porch,.087,w.span/2,83.665,.413,w.span,.359,pier)
        # Timber slats, flush lighting, and paving spanning the whole depth.
        for j in range(70):
            x0 = a+(b-a)*j/70
            block(soffit,x0,0,x0+(b-a)/70-.017,16,83.451,83.592,timber)
        for y in (2.576,7.996,13.526):
            for x in (a+1.242,b-1.242):
                soffit.box(pt(x,y,83.423),(.168,1.108,.086),bronze)
                soffit.box(pt(x,y,83.373),(.106,1.048,.038),pearl)
        for j in range(38):
            for k in range(11):
                y = j*.574-2.876
                x = a+k*(b-a)/11
                verts = []
                for X,Y in rect(x,x+(b-a)/11-.009,y,y+.563):
                    verts.append((X,Y,grade(X,Y)+.028))
                walk.add(verts,[(0,1,2),(0,2,3)],pave)
        for j in range(9):
            x = b+1.408+j*1.093 if one else a+.927
            y = 17.211 if one else 3.18+j*1.156
            q = xy(x,y)
            z0 = grade(*q)+.036
            def bike(d,h):
                return pt(x if one else x+d,y+d if one else y,z0+h)
            for s in (-1,1):
                rails.stem(bike(.403*s,0),bike(.403*s,.536),.031,.031,al,8)
                rails.stem(bike(.403*s,-.056),bike(.403*s,.037),.107,.103,bronze,10)
            for k in range(10):
                d = k*pi/10
                e = (k+1)*pi/10
                rails.stem(bike(.403*cos(d),.536+.372*sin(d)),
                           bike(.403*cos(e),.536+.372*sin(e)),.031,.031,al,8)
            metrics['bike_hoops'] += 1
        for f,title in [(hull,'Stepped shell'),(posts,'Columns'),(clay,'Masonry'),
                        (frames,'Returns and casements'),(lights,'Windows'),(porch,'Ground floor'),
                        (soffit,'Timber lining'),(entry,'Entrances'),(walk,'Walkway'),
                        (rails,'Cycle stands'),(plant,'Roof and screen')]:
            ob = gm.asset(col,'Planned '+code+' | '+title,f,origin=np.mean(f.v,axis=0))
            ob.parent = frame
            ob['construction_status'] = STATUS
            if f in (hull,posts):
                ob['collider'] = 'mesh'
        reports[code] = dict(uid=uid,roof_m=top,levels=13 if one else 11,
                             design_doors=doors,passage_width_m=round(b-a,3),**metrics)

    for name,x,y,aim,lens in [
        (VIEWS[0],-384.579,-302.264,(-411.662,-320.29,94.637),18.48),
        (VIEWS[1],-443.378,-351.819,(-443.442,-332.286,87.816),20.952),
        (VIEWS[2],-468.547,-416.111,(-451.471,-398.929,90.524),16.899),
        (VIEWS[3],-444.976,-403.753,(-443.869,-385.262,82.132),23.672)]:
        camera(col,name,(x,y,grade(x,y)+1.642),aim,lens).parent = frame
    return dict(construction_status=STATUS,testing='pending',buildings=reports,
                cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))
