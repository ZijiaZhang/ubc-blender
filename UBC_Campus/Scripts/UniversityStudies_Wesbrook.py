"""Wesbrook and its detached 1983 annex, VBL10266.

Two exterior envelopes from the campus plan. The driver supersedes the
WESB blockout and its original CampusSkin. Production, pending testing.
"""
from math import atan2,cos,hypot,pi,sin
from random import Random
import numpy as np


MAIN = ((224.230,-343.778),(170.425,-328.950),(169.602,-330.537),(165.624,-329.306),
        (151.448,-339.635),(151.381,-344.186),(149.926,-344.165),(149.941,-399.825),
        (165.207,-399.799),(165.220,-370.589),(171.918,-370.593),(173.128,-370.418),
        (173.924,-370.008),(174.680,-369.412),(175.191,-368.696),(175.525,-368.032),
        (175.721,-367.430),(175.781,-366.786),(175.761,-363.362),(181.655,-358.714),
        (185.660,-359.777),(186.572,-359.756),(187.299,-359.648),(188.047,-359.342),
        (188.617,-358.932),(189.186,-358.299),(189.701,-357.334),(191.467,-350.569),
        (219.767,-358.138),(221.855,-351.030),(222.508,-351.169),(223.250,-348.535),
        (222.858,-348.419))
ANNEX = ((190.431,-360.296),(187.393,-362.647),(188.107,-363.569),(186.744,-364.625),
         (185.909,-363.547),(179.340,-368.633),(180.094,-369.607),(178.853,-370.568),
         (178.107,-369.605),(174.852,-372.125),(192.969,-395.520),(208.434,-383.543))
DOORS = {208:(167.382,-370.619,1,9),314:(175.769,-364.728,2,17),
         367:(149.941,-398.265,2,6),368:(149.933,-346.618,1,6),
         369:(172.346,-329.474,1,0),370:(222.335,-343.256,1,0),
         384:(158.859,-334.708,4,3),548:(191.091,-352.009,1,26)}
SCANS = {'Wesbrook | '+k:('Architecture/concrete_wall_007_base.jpg',list(t))
         for k,t in (('Limestone',(1.533,1.461,1.292)),('Calcite',(1.675,1.604,1.486)),
                     ('Cream render',(1.499,1.415,1.233)),('Cast',(.908,.882,.838)),
                     ('Granite',(.638,.604,.565)),('Granite ash',(.728,.684,.641)),
                     ('Rain',(.521,.471,.399)),('Plant room',(1.146,1.015,.853)),
                     ('Paving',(1.238,1.219,1.202)),('Ballast',(.877,.891,.899)))}


