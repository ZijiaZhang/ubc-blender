"""VBL10086 at Main Mall. Grating, west paving edge and public threshold.

The version builder retires two BeatyMall visual objects only.
BETY | Lantern · roof lip and drip groove
BETY | Beaty Biodiversity Museum
Keep the uppercase header over the door and the AERL shelter.
"""
from math import cos, sin, tau
import bpy
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, Form, scan_table


MODULE='BeatyEntryDetail'
VIEWS=('BeatyThreshold','BeatyScreen')
SCANS=scan_table('Beaty entry')
# Starting at the north-west corner of VSBL10137. Each long side retains
# 36 pressure-plate bays and 10 square piers in the BeatyMall collection.
RING=((-48.880,-469.780),(-49.000,-525.163),(-35.634,-525.148),(-35.662,-469.792))


def surfaces(s):
    s.edge=s.basic('Slate edge',(.133,.148,.147),.386,.594)
    s.zinc=s.basic('Natural zinc',(.444,.462,.446),.428,.485)
    s.shadow=s.basic('Glass gaskets',(.012,.014,.012),.769)
    s.crown=s.basic('Bronze grey folds',(.166,.204,.231),.312,.557)
    s.quartz=[s.basic('Washed gravel '+str(i),(.17*t,.151*t,.121*t),.853)
              for i,t in enumerate((.248,.525,.871,1.133,1.792,2.456))]


def shade(s,w,west):
    # Horizontal open grids, the returns and an exposed dark fascia.
    # Retained 100.013 m narrow reveal strips fit in the transverse frames.
    carrier=1.209 if west else .562
    end=2.659 if west else 2.211
    t=w.length
    pitch=t/36
    for d,z,depth,h,k in ((.258,100.213,.259,.503,s.edge),
                         (.378,100.161,.038,.264,s.al),
                         (.372,100.019,.065,.041,s.black),
                         (end-.021,100.137,.058,.256,s.edge),
                         (end-.053,100.272,.123,.032,s.zinc),
                         (end-.048,100.013,.096,.019,s.rail),
                         (end-.063,99.996,.013,.023,s.edge)):
        w.box(s.support,d,t/2,z,depth,t+.092,h,k)
    for i in range(10):
        u=.295+(t-.59)*i/9
        w.box(s.support,carrier,u,100.026,.458,.459,.071,s.stone)
        w.box(s.support,carrier,u,100.081,.351,.362,.048,s.rail)
        w.box(s.support,(end+.233)/2,u,100.118,end-.233,.165,.087,s.zinc)
        for sign in (-1,1):
            for off in (-.122,.122):
                a=carrier+sign*.119
                s.support.stem(w.p(a,u+off,100.099),w.p(a,u+off,100.127),.024,.024,s.al,6)
    for i in range(37):
        u=i*pitch
        for height,h,b,k in ((100.018,.028,.081,s.zinc),(100.123,.185,.024,s.rail),
                             (100.219,.019,.064,s.al)):
            w.box(s.support,(end+.081)*.5,u,height,end-.081,b,h,k)
        if i==36:
            continue
        v=u+pitch*.5
        w.box(s.support,end+.009,v,100.132,.014,pitch-.008,.237,s.edge)
        w.box(s.support,end+.017,v,100.228,.007,pitch-.021,.019,s.al)
        # Four framed cassettes per structural bay. The thin horizontal
        # grating bars continue across a group, with short transverse rods.
        for j in range(1,11):
            m=u+pitch*j/11
            w.box(s.grates,(end+.351)*.5,m,100.221,end-.416,.014,.021,s.al)
        for d in (.448,end-.299):
            w.box(s.support,d,v,100.152,.081,pitch-.01,.072,s.zinc)
            for du in (-.061,.061):
                w.box(s.support,d,v+du,100.101,.112,.037,.034,s.edge)
        s.stats['grilles']+=1
    n=round((end-.391)/.072)
    for j in range(n):
        d=.391+(end-.391)*(j+.5)/n
        for i in range(9):
            w.box(s.grates,d,(4*i+2)*pitch,100.19,.013,4*pitch-.022,.051,
                  s.zinc if j%7 else s.pearl)
    # The external gutter supports at the two ends are visible at grade.
    for u in (.033,t-.033):
        w.box(s.support,(end+.265)*.5,u,100.131,end-.221,.044,.214,s.al)


