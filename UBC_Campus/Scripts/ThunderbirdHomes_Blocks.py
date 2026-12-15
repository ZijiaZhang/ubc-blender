"""Thunderbird street and courtyard shells, in garden metres. Exteriors only.

The existing GIS roofs supply the two independently enclosed wings of each
block. The five local access paths run *under* the curved corners, so a
straight downward extrusion of these roofs would block the walkways.
Sources, calibration and limits in Documentation/Research/ThunderbirdHomes.md.
"""
from math import ceil
import json
from pathlib import Path
import random

import bpy
from mathutils import Matrix, Vector
import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Mall_Residence import Wall
from Maquette import Form


ROOT = Path(__file__).resolve().parents[1]
MODULE = 'HomesMall'
# UID, name, address number, camera, courtyard entrance, two GIS tangencies,
# and an intermediate point on the rounded frontage (garden XY).
HOUSES = {
    'THR1': ('VBL10079', 'Cassiar', '6205', 'CassiarGate',
             (79.36898, -943.29198), (90.13, -960.85), (96.90, -954.24), (94.85, -958.95)),
    'THR2': ('VBL10098', 'Monashee', '6285', 'MonasheeGate',
             (-3.47642, -943.57687), (-21.20, -954.22), (-14.56, -961.05), (-19.71, -958.67)),
    'THR3': ('VBL10215', 'Selkirk', '6335', 'SelkirkGate',
             (-151.72733, -941.39736), (-140.72, -958.66), (-133.95, -951.91), (-135.99, -956.60)),
    'THR4': ('VBL10121', 'Coast', '6395', 'CoastCourt',
             (-235.71745, -940.31544), (-252.25, -952.14), (-245.33, -958.90), (-250.50, -956.53)),
    'THR5': ('VBL10122', 'Hazelton', '2410', 'HazeltonGate',
             (-238.92519, -847.52915), (-247.99, -830.37), (-254.77, -837.06), (-252.32, -831.92)),
}
VIEWS = [v[3] for v in HOUSES.values()]

# All scanned materials reuse the packed coping normal and roughness.
SCANS = {'Homes | '+name: ('Architecture/concrete_wall_007_base.jpg', tint) for name, tint in [
    ('Float finish', [1.75, 1.34, .996]), ('Sand joints', [1.19, .985, .73]),
    ('Rain shadow', [.613, .58, .486]), ('Walk units', [1.02, .995, .926]),
    ('Buff 0', [1.98, 1.157, .677]), ('Buff 1', [2.12, 1.27, .721]),
    ('Buff 2', [1.78, 1.067, .608]), ('Buff 3', [1.97, 1.22, .772]),
    ('Buff 4', [2.135, 1.411, .811]), ('Smut', [1.425, .815, .491])
]}


def materials():
    for tag, (_, tint) in SCANS.items():
        mat = bpy.data.materials['Garden | Coping'].copy()
        mat.name = tag
        ramp = next(n for n in mat.node_tree.nodes if n.type == 'MIX_RGB'
                    and n.blend_type == 'MULTIPLY' and not n.inputs[2].is_linked)
        ramp.inputs[2].default_value = (*tint, 1.)
        key = 'tb_' + tag.split(' | ')[1]
        gm.materials[key] = mat
        gm.meters[key] = 3.73
    for k, tag in [('trim', 'Campus skin | White'), ('opal', 'Barber | Opal'),
                   ('seal', 'Street | Black gasket'), ('shade', 'IBLC | Shadow'),
                   ('metal', 'Garden | Aluminium'), ('blind', 'IBLC | Blind'),
                   ('slate', 'Garden | Slate'), ('base', 'Garden | Coping')]:
        gm.materials['tb_'+k] = bpy.data.materials[tag]
        gm.meters['tb_'+k] = 2.18
    for i in range(5):
        gm.materials['tb_pane'+str(i)] = bpy.data.materials['Street | Reflected daylight '+str(i)]
        gm.meters['tb_pane'+str(i)] = 1.
    for k, rgb in [('post', (.256,.281,.29)), ('blue', (.072,.138,.201)),
                   ('door', (.333,.36,.37)), ('slot', (.073,.056,.042))]:
        gm.basic('tb_'+k, rgb, .46, .32, title='Homes | '+k)


