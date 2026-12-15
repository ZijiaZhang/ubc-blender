"""MacInnes Field above the University Boulevard Lot, exterior only.

The campus footprint VBL10355 is an underground car park. Its roof is the
playing field. Use landscape_soft 3656 and the scene TIN for the turf.
"""
from math import ceil, cos, sin
from random import Random

import bpy
from mathutils import Vector
import Garden_Materials as gm
from Campus_Access import Grade, group
from RecreationStudies_Fabric import Form, Run, Site, scan_table

MODULE = 'FieldMall'
VIEWS = ('FieldNorth','FieldWest')
SCANS = scan_table('ULOT')
for i,v in enumerate((.948,1.,1.043)):
    SCANS['ULOT | Pitch '+str(i)] = ('Ground/leafy_grass_Diffuse.jpg',[.132*v,.423*v,.076*v])

# Clockwise Garden coordinates, with the planting strip and ramp-side
# cutback on the west edge. The car park is wider in both directions.
FIELD = ((245.779,-270.829),(245.790,-235.253),(243.502,-232.163),
         (243.478,-176.376),(295.496,-176.256),(295.528,-270.829))


class Pitch(Site):
    def __init__(self,scene):
        assert scene.unit_settings.scale_length==1.
        assert (scene['Easting'],scene['Northing'])==(481536,5457152)
        proxy = scene.objects['BLD_ULOT_UniversityBoulevardLot_Blockout']
        assert proxy['uid']=='VBL10355' and 'ULOT | Campus envelope' not in scene.objects
        self.frame = scene.objects['EPSG 32610 · Garden frame']
        self.M = self.frame.matrix_world.copy()
        q = self.M.inverted() @ proxy.matrix_world
        old = [q @ v.co for v in proxy.data.vertices]
        assert len(old)==20 and abs(max(v.z for v in old)-91.385)<.002
        self.code = 'ULOT'
        self.col = group(scene,'127 | Student Union · MacInnes Field',MODULE)
        self.col['sources'] = 'UBCV landscape_soft 3656, DP17025, GBL MacInnes A-5.05 A-6.01 A-6.04, MFLD01–03'
        self.origin = Vector((269.,-224.,87.71))
        self.tin = Grade(scene)
        self.rng = Random(10355)
        self.stats = dict(uid='VBL10355',obsolete_top_m=round(max(v.z for v in old),4),
                          turf_m2=0.,panes=0,doors=0,door_fits={},canopy_bays=0,
                          field_lights=0,markers=0,controller_legs=[])
        self.shell, self.trim, self.lights, self.glass, self.entries = (Form() for _ in range(5))
        self.site, self.bars, self.letters, self.walk = (Form() for _ in range(4))
        self.finishes()


