"""IKB west portico. All detail dimensions are visual estimates on the existing model.
Photographic references: https://vancouver.calendar.ubc.ca/ubc-library
https://finance.ubc.ca/files/2024/12/50983136138_af3efcd1e7_k.jpg
"""
import bpy, random
from math import atan2, hypot, cos, sin, tau
from mathutils import Matrix, Vector
from Campus_Access import group, camera
from Maquette import Form
import Garden_Materials as gm

SCANS = {'IBLC | '+key:('Architecture/'+tex+'_base.jpg',[gain]*3)
         for key,tex,gain in [('Stone','concrete_wall_004',1.94),
                              ('Granite','granite_wall',1.12),
                              ('Ashlar','stone_brick_wall_001',2.1)]}

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    door=scene.objects['IBLC | West doors • S']
    if (door.location-Vector((38.78,-18.082,88.0))).length>.01:
        raise ValueError('Recheck the IKB west portal datum')
    col=group(scene,'46 | IKB · Carved portal and lights','BarberFine')
    col['reference']='https://finance.ubc.ca/files/2024/12/50983136138_af3efcd1e7_k.jpg'
    rng=random.Random(1925)
    datum=Vector((0,-17.08,87.56))
    stone,granite,wall,oak,brass,lead,shadow,cedar=keys=['fine_'+k for k in
        ['Stone','Granite','Ashlar','Oak','Brass','Lead','Shadow','Cedar']]
    for key,size in zip(keys,[1.82,2.13,2.34,1.,1.,1.,1.,1.64]):
        gm.materials[key]=bpy.data.materials[('Garden | ' if key==cedar else 'IBLC | ')+key[5:]]
        gm.meters[key]=size
    def publish(name,edge=0.):
        ob=gm.asset(col,'IBLC | '+name,f,edge)
        ob.parent=frame
        ob.location=datum
        if edge: ob.modifiers[0].segments=2
    def box(x,y,z,d,w,h,k):
        f.box((x+d/2,y,z+h/2),(d,w,h),k)
    def prism(x,pts,d,k):
        loop=list(zip(pts,pts[1:]+pts[:1]))
        if sum(y*v-z*u for (y,z),(u,v) in loop)<0:
            pts=pts[::-1]
        n=len(pts)
        f.add([(u,y,z) for u in (x,x+d) for y,z in pts],
              [tuple(reversed(range(n))),tuple(range(n,2*n))]+
              [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],k)
    def rail(x,a,b,d,w,k):
        y,z=a; u,v=b
        f.box((x+d/2,(y+u)/2,(z+v)/2),(d,hypot(u-y,v-z)+.002,w),
              k,Matrix.Rotation(atan2(v-z,u-y),3,'X'))
    def top(t):
        return 4.22-.71*(.58*abs(t)+.42*t*t)
    def height(z):
        return z if z<4.9 else 4.9+(z-4.9)*(19.722/22.653)

    # Fill and return the spandrels behind the Tudor hood. Maintain the glass aperture.
    f=Form()
    for s in [-1,1]:
        box(38.499,s*2.747,.431,.61,1.213,4.863,wall)
        for i in range(14):
            a=i/14; b=(i+1)/14
            prism(38.471,[(2.19*a*s,top(a)+.164),(2.19*b*s,top(b)+.164),
                          (2.19*b*s,5.31),(2.19*a*s,5.31)],.649,wall)
        for i in range(14):
            z=.447+i*.344
            mid=2.75+rng.uniform(-.2,.2)
            for a,b in [(2.174,mid),(mid,3.303)]:
                box(38.435+rng.uniform(-.022,.017),s*(a+b)/2,z,.12,b-a-.012,.334,
                    rng.choice([granite,granite,stone]))
        box(38.359,s*2.745,.431,.37,1.174,.257,granite)
        box(38.322,s*2.745,.691,.404,1.181,.067,stone)
    publish('West return · coursed reveals',.004)

    f=Form()
    for s in [-1,1]:
        for i in range(9):
            a=(i+.018)/9; b=(i+.982)/9
            prism(38.204+rng.uniform(-.006,.006),
                  [(s*1.83*a,top(a)+.037),(s*1.83*b,top(b)+.037),
                   (s*2.162*b,top(b)+.319),(s*2.162*a,top(a)+.319)],.37,stone)
            box(38.202+rng.uniform(-.004,.004),s*2.018,.44+i*.341,.368,.301,.333,stone)
        for x,r,d,w,k in [(38.14,1.902,.091,.057,granite),(38.152,2.132,.133,.052,stone)]:
            box(x,s*r,.438,d,w,3.116,k)
        for z,w,h in [(.438,.521,.292),(.739,.486,.06),(.804,.415,.061),
                      (3.393,.401,.043),(3.448,.447,.051),(3.506,.473,.069)]:
            box(38.085,s*2.021,z,.426,w,h,stone)
        for i in range(18):
            a,b=i/18,(i+1)/18
            for x,r,h,w,k in [(38.149,1.852,.061,.058,stone),(38.173,1.969,.152,.038,granite),
                              (38.094,2.187,.316,.078,stone),(38.138,2.235,.382,.044,granite)]:
                rail(x,(r*s*a,top(a)+h),(r*s*b,top(b)+h),.13,w,k)
        # Hood stops and deep vertical quirk around the flanking slit lights.
        for z,w,h in [(3.55,.176,.241),(3.785,.274,.079),(3.862,.226,.108)]:
            box(38.086,s*2.206,z,.405,w,h,granite)
        for z in [1.361,2.826]:
            box(38.386,s*3.72,z,.246,.438,.093,stone)
        for i in range(4):
            box(38.456,s*3.72,1.6+i*.34,.117,.239,.02,lead)
    publish('West portico · eighteen voussoirs and hood stops',.0025)

    # 2022 street view. Five small carved bosses follow the outer hood moulding.
    f=Form()
    for i in [-2,-1,1,2]:
        y=i*.787
        z=top(y/1.976)+.195
        slope=-.71*(.58+.84*abs(y)/1.976)/1.976*(1 if i>0 else -1)
        rot=Matrix.Rotation(atan2(slope,1),3,'X')
        def relief(x,u=0.,v=0.):
            return Vector((x,y,z))+rot@Vector((0,u,v))
        for x,d,w,k in [(38.155,.174,.267,stone),(38.067,.027,.225,granite)]:
            f.box(relief(x),(d,w,w),k,rot)
        for j in range(8):
            a=tau*j/8
            def petal(r,q):
                return relief(38.04,r*cos(a)-q*sin(a),r*sin(a)+q*cos(a))
            f.add([petal(.013,0),petal(.071,-.022),petal(.1,0),petal(.071,.022),
                   petal(.064,0)+Vector((-.024,0,0)),
                   petal(.065,0)+Vector((.032,0,0))],
                  [(k,4,(k+1)%4) for k in range(4)]+[(k,(k+1)%4,5) for k in range(4)],stone)
        f.stem(relief(37.993),relief(38.055),.026,.039,stone,12)
    shield=[(-.157,.151),(.157,.151),(.157,-.022),(.109,-.089),(0,-.162),
            (-.109,-.089),(-.157,-.022)]
    for x,r,d,k in [(38.043,1.,.21,stone),(38.022,.825,.031,granite),(38.007,.688,.024,stone)]:
        prism(x,[(r*y,4.395+r*z) for y,z in shield],d,k)
    for u in [-1,1]:
        rail(37.988,(0,4.39),(.096*u,4.452),.031,.022,granite)
        rail(37.989,(0,4.34),(.075*u,4.389),.033,.017,granite)
    publish('Door arch · floral reliefs and central escutcheon')

    # Rebuild the paired glazing pattern immediately in front of the original
    # surfaces, without destructively changing the door leaves or fixed panels.
    glass='fine_Glass'
    gm.materials[glass]=bpy.data.materials['IBLC | Glass3']
    gm.meters[glass]=1.
    f=Form()
    box(38.639,0,2.936,.105,3.576,.164,oak)
    for z in [2.902,3.088]:
        box(38.61,0,z,.16,3.619,.034,cedar)
    for s in [-1,1]:
        for y,w in [(1.051,.109),(1.738,.096)]:
            box(38.663,s*y,.445,.251,w,2.475,oak)
            box(38.639,s*y,.449,.045,.041,2.455,cedar)
        box(38.698,s*1.414,.77,.095,.606,2.03,glass)
        for offs in [-.295,.295]:
            box(38.655,s*1.414+offs,.758,.214,.046,2.06,oak)
        for z in [.782,1.341,2.294,2.79]:
            box(38.661,s*1.414,z-.034,.169,.574,.068,oak)
            box(38.643,s*1.414,z-.017,.04,.562,.034,cedar)
        box(38.713,s*1.414,.477,.158,.636,.267,oak)
        box(38.702,s*1.414,.509,.03,.55,.208,cedar)
        for y in [.053,.949]:
            box(38.687,s*y,.45,.105,.085,2.445,oak)
            box(38.667,s*y,.568,.04,.026,2.32,cedar)
        for z,h in [(.574,.316),(2.764,.128)]:
            box(38.69,s*.502,z,.115,.853,h,oak)
            box(38.666,s*.502,z+.032,.035,.767,h-.064,cedar)
        box(38.663,s*.502,.915,.087,.835,1.855,glass)
        for off in [-.407,0,.407]:
            box(38.626,s*.502+off,.904,.095,.06,1.871,oak)
            box(38.612,s*.502+off,.905,.033,.032,1.861,cedar)
        for z in [.931,1.341,2.294,2.753]:
            box(38.621,s*.502,z-.034,.103,.816,.068,oak)
            box(38.606,s*.502,z-.017,.04,.831,.034,cedar)
        for y in [.3,.6,.9,1.2,1.5]:
            box(38.802,s*y,3.122,.078,.025,top(y/1.82)-3.12,cedar)
        for i in range(14):
            a=i/14; b=(i+1)/14
            rail(38.749,(s*1.81*a,top(a)-.055),(s*1.81*b,top(b)-.055),.219,.055,oak)
    publish('West entry · oak glazing beads and architrave',.0019)

    f=Form()
    box(38.341,0,.435,.465,2.014,.021,granite)
    for s in [-1,1]:
        y=s*.112
        box(38.601,y,1.205,.088,.094,.738,lead)
        for z in [1.256,1.402,1.805]:
            f.stem((38.59,y,z),(38.623,y,z),.036,.039,brass,16)
        for z in [1.402,1.805]:
            f.stem((38.539,y,z),(38.614,y,z),.019,.024,brass,12)
        f.stem((38.538,y,1.382),(38.538,y,1.825),.023,.023,brass,12)
        for z in [1.227,1.919]:
            for dy in [-.035,.035]:
                f.stem((38.597,y+dy,z),(38.604,y+dy,z),.005,.006,brass,8)
        for z in [.702,1.642,2.683]:
            f.stem((38.65,s*.999,z-.074),(38.65,s*.999,z+.074),.016,.016,brass,10)
    publish('West doors · cast handles and escutcheons')

    # Ribbed opal sleeve around the old short octagonal fixture. The canopy
    # lands against the arch intrados. Interlocking iron links alternate by 90°.
    opal='fine_Opal'
    mat=bpy.data.materials.get('Barber | Opal')
    if mat is None:
        mat,bs=gm.basic(opal,(.715,.659,.535),.345,.018,'Barber | Opal')
        bs.inputs['Emission Color'].default_value=(1.,.816,.56,1.)
        bs.inputs['Emission Strength'].default_value=.43
    gm.materials[opal]=mat
    gm.meters[opal]=1.
    f=Form()
    for z0,z1,r0,r1,k in [(3.327,3.368,.033,.154,lead),(3.368,3.385,.191,.191,lead),
            (3.38,3.809,.173,.173,opal),(3.402,3.419,.18,.18,lead),
            (3.744,3.756,.18,.18,lead),(3.789,3.818,.198,.208,lead),
            (3.811,3.834,.229,.229,lead),(3.834,3.939,.225,.053,lead),
            (3.938,3.97,.05,.035,lead),(4.075,4.135,.029,.092,lead),
            (4.132,4.19,.097,.097,lead)]:
        f.stem((38.51,0,z0),(38.51,0,z1),r0,r1,k,32)
    for i in range(10):
        a=tau*i/10
        def rib(r,z):
            return (38.51+r*cos(a),r*sin(a),z)
        f.stem(rib(.175,3.371),rib(.175,3.81),.008,.008,lead,8)
        f.stem(rib(.225,3.838),rib(.051,3.94),.007,.007,lead,8)
        f.stem(rib(.177,3.76),rib(.177,3.787),.013,.013,brass,8)
    for i in range(4):
        loop=[(38.51+.018*(i%2)*cos(a),.018*(1-i%2)*cos(a),
               3.972+i*.037+.029*sin(a)) for a in (k*tau/12 for k in range(12))]
        for a,b in zip(loop,loop[1:]+loop[:1]):
            f.stem(a,b,.005,.005,lead,6)
    for s in [-1,1]:
        y=1.404*s
        z=top(y/1.82)-.152
        f.stem((38.492,y,z),(38.492,y,z+.147),.098,.074,lead,24)
        f.stem((38.492,y,z-.021),(38.492,y,z+.002),.081,.089,opal,24)
        f.stem((38.492,y,z-.041),(38.492,y,z-.02),.043,.081,opal,24)
    publish('West portal · pendant chain and downlights')

    # Vector lettering on the lintel faces west. Bake the temporary curve to a mesh.
    text=bpy.data.curves.new('IKB lintel','FONT')
    text.align_x='CENTER'; text.align_y='CENTER'
    text.body='IRVING K. BARBER LEARNING CENTRE'
    text.space_character=1.17; text.resolution_u=3
    text.extrude=.021
    obj=bpy.data.objects.new('IKB lintel',text)
    col.objects.link(obj)
    try:
        dg=bpy.context.evaluated_depsgraph_get()
        me=bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    finally:
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(text)
    scale=3.23/(max(v.co.x for v in me.vertices)-min(v.co.x for v in me.vertices))
    for v in me.vertices:
        x,y,z=v.co*scale
        v.co=(38.632-z,-x,3.012+y)
    me.update()
    me.materials.append(gm.materials[brass])
    sign=bpy.data.objects.new('IBLC | Inscribed west lintel',me)
    col.objects.link(sign);sign.location=datum;sign.parent=frame

    # Shallow sculpted device with open book, rising sun and waves on the existing shield.
    f=Form()
    def point(y,z):return (y,height(6.45+z))
    for s in [-1,1]:
        prism(38.227,[point(s*y,z) for y,z in [(0,.115),(.07,.158),(.291,.152),
                      (.291,.35),(.076,.356),(0,.321)]],.067,stone)
        for i in range(3):
            rail(38.215,point(s*.045,.204+i*.05),point(s*.238,.214+i*.05),.021,.01,granite)
        for i in range(3):
            y=s*(2.78+.54*i)
            for j in [-1,1]:
                rail(38.445,(y+j*.218,height(6.677)),(y,height(6.918)),.185,.06,stone)
    f.stem((38.219,0,height(6.405)),(38.284,0,height(6.405)),.084,.096,stone,20)
    for i in range(13):
        t=tau*i/13
        rail(38.236,point(.102*cos(t),-.045+.102*sin(t)),
             point(.165*cos(t),-.045+.146*sin(t)),.06,.02,stone)
    for i in range(3):
        a=.267-.071*i
        line=[point(a*(j/8-1),-.239-.065*i+.019*sin(j*tau/8)) for j in range(17)]
        for p,q in zip(line,line[1:]):
            rail(38.235,p,q,.06,.027,stone)
    publish('Porch · carved shield and pierced cusps')

    # Blackened glazing channels on paired six-light bays. Stop short of the ashlar.
    f=Form()
    for s in [-1,1]:
        for z,w,h,n in [(1.34,4.2,2.18,1),(6.22,4.25,3.92,2)]:
            for i in range(6):
                y=s*10.15+w*((i+.5)/6-.5)
                for j in range(n):
                    z0=height(z+h*j/n)+.057
                    z1=height(z+h*(j+1)/n)-.057
                    for u in [-1,1]:
                        box(36.665,y+u*(w/12-.072),z0,.112,.022,z1-z0,lead)
                        box(36.664,y,(z0 if u<0 else z1-.024),.11,w/6-.127,.024,lead)
                    for k in (1,2):
                        zz=height(z+h*(j+k/3)/n)
                        f.stem((36.689,y,zz),(36.724,y,zz),.024,.027,lead,8)
    publish('Six-light bays · glazing channels and pins')
    camera(col,'BarberDoor',(33.3,-16.36,89.7),(38.62,-17.08,90.098),21.7).parent=frame
    camera(col,'BarberFacade',(16.3,-22.1,88.28),(39,-17.08,94.),23).parent=frame
    return dict(meshes=sum(o.type=='MESH' for o in col.objects),voussoirs=18,
                arch_bosses=5,pendants=1,downlights=2,door_lights=12,sidelights=6,
                new_door_pull_pairs=1,glazing_channels=18,cameras=['BarberDoor','BarberFacade'])
