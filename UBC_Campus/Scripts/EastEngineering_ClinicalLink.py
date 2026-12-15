"""Public arrival at the Centre for Brain Health."""
from math import atan2, ceil, cos, pi, sin, tau

from mathutils import Vector
from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside


MODULE = 'ClinicalLink'
VIEWS = ('NeuronGallery','HospitalLoop')
UID = 'VBL10103'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'CBHX | Pale cement': (CAST,[1.271,1.268,1.236]),
    'CBHX | Worn granite': (CAST,[.894,.922,.917]),
    'CBHX | Splash stain': (CAST,[.565,.559,.531]),
    'CBHX | Yellow cedar': ('Architecture/fine_grained_wood_base.jpg',[2.625,1.804,.936]),
}


class RoadPaint:
    """Three local text axes on a terrain surface, with out = sky."""
    def __init__(self,e,x,y,angle=.0):
        self.e,self.x,self.y = e,x,y
        self.c,self.s = cos(angle),sin(angle)
        self.h = {}

    def point(self,u,d,z):
        x = self.x+self.c*u-self.s*z
        y = self.y+self.s*u+self.c*z
        k = (round(x,2),round(y,2))
        if k not in self.h:
            self.h[k] = self.e.ground(x,y)
        return Vector((x,y,self.h[k]+d))


