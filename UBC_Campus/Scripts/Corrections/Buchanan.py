"""Replace the v071 Buchanan mass and open its two occupied undercrofts.

Garden XY, survey Z, metres. Only called by the project correction assembly.
See Documentation/Research/Corrections/Buchanan.md for measured vs fitted work.
"""
from math import copysign, hypot
from random import Random

import bmesh
import numpy as np

from Corrections import common as C


# Current UBC survey. The low gallery between A and B, the B/C stair head,
# and the E-D link need independent levels even where the survey is continuous.
A = [(-41.3886,140.209),(-31.7279,140.196),(-16.3715,140.3598),
     (-10.4602,140.3466),(-10.5202,178.3756),(-41.3369,178.4171)]
FOYER = [(-31.7517,121.9947),(-14.8345,121.7838),(-14.8317,123.7678),
         (-13.6651,123.7659),(-13.6606,126.4964),(-16.3501,126.4993),
         (-16.3715,140.3598),(-31.7279,140.196)]
B = [(-41.2778,100.9858),(38.0492,100.8784),(38.0766,121.8663),
     (32.0648,121.8746),(32.0753,129.5773),(26.0235,129.5786),
     (26.0129,121.7287),(-14.8345,121.7838),(-31.7517,121.9947),(-41.2496,122.0071)]
C_WING = [(23.0174,129.5823),(26.0235,129.5786),(32.0753,129.5773),
          (34.5383,129.5747),(34.5722,190.7369),(23.1258,190.7378)]
D = [(18.2604,198.4085),(85.3579,198.4628),(91.3798,198.32),
     (97.7154,198.3309),(97.6802,219.2648),(18.2782,219.1289)]
E = [(82.6285,147.8849),(94.1869,147.905),(94.1128,190.9163),
     (91.3924,190.912),(91.3798,198.32),(85.3579,198.4628),
     (85.3704,190.9971),(82.5547,190.9925)]

STONE = 'BUCHD | Pale return'
WALL = 'Street | Pale precast spandrel'
ROOF = 'Academic roofs | Mineral'
METAL = 'Garden | Aluminium'
EDGE = 'Garden | Pewter'
BLACK = 'Street | Black gasket'
GLASS = 'Street | Reflected daylight '
TILE = 'Buchanan court | Manganese brick'
JOINT = 'Buchanan court | Warm joints'
PAVER = 'Buchanan court | Honed flagstone'
SHADE = 'Buchanan court | Recessed spandrel'
SCREEN = 'Buchanan court | Aisle glass'
LIGHT = 'Buchanan court | Opal diffuser'
RIBS = 'Buchanan court | Zinc screens'


class Parts:
    """Small indexed groups. Each extrusion uses counterclockwise footprints."""
    def __init__(self):
        self.v, self.f, self.m, self.slots = [], [], [], {}

    def face(self, idx, material):
        self.f.append(tuple(idx))
        self.m.append(self.slots.setdefault(material, len(self.slots)))

    def prism(self, ring, bottom, top, wall, roof=None, soffit=None):
        n, j = len(ring), len(self.v)
        self.v.extend((x, y, h) for h in (bottom, top) for x, y in ring)
        self.face(reversed(range(j, j+n)), soffit or wall)
        self.face(range(j+n, j+2*n), roof or wall)
        for i in range(n):
            u, v = j+i, j+(i+1)%n
            self.face((u, v, v+n, u+n), wall)

    def box(self, x0, x1, y0, y1, z0, z1, mat, cap=None):
        self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)], z0,z1,mat,cap)

    def line(self, a, b):
        x,y = a
        dx,dy = b[0]-x,b[1]-y
        w = hypot(dx,dy)
        dx,dy = dx/w,dy/w
        def at(t,off):
            return x+dx*t+dy*off, y+dy*t-dx*off
        def run(l,r,near,far,low,high,mat):
            self.prism((at(l,far),at(r,far),at(r,near),at(l,near)),low,high,mat)
        return run,w

    def send(self, scene, name, collision=False):
        C.add(scene, 'BUCH | '+name, self.v, self.f, list(self.slots), self.m, collision=collision)