def lantern(s):
    for i,a in enumerate(RING):
        w=Run(a,RING[(i+1)%4])
        length=w.length
        n=36 if i%2==0 else 9
        # Reinstate the three original closed profiles around the lantern.
        for d,h,b,over,r,k in ((.16,100.682,.419,.127,.437,s.crown),
                              (.25,100.902,.298,.149,.068,s.zinc),
                              (.26,100.487,.287,.114,.072,s.black)):
            w.box(s.shell,d,length*.5,h,b,length+over,r,k)
        if n==36:
            shade(s,w,i==0)
        pitch=length/n
        for j in range(n+1):
            u=min(length-.026,max(.026,pitch*j))
            for sign in (-1,1):
                if sign<0 and j==0 or sign>0 and j==n:
                    continue
                w.box(s.trim,.115,u+sign*.03,96.906,.015,.014,7.067,s.shadow)
                w.box(s.trim,.184,u+sign*.018,96.904,.013,.006,7.077,s.zinc)
            for h in (93.413,95.891,98.562,100.374):
                w.box(s.trim,.188,u,h,.012,.038,.023,s.edge)
            if j==n:
                continue
            x=u+pitch*.5
            w.box(s.trim,.372,x,100.681,.013,pitch-.019,.339,s.crown)
            w.box(s.trim,.193,x,93.357,.148,pitch-.058,.035,s.al)
            w.box(s.trim,.266,x,93.327,.019,pitch-.053,.048,s.edge)
            for h in (95.891,98.562):
                w.box(s.trim,.155,x,h+.022,.023,pitch-.046,.012,s.zinc)
                w.box(s.trim,.119,x,h-.036,.019,pitch-.06,.014,s.shadow)
            for side in (-.34,.34):
                w.box(s.trim,.277,x+side,93.327,.006,.061,.012,s.black)


def gravel(s):
    r=s.rng
    for i in (0,2):
        w=Run(RING[i],RING[i+1])
        width=.613 if i==0 else .369
        for j in range(72):
            a=j*w.length/72
            b=(j+1)*w.length/72
            if i==2 and (a<19.064 and b>17.123 or b>w.length-1.144):
                continue
            points=[]
            for d,u in ((.094,a),(width,a),(width,b),(.094,b)):
                p=w.p(d,u,0.)
                p.z=s.ground(p.x,p.y)+.031
                points.append(p)
            s.site.add(points,[(0,1,2),(2,3,0)],s.stain)
            p,q=points[1:3]
            s.beam(p,q,.019,.024,s.edge,s.site)
            # A few coarse stones sit proud of the fine aggregate. Use
            # local grade on either side of every strip, even at the ends.
            for _ in range(13):
                u=r.uniform(a+.026,b-.026)
                d=r.uniform(.226,width-.028)
                p=w.p(d,u,0.)
                p.z=s.ground(p.x,p.y)+.032
                radii=(r.uniform(.012,.029),r.uniform(.018,.044),r.uniform(.009,.028))
                phase=r.uniform(0,tau)
                ring=[]
                for t in range(5):
                    angle=phase+tau*t/5
                    ring.append(w.p(d+radii[0]*cos(angle),u+radii[1]*sin(angle),
                                    p.z+r.uniform(-.005,.007)))
                s.scree.add([*ring,p+(w.p(d,u,radii[2])-w.p(d,u,0.))],
                            [(a,(a+1)%5,5) for a in range(5)],r.choice(s.quartz))
                s.stats['stones']+=1


