"""Totem Field Studios and the adjacent 2613 West Mall field buildings.

One Garden metre per unit. Roof slopes and door offsets are controlled by
UBC GIS, the surface raster and the archival building descriptions. Bay
rhythms and finish choices remain estimates. See ThunderbirdHomes_Field.md.
"""
from math import ceil
import json
import random
import bpy
from mathutils import Vector
from Campus_Access import Grade, group, camera
from Mall_Residence import Wall
from Maquette import Form
from ThunderbirdHomes_Larkin import TRIM, ROOF, slope, patch, opening, panel
from ThunderbirdHomes_Legacy import Dwelling, palette, ROOT, SCANS, DARK, METAL


MODULE = 'FieldStudiosMall'
VIEWS = ['FieldStudios', 'FieldGarage', 'FieldStation']
SITES = {'TFS': ('VBL10223', (-297.58270, -1258.01088)),
         'PLS2': ('VBL10432', (-286.32476, -1234.68366)),
         'PLS1': ('VBL10433', (-308.58845, -1239.09856))}


class Field(Dwelling):


    def __init__(self, frame, grade, col, record):
        self.frame, self.grade, self.col = frame, grade, col
        transform = frame.matrix_world.copy()
        inv = transform.inverted()
        self.ground = lambda p: grade(*(transform @ Vector((*p, 0.))).xy)
        self.code = record['code']
        uid, self.entry = SITES[self.code]
        points = [inv @ Vector(p) for p in record['vertices']]
        edges = {a: b for a, b, c in record['faces'] if points[a].z == points[b].z < points[c].z}
        self.rings = []
        while edges:
            ring = []
            a = next(iter(edges))
            while a in edges:
                ring.append(points[a].xy.copy())
                a = edges.pop(a)
            self.rings.append(ring)
        self.base = self.ground(self.entry)+.039
        self.stats = dict(uid=uid, entry=[*self.entry, round(self.base, 4)], windows=0, doors=0,
                          bricks=0, balconies=0, gables=0, blocks=[],
                          original_cap_m=round(max(p.z for p in points), 4), roof_z_m=[], levels=[])
        self.body, self.skin, self.brick, self.roof = Form(), Form(), Form(), Form()
        self.glazing, self.trim, self.rail, self.entrywork = Form(), Form(), Form(), Form()
        self.paths, self.walks = Form(), []
        self.leaves, self.faces, self.colors = [], [], []
        self.rng = random.Random(int(uid[3:]))

    def ridge(self, x1, x2, y1, y2, eave, peak, finish):
        mid = (x1+x2)/2
        fall = (peak-eave)/((x2-x1)/2)
        skirt = .482 if self.code != 'PLS1' else .32
        self.stats.update(eaves_m=eave, peak_m=peak, slope=round(fall, 3))
        for sign in (-1, 1):
            x = (x2+skirt) if sign > 0 else (x1-skirt)
            z = eave-skirt*fall
            start, end = y1-skirt, y2+skirt
            slope(self.roof, [(mid, start, peak), (mid, end, peak), (x, end, z), (x, start, z)], .142, finish)
            for a in (start, end):
                self.trim.stem((mid, a, peak-.054), (x, a, z-.058), .094, .094, TRIM, 6)
            self.trim.box((x, (start+end)/2, z-.127), (.129, end-start+.064, .223), 'lg_Bracken')
            self.trim.box((x+sign*.118, (start+end)/2, z-.168), (.168, end-start, .117), METAL)
            n = round((end-start)/.583)
            for k in range(n):
                y = start+(k+.5)*(end-start)/n
                self.trim.stem((x-sign*.142, y, z+.069*fall+.016),
                               (mid, y, peak+.012), .014, .014, 'tp_Steel', 5)
                self.trim.box((x-sign*.317, y, z-.178), (.499, .061, .123), 'lg_Grain')
            for y in (y1+.331, y2-.331):
                a = x-sign*(skirt-.186)
                floor = self.ground((a, y))
                self.rail.stem((a, y, floor+.161), (a, y, z-.387), .058, .058, METAL, 9)
                self.rail.stem((a, y, z-.387), (x, y, z-.153), .058, .058, METAL, 9)
                self.rail.stem((a, y, floor+.161), (a+sign*.244, y, floor+.073), .052, .052, METAL, 9)
        self.roof.box((mid, (y1+y2)*.5, peak-.006), (.248, y2-y1+2*skirt, .103), DARK)
        if self.code != 'PLS1':
            # Short dark vents along the two ridges visible from above.
            n = 6 if self.code == 'TFS' else 4
            for j in range(n):
                y = y1+(j+.5)*(y2-y1)/n
                self.roof.box((mid, y, peak+.074), (.371, .851, .211), DARK)
                self.trim.box((mid, y, peak+.209), (.523, .966, .076), DARK)
        # Both triangular end walls follow the measured ridge.
        for y, side in ((y1, -1), (y2, 1)):
            pts = [(x1, y, eave-.147), (x2, y, eave-.147), (mid, y, peak-.08)]
            if side > 0:
                pts.reverse()
            patch(self.roof, pts, 'lg_Shake' if self.code == 'PLS2' else 'lg_Cinder')
            n = round((peak-eave)/.157)
            for k in range(n):
                z = eave+k*.157
                width = max(.046, (peak-z)*2/fall-.162)
                self.trim.box((mid, y+.059*side, z), (width, .123, .031),
                              'lg_Cinder' if self.code == 'PLS2' else 'lg_Bracken')
            if self.code == 'PLS2':
                for x in (x1, x2):
                    self.trim.stem((mid, y+.127*side, peak-.081), (x, y+.127*side, eave-.074),
                                   .116, .116, 'la_Flashed', 6)
            for j in range(6):
                self.trim.box((mid, y+.101*side, eave+.11+j*.074), (.803, .138, .055), METAL)
            self.trim.box((mid, y+.134*side, eave+.594), (1.012, .361, .092), TRIM)

    def face(self, w, eave, mat, apertures=(), entries=()):
        # Painted cedar rainscreen courses broken around each physical jamb.
        x = 0.
        for left, right, z in sorted(entries)+[(w.w, w.w, self.toe)]:
            panel(self.body, w, 0., x, left, self.toe, eave, DARK)
            panel(self.body, w, 0., left, right, z, eave, DARK)
            x = right
        cuts = list(apertures)+[(a, b, self.toe, h) for a, b, h in entries]
        self.surface(w, 0., w.w, self.toe, eave, mat, cuts)
        for t in (.071, w.w-.074):
            w.box(self.trim, .109, t, (eave+self.toe)/2, .133, .152, eave-self.toe, TRIM)
        # Plinth seams use individual soil-line samples. Keep doors open.
        n = max(1, ceil(w.w/1.273))
        for j in range(n):
            t = (j+.5)*w.w/n
            if any(a-w.w/n*.5 < t < b+w.w/n*.5 for a, b, _ in entries):
                continue
            z = self.ground(w.p(.106, t, 0.).xy)
            w.box(self.brick, .097, t, z+.032, .143, w.w/n-.007, .421, 'lg_Cinder')
            w.box(self.brick, .183, t, z+.104, .045, w.w/n-.024, .053, 'tp_Silt')
        w.box(self.trim, .094, w.w*.5, eave-.107, .223, w.w+.226, .189, TRIM)

    def entrance(self, w, panel_size):
        d, t = opening(w, self.entry)
        self.stats['survey_from_wall_m'] = round(d, 4)
        z = self.ground(w.p(.094, t, 0.).xy)+.055
        studio = self.code == 'TFS'
        width = 2.349 if studio else 1.235
        gate = self.portal(w, min(d, -.197), t, z, width, 2.512, .005, not studio)
        if studio:
            for u in (-1.003, -.083, .083, 1.003):
                w.box(self.entrywork, .164, t+u, z+1.263, .114, .083, 2.466, 'la_Flashed')
            w.box(self.entrywork, .161, t, z+.329, .091, 2.024, .643, 'la_Hearth')
        elif self.code == 'PLS2':
            w.box(self.entrywork, .137, t, z+1.116, .127, 1.036, 2.22, 'la_Flashed')
            for j in range(8):
                w.box(self.entrywork, .207, t-.439+j*.125, z+1.118,
                      .025, .018, 2.215, 'la_Hearth')
        if studio:
            w.box(self.trim, .092, t, z+2.742, .214, 3.282, .321, TRIM)
            self.address(w, .204, t, z+2.741, 'Totem Field Studios', .187)
        slope(self.roof, [w.p(dx, t+u, z+panel_size-.216*dx)
                          for dx, u in ((-.171, -width*.714), (1.262, -width*.714),
                                        (1.262, width*.714), (-.171, width*.714))],
              .117, 'tp_Steel')
        for side in (-1, 1):
            u = t+side*.621*width
            w.rod(self.trim, .121, u, z+2.063, .943, u, z+panel_size-.313, .041, 'lg_Cinder', 6)
        w.box(self.trim, .167, t-width*.712, z+1.586, .125, .427, .204, TRIM)
        self.address(w, .236, t-width*.712, z+1.588, '2613', .118)
        return gate

    def field_station(self):
        self.ridge(-315.978, -308.453, -1244.21, -1207.142, 80.982, 82.714, ROOF)
        for i, w in enumerate(self.walls):
            gates, cuts = [], []
            if i == 3:
                gates.append(self.entrance(w, 2.948))
            if i in (1, 3):
                # The long apron is on the east. Keep the field elevation
                # quieter, with more separation between its paired lights.
                marks = (2.22, 9.42, 13.73, 18.037, 22.445, 30.04, 34.409) if i == 3 else (
                         4.131, 11.584, 17.551, 24.402, 31.839)
                for j, t in enumerate(marks):
                    width = 1.838 if j%3 else 1.344
                    cuts.append(self.window(w, -.025, t, self.base+.961, width, 1.244, 2, .714))
                    w.box(self.trim, .174, t, self.base+2.316, .312, width+.414, .118, TRIM)
            elif i == 2:
                cuts.append(self.window(w, -.036, w.w*.688, self.base+1.161, 1.373, .967, 2))
            self.face(w, 80.982, 'lg_Grain', cuts, gates)
        self.walk('Field station approach', (-299.89, -1236.74), self.entry, 1.297)

    def plant_garage(self):
        self.ridge(-297.981, -283.635, -1233.23, -1207.468, 81.958, 84.868, 'lg_Bracken')
        for i, w in enumerate(self.walls):
            gates, cuts = [], []
            if i == 2:
                gates.append(self.entrance(w, 2.987))
                w.box(self.trim, .211, w.w*.5, 81.783, .137, w.w+.096, .179, 'la_Flashed')
            if i == 1:
                # The west apron is the only long side with vehicle access.
                # The number of shutters is a provisional visual estimate.
                for j in range(4):
                    t = 3.421+6.143*j
                    z = self.ground(w.p(.174, t, 0.).xy)
                    gates.append((t-2.159, t+2.159, z+3.152))
                    w.box(self.body, -.458, t, z+1.413, .158, 4.524, 3.535, DARK)
                    for k in range(12):
                        w.box(self.trim, -.329, t, z+.123+k*.259, .088, 4.304, .239, 'lg_Cinder')
                    for k in range(6):
                        w.box(self.glazing, -.242, t+(k-2.5)*.662, z+2.068, .056, .591, .319,
                              'la_glass'+str(self.rng.randrange(5)))
                    for side in (-1, 1):
                        u = t+2.188*side
                        w.box(self.body, -.141, u, z+1.463, .776, .229, 3.617, TRIM)
                        w.box(self.trim, .268, u, z+.496, .053, .262, 1.032, 'tp_Silt')
                    w.box(self.trim, .169, t, z+3.187, .454, 4.755, .204, TRIM)
                self.stats['garage_bays'] = len(gates)
            if i == 3:
                for j in range(5):
                    t = 2.711+j*5.076
                    cuts.append(self.window(w, -.041, t, self.base+1.816, 2.116, .914, 3, 0.))
            self.face(w, 81.958, 'lg_Shake', cuts, gates)
        self.walk('Garage apron', (-286.254, -1236.712), self.entry, 1.311)
        self.walk('Garage landing', self.entry, (-286.325, -1233.182), 1.308)
        self.walk('Service access', (-275.89, -1236.69), (-299.89, -1236.74))

    def studios(self):
        self.ridge(-297.437, -283.089, -1276.646, -1241.197, 84.741, 87.674, ROOF)
        # The additional 3.07 m extends over the southernmost twelve metres.
        low = 81.392
        slope(self.roof, [(-297.24, -1276.403, 82.82), (-300.899, -1276.403, low),
                          (-300.899, -1263.516, low), (-297.24, -1263.516, 82.82)], .147, DARK)
        panel(self.body, Wall(self.ring[7], self.ring[2]), 0., 0., 12.765, self.toe, 84.741, 'lg_Cinder')
        for i, w in enumerate(self.walls):
            cuts, gates = [], []
            if i == 6:
                gates.append(self.entrance(w, 3.141))
            if i == 0:
                for t in (2.461, 6.142, 9.765):
                    cuts.append(self.window(w, -.028, t, self.base+1.124, 1.876, 1.329, 3))
            elif i in (3, 4, 5, 6):
                count = {3: 4, 4: 5, 5: 4, 6: 6}[i]
                span = w.w/count
                for j in range(count):
                    t = span*(j+.5)
                    narrow = i == 4 and j == 4
                    width = .819 if narrow else 2.433 if i in (4, 6) else 2.147
                    for k in range(2):
                        if k == 0 and any(a-width*.56 < t < b+width*.56 for a, b, _ in gates):
                            continue
                        if i in (3, 5) and j in (1, 2) and k == 0:
                            continue
                        z = self.base+3.093*k+.893
                        cuts.append(self.window(w, -.037, t, z, width, 1.647, 1 if narrow else 3, .742))
                        w.box(self.trim, .131, t, z-.133, .276, width+.163, .118, 'lg_Walnut')
                        w.box(self.trim, .123, t, z+1.78, .273, width+.258, .122, TRIM)
                    if j and i in (4, 6):
                        w.box(self.trim, .124, t-span*.5, self.base+3.218, .189, .107, 6.012, 'lg_Bracken')
            self.face(w, low if i in (0, 1, 2, 7) else 84.741, 'la_Pine', cuts, gates)
            if i == 4:
                w.box(self.trim, .186, w.w-1.791, self.base+1.681, .114, 1.833, .722, 'la_Slate')
                w.box(self.trim, .251, w.w-1.791, self.base+1.681, .026, 1.689, .262, 'la_Paver')
                self.address(w, .269, w.w-1.791, self.base+1.683, 'Totem Field Studios', .112)
        self.yard()
        patch(self.body, [(-298.201, -1276.641, low-.121), (-297.372, -1276.641, low-.121),
                          (-297.372, -1276.641, 84.741), (-298.201, -1276.641, 84.741)], 'lg_Cinder')
        for y in (-1276.064, -1263.887):
            q = [(-300.507, y, low-.073), (-297.384, y, low-.073), (-297.384, y, 82.793)]
            patch(self.body, q if y < -1270 else q[::-1], 'lg_Cinder')
        self.walk('Studios side walk', (-299.89, -1236.74), (-300.57, -1257.63), 1.394)
        self.walk('Studios threshold', (-300.57, -1257.63), self.entry, 1.488)
        self.walk('West Mall studios', (-275.9, -1240.7), (-275.76, -1286.98))
        for x, y in [(-281.367, -1275.36), (-280.807, -1268.311), (-281.446, -1247.838)]:
            self.tree(x, y, self.rng.uniform(7.416, 9.657), .161)
        for i in range(9):
            p = Vector((-298.673, -1246.117-i*.938, 0.))
            p.z = self.ground(p.xy)+.268
            self.spray(p, .536, 134)

    def yard(self):
        # The chain-link returns flank the West Mall service apron.
        # End both leaves short of the pedestrian route down the middle.
        for a, b in [((-281.047, -1234.179), (-281.127, -1211.917)),
                     ((-281.281, -1249.962), (-281.192, -1239.204)),
                     ((-281.047, -1234.179), (-285.156, -1234.207)),
                     ((-281.192, -1239.204), (-285.194, -1239.188))]:
            w = Wall(a, b)
            n = ceil(w.w/2.815)
            span = w.w/n
            for j in range(n+1):
                t = span*j
                z = self.ground(w.p(0., t, 0.).xy)
                w.rod(self.rail, 0., t, z-.164, 0., t, z+1.981, .043, DARK, 8)
                if j == n:
                    continue
                w.rod(self.rail, 0., t, z+1.923, 0., t+span, z+1.923, .032, DARK, 8)
                for k in range(-16, ceil(span/.123)):
                    p = .123*k
                    left, right = max(0., p), min(span, p+1.791)
                    if right-left < .014:
                        continue
                    for h, direction in [(.091, 1), (1.882, -1)]:
                        w.rod(self.rail, 0., t+left, z+h+direction*(left-p),
                              0., t+right, z+h+direction*(right-p), .004, DARK, 4)
            self.block('Yard fence', w, 0., w.w*.5, self.ground(w.o.xy)+.874, .082, w.w, 2.013)
        for y in (-1216.733, -1221.547, -1226.528):
            x = -282.346
            z = self.ground((x, y))
            self.body.box((x, y, z+.107), (1.071, 3.792, .421), 'la_oak')
            self.trim.box((x, y, z+.332), (.967, 3.694, .049), 'tp_Silt')
            for k in range(9):
                self.spray(Vector((x, y-1.612+.394*k, z+.459)), .25, 46)


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    grade = Grade(scene)
    col = group(scene, '191 | West Mall · Totem Field Studios and Field Station', MODULE)
    col['sources'] = 'VBL10223 VBL10432 VBL10433. UBC Archives, HRDEM, driveway 49, UBC Studios July 2022 and Google 3D.'
    records = json.loads((ROOT/'Build/Phase1/buildings.json').read_text(encoding='utf8'))
    palette()
    report = dict(cameras=VIEWS, walks=[])
    for code in SITES:
        record, = [r for r in records if r['code'] == code]
        house = Field(frame, grade, col, record)
        house.wing(house.rings[0])
        if code == 'TFS':
            house.studios()
        elif code == 'PLS2':
            house.plant_garage()
        else:
            house.field_station()
        house.emit()
        report[code] = house.stats
        report['walks'].extend(house.walks)
    for name, eye, target, lens in [
            ('FieldStudios', (-314.034, -1249.442), (-297.622, -1259.317, 81.871), 24.862),
            ('FieldGarage', (-305.979, -1236.614), (-296.569, -1227.942, 80.821), 20.683),
            ('FieldStation', (-299.104, -1244.776), (-308.448, -1234.846, 79.952), 21.114)]:
        camera(col, name, (*eye, house.ground(eye)+1.638), target, lens).parent = frame
    bpy.context.view_layer.update()
    return report