def build(scene):
    e = Exterior(scene,'Brain Health drop-off',MODULE,UID,'CBHX',
                 'CBH, parking 201, traffic island 599, paths 602 and 692, Stantec, UBC Studios July 2022',SCANS)
    paving,stone,stain,cedar = e.scans
    s = Streetside(e)
    curb = e.form('Roundabout kerb and drains')
    plates = e.form('Joints on the approach')
    kiosk = e.form('Parking meter head and stand')
    screens = e.form('Vitreous trim, canopy boards and door details')
    paint = e.paint('Traffic white',(.724,.737,.712),.707,.017)
    silver = e.paint('Light brushed aluminium',(.611,.669,.686),.37,.34)
    rubber = e.paint('Rubber inserts',(.023,.031,.029),.64,.043)
    marine = e.paint('Glass backpaint',(.041,.098,.116),.249,.347)
    # Circulation around the turning circle. Preserve the central 4.6 m
    # island shape from survey polygon 599 rather than fitting a circle.
    island = [(396.70,-565.12),(396.79,-566.02),(396.53,-566.89),(395.96,-567.59),
              (395.17,-568.02),(394.27,-568.11),(393.41,-567.86),(392.72,-567.29),
              (392.29,-566.50),(392.20,-565.60),(392.46,-564.73),(393.03,-564.03),
              (393.82,-563.60),(394.72,-563.51),(395.58,-563.76),(396.28,-564.33)]
    centre = Vector((394.495,-565.796,0.))
    def raised(p,d):
        return Vector((p.x,p.y,e.ground(p.x,p.y)+d))
    for i,(u,v) in enumerate(zip(island,island[1:]+island[:1])):
        a,b = [Vector((*p,0.)) for p in (u,v)]
        p,q = raised(a,.099),raised(b,.099)
        e.span(curb,p,q,.194,.173,stone if i%3 else paving)
        e.span(plates,raised(a,.185),raised(b,.185),.178,.012,paving)
        e.span(plates,raised(centre.lerp(a,.959),.163),raised(centre.lerp(b,.959),.163),
               .043,.018,stain)
        ai,bi = a.lerp(b,.006),b.lerp(a,.006)
        centre0 = centre.lerp((ai+bi)/2,.022)
        curb.add([raised(v,.155) for v in (centre0,bi,ai)],[(0,1,2)],paving)
    e.box('Drop off island',(centre.x,centre.y,e.ground(centre.x,centre.y)+.07),(3.318,3.318,.148))
    # The words follow the short stop zone and the TIN camber.
    e.letters(RoadPaint(e,416.162,-570.063,pi),'15 MINUTES MAXIMUM',0.,.03,0.,8.617,paint)
    for y in (-571.282,-568.918):
        for a,b in ((410.94,411.891),(420.654,421.681)):
            e.span(plates,(a,y,e.ground(a,y)+.028),(b,y,e.ground(b,y)+.028),.098,.009,paint)
    for x in (410.998,421.648):
        for y in (-571.278,-569.027):
            v = y+.373 if y< -570 else y-.351
            e.span(plates,(x,y,e.ground(x,y)+.028),(x,v,e.ground(x,v)+.028),.093,.008,paint)
    # North landing. Detour around original pool and benches. The
    # existing walkway is retained from the vestibule to y -574.021.
    for xa,xb,ya,yb in ((401.256,415.619,-576.294,-573.27),
                         (404.272,415.619,-573.246,-572.229),
                         (415.677,420.329,-574.01,-571.819),
                         (420.349,435.473,-576.415,-571.823),
                         (435.508,447.442,-575.284,-572.221),
                         (404.167,406.879,-580.06,-576.315),
                         (380.537,383.407,-603.489,-583.424),
                         (383.423,386.509,-586.307,-583.478),
                         (383.433,386.384,-603.491,-598.437),
                         (380.561,382.898,-634.497,-603.532),
                         (383.452,386.469,-609.143,-607.129),
                         (384.799,386.439,-631.098,-609.199),
                         (379.798,382.828,-641.464,-635.275),
                         (415.289,420.31,-642.522,-637.28),
                         (418.129,420.367,-649.204,-644.371),
                         (447.344,453.726,-644.161,-642.727)):
        e.pavement(xa,xb,ya,yb,paving,1.186)
    for a,b in (((407.38,-572.016),(415.372,-572.019)),
                ((422.021,-572.073),(435.177,-572.076)),
                ((381.171,-598.135),(381.15,-603.593)),
                ((416.23,-592.104),(419.883,-592.106))):
        s.channel(a,b,.147)
    # Charcoal meter beside the line of original square bollards.
    x,y = 414.986,-575.582
    h = e.ground(x,y)
    f = Face(x,y,pi)
    f.put(kiosk,0.,0.,h+.48,.138,.167,1.014,e.steel)
    f.put(kiosk,0.,0.,h+.035,.309,.337,.085,s.pewter)
    f.put(kiosk,0.,0.,h+1.262,.372,.248,.744,e.steel)
    f.put(kiosk,0.,.123,h+1.294,.329,.054,.59,s.pewter)
    f.put(kiosk,0.,.158,h+1.421,.261,.021,.181,marine)
    f.put(kiosk,0.,.171,h+1.304,.257,.032,.046,e.black)
    for i in range(3):
        for j in range(3):
            f.put(kiosk,.049*(j-1),.186,h+1.112+.045*i,.037,.019,.032,e.steel)
    f.put(kiosk,0.,.0,h+1.654,.414,.304,.067,e.steel)
    e.box('Meter',(x,y,h+.838),(.38,.306,1.694))
    # Exposed mullion legs on the thin vestibule, door kick guards and
    # three rows of bronze downlight collars in the projection soffit.
    f = Face(418.0826,-594.464,pi)
    h = e.ground(418.0826,-594.464)+.019
    for i in range(27):
        f.put(screens,(i-13)*.166,1.156,h+5.294,.159,2.476,.063,cedar)
    for side in (-1,1):
        u = side*2.111
        for sign in (-1,1):
            f.put(screens,u+sign*.081,.423,h+2.641,.024,.037,5.286,silver)
        f.put(screens,u,.441,h+.206,.306,.072,.423,s.pewter)
        f.put(screens,side*.493,.212,h+.226,.878,.067,.112,silver)
        for j in range(3):
            d = .512+j*.792
            v = side*1.577
            screens.stem(f.point(v,d,h+5.219),f.point(v,d,h+5.275),.131,.127,e.steel,12)
            screens.stem(f.point(v,d,h+5.216),f.point(v,d,h+5.226),.092,.092,e.opal,12)
    # Remove water at the door while allowing the original paver
    # courses immediately outside the mat to stay in view.
    for i in range(31):
        y = -594.036+i*.047
        for j in range(4):
            x = 416.739+(j+.5)*.663
            screens.box((x,y,e.ground(x,y)+.036),(.657,.041,.021),s.pewter if i%4 else rubber)
    # Mechanical attachments of the original slatted bench backs.
    for x,y,a in ((401.097,-582.429,.0),(404.577,-582.424,.0),(408.256,-582.4,.0),
                  (410.876,-581.367,pi/2),(398.143,-586.829,pi),(394.963,-586.823,pi)):
        f = Face(x,y,a)
        z = e.ground(x,y)
        for sign in (-1,1):
            u = sign*.866
            f.put(screens,u,-.324,z+.642,.092,.056,.511,e.steel)
            f.put(screens,u,-.291,z+.092,.144,.141,.169,e.steel)
            for i in range(5):
                screens.stem(f.point(u,-.332,z+.537+i*.084),f.point(u,-.361,z+.537+i*.084),
                             .014,.014,e.alloy,7)
    return e.finish((
        (VIEWS[0],416.801,-583.624,(410.271,-594.392,100.842),20.48),
        (VIEWS[1],404.847,-572.917,(418.115,-575.741,94.611),21.18)))