def _revise(obj, change):
    """Filter disconnected parts, not arbitrary vertices in a clipping box.

    Keep existing light UVs, material slots, lettering, bevels and mesh transforms.
    """
    obj = C.edit(obj)
    xf = C.matrix(obj)
    inv = xf.inverted()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        drop = []
        for seed in bm.verts:
            if seed.tag:
                continue
            seed.tag = True
            island = [seed]
            for vert in island:
                for edge in vert.link_edges:
                    nbr = edge.other_vert(vert)
                    if not nbr.tag:
                        nbr.tag = True
                        island.append(nbr)
            p = [xf @ v.co for v in island]
            a = np.asarray([tuple(v) for v in p], dtype=float)
            decision = change(a.min(axis=0), a.max(axis=0))
            if decision == 'remove':
                drop.extend(island)
            elif decision:
                for v,pt in zip(island,p):
                    v.co = inv @ decision(pt)
        if drop:
            bmesh.ops.delete(bm,geom=drop,context='VERTS')
        bm.to_mesh(obj.data)
        obj.data.update()
    finally:
        bm.free()


def _at_x(p,q,x):
    return x,p[1]+(x-p[0])*(q[1]-p[1])/(q[0]-p[0])


def _shell(s):
    # B: the soffit spans route 1088. Keep the separate eastern doors in a
    # shallow recess, with a return to the east (routes 6013 and 4075).
    s.prism(A,80.91,94.33,WALL,ROOF)
    s.prism(FOYER,80.91,92.78,WALL,ROOF)
    s.prism(B,88.54,96.29,WALL,ROOF,STONE)
    a = lambda x: _at_x(B[0],B[1],x)
    b = lambda x: _at_x(B[7],B[6],x)
    s.prism([B[0],a(7.90),b(7.90),*B[7:]],80.91,88.54,WALL)
    s.prism([a(13.56),a(31.58),(31.58,102.42),(36.04,102.42),
             (36.04,111.53),(38.0631,111.53),*B[2:7],b(13.56)],80.91,88.54,WALL)
    s.prism(C_WING,80.91,96.37,WALL,ROOF)
    s.prism(E,80.91,95.90,WALL,ROOF)

    # West end of D is carried by piers, with the dark entrance set back
    # behind them. Keep the v067 drip edge and the separate C-D glass link.
    s.prism(D,88.604,95.640,WALL,'BUCHD | Roof',STONE)
    s.prism([_at_x(D[0],D[1],25.97),*D[1:5],_at_x(D[5],D[4],25.97)],
            80.91,88.604,WALL)
    for x in (18.56,22.23):
        for y in (198.735,205.37,212.05,218.82):
            s.box(x-.181,x+.181,y-.19,y+.19,84.51,88.604,STONE)
    for y in (102.51,106.62,110.94):
        s.box(37.54,37.958,y-.159,y+.159,85.06,88.54,STONE)
    # The visible infill at the door line stops at the circulation aisle.
    s.box(31.56,36.034,102.405,102.48,85.12,88.555,BLACK)
    s.box(25.61,25.986,207.724,210.932,85.092,88.56,BLACK)



