"""Central's east cafe return, exterior props only. Garden metre coordinates
in the original UniversityStudies_Central frame. Production pending testing.
"""
from math import atan2, pi, cos, sin
from UniversityStudies_Detail import Detail, SCANS


def tabletop(f,x,y,z,angle,white,edge):
    # Narrow return around a square laminate top, softened at the corners.
    rim=[]
    for dx,dy,q in ((.338,.331,0),(-.338,.331,1),(-.338,-.331,2),(.338,-.331,3)):
        for i in range(5):
            a=(q+i/4)*pi*.5
            u,v=dx+.041*cos(a),dy+.041*sin(a)
            rim.append((x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle)))
    n=len(rim)
    for a,b,key in ((.749,.756,edge),(.756,.782,white)):
        faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        if key==white:faces.append(tuple(range(n,2*n)))
        else:faces.append(tuple(reversed(range(n))))
        f.add([(u,v,z+h) for h in (a,b) for u,v in rim],faces,key)


def chair(s,f,u,v,theta,tint):
    # The pressed shell is a single swept section, including the
    # turned-down seat edge and the coved transition into the back.
    from mathutils import Vector,Matrix
    R=Matrix.Rotation(theta,3,'Z')
    mid=Vector((u,v,s.grade(u,v)))
    def point(x,y,z):return mid+R@Vector((x,y,z))
    # depth, height, half width, lift, back wrap, section normal in y,z
    profile=((-.215,.448,.178,.014, .009,-.84,.54),
             (-.209,.467,.197,.014, .005,-.41,.91),
             (-.189,.476,.207,.015, .002, .03,1.0),
             (-.071,.466,.21, .017, .001, .08,1.0),
             ( .126,.458,.21, .019,-.006,-.03,1.0),
             ( .161,.463,.207,.017,-.009,-.41,.91),
             ( .181,.479,.206,.011,-.014,-.83,.56),
             ( .189,.506,.205,.008,-.023,-.99,.14),
             ( .201,.621,.211,.002,-.029,-.99,.10),
             ( .229,.806,.217,.000,-.031,-.99,.10),
             ( .236,.866,.214,-.002,-.032,-.99,.10),
             ( .238,.876,.203,-.005,-.032,-.99,.10))
    pts=[]
    faces=[]
    N=9
    top=N*len(profile)
    for skin in (0.,-.016):
        for y,z,w,lift,wrap,ny,nz in profile:
            for j in range(N):
                a=2*j/(N-1)-1
                pts.append(point(w*a,y+a*a*wrap+skin*ny,z+lift*a*a+skin*nz))
    for i in range(len(profile)-1):
        k=i*N
        for j in range(N-1):
            a=k+j
            faces.append((a,a+1,a+N+1,a+N))
            a+=top
            faces.append((a+N,a+N+1,a+1,a))
        faces.append((k,k+N,k+N+top,k+top))
        k+=N-1
        faces.append((k,k+top,k+N+top,k+N))
    for j in range(N-1):
        faces.append((j,j+top,j+top+1,j+1))
        k=top-N+j
        faces.append((k,k+1,k+1+top,k+top))
    f.add(pts,faces,tint)
    for a in (-1.,1.):
        f.stem(point(a*.161,-.159,.438),point(a*.161,.154,.438),.016,.016,tint,10)
        f.stem(point(-.17,a*.136,.423),point(.17,a*.136,.423),.012,.012,tint,10)
        for b in (-1.,1.):
            foot=point(a*.192,b*.187,0.)
            foot.z=s.grade(foot.x,foot.y)-.006
            f.stem(foot,foot+Vector((0,0,.021)),.016,.014,s.black,10)
            f.stem(foot+Vector((0,0,.019)),point(a*.162,b*.145,.441),.013,.019,tint,10)


