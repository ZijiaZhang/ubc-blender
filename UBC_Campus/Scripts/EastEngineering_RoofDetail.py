"""Civil Laboratories and the public edges of the Campus Energy Centre."""
from math import pi

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'RoofDetail'
VIEWS = ('LaboratoryLane','PowerStreet')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'LABX | Cast corner': (CAST,[1.631,1.594,1.533]),
    'LABX | Power paving': (CAST,[1.293,1.239,1.143]),
    'LABX | Rusty Hut paving': (CAST,[1.131,1.088,.997]),
    'LABX | Soiled return': (CAST,[.68,.613,.524]),
    'LABX | Oxidized laps': (CAST,[.519,.133,.076]),
}
# Simplified GIS footprints clipped to this neighbourhood for the
# small double-sided directory drawing, in the same rotated Garden basis.
BLOCKS = (
    ('MSUB', [(274,-924), (274,-891), (286,-891), (286,-924)]),
    ('PAPC', [(103,-784), (107,-786), (105,-805), (50,-805), (50,-781), (61,-781), (61,-775), (104,-775)]),
    ('TEF3', [(169,-834), (164,-856), (160,-856), (157,-894), (129,-886), (131,-835), (163,-832)]),
    ('CEME', [(105,-608), (105,-619), (102,-619), (103,-666), (81,-663), (81,-638), (87,-638), (87,-634), (51,-634), (50,-689), (26,-689), (26,-629), (-8,-629), (-5,-608), (74,-608), (74,-601), (99,-602), (99,-608)]),
    ('CEC', [(233,-876), (233,-831), (268,-831), (268,-876)]),
    ('CBH', [(448,-575), (445,-649), (421,-649), (420,-637), (387,-637), (387,-595), (420,-595), (420,-577)]),
    ('ESC', [(-2,-674), (0,-638), (21,-639), (21,-674)]),
    ('ICCS', [(-40,-739), (19,-738), (19,-807), (14,-809), (0,-807), (0,-770), (-7,-770), (-7,-786), (-12,-786), (-12,-806), (-40,-806)]),
    ('MCDN', [(447,-522), (417,-521), (417,-515), (405,-515), (405,-511), (448,-511)]),
    ('DPAV', [(408,-663), (405,-690), (439,-695), (439,-710), (408,-716), (359,-715), (359,-711), (351,-710), (351,-695), (363,-690), (385,-690), (385,-669), (349,-670), (345,-658), (351,-658), (351,-651), (381,-653), (385,-648), (405,-648), (405,-663)]),
    ('KPAV', [(375,-538), (378,-558), (375,-564), (353,-564), (353,-593), (374,-593), (374,-599), (379,-599), (375,-619), (353,-619), (353,-634), (346,-636), (330,-636), (330,-619), (271,-619), (271,-538), (330,-538), (330,-520), (372,-523), (372,-538)]),
    ('BRC', [(267,-525), (271,-542), (265,-542), (265,-553), (222,-551), (223,-525)]),
    ('PHRM', [(448,-870), (343,-870), (343,-832), (448,-831)]),
    ('PPAV', [(303,-657), (327,-657), (330,-671), (318,-672), (314,-687), (275,-680), (250,-687), (248,-680), (236,-680), (236,-658), (245,-658), (245,-650), (273,-650), (271,-635), (292,-637), (292,-647), (303,-647)]),
    ('GMCG', [(161,-761), (162,-804), (138,-805), (139,-761), (151,-758)]),
    ('RIX', [(201,-756), (201,-806), (178,-806), (178,-753)]),
    ('BETY', [(-36,-525), (-40,-525), (-40,-511), (-36,-511)]),
    ('BETY', [(46,-534), (31,-529), (24,-532), (24,-517), (-11,-517), (-11,-541), (-18,-539), (-18,-546), (-31,-546), (-31,-511), (46,-511)]),
    ('PART', [(449,-886), (451,-952), (446,-952), (441,-960), (313,-959), (313,-950), (309,-950), (309,-940), (313,-940), (310,-889), (315,-890), (319,-883)]),
    ('FBIC', [(139,-519), (161,-520), (201,-518), (198,-533), (137,-533)]),
    ('THR2', [(-2,-912), (29,-914), (28,-938), (21,-938), (21,-930), (12,-926), (0,-928)]),
    ('THR2', [(-7,-939), (0,-947), (29,-947), (31,-961), (-19,-959), (-25,-910), (-12,-909)]),
    ('FSC', [(-40,-836), (-34,-832), (17,-832), (17,-868), (39,-868), (39,-858), (27,-853), (27,-830), (99,-830), (103,-833), (103,-859), (91,-859), (91,-852), (62,-852), (62,-873), (91,-873), (91,-866), (101,-866), (101,-892), (40,-895), (38,-886), (25,-893), (11,-884), (8,-893), (-40,-893)]),
    ('KAIS', [(-19,-568), (-15,-572), (-15,-616), (-8,-616), (-8,-625), (-15,-625), (-15,-653), (-40,-653), (-40,-568)]),
    ('AYOH', [(426,-783), (426,-767), (436,-767), (436,-783)]),
    ('PARH', [(198,-533), (198,-639), (133,-640), (133,-533)]),
    ('THR1', [(77,-922), (61,-926), (54,-930), (54,-938), (46,-939), (50,-911), (77,-911)]),
    ('THR1', [(97,-907), (97,-954), (90,-962), (43,-961), (46,-948), (76,-948), (81,-943), (83,-910), (91,-907)]),
    ('AMBS', [(431,-737), (440,-758), (426,-758), (426,-752), (421,-752), (421,-737)]),
    ('CHBE', [(162,-687), (162,-678), (173,-678), (173,-687)]),
    ('CHBE', [(192,-713), (198,-716), (198,-735), (139,-735), (139,-716), (144,-714), (131,-707), (130,-671), (155,-671), (155,-707), (151,-707), (151,-713), (186,-713), (186,-708), (181,-708), (181,-671), (203,-671), (203,-707), (199,-707), (199,-713)]),
    ('BRIM', [(111,-758), (90,-763), (90,-748), (94,-748), (92,-729), (92,-733), (62,-733), (62,-752), (53,-752), (52,-766), (40,-765), (40,-759), (31,-759), (32,-708), (92,-705), (92,-709), (99,-709), (99,-705), (109,-705)]),
    ('EDC', [(102,-687), (102,-694), (79,-693), (79,-687), (67,-687), (67,-670), (110,-670), (110,-687)]),
    ('DMP', [(48,-774), (45,-809), (31,-809), (29,-774)]),
    ('MCLD', [(-37,-726), (-37,-656), (-28,-653), (-23,-661), (-23,-704), (9,-704), (13,-706), (13,-719)]),
    ('LSC', [(362,-744), (362,-751), (357,-751), (357,-806), (233,-807), (233,-751), (228,-751), (228,-744), (243,-744), (231,-732), (240,-719), (259,-721), (263,-735), (280,-735), (281,-724), (292,-717), (306,-721), (311,-730), (328,-727), (328,-720), (357,-720), (357,-744)]),
    ('IRC', [(310,-511), (285,-514), (274,-511)]),
    ('CEML', [(107,-521), (105,-571), (93,-571), (97,-574), (97,-586), (-5,-587), (-5,-548), (34,-551), (37,-545), (44,-551), (62,-548), (62,-555), (66,-555), (66,-521), (80,-521), (84,-552), (79,-556), (88,-555), (88,-535), (97,-535), (97,-521)]),
)


