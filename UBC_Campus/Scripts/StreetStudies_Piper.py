"""Martha Piper Plaza, UBC VWF10057 and the stair on route 4173.

Measured plan in Garden metres. For the reference views, calibration and
limits of the reconstruction see Documentation/Research/StreetStudies_Piper.md.
"""
from functools import lru_cache
from math import cos, sin, pi, tau, radians, sqrt, atan2
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from Campus_Access import Grade, camera, group
from Maquette import Form
from Mall_SouthernWalk import SCANS as SOUTH_SCANS
import Garden_Materials as gm

MODULE = 'PiperPlaza'
VIEWS = ['PiperFront','PiperEast','ScarfeSteps']
CX,CY = -78.919611,-280.194929
RADIUS = 9.173
LEVEL = 91.862
PIVOT = (CX,CY,LEVEL)
SCANS = dict(SOUTH_SCANS)
SCANS['Piper | Bleached cedar'] = ('Architecture/fine_grained_wood_base.jpg',[1.37,1.33,1.32])


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    matrix = frame.matrix_world.copy()
    tin = Grade(scene)
    rng = Random(10057)
    col = group(scene,'99 | University Boulevard · Martha Piper Plaza',MODULE)
    col['reference'] = 'UBCV VWF10057, landscape_hard 692, landscape_soft 11425, route 4173'
    stats = dict(water_asset='VWF10057',centre_m=[CX,CY],radius_m=RADIUS,
                 water_level_m=LEVEL,jet_rings=[],stairs=[],cameras=VIEWS,pavers=0)

    @lru_cache(maxsize=95000)
    def hit(x,y):
        return tin.hit(*(matrix@Vector((x,y,0))).xy)

    def ground(x,y,h=0.):
        return hit(x,y)[0]+h

    def use(name,scale=1.):
        gm.materials[name] = bpy.data.materials[name]
        gm.meters[name] = scale
        return name

    def basic(k,rgb,r=.65,m=0.):
        key = 'Piper | '+k
        gm.basic(key,rgb,r,m,key)
        return key

    def asset(title,f,edge=0.,solid=False):
        ob = gm.asset(col,'Piper | '+title,f,edge,PIVOT)
        ob.parent = frame
        if edge:
            ob.modifiers[0].segments = 1
        if solid:
            ob['collider'] = 'mesh'
        return ob

    def box(title,pos,size,angle=0.):
        o = bpy.data.objects.new('Piper | '+title,None)
        col.objects.link(o)
        o.parent = frame
        o.location = pos
        o.rotation_euler.z = angle
        o.empty_display_size = .045
        o['collider'] = 'box'
        o['size_m'] = size

    cast = use('Science | Patched concrete',1.97)
    coping = use('Garden | Coping',1.88)
    light = use('Science | Pale aggregate',1.81)
    stone = [use('Southern | Aggregate '+str(i),1.51+.035*i) for i in range(5)]
    dark = use('Street | Graphite')
    black = use('Garden | Joint')
    wet = use('Garden | Slate')
    wood = use('Garden | Cedar',2.41)
    silver = use('Science | Silvered slat')
    zinc = use('Science | Galvanized tube')
    alloy = use('Garden | Aluminium')
    enamel = use('Southern | Ivory enamel')
    blue = use('Southern | Porcelain blue')
    opal = use('Southern | Opal globe')
    copper = basic('Weathered bronze',(.091,.071,.051),.42,.46)
    grey = basic('Waterline',(.073,.085,.087),.36)
    leaf = basic('Hedge',(.043,.09,.021),.78)
    fresh = basic('Hedge tips',(.089,.142,.037),.73)
    timber = bpy.data.materials[wood].copy()
    timber.name = 'Piper | Bleached cedar'
    mix = next(n for n in timber.node_tree.nodes if n.type=='MIX_RGB'
               and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
    mix.inputs[2].default_value = (*SCANS[timber.name][1],1.)
    pale = use(timber.name,2.35)

    # The GIS polygon is the waterline. The seat and the arc set beyond the
    # opening therefore sit outside it. Leave the prior terrain continuous.
    for j in range(48):
        a = j*tau/48
        for d,k in ((RADIUS-.12,18),(RADIUS+.13,17)):
            assert hit(CX+cos(a)*d,CY+sin(a)*d)[1]==k,(j,k)

    def at(a,r,h):
        return (CX+cos(a)*r,CY+sin(a)*r,h)

    def curved(f,start,end,n,section,k):
        # A radial section supplied from low outside to high outside and
        # back down inside. Normals face out around the external curve.
        points = [at(start+(end-start)*i/n,r,h) for i in range(n+1) for r,h in section]
        m = len(section)
        faces = [(i,i+m,i+m+1,i+1) for i in range(n*m) if i%m!=m-1]
        f.add(points,faces,k)

    basin,shadow,seat,letter,hardware = [Form() for _ in range(5)]
    # Complete spill lip below the interrupted seat. A low sill on the
    # eastern quadrant permits an eye-level view over the lettering.
    curved(basin,0.,tau,224,[(9.375,91.482),(9.375,91.85),(9.365,91.877),
                             (9.34,91.888),(RADIUS,91.888),(RADIUS,91.71)],stone[2])
    curved(shadow,0.,tau,224,[(RADIUS-.004,91.851),(RADIUS-.004,91.881)],grey)
    for start,end,inside,outside,top in (
            (1.236,tau-.301,9.191,10.483,92.005),
            (.015,1.004,10.189,11.422,91.989)):
        parts = round((end-start)*outside/1.63)
        curved(shadow,start,end,parts*6,
               [(outside-.109,91.46),(outside-.109,91.769),(inside,91.769)],wet)
        for i in range(parts):
            a = start+(end-start)*i/parts
            b = start+(end-start)*(i+1)/parts
            curved(basin,a+.00038,b-.00038,6,
                   [(outside-.104,91.734),(outside-.012,91.786),
                    (outside,91.791),(outside,top-.011),(outside-.014,top),
                    (inside+.019,top),(inside,top-.014),(inside,91.765)],
                   rng.choice([coping,coping,stone[1],stone[2]]))
        for a,s in ((start,1),(end,-1)):
            pts = [at(a,r,h) for r,h in ((inside,91.64),(outside-.107,91.64),
                   (outside,91.789),(outside,top),(inside,top))]
            basin.add(pts[::s],[tuple(range(5))],coping)
        # The visible wood slats are radial. The last part of each seat
        # length remains bare stone, as seen from University Boulevard.
        start_wood = start+.314 if inside<10. else start
        end_wood = end-.264
        count = round((end_wood-start_wood)*outside/.156)
        for i in range(count):
            a = start_wood+(end_wood-start_wood)*(i+.5)/count
            width = (end_wood-start_wood)*(outside-.39)/count-.009
            seat.box(at(a,outside-.384,top+.039),(.821,width,.072),
                     pale if rng.random()>.104 else silver,Matrix.Rotation(a,3,'Z'))
            if i%3==0:
                for d in (.067,.69):
                    hardware.stem(at(a,outside-d,top+.074),at(a,outside-d,top+.078),
                                  .006,.006,copper,7)
    stats['seat_slats'] = len(seat.v)//8
    asset('Broken coping and spill edge',basin,solid=True)
    asset('Shadow reveal',shadow)
    asset('Radial seat boards',seat,.004)

    # Bake type onto each arc in the local tangent frame. The short title
    # faces south. The white freestanding letters face east over the pool.
    def letters(body,width,theta,radius,z,depth,tracking,key):
        font = bpy.data.curves.new('Fountain inscription','FONT')
        font.body = body
        font.align_x = font.align_y = 'CENTER'
        font.space_character = tracking
        font.resolution_u = 4
        font.extrude = depth
        ob = bpy.data.objects.new('Plaza lettering',font)
        col.objects.link(ob)
        try:
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            scale = width/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
            vertices = [at(theta+v.co.x*scale/radius,radius+v.co.z*scale,z+v.co.y*scale)
                        for v in me.vertices]
            letter.add(vertices,[tuple(f.vertices) for f in me.loop_triangles if f.area>1.e-9],key)
            bpy.data.meshes.remove(me)
        finally:
            bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.curves.remove(font)

    letters('MARTHA PIPER PLAZA',4.497,-pi/2,10.491,91.901,.021,2.12,dark)
    letters('THE UNIVERSITY OF BRITISH COLUMBIA',7.266,0.,7.783,LEVEL+.146,.039,1.42,enamel)
    curved(hardware,-.489,.489,63,[(7.806,LEVEL+.025),(7.806,LEVEL+.046),
                                 (7.756,LEVEL+.046),(7.756,LEVEL+.025)],zinc)
    for j in range(19):
        a = -.467+j*.934/18
        hardware.stem(at(a,7.781,LEVEL-.066),at(a,7.781,LEVEL+.074),.007,.007,zinc,7)
    asset('Plaza and university inscriptions',letter)

    # Small stepped, offset calm-water disc. The main body is level over
    # the TIN pool. A separate material keeps the eye quieter in both engines.
    water,eye,foam,mist = [Form() for _ in range(4)]
    def pool_finish(name,colour,strength,roughness):
        mat = bpy.data.materials['Garden | Pond'].copy()
        mat.name = 'Piper | '+name
        mat.diffuse_color = (*colour,1.)
        nodes = mat.node_tree.nodes
        bs = nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value = (*colour,1.)
        bs.inputs['Roughness'].default_value = roughness
        next(n for n in nodes if n.type=='BUMP').inputs['Strength'].default_value = strength
        return use(mat.name,1.28)

    water_mat = pool_finish('Water',(.012,.068,.103),.323,.112)
    calm_mat = pool_finish('Eye',(.019,.058,.066),.045,.078)
    spray = basic('Spray',(.55,.713,.746),.243)
    drop = basic('Drops',(.551,.72,.75),.14)
    for k,t in ((spray,.236),(drop,.516)):
        bs = gm.materials[k].node_tree.nodes.get('Principled BSDF')
        bs.inputs['IOR'].default_value = 1.333
        bs.inputs['Transmission Weight'].default_value = t

    def disc(f,x,y,r,z,n,k):
        f.add([(x,y,z)]+[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)],
              [(0,i+1,1+(i+1)%n) for i in range(n)],k)

    disc(water,CX,CY,RADIUS+.015,LEVEL,224,water_mat)
    u,v = CX+4.14,CY-1.53
    for r,R,z,Z,k in ((1.93,1.905,-.065,.068,dark),(1.905,1.764,.068,.109,copper),
                      (1.711,1.67,.109,.131,grey)):
        hardware.stem((u,v,LEVEL+z),(u,v,LEVEL+Z),r,R,k,80)
    disc(eye,u,v,1.661,LEVEL+.134,80,calm_mat)
    hardware.stem((u,v,LEVEL+.133),(u,v,LEVEL+.138),.423,.418,zinc,48)
    for j in range(17):
        a = -.302+(1.517*j)/16
        p = at(a,9.271,91.891)
        hardware.box(p,(.089,.217,.009),dark,Matrix.Rotation(a,3,'Z'))
        for s in (-1,1):
            hardware.box(at(a+.006*s,9.271,91.896),(.092,.006,.005),zinc,Matrix.Rotation(a,3,'Z'))
    asset('Basin water',water)
    asset('Offset reflecting disc',eye)
    asset('Fasteners, outlets and inner rim',hardware)

    # Aerial reference shows three incomplete arcs. Use a low active pulse.
    # Every octahedral drop occupies a physical ballistic trajectory. The
    # corresponding shader continues the identical arc at runtime.
    attrs,travel = [],[]
    for n,r,lo,hi,H in ((24,6.24,99,210,.64),(10,4.035,30,128,.738),(5,2.19,152,271,.843)):
        stats['jet_rings'].append(n)
        for i in range(n):
            a = radians(lo+(hi-lo)*i/(n-1))
            x,y,_ = at(a,r,LEVEL)
            h = H*rng.uniform(.82,1.134)
            rings = []
            for j in range(11):
                t = j/10.
                radius = .031+.055*(1.-t)**2+.015*sin(t*pi)
                for k in range(9):
                    theta = k*tau/9+t*.46
                    dr = radius*rng.uniform(.84,1.34)
                    rings.append((x+dr*cos(theta)+t*t*.029,y+dr*sin(theta),
                                  LEVEL-.009+t*h*rng.uniform(.973,1.031)))
            for j in range(10):
                for k in range(9):
                    q = j*9+k
                    w = j*9+(k+1)%9
                    foam.add([rings[q],rings[w],rings[w+9],rings[q+9]],[(0,1,2,3)],spray)
            # Spume around the foot of the jet sits just over the water.
            for j in range(21):
                theta = j*tau/21
                dr = rng.uniform(.073,.238)
                p = (x+dr*cos(theta),y+dr*sin(theta),LEVEL+.004)
                foam.stem(p,(p[0],p[1],p[2]+rng.uniform(.005,.023)),
                          rng.uniform(.017,.049),.012,spray,5)
            for _ in range(58):
                phase = rng.random()
                height = h*rng.uniform(.33,1.23)
                flight = 3600./round(3600./sqrt(8*height/9.81))
                theta = rng.uniform(0,tau)
                dist = rng.uniform(.102,.43)
                dx,dy = dist*cos(theta),dist*sin(theta)
                z = LEVEL-.024+4.905*flight**2*phase*(1.-phase)
                p = Vector((x+dx*phase,y+dy*phase,z))
                u = rng.uniform(.006,.017)
                v = u*(1.36+2.4*abs(phase-.5))
                mist.add([p+Vector(q) for q in ((u,0,0),(0,u,0),(-u,0,0),
                                                (0,-u,0),(0,0,v),(0,0,-v))],
                         [(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)],drop)
                attrs.extend([(phase,1.-flight)]*6)
                travel.extend([(.5+dx,.5-dy,0.,1.)]*6)
    stats['drops'] = len(travel)//6
    asset('Aerated jet cores',foam)
    me = asset('Ballistic droplets',mist).data
    indices = np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',indices)
    me.uv_layers.active.data.foreach_set('uv',np.asarray(attrs,'f')[indices].ravel())
    colour = me.color_attributes.new('Patina','FLOAT_COLOR','POINT')
    colour.data.foreach_set('color',np.asarray(travel,'f').ravel())
    me.update()

    # Irregular bond at the University Boulevard crossing. The actual rim
    # overhangs its own foundation. Tuck the street units under the inner
    # reveal, leaving the water feature and adjacent softscape uncovered.
    field = Form()
    def slab(x0,x1,y0,y1,k):
        pts = [(x0+.006,y0+.006),(x1-.006,y0+.006),
               (x1-.006,y1-.006),(x0+.006,y1-.006)]
        grade = [hit(*p) for p in pts]
        if any(index!=17 or norm<.933 for _,index,norm in grade):
            return
        avg = sum(z for z,_,_ in grade)*.25
        if abs(ground(.5*(x0+x1),.5*(y0+y1))-avg)>.008:
            return
        t = rng.uniform(.0107,.013)
        tops = [(x,y,g[0]+t) for (x,y),g in zip(pts,grade)]
        base = [(x+u*.003,y+v*.003,h-.005) for (x,y,h),(u,v)
                in zip(tops,[(-1,-1),(1,-1),(1,1),(-1,1)])]
        field.add(tops+base,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],k)
        stats['pavers'] += 1

    for west,east,low,high in [(-100.,-59.,-299.08,-261.57)]+[
            (w,e,b,t) for w,e in ((-124.,-100.),(-59.,-36.))
            for b,t in ((-292.88,-287.39),(-273.39,-267.42))]:
        courses = round((high-low)/.244)
        for row in range(courses):
            y0 = low+row*(high-low)/courses
            y1 = low+(row+1)*(high-low)/courses
            # The innermost point of the course bounds the chord cut.
            dy = max(y0-CY,CY-y1,0.)
            chord = sqrt(max(9.321**2-dy**2,0.))
            spans = [(west,east)]
            if chord and west<CX<east:
                spans = [(west,CX-chord),(CX+chord,east)]
            for u,v in spans:
                x = u
                while x<v-.001:
                    z = x+(rng.uniform(.22,.723) if x==u else
                           rng.choice([.305,.457,.457,.61,.61,.762,.915]))
                    if v-z<.18:
                        z = v
                    # Small patches of darkened or replaced aggregate.
                    bias = .094*sin(1.21*x+.97*y0)+.067*cos(2.11*x-.32*y0)
                    tone = rng.random()+bias
                    k = 0 if tone<.44 else 1 if tone<.81 else 2 if tone<.967 else 3 if tone<1.06 else 4
                    slab(x,z,y0,y1,stone[k])
                    x = z
    asset('University Boulevard paving',field)

    # Five concrete panels lead from University Boulevard to the foot of
    # the Scarfe stairs. Route 4173 has a central double rail and globe.
    sx,sy = -111.08,-300.54
    width,run = 3.14,.742
    field = Form()
    for i in range(5):
        a = sy+(-292.90-sy)*i/5
        b = sy+(-292.90-sy)*(i+1)/5
        for j in range(2):
            slab(sx+(j-1)*width*.5,sx+j*width*.5,a,b,cast if j!=i%4 else light)
    if field.v:
        asset('Scarfe walk',field)
    stair,nosing,rail = Form(),Form(),Form()
    levels = [ground(sx,sy,.012)]
    for i in range(6):
        y = sy-i*run
        top = max(ground(sx+j*width/12,y-run) for j in range(-6,7))+.016
        assert .058<top-levels[-1]<.206,(i,top,levels)
        levels.append(top)
        stair.box((sx,y-.5*run,top-.151),(width,run,.302),cast if i%3 else light)
        nosing.box((sx,y+.004,top-.039),(width-.018,.012,.067),stone[4])
        for j in range(3):
            nosing.box((sx,y-.057-.014*j,top+.001),(width-.025,.006,.003),wet)
        for dx in (-.53,.53):
            nosing.box((sx+dx,y-.5*run,top+.001),(.006,run-.018,.003),stone[3])
        stats['stairs'].append([sx,round(y-.5*run,4),round(top,4)])
    stats['max_riser_m'] = round(max(b-a for a,b in zip(levels,levels[1:])),4)
    stats['rise_m'] = round(levels[-1]-levels[0],4)
    asset('Scarfe stair flight',stair,solid=True)
    asset('Stair nosing, seams and wear',nosing)
    for s in (-1,1):
        x = sx+s*.133
        pts = []
        for i in (0,2,3,5):
            y = sy-i*run-.14
            h = levels[i+1]
            p = Vector((x,y,h+.913))
            rail.stem((x,y,h-.041),p,.022,.022,dark,12)
            rail.stem((x,y,h-.006),(x,y,h+.017),.069,.067,dark,16)
            for dx in (-.042,.042):
                for dy in (-.033,.033):
                    rail.stem((x+dx,y+dy,h+.013),(x+dx,y+dy,h+.028),.009,.009,zinc,6)
            pts.append(p)
        for a,b in zip(pts,pts[1:]):
            rail.stem(a,b,.025,.025,dark,12)
        for a,d in ((pts[0],1.),(pts[-1],-1.)):
            b = a+Vector((0,d*.316,0))
            c = b+Vector((0,d*.057,-.057))
            q = c-Vector((0,0,.185))
            for t,u in ((a,b),(b,c),(c,q),(q,a-Vector((0,0,.242)))):
                rail.stem(t,u,.025,.025,dark,12)
    box('Central handrails',(sx,sy-1.99,92.442),[.324,4.48,1.974])
    asset('Paired centre rails',rail)

    # GIS softscape 11425. The wall diverges at the top of the stairs.
    # A dark drip line, concrete cap, snap ties and weathered patches on
    # the garden face pick up the low sun.
    wall,planting,signs = Form(),Form(),Form()
    for x0,y0,x1,y1,h in ((-109.354,-305.879,-109.354,-302.699,92.702),
                          (-109.354,-302.699,-99.926,-298.475,92.493)):
        a = atan2(y1-y0,x1-x0)
        rot = Matrix.Rotation(a,3,'Z')
        mid = Vector(((x0+x1)*.5,(y0+y1)*.5,0.))
        length = sqrt((x1-x0)**2+(y1-y0)**2)
        def wp(x,y,z):
            return mid+rot@Vector((x,y,z))
        n = round(length/1.68)
        pitch = length/n
        for i in range(n):
            dx = (i+.5)*pitch-length*.5
            wall.box(wp(dx,0.,h-.635),(pitch-.006,.283,1.152),
                     cast if i%3 else coping,rot)
            wall.box(wp(dx,0.,h-.028),(pitch-.006,.334,.056),light,rot)
            wall.box(wp(dx,0.,h-.061),(pitch-.008,.313,.013),wet,rot)
            for ux in (-.32,.32):
                for dz in (-.181,-.71):
                    wall.stem(wp(dx+ux*pitch,.138,h+dz),wp(dx+ux*pitch,.146,h+dz),
                              .017,.018,stone[4],9)
        if x1!=x0:
            for i in range(46):
                x = (i+.55)*length/46-length*.5
                w = .37+.08*sin(x*1.57)
                planting.crown(wp(x,-.593,h+.076),(.346,w,.409),leaf,rng,2)
                for j in range(8):
                    p = wp(x+rng.uniform(-.154,.154),rng.uniform(-.415,-.281),
                           h+rng.uniform(-.129,.398))
                    planting.crown(p,(.116,.138,.142),rng.choice([leaf,leaf,fresh]),rng,1)
        box('Scarfe wall',wp(0,0,h-.615),[length,.299,1.23],a)
    asset('Scarfe garden wall',wall,.002)
    asset('Clipped hedge',planting)
    # Thin blue and silver blade, set back from the stair approach. The
    # panel content could not be read in the reference. Leave it blank.
    x,y = -101.943,-298.714
    z = ground(x,y)
    signs.box((x,y,z+1.135),(.586,.139,2.342),blue)
    for dx in (-.302,.302):
        signs.box((x+dx,y,z+1.13),(.022,.155,2.359),alloy)
    signs.box((x,y,z+.108),(.647,.212,.235),dark)
    signs.box((x,y+.074,z+1.255),(.526,.012,.924),enamel)
    signs.box((x,y+.076,z+1.915),(.526,.011,.024),enamel)
    box('Direction blade',(x,y,z+1.151),[.622,.161,2.35])
    asset('Blue directory',signs,.003)

    lamps,casings = Form(),Form()
    x,y = sx,-305.015
    z = ground(x,y)
    for a,b,r,R,k in ((-.119,.145,.125,.125,dark),(.145,.321,.125,.089,dark),
                      (.315,3.565,.08,.057,dark),(3.56,3.691,.061,.164,dark)):
        lamps.stem((x,y,z+a),(x,y,z+b),r,R,k,18)
    for i in range(13):
        a,b = pi*(i+1)/15,pi*(i+2)/15
        lamps.stem((x,y,z+3.919-.316*cos(a)),(x,y,z+3.919-.316*cos(b)),
                   .316*sin(a),.316*sin(b),opal,20)
    box('Scarfe globe',(x,y,z+1.79),[.206,.206,3.73])
    for x in (-97.862,-59.981):
        for y in (-294.986,-265.411):
            z = ground(x,y)
            if hit(x,y)[1]!=17:
                continue
            for a,b,r,R,k in ((-.137,.041,.201,.201,cast),(.041,.141,.135,.135,dark),
                              (.14,.368,.135,.083,dark),(.365,4.771,.081,.044,dark),
                              (4.766,4.871,.061,.17,dark),(4.87,4.959,.166,.375,opal),
                              (4.96,5.023,.404,.399,dark),(5.023,5.09,.399,.119,dark)):
                lamps.stem((x,y,z+a),(x,y,z+b),r,R,k,20)
            for i in range(4):
                a = tau*(i+.5)/4
                u,v = x+.113*cos(a),y+.113*sin(a)
                lamps.stem((u,v,z+.141),(u,v,z+.162),.017,.017,zinc,6)
            box('Plaza light',(x,y,z+2.441),[.187,.187,4.984])
            stats.setdefault('plaza_lights',[]).append([x,y])
    asset('Plaza luminaires and Scarfe globe',lamps)
    # Dark metal inspection lid and the four small neighbouring covers.
    for u,v,d in ((-66.274,-281.82,.693),(-65.423,-281.728,.151),
                  (-65.423,-281.351,.151),(-65.423,-280.974,.151),(-65.423,-280.597,.151)):
        z = ground(u,v,.021)
        casings.box((u,v,z-.011),(d,d,.022),wet)
        casings.box((u,v,z+.002),(d-.036,d-.036,.007),dark)
        if d>.32:
            for i in range(11):
                for j in range(11):
                    rot = Matrix.Rotation(.728*(-1)**(i+j),3,'Z')
                    casings.box((u+.054*(i-5),v+.054*(j-5),z+.007),(.041,.006,.004),zinc,rot)
    asset('Inspection covers',casings)

    for name,eye,aim,lens in (
            ('PiperFront',(CX,-297.84),(CX,-290.64,91.90),21.1),
            ('PiperEast',(-60.8,-280.34),(-69.55,-280.18,91.82),22.4),
            ('ScarfeSteps',(-111.95,-292.55),(-111.08,-302.5,92.097),25.0)):
        assert name not in scene.objects
        camera(col,name,(*eye,ground(*eye,1.64)),aim,lens).parent = frame
    bpy.context.view_layer.update()
    stats['meshes'] = sum(ob.type=='MESH' for ob in col.objects)
    stats['colliders'] = sum('collider' in ob for ob in col.objects)
    return stats
