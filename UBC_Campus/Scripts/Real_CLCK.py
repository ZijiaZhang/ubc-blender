"""Ladner Clock Tower exterior. Clockwork excluded. Metres in the local garden frame."""
from math import pi,tau,cos,sin
from mathutils import Vector,Matrix
from Garden_Materials import asset,Form
DATUM=86.7231
H=33.4209
def build(col):
    root=Vector((0,0,DATUM))
    def put(name,f,bevel=0):
        f.m=['Tower' if x=='Cast' else x for x in f.m]
        o=asset(col,'CLCK | '+name,f,bevel,root)
        o['source_height_m']=H;o['building_code']='CLCK'
        return o
    base=Form()
    for z,w,h,m in [(-.25,4.46,.49,'Coping'),(.048,4.24,.1,'Cast'),(.135,4.05,.078,'Damp'),(25.82,3.81,.22,'Cast'),(25.969,3.815,.072,'Coping'),(29.204,4.17,.18,'Cast'),(29.352,4.29,.13,'Damp'),(33.26,4.386,.19,'Cast'),(33.366,4.402,.034,'Joint'),(33.4,4.452,.0418,'Pewter')]:
        base.box(root+Vector((0,0,z)),(w,w,h),m)
    base.box(root+Vector((0,0,12.8)),(3.08,3.08,25.8),'Joint')
    base.box(root+Vector((0,0,31.25)),(3.74,3.74,3.79),'Coping')
    put('Foundation and cornices',base,.007)
    for j,side in enumerate(['East Mall','North garden','Main Mall','Fountain']):
        r=Matrix.Rotation(j*pi/2,3,'Z')
        def p(x,y,z):return root+r@Vector((x,y,z))
        shell=Form();metal=Form();tower=Form();clock=Form();indices=Form();hands=Form()
        def box(f,x,y,z,w,b,h,m,tilt=0):
            f.box(p(x,y,z),(w,b,h),m,r@Matrix.Rotation(tilt,3,'X'))
        # The four projecting wall blades leave a continuous shadow slot at each corner.
        w=1.651
        box(shell,1.796,0,12.95,.416,3.294,25.59,'Damp')
        for i in range(21):
            pitch=(25.722-.167)/21;z=.167+pitch*(i+.5)
            box(shell,1.929,0,z,.181,2*w,pitch-.011,'Cast')
            for s in [-1,1]:
                for u in [.48,1.48]:
                    for dz in [-.392,.392]:
                        metal.stem(p(2.017,u*s,z+dz),p(2.021,u*s,z+dz),.018,.018,'Damp',10)
            for u in [-.91,.91]:
                box(metal,2.019,u,z,.002,.004,pitch-.022,'Damp')
        box(metal,1.606,1.606,12.96,.086,.086,25.68,'Pewter')
        for i in range(55):
            z=.37+i*.41
            m=('Blue','SteelBlue','Amber','Blue')[i%4]
            box(metal,1.822,1.822,z,.054,.445,.306,m)
            metal.v[-8:]=[p(1.822,1.822,z)+Matrix.Rotation(pi/4,3,'Z')@(v-p(1.822,1.822,z)) for v in metal.v[-8:]]
            metal.stem(p(1.632,2.032,z+.178),p(2.032,1.632,z+.178),.037,.037,'Aluminium')
        for i in range(4):
            z=23.15+i*.76
            metal.stem(p(1.601,1.959,z),p(1.959,1.601,z),.058,.058,'Damp')
        # Baffle fins, recessed louvres and the supporting corner lintels.
        for i in range(5):
            u=-1.486+i*.743
            box(shell,1.805,u,27.49,.426,.313,3.62,'Cast')
        for u in [-1.05,0,1.05]:
            box(metal,1.33,u,27.53,.039,.039,3.34,'Aluminium')
        for z in [26.03,27.14,29.03]:
            box(metal,1.33,0,z,.052,2.71,.045,'Aluminium')
        # True circular opening with deep reveal and thin bronze frame.
        centre=31.306;extent=1.907
        n=128
        def ring(depth,radius,a,square=False):
            c,s=cos(a),sin(a)
            if square:radius/=max(abs(c),abs(s))
            return p(depth,radius*c,centre+radius*s)
        for k in range(n):
            a,b=tau*k/n,tau*(k+1)/n
            A,B=ring(2.196,1.117,a),ring(2.196,1.117,b)
            C,D=ring(2.196,extent,a,True),ring(2.196,extent,b,True)
            E,F=ring(2.043,1.117,a),ring(2.043,1.117,b)
            tower.add([A,C,D,B,E,F],[(0,1,2,3),(0,3,5,4)],'Cast')
        for s in [-1,1]:
            box(shell,2.031,s*2.0515,centre,.33,.289,extent*2,'Cast')
        for r0,d,h,m in [(1.114,2.014,.045,'Pewter'),(1.079,2.053,.031,'Carbon'),(1.067,2.075,.023,'Dial')]:
            clock.stem(p(d-h,0,centre),p(d,0,centre),r0,r0,m,n)
        for k in range(12):
            a=tau*k/12
            major=k%3==0
            for ofs in ([-.032,.032] if major else [0]):
                length=.223 if major else .166
                box(indices,2.09,-.923*sin(a)+ofs*cos(a),centre+.923*cos(a)+ofs*sin(a),.029,.034 if major else .044,length,'Carbon',a)
                for end in [-1,1]:
                    radius=.923+end*(length*.5-.006)
                    box(indices,2.09,-radius*sin(a)+ofs*cos(a),centre+radius*cos(a)+ofs*sin(a),.029,.054 if major else .068,.014,'Carbon',a)
        for a,length,width,d in [(1.003,.639,.079,2.138),(-.948,.859,.055,2.167)]:
            centreline=length*.5-.043
            box(hands,d,-centreline*sin(a),centre+centreline*cos(a),.027,width,length+.086,'Carbon',a)
        hands.stem(p(2.086,0,centre),p(2.196,0,centre),.087,.082,'Carbon',48)
        hands.stem(p(2.194,0,centre),p(2.203,0,centre),.029,.027,'Bronze',32)
        for name,f,e in [('Lift joints and ribs',shell,.005),('Form ties and louvres',metal,0),('Hood',tower,0),('Opal dial',clock,.002),('Hour markers',indices,.002),('Hands',hands,.002)]:
            put(side+' | '+name,f,e)
    door=Form()
    for x,w,h,t,m in [(2.024,1.097,2.387,.04,'Joint'),(2.049,1.012,2.296,.026,'Pewter')]:
        door.box(root+Vector((x,0,h/2+.113)),(t,w,h),m)
    for i in range(11):door.box(root+Vector((2.071,0,.315+.032*i)),(.022,.765,.021),'Carbon')
    door.stem(root+Vector((2.102,-.409,1.132)),root+Vector((2.102,-.409,1.411)),.016,.016,'Aluminium')
    put('Service leaf',door,.003)
