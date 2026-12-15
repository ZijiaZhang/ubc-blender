"""v016, east of Main Mall. Garden frame metres, exterior only.

MCLD VBL10099 / 2356 Main Mall. CPCI project photos 1754, 1755, 1759:
https://www.cpci.ca/en/potm/june_2024 (renewed elevation supersedes F09).
ICCS VBL10078 / 2366 Main Mall. UBC Studios F02; ICICS/CS and X wing:
https://www.cs.ubc.ca/labs/imager/findingus.php
https://www.cs.ubc.ca/sites/default/files/inline-images/ICICS%20lit%20up_0.jpg
https://www.cs.ubc.ca/sites/default/files/styles/news_header_image/public/2025-08/img_1495.JPG?itok=nj8sp03J

Use original UBCV polygons and entrance axes. Storey distribution, west wing
height, panel sizes, canopy and stair profiles, and rear cladding are estimates.
"""
from math import cos,sin,atan2,tau,pi
import random
import bpy
from mathutils import Vector,Matrix
import numpy as np
from Campus_Access import Grade,group,camera
from Maquette import Form
from Mall_North import _mesh
import Garden_Materials as gm

SCANS={
    'South East | Shell': ('Architecture/concrete_wall_007_base.jpg',[1.947,1.926,1.87]),
    'South East | Silica': ('Architecture/concrete_wall_007_base.jpg',[1.808,1.773,1.713]),
    'South East | Weather': ('Architecture/concrete_wall_007_base.jpg',[1.028,1.011,.995]),
    'South East | Sill': ('Architecture/concrete_wall_007_base.jpg',[1.33,1.342,1.297]),
    'South East | Toe': ('Architecture/concrete_wall_007_base.jpg',[.699,.676,.637]),
    'South East | Seat': ('Architecture/fine_grained_wood_base.jpg',[1.733,1.176,.715]),
}


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    world=frame.matrix_world.copy()
    cols=group(scene,'71 | Main Mall · MacLeod and Computer Science','EastGateMall')
    cols['sources']='MCLD VBL10099, CPCI June 2024; ICCS VBL10078, UBC CS and UBC Studios July 2019 F02'
    cols['units']='Garden XY and UTM height in metres'
    rng=random.Random(10099)
    tin=Grade(scene)
    metrics=dict(panels=0,blind_panels=0,shelves=0,slabs=0,racks=0,steps=0)
    def floor(x,y):return tin.hit(*(world@Vector((x,y,0))).xy)
    def ground(x,y):return floor(x,y)[0]
    def survey(code,uid,count):
        ob=next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert ob['uid']==uid and len(ob.data.vertices)==count
        m=world.inverted()@ob.matrix_world
        return [m@v.co for v in ob.data.vertices]
    V=survey('MCLD','VBL10099',56)
    C=survey('ICCS','VBL10078',92)
    assert abs(V[37].y+660.669)<.006 and abs(C[42].x+47.725)<.006
    def put(label,f,edge=0,solid=False):
        ob=gm.asset(cols,label,f,edge,np.mean(f.v,axis=0))
        ob.parent=frame
        if edge:ob.modifiers[0].segments=2
        if solid:ob['collider']='mesh'
        return ob
    def mapped(tag,size=1.):
        key='east16_'+tag
        gm.materials[key]=bpy.data.materials[tag];gm.meters[key]=size
        return key
    def finish(tag,color,rough,metal):
        key='east16_'+tag
        mat,bs=gm.basic(key,color,rough,metal,'South East | '+tag)
        if rough<.25:bs.inputs['Coat Weight'].default_value=.34
        return key
    def scan(tag,size=3.75):
        key='South East | '+tag
        mat=bpy.data.materials['Garden | Cedar' if tag=='Seat' else 'Garden | Coping'].copy()
        mat.name=key
        mx=next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB' and
                n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        mx.inputs[2].default_value=(*SCANS[key][1],1.)
        return mapped(key,size)
    shell=scan('Shell');chalk=scan('Silica',3.95);weather=scan('Weather',2.46)
    sill=scan('Sill',3.1);toe=scan('Toe',2.29);cedar=scan('Seat',2.48)
    porcelain=mapped('IBLC | Porcelain');gasket=mapped('Street | Black gasket')
    slate=mapped('Garden | Slate');shadow=mapped('IBLC | Shadow')
    pewter=mapped('Garden | Pewter');alum=mapped('Garden | Aluminium')
    groundmat=mapped('Garden | Coping',3.16);broom=mapped('Earth | Broom finish',3.33)
    opal=mapped('Barber | Opal');blue=mapped('Arts | UBC navy')
    glass=[mapped('Street | Reflected daylight '+str(i)) for i in range(5)]
    teal=finish('Sea glass',(.093,.241,.242),.196,.34)
    smoke=finish('Low iron',(.137,.23,.248),.147,.369)
    spandrel=finish('Ceramic back',(.093,.246,.267),.211,.231)
    aluminium=finish('Powder coat',(.673,.698,.716),.313,.362)
    pigment=finish('Anodised charcoal',(.034,.041,.044),.382,.572)
    oxide=finish('Rust spot',(.18,.077,.028),.663,.073)
    def side(vertices,a,b):
        d=vertices[b]-vertices[a]
        M=Matrix.Rotation(atan2(-d.x,d.y),3,'Z')
        origin=Vector((*vertices[a].xy,0))
        def p(depth,u,z):return origin+M@Vector((depth,u,z))
        def box(f,depth,u,z,t,w,h,mat):f.box(p(depth,u,z),(t,w,h),mat,M)
        return d.xy.length,p,box
    def label(prefix,text,pos,width,mat):
        t=bpy.data.curves.new('EG16 outline','FONT')
        t.body=text;t.align_x=t.align_y='CENTER';t.space_character=1.05
        t.extrude=.016;t.resolution_u=3
        temp=bpy.data.objects.new('EG16 outline',t);cols.objects.link(temp)
        try:m=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True);bpy.data.curves.remove(t)
        scale=width/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices))
        for v in m.vertices:
            u,h,w=v.co*scale;v.co=(-w,-u,h)
        m.update()
        pts=[tuple(v.co) for v in m.vertices]
        tris=[tuple(t.vertices) for t in m.loop_triangles if t.area>1.e-10]
        m.clear_geometry();m.from_pydata(pts,[],tris)
        m.update();m.materials.append(gm.materials[mat])
        ob=bpy.data.objects.new(prefix+' | '+text,m)
        cols.objects.link(ob);ob.parent=frame;ob.location=pos
    def entrance(tag,x,y,z,n,width,h,pale):
        frame_f=Form();pulls=Form()
        k=aluminium if pale else pigment
        frame_f.box((x+.062,y,z+.019),(.277,n*width+.176,.046),alum)
        for i in range(n):
            u=y+width*((n-1)*.5-i)
            frame_f.box((x,u,z+h*.5),(.075,width-.023,h-.043),glass[2 if i%2 else 4])
            for e in (-1,1):
                frame_f.box((x-.037,u+e*(width*.5-.053),z+h*.5),(.089,.091,h),k)
            for top,ht in ((.128,.224),(1.061,.119),(h-.082,.164)):
                frame_f.box((x-.042,u,z+top),(.089,width-.187,ht),k)
            y0=u+(.5*width-.182)*(1 if i%2 else -1)
            for a in (.843,1.343):pulls.stem((x-.077,y0,z+a),(x-.173,y0,z+a),.016,.016,alum)
            pulls.stem((x-.173,y0,z+.79),(x-.173,y0,z+1.392),.019,.019,alum,12)
            pulls.stem((x-.038,u,z+1.627),(x-.044,u,z+1.627),.045,.045,porcelain,12)
        frame_f.box((x-.03,y,z+h+.037),(.185,width*n+.123,.089),k)
        for e in (-1,1):
            frame_f.box((x-.028,y+e*(width*n*.5+.027),z+h*.5),(.154,.062,h),k)
        pulls.box((x-.106,y+n*width*.5+.218,z+1.129),(.057,.117,.26),pigment)
        pulls.box((x-.139,y+n*width*.5+.218,z+1.198),(.018,.066,.046),teal)
        put(tag+' | Main entrance leaves',frame_f,.003,True)
        put(tag+' | Satin pulls and proximity reader',pulls)
    def directory(tag,x,y,lines):
        z=ground(x,y)
        obj=Form()
        for i in (-1,1):
            obj.stem((x,y+i*.959,z-.158),(x,y+i*.959,z+1.874),.05,.05,alum,12)
            obj.stem((x,y+i*.959,z-.062),(x,y+i*.959,z+.067),.101,.101,pewter,12)
        obj.box((x,y,z+1.304),(.079,1.879,1.073),blue)
        obj.box((x-.041,y,z+1.341),(.009,1.866,.015),alum)
        for (name,w),h in zip(lines,[1.625,1.166,.924]):label(tag,name,(x-.046,y,z+h),w,porcelain)
        put(tag+' | Campus directory',obj,.002,True)
    def pad(x0,x1,y0,y1,mat):
        gap=.005
        xy=((x0+gap,y0+gap),(x1-gap,y0+gap),(x1-gap,y1-gap),(x0+gap,y1-gap))
        pts=[(x,y,ground(x,y)+.016) for x,y in xy]
        apron.add(pts+[(x,y,z-.052) for x,y,z in pts],
                  [(0,1,2),(2,3,0),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],mat)
        metrics['slabs']+=1

    # MCLD. Four rows including the low, partly buried ribbon. Each precast
    # module has a folded shoulder, sloping apron, deep jambs and a light shelf.
    facets=Form();panes=Form();stiles=Form();plates=Form();skirt=Form();shelves=Form()
    areas=[(37,32,18,False),(30,31,8,True),(54,37,8,False),
           (2,54,19,False),(1,2,14,False),(12,13,14,False),(6,7,6,False)]
    for a,b,n,corner in areas:
        L,p,box=side(V,a,b)
        u0=0.
        span=(L-(3.327 if corner else 0.))/n
        box(skirt,.039,L*.5,95.604,.081,L,2.222,gasket)
        box(skirt,.137,L*.5,94.657,.275,L,.754,weather)
        # Stop both courses either side of the triple entrance.
        for lo,hi in ([(0.,15.345),(19.443,L)] if corner else [(0.,L)]):
            box(skirt,.274,(lo+hi)*.5,96.929,.597,hi-lo,.793,sill)
            box(skirt,.325,(lo+hi)*.5,97.325,.611,hi-lo,.044,toe)
        box(skirt,.348,L*.5,111.034,.798,L,.726,sill)
        box(skirt,.386,L*.5,111.413,.856,L,.075,alum)
        for i in range(n):
            u=u0+(i+.5)*span
            box(panes,.084,u,95.604,.089,span-.019,1.834,glass[rng.choice([0,1,2,4])])
            box(stiles,.145,u-span*.5,95.623,.149,.092,1.843,pigment)
            box(stiles,.144,u,95.623,.149,.048,1.843,pigment)
            for row in range(3):
                z0=97.349+row*4.438
                z1=z0+4.416
                if corner and row==0:continue
                solid=((i+3*row+(a%3))%8 in (0,5)) or (i==n-1 and corner)
                metrics['panels']+=1
                uL=u-span/2+.011;uR=u+span/2-.011
                lo=z0+1.051;hi=z1-.94
                mat=chalk if rng.random()<.32 else shell
                q=[p(.584,uL,z0),p(.584,uR,z0),p(.584,uR,z1),p(.584,uL,z1),
                   p(.911,uL,lo),p(.911,uL,hi),p(.911,uR,lo),p(.911,uR,hi)]
                if solid:
                    metrics['blind_panels']+=1
                    facets.add(q,[(0,1,4),(4,1,6),(4,6,7,5),(5,7,3),(7,2,3)],mat)
                else:
                    q.extend([p(.208,uL+.218,lo),p(.208,uR-.193,lo),
                              p(.208,uR-.193,hi),p(.208,uL+.218,hi)])
                    # Keep one face winding per reveal. The split sill and
                    # header avoid interpolating a plane across the folds.
                    facets.add(q,[(0,1,8),(1,9,8),(4,0,8),(4,8,11,5),(1,6,9),
                                  (9,6,7,10),(11,10,3),(10,2,3),(3,5,11),(10,7,2)],mat)
                    box(panes,.131,u,(lo+hi)*.5,.113,span-.367,hi-lo+.017,glass[rng.randrange(5)])
                    for k in (-1,1):
                        box(stiles,.192,u+.012+k*(span-.528)*.5,(lo+hi)*.5,.086,.113,hi-lo,pigment)
                    for h in (lo+.047,hi-.705,hi-.044):
                        box(stiles,.194,u,h,.092,span-.399,.084,pigment)
                    if i%3!=1:box(stiles,.198,u+.234,lo+.881,.08,.053,1.639,pigment)
                    if a in (37,30,12):
                        box(shelves,.62,u,hi-.752,.938,span-.089,.073,aluminium)
                        box(shelves,1.082,u,hi-.709,.042,span-.105,.028,pewter)
                        metrics['shelves']+=1
                box(plates,.093,u,(z0+z1)*.5,.107,span,4.427,gasket)
                for k in (-1,1):
                    h=u+k*(span*.5-.011)
                    q=[p(d,h,z) for d,z in ((.11,z0),(.584,z0),(.911,lo),(.911,hi),(.584,z1),(.11,z1))]
                    facets.add(q,[tuple(range(6)) if k<0 else tuple(reversed(range(6)))],chalk)
                for h in (z0,z1):
                    box(plates,.338,u,h,.476,span-.026,.012,weather)
        if corner:
            # Tall exposed corner bay and wraparound bands beside the portal.
            for i in range(3):
                box(panes,.116,L-3.327+(i+.5)*1.109,102.753,.154,1.095,15.837,glass[1])
                box(stiles,.181,L-3.327+i*1.109,102.753,.121,.069,15.837,pigment)
            for j in range(4):
                z=96.91+j*4.438
                if j:box(skirt,.482,L-1.663,z,1.021,3.326,.593,weather)
                box(stiles,.198,L-1.663,z-1.517,.084,3.326,.075,pigment)
    put('MCLD | Faceted precast returns',facets)
    put('MCLD | Angled sill bed and joint shadow',plates)
    put('MCLD | Operable windows and lower ribbons',panes)
    put('MCLD | Anodised window stops',stiles)
    put('MCLD | Integrated light shelves',shelves,.003)
    put('MCLD | Concrete belts and roof coping',skirt,.006)
    # Recessed connector to Fred Kaiser and the western portico.
    joint=Form();mull=Form();beam=Form()
    for a,b,n in [(41,36,3),(48,49,3),(20,21,6),(21,16,2),(26,20,2),(8,6,2),(7,0,2)]:
        L,p,box=side(V,a,b)
        for i in range(n):
            u=L/n*(i+.5)
            for j in range(4):
                z=96.94+j*4.062
                box(joint,.081,u,z,.141,L/n-.063,3.695,glass[(i+j)%5])
                box(mull,.145,u,z-1.846,.222,L/n,.344,weather)
                box(mull,.185,u,z+.862,.103,L/n,.085,alum)
            box(mull,.151,u-.5*L/n,102.775,.206,.084,16.94,pigment)
    for x in (-24.912,-37.118):
        for i in range(4):
            beam.box((x,-658.41,98.792+i*3.901),(.293,4.218,.238),sill)
    for i in range(8):
        y=-700.648-(i+.5)*2.183
        joint.box((-41.546,y,98.762),(.133,2.168,7.453),glass[i%4])
        mull.box((-41.651,y+1.081,98.762),(.126,.076,7.453),pigment)
        mull.box((-41.628,y,98.097),(.14,2.191,.114),pigment)
    # Blind concrete insert between the two glazed entrances in the photo.
    beam.box((-41.932,-707.46,99.267),(.819,11.055,3.037),chalk)
    beam.box((-42.213,-707.46,100.932),(1.731,11.846,.343),weather)
    beam.box((-42.064,-707.46,97.572),(1.448,11.805,.389),sill)
    beam.box((-42.992,-707.46,101.085),(.208,11.87,.143),pewter)
    for i in range(5):mull.box((-42.344,-703.03-i*2.211,99.262),(.009,.014,3.015),weather)
    for d in (-1,1):
        y=-718.027+d*1.91
        beam.box((-41.759,y,96.682),(.596,.434,3.563),sill)
        mull.box((-42.058,y,96.784),(.023,.291,.482),pigment)
    beam.box((-42.462,-718.027,98.327),(2.465,4.839,.266),weather)
    beam.box((-42.499,-718.027,98.503),(2.487,4.861,.089),alum)
    beam.box((-41.902,-718.027,97.889),(.244,3.564,.485),pigment)
    label('MCLD','2356 Main Mall',(-42.031,-718.027,97.902),1.767,porcelain)
    for u in (-719.476,-716.578):
        mull.box((-42.694,u,98.192),(1.223,.086,.046),opal)
    put('MCLD | Glazed links and entrance atrium',joint)
    put('MCLD | Transom detail',mull)
    put('MCLD | Cantilever and lobby frame',beam,.005,True)
    entrance('MCLD',-41.73,-718.027,95.046,3,1.064,2.577,False)
    directory('MCLD',-46.764,-716.162,[('MacLeod Building',1.576),('2356 Main Mall',1.18),('Electrical & Computer Engineering',1.682)])
    apron=Form()
    for i in range(4):
        for j in range(3):
            x=-47.196+i*1.36;y=-719.769+j*1.046
            pad(x,x+1.36,y,y+1.046,rng.choice([groundmat,broom,broom]))
    for i in range(9):
        for j in range(5):
            x=-50.852+i*1.328;y=-726.487+j*1.284
            if x>-42.07 and y>-722.78:continue
            if floor(x+.664,y+.642)[1]==17:pad(x,x+1.328,y,y+1.284,rng.choice([groundmat,broom,broom]))
    put('MCLD | Sloping plaza joints',apron)
    furniture=Form();fixings=Form()
    for x,y in [(-48.633,-720.025),(-44.469,-726.253)]:
        z=ground(x,y)
        furniture.box((x,y,z+.163),(3.285,.889,.454),sill)
        furniture.box((x,y,z+.392),(3.312,.931,.078),weather)
        for j in range(6):
            furniture.box((x,y+(j-2.5)*.138,z+.493),(3.272,.128,.132),cedar)
        for u in (-1.349,1.349):
            for v in (-.346,.346):
                fixings.stem((x+u,y+v,z+.554),(x+u,y+v,z+.563),.022,.022,pewter,10)
    put('MCLD | Low plinth seating',furniture,.007,True)
    put('MCLD | Seat hardware',fixings)

    # ICCS. The original campus blockout carried the X-wing roof across
    # both components. Retain its perimeter, divide at the courtyard link.
    west=[70,64,62,63,86,84,56,57,58,52,53,46,47,48,42,43,36,37,38,32,30,31,82,26,24,25,18,19,20,12]
    east=[12,13,14,8,6,7,80,0,1,2,78,90,88,74,75,68,69,70]
    def envelope(name,ids,z):
        loop=[C[i].xy[:] for i in ids];n=len(loop)
        assert sum(x*ny-y*nx for (x,y),(nx,ny) in zip(loop,loop[1:]+loop[:1]))>0
        s=Form()
        s.add([(x,y,t) for t in [92.384,z] for x,y in loop],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],sill)
        s.add([(x,y,z) for x,y in loop],[tuple(range(n))],slate)
        s.add([(x,y,92.384) for x,y in loop],[tuple(reversed(range(n)))],weather)
        ob=put('ICCS | '+name,s,solid=True)
        ob['replaces_uid']='VBL10078'
    west_top=109.637
    envelope('Four storey west block',west,west_top)
    envelope('Eight storey X wing',east,C[78].z)
    daylight=Form();grid=Form();cast=Form();oriel=Form();reveal=Form()
    for a,b,n in [(46,47,7),(43,36,13)]:
        L,p,box=side(C,a,b)
        w=L/n
        # Deep recesses behind the projecting upper glass volumes.
        box(cast,.122,L*.5,95.348,.288,L,.897,weather)
        for j in range(n):
            u=w*(j+.5)
            box(cast,.36,u,109.013,.779,w-.021,1.248,sill)
            box(cast,.395,u,109.632,.867,w-.024,.071,alum)
            for z,h in [(94.687,1.573),(98.386,2.585),(102.748,2.821),(106.977,2.853)]:
                for k in (-1,1):
                    box(daylight,.064,u+k*w*.25,z,.117,w*.5-.035,h,rng.choice([teal,smoke,*glass]))
                box(grid,.183,u,z,.16,.075,h,aluminium)
                for v in (-.5*h,.5*h,.5*h-.676):
                    box(grid,.188,u,z+v,.179,w-.067,.082,aluminium)
            for z in (96.341,100.494,104.868):
                for k in (-1,1):box(cast,.263,u+k*w*.25,z,.483,w*.5-.019,1.367,chalk)
            box(cast,.434,j*w+.126,102.204,.829,.311,12.716,sill)
            for z in (96.824,100.582,104.663):
                box(reveal,.852,j*w+.126,z,.015,.311,.015,toe)
        box(cast,.434,L-.139,102.204,.829,.311,12.716,sill)
        box(cast,.293,L*.5,93.896,.601,L,.461,toe)
        # Three dimensional bow. Preserve the changing reflection angle
        # around the ends and alternate operable sash heights.
        start=L-.499-6*w if a==46 else .499
        reach=6*w
        def spline(t,z):
            return p(1.258+.628*sin(pi*t),start+reach*t,z)
        for j in range(12):
            q=spline(j/12.,102.385);r=spline((j+1)/12.,102.385)
            R=Matrix.Rotation(atan2(-(r-q).x,(r-q).y),3,'Z')
            def bay(d,z,t,wid,ht,mat):
                oriel.box((q+r)*.5+R@Vector((d,0,z-102.385)),(t,wid,ht),mat,R)
            width=(r-q).length
            for z0,z1,k in [(99.628,100.246,chalk),(100.246,101.014,spandrel),
                           (101.014,103.711,smoke if j%4 else teal),(103.711,104.209,spandrel),
                           (104.209,104.883,chalk)]:
                bay(.003,z0*.5+z1*.5,.147,width-.015,z1-z0-.012,k)
            for z in (100.247,101.014,103.712,104.226):
                bay(.097,z,.075,width,.049,aluminium)
            bay(-.726,99.648,1.51,width,.109,sill)
            bay(-.719,104.841,1.494,width,.077,weather)
            oriel.box(q+Vector((0,0,-.181)),(.094,.057,3.995),aluminium,R)
            if j%2==1:
                bay(.092,101.333,.067,width-.111,.535,glass[(j//2)%5])
                bay(.139,101.616,.05,width-.064,.061,aluminium)
                bay(.145,101.059,.09,width-.061,.045,aluminium)
        for u in (start,start+reach):
            box(oriel,.708,u,102.193,1.22,.113,5.329,teal)
            box(oriel,1.294,u,102.193,.118,.095,5.359,aluminium)
    put('ICCS | West concrete headers and piers',cast)
    put('ICCS | Recessed window bands',daylight)
    put('ICCS | Pale edge rails',grid)
    put('ICCS | Twin projecting glass bays',oriel)
    put('ICCS | Formwork joints',reveal)
    # A folded glass clerestory is centred on the recess. Retain the offset
    # in the GIS entrance marker as the accessible leaf and walking axis.
    Y=-762.296;Z=95.932
    front=Form();fittings=Form();truss=Form();plaque=Form()
    front.box((-47.809,Y,102.604),(.145,5.744,14.284),shadow)
    for sign in (-1,1):
        front.box((-48.165,Y+sign*2.768,102.322),(.661,.236,14.517),sill)
        front.box((-48.095,Y+sign*2.421,97.858),(.097,.446,4.132),glass[2])
        fittings.box((-48.199,Y+sign*2.678,97.86),(.179,.071,4.223),aluminium)
    for j in range(5):
        t=j/5.;u=(j+1)/5.
        def arc(k):return Vector((-48.045-.786*sin(pi*k),Y+2.624-k*5.248,0.))
        a1=arc(t);b1=arc(u)
        d=b1-a1
        R=Matrix.Rotation(atan2(-d.x,d.y),3,'Z')
        for z0,z1 in [(100.013,102.647),(102.647,103.233),(103.233,105.821),
                      (105.821,106.376),(106.376,109.949)]:
            front.box((a1+b1)*.5+Vector((0,0,(z0+z1)*.5)),(.118,d.length-.017,z1-z0-.023),
                      smoke if j%3 else teal,R)
        for z in (100.012,102.655,103.231,105.819,106.384,109.972):
            fittings.box((a1+b1)*.5+Vector((0,0,z)),(.203,d.length+.019,.065),aluminium,R)
        fittings.box(a1+Vector((0,0,105.)),(.146,.083,10.039),aluminium,R)
        front.box((a1+b1)*.5+R@Vector((-.461,0,110.016)),(1.172,d.length+.088,.096),sill,R)
    for i in range(4):
        u=Y+(i-1.5)*1.116
        front.box((-48.086,u,99.188),(.113,1.094,1.449),glass[(i+1)%5])
        fittings.box((-48.171,u+.557,99.18),(.101,.062,1.483),aluminium)
    fittings.box((-48.126,Y,99.899),(.208,5.318,.083),aluminium)
    entrance('ICCS',-48.135,Y,Z,4,1.103,2.433,True)
    # Cross braced canopy, suspended lettering and a raised civic plaque.
    truss.box((-49.184,Y,100.889),(2.701,5.642,.129),chalk)
    for j in range(5):
        y=Y+(j-2)*1.358
        truss.box((-50.485,y,100.172),(.086,.081,1.287),aluminium)
        truss.box((-49.193,y,99.548),(2.621,.068,.057),aluminium)
        if j<4:
            for i in range(2):
                truss.stem((-50.495,y,99.561+1.236*i),(-50.495,y+1.358,100.797-1.236*i),.014,.014,aluminium)
    for z in (99.542,100.814):
        truss.box((-50.49,Y,z),(.118,5.618,.094),aluminium)
    for s in (-1,1):
        truss.box((-50.487,Y+2.282*s,99.396),(.053,.054,.351),aluminium)
        for i in range(2):
            truss.stem((-50.437,Y+2.717*s,99.59+1.214*i),(-48.225,Y+2.717*s,100.804-1.214*i),.018,.018,aluminium)
        truss.box((-49.534,Y+1.724*s,100.796),(1.082,.196,.068),opal)
    truss.box((-50.491,Y,99.206),(.054,4.656,.056),aluminium)
    label('ICCS','ICICS/CS  BUILDING',(-50.545,Y,99.37),3.82,aluminium)
    for h in (97.939,97.554):
        plaque.box((-49.017,-765.491,h),(.262,.815,.338),sill)
        plaque.box((-49.164,-765.491,h),(.049,.827,.319),pigment)
        for du in (-.373,.373):
            for dh in (-.129,.129):
                plaque.stem((-49.187,-765.491+du,h+dh),(-49.196,-765.491+du,h+dh),.006,.006,alum)
    label('ICCS','2366',(-49.191,-765.491,97.908),.59,porcelain)
    label('ICCS','Main Mall',(-49.191,-765.491,97.555),.708,porcelain)
    put('ICCS | Curved clerestory and side lights',front)
    put('ICCS | White curtain frame',fittings)
    put('ICCS | Cross braced glass entrance shelter',truss,.003)
    put('ICCS | Address plates',plaque)
    # Original interpretation of the exterior interlaced rod landmark.
    knot=Form()
    paints=[finish('Tube '+str(i),rgb,.255,.479) for i,rgb in enumerate(
        [(.015,.121,.219),(.006,.205,.226),(.298,.049,.096),(.073,.062,.131)])]
    center=Vector((-50.013,Y,102.719))
    for a in range(5):
        r=Matrix.Rotation(tau*a/5,3,'X')@Matrix.Rotation(.624,3,'Z')
        corners=[center+r@Vector((.232,1.031*cos(tau*k/3+.32),1.031*sin(tau*k/3+.32))) for k in range(3)]
        for j,t in enumerate(corners):
            v=corners[(j+1)%3];d=(v-t).normalized()
            knot.stem(t-.127*d,v+.127*d,.059,.059,paints[(a+j)%4],12)
            knot.stem(t-.132*d,t-.118*d,.061,.061,pigment,12)
        knot.stem(corners[0],center,.031,.031,pewter)
    for a in (-1,1):
        knot.stem(center+Vector((0,.23*a,0)),(-48.742,Y+.568*a,103.153),.018,.018,pewter)
    put('ICCS | Folded colour studies',knot)

    # Seven treads meet the uneven mapped hardscape at the foot. Separate
    # mesh collision on actual risers; no invisible ramp or floating platform.
    steps=Form();nose=Form();cheeks=Form();handrail=Form()
    x0=-52.9
    for j in range(7):
        top=Z-(6-j)*.145
        x=x0+j*.33
        end=x+.33 if j<6 else -47.75
        steps.box(((x+end)/2,Y,(top+94.53)*.5),(end-x,6.583,top-94.53),sill if j%3 else weather)
        nose.box((x+.038,Y,top+.002),(.062,6.562,.004),toe)
        for k in range(2):nose.box((x+.093+k*.013,Y,top+.002),(.006,6.541,.003),weather)
        metrics['steps']+=1
    for s in (-1,1):
        y=Y+s*3.453
        cheeks.box((-49.445,y,95.578),(3.042,.362,1.741),weather)
        cheeks.box((-49.458,y,96.463),(3.088,.399,.072),sill)
        cheeks.box((-52.727,y,95.223),(.451,.407,1.247),weather)
        cheeks.box((-52.727,y,95.871),(.491,.445,.079),sill)
        v=[(-52.738,y-.178,94.663),(-50.936,y-.178,94.663),
           (-50.936,y-.178,96.449),(-52.738,y-.178,95.836)]
        cheeks.add(v+[(x,cm+.356,z) for x,cm,z in v],
                   [(0,1,2,3),(7,6,5,4),(1,5,6,2),(3,2,6,7),(4,0,3,7),(0,4,5,1)],weather)
        y=Y+1.819*s
        points=[(-53.038,94.953),(-53.038,95.633),(-52.753,95.633),
                (-52.753,95.968),(-50.672,96.882),(-50.153,96.882),(-50.153,95.918)]
        for (x,z),(u,h) in zip(points,points[1:]):
            handrail.stem((x,y,z),(u,y,h),.032,.032,aluminium,12)
        handrail.stem((-50.771,y,95.919),(-50.771,y,96.839),.027,.027,aluminium,12)
        for x,z in ((-50.153,95.928),(-50.771,95.928),(-53.038,ground(-53.038,y))):
            handrail.stem((x,y,z-.105),(x,y,z+.031),.068,.068,pewter,10)
    put('ICCS | Seven risers and landing',steps,solid=True)
    put('ICCS | Nosing and drainage kerfs',nose)
    put('ICCS | Stair cheek walls',cheeks,.006,True)
    put('ICCS | White folded handrails',handrail,solid=True)

    # Projected secondary entrances and a quieter office grid on the other
    # sides. Keep openings and sun control strictly outside each GIS plane.
    rear=Form();dividers=Form();air=Form();routes=Form()
    for ids,storeys,floor0,top in [(east,8,93.798,C[78].z),(west,4,93.613,west_top)]:
        for a,b in zip(ids,ids[1:]):
            if a in (46,47,48,42,43):continue
            L,p,box=side(C,a,b)
            if L<1.:continue
            box(dividers,.139,L/2,top-.202,.337,L,.345,sill)
            box(dividers,.155,L/2,top-.031,.391,L,.064,pewter)
            if L<3.45:continue
            n=max(1,round((L-.778)/2.596))
            width=(L-.778)/n
            floor_h=(top-floor0-.49)/storeys
            for j in range(n):
                u=.389+width*(j+.5)
                if j%5==4 and storeys==8:
                    box(dividers,.103,u,(top+floor0)*.5,.28,width-.035,top-floor0-.56,weather)
                    for k in range(9):
                        box(air,.278,u,top-1.565-.145*k,.139,width-.207,.076,alum)
                    continue
                for k in range(storeys):
                    z=floor0+(k+.527)*floor_h
                    h=floor_h*(.698 if k else .61)
                    box(rear,.078,u,z,.129,width-.063,h,rng.choice([glass[0],glass[1],glass[2],smoke]))
                    box(dividers,.157,u+.17*width,z,.087,.068,h,pewter)
                    box(dividers,.209,u,z-.5*h,.238,width,.079,alum)
                    box(dividers,.172,u,z+.27*h,.093,width,.069,pewter)
                box(dividers,.178,u-.5*width,(top+floor0)*.5,.292,.123,top-floor0-.632,chalk)
            if a in (78,36,30,57,84):
                for k in range(7):
                    box(air,.192,L*.5,94.177+.103*k,.263,L-.559,.038,pewter)
    for a,b,station,n in [(37,38,-805.38,1),(78,90,-802.44,2),(78,90,-775.817,1),
                          (12,13,-769.936,1),(24,25,-18.847,1),(20,12,-6.314,1),
                          (30,31,-21.734,1),(13,14,.018,1),(6,7,-799.942,2),
                          (56,57,-21.661,1),(62,63,-18.777,1),(75,68,-736.37,1)]:
        L,p,box=side(C,a,b)
        if L<1.1*n:continue
        d=C[b]-C[a]
        xy=0 if abs(d.x)>abs(d.y) else 1
        u=max(.551*n,min(L-.551*n,(station-C[a][xy])*L/d[xy]))
        z=ground(*p(.695,u,0).xy)
        box(routes,.298,u,z+1.354,.352,1.089*n,2.726,pigment)
        for i in range(n):
            q=u+(i-(n-1)*.5)*1.031
            box(routes,.501,q,z+1.255,.089,.946,2.472,glass[0])
            for h in (.136,1.094,2.442):box(routes,.568,q,z+h,.092,.955,.093,alum)
    put('ICCS | X wing and courtyard glass',rear)
    put('ICCS | Research bands and roof trim',dividers)
    put('ICCS | Service screens',air)
    put('ICCS | Secondary portals',routes,.003,True)
    # A staggered bank of galvanized hoop racks along the south side of
    # the stairs. Keep the planted tree strip behind it entirely undisturbed.
    rack=Form();bolts=Form();cycles=Form()
    for j in range(24):
        x=-55.126;y=-766.736-j*.891
        z=ground(x,y)
        pts=[(x,y+.328,z-.075)]
        for k in range(11):pts.append((x,y+.328*cos(k*pi/10),z+.593+.328*sin(k*pi/10)))
        pts.append((x,y-.328,z-.075))
        for a,b in zip(pts,pts[1:]):rack.stem(a,b,.027,.027,alum,10)
        for u in (-.328,.328):
            h=ground(x,y+u)
            bolts.stem((x,y+u,h-.087),(x,y+u,h+.03),.078,.078,pewter,12)
            for v in (-.051,.051):bolts.stem((x+v,y+u,h+.028),(x+v,y+u,h+.047),.011,.011,alum,6)
        if j%4==0:
            bolts.stem((x,y+.328,z+.363),(x,y+.328,z+.429),.029,.029,oxide,10)
        metrics['racks']+=1
    bikepaint=finish('Cycle blue',(.021,.119,.24),.257,.456)
    for j,paint,sign in [(3,bikepaint,1),(7,pigment,-1),(17,teal,-1)]:
        y=-766.736-j*.891-.183
        def wheelpt(u,h,v=0):
            x=-55.126+sign*u
            return Vector((x,y+v,ground(x,y)+h))
        for u in (-.534,.534):
            c=wheelpt(u,.346)
            for k in range(24):
                a=k*tau/24;b=(k+1)*tau/24
                p=Vector((cos(a),0,sin(a)));q=Vector((cos(b),0,sin(b)))
                cycles.stem(c+p*.329,c+q*.329,.021,.021,gasket,7)
                cycles.stem(c+p*.309,c+q*.309,.008,.008,alum,5)
                if k%2==0:cycles.stem(c,c+p*.309,.003,.003,pewter,4)
            cycles.stem(c-Vector((0,.056,0)),c+Vector((0,.056,0)),.027,.027,alum)
        for a,b in [((-.534,.346),(-.169,.825)),((-.534,.346),(-.068,.307)),
                    ((-.19,.967),(-.068,.307)),((-.169,.825),(.311,.877)),
                    ((-.068,.307),(.367,.762)),((.534,.346),(.29,.991))]:
            cycles.stem(wheelpt(*a),wheelpt(*b),.022,.022,paint)
        cycles.box(wheelpt(-.19,.961),(.218,.127,.062),gasket)
        cycles.stem(wheelpt(.29,.988,-.274),wheelpt(.29,.988,.274),.018,.018,pewter)
    put('ICCS | South bicycle hoops',rack,solid=True)
    put('ICCS | Rack plates and bolts',bolts)
    put('ICCS | Parked bicycles',cycles)
    directory('ICCS',-53.681,-767.42,[('ICICS/CS',1.05),('2366 Main Mall',1.188),('Computer Science',1.328)])
    apron=Form()
    for j in range(4):
        for i in range(8):
            x=-63.06+i*1.257;y=-765.198+j*1.047
            pad(x,x+1.257,y,y+1.047,rng.choice([broom,broom,groundmat]))
    for i in range(21):
        x=-57.185;y=-766.188-(i+1)*1.056
        for j in range(2):pad(x+1.3*j,x+1.3*(j+1),y,y+1.056,rng.choice([groundmat,broom]))
    put('ICCS | Control joints along bike row',apron)
    beds=Form();ring=Form()
    for s in (-1,1):
        for i in range(9):
            x=-52.787;y=Y+s*(4.272+i*1.712)
            z=ground(x,y)
            if s<0 and (abs(y+773.86)<1.31 or abs(y+767.42)<.92):continue
            beds.box((x,y,z+.093),(.191,1.698,.291),weather)
            beds.box((x,y,z+.236),(.216,1.711,.055),sill)
    for x,y in [(-57.858,-764.142),(-59.224,-761.768)]:
        top=ground(x,y)+.023
        ring.stem((x,y,top-.038),(x,y,top),.231,.231,gasket,24)
        ring.stem((x,y,top-.002),(x,y,top+.005),.213,.213,pewter,24)
        for j in range(-4,5):
            ring.box((x,y+j*.038,top+.006),(.369-.011*j*j,.011,.006),pigment)
    put('ICCS | Hedge retaining curbs',beds,.004,True)
    put('ICCS | Access covers',ring)

    # Shaded garden margins, loose clusters of broad leaves and an uneven
    # cut along the paving. All planting samples use the original TIN.
    points=[];tris=[];colours=[]
    def foliage(x,y,h,amount):
        base=Vector((x,y,ground(x,y)-.015))
        for i in range(amount):
            a=rng.uniform(0,tau)
            direction=Vector((cos(a),sin(a),0))
            w=Vector((-sin(a),cos(a),rng.uniform(-.46,.46)))*h*rng.uniform(.021,.073)
            if h>.36:
                v=rng.random()
                root=base+direction*h*rng.uniform(.044,.375)+Vector((0,0,v*h*.733))
                tip=root+direction*h*rng.uniform(.071,.232)+Vector((0,0,h*rng.uniform(.037,.312)))
            else:
                root=base+direction*rng.uniform(.001,.065)
                tip=root+direction*h*rng.uniform(.103,.842)+Vector((0,0,h*rng.uniform(.528,1.131)))
            middle=tip.lerp(root,.53)+Vector((0,0,h*.055))
            k=len(points)
            points.extend([root,middle-w,tip,middle+w])
            tris.extend([(k,k+1,k+2),(k,k+2,k+3)])
            tone=np.array(rng.choice([(.023,.065,.013),(.043,.089,.018),(.091,.152,.028),(.128,.153,.039)]))*rng.uniform(.57,1.39)
            colours.extend([tone*.37,tone*.88,tone*1.36,tone])
    for s in (-1,1):
        for i in range(35):
            y=Y+s*(4.068+i*.455)
            x=-51.888+rng.uniform(-.133,.167)
            foliage(x,y,rng.uniform(.718,1.429),124)
            foliage(x-.417,y+.106,rng.uniform(.201,.338),31)
    for i in range(42):
        foliage(-46.46+rng.uniform(-.297,.413),-715.591+i*.329,rng.uniform(.311,.644),51)
    for x,y,w in ((-61.7,-759.73,6.27),(-63.11,-765.61,5.71),(-51.149,-727.583,7.36)):
        for i in range(244):
            u=x+rng.uniform(0,w);v=y+rng.uniform(-.327,.307)
            if floor(u,v)[1]==5:foliage(u,v,rng.uniform(.044,.124),5)
    ob=_mesh(cols,frame,'East Gate planting',np.asarray(points),np.asarray(tris,'i'),
             'Wells | Summer foliage',{'Patina':np.asarray(colours)})
    ob.name=ob.data.name='ICCS and MCLD | Hedge, sedge and lawn margin'
    names=[]
    for name,x,y,tx,ty,tz,lens in (
        ('EastGateFront',-59.482,-726.92,-41.237,-711.365,100.784,21.18),
        ('EastGatePath',-48.218,-726.137,-41.745,-717.86,97.287,20.63),
        ('ComputingFront',-63.631,-762.882,-48.312,-762.296,100.649,17.81)):
        camera(cols,name,(x,y,ground(x,y)+1.64),(tx,ty,tz),lens).parent=frame
        names.append(name)
    return dict(uids=['VBL10099','VBL10078'],west_roof_m=west_top,x_roof_m=C[78].z,
                doors=[[-41.73,-718.027,95.046],[-48.135,Y,Z]],cameras=names,
                foliage_triangles=len(tris),colliders=sum('collider' in ob for ob in cols.objects),
                **metrics)