def _elevations(p):
    rng = Random(10323)
    def run(a,b,rows,top,color=SHADE,ground_gaps=(),blank=(),spacing=3.10,
            head=True,base=85.23,has_bronze=False):
        """Windows between the original portal sets. Gaps are along the run."""
        t,w = p.line(a,b)
        n = max(1,round((w-.30)/spacing))
        pitch = (w-.30)/n
        for k in range(n+1):
            x = .15+k*pitch
            cut = any(l-.1 <= x <= r+.1 for l,r in ground_gaps)
            t(x-.123,x+.123,.001,.205,88.552 if cut else base,top-.25,STONE)
        for j in range(n):
            x = .15 + (j+.5)*pitch
            l,r = x-pitch*.5+.13,x+pitch*.5-.13
            for k,(z,h) in enumerate(rows):
                if (k==0 and any(l<b0 and r>a0 for a0,b0 in ground_gaps)) or (
                    any(l<b0 and r>a0 and z<h0 for a0,b0,h0 in blank)):
                    continue
                t(l,r,.012,.064,z-.052,z+h+.05,BLACK)
                t(x-.033,x+.033,.085,.138,z-.02,z+h+.02,METAL)
                for left,right in ((l+.048,x-.033),(x+.033,r-.048)):
                    tone=rng.choice([0,1,1,2,2,3,4])
                    t(left,right,.058,.081,z,z+h,GLASS+str(tone))
                for u in (l+.017,r-.017):
                    t(u-.032,u+.032,.079,.142,z-.023,z+h+.023,METAL)
                for at in (z-.017,z+.335,z+h+.015):
                    t(l,r,.081,.146,at-.027,at+.027,METAL)
                t(l-.036,r+.036,.054,.17,z-.075,z-.032,EDGE)
                if k>0 and not has_bronze:
                    low = rows[k-1][0]+rows[k-1][1]+.055
                    high = z-.079
                    if high>low:
                        t(l-.013,r+.013,.015,.091,low,high,color)
                        for i in range(1,6):
                            u = l+(r-l)*i/6
                            t(u-.009,u+.009,.088,.104,low,high,BLACK)
        if head:
            t(-.026,w+.026,-.025,.19,top-.41,top+.035,STONE)
            t(-.05,w+.05,-.146,.225,top+.021,top+.113,EDGE)
        if len(rows)>1 and not has_bronze and rows[0][0]<87:
            t(-.04,w+.04,.037,.225,88.555,88.784,STONE)

    rb=((86.105,2.33),(90.255,1.875),(93.891,1.888))
    rc=((86.14,2.089),(89.707,2.005),(93.53,2.145))
    re=((85.91,2.158),(89.342,2.047),(92.982,2.149))
    # Spandrels of the existing southern arrival stay on the two upper rows.
    mid=_at_x(B[0],B[1],3.207)
    run(B[0],mid,rb,96.29,base=85.48)
    run(mid,B[1],rb,96.29,ground_gaps=((4.55,10.5),(28.15,34.95)),
        spacing=3.166,base=85.48,has_bronze=True)
    run(B[6],B[7],rb,96.29,ground_gaps=((12.43,18.17),))
    run(B[1],B[2],rb,96.29,ground_gaps=((0,10.67),))
    run(B[2],B[3],rb,96.29)
    run(B[3],B[4],rb,96.29)
    run(B[5],B[6],rb,96.29)
    run(B[8],B[9],rb,96.29)
    run(B[9],B[0],rb,96.29)
    run(C_WING[5],C_WING[0],rc,96.37,ground_gaps=((36.00,40.1),))
    run(C_WING[3],C_WING[4],rc,96.37)
    run(C_WING[4],C_WING[5],rc,96.37,ground_gaps=((3.47,7.01),),
        blank=((3.55,8.56,92.13),))
    run(E[7],E[0],re,95.90,'BUCHD | Folded blue-grey')
    run(E[1],E[2],re,95.90,'BUCHD | Folded blue-grey')
    run(E[0],E[1],re,95.90,'BUCHD | Folded blue-grey',ground_gaps=((3.37,6.95),))
    run(E[3],E[4],re,95.90,'BUCHD | Folded blue-grey')
    run(E[5],E[6],re,95.90,'BUCHD | Folded blue-grey')
    # A is the broad blind lecture wall above a recessed, glazed ground
    # storey. A/B west entrance is a six-leaf bank in the single low link.
    for i in (0,2,3,4,5):
        t,w = p.line(A[i],A[(i+1)%len(A)])
        t(0,w,-.015,.131,88.94,94.238,JOINT)
        t(-.05,w+.05,-.15,.212,94.208,94.47,EDGE)
        for j in range(82):
            z=88.974+j*.0638
            t(0,w,.13,.143,z,z+.051,TILE)
        n=max(1,round(w/1.508))
        for k in range(n):
            u = k*w/n
            t(u,u+w/n,.011,.047,85.455,88.916,GLASS+str(rng.randrange(4)))
            t(u,u+.069,.044,.149,85.35,88.948,METAL)
        t(0,w,.062,.128,88.204,88.281,METAL)
        t(0,w,-.035,.234,88.791,89.102,STONE)
    for i in (5,7):
        t,w=p.line(FOYER[i],FOYER[(i+1)%8])
        n=round(w/1.184)
        for k in range(n):
            u=k*w/n
            t(u,u+w/n,.017,.058,85.51,88.797,GLASS+str((k+i)%4))
            t(u,u+.071,.054,.129,85.485,88.769,METAL)
        t(-.06,w+.06,-.1,1.059,88.688,88.898,EDGE)
        t(0,w,.011,.091,88.924,92.695,TILE)
        t(0,w,-.115,.164,92.695,92.882,EDGE)
    for j in range(6):
        y=134.4+(j-2.5)*1.01
        p.box(-31.932,-31.814,y-.49,y+.49,85.56,87.874,GLASS+str(j%4))
        for a in (-.49,.49):
            p.box(-31.979,-31.91,y+a-.023,y+a+.023,85.54,87.914,METAL)
        for z in (85.59,86.554,87.82):
            p.box(-31.993,-31.899,y-.489,y+.489,z,z+.084,METAL)
        v=y+(.372 if j%2==0 else -.372)
        p.box(-32.028,-31.912,v-.019,v+.018,86.236,86.791,EDGE)
    # Blind west end, distinct from D's preserved blue paired sashes.
    t,w=p.line(D[5],D[0])
    t(0,w,-.01,.123,88.61,95.11,JOINT)
    for j in range(86):
        z=88.741+j*.0726
        t(0,w,.119,.133,z,z+.059,TILE)
    t(-.011,w+.011,-.031,.161,88.592,88.754,STONE)
    for q in (0.,w-.216):
        t(q,q+.216,.041,.177,88.659,95.015,STONE)


