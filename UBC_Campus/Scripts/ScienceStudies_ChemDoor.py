"""Chemistry D, 2036 Main Mall. Original west portal below the oriel."""
from math import asin, cos, sin, pi, tau
from mathutils import Vector
import bmesh
from Maquette import Form
from Mall_Chem import CY, SCANS
from ScienceStudies_Biomedical import Exterior

UID='VBL10328'
MODULE='ChemDoorDetail'
VIEWS=('ChemThreshold','ChemPortico')
VISUALS=('CHEM | Oriel and voussoirs',)
D=42.549
# The cap of the fifth tread is the retained threshold, independent of
# local terrain resampling. Its top is the recorded ChemMall landing.
LAND=90.99859582519531


def build(scene):
    e=Exterior(scene,'CHEM',UID,'621 | Main Mall · Chemistry D portal',MODULE)
    e.code='CHDR'
    e.col['sources']='UBC 523, Land and Food Systems IMG_7924, Main Mall 2016, 2019 and 2022'
    e.col['main_entrance_xy']=[-41.82547686,-161.47881459]
    # Only this study transforms the retained window heads and oriel.
    # ChemGable excludes their source mesh and applies the same vertical
    # adjustment to the remaining upper wall. The low portal stays fixed.
    old=scene.objects[VISUALS[0]]
    obj=old.copy()
    obj.data=old.data.copy()
    obj.name=e.label('Oriel and retained window heads')
    obj.data.name=obj.name
    e.col.objects.link(obj)
    local=e.world.inverted()@old.matrix_world
    inverse=local.inverted()
    pivot=95.46
    upper_scale=(107.65-pivot)/(113.7678-pivot)
    bm=bmesh.new()
    try:
        bm.from_mesh(obj.data)
        remove=[]
        for vert in bm.verts:
            p=local@vert.co
            if abs(p.y-CY)<2.55 and p.z<LAND+4.18 and p.x<-42.52:
                remove.append(vert)
            elif p.z>pivot:
                p.z=pivot+(p.z-pivot)*upper_scale
                vert.co=inverse@p
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()
    obj['upper_pivot_m']=pivot
    obj['upper_vertical_scale']=upper_scale
    ash=e.use('IBLC | Ashlar',2.34)
    stone=e.use('Garden | Coping',2.16)
    cast=e.use('Garden | Cast',1.86)
    wood=e.use('IBLC | Oak',1.35)
    dark=e.use('IBLC | Shadow')
    bronze=e.use('CHEM | Oxidized bronze')
    lime=e.use('CHEM | Lime joint')
    brass=e.use('IBLC | Brass')
    smoked=e.paint('Oiled oak',(.088,.038,.015),.479,.061)
    iron=e.paint('Blackened iron',(.024,.022,.021),.423,.531)
    glass=[e.paint('Dark reflected light '+str(j),rgb,.156,.426)
           for j,rgb in enumerate(((.021,.029,.032),(.029,.035,.043),(.018,.023,.021)))]
    pale=e.paint('Ivory enamel',(.678,.638,.559),.426,.189)
    wear=e.paint('Pitted limestone',(.239,.225,.195),.841,.071)
    rng=e.rng

    # Viewed from Main Mall, positive u runs south and positive d west.
    # Dimensions in metres from the original portal's inner plane.
    def p(d,u,h):return Vector((-D-d,CY-u,LAND+h))
    def box(f,d,u,h,t,w,b,k):
        f.box(p(d,u,h),(t,w,b),k)
    def slab(f,outline,d0,d1,k):
        n=len(outline)
        f.add([p(d,u,h) for d in (d0,d1) for u,h in outline],
              [tuple(reversed(range(n))),tuple(range(n,n*2))]+
              [(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],k)

    # Five large ashlar blocks define the inner arch. Build a single
    # continuous radial moulding above, with two rolls and a cove, split
    # into slightly staggered joints like the UBC archival photograph.
    half,bulge=1.686,.607
    radius=(half*half+bulge*bulge)/(2*bulge)
    angle=asin(half/radius)
    center=2.65+bulge-radius
    def point(a,o,d):
        return p(d,(radius+o)*sin(a),center+(radius+o)*cos(a))
    arch=Form()
    def run(profile,blocks,slices,finish):
        # Closed profile in radial offset/depth. The side faces carry
        # real shadow through the intrados at a low pedestrian viewpoint.
        n=len(profile)
        for j in range(blocks):
            a=-angle+2*angle*j/blocks+.001
            b=-angle+2*angle*(j+1)/blocks-.001
            vr=[point(a+(b-a)*k/slices,o,d) for k in range(slices+1) for o,d in profile]
            loops=[]
            for k in range(slices):
                for i in range(n):
                    l=k*n+i
                    r=k*n+(i+1)%n
                    loops.append((l,l+n,r+n,r))
            last=n*slices
            loops.extend([tuple(range(n)),tuple(reversed(range(last,last+n)))])
            arch.add(vr,[tuple(reversed(f)) for f in loops],finish[j%len(finish)])
    run(((0,.062),(.297,.062),(.297,.743),(.286,.759),
         (.029,.759),(0,.731)),5,10,(ash,ash,stone,ash,ash))
    run(((.289,.069),(.631,.069),(.631,.955),(.596,.955),
         (.562,.907),(.548,.866),(.515,.833),(.481,.828),
         (.445,.847),(.421,.887),(.394,.896),(.378,.89),
         (.365,.864),(.357,.832),(.344,.807),(.317,.794),
         (.303,.808),(.289,.796)),7,9,(stone,ash,stone,stone))
    # The rolled arch ends turn horizontally above the outer blocks.
    for side in (-1,1):
        for h,d,w,height in ((2.838,.775,.394,.063),(2.899,.822,.451,.071),
                            (2.988,.862,.426,.113),(3.086,.908,.449,.071),
                            (3.156,.962,.511,.066)):
            box(arch,d*.5,side*(2.34-w*.5),h,d,w,height,stone)
        # Springing blocks return into the existing coursed jamb.
        edgepts=[(1.682,2.65),(1.912,2.64),(2.242,2.719),(2.242,2.854),
                 (1.867,2.887)]
        if side<0:edgepts=[(-u,h) for u,h in reversed(edgepts)]
        slab(arch,edgepts,.297,.755,ash)
    e.asset('Segmental arch · five carved blocks and rolled hood',arch)

    # Each relief has four curled lobes pointing to the corners, a
    # dished inner return and radiating ridges around a central bud.
    blooms=Form()
    def flower(d,u,h,size,rot):
        n=32
        def loc(a,t,relief):
            return p(d+relief,u+size*t*cos(a+rot),h+size*t*sin(a+rot))
        pts=[]
        for t,z in ((1.,-.007),(.966,.024),(.709,.047),(.49,.029),(.245,.054)):
            for j in range(n):
                a=tau*j/n
                r=(.805-.163*cos(4*a)+.059*cos(12*a)+.028*sin(8*a))
                pts.append(loc(a,r*t,z))
        faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
               for j in range(4) for i in range(n)]
        blooms.add(pts,faces,stone)
        blooms.stem(p(d+.037,u,h),p(d+.067,u,h),.034,.017,ash,12)
        for j in range(4):
            a=pi*.25+pi*.5*j
            blooms.stem(loc(a,.19,.05),loc(a,.693,.041),.012,.004,ash,7)
    for j in range(5):
        a=angle*(j-2)*.4
        flower(.757,(radius+.148)*sin(a),center+(radius+.148)*cos(a),.143,-a)
    for s in (-1,1):
        for h in (.795,1.675,2.532):
            box(blooms,.739,1.842*s,h,.026,.267,.263,ash)
            flower(.751,1.842*s,h,.126,0.)
        for h0,h1 in ((.039,.665),(.927,1.544),(1.806,2.399)):
            box(blooms,.741,1.96*s,(h0+h1)/2,.024,.034,h1-h0,stone)
    e.asset('Five voussoir and six jamb rosettes',blooms)

    # Open book and sun motif are visible at the shield over the
    # keystone. Keep the crest abstract where letter forms disappear.
    crest=Form()
    for s in (-1,1):
        box(crest,.538,.753*s,4.202,.204,.972,.229,ash)
        box(crest,.576,.753*s,4.338,.229,1.031,.062,stone)
        for j in range(3):
            box(crest,.655,(1.155-.066*j)*s,4.207,.041,.034,.196,stone)
    for scale,d0,d1,key in ((1.,.522,.974,ash),(.922,.974,.995,stone)):
        outline=[(u*scale,4.181+(h-4.181)*scale) for u,h in (
            (0,3.868),(.09,3.909),(.181,3.965),(.232,4.033),(.251,4.116),
            (.251,4.476),(-.251,4.476),(-.251,4.116),(-.232,4.033),
            (-.181,3.965),(-.09,3.909))]
        slab(crest,outline,d0,d1,key)
    for s in (-1,1):
        pages=[(.006,4.248),(.043,4.273),(.159,4.265),(.159,4.394),(.059,4.411),(.006,4.39)]
        if s<0:pages=[(-u,h) for u,h in reversed(pages)]
        slab(crest,pages,.993,1.026,ash)
        for j in range(3):
            box(crest,1.029,(.095+.01*j)*s,4.302+.031*j,.009,.097-.014*j,.006,stone)
    for j in range(-6,7):
        a=.184*j
        def ray(t,w):
            return (t*sin(a)+w*cos(a),3.968+t*cos(a)-w*sin(a))
        slab(crest,[ray(.079,-.008),ray(.079,.008),ray(.191 if j%2 else .231,0)],.992,1.019,ash)
    crest.stem(p(.996,0,3.996),p(1.022,0,3.996),.072,.049,ash,19)
    e.asset('Stone shield, folded ribbon and rising sun',crest)

    # Frame existing light wells instead of covering the original rails
    # and timber stiles. The tall central row uses darker reflected glass.
    windows,frame=Form(),Form()
    for s in (-1,1):
        for col in range(-1,2):
            u=.88*s+col*.409
            for row,(a,b) in enumerate(((.63,.921),(1.023,1.91),(2.012,2.304))):
                h=(a+b)/2
                box(windows,.204,u,h,.014,.318,b-a,glass[(row+col+s)%3])
                for t in (-1,1):
                    box(frame,.219,u+.153*t,h,.028,.021,b-a,smoked)
                    box(frame,.217,u+.14*t,h,.014,.007,b-a,wood)
                    box(frame,.219,u,h+t*(b-a-.019)/2,.027,.31,.023,smoked)
                box(frame,.227,u,a+.009,.029,.289,.011,wood)
        box(frame,.246,s*.325,1.157,.035,.108,.586,iron)
        for z in (.938,1.366):
            frame.stem(p(.261,.303*s,z),p(.278,.303*s,z),.043,.04,brass,14)
        for h in (.034,.37):
            for j in range(7):
                u=.88*s+(j-3)*.199
                frame.stem(p(.232,u,h),p(.239,u,h),.009,.008,brass,8)
        box(frame,.244,1.545*s,1.309,.022,.011,2.531,smoked)
        # Trim the exposed halves of the trumeau and cap the base.
        box(frame,.509,.154*s,1.247,.024,.032,1.889,stone)
    for z,d,w,h,k in ((.219,.556,.365,.053,stone),(.278,.524,.342,.066,ash),
                       (2.259,.524,.338,.041,ash),(2.308,.546,.369,.056,stone),
                       (2.368,.57,.385,.074,stone)):
        box(frame,d-.04,0,z,.102,w,h,k)
    # The two existing address plates carry the original text.
    for z in (2.777,2.999):
        for s in (-1,1):
            box(frame,.423,.313*s,z,.011,.009,.196,iron)
            frame.stem(p(.426,.296*s,z),p(.432,.296*s,z),.006,.005,bronze,7)
    e.asset('Eighteen individually recessed dark lights',windows)
    e.asset('Timber glazing beads, escutcheons and trumeau',frame,.0018)

    # The UBC photograph shows two small pale plaques on the right. A
    # geometric accessibility mark and arrow leave illegible words blank.
    signage=Form()
    for z,w,h in ((.965,.219,.148),(.795,.346,.11)):
        box(signage,.093,2.539,z,.061,w+.013,h+.012,bronze)
        box(signage,.129,2.539,z,.017,w,h,pale)
    def mark(u,h,v,z):
        signage.stem(p(.14,u,h),p(.14,v,z),.005,.005,iron,7)
    for i in range(15):
        a=1.62+i*.324
        mark(2.495+.031*cos(a),.949+.031*sin(a),
             2.495+.031*cos(a+.324),.949+.031*sin(a+.324))
    signage.stem(p(.136,2.49,1.009),p(.144,2.49,1.009),.011,.011,iron,10)
    for a,b in [((2.49,.994),(2.495,.956)),((2.495,.956),(2.527,.956)),
                ((2.527,.956),(2.538,.93)),((2.56,.966),(2.618,.966)),
                ((2.618,.966),(2.597,.985)),((2.618,.966),(2.597,.947))]:
        mark(*a,*b)
    e.asset('Small right-hand wayfinding plates',signage)

    # Scrolls on each side of the paired historic standards. Retain
    # the six original opal facets, bronze finials and walking geometry.
    curls=Form()
    for side in (-1,1):
        u=side*3.157
        depth=46.74-D
        for end in (-1,1):
            for z,scale in ((1.413,.138),(2.631,.088)):
                def curl(t):
                    radius=scale*(.656-.071*t)
                    return p(depth,u+end*(scale*.97+radius*cos(t)),z+radius*sin(t))
                for j in range(23):
                    t=pi+j*.236
                    curls.stem(curl(t),curl(t+.236),.011,.011,iron,7)
                curls.stem(p(depth,u+.039*end,z),curl(pi),.013,.013,iron,8)
        for z,r in ((1.35,.139),(1.515,.093),(2.596,.101),(2.677,.081)):
            curls.stem(p(depth,u,z-.008),p(depth,u,z+.008),r,r,iron,12)
        for i in range(15):
            x=rng.uniform(3.882,4.482)
            t=rng.uniform(.005,.016)
            curls.stem(p(x,u+.34*side,.847+t),p(x,u+.34*side,.825-t),t,t*.482,wear,6)
    e.asset('Paired iron scrolls and lantern collars',curls)
    # The near camera stands on the stair landing rather than on the
    # bare-earth grid approximately 0.78 m beneath the top tread.
    from Campus_Access import camera
    camera(e.col,'ChemThreshold',(-44.982,CY+.114,LAND+1.642),
           (-42.832,CY,LAND+1.853),20.62).parent=e.frame
    camera(e.col,'ChemPortico',(-51.194,CY-2.596,e.ground(-51.194,CY-2.596)+1.642),
           (-43.044,CY,LAND+2.164),29.55).parent=e.frame
    return dict(uid=UID,views=list(VIEWS),meshes=sum(o.type=='MESH' for o in e.col.objects),
                rosettes=11,glass_lights=18,entrance_index=523,landing_m=LAND)
