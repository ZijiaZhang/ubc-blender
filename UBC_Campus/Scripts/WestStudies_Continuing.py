"""2121 West Mall. Continuing Studies Building and English Language Institute.

Retire BLD_CSB and CSB | Campus envelope. Coordinates in the rotated Garden
frame, with the western court open to the north. Exterior geometry only.
See Documentation/Research/WestStudies_Continuing.md.
"""
from math import atan2, cos, sin, tau
import random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span


VIEWS = ('ContinuingFront','ContinuingCourt')
SCANS = {
    'Continuing | '+name: ('Architecture/'+slug+'_base.jpg',list(rgb))
    for slug,colours in [
        ('concrete_wall_007',{'Linen':(1.39,1.292,1.288),'Oyster':(1.52,1.454,1.433),
                              'Silver grey':(1.267,1.245,1.294),'Chalk':(1.664,1.673,1.72),
                              'Pointing':(.564,.541,.522),'Base course':(.887,.911,.946),
                              'Pave':(1.006,1.012,1.053),'Steel grey':(.548,.557,.596),
                              'Membrane':(.51,.548,.59),'Smooth':(1.284,1.28,1.251)}),
        ('fine_grained_wood',{'Glulam':(3.242,1.773,.858),'Weathered oak':(2.221,1.658,1.135)})
    ] for name,rgb in colours.items()
}
POINTS = [
    (-284.760,-331.852),(-284.761,-333.876),(-282.585,-333.879),(-282.582,-332.133),
    (-270.946,-332.148),(-270.967,-348.504),(-272.118,-348.502),(-272.144,-369.468),
    (-291.906,-369.484),(-291.895,-360.965),(-324.612,-360.924),(-324.599,-349.924),
    (-322.908,-349.926),(-322.906,-348.137),(-328.716,-348.129),(-328.686,-324.736),
    (-317.929,-324.750),(-317.934,-328.832),(-314.822,-328.836),(-314.841,-343.976),
    (-312.426,-343.979),(-312.423,-342.051),(-305.911,-342.059),(-305.912,-343.824),
    (-302.631,-343.828),(-302.612,-328.856),(-299.434,-328.860),(-299.425,-321.878),
    (-288.820,-321.892),(-288.833,-331.847)]
DOORS = {163:(-291.15427,-361.95030),246:(-305.08141,-343.86769),
         247:(-323.67475,-349.01337),498:(-274.24967,-339.47720)}


