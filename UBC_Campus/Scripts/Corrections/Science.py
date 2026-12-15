"""UTM registered science precinct repairs on an assembled v071 scene.

Garden dimensions and heights are metres. See Corrections/Science.md.
Only module-owned objects are changed. No scene switching or file writes.
"""
import math
import bmesh
import numpy as np
from Corrections import common as C


# Shared across the small solids. Flat materials are deliberate for new parts
# lacking a texture unwrap. The existing articulated fronts retain their UVs.
STONE, PALE, CINDER, TIN, CHAR, GLASS, LOWE, SKY, DECK, TAUPE, GREEN = range(11)


def _palette():
    return [C.material("Science wings | " + s, rgb, r, m) for s, rgb, r, m in (
        ("Buff aggregate", (.388, .338, .264), .78, 0.),
        ("Chalk concrete", (.54, .552, .535), .76, 0.),
        ("Coarse felt", (.174, .191, .196), .83, 0.),
        ("Satin zinc", (.397, .432, .459), .36, .54),
        ("Bronze return", (.057, .067, .071), .37, .37),
        ("Cool reflective glass", (.089, .154, .193), .19, .53),
        ("Bluegrey glass", (.133, .211, .247), .21, .48),
        ("Opal panels", (.43, .527, .54), .27, .28),
        ("Weathered membrane", (.412, .433, .441), .69, .08),
        ("Pewter rainscreen", (.237, .254, .25), .45, .29),
        ("Reeded panels", (.177, .287, .274), .3, .31),
    )]


class Kit:
    def __init__(self):
        self.v, self.f, self.slot = [], [], []

    def prism(self, polygon, base, top, wall, cap=None):
        """Extrude a simple plan with an optional varying top datum."""
        xy = list(polygon)
        n = len(xy)
        h = [top] * n if isinstance(top, (int, float)) else list(top)
        if sum(a*d-b*c for (a,b),(c,d) in zip(xy, xy[1:]+xy[:1])) < 0:
            xy.reverse()
            h.reverse()
        k = len(self.v)
        self.v.extend((x,y,base) for x,y in xy)
        self.v.extend((x,y,z) for (x,y),z in zip(xy,h))
        self.f.extend((k+i, k+(i+1)%n, k+n+(i+1)%n, k+n+i) for i in range(n))
        self.f.extend((tuple(reversed(range(k,k+n))), tuple(range(k+n,k+2*n))))
        self.slot.extend([wall]*(n+1)+[wall if cap is None else cap])

    def box(self, x0, x1, y0, y1, z0, z1, mat, cap=None):
        self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,mat,cap)

    def edge(self, a, b, width, z0, z1, mat):
        x,y = a
        X,Y = b
        L = math.hypot(X-x, Y-y)
        if L < .008:
            return
        u = (Y-y)*width/(2*L)
        v = (x-X)*width/(2*L)
        self.prism([(x+u,y+v),(X+u,Y+v),(X-u,Y-v),(x-u,y-v)],z0,z1,mat)

    def coping(self, ring, top, mat=TIN, width=.155):
        for a,b in zip(ring, ring[1:]+ring[:1]):
            self.edge(a,b,width,top-.076,top+.104,mat)

    def emit(self, scene, label, palette, collision=False):
        used = sorted(set(self.slot))
        return C.add(scene, label, self.v, self.f, [palette[k] for k in used],
                     [used.index(k) for k in self.slot], collision=collision)


def _modify(obj, operation):
    """Preserve the original loop data during cuts in campus coordinates."""
    obj = C.edit(obj)
    g = C.matrix(obj)
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.transform(g)
        operation(bm)
        bm.transform(g.inverted())
        bm.normal_update()
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()


