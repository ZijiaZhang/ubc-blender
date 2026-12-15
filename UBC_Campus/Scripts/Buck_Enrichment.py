"""Library Garden, L803 sections 2–4. Fit the existing basin in the clock frame.

Reference: https://planning.ubc.ca/sites/default/files/2020-02/DP-PFS%20Response%20to%20DG%20markup.pdf
The veneer fits over the original backing, within the overhang of the cap.
Joint spacing, ripples, planting species and wear are visual estimates.
"""
from math import sin, cos, tau
from pathlib import Path
import sys, random, bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from Campus_Access import camera, group
from Maquette import Form
import Garden_Materials as gm


def masonry(rng):
    # Use the saved stone surround itself as the setting-out template.
    pool = bpy.data.objects['Buck Fountain | stone surround']
    rim = [Vector((pool.matrix_local @ v.co)[:2]) for v in pool.data.vertices[:8]]
    center = sum(rim, Vector((0, 0))) / 8
    assert (center - Vector((12.25, -17.95))).length < .003
    face, bond, mark = Form(), Form(), Form()
    total = 0
    for a, b in zip(rim, rim[1:] + rim[:1]):
        d = b - a
        n = round(d.length * 1.05 / 1.02)
        total += n
        def point(t, s, h):
            x, y = center + (a + t * d - center) * s
            return (x, y, h)
        for j in range(n):
            t = j / n
            l = t + .0035 / d.length
            r = (j+1) / n - .0035 / d.length
            # The old wall already occupies most of the nominal 75 mm veneer.
            # Expose the final 31–50 mm, with the cap projecting beyond it.
            base = [(l,1.0373),(r,1.0373),(r,1.0457),(l,1.0457)]
            face.add([point(u,s,z) for z in (86.365,86.681) for u,s in base],
                     [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Coping')
            # Sawed mortar beds continue around the cap's lip.
            w = rng.uniform(.007,.011) / d.length
            profile = [(.96972,86.691),(.96972,86.7615),(1.05131,86.7615),(1.05131,86.691)]
            bond.add([point(u,s,h) for s,h in profile for u in (t,t+w)],
                     [(0,2,3,1),(2,4,5,3),(4,6,7,5)],'Joint')
            # Irregular damp base and thin mineral tide on the inner face.
            for s, z, amp, mat in [(1.046,86.419,.042,'Damp'),(.96969,86.638,.019,'Scale')]:
                k = 22
                v = []
                for i in range(k+1):
                    u = l + (r-l)*i/k
                    h = amp*(.16 + .35*(1+cos(tau*i/k))**2*.5 + rng.random()*.33)
                    v += [point(u,s,z),point(u,s,z+h)]
                quads = [(i,i+1,i+3,i+2) for i in range(0,k*2,2)]
                if s > 1: quads = [q[::-1] for q in quads]
                mark.add(v,quads,mat)
    return face,bond,mark,total


def waves(rng):
    # Open crescents, terminating at water level. Retain all original water,
    # bubblers and fine drops. The shallow normals pick up the sky and tower.
    wave, foam = Form(), Form()
    count = 0
    for y in (-20.55,-17.97,-15.37):
        for i in range(9):
            radius = .246 + .126*i + rng.uniform(-.034,.035)
            phase = rng.random()*tau
            width = rng.uniform(.021,.043)
            for j in range(5):
                if rng.random() < .038*i: continue
                start = phase + j*tau/5
                length = rng.uniform(.58,1.17)
                k = round(29*radius*length)+6
                pts = []
                for a in range(k+1):
                    t = a/k
                    u = start+length*t
                    r = radius+.016*cos(5*u+phase)+.008*sin(14*u)
                    h = (.010-.00062*i)*sin(t*tau*.5)**.6*(1+.16*sin(12*u))
                    for off, f in ((-width,0.),(-.17*width,.90),(.1*width,1.),(width,0.)):
                        pts.append((12.18+(r+off)*cos(u),y+(r+off)*sin(u),86.63685+h*f))
                wave.add(pts,[(a,a+1,a+5,a+4) for a in range(k*4) if a%4<3],'Pond')
                count += 1
        for i in range(31):
            u = rng.random()*tau
            radius = rng.uniform(.14,.43)
            for j in range(rng.randrange(3,9)):
                a = u+rng.gauss(0,.056)
                r = radius+rng.gauss(0,.016)
                x, v = 12.18+r*cos(a), y+r*sin(a)
                w = rng.uniform(.003,.012)
                foam.add([(x+w*cos(k*tau/5),v+w*sin(k*tau/5),86.63755) for k in range(5)]
                         +[(x,v,86.638+w*.46)],[(k,(k+1)%5,5) for k in range(5)], 'Foam')
    return wave, foam, count


def planting(rng):
    # GIS 2791. The 0.0198-radian skew and the empty 3.02 m central recess
    # follow the existing stone seat, on whose two wings the fronts are bare.
    wall = bpy.data.objects['Buck Fountain | Stone garden seat and wing walls']
    bed = Form()
    for side in (-1,1):
        for i in range(10):
            x, y = rng.uniform(.28,.48), side*(1.99+.375*i+rng.uniform(-.055,.055))
            root = Vector((x,y,-.052))
            top = rng.uniform(.89,1.22) - .08*cos(4*y)
            for j in range(15):
                a = j*2.4+rng.uniform(-.27,.27)
                d = Vector((cos(a),sin(a),0.))
                tip = root + d*(.273*(j/15)**.6) + Vector((0.,0.,top-.23*j/15+rng.uniform(-.12,.09)))
                bed.stem(root,tip,.010,.002,'Hardwood',5)
                for level in range(6):
                    start = root.lerp(tip,.49+level*.10)
                    for k in range(3):
                        phi = a+level*1.96+tau*k/3
                        ray = Vector((cos(phi),sin(phi),rng.uniform(-.32,.87)))
                        arc = Vector((-ray.y,ray.x,0.))
                        size = rng.uniform(.073,.133)*(1-.059*level)
                        mid = start + ray*size*.51 + Vector((0,0,.018))
                        key = 'Leaf0_'+str(rng.choice([0,1,2,3]))
                        bed.add([start,mid-arc*(.245*size),mid+Vector((0,0,.007)),
                                 mid+arc*(.245*size), start+ray*size],
                                [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],key)
    bed.v = [wall.matrix_local @ p for p in bed.v]
    return bed


def print_line(col, form, point, caption, height, material, east=False):
    """Flatten the bundled font into the same triangle stream as the panel."""
    font = bpy.data.curves.new('Buck typesetting', 'FONT')
    font.body = caption
    font.align_x = 'CENTER'
    font.align_y = 'CENTER'
    font.size = height
    font.resolution_u = 3
    tmp = bpy.data.objects.new(font.name, font)
    col.objects.link(tmp)
    try:
        dg = bpy.context.evaluated_depsgraph_get()
        source = tmp.evaluated_get(dg)
        m = source.to_mesh()
        m.calc_loop_triangles()
        x, y, z = point
        pts = [(x,y+v.co.x,z+v.co.y) if east else (x+v.co.x,y,z+v.co.y) for v in m.vertices]
        # Font holes can introduce zero-area bridge triangles. Cull in final
        # panel coordinates to accommodate the mesh's single-precision storage.
        q = list(map(Vector,pts))
        faces = [tuple(t.vertices) for t in m.loop_triangles]
        form.add(pts,[(a,b,c) for a,b,c in faces if
                  (q[b]-q[a]).cross(q[c]-q[a]).length > 2.e-11],material)
        source.to_mesh_clear()
    finally:
        bpy.data.objects.remove(tmp,do_unlink=True)
        bpy.data.curves.remove(font)


def interpretation(col):
    # 49.2673528,-123.2532006, heading 230.5°. The view ends on the
    # centre of the stone seat, behind the planting. Keep the face in front
    # of the existing foliage. Only the site identification is typeset here,
    # not a conjectural transcription of the small print in the panorama.
    f = Form()
    f.box((0,0,.46),(.061,.434,.918),'Brushed')
    f.box((0,0,.912),(.065,.441,.021),'Rim')
    f.box((0,0,.023),(.13,.463,.059),'Pewter')
    f.box((.032,0,.685),(.007,.374,.377),'Pewter')
    f.box((.036,0,.685),(.004,.359,.362),'Paper')
    for y in (-.163,.163):
        for z in (.52,.85):
            f.stem((.038,y,z),(.041,y,z),.0045,.003,'Pewter',7)
    for text,z,h in [('Frank E. Buck Fountain',.801,.029),('Library Garden',.745,.022),
                     ('The University of British Columbia',.643,.017),('Vancouver Campus',.611,.016)]:
        print_line(col,f,(.0395,0,z),text,h,'Carbon',True)
    f.box((.039,0,.692),(.0014,.213,.002),'Pewter')
    return f


def sorting_station(col):
    # UBC outdoor four-stream colour order, see UBC Sustainability,
    # Waste Diversion & Disposal, PDF p.7. Local axes +X toward Learner's Walk.
    f = Form()
    f.box((0,0,.429),(2.194,.598,.692),'Pewter')
    f.box((0,.276,.927),(2.191,.04,.294),'Carbon')
    f.box((0,0,.777),(2.218,.622,.026),'Rim')
    f.box((0,0,1.103),(2.232,.662,.155),'Pewter')
    f.box((0,0,1.192),(2.264,.686,.025),'Rim')
    for i in range(5):
        x = (i-2)*.55
        f.box((x,0,.907),(.042,.616,.245),'Rim')
        for y in (-.214,.214):
            f.stem((x*.969,y,-.033),(x*.969,y,.092),.039,.032,'Pewter',9)
    for j,(mat,caption) in enumerate([('Scraps','Food Scraps'),('Containers','Recyclable Containers'),
                                      ('Recycle','Paper'),('Carbon','Garbage')]):
        x = (j-1.5)*.55
        f.box((x,-.334,1.109),(.537,.018,.131),mat)
        print_line(col,f,(x,-.345,1.109),caption,.047,'Paper')
        f.box((x,-.296,.41),(.534,.033,.666),'Brushed')
        f.box((x,-.314,.419),(.451,.012,.55),'Pewter')
        for i in range(13):
            f.box((x+.035*(i-6),-.321,.419),(.023,.014,.551),'Brushed')
        f.box((x,-.308,.797),(.493,.034,.018),mat)
        f.stem((x+.209,-.314,.726),(x+.209,-.324,.726),.012,.012,'Carbon',12)
        f.box((x,-.323,.725),(.014,.006,.003),'Rim')
    # Expanded sheet steel on both exposed ends. Real diagonal webs over
    # a recessed dark liner keep the mesh legible even in overcast weather.
    for side in (-1,1):
        f.box((side*1.102,0,.435),(.016,.597,.697),'Carbon')
        for y in (-.294,.294):
            f.box((side*1.108,y,.435),(.024,.031,.698),'Rim')
        for z in (.099,.77):
            f.box((side*1.108,0,z),(.026,.558,.023),'Brushed')
        for i in range(15):
            for j in range(24):
                y = (i-7)*.036
                z = .127+j*.0264
                d = .0042
                a = 1.112*side
                corners = [(a,y+u,z+v) for u,v in [(-.018,-.0132),(.018,-.0132),(.018,.0132),(-.018,.0132),
                              (0,-.0132+d),(.018-d,0),(0,.0132-d),(-.018+d,0)]]
                quads = [(0,1,4),(1,5,4),(1,2,5),(2,6,5),(2,3,6),(3,7,6),(3,0,7),(0,4,7)]
                f.add(corners,[face[::side] for face in quads],'Pewter')
    return f


def build(scene):
    frame = bpy.data.objects['EPSG 32610 · Garden frame']
    col = group(scene,'48 | IKB · Buck Fountain perimeter','BuckDetail')
    rng = random.Random(15042)
    for key in ['Coping','Joint','Damp','Pond','Hardwood','Carbon','Pewter'] + ['Leaf0_'+str(i) for i in range(4)]:
        m = bpy.data.materials['Garden | '+key]
        gm.materials[key] = m
        gm.meters[key] = m.get('metres_per_tile',1.)
    gm.basic('Scale',(.15,.157,.133),.46,title='Buck | Mineral line')
    gm.basic('Foam',(.38,.487,.485),.17,title='Buck | Aerated crests')
    for key,rgb,metal in [('Brushed',(.368,.346,.295),.49),('Rim',(.411,.422,.409),.58),
                          ('Paper',(.777,.768,.722),0),('Scraps',(.064,.249,.044),.13),
                          ('Containers',(.18,.198,.205),.11),('Recycle',(.015,.103,.334),.11)]:
        gm.basic(key,rgb,.439,metal,title='Buck | '+key)
    stone,bond,wear,panels = masonry(rng)
    wave,foam,arcs = waves(rng)
    plants = planting(rng)
    for title, form, bevel in [('Granite veneer',stone,.0028),('Coping joints',bond,0),
                              ('Stone tide marks',wear,0),('Reflected arcs',wave,0),
                              ('Aeration at jets',foam,0),('East planter fronts',plants,0)]:
        ob = gm.asset(col,'Buck detail | '+title,form,bevel,(12.25,-17.95,86.4))
        ob.parent = frame
        if form is wave:
            for p in ob.data.polygons: p.use_smooth = True
    for title,form,pos,size,angle in [
            ('IKB approach plaque',interpretation(col),(22.184,-17.51,86.401),(.09,.447,.925),.0198),
            ('Four-stream station',sorting_station(col),(5.89,-6.594,86.548),(2.254,.681,1.2),.002)]:
        ob = gm.asset(col,'Buck detail | '+title,form)
        ob.parent = frame
        ob.location = pos
        ob.rotation_euler.z = angle
        ob['collider'] = 'box'
        ob['size_m'] = size
    camera(col,'BuckEdge',(5.14,-23.12,87.91),(14.2,-17.63,87.54),25).parent = frame
    bpy.context.view_layer.update()
    return dict(meshes=8,veneer_panels=panels,ripple_arcs=arcs,shrubs=20,plaques=1,stations=1,
                colliders=2,cameras=['BuckEdge'])
