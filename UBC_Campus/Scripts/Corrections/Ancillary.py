"""Two small exterior masses fitted to local HRDEM, in the v071 Garden frame."""
from math import hypot
from Corrections import common as C


class Mesh:
    def __init__(self):
        self.v, self.f, self.slots, self.mats = [], [], [], []

    def face_set(self, points, faces, material):
        if material not in self.mats:
            self.mats.append(material)
        slot = self.mats.index(material)
        offset = len(self.v)
        self.v.extend(points)
        for face in faces:
            self.f.append(tuple(i + offset for i in face))
            self.slots.append(slot)

    def solid(self, outline, low, high, material):
        """Counterclockwise ring, bottom and top planes in absolute metres."""
        n = len(outline)
        v = [(x, y, h(x, y) if callable(h) else h) for h in (low, high) for x, y in outline]
        faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
        for i in range(n):
            j = (i+1) % n
            faces.append((i, j, j+n, i+n))
        self.face_set(v, faces, material)

    def box(self, x, y, z, w, d, h, material):
        self.solid(rect(x-w/2, y-d/2, x+w/2, y+d/2), z-h/2, z+h/2, material)

    def strip(self, p, q, width, height, material):
        """Solid flashing with vertical edges, along a sloping centreline."""
        x, y, z = p
        a, b, c = q
        f = width / (2*hypot(a-x, b-y))
        u, v = (y-b)*f, (a-x)*f
        ring = [(x-u, y-v, z), (a-u, b-v, c), (a+u, b+v, c), (x+u, y+v, z)]
        self.face_set([(i, j, k+h) for h in (-height/2, height/2) for i, j, k in ring],
                      [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)], material)

    def publish(self, scene, name, code, collision=False):
        obj = C.add(scene, name, self.v, self.f, self.mats, indices=self.slots,
                    space='garden', collision=collision)
        obj['reference_location'] = code
        obj['source_note'] = 'NRCan HRDEM 1m, local exterior estimate. See Corrections/Ancillary.md'
        return obj


def rect(west, south, east, north):
    return [(west, south), (east, south), (east, north), (west, north)]


def thames(scene):
    # The small court roof is separate from both existing common buildings.
    body, trim = Mesh(), Mesh()
    pine = C.material('THAC1 | Pine green', (.143,.207,.171), .50, .16)
    cap = C.material('THAC1 | Cedar roof', (.179,.129,.092), .69, .06)
    dark = C.material('THAC1 | Dark bronze', (.056,.047,.040), .52, .29)
    siding = C.material('THAC1 | Taupe siding', (.369,.311,.255), .76)
    coping = C.material('THAC1 | Stone', (.320,.293,.236), .79)
    x, y = 557.20, -1619.29
    box = rect(x-2.57, y-2.51, x+2.57, y+2.51)
    body.solid(box, 89.01, 89.86, coping)
    body.solid(box, 89.86, 92.22, siding)
    roof = rect(x-2.93, y-2.86, x+2.93, y+2.86)
    body.solid(roof, 92.22, 92.36, pine)
    peak = (x, y, 93.99)
    body.face_set([(a,b,92.36) for a,b in roof] + [peak],
                  [(0,1,4),(1,2,4),(2,3,4),(3,0,4)], cap)
    for i, (a,b) in enumerate(roof):
        c,d = roof[(i+1)%4]
        trim.strip((a,b,92.39), peak, .104, .065, cap)
        trim.strip((a,b,92.29), (c,d,92.29), .066, .146, dark)
        for j in range(1,12):
            t = j/12
            h = 92.36 + (peak[2]-92.36)*t
            trim.strip((a+(x-a)*t,b+(y-b)*t,h), (c+(x-c)*t,d+(y-d)*t,h),
                       .029, .021, cap)
    for s in (-1,1):
        for j in range(12):
            h = 89.96 + j*.188
            trim.box(x+s*2.578, y, h, .036,5.01,.027, siding)
            trim.box(x, y+s*2.518, h, 5.13,.036,.027, siding)
        for r in (-1,1):
            trim.box(x+s*2.55,y+r*2.49,91.03,.145,.145,2.40,pine)
        # Small vents on the east and west returns.
        trim.box(x+s*2.60, y, 91.65,.045,1.14,.48,dark)
        for k in range(6):
            trim.box(x+s*2.636,y,91.46+.075*k,.073,1.09,.035,pine)
    trim.box(x, y-2.553, 90.86, 1.21,.063,2.29,dark)
    trim.box(x, y-2.598, 90.86, 1.07,.055,2.15,pine)
    trim.box(x+.39,y-2.647,90.75,.135,.059,.046,dark)
    trim.box(x,y-2.67,89.708,1.47,.38,.089,coping)
    body.publish(scene,'THAC2 | Court outbuilding shell','THAC2',True)
    trim.publish(scene,'THAC2 | Court outbuilding roof hips and trim','THAC2')