def _discard(bm, faces):
    if faces:
        bmesh.ops.delete(bm, geom=faces, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')


def _forest_edges(bm):
    # Preserve four levels on the atrium and two on the workshop. Cutting
    # through the broad full-height backing sheets prevents sloping windows.
    for axis, location in [(0,17.222),(0,39.19),(1,-866.75),
                           (2,98.52),(2,102.72),(2,111.11)]:
        p = [0.,0.,0.]
        normal = p.copy()
        p[axis] = location
        normal[axis] = 1.
        geom = list(bm.verts)+list(bm.edges)+list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p, plane_no=normal,
                              clear_inner=False, clear_outer=False, dist=.0001)
    remove = []
    for f in bm.faces:
        x,y,z = f.calc_center_median()
        limit = 111.11 if x < 17.222 else (98.52 if x < 39.19 and y < -866.75 else 102.72)
        if z > limit + .0002:
            remove.append(f)
    _discard(bm,remove)


def _forestry(scene, palette):
    # Original survey edge sequence. Split at the narrow link, keeping the
    # west entrance pavilion and the gated void in the east workshop.
    west = [(-41.209,-831.884),(-41.225,-831.884),(-41.225,-892.811),
            (8.299,-892.922),(8.3,-889.222),(11.301,-889.218),
            (11.301,-884.485),(15.546,-884.488),(15.926,-885.567),
            (16.274,-886.491),(16.808,-887.501),(17.222,-888.1),
            (17.222,-831.814),(5.041,-831.789),(5.041,-831.453),
            (-2.834,-831.45),(-2.834,-832.435),(-14.512,-832.433),
            (-14.518,-831.741),(-22.555,-831.745),(-22.555,-832.396),
            (-33.548,-832.4),(-33.544,-835.457),(-34.094,-835.459),
            (-34.093,-835.887),(-41.215,-835.845)]
    drum = [(39.189,-867.834),(17.222,-867.837),(17.222,-888.1),
            (17.417,-888.381),(18.005,-889.095),(18.657,-889.736),
            (19.279,-890.323),(19.899,-890.779),(20.459,-891.154),
            (21.227,-891.66),(22.137,-892.102),(23.032,-892.434),
            (23.995,-892.737),(24.993,-892.894),(26.09,-892.951),
            (27.437,-893.004),(28.173,-892.82),(29.254,-892.62),
            (30.042,-892.408),(31.162,-891.902),(32.104,-891.397),
            (33.07,-890.645),(37.605,-886.389),(37.994,-886.772),
            (38.353,-887.061),(38.632,-887.208),(39.084,-887.418),
            (39.19,-887.44)]
    low = [(39.19,-887.44),(39.502,-887.495),(39.806,-887.533),
           (40.29,-887.574),(40.275,-894.581),(43.766,-894.577),
           (43.766,-894.23),(96.291,-894.151),(96.287,-891.632),
           (101.111,-891.624),(101.072,-866.151),(91.16,-866.167),
           (91.172,-873.245),(62.166,-873.288),(62.612,-870.958),
           (62.887,-867.927),(63.015,-865.215),(62.936,-861.511),
           (62.797,-858.764),(62.442,-855.595),(61.663,-852.261),
           (91.13,-852.234),(91.129,-858.965),(102.804,-858.967),
           (102.809,-833.004),(99.035,-832.99),(99.031,-830.03),
           (26.908,-830.166),(26.937,-853.16),(31.958,-858.208),
           (39.207,-858.176),(39.189,-867.834)]
    old = scene.objects["FSC | East laboratory"]
    ground = float(C.coords(old)[:,2].min())
    C.hide(old)
    _modify(scene.objects["FSC | Retained east elevations"], _forest_edges)
    main, trim = Kit(), Kit()
    for edge,z in ((west,111.53),(drum,100.62),(low,103.52)):
        main.prism(edge,ground,z,STONE,DECK)
        trim.coping(edge,z)
    # The upper laboratory ends above the north wall of the central atrium.
    # Its south face backs the long return of the glass roof.
    lab = [(-27.08,-866.8),(16.74,-866.8),(16.74,-833.34),(-27.08,-833.34)]
    main.prism(lab,111.497,116.41,STONE,DECK)
    trim.coping(lab,116.41)
    for j in range(16):
        x = -26.62+j*2.676
        for y in (-833.304,-866.845):
            trim.box(x,x+2.53,y-.043,y+.043,112.37,115.28,GLASS if j%3 else LOWE)
            trim.box(x+1.23,x+1.299,y-.058,y+.058,112.37,115.28,TIN)
            trim.box(x-.04,x+2.585,y-.077,y+.077,114.742,114.809,CHAR)
    for x in (-27.105,16.779):
        for j in range(10):
            y = -865.97+3.208*j
            trim.box(x-.055,x+.055,y,y+2.948,112.556,115.313,LOWE if j%4 else GLASS)
            trim.box(x-.117,x+.117,y-.06,y+3.017,115.285,115.395,TIN)
    # Centre for Advanced Wood Processing. The barrel is transverse to the
    # two low wings. Its projecting eastern return follows the curved court.
    n = 22
    for i in range(n):
        x0 = 40.33+i*.96
        x1 = x0+.96
        h0 = 105.71 + 1.367*math.sin(math.pi*i/n)
        h1 = 105.71 + 1.367*math.sin(math.pi*(i+1)/n)
        trim.prism([(x0,-894.06),(x1,-894.06),(x1,-830.32),(x0,-830.32)],
                   103.497,[h0,h1,h1,h0],TIN,PALE)
        trim.box(x0-.016,x0+.016,-894.08,-830.31,h0-.055,h0+.04,TIN)
    for y in (-891.81,-887.16,-882.51,-877.86,-873.21,-868.56,
              -863.91,-859.26,-854.61,-849.96,-845.31,-840.66,-836.01,-831.36):
        trim.box(61.23,61.567,y,y+.093,103.505,105.794,TIN)
    for j in range(2,len(drum)-1):
        a,b = drum[j],drum[j+1]
        trim.edge(a,b,.117,98.58,99.773,GREEN if j%3 else LOWE)
        trim.edge(a,b,.19,99.766,99.86,TIN)
        trim.box(a[0]-.08,a[0]+.08,a[1]-.08,a[1]+.08,98.52,99.853,CHAR)
    main.emit(scene,"FSC | Tiered forestry shell",palette,True)
    trim.emit(scene,"FSC | Clerestories curved hall and drip edges",palette)
    # Re-seat all original v071 rooflights, crossbars, grille and copings.
    fittings = scene.objects.get("FSC | Rooftop finishes")
    if fittings:
        fittings = C.edit(fittings)
        v = C.coords(fittings)
        x,y = v[:,0],v[:,1]
        labtop = (x > -27.08) & (x < 16.74) & (y > -866.8)
        v[:,2] += np.where(x>60.,103.52,np.where(labtop,116.41,111.53))-119.773
        C.set_coords(fittings,v)

