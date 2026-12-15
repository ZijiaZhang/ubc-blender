"""IBLC • west door joinery. Detail pass tied to Barber_Enrichment's local datum.
The main structure, door leaves, light, sign characters and contacts stay in place.
"""
from math import radians
from mathutils import Matrix, Vector
from Campus_Access import camera
from EastEngineering_Facades import Exterior


MODULE = 'BarberEntryDetail'
VIEWS = ('BarberEntryClose','BarberHandle')
UID = 'VBL10080'
WOOD = 'Architecture/fine_grained_wood_base.jpg'
SCANS = {
    'IBWD | Quartered oak': (WOOD,[1.406,.662,.307]),
    'IBWD | Oiled edge': (WOOD,[1.81,.949,.469]),
    'IBWD | End grain': (WOOD,[.862,.393,.185]),
}


def build(scene):
    e = Exterior(scene,'602 | Barber west entrance joinery',MODULE,UID,'IBWD',
                 'UBC Studios July 2019 CIHM0ogKEICAgIDanb6_IA (62 deg) and CIHM0ogKEICAgIDa_enrGA (43 deg).',SCANS)
    oak,edge,endgrain = e.scans
    dark = e.paint('Rebated meeting edge',(.032,.015,.008),.536,.025)
    brown = e.paint('Aged bronze',(.139,.078,.035),.446,.641)
    rubbed = e.paint('Handled brass',(.465,.259,.095),.288,.718)
    brass = e.paint('Drawn brass',(.344,.172,.048),.362,.689)
    split = e.paint('Blackened slits',(.016,.012,.009),.442,.297)
    wood = e.form('Outer stiles and rails')
    beads = e.form('Mitred glazing stops')
    name = e.form('Rebated name rail and end caps')
    pulls = e.form('Patinated mounts and knuckles')
    feet = e.form('Kick plate edges and fixings')
    datum = Vector((0.,-17.08,87.56))
    def p(x,y,z):
        return datum + Vector((x,y,z))

    def mould(f,y,z,width,height,profile):
        """Concentric rings meet on mitres. Material on each new ring finishes its slope."""
        previous = None
        for x,inset,finish in profile:
            h,w = height*.5-inset,width*.5-inset
            current = [p(x,y+a*w,z+b*h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            if previous is not None:
                f.add(previous+current,[(i,4+i,4+(i+1)%4,(i+1)%4) for i in range(4)],finish)
            previous = current

    # S1 shows two columns per leaf but a single much *narrower* strip in
    # each fixed light. Take up the excess on both edges with oiled boards.
    # The step at the sill follows the existing difference in glass heights.
    for s in (-1,1):
        side = s*1.414
        leaf = s*.502
        for d in (-1,1):
            wood.box(p(38.638,side+d*.213,1.801),(.044,.198,2.076),oak)
            wood.box(p(38.609,side+d*.285,1.801),(.016,.012,2.068),endgrain)
            wood.box(p(38.608,side+d*.277,1.801),(.019,.005,2.067),edge)
        wood.box(p(38.656,side,.635),(.064,.599,.329),oak)
        mould(wood,side,.63,.528,.242,[
            (38.625,0.,endgrain),(38.61,.007,endgrain),(38.605,.014,edge),
            (38.605,.023,oak),(38.616,.044,oak),(38.625,.047,dark)])
        # Rear returns terminate against the existing opaque glazing.
        for centre,width,xface,glass,rails in (
                (side,.228,38.603,38.701,(.782,1.341,2.294,2.79)),
                (leaf+s*.2035,.347,38.611,38.666,(.931,1.341,2.294,2.753)),
                (leaf-s*.2035,.347,38.611,38.666,(.931,1.341,2.294,2.753))):
            for low,high in zip(rails,rails[1:]):
                mould(beads,centre,(low+high)*.5,width+.014,high-low-.054,[
                    (xface+.031,0.,oak),(xface+.002,0.,oak),
                    (xface,.005,edge),(xface,.012,oak),
                    (xface+.006,.017,oak),(xface+.007,.021,endgrain),
                    (xface+.004,.024,edge),(xface+.004,.028,oak),
                    (xface+.021,.034,oak),(glass-.007,.034,endgrain),
                    (glass-.004,.038,dark),(glass,.038,dark)])
        # Stepped apron and the broad solid rail below the inscription.
        for z,h in ((.732,.303),(2.832,.117)):
            mould(wood,leaf,z,.848,h,[
                (38.692,0.,oak),(38.647,.004,oak),(38.643,.009,edge),
                (38.643,.023,oak),(38.648,.028,endgrain),
                (38.657,.039,oak),(38.691,.04,endgrain)])
        wood.box(p(38.628,s*.047,1.676),(.033,.062,2.435),oak)
        wood.box(p(38.605,s*.023,1.677),(.02,.015,2.429),endgrain)
        wood.box(p(38.614,s*.966,1.67),(.048,.077,2.428),oak)
        wood.box(p(38.589,s*.996,1.67),(.019,.009,2.413),dark)
    wood.box(p(38.62,0.,1.676),(.052,.033,2.438),dark)

    # Preserve the 3.23 m raised inscription. Frame it with the shadow
    # line and a shallow bevel on the ochre coloured timber header.
    mould(name,0.,3.012,3.562,.196,[
        (38.644,0.,oak),(38.602,.002,oak),(38.596,.009,edge),
        (38.596,.014,oak),(38.604,.019,endgrain),(38.64,.021,dark)])
    for s in (-1,1):
        name.box(p(38.632,s*1.698,3.012),(.025,.114,.151),oak)
        name.box(p(38.615,s*1.645,3.012),(.009,.006,.148),endgrain)
        for h in (2.968,3.056):
            name.stem(p(38.614,s*1.702,h),p(38.622,s*1.702,h),.006,.009,brown,12)

    def fixing(f,x,y,z,r,angle):
        f.stem(p(x+.001,y,z),p(x-.0022,y,z),r,r*.86,brass,12)
        f.box(p(x-.00257,y,z),(.0011,1.43*r,.27*r),split,Matrix.Rotation(radians(angle),3,'X'))

    # Retain the vertical handles and their original four centres. Model
    # turned shoulders, wear at each corner and the fine reveal of the plate.
    for s in (-1,1):
        y = s*.112
        mould(pulls,y,1.574,.094,.738,[
            (38.605,0.,brown),(38.595,.002,brown),(38.593,.005,brass),
            (38.593,.007,brown),(38.602,.008,split)])
        for z in (1.402,1.805):
            pulls.stem(p(38.598,y,z),p(38.583,y,z),.039,.041,brown,24)
            pulls.stem(p(38.584,y,z),p(38.58,y,z),.041,.037,rubbed,24)
            pulls.stem(p(38.581,y,z),p(38.576,y,z),.033,.031,brass,24)
            pulls.stem(p(38.577,y,z),p(38.561,y,z),.029,.021,brown,20)
        for z,d in ((1.376,1),(1.831,-1)):
            pulls.stem(p(38.538,y,z),p(38.538,y,z+d*.013),.024,.026,brass,20)
            pulls.stem(p(38.538,y,z+d*.013),p(38.538,y,z+d*.016),.026,.023,rubbed,20)
        pulls.stem(p(38.594,y,1.256),p(38.585,y,1.256),.032,.029,brown,20)
        pulls.stem(p(38.5855,y,1.256),p(38.582,y,1.256),.022,.02,rubbed,20)
        pulls.box(p(38.581, y,1.256),(.003,.003,.021),split)
        for z in (1.227,1.919):
            for d in (-1,1):
                fixing(pulls,38.596,y+d*.035,z,.0058,s*31+d*23+z*40)
        for z in (.702,1.642,2.683):
            for k in (-1,0,1):
                a = z+k*.048
                pulls.stem(p(38.588,s*.997,a-.023),p(38.588,s*.997,a+.023),.015,.015,brown,16)
                pulls.stem(p(38.588,s*.997,a+.021),p(38.588,s*.997,a+.0235),.0155,.015,brass,16)
                pulls.box(p(38.599,s*(.997+(.021 if k else -.021)),a),(.022,.038,.043),brown)
        # The existing kick plates begin at 38.708. Keep their broad faces.
        mould(feet,s*.502,.513,.873,.105,[
            (38.709,0.,brown),(38.702,.002,brown),(38.702,.006,brass),
            (38.709,.008,rubbed)])
        for k in range(5):
            for z in (.476,.552):
                fixing(feet,38.707,s*.502+.205*(k-2),z,.0055,19*k+s*28+z*145)

    # The top landing is at 87.999 m, above the courtyard TIN. Both
    # approach views stand on this same, already walkable surface.
    for label,x,y,focus,lens in (
            (VIEWS[0],34.19,-16.56,p(38.622,0.,2.146),24.),
            (VIEWS[1],37.382,-17.679,p(38.54,0.,1.608),41.)):
        camera(e.col,label,(x,y,89.639),focus,lens).parent = e.frame
        e.stats['cameras'].append(label)
    e.stats['reference_panos'] = ['CIHM0ogKEICAgIDanb6_IA','CIHM0ogKEICAgIDa_enrGA']
    return e.finish(())
