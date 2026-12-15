"""Main Mall between Education Rd and Stores Rd, UBC Planning photos 8 and 9.
https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/main-mall
The TIN drives the concrete/grass boundaries. Furniture is a visual estimate.
"""
import math
import random
from functools import lru_cache
import bpy
from mathutils import Matrix, Vector
from Campus_Access import Grade, group, camera
from Maquette import Form
import Garden_Materials as gm

SCANS={
    'Science | Pale aggregate':('Architecture/gravel_concrete_02_base.jpg',[1.31,1.395,1.48]),
    'Science | Patched concrete':('Architecture/gravel_concrete_02_base.jpg',[1.127,1.216,1.31]),
    'Science | Aged seat':('Architecture/fine_grained_wood_base.jpg',[.88,1.027,1.15]),
}


def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    M=frame.matrix_world
    tin=Grade(scene)
    col=group(scene,'69 | Main Mall · Science walk','ScienceWalk')
    col['reference']='UBC Campus Planning, Sections 8 and 9. Main Mall summer avenue'
    rand=random.Random(15413)
    stats=dict(benches=0,bases=0,catch_basins=0,paving=0,edge_length_m=0.,leaves=0,tufts=0)
    @lru_cache(maxsize=350000)
    def hit(x,y):
        return tin.hit(*(M@Vector((x,y,0))).xy)
    def surface(x,y,offset=0.):
        return Vector((x,y,hit(x,y)[0]+offset))
    def use(k,w=1.):
        gm.materials[k]=bpy.data.materials[k]
        gm.meters[k]=w
        return k
    def paint(name,c,r=.69,m=.0):
        gm.basic('Sw'+name,c,r,m,'Science | '+name)
        return 'Sw'+name
    def solid(name,x,y,z,a,b,c):
        o=bpy.data.objects.new('Walk | '+name,None)
        col.objects.link(o)
        o.parent=frame
        o.location=(x,y,z)
        o['collider']='box'
        o['size_m']=[a,b,c]
        o.empty_display_size=.04
    # Separate tints keep the grade crossing and bench timbers independent
    # of the older canopy and plaza calibration.
    pale,patch,wood=SCANS
    for k,source,scale,fac in [(pale,'Garden | Grit',1.74,(1.43,1.4,1.37)),
                               (patch,'Garden | Grit',1.61,(1.24,1.246,1.204)),
                               (wood,'Garden | Cedar',1.54,(1.4,1.91,2.23))]:
        m=bpy.data.materials[source].copy()
        m.name=k
        tree=m.node_tree
        inp=tree.nodes.get('Principled BSDF').inputs['Base Color']
        base=inp.links[0].from_socket
        n=tree.nodes.new('ShaderNodeMixRGB')
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.
        n.inputs[2].default_value=(*fac,1.)
        tree.links.new(base,n.inputs[1])
        tree.links.new(n.outputs[0],inp)
        use(k,scale)
    stone=use('Garden | Coping',1.43)
    aluminium=use('Garden | Aluminium')
    iron=paint('Iron',(.073,.084,.082),.49,.39)
    oxid=paint('Weathered edge',(.141,.129,.103),.71,.25)
    zinc=paint('Galvanized tube',(.298,.324,.302),.37,.63)
    grey=paint('Silvered slat',(.311,.3,.254),.765)
    dark=paint('Under grate',(.022,.019,.013),.96)
    soil=paint('Dry shoulder',(.149,.109,.054),.97)
    earth=paint('Packed earth',(.065,.044,.021),.94)
    grass=[paint('Bent grass '+str(i),c,.873) for i,c in enumerate([
        (.055,.102,.019),(.095,.137,.034),(.166,.201,.043),(.235,.24,.069),(.274,.224,.099)])]
    leaves=[paint('Fallen oak '+str(i),c,.81) for i,c in enumerate([
        (.137,.068,.021),(.245,.158,.031),(.314,.236,.069),(.115,.125,.021)])]
    benches,fixings,paths,grates,dirt,fringe,litter=[Form() for _ in range(7)]
    def rod(f,a,b,r,k):
        f.stem(a,b,r,r,k,12)
    def bench(x,y):
        # A continuous galvanized arm returns under the front rail.
        z=hit(x,y)[0]
        for side in [-1,1]:
            for dx in [-.2,.202]:
                a=surface(x+dx,y+side*.79)
                assert abs(a.z-z)<.11
                fixings.stem(a-Vector((0,0,.06)),a+Vector((0,0,.028)),.096,.096,iron,16)
                for s in (-1,1):
                    c=a+Vector((0,.058*s,.026))
                    fixings.stem(c,c+Vector((0,0,.016)),.012,.012,zinc,6)
            y0=y+side*.79
            points=[(-.2,-.13),(-.2,.344),(-.23,.5),(-.302,.847)]
            arc=[(.202,-.13),(.202,.597),(.185,.638),(.142,.649),(-.24,.649)]
            for line in (points,arc,[(-.247,.38),(.228,.38)]):
                for (a,b),(c,d) in zip(line,line[1:]):
                    rod(fixings,(x+a,y0,z+b),(x+c,y0,z+d),.027,zinc)
            for j in range(5):
                for q in (-1,1):
                    c=Vector((x-.248-.017*j,y0+q*.033,z+.511+.076*j))
                    fixings.stem(c,c+Vector((.012,0,0)),.008,.008,aluminium,8)
        for i in range(7):
            benches.box((x+(i-3)*.073,y,z+.427),(.064,1.976,.047),wood if i%3 else grey)
        for i in range(5):
            benches.box((x-.268-.017*i,y,z+.511+.076*i),(.05,1.973,.068),
                        wood if i%4 else grey,Matrix.Rotation(-.221,3,'Y'))
        # Slightly worn slate base, bedded to the same tree strip as the legs.
        for i in (-1,1):
            foot=(x,y+i*.78)
            benches.box((*foot,hit(*foot)[0]-.043),(.742,.418,.109),stone)
            stats['bases']+=1
        solid('Slatted bench',x-.053,y,z+.401,.651,1.99,.926)
        stats['benches']+=1
    # Between surveyed trunks. Keep the mid-block route to ESB unobstructed.
    for y in (-418.,-427.,-443.4,-446.01,-448.62,-473.8,-476.41,
              -489.4,-492.01,-504.69,-507.3,-520.1,-534.3):
        bench(-91.829,y)
    # Three connections across the lawn. The through paths retain the
    # original street paving, including its leading and trailing edge cuts.
    def grade_panel(x0,x1,y0,y1,k):
        coords=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        if any(hit(x,y)[1]!=17 for x,y in coords):return
        pts=[surface(x,y,.014) for x,y in coords]
        z=hit((x0+x1)*.5,(y0+y1)*.5)[0]
        if abs(sum(p.z for p in pts)/4.-z)>.033:return
        mid=surface((x0+x1)*.5,(y0+y1)*.5,.015)
        paths.add(pts+[mid]+[p-Vector((0,0,.059)) for p in pts],
            [(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,5,6,1),(1,6,7,2),(2,7,8,3),(3,8,5,0)],k)
        stats['paving']+=1
    for a,b,rows in ((-467.281,-460.493,5),(-524.381,-522.674,2),(-433.612,-430.469,3)):
        for i in range(15):
            for j in range(rows):
                w,h=13.63/15,(b-a)/rows
                x=-85.582+i*w
                y=a+j*h
                grade_panel(x+.005,x+w-.005,y+.005,y+h-.005,patch if rand.random()<.143 else pale)
    # Small channel inlets along the stable class-17 edges. No obstacle collider.
    for x,y in [(-85.99,-468.19),(-71.514,-468.29),(-71.49,-459.55),(-85.987,-459.48),
                (-71.482,-521.71),(-86.024,-521.54),(-86.165,-434.544),(-71.481,-434.518)]:
        assert hit(x,y)[1]==17
        z=hit(x,y)[0]
        grates.box((x,y,z-.011),(.369,.745,.044),dark)
        for s in [-1,1]:
            grates.box((x+s*.178,y,z+.013),(.022,.77,.023),iron)
            grates.box((x,y+s*.373,z+.013),(.345,.024,.022),oxid)
        grates.box((x,y,z+.011),(.021,.737,.023),iron)
        for i in range(19):
            grates.box((x,y+(i-9)*.038,z+.015),(.333,.016,.015),oxid if i%7==0 else iron)
        stats['catch_basins']+=1
    # Search outwards from the grass, refining a bracket at each measured
    # class change. Break strips at every diagonal shortcut and road crossing.
    def verge(x,y,sign):
        a,b=x-.515*sign,x+.515*sign
        if hit(a,y)[1]!=5 or hit(b,y)[1]!=17:return None
        for step in range(9):
            mid=(a+b)*.5
            if hit(mid,y)[1]==5:a=mid
            else:b=mid
        return (a+b)*.5
    def oak(c):
        length=rand.uniform(.033,.073)
        a=rand.random()*math.tau
        d=Vector((math.cos(a),math.sin(a),0))*length
        t=Vector((-d.y,d.x,0))*.473
        up=Vector((0,0,rand.uniform(.005,.013)))
        pts=[c-d,c-t*.64-d*.42,c-t*1.14-d*.299,c-t*.7,c-t*.99+d*.32,
             c-t*.48+d*.405,c+d+up,c+t*.88+d*.37,c+t*.64,c+t*1.14-d*.287,c+t*.39-d*.49,c+up]
        litter.add(pts,[(j,(j+1)%11,11) for j in range(11)],rand.choice(leaves))
        stats['leaves']+=1
    for edge,sign in [(-91.336,1),(-85.685,-1),(-71.832,1),(-65.938,-1)]:
        prev=None
        for j in range(1432):
            y=-554.6+j*.101
            x=verge(edge,y,sign)
            if x is None or hit(x-.293*sign,y)[1]!=5:
                prev=None
                continue
            gap=.017+.035*(1.+math.sin(y*1.173)+.39*math.sin(y*11.67))+rand.uniform(.003,.045)
            pair=[surface(x+sign*.002,y,.0065),surface(x-sign*gap,y,.008)]
            if prev and abs(prev[0].x-x)<.046:
                faces=[(0,2,3,1)] if sign==1 else [(1,3,2,0)]
                dirt.add(prev+pair,faces,soil if rand.random()<.23 else earth)
                stats['edge_length_m']+=.101
            prev=pair
            if rand.random()<.116:oak(surface(x+sign*rand.uniform(.034,.87),y,.016))
            for i in range(rand.choice((0,1,1,2,2,3))):
                u=x-sign*(gap+rand.uniform(-.022,.254))
                v=y+rand.uniform(-.036,.044)
                c=surface(u,v,.004)
                for n in range(5):
                    a=rand.uniform(0,math.tau)
                    d=Vector((math.cos(a),math.sin(a),rand.uniform(.49,1.7)))*rand.uniform(.015,.039)
                    w=Vector((-d.y,d.x,0))*.128
                    base=c+d.xy.to_3d()*.379
                    fringe.add([base-w,base+w,base+d*.53+w*.54,base+d*.53-w*.54,
                                base+d-Vector((0,0,.009))],[(0,1,2,3),(3,2,4)],rand.choice(grass))
                stats['tufts']+=1
    stats['edge_length_m']=round(stats['edge_length_m'],3)
    for f,name,bev in [(benches,'Weathered seating',.004),(fixings,'Tube returns and bolts',0),
                       (grates,'Drain inlets',.0015),(paths,'Crossing panels',0),
                       (dirt,'Worn gravel lips',0),(fringe,'Fescue edge',0),(litter,'Windblown leaves',0)]:
        ob=gm.asset(col,'Science | '+name,f,bev,(-79.,-482.,93.))
        ob.parent=frame
        if bev:ob.modifiers[0].segments=1
    for name,x,y,target,lens in [
        ('ScienceNorth',-88.21,-437.98,(-87.84,-468.2,94.36),21.4),
        ('ScienceSouth',-78.708,-464.267,(-78.814,-503.,96.786),20.84)]:
        camera(col,name,surface(x,y,1.64),target,lens).parent=frame
    bpy.context.view_layer.update()
    return stats