def _roof_detail(s,p):
    # Surveyed changes in the B/C headhouse. The low bays and the long
    # gallery are three independent levels, not a fourth storey.
    for i,(a,b,c,d,h,start) in enumerate(((17.38,33.18,109.048,117.37,99.46,96.29),
          (26.224,31.932,116.307,131.743,100.08,96.29),
          (25.09,32.163,131.743,142.612,99.51,96.37))):
        s.box(a,b,c,d,start-.019,h,RIBS,ROOF)
        for x in (a,b):
            p.box(x-.096,x+.096,c-.104,d+.104,h-.078,h+.103,EDGE)
        for y in (c,d):
            p.box(a-.097,b+.097,y-.099,y+.099,h-.085,h+.098,EDGE)
        # Short louvred openings are interpretations of the dark rectangles
        # seen from the western court. Keep them below the measured skyline.
        for y in np.arange(c+1.,d-1.49,3.39):
            p.box(a-.041,a+.015,y,y+1.57,h-1.984,h-.672,BLACK)
            for j in range(11):
                z=h-1.978+j*.117
                p.box(a-.069,a-.035,y,y+1.57,z,z+.048,EDGE)
        for x in np.arange(a+.826,b-.1,1.172):
            p.box(x-.02,x+.02,c-.023,c+.011,h-3.037,h-.08,EDGE)
    # A's high glazed strip has four fields in the campus overhead study.
    s.box(-29.948,-20.354,143.411,166.729,94.308,95.234,EDGE,BLACK)
    for j in range(4):
        y=143.489+j*5.796
        for k in range(8):
            x=-29.893+k*1.182
            p.box(x,x+1.143,y,y+5.626,95.218,95.445,SCREEN)
            p.box(x-.026,x+.013,y,y+5.74,95.256,95.49,METAL)
    for y in np.linspace(143.422,166.67,5):
        p.box(-29.989,-20.324,y-.085,y+.085,95.211,95.57,METAL)
    for x in (-29.957,-20.37):
        p.box(x-.077,x+.077,143.41,166.72,95.193,95.56,METAL)
    # Thin folded coping on the gable returns next to the short links.
    for shape,edges,h in ((C_WING,(0,2),96.37),(E,(2,6),95.90)):
        for j in edges:
            t,w=p.line(shape[j],shape[j+1])
            t(0,w,-.123,.149,h-.127,h+.094,EDGE)