def research(scene):
    # Raised eastern sheet over the broad south bay. The narrower northwest
    # return continues the same shallow fall. Leave the east notch open.
    body, trim = Mesh(), Mesh()
    sheet = C.material('OUSE | Galvanized grey', (.359,.383,.407), .433,.445)
    trim_m = C.material('Garden | Aluminium', (.48,.49,.50), .39,.55)
    dark = C.material('OUSE | Damp graphite', (.041,.054,.066), .535,.411)
    plinth = C.material('Garden | Cast', (.284,.273,.247), .81)
    wall = C.material('Ancillary | Zinc siding', (.206,.232,.239), .57,.28)
    w, e, s, n = -40.34, -33.36, -1324.15, -1316.06
    ret, tip = -37.73, -1311.82
    def ring(m):
        return [(w-m,s-m),(e+m,s-m),(e+m,n+m),(ret+m,n+m),(ret+m,tip+m),(w-m,tip+m)]
    def roof(x,y):
        return 92.64 + .137*(x-w)
    body.solid(ring(0),88.73,89.42,plinth)
    body.solid(ring(0),89.42,lambda a,b:roof(a,b)-.128,wall)
    body.solid(ring(.165),lambda a,b:roof(a,b)-.128,roof,sheet)
    edges = ring(0)
    fascia = ring(.165)
    for i,(a,b) in enumerate(edges):
        c,d = edges[(i+1)%len(edges)]
        length = hypot(c-a,d-b)
        ux,uy = (c-a)/length,(d-b)/length
        count = round(length/.236)
        for k in range(count):
            q = length*(k+.5)/count
            px,py = a+ux*q+uy*.016,b+uy*q-ux*.016
            top = roof(px,py)-.162
            trim.box(px,py,(89.415+top)/2,.036,.036,top-89.415,sheet)
        a,b = fascia[i]
        c,d = fascia[(i+1)%len(fascia)]
        trim.strip((a,b,roof(a,b)-.062), (c,d,roof(c,d)-.062),.063,.172,trim_m)
    # Cross seams run downhill. Terminate at the setback on the north return.
    for i in range(25):
        y = s+.16+i*.496
        end = e+.153 if y < n+.165 else ret+.153
        trim.strip((w-.158,y,roof(w-.158,y)+.012),(end,y,roof(end,y)+.012),.035,.042,trim_m)
    for y in (s+.16, tip-.16):
        trim.box(w-.108,y,90.91,.089,.089,3.31,dark)
        for h in (89.62,91.80):
            trim.box(w-.054,y,h,.185,.121,.051,trim_m)
    centre = (s+n)*.5
    trim.box(e+.056,centre,90.91,.081,3.526,3.486,dark)
    trim.box(e+.111,centre,90.905,.062,3.358,3.286,sheet)
    for i in range(13):
        trim.box(e+.151,centre,89.48+.237*i,.028,3.32,.034,wall)
    trim.box(e+.185,centre,92.682,.38,3.75,.122,trim_m)
    trim.box(e+.165,centre,89.192,.412,3.68,.139,plinth)
    body.publish(scene,'FPIN | North service outbuilding shell','FPIN',True)
    trim.publish(scene,'FPIN | North service outbuilding seams and trim','FPIN')


def apply(scene):
    names = ('THAC2 | Court outbuilding', 'FPIN | North service outbuilding')
    if C.objects(scene, names):
        raise RuntimeError('Ancillary corrections are already present. Use the unpatched v071 input.')
    thames(scene)
    research(scene)
