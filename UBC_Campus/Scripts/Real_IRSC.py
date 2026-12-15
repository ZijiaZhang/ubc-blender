"""IRSC • exterior only. Use build(collection) inside Blender.

Coordinates are expressed in Geo.plaza metres, with absolute elevations.
For dimensions, datum choices and references see Documentation/IRSC.md.
"""
from math import ceil
from random import Random

import bpy
from mathutils import Vector


def _material(name, rgb, roughness, metal=0., texture=None, relief=0.):
    """Simple PBR defaults and fine variation measured in model metres."""
    m = bpy.data.materials.new("IRSC_" + name)
    m.diffuse_color = (*rgb, 1.)
    m.roughness = roughness
    m.metallic = metal
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*rgb, 1.)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = roughness
    if texture is None:
        return m

    def node(kind, x, y):
        n = nodes.new('ShaderNode' + kind)
        n.location = x, y
        return n
    tex = node('TexCoord', -1080, 170)
    stretch = node('VectorMath', -880, 170)
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = texture
    link(tex.outputs['Object'], stretch.inputs[0])
    noise = node('TexNoise', -660, 230)
    noise.inputs['Scale'].default_value = 1.
    noise.inputs['Detail'].default_value = 5.
    noise.inputs['Roughness'].default_value = .62
    link(stretch.outputs[0], noise.inputs[0])
    ramp = node('ValToRGB', -415, 230)
    for e, pos, multiplier in zip(ramp.color_ramp.elements, (.22, .79), (.46, 1.6)):
        e.position = pos
        e.color = (*(v*multiplier for v in rgb), 1.)
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs['Base Color'])
    if relief:
        micro = node('TexNoise', -655, -90)
        micro.inputs['Scale'].default_value = 5.
        micro.inputs['Detail'].default_value = 3.
        link(stretch.outputs[0], micro.inputs[0])
        bump = node('Bump', -335, -125)
        bump.inputs['Distance'].default_value = relief
        bump.inputs['Strength'].default_value = .30
        link(micro.outputs[0], bump.inputs['Height'])
        link(bump.outputs[0], bs.inputs['Normal'])
    return m


def _age(m, stain, scale, *, roof_axis=None, damp=False):
    """Broken washes of oxide and timber silvering, over the original grain."""
    tree = m.node_tree
    link = tree.links.new
    bs = tree.nodes.get('Principled BSDF')
    base = bs.inputs['Base Color'].links[0].from_socket
    source = tree.nodes.get('Texture Coordinate').outputs['Object']

    def node(kind,x,y,label):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = x,y
        n.label = label
        return n

    def remap(value, limits, output, x,y,label):
        n = node('MapRange',x,y,label)
        link(value,n.inputs[0])
        for pin,v in zip(n.inputs[1:5], (*limits,*output)):
            pin.default_value=v
        return n.outputs[0]

    stretch = node('VectorMath',-1780,751,'Rain direction')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = scale
    link(source,stretch.inputs[0])
    noise = node('TexNoise',-1560,751,'Uneven exposure')
    noise.inputs['Scale'].default_value = 1.
    noise.inputs['Detail'].default_value = 6.
    noise.inputs['Roughness'].default_value = .64
    link(stretch.outputs[0],noise.inputs[0])
    amount = remap(noise.outputs[0],(.41,.77),(.02,.54),-1310,751,'Patchy wash')
    if roof_axis is not None or damp:
        split = node('SeparateXYZ',-1930,1210,'Panel coordinate')
        link(source,split.inputs[0])
        if roof_axis is not None:
            # Roof module origin at B. Match the membrane creases every 0.50 m.
            offset = node('Math',-1680,1210,'Roof grid in metres')
            offset.operation = 'ADD'
            offset.inputs[1].default_value = _pts['B'][roof_axis]
            link(split.outputs[roof_axis],offset.inputs[0])
            fold = node('Math',-1480,1210,'Distance to fold')
            fold.operation = 'PINGPONG'
            fold.inputs[1].default_value = .25
            link(offset.outputs[0],fold.inputs[0])
            strip = remap(fold.outputs[0],(.008,.074),(.46,0),-1260,1210,'Water at seam')
        else:
            strip = remap(split.outputs['Z'],(.10,.82),(.40,0),-1260,1210,'Splash zone')
        edge = node('Math',-998,1130,'Broken edge')
        edge.operation = 'MULTIPLY'
        link(strip,edge.inputs[0])
        link(noise.outputs[0],edge.inputs[1])
        add = node('Math',-764,884,'Exposed surface')
        add.operation = 'ADD'
        add.use_clamp = True
        link(edge.outputs[0],add.inputs[0])
        link(amount,add.inputs[1])
        amount = add.outputs[0]
    mix = node('MixRGB',-335,665,'Loss of colour')
    link(amount,mix.inputs[0])
    link(base,mix.inputs[1])
    mix.inputs[2].default_value = (*stain,1.)
    link(mix.outputs[0],bs.inputs['Base Color'])
    rough = remap(amount,(0,.57),(m.roughness-.05,min(.9,m.roughness+.14)),
                  -555,977,'Loss of polish')
    link(rough,bs.inputs['Roughness'])
    return m