def threshold(s):
    x,y,z=-37.81,-469.789,93.106
    f=s.entries
    # Narrow gaskets, top hinges, extruded transom profiles and sill.
    for j in (-1,0,1):
        v=x+j*1.162
        for side in (-1,1):
            f.box((v+side*.516,y+.316,z+1.297),(.018,.024,2.228),s.shadow)
            f.box((v+side*.546,y+.387,z+1.262),(.021,.009,2.458),s.pearl)
            f.box((v+side*.506,y+.324,z+2.948),(.031,.071,.686),s.al)
        for h in (.271,1.026,1.123,2.404,2.617,3.279):
            f.box((v,y+.323,z+h),(1.029,.042,.016),s.shadow)
        for h in (.236,2.489,2.582):
            f.box((v,y+.392,z+h),(1.056,.038,.024),s.pearl)
    for h in (.273,1.29,2.226):
        c=x+.551
        f.box((c,y+.397,z+h),(.153,.029,.103),s.al)
        f.stem((c,y+.414,z+h-.087),(c,y+.414,z+h+.087),.017,.017,s.rail,10)
        for off in (-.054,.054):
            f.stem((c+off,y+.407,z+h),(c+off,y+.425,z+h),.01,.01,s.rail,6)
    for h in (.742,1.566):
        for d,r in ((.378,.039),(.392,.026)):
            f.stem((x-.398,y+d,z+h),(x-.398,y+d+.017,z+h),r,r,s.rail,12)
    for off in (-1.777,1.777):
        f.box((x+off,y+.376,z+2.971),(.116,.104,.738),s.zinc)
    f.box((x,y+.382,z+2.657),(3.493,.118,.105),s.al)
    f.box((x,y+.437,z+2.696),(3.557,.028,.041),s.pearl)
    # The old scraper sits between y=-469.0105 and -468.0875.
    for sign in (-1,1):
        u=x+1.619*sign
        f.box((u,-468.549,s.ground(u,-468.549)+.027),(.028,.966,.021),s.rail)
        for j in range(7):
            u=x+(j-3)*.463
            v=-468.549+.474*sign
            f.box((u,v,s.ground(u,v)+.026),(.462,.021,.018),s.al)
    # Small suspended cylinders on the south side of the existing shelter.
    for i in (6,9,11,13):
        u=-51.574+(i+.5)*1.138
        v=-468.6345
        for z0,z1,r,k in ((98.434,98.609,.041,s.rail),(98.255,98.474,.091,s.edge),
                          (98.247,98.273,.098,s.al),(98.242,98.251,.079,s.shadow),
                          (98.239,98.245,.063,s.pearl)):
            s.lights.stem((u,v,z0),(u,v,z1),r,r,k,12)


def inscription(s):
    # Widely tracked individual raised letters centred on the existing wall.
    t=bpy.data.curves.new('Beaty pin letters','FONT')
    t.body='BEATY BIODIVERSITY MUSEUM'
    t.align_x=t.align_y='CENTER'
    t.space_character=1.275
    t.resolution_u=4
    t.extrude=.022
    obj=bpy.data.objects.new('Beaty pin letters',t)
    s.col.objects.link(obj)
    try:
        geo=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    finally:
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(t)
    try:
        scale=7.213/(max(v.co.x for v in geo.vertices)-min(v.co.x for v in geo.vertices))
        tris=[tuple(t.vertices) for t in geo.loop_triangles if t.area*scale*scale>1.e-9]
        for a,b in (((-59.597,-467.933),(-50.975,-467.933)),
                    ((-50.975,-467.933),(-59.597,-467.933))):
            w=Run(a,b)
            s.letters.add([w.p(.236+v.co.z*scale,4.6+v.co.x*scale,94.048+v.co.y*scale)
                           for v in geo.vertices],tris,s.black)
            # Simple ring leaves the graphic identity to licensed artwork.
            for j in range(32):
                def p(k):
                    a=tau*k/32
                    return w.p(.238,.561+.233*cos(a),94.089+.233*sin(a))
                s.letters.stem(p(j),p(j+1),.019,.019,s.black,7)
            for j in range(6):
                u=(j+.5)*w.length/6
                for _ in range(9):
                    v=u+s.rng.uniform(-.651,.651)
                    h=s.rng.uniform(94.312,94.424)
                    s.site.add([w.p(.223,v-.01,h),w.p(.223,v,h-s.rng.uniform(.131,.809)),
                                w.p(.223,v+.019,h)],[(0,1,2)],s.rng.choice((s.stain,s.stone)))
    finally:
        bpy.data.meshes.remove(geo)


def build(scene):
    s=Addition(scene,'Beaty entry','VBL10086',626,'Beaty · Grated eaves and forecourt',MODULE,
               'UBCV BETY. Patkau Architects and UBC Studios Main Mall and courtyard views.',
               (-42.262,-491.677,96.317))
    s.support,s.grates,s.scree=Form(),Form(),Form()
    s.stats.update(grilles=0,stones=0)
    surfaces(s)
    lantern(s)
    gravel(s)
    threshold(s)
    inscription(s)
    s.put(s.support,'Pier saddles and sunshade headers')
    s.put(s.grates,'Open grid sunshade cassettes')
    s.put(s.scree,'Washed stone at the glass')
    s.eye('BeatyThreshold',-40.987,-464.882,(-37.816,-469.492,95.142),25.719)
    s.eye('BeatyScreen',-50.948,-494.559,(-49.626,-485.635,97.026),20.941)
    return s.finish()

