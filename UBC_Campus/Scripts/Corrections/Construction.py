"""Late 2026 exterior sites, Garden metres. Keep the permit studies in the source.

No floor count is inferred from an opening date. Field drawings and photographs
guide the visible work. The temporary materials and equipment are illustrative.
"""
from math import atan2, ceil, cos, sin, tau
from random import Random

import bpy
from mathutils import Matrix, Vector

from Campus_Access import Grade
from Maquette import Form
from Corrections import common as C


# Whole modules. Keep their cameras, hide geometry and box collision proxies.
MODULES = {
    "ChildcareWestMall": ("Orchard care",),
    "LowerTowerMall": ("Planned LMP2",),
    "LowerPodiumMall": ("Planned LMPP",),
    "LowerBarsMall": ("Planned LMP1", "Planned LMP3"),
    "LowerFourMall": ("LMP4",),
    "LowerNorthMall": ("LMP5", "LMP6"),
    "LowerGardens": ("Proposed garden",),
    "GatewayNorthMall": ("Gateway North",),
    "BcrHomesMall": ("BCR7A", "BCR7B", "BCR7C"),
    "ExeterMall": ("EXH1", "EXH2"),
}


def retire(scene):
    prefixes = tuple(p + " | " for names in MODULES.values() for p in names)
    affected, colliders = [], []
    planned = list(C.objects(scene, prefixes))
    # The bus-side box proxies have no visible mesh and are not in C.objects.
    planned.extend(o for o in scene.objects if o.type == "EMPTY" and
                   o.name.startswith(("Gateway North | Lane bollard",
                                      "Gateway North | Cycle rail",
                                      "Gateway North | Waiting bench")))
    for ob in planned:
        affected.append(ob.name)
        if ob.get("collider") or ob.type == "EMPTY":
            colliders.append(ob.name)
        C.hide(ob)
    return affected, colliders


def palette():
    materials = {}
    for key, label, rgb in (
        ("dirt", "Garden | Earth", (.166, .123, .080)),
        ("base", "Garden | Grit", (.286, .270, .252)),
        ("concrete", "Lower tower | Piers", (.370, .372, .355)),
        ("damp", "Lower tower | Plinth", (.221, .220, .204)),
        ("wood", "Lower tower | Soffit", (.432, .255, .119)),
        ("birch", "Garden | Coping", (.435, .419, .383)),
    ):
        materials[key] = bpy.data.materials.get(label) or C.material("Field | " + key, rgb, .85)
    for key, rgb, rough, metal in (
        ("shade", (.048, .052, .049), .84, .03),
        ("oxide", (.183, .061, .026), .76, .37),
        ("zinc", (.341, .356, .345), .51, .56),
        ("ply", (.441, .293, .138), .79, .01),
        ("red", (.667, .095, .014), .62, .01),
        ("wrap", (.064, .141, .151), .88, .00),
        ("scrim", (.092, .137, .146), .91, .00),
        ("cloth", (.212, .239, .231), .90, .00),
        ("paint", (.793, .786, .732), .78, .00),
        ("green", (.090, .147, .039), .86, .00),
        ("olive", (.143, .191, .043), .84, .00),
        ("leaf", (.039, .082, .022), .88, .00),
    ):
        materials[key] = C.material("Field | " + key, rgb, rough, metal)
    return materials