class _Part:
    """Batch like solids, keeping materials, UV scale and module origins."""
    def __init__(self, name, bevel=.004):
        self.name = name
        self.bevel = bevel
        self.verts, self.faces, self.mids, self.mats = [], [], [], []

    def _solid(self, lower, upper, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        i, n = len(self.verts), len(lower)
        self.verts.extend(lower)
        self.verts.extend(upper)
        self.faces.extend([tuple(reversed(range(i, i+n))), tuple(range(i+n, i+n+n))])
        for k in range(n):
            a, b = i+k, i+(k+1)%n
            self.faces.append((a, b, b+n, a+n))
        self.mids.extend([self.mats.index(mat)]*(n+2))

    def box(self, mat, x1, x2, y1, y2, bottom, top):
        assert x1 < x2 and y1 < y2
        ring = ((x1, y1), (x2, y1), (x2, y2), (x1, y2))
        def corners(z):
            return [(x,y,z(x,y) if callable(z) else z) for x,y in ring]
        lower, upper = corners(bottom), corners(top)
        assert all(a[2] < b[2] for a,b in zip(lower, upper)), (self.name, lower, upper)
        self._solid(lower, upper, mat)

    def beam(self, mat, a, b, w, h=None):
        a, b = Vector(a), Vector(b)
        n = (b-a).normalized()
        u = Vector((0,0,1)) if abs(n.z) < .99 else Vector((1,0,0))
        u = u.cross(n).normalized()
        v = n.cross(u)
        u, v = u*(w/2), v*((h or w)/2)
        def end(p):
            return [tuple(p+i*u+j*v) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self._solid(end(a), end(b), mat)

    def finish(self, col):
        m = bpy.data.meshes.new("IRSC_" + self.name)
        for mat in self.mats:
            m.materials.append(mat)
        origin = Vector(self.verts[0])
        m.from_pydata([Vector(p)-origin for p in self.verts], [], self.faces)
        m.polygons.foreach_set("material_index", self.mids)
        uv = m.uv_layers.new(name='Metric')
        for face in m.polygons:
            axis = max(range(3), key=lambda i: abs(face.normal[i]))
            x,y = ((1,2),(0,2),(0,1))[axis]
            repeat_m = self.mats[face.material_index].get('metres_per_tile',1.)
            for i in face.loop_indices:
                c = m.vertices[m.loops[i].vertex_index].co
                uv.data[i].uv = c[x]/repeat_m, c[y]/repeat_m
        m.update()
        obj = bpy.data.objects.new(m.name, m)
        col.objects.link(obj)
        obj.location = origin
        obj['BLDG_UID'] = 'VBL10109'
        obj['BLDG_CODE'] = 'IRSC'
        if self.bevel:
            bevel = obj.modifiers.new("Edge glints", 'BEVEL')
            bevel.width = self.bevel
            bevel.segments = 2
            bevel.use_clamp_overlap = False
            bevel.harden_normals = True
            bevel.limit_method = 'ANGLE'
        return obj


# A1.02 roof breaks registered to the UBC GIS drip line. Triangles also
# define the underside elevation used to fit individual sloping head rails.
_pts = dict(A=(-39.167,-24.445,87.90), B=(-34.06,-24.478,87.0),
            C=(-8.561,-24.643,89.0), D=(-9.639,-32.749,88.50),
            E=(-9.364,-39.659,88.75), F=(-21.04,-39.633,88.0),
            G=(-34.06,-39.605,88.0), H=(-39.963,-39.592,89.0),
            I=(-38.474,-30.239,88.12), J=(-21.04,-32.749,87.54))
_triangles = ('BAI','BIG','GIH','BCJ','JCD','BJG','GJF','JDE','JEF')


def _height(x,y):
    nearest, height = -1e6, 0
    for tri in _triangles:
        (a,b,c),(d,e,f),(g,h,i) = [_pts[p] for p in tri]
        det = (e-h)*(a-g)+(g-d)*(b-h)
        u = ((e-h)*(x-g)+(g-d)*(y-h))/det
        v = ((h-b)*(x-g)+(a-g)*(y-h))/det
        w = 1-u-v
        if min(u,v,w) > nearest:
            nearest, height = min(u,v,w), u*c+v*f+w*i
            if nearest >= -1e-6:
                return height
    return height


def _soffit(x,y):
    return _height(x,y)-.315


def build(collection):
    """Add independent modules to the caller's scene. No world or file changes."""
    rng = Random(10109)
    copper = _age(_material('Oxidised_copper', (.21,.086,.050), .53, .63,
                            (1.1,1.4,3), .00042), (.07,.064,.051), (7,7,.93))
    cap = _age(_material('Folded_copper', (.30,.132,.065), .43, .68, (4,4,2),
                         .00027), (.060,.073,.058), (3,3,1.5))
    drip = _age(_material('Copper_drip', (.158,.075,.042), .56, .53, (4,4,1.7),
                          .0004), (.052,.085,.071), (6,6,.87))
    sheet_mats = [_age(_material('Copper_sheets_'+name, (.221,.087,.048), .51, .67,
                                 (1.17,1.27,3), .00042), (.06,.061,.049), scale,
                       roof_axis=i)
                  for i,(name,scale) in enumerate([('NS',(2.62,.52,1.)),
                                                   ('EW',(.52,2.62,1.))])]
    fir = _age(_material('Glulam_Douglas_fir', (.445,.237,.104), .55, 0, (75,65,2.3),
                         .00068), (.165,.141,.106), (9,9,.91), damp=True)
    clt = _age(_material('Soffit_lamellas', (.492,.272,.131), .60, 0, (1.5,57,11),
                         .0006), (.262,.191,.125), (.45,4,1))
    cedar = [_material('Cedar_char_%02d'%i, (v*1.08,v,v*.94), .66, 0,
                     (45,65,1.25), .0016) for i,v in enumerate((.021,.027,.034,.045))]
    for m in cedar:
        m.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.23
        _age(m, (.058,.057,.054), (4.6,4.6,.71), damp=True)
    # Match the garden's scanned finishes if the parent scene has loaded them.
    concrete = bpy.data.materials.get('Garden | Cast')
    coping = bpy.data.materials.get('Garden | Coping')
    if concrete is None:
        concrete = _material('Exposed_concrete', (.347,.325,.293), .76, 0, (3,3,3), .004)
    steps = [coping] if coping else [
        _material('Tread_%02d'%i, (v,v*.974,v*.92), .72, 0, (10,10,10), .0025)
        for i,v in enumerate((.39,.44,.465))]
    mull = _material('Black_anodised', (.018,.021,.023), .31, .43)
    dark = _material('Shadow_joint', (.009,.008,.007), .83)
    steel = _material('Brushed_inox', (.38,.39,.389), .33, .85)
    # Tinted exterior IGU approximation with reflected scenery. No interior.
    glass = []
    for i, rgb in enumerate(((.025,.045,.052),(.034,.049,.050),(.038,.056,.061),
                             (.036,.045,.045),(.029,.044,.048))):
        mat = _material('Solar_glazing_%02d'%i, rgb, .078+i*.008, .35)
        bs = mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['IOR'].default_value = 1.52
        bs.inputs['Coat Weight'].default_value = .68
        bs.inputs['Coat Roughness'].default_value = .04
        # Millimetre-scale bowing in sealed panes breaks up reflected tree crowns.
        tree = mat.node_tree
        coord = tree.nodes.new('ShaderNodeTexCoord')
        coord.location = -890,130
        waves = tree.nodes.new('ShaderNodeTexNoise')
        waves.location = -668,130
        waves.inputs['Scale'].default_value = .736+.05*i
        waves.inputs['Detail'].default_value = .5
        bump = tree.nodes.new('ShaderNodeBump')
        bump.location = -363,130
        bump.inputs['Distance'].default_value = .005
        bump.inputs['Strength'].default_value = .57
        tree.links.new(coord.outputs['Object'],waves.inputs[0])
        tree.links.new(waves.outputs[0],bump.inputs['Height'])
        for pin in ('Normal','Coat Normal'):
            tree.links.new(bump.outputs[0],bs.inputs[pin])
        glass.append(mat)
    roof, underside = _Part('Butterfly_roof',0), _Part('CLT_overhang',0)
    ribs, flash = _Part('Membrane_folds',.001), _Part('Fascia',.003)
    for tri in _triangles:
        a,b,c = [Vector(_pts[i]) for i in tri]
        if (b-a).cross(c-a).z < 0:
            b,c = c,b
        def sheet(d):
            return [(x,y,z-d) for x,y,z in (a,b,c)]
        # Half-metre membrane widths. Align every segment across common edges.
        axis = 1 if tri in ('BAI','BIG','GIH','JDE','JEF') else 0
        roof._solid(sheet(.103), sheet(0), sheet_mats[axis])
        underside._solid(sheet(.315), sheet(.103), clt)
        values = [p[axis] for p in (a,b,c)]
        for t in range(ceil(min(values)*2),ceil(max(values)*2)):
            hits = []
            for p,q in ((a,b),(b,c),(c,a)):
                if min(p[axis],q[axis]) <= t/2 < max(p[axis],q[axis]):
                    hits.append(p.lerp(q, (t/2-p[axis])/(q[axis]-p[axis])))
            if len(hits)==2 and (hits[0]-hits[1]).length > .03:
                ribs.beam(drip, *hits, .023, .035)
    for i,j in zip("ABCDEFGHI","BCDEFGHIA"):
        p,q = Vector(_pts[i]), Vector(_pts[j])
        for d,w,h,mat in ((.148,.088,.31,copper),(.025,.106,.05,cap),(.304,.10,.023,drip)):
            dz = Vector((0,0,d))
            flash.beam(mat,p-dz,q-dz,w,h)
    for i,j in ('BJ','JD','GB','JF'):
        flash.beam(drip,_pts[i],_pts[j],.149,.049)

    panes = _Part('Insulated_glazing',.002)
    frames = _Part('Curtain_wall',.003)
    trims = _Part('Vent_frames_and_pulls',.002)
    boards = _Part('Charred_cedar',.002)
    shell = _Part('Concrete_plinth',.009)
    wood = _Part('Inclined_glulam',.008)
    drain = _Part('Copper_scupper',.004)
    stairs = _Part('North_stairs',.007)

    def wall(a,b,fixed,z,top,count,north=1,side=False,clad=False,vents=(),door=()):
        # 'north' is the normal sign along the fixed axis.
        def span(part,mat,l,r,y,w,bot,hi):
            centre = fixed+north*y
            lo,up = centre-w/2, centre+w/2
            args = (lo,up,l,r) if side else (l,r,lo,up)
            part.box(mat,*args,bot,hi)
        if clad:
            span(boards,dark,a,b,-.12,.16,z,top)
            count = round((b-a)/.139)
        width = (b-a)/count
        for i in range(count):
            l,r = a+i*width,a+(i+1)*width
            if clad:
                span(boards,rng.choice(cedar),l+.003,r-.003,rng.uniform(-.009,.003),.073,z,top)
                continue
            span(panes,rng.choice(glass),l+.02,r-.02,0,.036,z,top)
            span(frames,mull,l-.031,l+.031,.011,.129,z,top)
            span(frames,fir,l-.052,l+.052,-.131,.163,z,top)
            if i in vents:
                for t in (85.06,85.58):
                    span(trims,mull,l,r,.057,.075,t,t+.065)
                for t in (l+.027,r-.063):
                    span(trims,mull,t,t+.036,.064,.05,85.1,85.58)
                span(trims,steel,l+.23,r-.23,.088,.022,85.54,85.561)
            if i in door:
                for t in (l+.035,r-.077):
                    span(trims,mull,t,t+.042,.057,.077,z,z+2.45)
                span(trims,mull,l,r,.072,.078,z+2.4,z+2.469)
                pull = l+.158 if i==max(door) else r-.158
                span(trims,steel,pull,pull+.033,.142,.037,z+.699,z+1.38)
                for level in (z+.73,z+1.31):
                    span(trims,steel,pull,pull+.032,.091,.12,level,level+.03)
        if clad:
            return
        span(frames,mull,b-.032,b+.032,.011,.129,z,top)
        if callable(top):
            for i in range(count):
                span(frames,mull,a+i*width,a+(i+1)*width,.012,.145,
                     lambda x,y:top(x,y)-.086,top)
        else:
            span(frames,mull,a,b,.012,.145,top-.079,top)
        span(frames,mull,a,b,.009,.151,z,z+.09)

    # Corner overhang above the garden and the exposed step-down facade.
    shell.box(concrete,-38.89,-25.57,-29.65,-24.94,84.01,84.5)
    frames.box(mull,-38.98,-25.53,-29.70,-24.91,83.985,84.54)
    wall(-38.87,-34.29,-24.985,84.5,_soffit,3,vents=(1,))
    wall(-33.79,-25.61,-24.985,84.5,_soffit,5,vents=(1,3))
    wall(-27.47,-24.98,-38.87,84.5,_soffit,2,-1,True)
    wall(-29.67,-27.47,-38.87,84.5,_soffit,1,-1,True,True)
    wall(-38.87,-36.47,-29.67,84.5,_soffit,1,-1,clad=True)
    wall(-27.46,-24.98,-25.61,84.5,_soffit,2,1,True)
    wall(-38.82,-30.8,-27.47,80.6,84.02,6,door=(3,4))
    wall(-30.8,-25.61,-27.47,80.6,84.02,4)
    wall(-25.61,-13.45,-27.47,80.6,_soffit,10)
    frames.box(mull,-25.61,-13.45,-27.535,-27.391,87.00,87.068)
    frames.box(mull,-25.61,-13.45,-27.546,-27.404,84.52,84.581)
    wall(-32.74,-27.47,-13.45,84.5,_soffit,5,1,True,door=(2,3))
    frames.box(mull,-13.504,-13.372,-32.74,-27.47,86.91,86.986)
    wall(-13.45,-11.04,-32.74,84.5,_soffit,1,clad=True)
    wall(-39.17,-32.74,-11.04,84.5,_soffit,1,1,True,True)
    wall(-20.91,-11.04,-39.17,84.5,_soffit,1,-1,clad=True)
    wall(-32.69,-20.91,-39.17,84.5,_soffit,8,-1,vents=(0,2,4,6))
    wall(-34.09,-32.69,-39.17,84.5,_soffit,1,-1,clad=True)
    wall(-36.47,-34.09,-39.17,84.5,_soffit,2,-1,door=(0,))
    wall(-39.17,-29.67,-36.47,84.5,_soffit,6,-1,True,door=(1,2))
    frames.box(mull,-36.54,-36.396,-39.17,-29.67,86.958,87.027)
    shell.box(concrete,-38.87,-13.45,-32.75,-27.51,78.45,84.49)
    shell.box(concrete,-36.47,-11.04,-39.17,-32.75,78.45,84.49)
    shell.box(concrete,-38.79,-13.39,-27.62,-27.365,79.4,80.64)

    # Copper-clad tapered rainwater collector, inclined perimeter posts and footings.
    for sign in (-1,1):
        x = -34.04 + sign*.235
        drain.beam(copper,(x,-24.56,80.64),(x+sign*.152,-24.54,86.98),.117,.863)
        drain.beam(cap,(x,-24.124,80.64),(x+sign*.152,-24.105,86.98),.127,.054)
    drain.box(dark,-34.36,-33.72,-25.13,-24.964,80.65,86.86)
    drain.box(cap,-34.52,-33.56,-25.15,-24.13,86.68,87.031)
    drain.box(concrete,-34.47,-33.60,-24.98,-23.50,80.46,80.76)
    drain.box(drip,-34.30,-33.77,-24.56,-23.45,80.75,80.79)
    for x,y,dx,dy in ((-11.98,-26.91,.62,.68),(-37.27,-38.10,-.71,-.72)):
        shell.box(concrete,x-.19,x+.19,y-.19,y+.19,83.72,84.58)
        wood.box(steel,x-.145,x+.145,y-.145,y+.145,84.55,84.75)
        for sign in (1,-1):
            xx,yy = x+dx,y+sign*dy
            wood.beam(fir,(x,y,84.68),(xx,yy,_soffit(xx,yy)+.035),.161,.245)

    # Seven short runs interleaved with the broader landings on the north side.
    for flight in range(7):
        for step in range(4):
            x = -31+2.1*flight+.302*step
            end = x+(.302 if step<3 else 1.194)
            z = 80.6+(4*flight+step+1)*3.9/28
            stairs.box(concrete,x+.004,end-.004,-27.376,-25.026,79.68,z-.076)
            for j in range(2):
                y = -27.394+j*1.198
                stairs.box(rng.choice(steps),x-.017,end-.023,y,y+1.193,z-.091,z)
    for i in range(4):
        x = -16.3+i*1.3
        stairs.box(concrete,x,x+1.294,-27.38,-25.,82.0,84.50)
    return [p.finish(collection) for p in (roof,underside,ribs,flash,panes,frames,
                                          trims,boards,shell,wood,drain,stairs)]