def build(scene):
    import bpy
    from mathutils import Matrix,Vector
    import Garden_Materials as gm
    from Maquette import Form
    from Campus_Access import Grade,camera,group
    old = scene.objects['BLD_WESB_WesbrookBuilding_Blockout']
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    site = Grade(scene)
    col = group(scene,'158 | University Boulevard · Wesbrook Building and Annex','WesbrookMall')
    col['status'] = 'Production exterior, pending testing'
    col['source_uid'] = old['uid']
    col['sources'] = 'UBCV WESB, VBST10339, VBST10340, NRCan DSM, UBC Archives 1.0020890, Maps 3D'
    stats = dict(uid=old['uid'],parts=2,panes=0,doors=0,annex_top_m=93.800,
                 main_plant_m=106.362,verification='pending testing')
    rng = Random(10266)
    def grade(x,y):return site(*(world@Vector((x,y,0))).xy)
    def put(label,f,solid=False,bevel=0.):
        ob = gm.asset(col,'Wesbrook | '+label,f,bevel,np.mean(f.v,axis=0))
        ob.parent=frame
        if solid: ob['collider']='mesh'
        if bevel: ob.modifiers[0].segments=2
        return ob
    def proxy(label,p,dims,R=None):
        ob = bpy.data.objects.new('Wesbrook | '+label,None)
        col.objects.link(ob)
        ob.parent=frame
        ob.location=p
        ob.empty_display_size=.025
        if R is not None:ob.rotation_euler=R.to_euler()
        ob['collider']='box'
        ob['size_m']=list(dims)
    def use(tag,size=1.):
        key='wesb_'+tag
        gm.materials[key]=bpy.data.materials[tag]
        gm.meters[key]=size
        return key
    def scan(tag):
        mat=bpy.data.materials['Garden | Coping'].copy()
        mat.name=tag
        node = next(n for n in mat.node_tree.nodes if n.type=='MIX_RGB'
                    and n.blend_type=='MULTIPLY' and not n.inputs[2].is_linked)
        node.inputs[2].default_value=(*SCANS[tag][1],1.)
        return use(tag,2.527)
    def paint(title,rgb,rough,metal):
        key='wesb_'+title
        gm.basic(key,rgb,rough,metal,'Wesbrook | '+title)
        return key
    stone,white,cream,cast,granite,ash,rain,tan,paving,ballast = [scan(k) for k in SCANS]
    glass = [use('Street | Reflected daylight '+str(i)) for i in range(5)]
    opal = use('Barber | Opal')
    zinc = use('Garden | Pewter')
    silver = use('Garden | Aluminium')
    dark = use('IBLC | Shadow')
    slate = use('Garden | Slate')
    enamel = paint('Warm enamel',(.694,.681,.628),.367,.296)
    bronze = paint('Oxidized alloy',(.09,.078,.066),.462,.46)
    terracotta = paint('Rust orange',(.421,.144,.066),.509,.161)
    timber = paint('Varnished hardwood',(.196,.092,.046),.361,.021)
    membrane = paint('Roof membrane',(.353,.379,.393),.627,.047)
    black = paint('Gasket',(.029,.036,.034),.637,.11)
    def edge(a,b):
        x,y = a
        u,v = b
        R = Matrix.Rotation(atan2(v-y,u-x),3,'Z')
        base=Vector((x,y,0))
        def q(c,d,z):return base+R@Vector((c,-d,z))
        def B(f,c,d,z,w,depth,h,k):f.box(q(c,d,z),(w,depth,h),k,R)
        return hypot(u-x,v-y),q,B,R
    def mass(title,pts,lo,hi,face,roof=ballast):
        n=len(pts)
        f=Form()
        f.add([(x,y,z) for z in (lo,hi) for x,y in pts],
              [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],face)
        f.add([(x,y,hi) for x,y in pts],[tuple(range(n))],roof)
        f.add([(x,y,lo) for x,y in pts],[tuple(reversed(range(n)))],stone)
        ob=put(title,f,True)
        ob['replaces_uid']=old['uid']
        ob['top_m']=hi
    # Step into the angular granite base to preserve the entrance datum.
    l,q,B,R = edge(MAIN[3],MAIN[4])
    return_points = [tuple(q(c,d,0).xy) for c,d in ((4.01,0),(4.01,-.517),
                                                  (13.269,-.517),(13.269,0))]
    mass('Granite base',MAIN[:4]+tuple(return_points)+MAIN[4:],84.723,92.776,stone)
    mass('Upper laboratory wings',MAIN,92.776,103.101,cream)
    mass('1983 annex',ANNEX,85.225,93.629,cream,membrane)
    walls,frames,glasswork,sills,stains,towers,entry,letters,roof,services = (Form() for _ in range(10))
    def pane(B,c,d,w,lo,hi,n,transom=None,material=enamel):
        pitch=w/n
        B(frames,c,d-.067,(lo+hi)*.5,w+.131,.104,hi-lo+.123,dark)
        for j in range(n):
            u=c+(j+.5-n*.5)*pitch
            B(glasswork,u,d,(lo+hi)*.5,pitch-.031,.064,hi-lo,glass[rng.choice((0,1,1,2,3,3,4))])
            stats['panes']+=1
        for j in range(n+1):
            B(frames,c+(j-n*.5)*pitch,d+.041,(lo+hi)*.5,.052,.104,hi-lo+.073,material)
        for z in (lo,hi):
            B(frames,c,d+.049,z,w+.089,.107,.074,material)
        if transom is not None:
            B(frames,c,d+.071,transom,w+.077,.097,.052,material)
        B(sills,c,d+.094,lo-.053,w+.155,.243,.085,white)
        B(stains,c,d+.165,lo-.103,w+.143,.031,.019,rain)
    def wing(a,b,count,endcaps=True):
        length,q,B,R=edge(MAIN[a],MAIN[b])
        outer=3.624 if endcaps else .156
        span=length-outer*2
        pitch=span/count
        for i in range(count):
            c=outer+(i+.5)*pitch
            k=rng.choice((cream,cream,stone))
            B(walls,c,.063,97.606,pitch-.029,.218,10.691,k)
            B(walls,c,.036,89.871,pitch-.014,.157,2.972,stone)
            pane(B,c,.187,pitch-.721,88.986,90.395,3)
            for j,(lo,hi) in enumerate(((91.967,93.968),(95.683,97.703),(99.408,101.446))):
                pane(B,c,.206,pitch-.749,lo,hi,3,hi-.421)
                # Independent vent highlights preserve the different sill
                # levels seen in the archive photograph of the west wing.
                if (i+j)%4==1:
                    B(frames,c,.32,hi-.195,(pitch-.749)/3-.051,.046,.334,slate)
                    for a in range(4):
                        B(frames,c,.367,hi-.323+a*.076,(pitch-.749)/3-.074,.044,.027,zinc)
            if i%4==1:
                for d in (-.187,.237):
                    h=rng.uniform(.114,.498)
                    B(stains,c+d,.175,91.141-h*.5,.021,.011,h,rain)
        for j in range(count+1):
            c=outer+j*pitch
            B(walls,c,.251,96.694,.354,.527,11.166,white)
            B(walls,c,.511,96.697,.364,.043,11.161,stone)
            B(stains,c,.545,102.107,.336,.019,.113,cast)
        B(walls,length*.5,.262,91.061,span+.136,.537,.302,white)
        B(walls,length*.5,.251,102.336,span+.216,.711,.281,white)
        B(stains,length*.5,.371,102.183,span+.17,.328,.039,cast)
        B(walls,length*.5,.119,102.771,span+.043,.301,.597,stone)
        if endcaps:
            for c in (outer*.5,length-outer*.5):
                B(towers,c,.194,97.898,outer,.447,11.487,white)
                B(towers,c,-.474,103.457,outer,1.371,.429,stone)
                for i in range(6):
                    z=92.784+i*1.695
                    pane(B,c,.432,outer-.674,z,z+1.611,3)
                for k in (-1,1):
                    B(towers,c+k*(outer*.5-.122),.467,97.873,.248,.304,11.497,white)
    wing(6,7,13)
    wing(0,1,13)
    wing(27,28,8,False)
    wing(8,9,8,False)
    # The short ends are more solid than the broad window runs. Service
    # shafts and windows appear in the west and southeast returns.
    for a,b,n in ((7,8,3),(28,29,2),(32,0,1),(9,10,2),(18,19,2),(19,20,1),(26,27,2)):
        length,q,B,R=edge(MAIN[a],MAIN[b])
        for j in range(n):
            c=(j+.5)*length/n
            w=min(2.673,length/n-.817)
            for z in (91.954,95.669,99.391):
                pane(B,c,.131,w,z,z+1.978,3,z+1.563)
            if a in (7,28,32):pane(B,c,.131,w,88.974,90.351,3)
    # The two smaller curved rear faces remain segmented at the GIS
    # control points. Thin bands and panels follow every short chord.
    for start,end in ((10,17),(20,26)):
        for j in range(start,end):
            length,q,B,R=edge(MAIN[j],MAIN[j+1])
            for h in (91.231,94.972,98.671,102.481):
                B(walls,length*.5,.092,h,length+.041,.183,.208,white)
            for lo in (91.914,95.646,99.378):
                pane(B,length*.5,.123,length-.137,lo,lo+2.063,1,lo+1.659)
    # Full-height glazed return above the granite entry. Archive
    # photograph 1.0020890 records broad horizontal projecting eyebrows.
    length,q,B,R=edge(MAIN[3],MAIN[4])
    for j in range(18):
        c=(j+.5)*length/18
        for lo,hi in ((92.937,95.47),(95.795,99.007),(99.331,102.511)):
            pane(B,c,.145,length/18-.081,lo,hi,1,hi-.686,bronze)
    for h in (92.824,95.621,99.171,102.754):
        B(walls,length*.5,.492,h,length+.083,1.213,.241,white)
        B(stains,length*.5,1.106,h-.067,length+.083,.041,.036,cast)
    for lo,hi in ((0.,4.015),(13.267,length)):
        for row in range(10):
            for j in range(3):
                c=lo+(j+.5)*(hi-lo)/3
                B(walls,c,.041,88.613+row*.416,(hi-lo)/3-.011,.137,.404,rng.choice((granite,ash)))
    for u in (4.011,13.273):
        B(walls,u,-.244,90.617,.072,.575,4.241,granite)
    for j in range(9):
        B(entry,4.509+j*1.042,-.204,92.711,.158,.557,.056,opal)
    def word(body,q,R,c,d,z,width):
        curve=bpy.data.curves.new('Wesbrook type','FONT')
        curve.body=body
        curve.align_x=curve.align_y='CENTER'
        curve.resolution_u=3
        curve.extrude=.017
        temp=bpy.data.objects.new('Wesbrook type',curve)
        col.objects.link(temp)
        try:
            m=bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:
            bpy.data.objects.remove(temp,do_unlink=True)
            bpy.data.curves.remove(curve)
        scale=width/(max(v.co.x for v in m.vertices)-min(v.co.x for v in m.vertices))
        rs=[q(c,d,z)+R@Vector((v.co.x,-v.co.z,v.co.y))*scale for v in m.vertices]
        faces=[tuple(t.vertices) for t in m.loop_triangles if t.area>1e-10]
        bpy.data.meshes.remove(m)
        letters.add(rs,faces,enamel)
    for row,(x,y,n,a) in DOORS.items():
        _,_,_,R=edge(MAIN[a],MAIN[(a+1)%len(MAIN)])
        end=Vector((x,y,0))+R@Vector((1,0,0))
        _,q,B,R=edge((x,y),tuple(end.xy))
        z=90.036 if row==384 else (89.954 if row==548 else grade(x,y)+.034)
        if row==367:z=grade(147.392,-398.265)+.446
        w=n*1.006
        B(entry,0,.091,z+1.312,w+.169,.218,2.695,dark)
        for i in range(n):
            u=(i+.5-n*.5)*1.006
            B(entry,u,.231,z+1.263,.966,.071,2.463,glass[2] if n>1 or row==548 else bronze)
            if row==367:
                B(entry,u,.279,z+.337,.961,.098,.661,timber)
                for s in (-1,1):
                    B(entry,u+s*.426,.278,z+1.569,.119,.089,1.859,timber)
                B(entry,u,.278,z+2.362,.906,.089,.111,timber)
            for h,t in ((.098,.153),(.989,.069),(2.442,.137)):
                B(entry,u,.286,z+h,1.006,.098,t,bronze)
            u+=.341 if not i%2 else -.341
            for h in (.764,1.268):entry.stem(q(u,.321,z+h),q(u,.447,z+h),.021,.021,silver)
            entry.stem(q(u,.449,z+.701),q(u,.449,z+1.344),.024,.024,silver)
        for j in range(n+1):
            B(entry,(j-n*.5)*1.006,.292,z+1.263,.083,.093,2.514,enamel)
        if row==384:
            for s in (-1,1):
                pane(B,s*3.191,.141,2.196,z+.049,z+2.523,2,z+1.557,bronze)
            B(entry,0,.224,z+2.622,4.759,.143,.239,black)
            word('WESBROOK BUILDING',q,R,0,.309,z+2.623,2.853)
            B(entry,3.933,.262,z+1.892,.719,.146,.359,slate)
            word('6174',q,R,3.933,.337,z+1.898,.551)
        proxy('Door '+str(row),q(0,.163,z+1.323),(w+.203,.373,2.677),R)
        stats['doors']+=1
    # Treat the detached block as a separate low building, using the
    # 1983 VBST10339 height and its own projected corners.
    for ring,base in ((MAIN,103.101),(ANNEX,93.629)):
        for a,b in zip(ring,ring[1:]+ring[:1]):
            length,q,B,R=edge(a,b)
            B(roof,length*.5,-.113,base+.062,length+.011,.269,.182,white)
            B(roof,length*.5,-.117,base+.158,length+.049,.331,.026,zinc)
            if ring is ANNEX:
                n=max(1,round(length/2.193))
                for j in range(n):
                    B(stains,j*length/n,.015,91.019,.018,.042,4.833,cast)
                B(walls,length*.5,.031,88.638,length,.097,.397,cast)
    alen,q,B,R=edge(ANNEX[9],ANNEX[10])
    B(services,7.687,-4.621,94.876,9.867,5.517,2.514,tan)
    B(services,7.687,-4.621,96.169,10.037,5.741,.163,zinc)
    B(services,12.642,-4.623,94.766,.084,5.448,2.132,terracotta)
    B(services,2.914,-3.087,95.834,1.396,1.289,4.538,tan)
    B(services,2.914,-3.087,98.144,1.431,1.337,.151,white)
    B(services,alen-2.72,-4.153,94.414,3.817,3.867,1.572,tan)
    for j in range(3):
        c=5.114+j*2.431
        B(services,c,-4.571,96.449,1.127,.926,.532,white)
        B(services,c,-4.571,96.744,1.198,.969,.119,silver)
    for i in range(16):
        B(roof,alen*.5,-.976-i*1.139,93.641,alen-.433,.021,.022,cast)
    # Main roof volumes correspond to the higher DSM patches over each wing.
    for a,b,c,d,w,t,top in ((6,7,24.081,-7.454,11.537,6.772,106.362),
                            (6,7,37.898,-6.472,11.326,4.071,105.294),
                            (0,1,19.887,-6.832,13.432,6.645,106.08),
                            (0,1,35.086,-8.219,5.714,3.579,104.882)):
        _,q,B,R=edge(MAIN[a],MAIN[b])
        B(services,c,d,(top+103.014)*.5,w,t,top-103.014,tan)
        B(services,c,d,top+.069,w+.203,t+.214,.151,silver)
        for j in range(3):
            v=c+(j-1)*1.113
            services.stem(q(v,d,top),q(v,d,top+.981),.165,.173,silver,13)
            services.stem(q(v,d,top+.979),q(v,d,top+1.088),.229,.211,zinc,13)
        for i in range(round((top-103.411)/.149)):
            B(services,c,d+t*.5+.043,103.26+i*.146,w*.714,.112,.051,slate)
    for label,f in (('Cream laboratory piers',walls),('Raised stair towers',towers),
                    ('Window metal',frames),('Glazing',glasswork),('Stone sills',sills),
                    ('Water stains and sill drips',stains),('Entry metal',entry),
                    ('Lettering',letters),('Coping and roof seams',roof),('Plant rooms',services)):
        put(label,f)
    _approach(edge,put,proxy,grade,stats,rng,(cast,stone,granite,ash,paving,rain,silver,zinc,slate))
    # Front lip of planted bank 4012 opposite University Boulevard.
    # The lower pedestrian route 1711 stays north of the seat.
    length,q,B,R=edge((188.712,-321.005),(170.941,-316.145))
    weathered=paint('Faded hardwood',(.264,.156,.084),.524,.011)
    bench=Form()
    for i in range(9):
        c=(i+.5)*length/9
        h=grade(*q(c,.391,0).xy)
        w=length/9-.013
        B(bench,c,-.107,h+.148,w,.481,1.105,cast)
        B(bench,c,-.109,h+.733,w+.006,.526,.071,stone)
        for t in (-.623,.623):
            B(bench,c+t,.288,h+.368,.069,.607,.071,slate)
            B(bench,c+t,.103,h+.273,.079,.086,.322,zinc)
        for j in range(6):
            B(bench,c,.184+j*.078,h+.433,w-.017,.068,.054,
              rng.choice((timber,weathered,timber)))
        for j in range(3):
            B(bench,c,.139,h+.513+j*.078,w-.017,.061,.069,weathered)
        proxy('Boulevard bench',q(c,.142,h+.18),(w,.938,.879),R)
    put('Timber bank seat',bench,bevel=.004)
    stats['bank_seat_m']=length
    for title,x,y,aim,lens in (
        ('WesbrookFront',144.684,-317.372,(159.069,-334.529,94.976),21.916),
        ('WesbrookMallView',127.638,-359.123,(150.681,-370.813,95.527),18.364),
        ('WesbrookRamp',215.883,-364.723,(191.086,-352.033,92.875),20.167)):
        camera(col,title,(x,y,grade(x,y)+1.634),aim,lens).parent=frame
    stats['cameras']=[o.name for o in col.objects if o.type=='CAMERA']
    stats['colliders']=sum('collider' in o for o in col.objects)
    return stats