def _cut_teaching(bm):
    # Three complete upper window rows above the open ground band, then
    # the setback mechanical floor. No scaling of the glass or its frit.
    z = 105.564
    geom = list(bm.verts)+list(bm.edges)+list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0,0,z), plane_no=(0,0,1),
                          clear_inner=False, clear_outer=True, dist=.0001)
    _discard(bm,[])


def _biology(scene, palette):
    main = "BIOC | North, west and teaching wing backing"
    # The zoology return, workshop, AERL, court link, paving and vegetation
    # are independently graded. The shell and visual submeshes above it
    # must move together, including the later shrouds, frit and weathering.
    keep = ("Zoology", "Pink service","Workshop","South link","AERL",
            "Court ","Thin steel","Three red","Campus envelope")
    processed = set()
    for o in C.objects(scene,("BIOL | ","BIOC | ")):
        key = o.name.split(" | ",1)[1]
        if key.startswith(keep):
            continue
        if key.endswith(("panels and glazed bands","printed patterns")):
            _modify(o,_cut_teaching)
            continue
        v = C.coords(o)
        if len(v)==0 or v[:,2].max()<97.4:
            continue
        cutoff = v[:,2]>94.25
        if key=="Inset reveals and short returns":
            # Mixed-height object touches the unchanged Zoology wing too.
            cutoff &= (v[:,1]>-350) | (v[:,0]<-31.6)
        if not np.any(cutoff):
            continue
        old = v[cutoff,2]
        if key.endswith("roof screen"):
            v[cutoff,2] = 105.52 + (old-109.475)*.087
        else:
            # Preserve grade, doors and the 4.25 m clerestory. Reconcile the
            # earlier 4.713 m repeated piers with the low north/west cornice.
            v[cutoff,2] = np.interp(old,[94.25,108.87,110.55,113.763,130.],
                                        [94.25,104.277,105.13,105.864,122.101])
        ob = C.edit(o)
        C.set_coords(ob,v)
        processed.add(ob.name)
    if not any(s.startswith(main) for s in processed):
        raise RuntimeError("Missing BiologyCourtMall shell")
    details = Kit()
    # A301 and A302. Only the central east screen rises to the high point.
    # The two shallow shoulders and darker vertical ribs read in silhouette.
    y0,y1 = -382.21,-333.42
    details.box(11.86,28.69,y0,y1,105.83,108.535,CHAR)
    details.box(13.54,27.01,y0+.81,y1-.81,108.37,110.34,TIN,DECK)
    for x in (11.815,28.735):
        for j in range(147):
            y = y0+j*(y1-y0)/147
            details.box(x-.095,x+.095,y,y+.087,105.838,108.591,TIN)
    for y in (y0,y1):
        for j in range(51):
            x = 11.86+j*(28.69-11.86)/51
            details.box(x,x+.088,y-.113,y+.116,105.841,108.568,TIN)
    for j in range(9):
        y = y0+1.53+5.519*j
        details.box(13.557,26.99,y,y+.046,110.323,110.391,PALE)
    for x0,x1,y0,y1 in [(-24.21,-5.54,-323.18,-312.78),(12.81,23.48,-323.29,-311.11)]:
        details.box(x0,x1,y0,y1,105.83,106.52,TAUPE,DECK)
        for i in range(6):
            details.box(x0-.035,x1+.035,y1-.011,y1+.094,
                        105.912+.089*i,105.944+.089*i,TIN)
    # Surveyed west wing run and its cross-service strips.
    for j in range(8):
        y = -418.52+j*11.516
        details.box(-46.43,-43.62,y,y+2.144,105.844,106.242,TAUPE,PALE)
        details.box(-45.01,-44.61,y+2.127,y+4.815,105.848,106.097,TIN)
        details.box(-38.65,-37.33,y+.055,y+1.467,105.854,106.188,TIN,CHAR)
    details.box(-47.78,-47.11,-415.42,-331.08,105.853,106.038,TIN)
    details.box(.712,1.275,-345.022,-326.977,105.423,105.883,CHAR)
    details.box(-1.034,1.29,-345.02,-326.884,105.458,105.66,CHAR)
    details.emit(scene,"BIOC | Inset roof screens and western service caps",palette)
    _greenhouse(scene,palette)


