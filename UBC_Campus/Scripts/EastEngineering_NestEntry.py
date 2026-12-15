"""Street-level south portal at the AMS Nest, on UniversityStudies_Nest's grid.

Replace the text-only object Nest | Street lettering via the build driver.
Carry forward the civic address at the same location, then restore the smaller
two-line entrance identification. All other prior objects remain.
"""
from math import atan2, cos, sin, pi, tau, hypot
from mathutils import Vector
from EastEngineering_Facades import Exterior, Face
from UniversityStudies_Nest import DOORS


MODULE = 'NestEntryDetail'
VIEWS = ('NestEntryClose','NestEntrySide')
UID = 'VBL10407'
SCANS = {
    'NESP | Dark seat': ('Architecture/fine_grained_wood_base.jpg',[1.029,.411,.203]),
    'NESP | Cast toe': ('Architecture/concrete_wall_007_base.jpg',[1.109,1.116,1.086]),
}


def build(scene):
    e = Exterior(scene,'611 | University Boulevard · Nest south entry',MODULE,UID,'NESP',
                 'UBCV NEST 1454, July 2019 UBC Studios CIHM0ogKEICAgIDa3arpXA, DIALOG exterior 03',SCANS)
    timber,stone = e.scans
    silver = e.paint('Satin aluminium',(.598,.636,.646),.361,.488)
    dull = e.paint('Aluminium returns',(.284,.321,.336),.457,.434)
    fine = e.paint('Polished pulls',(.671,.698,.697),.239,.719)
    dim = e.paint('Dark lobby panes',(.027,.044,.044),.124,.349)
    black = e.paint('Structural silicone',(.009,.012,.016),.592,.093)
    white = e.paint('White vinyl',(.812,.831,.804),.501,.042)
    cream = e.paint('Rolled fascia',(.741,.757,.728),.428,.242)
    gold = e.paint('Round door decal',(.812,.541,.016),.389,.102)
    red = e.paint('Red panel',(.412,.021,.027),.426,.125)
    beam = e.paint('Dark reveal',(.067,.042,.037),.514,.243)
    portal = e.form('Door casings and insulated thresholds')
    hware = e.form('Pulls pivots and aluminium operator')
    skin = e.form('Pressure caps and vertical seals')
    lites = e.form('Dark green infills')
    soffit = e.form('Beam ends and reveal')
    bench = e.form('Curved bench and low kerb',True)
    slats = e.form('Radial seat boards')
    arch = e.form('Rounded concrete between V arms')
    civic = Face(230.884,-275.163,0.)
    for label,depth,z,w in (('6133',0.,93.622,.817),('University Blvd',.005,93.277,.831)):
        e.letters(civic,label,0.,depth,z,w,silver)

    x,y = DOORS[1454]
    z = e.ground(x,y)+.035
    f = Face(x,y,0.)
    def p(u,d,h): return f.point(u,d,z+h)
    def B(layer,u,d,h,w,t,height,k): f.put(layer,u,d,z+h,w,t,height,k)
    def pin(layer,u,d,h,r,l,k):
        layer.stem(p(u,d,h),p(u,d+l,h),r,r,k,20)
    def ink(path,d,r=.0038):
        for a,b in zip(path,path[1:]):
            e.signs.stem(p(a[0],d,a[1]),p(b[0],d,b[1]),r,r,white,6)
    def circle(u,h,r,d,a=0.,b=tau):
        ink([(u+r*cos(a+(b-a)*i/24),h+r*sin(a+(b-a)*i/24)) for i in range(25)],d)

    # Four tall metal leaves in two separate pairs, divided by one fixed
    # glazed light on a concrete toe. Western auxiliary pair has no pulls.
    # The main face covers older projecting bars at d=.403. The thin glass
    # return dies into the old jamb at the ends, keeping the datum unchanged.
    for centre,step,main in ((-1.115,.934,True),(1.115,.934,True),(-5.302,.963,False)):
        B(portal,centre,.316,1.377,2*step+.069,.203,2.739,black)
        B(portal,centre,.351,.027,2*step+.06,.272,.037,dull)
        B(portal,centre,.435,2.701,2*step+.056,.062,.077,silver)
        for s in (-1,1):
            u = centre+s*.5*step
            B(lites,u,.419,1.384,step-.031,.021,2.604,dim if main else e.glass[2])
            for side in (-1,1):
                a = u+side*(step*.5-.048)
                B(portal,a,.422,1.353,.089,.075,2.629,silver)
                B(portal,a-side*.049,.435,1.35,.013,.018,2.467,black)
                B(portal,a+side*.037,.452,1.355,.005,.019,2.582,dull)
            for h,dy in ((.115,.15),(2.584,.16)):
                B(portal,u,.425,h,step-.167,.073,dy,silver)
                B(portal,u,.461,h-.057,step-.182,.007,.006,dull)
            for h in (.25,1.336,2.485):
                hinge = u+s*(step*.5-.027)
                hware.stem(p(hinge,.463,h-.081),p(hinge,.463,h+.081),.012,.012,fine,12)
                B(hware,hinge,.46,h,.038,.018,.147,dull)
            if main:
                v = centre+s*.118
                for h in (.426,2.147):
                    pin(hware,v,.423,h,.026,.023,dull)
                    pin(hware,v,.444,h,.012,.096,fine)
                hware.stem(p(v,.542,.242),p(v,.542,2.358),.014,.014,fine,14)
                for h in (.242,2.358): pin(hware,v,.527,h,.013,.03,dull)
            else:
                B(portal,u,.437,1.019,step-.181,.019,.037,dull)
        if not main:
            e.box('Auxiliary pair',p(centre,.281,1.349),(2*step+.079,.354,2.698))
    B(lites,0.,.366,1.404,.332,.104,2.56,e.glass[1])
    B(portal,0.,.333,.104,.32,.334,.171,stone)
    B(portal,0.,.419,.205,.321,.061,.048,silver)
    for d in (-1,1):
        B(portal,d*.168,.416,1.371,.054,.096,2.697,silver)
        B(portal,d*2.069,.308,1.372,.051,.291,2.718,dull)
    # Upper glazing across the entrance. The white horizontal bands run
    # continuously from the small left pair across the centre to the corner.
    lo,hi = 2.752,92.423-z
    a,b = -6.7,3.509
    for j in range(7):
        left = a+(b-a)*j/7.
        right = a+(b-a)*(j+1)/7.
        B(lites,(left+right)*.5,.301,(lo+hi)*.5,right-left-.013,.045,hi-lo,e.glass[(2,1,3,2,2,1,2)[j]])
        B(skin,left,.325,(lo+hi)*.5,.024,.023,hi-lo,black)
    for h in (lo,hi-1.047,hi):
        B(skin,(a+b)*.5,.362,h,b-a+.036,.157,.055,silver)
        B(skin,(a+b)*.5,.398,h-.032,b-a+.036,.084,.012,dull)
    for u,w in ((-6.503,.398),(-3.214,2.244),(2.805,1.386)):
        B(lites,u,.186,1.422,w,.038,2.618,dim if u>0. else e.glass[2])
        B(portal,u,.237,.101,w,.303,.208,stone)
        B(skin,u,.24,.217,w,.238,.037,silver)
        B(skin,u+(.227 if u>0. else 0.),.211,1.45,.028,.036,2.572,black)
    B(skin,b,.274,hi*.5,.089,.29,hi,silver)
    B(soffit,1.673,.312,92.553-z,3.712,.287,.248,beam)
    B(soffit,3.503,3.381,92.546-z,.246,6.129,.252,beam)

    # The name appears on the first fixed light at right. Keep the short
    # lines and circular graphics distinct without inventing small print.
    u = 2.551
    for line,h,w in (('A M S',1.968,.195),('STUDENT NEST',1.879,.655)):
        e.letters(f,line,u,.218,z+h,w,white)
    ink([(u-.074,1.612),(u-.074,1.795),(u+.074,1.795),(u+.074,1.612)],.217)
    circle(u,1.612,.074,.217,pi,tau)
    B(e.signs,u,.219,1.743,.116,.006,.011,white)
    for i in range(-2,3):
        c = u+i*.139
        circle(c,1.316,.057,.217)
        ink([(c-.04,1.357),(c+.04,1.275)],.219)
    for i in range(17):
        B(e.signs,u+(i-8)*.038,.219,1.19,.031,.004,.009+.004*(i%3),white)
    pin(e.signs,u,.21,1.074,.069,.006,white)
    B(e.signs,u,.217,.946,.715,.004,.004,white)
    pin(e.signs,1.623,.431,1.531,.092,.007,gold)
    B(e.signs,1.623,.439,1.531,.174,.002,.016,black)
    # Retain the existing operating disk, clad its round stem in the
    # four slender aluminium faces visible from UBC Studios' low angle.
    post = Face(207.834,-249.831,0.)
    low = e.ground(207.834,-249.831)
    post.put(hware,0.,0.,(87.449+low)*.5,.139,.139,87.449-low,silver)
    post.put(hware,0.,0.,low+.034,.189,.189,.041,dull)
    post.put(hware,0.,0.,87.715,.157,.157,.017,black)
    post.put(hware,0.,.077,87.364,.065,.023,.122,black)
    post.put(hware,0.,.08,87.654,.064,.013,.064,e.navy)
    for i in range(4):
        post.put(hware,0.,.1185,87.537+i*.008,.055,.002,.002,dull)
    for s in (-1,1):
        post.put(hware,s*.061,.073,(low+87.379)*.5,.008,.011,87.379-low,dull)

    # Pale soffit return, inset panel and a slatted timber seat that bends
    # with the as-modelled retail wall. Keep the covered through route free.
    B(skin,4.256,.188,.615,1.432,.055,.788,cream)
    B(skin,4.256,.217,.593,.423,.026,.239,dull)
    B(skin,4.256,.221,.879,.333,.027,.131,red)
    B(soffit,7.289,.213,92.173-z,7.597,.225,.808,cream)
    B(soffit,7.289,.265,91.743-z,7.602,.197,.058,dull)
    B(soffit,7.289,.315,91.709-z,7.596,.044,.033,e.opal)
    def turn(t,r):
        return Vector((215.929+r*sin(t),-235.608-r*cos(t),0.))
    for j in range(12):
        a,b = turn(j*pi/24,13.378),turn((j+1)*pi/24,13.378)
        w = (b-a).length
        g = Face(a.x,a.y,atan2(b.y-a.y,b.x-a.x))
        g.put(soffit,w*.5,.213,92.173,w+.027,.225,.808,cream)
        g.put(soffit,w*.5,.271,91.743,w+.039,.197,.058,dull)
        g.put(soffit,w*.5,.318,91.709,w+.044,.036,.033,e.opal)
        g.put(skin,0.,.175,89.111,.041,.048,5.201,black)
        g.put(skin,w*.5,.197,86.526,w+.031,.202,.222,stone)
    # Solid seat supports use the same tangent as the boards to avoid
    # turning the shop corner into one oversized rectangular blocker.
    for j in range(55):
        t = (j+.5)*.011
        a = turn(t,13.378)
        g = Face(a.x,a.y,t)
        base = e.ground(a.x+.538*sin(t),a.y-.538*cos(t))
        g.put(bench,0.,.407,base+.14,.151,.406,.513,stone)
        g.put(slats,0.,.429,base+.401,.149,.557,.042,e.slate)
        g.put(slats,0.,.452,base+.457,.142,.581,.086,timber)
        for d in (.244,.653):
            slats.stem(g.point(0.,d,base+.497),g.point(0.,d,base+.502),.008,.008,dull,8)
    # Fillet the exposed inner saddle of the large V, with shallow form
    # joints at right angles to each raked precast arm.
    for i in range(18):
        a = (i-9)*.091
        b = a+.091
        shape = [(a,86.858),(b,86.858),(b,86.92+.718*(abs(b)/.819)**3),
                 (a,86.92+.718*(abs(a)/.819)**3)]
        arch.add([(220.159+t,-273.438+offset,h) for offset in (-.604,.604) for t,h in shape],
                 [(0,1,2,3),(7,6,5,4),(3,2,6,7)],stone)
    for s in (-1,1):
        start = Vector((220.159+s*.91,-273.438,85.485))
        axis = Vector((s*3.181,0.,7.576))
        for q in (.314,.536,.758):
            r = 1.+.033*q
            arch.stem(start+axis*(q-.0009),start+axis*(q+.0009),r,r,dull,28)
    e.stats['door_1454_garden_m'] = [x,y,round(z,3)]
    e.stats['south_pairs'] = 3
    e.stats['pano'] = 'CIHM0ogKEICAgIDa3arpXA'
    return e.finish(((VIEWS[0],202.244,-253.358,(205.271,-249.31,z+1.958),22.3),
                     (VIEWS[1],211.79,-254.311,(205.31,-249.345,z+2.48),22.8)))