def build(scene):
    s = Pitch(scene)
    pole = s.basic('Field steel',(.032,.036,.039),.372,.735)
    mesh = s.basic('Galvanised screen',(.041,.052,.063),.47,.69)
    green = s.basic('Backing',(.035,.061,.018))
    bronze = s.basic('Bronze panel',(.176,.103,.054),.42,.712)
    wood = s.basic('Seat slat',(.161,.075,.031),.631,.13)
    lens = s.basic('Lamp diffuser',(.597,.643,.702),.294,.311)
    aqua = s.basic('Laminated glass',(.186,.278,.289),.192,.217)
    gm.materials[aqua].node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.35
    turf, canopy, screens, seats, paving = (Form() for _ in range(5))
    shades = []
    scan = next((im for im in bpy.data.images if 'leafy_grass' in (im.name+im.filepath)
                 and 'diffuse' in (im.name+im.filepath).lower()),None)
    assert scan is not None
    for i in range(3):
        tag = s.key('Pitch '+str(i))
        m,bs = gm.basic(tag,(.085,.149,.031),.842,0.,tag)
        mix = m.node_tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.
        mix.inputs[2].default_value = (*SCANS[tag][1],1.)
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = scan
        m.node_tree.links.new(tex.outputs['Color'],mix.inputs[1])
        m.node_tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
        gm.meters[tag] = .792
        shades.append(tag)
    # Subdivide across the actual footprint. The sampled crown and minor
    # dips are inherited from the current TIN, including contact geometry.
    def pt(x,y,d=.029):
        return Vector((x,y,s.ground(x,y)+d))

    station = [(FIELD[i],(295.528+(FIELD[i][1]+270.829)*(-.032/94.57),
                          FIELD[i][1] if i!=3 else -176.256)) for i in range(4)]
    for (a,b),(c,d) in zip(station,station[1:]):
        a,b,c,d = [Vector(x) for x in (a,b,c,d)]
        n = ceil((a-c).length/.427)
        for j in range(n+1):
            left,right = a.lerp(c,j/n),b.lerp(d,j/n)
            row = [pt(*left.lerp(right,i/124)) for i in range(125)]
            if j:
                for i in range(124):
                    p,q,u,v = prev[i],prev[i+1],row[i+1],row[i]
                    k = shades[(i//9)%3]
                    turf.add((p,q,u,v),[(0,1,2),(0,2,3)],k)
                    s.stats['turf_m2'] += ((q-p).cross(u-p).z+(u-p).cross(v-p).z)/2
            prev = row
    assert 4830.<s.stats['turf_m2']<4833.
    s.stats['turf_m2'] = round(s.stats['turf_m2'],3)
    # The permanent pitch in the booking photographs is unstriped. Use
    # small inset marks, leaving temporary flags and cones to events.
    for x in (248.927,292.317):
        for y in (-179.727,-193.953,-209.278,-223.615,-238.37,-252.79,-267.457):
            p = pt(x,y,.035)
            turf.stem(p,p+Vector((0.,0.,.003)),.087,.087,s.white,12)
            s.stats['markers'] += 1
    for i,a in enumerate(FIELD):
        b = FIELD[(i+1)%len(FIELD)]
        w = Run(a,b)
        n = ceil(w.length/.793)
        for j in range(n):
            u,v = j*w.length/n,(j+1)*w.length/n
            p,q = pt(*w.p(0,u,0).xy),pt(*w.p(0,v,0).xy)
            s.beam(p,q,.059,.046,green,s.site)
            w.box(s.site,-.102,(u+v)/2,(p.z+q.z)/2-.057,.155,v-u-.005,.133,s.stone)
    # Lower grating is close-set. The upper screen has broad open sections
    # with diagonal stays. Individual rails survive at pedestrian distances.
    def grille(x,a,b,z0,z1,step,posts):
        n = ceil((b-a)/step)
        for i in range(n):
            screens.box((x,a+(i+.5)*(b-a)/n,(z0+z1)/2),(.017,.013,z1-z0),mesh)
        for i in range(posts+1):
            screens.box((x,(a+b)/2,z0+(z1-z0)*i/posts),(.027,b-a,.015),mesh)

    def bench(x,y,z,n,inside):
        dx = -.056 if inside else .056
        for j in range(6):
            seats.box((x+dx*(j-2.5),y,z+.44),(.051,n,.061),wood)
        for j in (-.413,0,.413):
            seats.box((x,y+j*n,z+.231),(.296,.098,.379),pole)
            seats.box((x,y+j*n,z+.039),(.367,.204,.081),s.stain)
        s.solid('Seat',(x,y,z+.241),(.359,n,.463))

    # The concrete supports carry steel outriggers and separate inclined
    # roof panes. On opening bays preserve the east-west gate passage.
    x = 296.817
    centres = [-271.426+i*3.652 for i in range(27)]
    centres[-1] = -176.475
    for i,y in enumerate(centres):
        z = s.ground(x,y)
        head = max(91.343,z+3.213)
        s.site.box((x,y,(z+head)/2-.052),(.792,.484,head-z+.139),s.stone)
        s.site.box((x,y,z+.193),(.879,.573,.425),s.stain)
        s.solid('Arcade pier',(x,y,(z+head)/2),(.838,.52,head-z+.124))
        # Bronze mounting faces are left plain pending artwork-specific review.
        s.site.box((x+.412,y,z+1.799),(.048,.404,2.697),bronze)
        canopy.box((x,y,93.139),(.177,.132,4.098),pole)
        canopy.box((x,y,91.458),(.304,.281,.455),pole)
        s.beam((x-1.532,y,91.448),(x+4.913,y,91.813),.141,.16,pole,canopy)
        s.line((x,y,93.895),(x+4.416,y,91.819),.025,pole)
        for dx in (.263,4.422):
            z0 = 91.534+.057*dx
            canopy.box((x+dx,y,z0+.021),(.316,.231,.112),s.al)
        if not i:
            continue
        a,b = centres[i-1],y
        length = b-a
        mid = (a+b)/2
        s.stats['canopy_bays'] += 1
        for j in range(4):
            q,r = a+length*j/4+.018,a+length*(j+1)/4-.018
            p = [(x+dx,yy,91.616+.057*dx) for yy,dx in
                 ((q,-1.481),(q,4.834),(r,4.834),(r,-1.481))]
            canopy.add(p,[(0,1,2,3)],aqua)
            s.beam(p[0],p[1],.031,.044,s.al,canopy)
            for dx in (-1.478,.116,2.085,4.831):
                canopy.box((x+dx,(q+r)/2,91.642+.057*dx),(.047,r-q,.043),pole)
        for low in (91.67,94.879):
            canopy.box((x,mid,low),(.093,length,.136),pole)
        s.line((x,a,91.678),(x,b,94.842),.009,mesh)
        s.line((x,b,91.678),(x,a,94.842),.009,mesh)
        grille(x,a+.071,b-.071,91.73,94.841,.173,18)
        if any(a<gate<b for gate in (-182.016,-237.64)):
            continue
        floor = s.ground(x,mid)
        s.site.box((x,mid,floor+.138),(.415,length,.428),s.stone)
        s.site.box((x,mid,floor+.364),(.472,length,.082),s.tread)
        s.solid('East field screen',(x,mid,(floor+91.51)/2),(.221,length,91.59-floor))
        grille(x,a+.197,b-.197,floor+.391,91.438,.108,23)
        if i%3!=0:
            bench(x-.528,mid,s.ground(x-.528,mid),length-.708,True)
    # Covered path drainage follows the sampled level independently of
    # the canopy. It does not add another collider on the existing walk.
    for i in range(189):
        y = -271.27+i*.504
        z = s.ground(299.159,y)
        for x0,x1 in ((297.011,298.002),(298.013,299.099)):
            a,b = y-.249,y+.249
            paving.add([pt(u,v,.022) for u,v in ((x0,a),(x1,a),(x1,b),(x0,b))],
                       [(0,1,2),(0,2,3)],s.tread)
        paving.box((299.159,y,z+.004),(.107,.497,.022),s.dark)
        for j in range(5):
            paving.box((299.159,y+.092*(j-2),z+.018),(.113,.026,.012),s.rail)
    # North and west access heads. The south-west vehicle ramp is bounded
    # by retaining walls, ending at a recessed exterior shutter.
    north = s.volume([(290.776,-175.748),(295.488,-175.748),
                      (295.488,-171.795),(290.776,-171.795)],87.073,91.246,s.stone)
    s.door(north[2],(293.274,-171.795),88.249,1)
    s.window(north[1],.168,3.734,88.418,91.081,3,(90.493,))
    s.window(north[3],.172,3.752,88.416,91.079,3,(90.494,))
    s.trim.box((293.125,-173.789,91.387),(5.086,4.292,.212),s.pearl)
    s.trim.box((293.218,-171.587,90.668),(2.174,.531,.152),pole)
    west = s.volume([(241.787,-223.721),(243.387,-223.721),
                     (243.387,-219.885),(241.787,-219.885)],86.724,90.21,pole)
    s.door(west[3],(241.79,-221.84),87.553,1,metal=True)
    s.window(west[0],.101,1.491,87.592,90.081,1,(89.348,))
    s.trim.box((242.604,-221.786,90.277),(1.899,4.102,.147),s.pearl)
    shutter = Run((236.569,-244.611),(243.003,-244.611))
    s.wall(shutter,85.807,89.856,s.black)
    s.stats['door_fits']['west ramp'] = .0
    for i in range(24):
        shutter.box(s.trim,.073,3.237,86.612+.126*i,.118,6.031,.094,s.dark)
    shutter.box(s.trim,.217,3.213,89.692,.531,6.554,.298,s.stone)
    s.sign(shutter,3.216,89.693,.493,3.941,'UNIVERSITY BOULEVARD LOT')
    for xx in (236.678,242.891):
        s.site.box((xx,-243.078,88.214),(.285,3.157,3.331),s.stone)
        for j in range(9):
            yy = -245.722-j*2.173
            z = s.ground(xx,yy)
            s.site.box((xx,yy,z+.314),(.251,2.177,1.162),s.stone)
            s.site.box((xx,yy,z+.932),(.291,2.171,.09),s.tread)
            s.solid('Approach wall',(xx,yy,z+.412),(.262,2.177,1.11))

    # Each light shaft is tapered, with head yoke and tilted paired lamps.
    for xx,yy,sign in ((295.916,-188.87,-1),(295.916,-221.874,-1),
                       (295.916,-256.626,-1),(243.071,-190.221,1),
                       (243.067,-221.961,1),(245.421,-253.561,1)):
        z = s.ground(xx,yy)
        s.site.stem((xx,yy,z-.109),(xx,yy,z+.212),.325,.318,s.stone,16)
        s.lights.stem((xx,yy,z+.182),(xx,yy,z+16.495),.16,.081,pole,16)
        s.solid('Light mast',(xx,yy,z+7.),(.366,.366,14.285))
        s.lights.box((xx,yy,z+16.361),(.196,1.942,.173),pole)
        for k in (-.542,.542):
            a = Vector((xx,yy+k,z+16.359))
            d = Vector((sign*.313,0.,-.215))
            s.beam(a,a+d,.752,.601,pole,s.lights)
            s.beam(a+d,a+d*1.055,.697,.558,lens,s.lights)
        s.stats['field_lights'] += 1
    # West screen openings follow the photograph of the open court.
    for x0,a,b in ((243.065,-198.376,-182.066),(243.065,-228.084,-215.936),
                   (245.479,-264.447,-237.601)):
        n = ceil((b-a)/3.442)
        for j in range(n+1):
            y = a+(b-a)*j/n
            z = s.ground(x0,y)
            screens.box((x0,y,(z+94.619)/2),(.113,.113,94.619-z),pole)
            if j:
                low = min(z,prev_z)+.087
                grille(x0,prev_y,y,low,94.58,.148,47)
                s.solid('West side net',(x0,(y+prev_y)/2,(low+94.58)/2),(.092,y-prev_y,94.58-low))
            prev_y,prev_z = y,z
    for y in (-187.841,-193.152,-198.976,-204.584,-210.266,-215.734):
        bench(241.894,y,s.ground(241.894,y),2.374,False)
    s.put(turf,'Artificial turf and position marks')
    s.put(canopy,'Exchange side glass canopy')
    s.put(screens,'Ball screens and grilles')
    s.put(seats,'Seats beside the field')
    s.put(paving,'Linear drain')
    s.eye('FieldNorth',253.93,-172.837,(296.814,-216.646,90.825),26.3)
    s.eye('FieldWest',299.713,-198.734,(296.817,-216.646,90.107),24.9)
    for name,x0,y0,x1,y1 in (
            ('Field north',269.75,-171.11,269.75,-199.46),
            ('Field east gate',300.293,-237.64,281.84,-237.64)):
        s.stats['controller_legs'].append([name,x0,y0,x1,y1,0.,
                                           round(s.ground(x0,y0),4),round(s.ground(x1,y1),4)])
    return s.finish()