def _directory(e,x,y):
    # Proportions from the DIALOG photograph. The printed diagram
    # is our own, drawn from UBC outlines, with a local position pin.
    h = e.ground(x,y)
    frame = e.form('Directory at rain garden',True)
    ink = e.form('Directory diagram')
    paper = e.paint('Pale blue enamel',(.557,.691,.722),.32,.088)
    grey = e.paint('Map ink',(.098,.183,.209),.59,.023)
    crimson = e.paint('Map marker',(.627,.024,.017),.523,.08)
    frame.box((x,y,h+.176),(.244,1.064,.521),e.zinc)
    frame.box((x,y,h+1.456),(.219,1.127,2.148),e.steel)
    for side in (-1,1):
        f = Face(x,y,side*pi*.5)
        f.put(ink,0.,.128,h+1.428,1.076,.037,1.977,e.navy)
        f.put(ink,0.,.153,h+1.313,.993,.021,1.007,paper)
        e.letters(f,'UBC',-.317,.156,h+2.172,.303)
        e.letters(f,'Health Sciences Mall',0.,.156,h+1.931,.914)
        e.letters(f,'Agronomy Road',-.167,.156,h+.626,.611)
        f.put(ink,0.,.157,h+2.372,1.028,.019,.029,e.opal)
        # The long roads use the same scale as the simplified drawings.
        sc = .00192
        def uv(a,b):
            return (a-205)*sc,h+1.31+(b+744)*sc
        for a in (119,213):
            u,z = uv(a,-744)
            f.put(ink,u,.168,z,.023,.005,.871,e.white)
        u,z = uv(205,-821)
        f.put(ink,u,.168,z,.94,.005,.018,e.white)
        for label,ring in BLOCKS:
            verts = [Vector((a,b,0)) for a,b in ring]
            if sum(p.x*q.y-q.x*p.y for p,q in zip(verts,verts[1:]+verts[:1]))<0:
                verts.reverse()
            faces = tessellate_polygon([verts])
            if faces:
                ink.add([f.point((a-205)*sc,.174,h+1.31+(b+744)*sc) for a,b,_ in verts],
                        faces,grey if label!='CEC' else e.navy)
        u,z = uv(x,y)
        ink.stem(f.point(u,.176,z),f.point(u,.189,z),.018,.018,crimson,12)
        f.put(ink,0.,.096,h+2.547,1.15,.289,.084,e.alloy)