def _greenhouse(scene,palette):
    # VBST10750. The chamfered corner follows the five native UBC points.
    # Let the north face meet the garden, leaving a reveal against Zoology.
    footprint = [(-1.295,-393.864),(-26.681,-393.855),(-26.696,-377.25),
                 (-7.288,-377.239),(-1.255,-380.573)]
    body, glass = Kit(), Kit()
    body.prism(footprint,89.11,93.526,GREEN,SKY)
    # Narrow folded lights, stepped down at the clipped east end.
    for j in range(5):
        left = -26.618+j*3.835
        mid = left+1.9175
        right = left+3.835
        for a,b,za,zb in ((left,mid,93.674,94.217),(mid,right,94.217,93.674)):
            glass.prism([(a,-393.42),(b,-393.42),(b,-377.249),(a,-377.249)],
                        93.507,[za,zb,zb,za],LOWE,SKY if b==mid else LOWE)
            for i in range(14):
                y = -393.42+i*1.234
                glass.prism([(a,y),(b,y),(b,y+.046),(a,y+.046)],
                            93.646,[za+.042,zb+.042,zb+.042,za+.042],PALE)
        glass.box(mid-.042,mid+.042,-393.45,-377.223,94.186,94.278,TIN)
        glass.box(left-.045,left+.045,-393.484,-377.207,93.602,93.731,PALE)
    glass.box(-7.435,-1.443,-393.384,-385.459,93.506,96.513,TAUPE,DECK)
    glass.box(-7.522,-1.36,-393.401,-385.33,96.491,96.638,PALE)
    for j in range(5):
        glass.box(-7.244,-1.788,-385.492,-385.397,94.126+j*.187,94.213+j*.187,TIN)
    glass.coping(footprint,93.541,PALE,.153)
    for a,b in zip(footprint[1:],footprint[2:]+footprint[:1]):
        length = math.dist(a,b)
        n = max(1,round(length/1.272))
        for j in range(n):
            x = a[0]+(b[0]-a[0])*j/n
            y = a[1]+(b[1]-a[1])*j/n
            glass.box(x-.064,x+.064,y-.064,y+.064,90.263,93.626,PALE)
        for z in (90.588,92.716,93.432):
            glass.edge(a,b,.108,z,z+.074,TIN)
        glass.edge(a,b,.133,89.941,90.554,PALE)
    body.emit(scene,"BIOC | Courtyard greenhouse shell",palette,True)
    glass.emit(scene,"BIOC | Court greenhouse lights and mullions",palette)