def outlines(source, inv):
    """Recover oriented wall loops directly from Generate_Buildings.block."""
    verts = [inv @ Vector(v) for v in source['vertices']]
    z = max(v.z for v in verts)
    edges, cap = {}, Form()
    for face in source['faces']:
        a, b, c = face
        if verts[a].z == verts[b].z == verts[c].z == z:
            cap.add([verts[i] for i in face], [(0, 1, 2)], 'tb_slate')
        elif verts[a].z == verts[b].z < verts[c].z:
            assert a not in edges
            edges[a] = b
    loops = []
    while edges:
        i = start = next(iter(edges))
        poly = []
        while i in edges:
            poly.append(verts[i].xy.copy())
            i = edges.pop(i)
        assert i == start and len(poly) > 2
        loops.append(poly)
    assert len(loops) == 2
    return loops, cap, z


def pairwise(poly):
    return zip(poly, poly[1:] + poly[:1])


def build(scene):
    assert scene.unit_settings.scale_length == 1.
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    inv = world.inverted()
    survey = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    assets = {r['code']: r for r in survey if r['code'] in HOUSES}
    col = group(scene, '84 | Thunderbird · five gateways and courts', MODULE)
    col['sources'] = 'UBCV buildings, building_entraces, routes, UBC Housing photos Sep 2026 and campus observations T15/T16'
    tin = Grade(scene)

    def terrain(xy):
        return tin(*(world @ Vector((*xy, 0))).xy)

    materials()
    report = {}
    for code, (uid, name, number, view, entry, left, right, aim) in HOUSES.items():
        old, = [ob for ob in scene.objects if ob.name.startswith('BLD_'+code+'_')]
        assert old['uid'] == assets[code]['attributes']['uid'] == uid
        loops, roof, top = outlines(assets[code], inv)
        transform = inv @ old.matrix_world
        old_points = [transform @ v.co for v in old.data.vertices]
        assert abs(max(v.z for v in old_points) - top) < .005
        xy_error = max(min((v.xy-p).length for v in old_points) for ring in loops for p in ring)
        assert xy_error < .005, (code, xy_error)
        info = report[code] = dict(uid=uid, roof_m=round(top, 4), windows=0, doors=0, bricks=0,
                                   boxes=0, studs=0, camera=view, max_xy_m=round(xy_error, 6))
        rng = random.Random(int(uid[3:]))
        entry = Vector(entry)
        front = (Vector(aim) - entry).normalized()
        side = Vector((-front.y, front.x))
        axis = Wall(entry, entry+side)
        plinth = terrain(entry)
        origin = (*entry, plinth)
        arc_ring, rear = sorted(loops, key=lambda ps: min((p-Vector(left)).length for p in ps))
        start = min(range(len(arc_ring)), key=lambda i: (arc_ring[i]-Vector(left)).length)
        arc_ring = arc_ring[start:] + arc_ring[:start]
        stop = min(range(len(arc_ring)), key=lambda i: (arc_ring[i]-Vector(right)).length)
        arc = arc_ring[:stop+1]
        assert (arc[0]-Vector(left)).length < .015 and (arc[-1]-Vector(right)).length < .015
        opening = 1.48
        ledge = plinth + (top - plinth) * .465
        lo = min(terrain(p) for p in arc_ring + rear) - .39
        wall, trim, sashes, masonry, iron, detail, route = (Form() for _ in range(7))

        def put(label, obj, collide=False, edge=0.):
            if not obj.v:
                return None
            ob = gm.asset(col, code+' | '+label, obj, edge, origin)
            ob.parent = frame
            if edge:
                ob.modifiers[0].segments = 1
            if collide:
                ob['collider'] = 'mesh'
            return ob

        def box_stop(w, d, t, z, depth, width, height, label):
            ob = bpy.data.objects.new(code+' | '+label, None)
            col.objects.link(ob)
            ob.parent = frame
            ob.location = w.p(d,t,z)
            ob.rotation_euler.z = w.angle
            ob.empty_display_size = .045
            ob['collider'] = 'box'
            ob['size_m'] = [depth, width, height]
            info['boxes'] += 1

        def plane(f, w, d, a, b, z, h, k):
            if b-a < .002 or h-z < .002:
                return
            f.add([w.p(d,a,z), w.p(d,b,z), w.p(d,b,h), w.p(d,a,h)], [(0,1,2,3)], k)

        def nameplate(w, d, t, z, text, size):
            cv = bpy.data.curves.new(name, 'FONT')
            cv.body, cv.size, cv.align_x, cv.align_y = text, size, 'CENTER', 'CENTER'
            cv.extrude, cv.resolution_u = .003, 3
            temp = bpy.data.objects.new(text, cv)
            col.objects.link(temp)
            me = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(temp, do_unlink=True)
            bpy.data.curves.remove(cv)
            me.transform((w.rot @ Matrix(((0,0,1),(1,0,0),(0,1,0)))).to_4x4())
            me.materials.append(gm.materials['tb_trim'])
            ob = bpy.data.objects.new(code+' | '+text, me)
            col.objects.link(ob)
            ob.parent, ob.location = frame, w.p(d,t,z)

        def pane(w, t, z, width, height, n, transom, lintel):
            b = w.box
            c = z+height*.5
            plane(sashes, w, .012, t-width*.5-.04, t+width*.5+.04, z-.04, z+height+.04, 'tb_seal')
            pitch = width/n
            for j in range(n):
                a = t-width*.5+j*pitch
                plane(sashes, w, .016, a+.009, a+pitch-.009, z, z+height, 'tb_pane'+str(rng.randrange(5)))
                if rng.random() < .46:
                    drop = rng.uniform(.08,.96)*height
                    plane(sashes, w, .020, a+.028, a+pitch-.028, z+height-drop, z+height, 'tb_blind')
                    b(sashes,.024,a+pitch*.5,z+height-drop,.013,pitch-.056,.025,'tb_post')
                if j:
                    b(sashes,.047,a,c,.069,.047,height,'tb_metal')
            for u in (t-width*.5, t+width*.5):
                b(sashes,.075,u,c,.145,.056,height+.074,'tb_trim')
            for h in (z,z+height):
                b(sashes,.081,t,h,.154,width+.047,.052,'tb_trim')
            if transom:
                b(sashes,.048,t,z+height-.315,.064,width,.043,'tb_metal')
            b(sashes,.126,t,z-.051,.188,width+.108,.036,'tb_base')
            if lintel:
                b(sashes,.111,t,z+height+.105,.122,width+.114,.163,'tb_Sand joints')
                m = max(1, round((width+.114)/.081))
                for j in range(m):
                    u = t+(width+.114)*((j+.5)/m-.5)
                    plane(masonry,w,.176,u-.036,u+.036,z+height+.033,z+height+.18,'tb_Buff '+str(rng.randrange(5)))
                    info['studs'] += 1
            info['windows'] += 1

        def brick(w, a, b, z, high, areas):
            # Cut away full and partial stretcher units around recessed lights.
            for j in range(int((high-z)/.081)):
                zz = z+j*.081
                obstruct = [(s,e) for s,e,bottom,top_z in areas if zz+.072>bottom and zz<top_z]
                x = a-.111*(j%2)
                while x < b-.015:
                    s,e = max(a,x)+.005, min(b,x+.222)-.005
                    for u,v in obstruct:
                        if u<e and v>s:
                            if s<u:
                                e=u
                            else:
                                s=max(s,v)
                    if e>s+.011:
                        tag = 'tb_Smut' if j<4 and rng.random()<.28 else 'tb_Buff '+str(rng.randrange(5))
                        plane(masonry,w,.138+rng.uniform(-.002,.002),s,e,zz,zz+.073,tag)
                        info['bricks'] += 1
                    x += .222

        def address_door(w, t, main):
            z = terrain(w.p(.34,t,0).xy)+.014
            width = 1.81 if main else .97
            w.box(detail,.042,t,z+1.15,.062,width+.18,2.34,'tb_seal')
            w.box(detail,.083,t,z+1.12,.04,width,2.205,'tb_pane2' if main else 'tb_door')
            for u in ([-width*.5,0.,width*.5] if main else [-width*.5,width*.5]):
                w.box(detail,.124,t+u,z+1.13,.117,.084,2.26,'tb_trim')
            for zz,h in ((.116,.212),(2.164,.105),(2.32,.065)):
                w.box(detail,.128,t,z+zz,.122,width+.08,h,'tb_trim')
            for s in ((-1,1) if main else (1,)):
                u = t+s*(.111 if main else .366)
                w.rod(detail,.263,u,z+.855,.263,u,z+1.391,.019,'tb_metal')
                for h in (.88,1.368):
                    w.rod(detail,.132,u,z+h,.266,u,z+h,.018,'tb_metal')
            for s in (-1,1):
                u = t+s*(.5*width+.29)
                w.box(detail,.192,u,z+1.832,.124,.128,.271,'tb_opal')
                for h in (1.701,1.833,1.965):
                    w.box(detail,.248,u,z+h,.038,.147,.023,'tb_metal')
            if main:
                for s in (-1,1):
                    u = t+s*1.289
                    w.box(detail,.291,u,z+1.269,.309,.176,2.541,'tb_trim')
                    w.box(detail,.077,u+s*.258,z+1.26,.062,.421,2.21,'tb_pane3')
                w.box(detail,.803,t,z+2.648,1.612,3.597,.198,'tb_post')
                w.box(detail,.803,t,z+2.778,1.683,3.712,.066,'tb_trim')
                nameplate(w,1.622,t,z+2.65,'6335  THUNDERBIRD  CRESCENT',.165)
                # Bent, continuous white steel rack to the right of the lobby.
                c = t+3.58
                zz = terrain(w.p(.98,c,0).xy)
                for s in (-1,1):
                    v = c+s*1.084
                    w.rod(iron,.47,v,zz+.051,1.368,v,zz+.051,.028,'tb_trim')
                    w.rod(iron,1.368,v,zz+.051,1.03,v,zz+.803,.028,'tb_trim')
                w.rod(iron,1.03,c-1.084,zz+.803,1.03,c+1.084,zz+.803,.028,'tb_trim')
                for j in range(7):
                    v = c-.924+j*.298
                    for y in (v,v+.149):
                        w.rod(iron,1.03,y,zz+.789,.735,y,zz+.535,.012,'tb_trim')
                    w.rod(iron,.735,v,zz+.535,.735,v+.149,zz+.535,.012,'tb_trim')
                box_stop(w,.948,c,zz+.392,.885,2.226,.847,'Rack')
            info['doors'] += 1
            return t-width*.5-.11,t+width*.5+.11,z-.23,z+2.411

        def elevation(a, b, bottom, courtyard=False, arc_face=False):
            w = Wall(a,b)
            length = w.w
            # The supporting plane doubles as a low triangle pedestrian collider.
            plane(wall,w,0.,0.,length,bottom,top,'tb_shade')
            w.box(trim,.067,length*.5,top-.059,.387,length+.036,.119,'tb_metal')
            w.box(trim,.105,length*.5,top-.155,.267,length+.025,.066,'tb_trim')
            if not arc_face and length>6.:
                for j in range(max(1,round(length/2.5))):
                    w.box(trim,.263,(j+.5)*length/max(1,round(length/2.5)),top-.055,.014,.012,.108,'tb_post')
            if length < .032:
                return
            base = terrain((a+b)*.5)
            step = (top-base-.14)/4
            cut = []
            doors = []
            if code=='THR3' and (a-Vector((-134.128,-941.803))).length < .04:
                for target, main in [((-135.10905,-939.55151),True),((-130.83488,-913.81499),False)]:
                    t = (Vector(target)-a).dot((b-a).normalized())
                    gap = address_door(w,t,main)
                    cut.append(gap)
                    doors.append(t)
                    info['lobby_shift_m' if main else 'secondary_shift_m'] = round((w.p(.103,t,0).xy-Vector(target)).length,4)

            # Ground-level private doors and alternating ribbon/punched windows
            # are typological estimates. No invented balcony slabs.
            if arc_face:
                # Two stories over the covered walk. Closely spaced silver
                # mullions track the surveyed curvature from chord to chord.
                for k in range(2):
                    pitch = (top-bottom)*.5
                    sill = bottom+(.82 if k==0 else .57)
                    head = bottom+pitch-(.62 if k==0 else .44)
                    width = length-(.389 if k==0 else .173)
                    pane(w,length*.5,sill,width,head-sill,2,False,False)
                    cut.append(((length-width)*.5-.033,(length+width)*.5+.033,sill-.03,head+.03))
                    bottom += pitch
                bottom -= pitch*2
            elif length>2.29:
                n = max(1,round(length/(3.07 if courtyard else 3.46)))
                p = length/n
                for level in range(4):
                    z = base+step*level
                    if z+step-.35 < bottom+.9:
                        continue
                    full = level==3 and length>14 and not courtyard
                    for j in range(n):
                        t = (j+.5)*p
                        if level==0 and any(abs(t-x)<p*.52+1.64 for x in doors):
                            continue
                        if level==0 and length>13 and (j+int(code[-1]))%(3 if courtyard else 6)==1:
                            cut.append(address_door(w,t,False))
                            continue
                        if level==0:
                            # The ground floor drops across the west end of the site.
                            sill = max(terrain(w.p(.19,t,0).xy)+.56,z+.64)
                        else:
                            sill = z+(.569 if full else .823)
                        head = z+step-(.414 if level==3 else .601)
                        height = head-sill
                        if height < .7 or sill < bottom+.055:
                            continue
                        wide = full or level==2 or (j+level)%4==2
                        wide_lite = min(p-.278,2.708)
                        width = (p-.106 if full else wide_lite) if wide else min(1.223,p-.571)
                        pane(w,t,sill,width,height,(3 if width>2.5 else 2 if wide else 1),not wide,level<2)
                        cut.append((t-width*.5-.033,t+width*.5+.033,sill-.03,head+.03))
            if length>12. and not arc_face and bottom<base:
                for u in (.116,length-.116):
                    toe = terrain(w.p(.213,u,0).xy)+.171
                    w.rod(trim,.209,u,toe,.209,u,top-.169,.041,'tb_post')
                    for j in range(4):
                        w.box(trim,.213,u,toe+.69+step*j,.109,.124,.044,'tb_metal')
            # Only visible wall panels occupy the front plane. A clear reveal
            # remains between the brick edge and the glass plane.
            bottom_joint = min([max(bottom,base+.266)] +
                               [max(bottom,low) for _,_,low,_ in cut])
            if bottom < bottom_joint:
                plane(trim,w,.088,0,length,bottom,bottom_joint,'tb_Rain shadow')
            band = top-step*2 if length>13. and not courtyard else top-.176
            finish = 'tb_Float finish' if arc_face or length<2.29 else 'tb_Buff 1'
            brick_end = min(band,base+(3.96 if courtyard else 5.97))
            drawn = length>=2.29 and not arc_face and brick_end>bottom_joint+.09
            if drawn:
                brick(w,0.,length,bottom_joint,brick_end,cut)
            levels = sorted(set([bottom_joint, top, band, brick_end] +
                                [z for area in cut for z in area[2:] if bottom_joint<z<top]))
            for z,h in zip(levels,levels[1:]):
                if z<bottom_joint-.001:
                    continue
                left_edge = 0.
                tag = ('tb_Sand joints' if drawn and z<brick_end else
                       'tb_Float finish' if z>=band else finish)
                for u,v,low,high in sorted(cut):
                    if z>=high or h<=low:
                        continue
                    plane(trim,w,.128,left_edge,u,z,h,tag)
                    left_edge = max(left_edge,v)
                plane(trim,w,.128,left_edge,length,z,h,tag)

        # The cap retains the GIS perimeter. Four chord groups on the rounded
        # ends approximate the glazed wall just inside that perimeter.
        marks = [round(stop*j/4) for j in range(5)]
        bays = [arc[j] for j in marks]
        def station(p):
            return (p-entry).dot(front)

        def offset(p):
            return (p-entry).dot(side)

        def loc(d,t):
            return entry+front*d+side*t

        def skin_join(poly, through=False):
            for j,p in enumerate(poly):
                a,b = Wall(poly[j-1],p), Wall(p,poly[(j+1)%len(poly)])
                x,y = a.p(.128,a.w,0).xy,b.p(.128,0.,0).xy
                if (x-y).length > .005:
                    # At the two openings let the reveal return to the
                    # jamb above pedestrian height.
                    floor = ledge if through and (abs(offset(p))<opening+.015 or
                             (station(p)>17 and abs(offset(p))<6.5)) else lo
                    w = Wall(x,y)
                    plane(trim,w,0.,0.,w.w,floor,top,'tb_Float finish')

        skin_join(rear)
        for a,b in pairwise(rear):
            elevation(a,b,lo,True)
        body = bays + arc_ring[stop+1:]
        skin_join(body,True)
        jambs = {}
        for j,(a,b) in enumerate(pairwise(body)):
            if j<4:
                elevation(a,b,ledge,arc_face=True)
                w = Wall(a,b)
                w.box(trim,.072,w.w*.5,ledge+.039,.224,w.w+.067,.219,'tb_post')
                w.box(trim,.153,w.w*.5,ledge+.166,.076,w.w+.035,.042,'tb_trim')
                continue
            if max(station(a),station(b))>4.5 or min(abs(offset(a)),abs(offset(b)))>opening and offset(a)*offset(b)>0:
                elevation(a,b,lo,station((a+b)*.5)<3.5)
                continue
            # Split the inner diagonal at both jambs even when a short
            # intermediate GIS edge lies completely above the passage.
            points = [a,b]
            for s in (-1,1):
                oa,ob = offset(a)-s*opening,offset(b)-s*opening
                if oa*ob<0:
                    v = a.lerp(b,oa/(oa-ob))
                    points.append(v)
                    jambs[s] = station(v)
            points.sort(key=lambda p:(p-a).length)
            for u,v in zip(points,points[1:]):
                elevated = abs(offset((u+v)*.5))<opening
                elevation(u,v,ledge if elevated else lo,True)
        assert len(jambs)==2, (code,jambs)
        info['courtyard_edge_m'] = [round(jambs[s],4) for s in (-1,1)]

        # Looking outwards along the path, up to the last 5 m are flared
        # into the full span between the two brick wings.
        rear_station = min(station(arc[0]),station(arc[-1]))-4.98
        mouths = []
        for s,end in ((-1,arc[0]),(1,arc[-1])):
            t = offset(end)
            assert t*s>3.
            pts = [end,loc(rear_station,t),loc(rear_station,opening*s),loc(jambs[s],opening*s)]
            mouths.append(pts)
            if s>0:
                pts = pts[::-1]
            for j,(a,b) in enumerate(zip(pts,pts[1:])):
                w = Wall(a,b)
                plane(wall,w,0.,0.,w.w,lo,ledge,'tb_Buff 2')
                w.box(trim,.036,w.w*.5,(plinth+.39+lo)*.5,.078,w.w,plinth+.39-lo,'tb_Rain shadow')
                if w.w>8.:
                    w.box(trim,.079,w.w*.5,plinth+1.231,.092,w.w,.087,'tb_post')
                    for i in range(3):
                        u = w.w*(i+.5)/3.
                        w.box(detail,.095,u,plinth+2.63,.112,.143,.309,'tb_opal')
                        for zz in (-.135,.135):
                            w.box(detail,.138,u,plinth+2.63+zz,.078,.159,.036,'tb_post')
                elif w.w>2.37:
                    pane(w,w.w*.5,plinth+.79,min(1.79,w.w-.418),1.423,2,True,True)
            # Seal the narrow reveal where the walk exits the angled court.
            axis.box(trim,jambs[s],s*opening, (plinth+ledge)*.5,.252,.177,ledge-plinth+.41,'tb_base')

        # Roof underside with nested downlights and joints. Reverse winding
        # for the downward face, with a separate tongue over the passage.
        ceiling = [mouths[0][1]]+arc+[mouths[1][1]]
        roof.add([Vector((*p,ledge)) for p in ceiling],
                 [tuple(reversed(range(len(ceiling))))],'tb_Walk units')
        roof.add([Vector((*p,ledge)) for p in [mouths[0][3],mouths[0][2],mouths[1][2],mouths[1][3]]],
                 [(3,2,1,0)],'tb_Walk units')
        for i in range(5):
            d = 1.4+i*3.51
            axis.box(detail,d,0,ledge-.03,.233,.779,.063,'tb_opal')
            axis.box(detail,d+.189,0,ledge-.009,.016,opening*2,.022,'tb_slot')

        length = max(station(p) for p in arc)
        post_d = length-1.353
        for s in (-1,1):
            t = s*1.864
            z = terrain(loc(post_d,t))
            axis.box(iron,post_d,t,z+.17,.639,.731,.461,'tb_base')
            for j in range(2):
                axis.box(iron,post_d,t,z+.463+j*.108,.531-j*.095,.569-j*.095,.113,'tb_post')
            axis.box(iron,post_d,t,(ledge+z+.604)*.5,.366,.352,ledge-z-.543,
                     'tb_blue' if code in ('THR4','THR5') else 'tb_post')
            axis.box(iron,post_d,t,ledge-.074,.489,.486,.163,'tb_metal')
            box_stop(axis,post_d,t,(ledge+z)*.5,.639,.731,ledge-z+.134,'Gateway pier')
        address = number+(' WEST MALL' if code=='THR5' else ' THUNDERBIRD CRESCENT')
        if code=='THR3':
            # The sign is on the projecting centre strip, at the soffit edge.
            axis.box(detail,length+.193,0,ledge+.042,.091,3.84,.236,'tb_post')
            nameplate(axis,length+.247,0,ledge+.041,address,.187)

        # Follow the actual TIN under the arch with small staggered pavers.
        # TIN is the walking surface everywhere except the top of a flight.
        steps = {'THR5':(22.57,3,.886),'THR4':(22.18,8,.343)}.get(code)
        path_end = steps[0] if steps else length+1.541
        rows = ceil((path_end+1.5)/.248)
        for row in range(rows):
            d = -1.5+row*(path_end+1.5)/rows
            e = d+(path_end+1.5)/rows-.008
            for j in range(-4,5):
                left_t = max(-1.39,j*.3475-(row%2)*.17375)+.004
                right_t = min(1.39,(j+1)*.3475-(row%2)*.17375)-.004
                if right_t-left_t<.008:
                    continue
                pts = [loc(s,u) for s,u in ((d,left_t),(e,left_t),(e,right_t),(d,right_t))]
                route.add([Vector((*p,terrain(p)+.009)) for p in pts],[(0,1,2,3)],
                          rng.choice(['tb_Walk units','tb_Walk units','tb_base']))
        if steps:
            start_d,n,pitch = steps
            end_d = start_d+n*pitch
            z0,z1 = terrain(loc(start_d,0))+.044,terrain(loc(end_d,0))+.029
            rise = (z0-z1)/n
            # A gentle surveyed approach may already be flat after TIN
            # grading. Never add stairs if the terrain cannot support them.
            if .035<rise<.203:
                flight = Form()
                # Continuous sloped collision between TIN contacts. Risers
                # are visual, avoiding catches on small nosings.
                flight.add([axis.p(d,u,h) for d,u,h in ((start_d,-2.18,z0),(end_d,-2.18,z1),
                           (end_d,2.18,z1),(start_d,2.18,z0))],[(0,1,2,3)],'tb_base')
                put('Stair support',flight,True)
                for j in range(n):
                    dc = start_d+(j+.5)*pitch
                    h = z0-j*rise
                    axis.box(detail,dc,0,h-.146,pitch,4.41,.292,'tb_Walk units')
                    axis.box(detail,dc+.5*pitch,0,h-.022,.029,4.41,.039,'tb_base')
                for s in (-1,1):
                    u = s*2.048
                    rail = [(start_d-.381,z0+.917),(start_d,z0+.917),(end_d,z1+.917),(end_d+.326,z1+.917)]
                    for d,z in (rail[0],rail[-1]):
                        axis.rod(iron,d,u,terrain(loc(d,u))-.18,d,u,z,.026,'tb_trim')
                    for (d,z),(d2,z2) in zip(rail,rail[1:]):
                        axis.rod(iron,d,u,z,d2,u,z2,.026,'tb_trim')
                    box_stop(axis,(start_d+end_d)*.5,u,(z0+z1)*.5+.459,end_d-start_d+.708,.074,.946,'White return rail')
                info['flight'] = [n,round(rise,4),round(z0,4),round(z1,4)]

        # Public access path test endpoints in Garden XY, with local support
        # references since a vertical ray from the sky hits the upper rooms.
        a,b = loc(-2.45,0), loc((steps[0]+steps[1]*steps[2]+.74) if steps else length+2.25,0)
        info['walk'] = [round(x,4) for x in (*a,*b,0.,terrain(a),terrain(b))]
        # Offset from the stems flanking the frontage in the campus tree
        # inventory. Avoid a direct sight line through the closest trunk.
        back, lateral = {'THR1':(9.,-2.), 'THR2':(12.75,-6.),
                         'THR5':(10.,7.)}.get(code,(12.71,1.37))
        eye = loc(length+back,lateral)
        dest = loc(length-1.5,0)
        we = terrain(eye)+1.654
        camera(col,view,(*eye,we),(*dest,plinth+(top-plinth)*.379),
               16.29 if code=='THR1' else 20.9).parent = frame
        info['camera_grid'] = [round(x,4) for x in (*eye,we)]
        put('GIS roof and gateway soffits',roof,True)
        shell = put('Enclosure with open through path',wall,True)
        shell['replaces_uid'] = uid
        put('Running and soldier courses',masonry)
        put('Spandrels flashings and sill panels',trim)
        put('Silver frames and recessed lights',sashes)
        put('Thresholds and lighting',detail,edge=.002)
        put('Columns and rails',iron,edge=.003)
        put('Paved walk',route)
    bpy.context.view_layer.update()
    return report