def volume(form,clockwise,z0,z1,mat):
    """Closed exterior slice with horizontal or inclined planar caps."""
    points = clockwise[::-1]
    n = len(points)
    vs = [(x,y,z(x,y) if callable(z) else z) for z in (z0,z1) for x,y in points]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    form.add(vs,faces,mat)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    shell, = [o for o in scene.objects if o.name.startswith('BLD_CSB_')]
    assert shell['uid']=='VBL10083'
    p = [Vector(q) for q in POINTS]
    col = group(scene,'West | Continuing Studies and the English Language Institute','ContinuingMall')
    col['source'] = 'UBC VBL10083, UBC ELI, Destination Vancouver, Ryugaku, aerial and HRDEM'
    tin = Grade(scene)
    rng = random.Random(10083)
    hull,roof,veneer,glass,frames,trim,posts,soffit,metal,site,props,greens = [
        Form() for _ in range(12)]
    metrics = dict(bricks=0,windows=0,glass_lights=0,cycles=0,paving=0)
    entrances = {}

    def grade(x,y):
        return tin(*(world@Vector((x,y,0))).xy)

    def wall(i):
        return span(p[(i+1)%len(p)],p[i])

    def collider(label,pt,size,rot=None):
        o = bpy.data.objects.new('Continuing | '+label,None)
        col.objects.link(o)
        o.parent = frame
        o.location = pt
        o.empty_display_size = .026
        o['collider'] = 'box'
        o['size_m'] = list(size)
        if rot is not None:
            o.rotation_euler = rot.to_euler()

    def use(name,tile=1.):
        key = 'continuing_'+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def tint(name):
        label = 'Continuing | '+name
        source,rgb = SCANS[label]
        wood = 'wood' in source
        mat = bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
        mat.name = label
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1)
        return use(label,2.192 if wood else 3.466)

    def finish(name,rgb,rough=.421,metal=.075):
        key = 'continuing_'+name
        gm.basic(key,rgb,rough,metal,'Continuing | '+name)
        return key

    brick = [tint(n) for n in ('Linen','Oyster','Silver grey')]
    chalk,joint,base,pave,grey,membrane,smooth,wood,oak = [tint(n) for n in
        ('Chalk','Pointing','Base course','Pave','Steel grey','Membrane','Smooth','Glulam','Weathered oak')]
    metalwork = use('Garden | Aluminium')
    dark = use('Garden | Slate')
    shadow = use('IBLC | Shadow')
    panes = [use('Street | Reflected daylight '+str(j)) for j in range(5)]
    silver = finish('Powder coat',(.563,.594,.618),.331,.513)
    white = finish('Enamel',(.767,.767,.732),.354)
    red = finish('Crimson panels',(.342,.042,.059),.381,.196)
    scarlet = finish('News red',(.622,.041,.019),.385,.111)
    navy = finish('Campus plaque',(.012,.028,.096),.372)
    green = finish('Roof frieze',(.068,.118,.094),.451,.153)
    opal = finish('Blue green glass',(.076,.16,.159),.256,.273)
    colour = [finish('Paint '+str(i),rgb) for i,rgb in enumerate(
        [(.035,.264,.247),(.061,.174,.363),(.088,.232,.185),(.159,.051,.149)])]
    shrubs = [finish('Leaf '+str(i),rgb,.826,.019) for i,rgb in enumerate(
        [(.057,.097,.032),(.091,.163,.022),(.043,.124,.021),(.117,.187,.023)])]
    violet = finish('Violet flowers',(.263,.094,.378),.761)

    def beam(f,pt,end,width,height,mat):
        a,b = Vector(pt),Vector(end)
        f.box((a+b)*.5,(width,height,(b-a).length),mat,(b-a).to_track_quat('Z','Y').to_matrix())

    # The low central spine slopes to the court. East and west wings rise
    # toward the outside edges. Roof heights are taken from DSM profiles.
    def east_z(x,y):
        return 96.446+(x+272.119)*.217
    def west_z(x,y):
        return 92.367-(x+328.706)*.222
    def middle_z(x,y):
        return 89.839+(x+302.621)*.215
    def spine_z(x,y):
        return 89.148-(y+343.974)*.184
    def hub_z(x,y):
        return 93.885+(x+286.187)*.151
    west = [*p[14:20],(-314.841,-348.145)]
    middle = [*p[24:30],(-288.837,-343.842)]
    spine = [p[9],p[10],p[11],(-322.908,-349.926),p[13],(-314.841,-348.145),
             p[19],p[20],p[21],p[22],p[23],p[24],(-291.896,-343.833)]
    east = [*p[6:10],(-291.913,-348.467)]
    hub = [p[29],p[0],p[1],p[2],(-282.607,-348.487),(-291.913,-348.467),
           (-291.896,-343.833),(-288.837,-343.842)]
    # Recess the west exit into the re-entrant corner by the lower wing.
    west_step = [p[11],(-324.602,-349.817),(-323.536,-349.818),
                 (-323.531,-348.127),p[13]]
    spine = spine[:2]+west_step+spine[5:]
    # The southwest service exit is inset below the classroom above.
    east_wall = wall(8)
    t = (Vector(DOORS[163])-east_wall.start).dot(east_wall.axis)
    inset = [east_wall.p(d,t+u,0).xy for d,u in [(0,.786),(-.865,.786),(-.865,-.786),(0,-.786)]]
    for name,outline,h in [('west',west,west_z),('central',middle,middle_z),
                           ('street',east,east_z),('spine',spine,spine_z),('hub',hub,hub_z)]:
        if name=='street':
            volume(hull,[*east[:3],*inset,*east[3:]],79.981,85.517,brick[0])
            volume(hull,east,85.517,lambda x,y:h(x,y)-.392,brick[0])
        else:
            volume(hull,outline,79.981,lambda x,y:h(x,y)-.392,red if name=='hub' else brick[0])
        volume(roof,outline,lambda x,y:h(x,y)-.399,h,membrane)
        for i,q in enumerate(outline):
            r = outline[(i+1)%len(outline)]
            w = span(r,q)
            if w.span<.25:
                continue
            z0,z1 = h(*r),h(*q)
            tilt = w.rot@Matrix.Rotation(atan2(z1-z0,w.span),3,'X')
            length = (w.span**2+(z1-z0)**2)**.5
            for d,dz,depth,height,mat in [(.067,-.496,.161,.759,green),
                                          (.268,-.113,.783,.219,white),
                                          (.574,-.042,.176,.173,silver)]:
                roof.box(w.p(d,w.span*.5,(z0+z1)*.5+dz),(depth,length+.089,height),mat,tilt)

    # Tall ventilated crown behind the red wall, above the entrance.
    for x,y,dx,dy in [(-289.415,-345.803,8.206,5.681)]:
        roof.box((x,y,94.139),(dx-.263,dy-.251,1.894),grey)
        for k in range(18):
            for sign in (-1,1):
                roof.box((x+sign*dx*.5,y,93.663+k*.149),(.091,dy,.058),white)
                roof.box((x,y+sign*dy*.5,93.661+k*.149),(dx,.09,.055),white)
        for sign in (-1,1):
            for u in np.linspace(x-dx*.5,x+dx*.5,6):
                roof.box((u,y+sign*dy*.5,94.921),(.091,.097,2.721),silver)
            for u in np.linspace(y-dy*.5,y+dy*.5,4):
                roof.box((x+sign*dx*.5,u,94.919),(.097,.09,2.708),silver)
            beam(roof,(x+sign*dx*.5,y-dy*.5,93.729),
                 (x+sign*dx*.5,y+dy*.5,96.132),.077,.064,white)
        roof.box((x,y,96.308),(dx+.194,dy+.202,.139),silver)

    def grid(w,l,r,lo,hi,n,m,d=.116,opening=False):
        mid,z = (l+r)*.5,(lo+hi)*.5
        w.box(frames,d-.039,mid,z,.093,r-l+.101,hi-lo+.104,shadow)
        for j in range(n):
            a,b = l+(r-l)*j/n,l+(r-l)*(j+1)/n
            mat = rng.choice(panes[:3]+[opal])
            for k in range(m):
                z0,z1 = lo+(hi-lo)*k/m,lo+(hi-lo)*(k+1)/m
                if opening and k==0 and j==0:
                    rot = w.rot@Matrix.Rotation(-.201,3,'Y')
                    q = w.p(d+.014,(a+b)*.5,z1)+rot@Vector((0,0,(z0-z1)*.5))
                    glass.box(q,(.029,b-a-.044,z1-z0-.022),mat,rot)
                    frames.box(q+rot@Vector((.012,0,(z0-z1)*.5)),(.042,b-a,.057),silver,rot)
                else:
                    w.sheet(glass,d+.029,a,b,z0,z1,mat)
                metrics['glass_lights'] += 1
        for i in range(n+1):
            w.box(frames,d+.081,l+(r-l)*i/n,z,.096,.057 if i in (0,n) else .042,hi-lo+.081,silver)
        for i in range(m+1):
            w.box(frames,d+.082,mid,lo+(hi-lo)*i/m,.112,r-l+.091,.056,silver)
        w.box(trim,d+.09,mid,lo-.059,.228,r-l+.157,.071,chalk)
        metrics['windows'] += 1

    def door(w,num,d=.128):
        ref = Vector(DOORS[num])
        v = (ref-w.start).dot(w.axis)
        xy = w.p(d,v,0).xy
        z = grade(*w.p(d+.193,v,0).xy)+.017
        entrances[str(num)] = [round(t,4) for t in (*xy,z)]
        double = num==498
        width = 1.971 if double else 1.056
        w.box(trim,d-.03,v,z+1.264,.116,width+.207,2.579,shadow)
        for j in range(2 if double else 1):
            step = width*.5 if double else width
            u = v-width*.5+step*(j+.5)
            w.sheet(glass,d+.041,u-step*.5,u+step*.5,z+.04,z+2.417,panes[0] if double else green)
            for s in (-1,1):
                w.box(frames,d+.077,u+s*(step*.5-.033),z+1.249,.121,.065,2.454,white)
            for t,ht in [(.126,.201),(2.412,.122)]:
                w.box(frames,d+.079,u,z+t,.125,step-.089,ht,white)
            x = u+(1 if j==0 else -1)*(step*.5-.114)
            for dz in (.808,1.211):
                metal.stem(w.p(d+.128,x,z+dz),w.p(d+.213,x,z+dz),.016,.016,metalwork,8)
            metal.stem(w.p(d+.213,x,z+.784),w.p(d+.213,x,z+1.237),.017,.017,metalwork,10)
        w.box(frames,d+.112,v,z+2.514,.205,width+.139,.092,silver)
        w.box(metal,d+.129,v,z+.019,.221,width+.109,.056,metalwork)
        return v,z
    door(span(inset[2],inset[1]),163)
    door(wall(23),246,.057)
    door(span(west_step[3],west_step[2]),247,.143)

    # East wall is visible at arm's length. Individually laid pale stretcher
    # courses with staggered joints stop at the reveals and concrete base.
    street = wall(6)
    opening_rects = []
    for j in range(6):
        mid = 1.736+3.421*j
        for low,high,width in [(86.511,88.224,1.581),(90.427,94.061,1.267)]:
            l,r = mid-width*.5,mid+width*.5
            opening_rects.append((l-.092,r+.092,low-.093,high+.099))
            grid(street,l,r,low,high,2,3 if high>90 else 1,.065,
                 opening=high>90 and j in (1,3,4))
            for v in (l-.091,r+.091):
                street.box(trim,.142,v,(low+high)*.5,.177,.079,high-low+.083,brick[1])
            street.box(trim,.141,mid,high+.079,.164,width+.184,.069,brick[1])
    street.box(veneer,.029,street.span*.5,90.671,.089,street.span,9.938,joint)
    street.box(trim,.111,street.span*.5,85.63,.196,street.span,1.194,base)
    for k in range(84):
        z = 86.199+k*.111
        start = -.173 if k%2 else 0.
        while start<street.span-.018:
            l,r = max(0.,start),min(street.span,start+.346)
            for a,b,z0,z1 in opening_rects:
                if z0<z<z1 and l<b and r>a:
                    if l<a:
                        r = a
                    elif r>b:
                        l = b
                    else:
                        r = l
            if r-l>.037:
                street.box(veneer,.126,(r+l)*.5,z,.107+rng.uniform(-.008,.006),r-l-.009,
                           .101,rng.choice([*brick,brick[0],brick[1]]))
                metrics['bricks'] += 1
            start += .346
    street.box(trim,.145,street.span*.5,95.574,.207,street.span,.256,green)

    # Western court, service side and return walls. Follow the slope on
    # each block rather than projecting a constant 11.7 m to every point.
    for idx,n,top in [(7,5,east_z),(9,9,spine_z),(10,3,spine_z),(14,6,west_z),
                      (15,3,west_z),(18,4,west_z),(24,4,middle_z),(27,3,middle_z),
                      (28,3,middle_z)]:
        w = wall(idx)
        for j in range(n):
            mid = w.span*(j+.5)/n
            x,y = w.p(.142,mid,0).xy
            z = grade(x,y)
            end = top(x,y)-1.303
            width = min(1.962,.584*w.span/n)
            if end-z>5.893:
                grid(w,mid-width*.5,mid+width*.5,z+1.062,z+2.591,2,1)
                grid(w,mid-width*.41,mid+width*.41,end-2.363,end,2,2,opening=j%4==2)
            elif end-z>3.203:
                grid(w,mid-width*.5,mid+width*.5,z+1.123,end-.147,2,2)
            w.box(trim,.047,mid,z-.227,.124,w.span/n-.015,1.531,base)
        for u in (.222,w.span-.232):
            x,y = w.p(.096,u,0).xy
            z,h = grade(x,y),top(x,y)
            metal.stem(w.p(.138,u,z+.114),w.p(.138,u,h-.199),.052,.052,metalwork,10)
            for t in np.arange(z+.267,h-.317,1.941):
                w.box(metal,.099,u,t,.093,.157,.051,dark)

    # Entry glass is 3.29 m inside the front edge of the GIS canopy.
    lower = [p[2],(-274.377,-333.887),(-274.39,-348.49),(-282.609,-348.483)]
    volume(hull,lower,83.74,91.163,shadow)
    portal = span(lower[2],lower[1])
    u,z = door(portal,498,.137)
    grid(portal,.087,u-1.084,85.891,91.052,5,2,.095)
    grid(portal,u+1.084,portal.span-.079,85.891,91.052,3,2,.095)
    grid(portal,u-1.014,u+1.014,z+2.571,91.049,2,1,.083)
    north = span(lower[1],lower[0])
    grid(north,.083,north.span-.059,85.851,91.057,5,2,.089)
    # White entry frame, red rear panel and glass stair return.
    behind = span((-282.589,-348.431),p[2])
    for j in range(9):
        behind.box(trim,.116,(j+.5)*behind.span/9,92.266,.167,behind.span/9-.009,2.355,red)
    grid(wall(29),.224,wall(29).span-.18,85.279,92.351,3,4,.11)
    for i in range(2):
        grid(wall(i),.096,wall(i).span-.093,85.471,92.467,1,4,.096)
    canopy = [p[3],p[4],p[5],(-282.607,-348.487)]
    volume(soffit,canopy,91.153,91.518,white)
    for j in range(4):
        w = span(canopy[(j+1)%4],canopy[j])
        w.box(soffit,.059,w.span*.5,91.448,.163,w.span+.114,.191,silver)
        w.box(soffit,.076,w.span*.5,91.268,.127,w.span+.051,.173,white)
    for j,(l,r) in enumerate([(-345.671,-344.102),(-342.587,-339.487),(-337.613,-335.754),(-334.951,-333.692)]):
        soffit.add([(-274.489,l,91.142),(-274.481,r,91.142),(-271.293,r+.381,91.142),
                    (-271.326,l+.437,91.142)],[(0,1,2,3)],colour[j])
    for y in (-347.645,-342.92,-337.948,-332.919):
        x = -271.718
        z = grade(x,y)
        a,b = Vector((x,y,z+.259)),Vector((x-.156,y-.519,91.19))
        posts.stem(a,b,.123,.154,wood,16)
        posts.stem(a-Vector((0,0,.283)),a,.094,.094,metalwork,13)
        posts.stem(b.lerp(a,.042),b,.167,.166,metalwork,14)
        collider('Splayed post',(a+b)*.5,(.269,.269,(a-b).length+.294),
                 (b-a).to_track_quat('Z','Y').to_matrix())

    # ELI photographs show cycle stands at both ends of the portico and a
    # timber bench with a lattice back. No people or classroom interiors.
    def bench(x,y,width=2.039):
        z = grade(x,y)
        for i in range(6):
            props.box((x-.222+i*.089,y,z+.487),(.076,width,.039),oak)
        for s in (-1,1):
            yy = y+s*(width*.5-.092)
            props.box((x,yy,z+.315),(.621,.081,.113),wood)
            for a in (-1,1):
                props.box((x+a*.246,yy,z+.367),(.081,.074,.814),oak)
            props.box((x,yy,z+.776),(.624,.075,.071),oak)
        for h in (.547,1.009):
            props.box((x-.239,y,z+h),(.071,width,.068),oak)
        for i in range(4):
            a = y-width*.5+.061+i*(width-.122)/4
            b = a+(width-.122)/4
            for s in (1,-1):
                beam(props,(x-.238,a,z+(.556 if s==1 else .986)),
                     (x-.238,b,z+(.986 if s==1 else .556)),.042,.043,oak)
        collider('Oak bench',(x,y,z+.466),(.614,width,1.03))
    bench(-273.208,-335.444)
    bench(-273.592,-327.841,2.317)
    for x,y in [(-273.147,-341.897),(-277.212,-332.823)]:
        z = grade(x,y)
        props.stem((x,y,z-.04),(x,y,z+.907),.274,.278,dark,20)
        props.stem((x,y,z+.867),(x,y,z+.974),.319,.292,metalwork,20)
        props.stem((x,y,z+.976),(x,y,z+.997),.208,.187,shadow,20)
        for j in range(24):
            q = Vector((x+.283*cos(j*tau/24),y+.283*sin(j*tau/24),z+.082))
            props.stem(q,q+Vector((0,0,.778)),.011,.011,metalwork,5)
        collider('Litter bin',(x,y,z+.466),(.568,.573,1.002))
    x,y = -273.158,-337.147
    z = grade(x,y)
    props.box((x,y,z+.556),(.436,.462,1.083),scarlet)
    props.box((x+.218,y,z+.806),(.029,.378,.297),dark)
    props.box((x+.233,y,z+.443),(.032,.321,.187),white)
    props.box((x+.013,y,z+1.121),(.521,.491,.103),scarlet,Matrix.Rotation(.24,3,'Y'))
    collider('News box',(x,y,z+.561),(.448,.491,1.188))

    def cycle(x,y,mat):
        angle = rng.uniform(-.293,.293)
        rot = Matrix.Rotation(angle,3,'Z')
        z = grade(x,y)
        def pt(a,b,c):
            return Vector((x,y,z))+rot@Vector((a,b,c))
        for a in (-.518,.518):
            ring = [pt(a+.336*cos(i*tau/24),0,.347+.336*sin(i*tau/24)) for i in range(24)]
            for i in range(24):
                props.stem(ring[i],ring[(i+1)%24],.019,.019,dark,7)
                if i%2==0:
                    props.stem(pt(a,0,.347),ring[i],.003,.003,metalwork,4)
        crank,saddle,head = pt(-.128,0,.337),pt(-.224,0,.847),pt(.354,0,.828)
        for a,b in [(crank,saddle),(saddle,head),(crank,head),(pt(-.518,0,.347),saddle),
                    (pt(-.518,0,.347),crank),(pt(.518,0,.347),head),(head,pt(.33,0,1.013))]:
            props.stem(a,b,.021,.021,mat,7)
        props.box(pt(-.233,0,.876),(.243,.131,.058),dark,rot)
        props.stem(pt(.328,-.269,1.019),pt(.328,.269,1.019),.016,.016,dark,8)
        metrics['cycles'] += 1

    for i in range(8):
        x,y = -273.004,-347.942+i*.623
        z = grade(x,y)
        pts = [(x-.359,y,z-.061)]
        pts.extend((x-.359*cos(j*tau/20),y,z+.424+.359*sin(j*tau/20)) for j in range(11))
        pts.append((x+.359,y,z-.061))
        for a,b in zip(pts,pts[1:]):
            metal.stem(a,b,.024,.024,metalwork,8)
        if i not in (1,5):
            cycle(x,y+.127,rng.choice([navy,dark,silver,red,green]))
        collider('Cycle stand',(x,y,z+.426),(1.719,.536,.998))

    def letters(w,txt,d,u,z,width,mat=white):
        font = bpy.data.curves.new('ELI temporary','FONT')
        font.body = txt
        font.align_x = font.align_y = 'CENTER'
        font.resolution_u = 4
        font.extrude = .012
        tmp = bpy.data.objects.new('Temporary ELI address',font)
        col.objects.link(tmp)
        try:
            mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(tmp,do_unlink=True)
            bpy.data.curves.remove(font)
        scale = width/(max(v.co.x for v in mesh.vertices)-min(v.co.x for v in mesh.vertices))
        pts = [(v.co.z*scale,v.co.x*scale,v.co.y*scale) for v in mesh.vertices]
        faces = [tuple(f.vertices) for f in mesh.loop_triangles if f.area*scale**2>1.e-11]
        mesh.clear_geometry()
        mesh.from_pydata(pts,[],faces)
        mesh.update()
        mesh.materials.append(gm.materials[mat])
        obj = bpy.data.objects.new('Continuing | '+txt,mesh)
        col.objects.link(obj)
        obj.parent = frame
        obj.location = w.p(d,u,z)
        obj.rotation_euler = w.rot.to_euler()

    sign = span((-270.724,-351.044),(-270.724,-349.262))
    z = grade(*sign.p(0,.89,0).xy)
    sign.box(props,0,.891,z+.956,.117,1.774,.923,navy)
    for u in (.047,1.733):
        sign.box(props,0,u,z+.67,.098,.073,1.577,white)
    for line,h,width in [('Continuing Studies',1.233,1.396),('English Language Institute',.919,1.512),
                         ('2121 West Mall',.659,.923)]:
        letters(sign,line,.065,.891,z+h,width)
    collider('Wayfinding',sign.p(0,.891,z+.727),(.122,1.791,1.542),sign.rot)
    street.box(props,.229,street.span-.432,87.812,.093,.604,.491,dark)
    letters(street,'2121',.281,street.span-.432,87.877,.491)
    letters(street,'West Mall',.281,street.span-.432,87.692,.42)

    def field(l,r,a,b,n,m,strip=False):
        for i in range(n):
            x0,x1 = l+(r-l)*i/n+.004,r-(r-l)*(n-i-1)/n-.004
            for j in range(m):
                y0,y1 = a+(b-a)*j/m+.004,a+(b-a)*(j+1)/m-.004
                vs = [(x,y,grade(x,y)+.018) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
                site.add(vs+[(x,y,z-.059) for x,y,z in vs],
                         [(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                         grey if strip and i in (1,4,8,12) else rng.choice([base,pave,pave,smooth]))
                metrics['paving'] += 1
    field(-274.299,-266.713,-348.438,-333.894,14,16,True)
    field(-282.571,-266.713,-333.886,-332.146,14,2)
    field(-269.177,-266.735,-366.384,-348.457,3,16)
    field(-269.359,-266.737,-332.143,-321.961,3,10)
    field(-307.824,-302.657,-342.023,-337.79,5,4)
    field(-312.714,-307.824,-335.912,-330.773,5,5)
    for k in range(143):
        x,y = rng.uniform(-271.875,-269.713),rng.uniform(-366.179,-348.808)
        z = grade(x,y)
        h = rng.uniform(.138,.466)
        for j in range(8):
            a = tau*rng.random()
            q = Vector((x,y,z-.029))
            d = Vector((cos(a)*.201,sin(a)*.201,h*rng.uniform(.572,1.218)))
            s = Vector((-sin(a),cos(a),.108))*.084
            greens.add([q,q+d*.519-s,q+d,q+d*.579+s],[(0,1,2),(0,2,3)],rng.choice(shrubs))
        if k%3==0:
            greens.crown((x,y,z+h),(.078,.081,.053),violet,rng,1)
    for k in range(69):
        x,y = rng.uniform(-312.197,-308.199),rng.uniform(-341.739,-337.984)
        z = grade(x,y)
        for j in range(23):
            a = tau*rng.random()
            q = Vector((x,y,z-.056))
            d = Vector((.284*cos(a),.28*sin(a),rng.uniform(.212,.694)))
            s = Vector((-.076*sin(a),.076*cos(a),.036))
            greens.add([q,q+d*.54-s,q+d,q+d*.548+s],[(0,1,2),(0,2,3)],rng.choice(shrubs))

    for f,title in [(hull,'Court and street wings'),(roof,'Inclined roofs and screens'),
                    (veneer,'Pale brick'),(glass,'Window panes'),(frames,'Frames and doors'),
                    (trim,'Returns'),(posts,'Splayed timber'),(soffit,'Colour canopy'),
                    (metal,'Metalwork'),(site,'Paths'),(props,'Street furniture'),(greens,'Beds')]:
        ob = gm.asset(col,'Continuing | '+title,f,origin=np.mean(f.v,axis=0))
        ob.parent = frame
        if f is hull:
            ob['collider'] = 'mesh'
    for name,x,y,target,lens in [
        (VIEWS[0],-258.529,-335.083,(-273.731,-340.816,89.331),20.874),
        (VIEWS[1],-308.056,-326.092,(-309.124,-343.343,86.027),20.053)]:
        camera(col,name,(x,y,grade(x,y)+1.642),target,lens).parent = frame
    return dict(uid='VBL10083',source_points=len(p),cameras=list(VIEWS),doors=entrances,
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**metrics)