class Site:
    def __init__(self, title, grade, seed):
        self.title = title
        self.z = grade
        self.r = Random(seed)
        self.solid, self.trim, self.mat = Form(), Form(), Form()

    def finish(self, scene, materials):
        made = []
        for title, form, solid in (("Ground", self.mat, False), ("Works", self.solid, True),
                                   ("Details", self.trim, False)):
            if not form.f:
                continue
            keys = list(dict.fromkeys(form.m))
            ids = {k: i for i, k in enumerate(keys)}
            name = "Site | " + self.title + " " + title
            ob = C.add(scene, name, form.v, form.f, [materials[k] for k in keys],
                       [ids[k] for k in form.m], collision=solid)
            ob["site_reference"] = self.title
            ob["site_period"] = "2026-12 illustrative work in progress"
            made.append(ob.name)
        return made

    def strip(self, a, b, width, surface="base", lift=.037):
        """Drape the work mat over the existing TIN. Leave pedestrian links intact."""
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        n = Vector((-d.y, d.x))
        nx, ny = ceil((b-a).length / 1.4), ceil(width / 1.4)
        vertices, faces = [], []
        for i in range(nx + 1):
            p = a.lerp(b, i/nx)
            for j in range(ny + 1):
                q = p + n * (width * (j/ny - .5))
                z = self.z(*q) + lift
                k = len(vertices)
                vertices.append((q.x,q.y,z))
                if i and j:
                    lo = k-ny-2
                    faces.extend(((lo,k-1,k),(lo,k,lo+1)))
        self.mat.add(vertices,faces,surface)

    def fence(self, path, fabric="scrim"):
        """Small independent lengths of temporary screen, leaving the site entries open."""
        for seg, (a, b) in enumerate(zip(path, path[1:])):
            a, b = Vector(a), Vector(b)
            n = ceil((b-a).length / 3.06)
            step = (b-a) / n
            r = Matrix.Rotation(atan2(step.y,step.x), 3, "Z")
            prev = None
            for i in range(n+1):
                p = a + step*i
                g = self.z(*p)
                if i or not seg:
                    self.solid.box((*p,g+.063),(.43,.34,.19),"damp",r)
                    self.solid.box((*p,g+.926),(.046,.046,1.862),"zinc",r)
                if prev is not None:
                    q, h = prev
                    for t in (.184,1.81):
                        self.trim.stem((*q,h+t),(*p,g+t),.019,.019,"zinc",5)
                    # Screen follows grade. Closed thin prism for front and back views.
                    x = (p+q)*.5
                    z = (g+h)*.5
                    tilt = r @ Matrix.Rotation(-atan2(g-h,step.length),3,"Y")
                    self.solid.box((*x,z+.972),(step.length-.037,.021,1.452),fabric,tilt)
                    if i%4 == 1:
                        for t,m in ((1.47,"red"),(1.552,"paint")):
                            self.trim.box((*p,g+t),(.055,.055,.078),m,r)
                prev = p, g

    def wall(self, a, b, height, forms=False):
        """Short shuttered concrete strips and exposed dowels. No occupied floors."""
        a, b = Vector(a), Vector(b)
        n = ceil((b-a).length/3.42)
        step = (b-a)/n
        r = Matrix.Rotation(atan2(step.y,step.x), 3, "Z")
        v = Vector((-step.y,step.x)).normalized()
        for i in range(n):
            p = a + step*(i+.5)
            ends = [self.z(*q) for q in (a+step*i, p, a+step*(i+1))]
            top, bottom = max(ends)+height, min(ends)-.23
            self.solid.box((*p,(top+bottom)*.5),(step.length-.018,.36,top-bottom),
                           "damp" if i%4 == 0 else "concrete",r)
            if forms:
                # Timber facing and strongbacks extend just above the concrete.
                for side in (-1,1):
                    q = p + v*(side*.21)
                    self.trim.box((*q,(top+bottom)*.5+.06),(step.length-.035,.054,top-bottom+.13),
                                  "wood" if i%3 else "ply",r)
                    for f in (-.408,0,.408):
                        q = p + v*(side*.27) + step*f
                        self.trim.box((*q,top-height*.5+.09),(.081,.075,height+.267),"ply",r)
            if i%3 != 1:
                for j in range(6):
                    q = p + step*((j-2.5)*.16)
                    length = self.r.uniform(.48,.84)
                    self.trim.stem((*q,top-.02),(*q,top+length),.014,.014,"oxide",5)
                    if j in (0,5):
                        self.trim.box((*q,top+length),(.064,.064,.049),"red",r)

    def bay(self, a, b, width, mode):
        """Partial ground works on the primary axis of an approved envelope."""
        a, b = Vector(a), Vector(b)
        d = (b-a).normalized()
        v = Vector((-d.y,d.x))
        r = Matrix.Rotation(atan2(d.y,d.x),3,"Z")
        def q(t,k):
            return a.lerp(b,t) + v*(width*k)
        self.strip(a, b, width, "dirt" if mode in ("form","pad") else "base")
        if mode in ("form", "pad"):
            self.strip(q(.085,.08),q(.84,.08),width*.56,"base",.066)
        self.wall(q(.036,-.419),q(.619,-.419),.414,mode=="form")
        self.wall(q(.383,.413),q(.958,.413),.688,mode!="pad")
        self.wall(q(.958,.415),q(.958,-.317),.691)
        if mode=="pad":
            return
        # Partial core return. Its height is a temporary visual convention.
        self.wall(q(.272,-.212),q(.475,-.212),1.48,True)
        self.wall(q(.272,-.212),q(.272,.221),1.48)
        m = max(2, round((b-a).length/6.8))
        for i in range(m):
            p = q((i+.5)/m,.28)
            z = self.z(*p)
            h = self.r.uniform(.45,1.21) if mode=="form" else self.r.uniform(1.46,2.16)
            self.solid.box((*p,z+.061),(1.46,1.36,.375),"damp",r)
            self.solid.box((*p,z+h*.5),(.58,.54,h),"concrete",r)
            for x in (-.164,.164):
                for y in (-.163,.163):
                    u = p + d*x + v*y
                    self.trim.stem((*u,z+h-.018),(*u,z+h+.751),.021,.021,"oxide",6)
            for t in (.155,.412,.657):
                for axis in (-1,1):
                    self.trim.box((*(p+d*(axis*.179)),z+h+t),(.017,.37,.018),"oxide",r)
                    self.trim.box((*(p+v*(axis*.179)),z+h+t),(.37,.017,.018),"oxide",r)

    def stack(self, x, y, length=3.7, angle=0.):
        r = Matrix.Rotation(angle,3,"Z")
        u = Vector((cos(angle),sin(angle)))
        p = Vector((x,y))
        z = max(self.z(*(p+u*(t*length))) for t in (-.41,0,.41))+.142
        for t in (-.362,.362):
            q=p+u*(length*t)
            self.solid.box((*q,z-.178),(.168,1.31,.36),"damp",r)
        self.solid.box((x,y,z+.233),(length,1.16,.458),"wood",r)
        for i in range(6):
            self.trim.box((x,y,z+.044+i*.072),(length+.018,1.172,.009),"shade",r)
        for t in (-.337,.337):
            self.trim.box((*(p+u*(length*t)),z+.237),(.047,1.181,.465),"wrap",r)

    def pipe(self,x,y,radius=.58):
        """Open-topped precast rings visible in UBC's November arrival photo."""
        z = self.z(x,y)
        high = z+self.r.uniform(.78,1.21)
        inner = radius-.103
        def pt(i,d,h):
            t = tau*i/16
            return x+cos(t)*d,y+sin(t)*d,h
        for i in range(16):
            for r1,h1,r2,h2,mat in ((radius,z-.11,radius,high,"concrete"),
                                    (radius,high,inner,high,"birch"),
                                    (inner,high,inner,z+.084,"damp")):
                self.solid.add([pt(i,r1,h1),pt(i+1,r1,h1),pt(i+1,r2,h2),pt(i,r2,h2)],
                               [(0,1,2,3)],mat)
        self.trim.add([pt(i,inner,z+.086) for i in range(16)],[tuple(range(16))],"shade")

    def cover(self, x, y):
        """Small arched protective sheeting and timber runners beside the forms."""
        z = self.z(x,y)
        for side in (-1.,1.):
            self.solid.box((x+side*1.31,y,z+.052),(.132,5.13,.221),"wood")
        for j in range(5):
            def arch(i,h):
                a = i*tau/20
                return (x+1.302*cos(a),y-2.41+j*.965+h,
                        z+.157+1.097*sin(a)-.057*sin(h*tau/1.93))
            for i in range(10):
                for lo,hi in ((0.,.4825),(.4825,.965)):
                    self.solid.add((arch(i,lo),arch(i,hi),arch(i+1,hi),arch(i+1,lo)),
                                   [(0,1,2,3)],"paint")
                self.trim.stem(arch(i,0),arch(i+1,0),.025,.025,"ply",5)


