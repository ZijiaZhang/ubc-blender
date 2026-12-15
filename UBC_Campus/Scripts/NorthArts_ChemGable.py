"""Chemistry D, 2036 Main Mall. Private copies and calibrated west details.
Pending user testing. See NorthArts_ChemGable.md for controls and uncertainties.

VISUALS can be imported outside Blender. The parallel doorway study owns
CHEM | Oriel and voussoirs and applies the identical height map to its copy.
"""
from math import pi, cos, sin, tau, atan2, hypot

MODULE = "ChemGable"
VIEWS = ("ChemHigh","ChemWall")
UIDS = ("VBL10328",)
TAG = "D west | "
TITLE = "622 | Chemistry · Main Mall high windows"
CY = -161.479
PIVOT = 95.46
SOURCE_TOP = 113.7678
TARGET_TOP = 107.65
HISTORIC = "CLAN | Chemistry · Historic D"
SHARED = "CLAN | Chemistry roofline and copper leaders"
VISUALS = (HISTORIC,SHARED,"CLAN | D · lane stone")
VISUALS += tuple("CHEM | "+label for label in (
    "West backing","Coursed granite","Stone mullions and trim",
    "Leaded glazing bars","Reflected daylight","Copper leaders and hoppers"))
VISUALS += tuple("CLAN | D · coursed return "+str(i) for i in
                 (6,7,8,9,15,16,17,18,19,22,23,24,26,38,41,43,44,52,53))
VISUALS += tuple("CLAN | D · historic bay "+str(i) for i in (25,39,40,42))


def height(z):
    return min(z,PIVOT)+max(0.,z-PIVOT)*((TARGET_TOP-PIVOT)/(SOURCE_TOP-PIVOT))


# Reuse the original Blender and Godot finish registrations for copied
# stonework, including the v054 return elevations on the service side.
SCANS = {
    "IBLC | Ashlar":("Architecture/stone_brick_wall_001_base.jpg",[2.10]*3),
    "IBLC | Granite":("Architecture/granite_wall_base.jpg",[1.12]*3),
    "Garden | Coping":("Architecture/concrete_wall_007_base.jpg",[.71,.67,.65]),
}
for i,gain in enumerate((.79,.9,1.,1.07,1.17)):
    SCANS["CHEM | Granite "+str(i)] = ("Architecture/granite_wall_base.jpg",
                                       [gain*1.10,gain*1.08,gain*1.07])
for label,tint in (("White brick",[1.896,1.879,1.796]),("Warm grey",[1.433,1.314,1.189]),
                   ("Pale cast",[1.621,1.576,1.518]),("Runoff",[.647,.631,.599])):
    SCANS["CLAN | "+label] = ("Architecture/concrete_wall_007_base.jpg",tint)
for label,tint in (("Board mark",[1.191,1.167,1.103]),("Limestone",[1.461,1.374,1.206]),
                   ("Pale return",[1.613,1.574,1.441]),("Exposed edge",[.815,.807,.767]),
                   ("Plinth",[.632,.669,.655]),("Roof",[.354,.391,.426])):
    SCANS[TAG+label] = ("Architecture/concrete_wall_007_base.jpg",tint)