def _power(e,s):
    light,walk,_,dirt,_ = e.scans
    # Slots below the west veil and between the two-storey window and
    # the public walk. Preserve both openings through the rain gardens.
    s.channel((232.771,-859.03),(232.771,-836.319))
    e.pavement(219.694,222.937,-875.784,-874.605,walk)
    e.pavement(222.959,232.488,-875.755,-874.417,walk)
    e.pavement(232.532,241.591,-878.164,-874.619,walk,1.937)
    e.pavement(266.923,268.157,-860.917,-856.608,walk)
    e.pavement(268.187,272.271,-861.441,-858.946,walk)
    s.channel((267.978,-860.798),(267.978,-856.817))
    s.channel((235.318,-876.845),(241.543,-876.845))
    _directory(e,222.582,-833.013)
    channels = e.form('West facade reflectors and pressure seals')
    west = Face(232.571,-831.169,-pi/2)
    for j in range(24):
        u = 4.586+j*(30.016-4.586)/23
        for z in (96.621,98.596,100.639,102.63,105.376,107.447,109.409):
            west.put(channels,u,-.704,z,.082,.062,.132,e.steel)
            channels.stem(west.point(u,-.682,z),west.point(u,-.659,z),.015,.015,e.zinc,7)
        if j%2:
            west.put(channels,u,-.191,103.957,.044,.246,2.574,e.zinc)
    for u0,u1,z in ((.518,4.457,99.811),(30.058,43.113,98.426)):
        west.put(channels,(u0+u1)/2,-.449,z,u1-u0,.773,.037,e.steel)
        west.put(channels,(u0+u1)/2,-.411,z-.031,u1-u0-.154,.093,.032,e.opal)
    # In the published photograph the rim of each rain garden is
    # broken into pale precast pieces with small weathered joints.
    for x0,x1,y0,y1 in ((223.341,229.525,-840.758,-831.996),
                         (223.122,229.507,-854.536,-845.549),
                         (223.062,229.929,-874.359,-859.485)):
        for a,b in (((x0,y1),(x1,y1)),((x1,y0),(x1,y1)),((x0,y0),(x1,y0))):
            p,q = Vector(a),Vector(b)
            n = max(2,round((p-q).length/1.184))
            for i in range(n):
                v = p.lerp(q,(i+.007)/n)
                w = p.lerp(q,(i+.993)/n)
                x = Vector((*v,e.ground(*v)+.172))
                y = Vector((*w,e.ground(*w)+.172))
                e.span(s.edges,x,y,.2,.048,light if i%5 else walk)
                if i%3==2:
                    e.span(s.edges,x,x.lerp(y,.031),.203,.051,dirt)
    # Retain the west, central and rear outlet groups. Add folds at
    # the roof penetrations, clamps and seam heads on the stepped deck.
    for x,y,r,low,high in [(239.342,v,.603,113.141,115.918) for v in (-863.901,-866.506,-869.114)]+[
            (238.412,-870.891,.722,113.246,115.003)]+[
            (245.572,v,.586,110.227,111.589) for v in (-844.699,-851.673,-858.69)]:
        channels.stem((x,y,low-.196),(x,y,low+.195),r+.274,r+.096,s.pewter,24)
        channels.stem((x,y,low+.199),(x,y,low+.259),r+.094,r+.036,e.zinc,24)
        for i in range(3):
            z = low+.347+i*(high-low-.669)/3
            channels.stem((x,y,z),(x,y,z+.032),r+.017,r+.017,e.zinc,24)
            channels.box((x-r,y,z+.021),(.067,.112,.081),e.alloy)
    for x,z in ((242.26,112.847),(253.923,109.716),(266.581,105.985)):
        channels.box((x,-853.263,z+.141),(.327,42.416,.178),e.zinc)
        for j in range(19):
            channels.box((x,-873.837+j*2.267,z+.217),(.36,.044,.081),s.pewter)