def _previous_ribbons(bm):
    # MALL_Beaty generates individual closed boxes. Retire the earlier
    # hypothetical south panels by connected part, not face centroid, so
    # no little end caps remain in front of the surveyed new window wall.
    seen, retired = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        pending = [v]
        seen.add(v)
        pts = []
        while pending:
            p = pending.pop()
            pts.append(p)
            for edge in p.link_edges:
                q = edge.other_vert(p)
                if q not in seen:
                    seen.add(q)
                    pending.append(q)
        y = sum(p.co.y for p in pts)/len(pts)
        x = sum(p.co.x for p in pts)/len(pts)
        if -32 < x < -9.5 and y < -516.94:
            retired.extend(pts)
    if retired:
        bmesh.ops.delete(bm,geom=retired,context='VERTS')


def _beaty(scene,palette):
    # The main research building already includes the footprint on its
    # southwest corner. The four early window rows there preceded as-built
    # photos. Replace that return only. Leave the museum lantern intact.
    for ob in C.objects(scene,"BETY | Research "):
        if ob.name.endswith(("laboratory ribbons","dark glazing frames","white sunshades")):
            _modify(ob,_previous_ribbons)
    footprint = [(-29.087,-516.596),(-29.085,-519.374),(-30.61,-519.374),
                 (-30.601,-546.322),(-18.093,-546.329),(-18.093,-538.987),
                 (-16.552,-538.993),(-16.552,-540.978),(-10.837,-540.964),
                 (-10.837,-516.625)]
    new,face,screen = Kit(),Kit(),Kit()
    # A3.01. Set the public-side ground slab from the neighbouring entry
    # datum. 3.8 m levels. A2.00 parapet and open louvres are separate.
    slab = 93.096
    roof = slab+22.80
    new.prism(footprint,108.739,roof,TAUPE,DECK)
    new.emit(scene,"BETY | South addition levels",palette,True)
    face.coping(footprint,roof,CHAR,.189)
    # A2.00 western elevation: vertical ribbons alternating with deep
    # metal panel cheeks. Offset the little north end recess as surveyed.
    face.box(-30.66,-30.589,-546.334,-519.375,slab-.28,roof-.012,TAUPE)
    face.box(-29.172,-29.059,-519.38,-516.602,slab-.225,roof-.008,CHAR)
    pitch = 26.08/8
    for j in range(8):
        y0 = -545.9+j*pitch
        y1 = y0+pitch
        face.box(-30.791,-30.659,y0,y0+1.586,slab+3.605,roof-.119,TAUPE)
        face.box(-30.787,-30.658,y0+1.58,y1,slab+3.6,roof-.13,CHAR)
        for level in range(6):
            bottom = slab+level*3.8
            ya = y0+1.685 if level else y0+.148
            face.box(-30.81,-30.775 if level else -30.649,ya,y1-.079,bottom+.118,
                     bottom+3.559,LOWE if (j+level)%4 else GLASS)
            face.box(-30.839,-30.783,ya-.042,ya+.031,bottom+.079,bottom+3.638,TIN)
            face.box(-30.833,-30.774,ya,y1-.111,bottom+3.051,bottom+3.121,CHAR)
            face.box(-30.864,-30.619,y0,y1,bottom+3.561,bottom+3.705,CHAR)
            if level>0:
                face.box(-30.817,-30.77,y0,y0+1.572,bottom+1.548,bottom+1.573,TIN)
    # A2.01: inward side has five narrow ribbon rows, solid spandrels and
    # a substantially glazed ground floor. These face the existing court.
    face.box(-10.855,-10.766,-540.963,-516.618,slab-.236,roof-.01,TAUPE)
    for level in range(6):
        base = slab+3.8*level
        bottom = base+(.151 if level==0 else 1.195)
        top = base+(3.49 if level==0 else 2.688)
        y0 = -540.62 if level==0 else -536.54
        pitch = (-519.852-y0)/10
        face.box(-10.79,-10.682,y0-.074,-519.771,bottom-.11,top+.106,CHAR)
        for j in range(10):
            y = y0+j*pitch
            face.box(-10.696,-10.641,y+.037,y+pitch-.039,bottom,top,GLASS if (j+level)%3 else LOWE)
            face.box(-10.663,-10.606,y-.032,y+.026,bottom-.021,top+.033,TIN)
        face.box(-10.717,-10.51,y0-.07,-519.795,bottom-.123,bottom-.051,TIN)
        face.box(-10.806,-10.564,-540.958,-516.621,base+3.709,base+3.799,CHAR)
        for j in range(5):
            x = -16.49+j*1.112
            face.box(x,x+1.071,-541.083,-540.917,base+.174,base+3.612,LOWE)
        # The southern end is mostly opaque. Two recessed vertical lights
        # flank its joint, unlike the older full-width laboratory ribbons.
        face.box(-30.602,-18.08,-546.413,-546.302,base-.02,base+3.8,TAUPE)
        for x in (-24.94,-18.97):
            face.box(x,x+.709,-546.479,-546.379,base+.158,base+3.722,GLASS)
        face.box(-30.61,-18.061,-546.49,-546.403,base+3.731,base+3.788,TIN)
    for j in range(5):
        x = -28.978+j*3.599
        for k in range(2):
            face.box(x,x+3.41,-516.676,-516.542,108.794+3.49*k,112.137+3.49*k,
                     GLASS if j>2 else TAUPE)
    face.emit(scene,"BETY | Six storey wing screen walls and ribbons",palette)
    # Narrow long rooftop enclosure with slatted sides. Top grille remains
    # open. The screened zone is not an additional occupied storey.
    x0,x1,y0,y1 = -28.48,-21.955,-542.52,-517.713
    screen.box(x0+.532,x1-.532,y0+.446,y1-.448,roof-.035,roof+.178,CINDER)
    for x in (x0,x1):
        for i in range(9):
            y = y0+(y1-y0)*i/8
            screen.box(x-.063,x+.063,y-.081,y+.081,roof-.028,roof+3.781,CHAR)
        for k in range(18):
            z = roof+.104+k*.208
            screen.box(x-.084,x+.084,y0,y1,z,z+.127,TIN)
    for y in (y0,y1):
        for k in range(18):
            z = roof+.104+k*.208
            screen.box(x0,x1,y-.092,y+.092,z,z+.127,TIN)
    for j in range(6):
        y = y0+1.333+j*3.864
        screen.box(x0+1.126,x1-1.201,y,y+2.895,roof+.145,roof+1.437,TAUPE,DECK)
        screen.box(x0+1.364,x1-1.462,y+.201,y+2.703,roof+1.434,roof+1.491,CHAR)
    for y in (-537.66,-531.17,-524.68):
        screen.box(-20.314,-13.462,y,y+.79,roof-.023,roof+.203,PALE)
    screen.emit(scene,"BETY | Open penthouse blades and membrane joints",palette)


def apply(scene):
    palette = _palette()
    _forestry(scene,palette)
    _biology(scene,palette)
    _beaty(scene,palette)