def build(scene):
    from NorthArts_Architecture import assembly, surfaces
    from mathutils import Matrix, Vector
    m = assembly(scene,TAG,MODULE,TITLE,
                 "UBC Chemistry VSBL10041, UBC Science and LFS photos, July 2019 UBC Studios, NRCan DSM.",
                 UIDS,surfaces(TAG))
    col = scene.collection.children[TITLE]
    col["roof_datum_m"] = TARGET_TOP
    col["fixed_through_m"] = PIVOT
    col["research"] = "Documentation/Research/NorthArts_ChemGable.md"
    frame = scene.objects["EPSG 32610 · Garden frame"]
    inv = frame.matrix_world.inverted()
    for label in VISUALS:
        src = scene.objects[label]
        obj = src.copy()
        obj.data = src.data.copy()
        obj.name = obj.data.name = TAG+label.split(" | ",1)[1]
        obj["source_label"] = label
        col.objects.link(obj)
        xf = inv @ src.matrix_world
        # Original data retain all IDs, UVs, glass controls and modifiers.
        # Local Z is parallel to Garden Z on both source collections.
        for v in obj.data.vertices:
            p = xf @ v.co
            if p.z <= PIVOT:
                continue
            if label==SHARED:
                # This mesh also has ventilation stacks over B, C and E.
                # The D copper runs alone lie within this west/south patch.
                if not (-213.<p.y<-179. and p.x < -1.9):
                    continue
            v.co.z += (height(p.z)-p.z)/xf[2][2]
        obj.data.update()

    pale,cast,ash = m.pale,m.cream,m.edge
    lead,bronze = m.iron,m.paint("Worn bronze",(.115,.083,.056),.413,.511)
    copper = m.paint("Aged copper",(.123,.24,.192),.538,.294)
    green = m.paint("Copper seam",(.218,.363,.303),.417,.376)
    dark = m.paint("Slate recess",(.045,.052,.056),.724,.059)
    wing,trim,bars = m.cladding,m.trim,m.rail
    def face(d,u):
        return m.face(-d,CY-u,-pi/2)
    def span(f,b,p,q,r,k,n=7):
        f.stem(b.point(*p),b.point(*q),r,r,k,n)

    def sash(b,u,z,w,h,reach):
        # A hinged lower light. Keep the continuous blackout of the original
        # window behind the opening. Fit the two stays to its existing frame.
        angle = atan2(reach,h)
        rot = Matrix.Rotation(-pi/2,3,"Z")@Matrix.Rotation(-angle,3,"X")
        length = hypot(h,reach)
        mid = b.point(u,.189+reach*.5,z+.5*h)
        def part(form,x,y,v,width,depth,high,key):
            form.box(mid+rot@Vector((x,-y,v)),(width,depth,high),key,rot)
        part(m.panes,0,0,0,w-.027,.021,length-.023,m.glass[2])
        for s in (-1,1):
            part(bars,s*w*.5,0,0,.039,.059,length+.021,lead)
            part(bars,0,0,s*length*.5,w+.022,.061,.043,lead)
            part(bars,s*w*.16,.012,0,.012,.026,length,bronze)
            a = u+s*w*.49
            span(bars,b,(a,.168,z+.158),(a,.19+reach*.737,z+h*.264),.013,m.zinc)
            b(trim,a,.19,z+h,.067,.074,.106,bronze)
        for i in range(1,4):
            part(bars,0,.015,length*(i/4-.5),w,.019,.016,m.steel)

    def bay_lights(d,u,bw):
        # The front is already glazed. The UBC photograph reveals a narrow
        # return light at either end of each projecting five-light bay.
        for s in (-1,1):
            b = m.face(-d-.226,CY-u-s*(bw*.5-.214),0. if s>0 else pi)
            for lo,hi in ((91.802,96.058),(97.511,101.914)):
                mid = (lo+hi)*.5
                b(bars,0.,.018,mid,.342,.052,hi-lo+.071,dark)
                for i in (-1,1):
                    z = mid+i*(hi-lo)/4
                    b(m.panes,0.,.048,z,.291,.015,(hi-lo)*.5-.109,m.glass[3])
                    b(bars,0.,.058,z,.018,.022,(hi-lo)*.5-.108,bronze)
                    for j in (-1,0,1):
                        b(bars,0.,.062,z+(hi-lo)*j*.12,.309,.019,.022,lead)
                    b(wing,.181*i,.061,mid,.06,.127,hi-lo+.104,cast)
                for z in (lo,mid,hi):
                    b(trim,0.,.082,z,.403,.161,.095,pale)
                b(trim,0.,.077,lo-.116,.449,.232,.087,ash)

    def hopper(u):
        # Add the relieved outlet, keeper and rolled edges on the existing
        # square hoppers. Match their two distinct heights.
        b = face(42.158,u)
        for h in (103.68,112.09):
            for z,w in ((.078,.401),(.234,.522),(.385,.593)):
                b(trim,0.,.297,h+z,w,.453,.027,green)
            for j in (-1,0,1):
                v = j*.151
                b(bars,v,.52,h+.221,.124,.043,.174,copper)
                for t in range(8):
                    def octagon(i):
                        return (v+.049*cos(tau*i/8),.553,h+.238+.06*sin(tau*i/8))
                    span(bars,b,octagon(t),octagon(t+1),.01,green,6)
                span(bars,b,(v,.531,h+.234),(v,.559,h+.234),.024,dark,10)
            for s in (-1,1):
                span(bars,b,(s*.273,.313,h+.337),(s*.104,.291,h-.121),.014,green)
        for z in (96.83,101.93,106.202,109.703,111.445):
            b(bars,0.,.177,z,.304,.085,.113,copper)
            for s in (-1,1):
                span(bars,b,(s*.119,.219,z),(s*.119,.24,z),.021,green,7)
        b(bars,0,.347,107.954,.022,.018,7.861,green)
        # Stone outlet with a rising underside, turning away from the head.
        def chute(t,dr,h):
            return b.point(-.298*(1 if u>0 else -1)+dr,.306+t*.714,107.871+.187*t+h)
        verts = [chute(t,s*.108,z) for t in (0.,1.) for s,z in
                 ((-1,-.196),(1,-.196),(1,.057),(-1,.057))]
        wing.add(verts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],ash)
        for s in (-1,1):
            bars.stem(chute(0.,s*.087,.062),chute(1.,s*.087,.062),.014,.014,m.base,7)

    for sign,start,stop,d in ((-1,7.083,31.545,41.351),(1,6.84,31.334,41.202)):
        width = (stop-start)/5
        for j in range(5):
            u = sign*(start+(j+.5)*width)
            b = face(d+.02,u)
            # Open centre casements face the Mall. The clips, leaded returns
            # and cap shadows leave the original ashlar arches intact.
            if (sign>0 and j in (0,1,2,4)) or (sign<0 and j in (1,3)):
                sash(b,0.,104.557,.536,1.691,.392 if j!=1 else .489)
            for s in (-1,1):
                b(trim,s*1.104,.272,105.586,.047,.029,2.322,cast)
                b(trim,s*1.013,.202,104.437,.083,.091,.105,bronze)
            b(trim,0.,.294,104.234,2.554,.069,.057,m.base)
            if j%2==0:
                bay_lights(d,u,width)
                b(trim,0.,.577,104.153,width-.253,.121,.051,pale)
                for t in range(5):
                    v = (t-2)*.718
                    for z in (96.136,101.989):
                        b(trim,v,.646,z,.706,.064,.048,ash)
            else:
                for row in range(2):
                    for k in range(13):
                        if (row+k)%2:
                            continue
                        v,z = (k-6)*.327,103.162+row*.305
                        b(wing,v,.058,z,.314,.056,.289,m.base)
                        for a in (-1,1):
                            for c in (-1,1):
                                b(wing,v+.074*a,.089+m.rng.uniform(-.011,.004),z+.068*c,
                                  .139,.043,.126,m.rng.choice((ash,m.cast,m.base)))
        hopper(sign*6.722)
        b = face(42.183,sign*4.912)
        sash(b,0.,105.075,.521,1.164,.319)
        for i in range(6):
            b(trim,(i-2.5)*.395,.324,107.394,.108,.187,.167,ash)

    # Prolong the three-sided oriel up to the attic. Keep the five retained
    # arches visible in the recessed plane beyond the small pitched cap.
    b = face(42.158,0.)
    def band(lo,hi,wide,front,d,k):
        pts = [b.point(s,v,z) for z in (lo,hi)
               for s,v in ((-wide,.32),(wide,.32),(front,d),(-front,d))]
        wing.add(pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),
                      (1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    band(108.981,111.51,1.966,1.262,1.36,m.cast)
    band(109.018,109.156,2.028,1.312,1.437,pale)
    band(111.398,111.592,2.021,1.321,1.469,cast)
    band(111.588,111.652,2.034,1.338,1.497,m.base)
    for j in range(4):
        for k in range(5):
            v = (k-2)*.468
            b(wing,v,1.359,109.413+j*.559,.457,.058,.549,m.rng.choice((cast,m.cast,ash)))
    for k in (-1.,0.,1.):
        b(trim,k*.796,1.436,110.271,.147,.141,.324,ash)
        b(trim,k*.796,1.462,110.411,.19,.178,.082,pale)
        b(trim,k*.796,1.424,110.094,.128,.104,.055,m.base)
    for s in (-1,1):
        for u in (.509,1.111):
            b(bars,u*s,.496,112.16,.493,.129,.634,dark)
            for j in range(6):
                b(bars,u*s,.566,111.925+j*.087,.448,.064,.035,m.steel)
            b(trim,u*s,.535,112.506,.592,.237,.116,pale)
        for j in range(4):
            u = (.137+j*.297)*s
            b(trim,u,.567,114.445-.132*abs(u),.074,.096,.159,ash)
        for lo,w,k in ((114.817,.145,ash),(114.974,.217,cast),(115.13,.095,m.base)):
            a = b.point(0.,.46,lo+.174)
            c = b.point(s*2.013,.46,lo-.131)
            axis = (c-a).to_track_quat('X','Z').to_matrix()
            trim.box((a+c)*.5,((c-a).length+.024,.578,w),k,axis)
        for u in (1.867,2.068):
            b(trim,u*s,.477,114.881,.149,.462,.153,cast)
    for j in range(5):
        u = (j-2)*.625
        for s in (-1,1):
            pts = [(u+s*x,.628,z) for x,z in ((.238,113.803),(.224,113.917),
                   (.181,113.998),(.118,114.013),(.079,114.077),(0,114.109))]
            for a,c in zip(pts,pts[1:]):
                span(bars,b,a,c,.021,pale)
    # New details were set out in the original drafting frame so the retained
    # windows and their hardware have the same mapping across the pivot.
    for form in (wing,trim,bars,m.panes):
        form.v = [(x,y,height(z)) for x,y,z in form.v]
    stats = m.publish(((VIEWS[0],-67.582,-161.431,(-43.42,CY,103.887),34.72),
                       (VIEWS[1],-90.013,-178.393,(-41.77,-180.222,98.601),42.784)))
    stats.update(retained_meshes=len(VISUALS),trimeshes=1,roof_m=TARGET_TOP,
                 pivot_m=PIVOT,return_lights=24,open_sashes=8)
    return stats