def _lab(e,s):
    _,_,walk,_,oxide = e.scans
    # Work around the previously built south rail and recessed doors.
    for x0,x1,y0,y1 in ((38.695,45.104,-589.343,-586.747),(-6.834,-5.147,-558.134,-554.285),
                         (-7.106,-5.18,-583.176,-580.981),(83.802,87.579,-552.172,-539.884),
                         (80.397,87.557,-555.107,-552.352),(86.23,87.578,-539.845,-534.568),
                         (95.788,96.457,-534.412,-520.789)):
        e.pavement(x0,x1,y0,y1,walk,1.359)
    s.channel((39.118,-588.975),(44.909,-588.975))
    s.channel((86.858,-550.411),(86.858,-543.248))
    f = Face(0.,-586.489,0.)
    for u in (40.301,44.062):
        f.put(e.frames,u,.25,95.191,.102,.211,4.772,e.zinc)
        for i in range(6):
            f.put(e.flash,u,.371,93.149+.761*i,.064,.058,.109,e.alloy)
    for i in range(6):
        x = 45.766+i*1.513
        z = e.ground(x,-588.279)
        s.metal.box((x,-588.279,z+.039),(.17,.145,.071),s.brown)
        for side in (-1,1):
            s.metal.stem((x+side*.054,-588.279,z+.043),(x+side*.054,-588.279,z+.089),.014,.014,e.zinc,6)
    # Pressed panel laps and the wind-driven oxide streaks under the cap.
    for a,b in ((-5.013,33.846),(52.734,97.163)):
        for i in range(round((b-a)/1.173)):
            x = a+1.173*i
            if min(abs(x-q) for q in (63.335,90.928))<.693:
                continue
            t = e.rng.uniform(.089,.795)
            f.put(e.flash,x,.129,99.679-.5*t,e.rng.uniform(.039,.136),.032,t,oxide)
            for z in (93.427,96.581,99.544):
                s.metal.stem(f.point(x,.128,z),f.point(x,.144,z),.019,.019,e.zinc,6)
    f = Face(-5.118,-552.736,-pi/2)
    f.put(e.flash,2.412,1.956,95.673,4.996,.108,.144,e.zinc)
    for u in (.161,2.512,4.627):
        f.put(s.small,u,1.248,95.738,.271,.414,.064,e.opal)
    for u in (.127,4.763):
        s.metal.stem(f.point(u,.203,92.398),f.point(u,.203,95.669),.043,.043,e.zinc,9)
        s.metal.stem(f.point(u,.203,95.669),f.point(u,1.966,95.659),.041,.041,e.zinc,9)
    # Caps for the roof monitors. Existing ridge corridor and glass remain visible.
    for a,b,y,n in ((-4.,33.,-560.19,7),(38.,76.,-562.61,7),
                     (-4.,33.,-578.11,7),(38.,90.,-577.114,9)):
        h = 99.794 if y < -572. else 97.041
        for i in range(n):
            x = a+(b-a)*(i+.5)/n
            for side in (-1,1):
                e.flash.box((x+side*.636,y,h+.348),(.066,3.703,.126),e.zinc)
                e.flash.box((x+side*.723,y,h+.071),(.138,3.835,.112),s.pewter)
                for j in range(5):
                    e.flash.box((x+side*.641,y+(j-2)*.838,h+.413),(.093,.069,.043),e.alloy)
    e.stats['roof_monitor_caps'] = 30


def build(scene):
    e = Exterior(scene,'Civil lab lane and energy display',MODULE,'VBL10330','LABX',
                 'VBL10330, VBL10339. Civil Laboratory imagery, DIALOG, UBC Living Labs, GIS directory footprints, paving and routes.',SCANS)
    e.stats['other_uids'] = ['VBL10339']
    s = Streetside(e)
    _lab(e,s)
    _power(e,s)
    return e.finish(((VIEWS[0],-12.917,-561.44,(-5.287,-555.799,94.53),26.),
                     (VIEWS[1],220.379,-827.812,(228.861,-840.155,100.398),22.)))