def _walkway(s,p):
    # Match the graded thresholds either end of each cut. Do not touch the
    # terrain itself. A continuous, gently pitched surface carries the player.
    def paving(x0,x1,y0,y1,z0,z1,nx,ny):
        j = len(s.v)
        mid = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)]
        s.v.extend((x,y,z-.205) for x,y,z in mid)
        s.v.extend(mid)
        s.face((j+3,j+2,j+1,j),PAVER)
        s.face(range(j+4,j+8),PAVER)
        for k in range(4):
            a,b = j+k,j+(k+1)%4
            s.face((a,b,b+4,a+4),PAVER)
        # Flush expansion joints are visual only.
        for axis,n in ((0,nx),(1,ny)):
            for i in range(1,n):
                l,r = i/n-.00048,i/n+.00048
                u,v,w,h = (l,r,0.,1.) if axis==0 else (0.,1.,l,r)
                j=len(p.v)
                for a,b in ((u,w),(v,w),(v,h),(u,h)):
                    p.v.append((x0+(x1-x0)*a,y0+(y1-y0)*b,z0+(z1-z0)*b+.003))
                p.face(range(j,j+4),JOINT)
    paving(7.884,13.582,100.88,121.797,85.622,85.687,4,14)
    paving(31.574,37.955,100.882,102.409,85.559,85.586,4,1)
    paving(18.25,25.987,198.398,219.146,85.184,85.031,5,13)
    s.box(25.086,25.979,207.66,210.998,84.891,85.134,STONE)
    # Base reveals, clerestory lights, soffit and recessed luminaires.
    for x0,x1,y0,y1,z in ((7.91,13.55,100.969,121.722,88.54),
                          (18.313,25.955,198.466,219.042,88.604)):
        for y in np.linspace(y0+.023,y1-.023,14):
            p.box(x0,x1,y-.018,y+.018,z-.018,z+.001,EDGE)
        for x in (x0+1.575,x1-1.575):
            for y in np.linspace(y0+1.97,y1-1.97,5):
                p.box(x-.111,x+.111,y-.712,y+.712,z-.061,z+.001,EDGE)
                p.box(x-.088,x+.088,y-.677,y+.677,z-.072,z-.057,LIGHT)
    for x,sign in ((7.9,1),(13.56,-1),(25.97,-1)):
        y0,y1 = (198.46,219.098) if x>20 else (100.972,121.721)
        def panel(t,u,low,high,near,far,mt):
            a,b = sorted((x+sign*near,x+sign*far))
            p.box(a,b,t,u,low,high,mt)
        for i in range(12):
            y=y0+i*(y1-y0)/12
            h=y+(y1-y0)/12
            if x>20 and y<211.035 and h>207.61:
                continue
            bottom=85.808 if x>20 else 86.325
            panel(y+.015,h-.015,bottom,88.276,.001,.025,BLACK)
            panel(y+.059,h-.059,bottom+.051,88.212,.023,.039,GLASS+str(i%5))
            for t in (bottom+.022,87.836,88.244):
                panel(y+.015,h-.015,t-.025,t+.023,.038,.079,METAL)
            panel(y-.011,y+.053,bottom,88.278,.024,.087,METAL)
            panel(y+.017,h-.016,bottom-.136,bottom-.005,.015,.126,STONE)
    # Reveal at right of the four entrance leaves. The narrow side aisle
    # remains open to the east, without blocking the new covered approach.
    for y in (103.646,105.824,108.002,110.18):
        p.box(36.032,36.079,y-.999,y+.999,85.89,88.27,GLASS+'2')
        p.box(36.031,36.136,y-.068,y+.068,85.62,88.531,METAL)
    for y in (206.62,212.02):
        p.box(25.48,25.984,y-.149,y+.149,85.02,88.604,STONE)


def _old_east_door(v):
    # Keep the four full-width timber leaves and reduce only the sidelights.
    d = v.x-34.7
    v.x = 33.81+copysign(min(abs(d),1.95)+max(0.,abs(d)-1.95)*.229,d)
    v.y += 1.68
    return v


def _doors(lo,hi):
    return 'remove' if lo[0]<16 else _old_east_door


def _pulls(lo,hi):
    x,y,z = (lo+hi)*.5
    if z>95.72 or (7.55<x<14 and y>100.40 and z<88.39):
        return 'remove'
    if 31.65<x<37.78 and y>100.27 and z<87.:
        return _old_east_door