def _approach(edge,put,proxy,grade,stats,rng,mats):
    from mathutils import Matrix,Vector
    from Maquette import Form
    cast,stone,granite,ash,paving,rain,silver,zinc,slate=mats
    flat,run,noses,rails,fixings,walk=(Form() for _ in range(6))
    stats['treads']=0
    def rail(a,b,n,h=.938,guard=False):
        def tube(f,p,q,r,m=silver):f.stem(p,q,r,r,m,8)
        def up(z):return Vector((0,0,z))
        tube(rails,a+up(h),b+up(h),.025)
        for j in range(n+1):
            p=a+(b-a)*(j/n)
            tube(rails,p-up(.064),p+up(h),.027)
            tube(fixings,p-up(.022),p+up(.042),.067,zinc)
        if guard:
            for level in (.146,.914):
                tube(rails,a+up(level),b+up(level),.022,zinc)
            for i in range(10*n):
                p=a+(b-a)*((i+.5)/(10*n))
                tube(fixings,p+up(.145),p+up(h),.013,zinc)
    # Accessible entry 548. The UBC ramp polyline 7392 runs the
    # length of the east wing. Its upper landing returns into the
    # curved inner court, leaving the opposite pavement unobstructed.
    length,q,B,R=edge((191.091,-352.009),(220.58,-359.95))
    top=89.954
    low=grade(220.58,-359.95)+.021
    start=1.951
    ramp_length=hypot(length-start,top-low)
    S=R@Matrix.Rotation(atan2(top-low,length-start),3,'Y')
    def deck(u,v,z):
        return q(start,0,top)+S@Vector((u,-v,z))
    w=2.078
    B(flat,start*.5,0,(top+87.946)*.5,start,w,top-87.946,cast)
    proxy('Level access',q(start*.5,0,top-.195),(start,w,.39),R)
    proxy('East ramp',deck(ramp_length*.5,0,-.159),(ramp_length,w,.318),S)
    run.box(deck(ramp_length*.5,0,-.151),(ramp_length,w,.302),paving,S)
    # Tapered continuous plinth under the higher portion of the deck.
    f=Form()
    corners=[deck(u,v,-.257) for u,v in ((0,.932),(ramp_length,.932),
                                       (ramp_length,-.932),(0,-.932))]
    f.add([(p.x,p.y,87.971) for p in corners]+corners,
          [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cast)
    put('Sloping ramp foundation',f,True)
    for side in (-1,1):
        v=side*.997
        B(flat,start*.5,v,top+.043,start,.089,.127,stone)
        run.box(deck(ramp_length*.5,v,.043),(ramp_length,.089,.127),stone,S)
        rail(q(.151,v,top+.088),q(start,v,top+.088),2,1.021,True)
        rail(deck(0,v,.088),deck(ramp_length,v,.088),20,1.021,True)
        proxy('Concrete curb',deck(ramp_length*.5,v,.481),(ramp_length,.084,.983),S)
        proxy('Landing curb',q(start*.5,v,top+.481),(start,.086,.983),R)
    for i in range(1,17):
        noses.box(deck(ramp_length*i/17,0,.003),(.014,w-.167,.006),rain,S)
    stats['ramp_run_m']=length-start
    # East Mall on the route 1318 centreline. Slab corners sample the
    # terrain, so the joints follow the longitudinal grade change.
    def panels(p1,p2,w,m):
        length,q,B,R=edge(p1,p2)
        n=max(1,round(length/1.307))
        for i in range(n):
            for j in range(m):
                verts=[]
                for a,b in ((0,0),(1,0),(1,1),(0,1)):
                    u=(i+a)*length/n+.005*(1-2*a)
                    v=(j+b)*w/m-w*.5+.005*(1-2*b)
                    p=q(u,-v,0)
                    verts.append((p.x,p.y,grade(p.x,p.y)+.018))
                walk.add(verts+[(x,y,z-.059) for x,y,z in verts],
                         [(0,1,2),(2,3,0),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                         rng.choice((paving,paving,paving,stone)) if i%9 else cast)
    panels((144.52,-335.),(144.51,-404.59),2.931,3)
    panels((145.991,-398.265),(147.392,-398.265),2.724,3)
    low=grade(147.392,-398.265)+.017
    high=low+.429
    for i in range(3):
        x,z=147.392+(i+.5)*.341,low+(i+1)*.143
        run.box((x,-398.265,z-.394),(.341,2.724,.788),cast)
        noses.box((x-.137,-398.265,z+.002),(.039,2.706,.004),granite)
    S=Matrix.Rotation(-atan2(.429,1.023),3,'Y')
    proxy('Southwest three steps',Vector((147.9035,-398.265,(high+low)*.5))+
          S@Vector((0,0,-.155)),(hypot(.429,1.023),2.724,.31),S)
    flat.box((149.203,-398.265,high-.438),(1.576,2.724,.876),paving)
    proxy('Southwest landing',(149.203,-398.265,high-.438),(1.576,2.724,.876))
    stats['treads']+=3
    # A flat transverse terrace carries 6789 and 6790. The DSM and
    # archive frontage place the climbing sections at either end,
    # consistent with the stair flags on 6787 and 6788.
    _,q,B,R=edge(MAIN[3],MAIN[4])
    top=90.036
    terrace=Form()
    ring=((.312,-.423),(.312,3.103),(2.163,5.754),
          (15.243,5.754),(17.094,3.103),(17.094,-.423))
    terrace.add([q(c,d,h) for h in (87.858,top) for c,d in ring],
                [(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],granite)
    terrace.add([q(c,d,top) for c,d in ring],[tuple(range(6))],paving)
    put('Granite entry terrace',terrace,True)
    for side in (.376,17.032):
        B(flat,side,1.571,top+.209,.241,3.152,.421,granite)
        B(flat,side,1.571,top+.456,.294,3.187,.073,ash)
        rail(q(side,.009,top+.434),q(side,3.121,top+.434),3,.663)
        proxy('Terrace return',q(side,1.571,top+.546),(.24,3.152,1.091),R)
    for i in range(11):
        u=2.163+(i+.5)*13.08/11
        B(flat,u,5.731,top+.191,13.08/11-.008,.219,.403,rng.choice((ash,granite)))
        B(flat,u,5.733,top+.423,13.08/11-.005,.266,.063,stone)
        B(noses,u,5.849,top+.358,13.08/11-.009,.015,.019,rain)
        for j in range(4):
            B(flat,u,5.776,top-.239-j*.456,13.08/11-.013,.101,.444,
              rng.choice((ash,granite,granite)))
        if i:
            B(noses,u-6.54/11,2.812,top+.002,.012,5.559,.004,cast)
    rail(q(2.192,5.728,top+.443),q(15.218,5.728,top+.443),11,.651)
    proxy('Terrace parapet',q(8.703,5.731,top+.546),(13.08,.221,1.091),R)
    for i,d in enumerate((1.462,2.924,4.386)):
        B(noses,8.703,d,top+.002,16.496 if i<2 else 14.898,.013,.004,cast)
    for side,a,b,p in ((0,1,2,(163.3,-321.41)),(1,3,4,(144.52,-335.))):
        # Work from the bevel's outward normal and keep both
        # upper corners flush with the landing.
        x=q(*ring[a],top)
        y=q(*ring[b],top)
        mid=(x+y)*.5
        across=y-x
        w=across.length
        away=Vector((across.y,-across.x,0)).normalized()
        start=mid+away*3.244
        bottom=grade(start.x,start.y)+.022
        span,Q,A,M=edge(tuple(start.xy),tuple(mid.xy))
        panels(p,tuple(start.xy),w,3)
        incline=M@Matrix.Rotation(-atan2(top-bottom,span),3,'Y')
        proxy('Approach flight',Q(span*.5,0,(top+bottom)*.5)+incline@Vector((0,0,-.161)),
              (hypot(span,top-bottom),w,.322),incline)
        count=10
        for i in range(count):
            u=(i+.5)*span/count
            z=bottom+(i+1)*(top-bottom)/count
            A(run,u,0,(z+87.947)*.5,span/count,w,z-87.947,paving)
            A(noses,u-.124,0,z+.002,.037,w-.061,.004,ash)
            A(noses,u-.164,0,z-.033,.012,w-.016,.044,zinc)
        for sign in (-1,1):
            v=sign*(w*.5-.129)
            rail(Q(0,v,bottom),Q(span,v,top),3,.961)
            proxy('Stair rail',Q(span*.5,v,(top+bottom)*.5+.481),
                  (hypot(span,top-bottom),.061,.936),incline)
            for u,k,z in ((0,-.274,bottom),(span,.274,top)):
                j=Q(u+k,v,z+.96)
                rails.stem(Q(u,v,z+.96),j,.025,.025,silver)
                rails.stem(j,Q(u+k,v,z+.711),.025,.025,silver)
        stats['treads']+=count
    put('Retaining wall and terrace coping',flat)
    put('University Boulevard and East Mall flights',run)
    put('Granite joints and tread strips',noses)
    put('Galvanized railings',rails)
    put('Stanchion bases and infill',fixings)
    put('East Mall concrete panels',walk)
    stats['paving_panels']=len(walk.v)//8