def orchard(site):
    # UBC soft landscape 1493 accounts for 316 m² of the 319 m² site.
    # The grass is already in the ground mesh. Keep the southeast path 692 clear.
    # Tufts on the two western grass margins only, leaving the middle mown.
    r = site.r
    for start, stop, across, height in ((.08,.32,.089,.236),(.56,.93,.112,.168)):
        for j in range(76):
            t = r.uniform(start,stop)
            x = -270.657 + 8.191*t
            y = -723.776 - 33.467*t
            margin = across+r.uniform(-.050,.043)+.022*sin(25*t)
            x += 9.0 * margin
            y += 2.22 * margin
            z = site.z(x,y) - .011
            for leaf in range(7):
                angle = leaf*2.39996 + r.random()
                u,v = cos(angle),sin(angle)
                h = r.uniform(.34,1.07)*height
                p = Vector((x+u*.043,y+v*.043,z))
                side = Vector((v,-u,0))*.012
                mid = p + Vector((u*.22,v*.22,.706))*h
                top = p + Vector((u*.72,v*.72,1.))*h
                site.trim.add((p-side,p+side,mid+side,mid-side,top),
                              [(0,1,2,3),(3,2,4)],r.choice(("leaf","olive","green")))


def lower(site):
    # DP25013. Spread the low works over the surveyed axes of all seven proposals.
    # Keep the 2026 fire hall, its approach and both courtyard camera positions clear.
    for a,b,width,mode in (
        ((-456,-328.2),(-396,-328.1),15.6,"pad"),      # LMP1
        ((-402.52,-397.6),(-402.54,-364.8),14.6,"form"), # LMP2
        ((-486.1,-391.3),(-429.6,-391.2),15.4,"pad"),  # LMP3
        ((-552.1,-375.4),(-495.8,-375.4),15.6,"form"), # LMP4
        ((-545.6,-356.9),(-545.5,-313.0),15.8,"form"), # LMP5
        ((-528.1,-312.1),(-471.3,-312.0),15.4,"form"), # LMP6
        ((-417.9,-396.5),(-417.7,-339.0),14.1,"pad"),  # LMPP
    ):
        site.bay(a,b,width,mode)
    site.strip((-410.3,-349.8),(-397.8,-349.8),24.6,"dirt")
    # Access tracks, stacked boards and concrete rings follow the Nov. 9 photo.
    site.strip((-536.5,-363.4),(-429.4,-363.3),6.17)
    site.strip((-535.5,-350.5),(-524.9,-324.6),5.71,"dirt")
    site.strip((-466.8,-359.7),(-466.1,-310.3),5.24)
    site.strip((-525.3,-332.3),(-499.8,-332.1),7.1)
    site.cover(-472.3,-344.4)
    for x,y in ((-506,-330.9),(-506,-332.3),(-506,-333.7),(-504.6,-333.7),
                (-504.6,-332.3),(-503.2,-333.7),(-480,-371),(-478.6,-371)):
        site.pipe(x,y)
    for x,y,a in ((-475.5,-355.1,.09),(-476,-357.05,.09),(-451.6,-355.8,0),
                  (-508,-350.8,1.54),(-506.1,-350.8,1.54),(-504.2,-350.8,1.54),
                  (-431.1,-372,1.54),(-486,-316.4,.04)):
        site.stack(x,y,3.9,a)
    # The work zone polygon is larger than the housing. Follow its inside edge
    # in short runs. Gaps retain access to existing routes and the heritage hall.
    for line in [
        [(-552.4,-362.6),(-552.6,-306.4),(-545,-295.8),(-502,-296)],
        [(-486,-296.2),(-399,-296.9),(-389.9,-304.2),(-389.9,-351.2)],
        [(-389.9,-363.1),(-389.9,-402.1),(-429,-402.2)],
        [(-457,-402.6),(-488,-402.7),(-495,-387.3),(-549.2,-387.3)],
    ]:
        site.fence(line)