def bistro(s,x,y,angle,chair_offsets,tint,white,edge):
    from mathutils import Matrix
    f=s.trim
    z=s.grade(x,y)
    tabletop(f,x,y,z,angle,white,edge)
    # A slim circular foot below a flared neck. Leave the undersides
    # perceptible from the lower end of the walk.
    for lo,hi,r,t,key in ((-.028,.012,.267,.268,s.zinc),(.012,.031,.282,.282,white),
                          (.031,.047,.282,.221,white),(.047,.083,.114,.071,white),
                          (.083,.121,.071,.052,white),(.121,.696,.052,.052,white),
                          (.696,.727,.052,.124,white),(.727,.749,.142,.142,edge)):
        f.stem((x,y,z+lo),(x,y,z+hi),r,t,key,24)
    for side,(dx,dy,turn) in zip((-1.,1.),chair_offsets):
        chair(s,s.wall,x+dx,y+side*dy,turn+(pi if side<0 else 0.),tint)
    s.proxy('East seating',(x,y,z+.399),(.757,1.878,.798),Matrix.Rotation(angle,3,'Z'))


def sign(s,white):
    from mathutils import Matrix,Vector
    x,y=74.129,-1.332
    origin=Vector((x,y,s.grade(x,y)+.019))
    yaw=Matrix.Rotation(1.047,3,'Z')
    def p(u,v,z):return origin+yaw@Vector((u,v,z))
    f=s.accents
    blue=s.paint('Poster blue',(.084,.106,.18),.496,.071)
    ink=s.paint('Vinyl red',(.381,.021,.024),.431,.048)
    f.stem(p(-.391,0.,.979),p(.391,0.,.979),.018,.018,s.black,14)
    for side in (-1,1):
        f.stem(p(side*.386,0.,.979),p(side*.403,0.,.979),.013,.013,s.al,12)
        for a in (-1.,1.):
            f.stem(p(side*.369,a*.031,.956),p(side*.369,a*.23,-.009),.015,.015,s.black,10)
        f.stem(p(side*.369,-.161,.329),p(side*.369,.161,.329),.008,.008,s.zinc,8)
        f.stem(p(side*.344,0.,.329),p(side*.387,0.,.329),.014,.014,s.al,10)
    for turn in (0.,pi):
        rot=yaw@Matrix.Rotation(turn,3,'Z')@Matrix.Rotation(-.206,3,'X')
        def q(u,d,z):return p(0.,0.,.981)+rot@Vector((u,-d,z))
        f.box(q(0.,.026,-.451),(.717,.025,.832),s.black,rot)
        f.box(q(0.,.041,-.452),(.684,.009,.796),white,rot)
        f.box(q(0.,.047,-.727),(.684,.005,.245),blue,rot)
        f.box(q(0.,.049,-.592),(.684,.006,.026),s.grey,rot)
        s.lettering(f,'JJBean',q(0.,.054,-.226),rot,.56,ink)
        s.lettering(f,'OPEN',q(0.,.055,-.47),rot,.535,s.black)
    s.proxy('Cafe pavement board',p(0.,0.,.488),(.764,.399,.981),yaw)


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    import Garden_Materials as gm
    s=Detail(scene,'Central patio','631 | University Boulevard · East cafe tables',
             'CentralPatio','VBL10356','UBC CNTL, UBC Studios June 2022, Google August 2024, Visit UBC, RWA and S J Canzian')
    s.rot=Matrix.Rotation(atan2(-.27117753,.96252935),3,'Z')
    s.base=Vector((318.05,-320.528,0))
    teal='Central patio | Existing blue'
    gm.materials[teal]=bpy.data.materials['Central | Cafe seating']
    gm.meters[teal]=1.
    white=s.paint('White powdercoat',(.755,.776,.753),.352,.236)
    edge=s.paint('Table underside',(.36,.409,.428),.312,.492)
    # East of the glazing, inside the occupied arcade. New tables
    # terminate south of entrance point 14. The south line and all
    # existing shop furniture, planting and pavers remain separate.
    for x,y,a,offsets in (
            (74.613,1.093,.021,((.026,.685,-.056),(-.038,.71,.128))),
            (74.578,3.327,-.061,((-.017,.698,.091),(.031,.662,-.079))),
            (74.542,5.611,.026,((.042,.691,-.139),(-.027,.734,.041)))):
        bistro(s,x,y,a,offsets,teal,white,edge)
    sign(s,white)
    s.stats.update(new_tables=3,new_chairs=6,new_boards=1,retained_south_sets=4)
    s.view('CentralPatioEast',77.572,1.418,(74.587,3.271,s.grade(74.587,3.271)+1.049),21.7)
    s.view('CentralPatioSouth',76.467,-3.019,(73.686,-.192,s.grade(73.686,-.192)+1.238),21.15)
    return s.complete()
