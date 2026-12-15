"""Orchard Child Care, DP24010 amendment 1. Construction design only."""
from math import sin, cos, pi
import bpy
import numpy as np
from mathutils import Vector
from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_CIRS import span
from WestStudies_Audain import palette, SCANS


VIEWS = ('ChildcareWest','ChildcareEast')
STATUS = 'Planned construction | DP24010 amendment | UnderConstruction | Unoccupied'
CORNERS = [(-261.633,-721.443),(-270.657,-723.776),
           (-262.466,-757.243),(-253.571,-755.068)]


def build(scene):
    assert next(o for o in scene.objects if o.name.startswith('BLD_ORCC_'))['uid']=='VBL10458'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Planned construction · Orchard Child Care','ChildcareWestMall')
    col['source'] = 'UBC VBL10458. DP24010 architectural amendment, September 2024'
    col['construction_status'] = STATUS
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('orcchild')
    hull,roof,seam,boards,glass,framebars,doors,court = [Form() for _ in range(8)]
    base = 86.423
    ne,nw,sw,se = [Vector(p) for p in CORNERS]

    def grade(p):
        return tin(*(world@Vector((*p,0))).xy)

    # Roof ridge runs southwest to northeast. Two triangular planes fold
    # toward the street and the green. Keep the covered terrace open.
    def q(x,y):
        return sw.lerp(se,x).lerp(nw.lerp(ne,x),y)
    def p(x,y,off=0):
        return Vector((*q(x,y),base+5.000-2.375*abs(x-y)+off))
    def plane(f,verts,m):
        f.add(verts,[(0,1,2),(0,2,3),(2,1,0),(3,2,0)],m)
    for tri in [[(0,0),(1,0),(1,1)],[(0,0),(1,1),(0,1)]]:
        roof.add([p(*a) for a in tri],[(0,1,2)],al)
        roof.add([p(*a,-.184) for a in tri],[(2,1,0)],wood)
    for j in range(58):
        v = j/58
        for a,b in [((0,v),(v,v)),((v,v),(1,v))]:
            if a!=b:
                seam.stem(p(*a),p(*b),.021,.021,mullion,5)
    for a,b in [((0,0),(1,1)),((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))]:
        seam.stem(p(*a),p(*b),.075,.075,al,7)
        plane(roof,[p(*a),p(*b),p(*b,-.193),p(*a,-.193)],grey)
    for x,y,r,s in ((.581,.82,.082,.028),(.693,.688,.038,.048),(.266,.408,.044,.046),
                    (.708,.264,.088,.028)):
        v = [(x,y),(x+r,y),(x+r,y+s),(x,y+s)]
        plane(glass,[p(*a,.094) for a in v],blue[4])
        for a,b in zip(v,v[1:]+v[:1]):
            framebars.stem(p(*a,.082),p(*b,.082),.073,.073,grey,6)
    outline = [(0,.082),(1,.14),(1,1),(0,.978)]
    low = [Vector((*q(*v),84.472)) for v in outline]
    high = [p(*v,-.132) for v in outline]
    hull.add(low+high,[(3,2,1,0),(4,5,6),(4,6,7),(0,1,5,4),
                       (1,2,6,5),(2,3,7,6),(3,0,4,7)],cast)
    south,east,north,west = [span(q(*a),q(*b)) for a,b in zip(outline,outline[1:]+outline[:1])]
    for j,w in enumerate((south,east,north,west)):
        h,H = high[j].z,high[(j+1)%4].z
        length = w.span
        def top(u):
            return h+(H-h)*u/length
        if j!=0:
            # Diagonal standing seam cladding trimmed to the sloping eave.
            n = round((length+5.2)/.397)
            for k in range(n):
                u = k*.397
                v = (u-h+base)/(1+(H-h)/length)
                a,b = max(0.,v),min(u,length)
                if b-a>.019:
                    seam.stem(w.p(.019,a,base+u-a),w.p(.019,b,base+u-b),.019,.019,al,5)
        w.box(boards,.026,length/2,base+.012,.126,length,.164,grey)
        if j in (1,3):
            for fraction in (.096,.329,.667,.899):
                u = fraction*length
                w.box(boards,.082,u,base+2.062,.156,.146,.126,mullion)
                w.box(boards,.163,u,base+2.055,.041,.109,.098,letter)
    def aperture(w,t,sill,width,height,door=False):
        u = w.span*t
        z = base+sill
        w.box(framebars,.076,u,z+height/2,.116,width+.143,height+.122,mullion)
        w.sheet(glass,.147,u-width/2,u+width/2,z,z+height,blue[5])
        w.box(boards,.124,u,z-.034,.266,width+.202,.076,al)
        if door:
            w.box(doors,.217,u+width*.441,z+.984,.144,.054,.306,al)
            w.box(doors,.279,u,z-.036,.626,width+.198,.079,pave)
    aperture(north,.137,.039,1.044,2.218,True)
    aperture(west,.318,.039,.946,2.163,True)
    for t,z,W,H in ((.204,.881,1.283,.603),(.434,.256,.594,1.963),(.542,.186,.536,.761),
                    (.66,1.086,1.279,1.253),(.941,2.051,1.312,1.252)):
        aperture(west,t,z,W,H)
    for t,z,W,H in ((.239,.316,.699,1.269),(.643,.826,.632,1.299),(.876,.217,1.216,.52),
                    (.951,1.116,1.263,1.236)):
        aperture(east,t,z,W,H)
    # Deep south opening and two doors beneath the sloping transom.
    for j in range(5):
        a,b = 1.363+j*1.223,1.363+(j+1)*1.223
        def h(u):
            return high[0].z+(high[1].z-high[0].z)*u/south.span-.201
        plane(glass,[south.p(.086,a,base+.077),south.p(.086,b,base+.077),
                     south.p(.086,b,h(b)),south.p(.086,a,h(a))],blue[1+j%3])
        south.box(framebars,.129,a,(base+h(a))*.5,.107,.069,h(a)-base,mullion)
        south.box(framebars,.13,(a+b)/2,base+2.184,.111,b-a,.078,mullion)
        if j in (0,4):
            south.box(doors,.215,a+.166,base+1.024,.143,.041,.514,letter)
    for x in (.014,.986):
        a = q(x,0)
        court.stem((*a,grade(a)-.168),p(x,0,-.159),.105,.106,al,8)
    for j in range(12):
        x = .069+.077*j
        seam.stem(p(x,0,-.209),p(x,.082+x*.058,-.209),.055,.055,wood,6)
    for f,title in [(hull,'Single storey'),(roof,'Folded roof'),(seam,'Standing seams'),
                    (boards,'Skirting'),(glass,'Window types'),(framebars,'Frames'),
                    (doors,'Door fittings'),(court,'Porch posts')]:
        o = gm.asset(col,'Orchard care | Planned construction · '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        o['construction_status'] = STATUS
        if f in (hull,court):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-276.324,-733.541,(-267.843,-735.126,88.427),22.372),
        (VIEWS[1],-248.615,-756.253,(-257.863,-753.338,88.412),21.256)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10458',testing='pending',construction_status=STATUS,
                cameras=list(VIEWS),meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects))