def gateway(site):
    # DP24035. Use the actual foundation outline on the south side of the
    # exchange. A ground-level pier / wall study, no invented storey count.
    site.bay((401.4,-247.0),(452.4,-247.2),20.2,"frame")
    site.wall((441.6,-255.26),(441.6,-240.8),1.46,True)
    site.wall((441.6,-240.8),(449.8,-240.8),1.48)
    site.strip((397.8,-259.),(450.2,-259.2),3.04,"dirt")
    site.fence([(398.18,-243.2),(398.23,-235.83),(429.04,-235.91)],"cloth")
    site.fence([(436.85,-235.98),(455.14,-236.17),(455.16,-259.83),
                (442.6,-259.9)],"cloth")
    site.stack(447.9,-248.02,4.57,-.023)
    site.stack(448.1,-250.07,4.81,-.023)
    site.stack(405,-246.4,3.89,1.537)


def wesbrook(site):
    # BCR7C contains the three connected Editions II ranges. Its small fourth
    # polygon is a lift, so it does not receive an additional block.
    for a,b,w,mode in (
        ((499.7,-2258.5),(526.2,-2265.1),21.5,"frame"),
        ((504.6,-2222.61),(535.4,-2231.32),17.2,"form"),
        ((548.3,-2233.0),(569.8,-2239.28),12.8,"pad"),
        ((581.34,-2255.59),(586.33,-2238.57),12.7,"form"),
        ((535.8,-2274.1),(553.4,-2279.24),12.7,"pad"),
        ((555.1,-2278.19),(570.55,-2271.7),11.8,"form"),
    ):
        site.bay(a,b,w,mode)
    site.strip((532.8,-2256.1),(574.1,-2254.7),5.5)
    site.fence([(511.9,-2276.71),(491.9,-2271.1),(498.7,-2244.8)])
    site.fence([(500.9,-2236.86),(507.49,-2211.6),(541.82,-2221.29)])
    site.fence([(545.7,-2222.74),(596.3,-2237.23),(589.4,-2260.4)],"cloth")
    for x,y,a in ((543.6,-2258.7,.02),(544.1,-2260.28,.02),
                  (549.4,-2249.2,-.29),(553.2,-2249.9,-.29)):
        site.stack(x,y,3.32,a)