def _d_lights(lo,hi):
    x,y,z = (lo+hi)*.5
    # D's short wall faces west. On the adjoining elevations keep the high
    # blue steel lights and clip only the lower trim over the portico.
    if x<18.297:
        return 'remove'
    if (y<198.75 or y>218.80) and lo[0]<25.97 and lo[2]<88.604:
        if hi[2]<=88.61:
            return 'remove'
        def clip(v):
            v.z=max(v.z,88.604)
            return v
        return clip


def _court(lo,hi):
    x,y,z=(lo+hi)*.5
    dx,dy,dz=hi-lo
    # Retain the old pocket door, move the entire bank with both sidelights
    # and its rain hood to the recessed wall. Old inset paving remains in situ.
    if 15.5<x<19 and 206<y<212:
        def shift(v):
            v.x+=7.70
            return v
        return shift
    # v051 four-level upper ribbons sit in three meshes with the retained
    # portals and glazed bridge. Leave the link's terminal post intact.
    if 25.78<x<31.22 and 190.64<y<191.05 and 89.<hi[2]<92.4 and max(dx,dy)<.3:
        return
    door = ((21.0<x<23.21 and 150.68<y<154.37) or
            (86.0<x<89.46 and 146.0<y<147.89) or
            (27.42<x<31.0 and 190.74<y<191.56))
    if door and hi[2]<89.31 and max(dx,dy)<3.54 and lo[2]<89.1:
        return
    if y<191.12 and x>22 and (hi[2]>89.0 or (hi[2]>88.39 and max(dx,dy)>6.) or lo[2]>88.40):
        return 'remove'


def _finishes():
    # Reuse the scene's calibrated concrete, blue and daylight glass. The
    # fallbacks are useful if loading a limited collection for staging.
    for name,c,r,m in (
        (STONE,(.534,.512,.444),.71,.01),(WALL,(.441,.427,.396),.71,.01),
        (ROOF,(.187,.204,.219),.79,.01),(METAL,(.396,.418,.445),.365,.741),
        (EDGE,(.201,.213,.227),.421,.545),(BLACK,(.014,.014,.016),.638,.02),
        ('BUCHD | Roof',(.234,.263,.281),.692,.03),
        ('BUCHD | Folded blue-grey',(.097,.144,.204),.473,.152),
        (TILE,(.131,.079,.065),.809,0.),(JOINT,(.229,.201,.173),.873,0.),
        (PAVER,(.276,.262,.237),.798,0.),(SHADE,(.124,.081,.083),.517,.171),
        (SCREEN,(.101,.176,.218),.274,.347),(LIGHT,(.76,.739,.652),.339,.076),
        (RIBS,(.244,.236,.211),.58,.24)):
        C.material(name,c,r,m)
    for i in range(5):
        C.material(GLASS+str(i),(.045+i*.008,.083+i*.012,.111+i*.014),.172,.49)


def apply(scene):
    _finishes()
    shell,detail=Parts(),Parts()
    _shell(shell)
    _roof_detail(shell,detail)
    _elevations(detail)
    _walkway(shell,detail)

    for name in ('BUCHD | Masonry','BUCHD | Other wings',
                 'BuchWalk | Passage backstop','BuchWalk | Closed door line'):
        C.hide(scene.objects[name])
    _revise(scene.objects['BuchWalk | Umber spandrel panels'],
            lambda lo,hi:'remove' if lo[2]>95.7 else None)
    _revise(scene.objects['BuchWalk | Soffit trim and pulls'],_pulls)
    _revise(scene.objects['BuchWalk | Four timber leaves and west recess'],_doors)
    for key in ('Returns','Casements','Glass'):
        _revise(scene.objects['BUCHD | '+key],_d_lights)
        _revise(scene.objects['BUCHD | Court '+key],_court)
    for key in ('Entrance sets','Rails and supports'):
        _revise(scene.objects['BUCHC | '+key],_court)

    shell.send(scene,'Stepped wings and pilotis',collision=True)
    detail.send(scene,'Court masonry and leadwork')