def exeter(site):
    # DP23020. Gray Avenue tower and two distinct rows of future townhouses.
    site.bay((335.44,-2223.1),(336.45,-2181.45),17.7,"frame")
    site.bay((356.2,-2165.9),(366.57,-2192.4),5.94,"pad")
    site.bay((365.18,-2233.1),(369.09,-2202.7),5.87,"pad")
    site.strip((352.1,-2229.68),(354.8,-2188.2),5.1)
    site.wall((326.8,-2193.6),(327.5,-2208.1),1.17,True)
    site.fence([(320.73,-2197.56),(320.24,-2182.65),(341.57,-2169.0)])
    site.fence([(355.1,-2160.2),(373.6,-2195.55),(374.1,-2220.3)])
    site.fence([(365.8,-2239.14),(323.16,-2226.17),(322.52,-2207.16)],"cloth")
    for x,y in ((348.7,-2212.46),(350.32,-2212.46),(351.95,-2212.46)):
        site.stack(x,y,3.5,1.552)


def sauder(site):
    # Confirmed topping out in September. Retain the permanent mass and
    # bridge. Add a limited construction screen by the west approach only.
    site.fence([(-247.1,-190.6),(-243.35,-177.7)],"cloth")
    site.fence([(-243.1,-169.23),(-244.7,-160.07)],"cloth")
    site.stack(-244.12,-184.0,3.03,1.32)


def apply(scene):
    """Select the current exterior in a clean assembly, preserving permit sources."""
    hidden, colliders = retire(scene)
    terrain = Grade(scene)
    frame = scene.objects["EPSG 32610 · Garden frame"].matrix_world.copy()

    def grade(x,y):
        point = frame @ Vector((x,y,0.))
        return terrain(point.x,point.y)

    materials = palette()
    made = []
    for name, draw, seed in (
        ("Orchard verge", orchard, 10458),
        ("Lower Mall", lower, 25013),
        ("Gateway North", gateway, 24035),
        ("Emblem and Editions", wesbrook, 24018),
        ("Exeter", exeter, 23020),
        ("Powerhouse", sauder, 23026),
    ):
        site = Site(name,grade,seed)
        draw(site)
        made.extend(site.finish(scene,materials))
    print("Current sites", len(hidden), "retired, colliders", colliders, flush=True)
    return dict(retired=hidden,colliders=colliders,added=made,modules=list(MODULES))
