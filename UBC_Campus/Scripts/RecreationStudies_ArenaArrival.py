"""Doug Mitchell Thunderbird Sports Centre. Glulam hardware and entrance paving."""
from math import cos, sin, tau
from mathutils import Vector
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Lamps import Lamps


MODULE='ArenaArrivalMall'
VIEWS=('ArenaPorch','ArenaRise')
SCANS=scan_table('Rink arrival')


def brackets(s,w,light,z):
    weather=s.basic('Dark brown drip',(.104,.068,.044),.741)
    edge=s.basic('Anodized blue',(.019,.048,.102),.392,.46)
    f=Form()
    def cap(t):
        return z+5.501+.066*(t-3.11)
    for i in range(10):
        t=3.11+3.379*i
        h=cap(t)
        g=s.ground(*w.p(2.671,t,0).xy)
        w.box(f,2.671,t,g+.285,.468,.656,.049,s.rail)
        for side in (-1,1):
            for dx in (-.194,.194):
                x=2.671+dx
                u=t+side*.284
                f.stem(w.p(x,u,g+.301),w.p(x,u,g+.342),.026,.026,s.al,6)
            a,b=w.p(2.671,t+side*.148,g+.386),w.p(3.602,t+side*.148,h)
            offset=Vector((0.,side*.162,0.))
            for low,high in ((.097,.242),(.837,.97)):
                s.beam(a.lerp(b,low)+offset,a.lerp(b,high)+offset,.218,.023,s.rail,f)
            for k in (.147,.187,.887,.935):
                p=a.lerp(b,k)
                f.stem(p+offset,p+offset*1.153,.056,.055,s.al,14)
                f.stem(p+offset*1.148,p+offset*1.226,.036,.036,s.dark,6)
            # Thin lamination lines follow the actual post inclination.
            for l in range(4):
                v=Vector((.158,side*(l-1.5)*.057,0.))
                s.beam(a.lerp(b,.049)+v,a.lerp(b,.912)+v,.012,.008,weather,f)
            w.box(f,4.008,t+side*.148,h-.113,.045,.251,.432,s.stain)
        if not i:
            continue
        a=t-3.379
        for d in (4.227,4.269):
            s.beam(w.p(d,a,cap(a)+.236),w.p(d,t,h+.236),.051,.067,s.al,f)
        s.beam(w.p(4.239,a,cap(a)-.074),w.p(4.239,t,h-.074),.086,.072,edge,f)
        u=t-1.69
        q=w.p(2.664,u,cap(u)-.795)
        light.disc(q.x,q.y,q.z,.151)
        for j in range(3):
            w.box(f,4.253,a+.598+1.088*j,cap(a+.598+1.088*j)+.062,.047,.121,.153,s.rail)
    s.put(f,'Inclined glulam shoes and paired bolted joints')


def east(s,w,light,z):
    ink=s.basic('Graphite vinyl',(.021,.023,.025),.751)
    # Blue and white queue line below the original ticket inscription.
    for j in range(5):
        u=7.022+(j+.5)*(12.539-7.022)/5
        w.box(s.trim,.57,u,z+1.072,.214,.513,.039,s.stain)
        w.box(s.trim,.611,u,z+1.099,.19,.351,.024,s.black)
        w.box(s.trim,.428,u,z+2.239,.137,.757,.112,s.dark)
        light.box(w,.497,u,z+2.236,.592)
        for v in (u-.397,u+.397):
            w.box(s.trim,.43,v,z+1.649,.109,.064,1.082,s.pearl)
    # Concentric trim on the existing suspended medallion.
    for i in range(36):
        a,b=tau*i/36,tau*(i+1)/36
        def at(t):
            return w.p(3.285,23.315+.548*cos(t),z+4.211+.548*sin(t))
        s.line(at(a),at(b),.017,s.al)
    for j in range(14):
        u=13.51+(j+.5)*(31.828-13.51)/14
        for h in (2.434,6.524):
            w.box(s.trim,.201,u,z+h,.272,1.288,.081,s.al)
        if j%2==0:
            light.box(w,.287,u,z+6.451,.972)
    for j in range(6):
        u=23.315+(j-2.5)*.99
        w.box(s.trim,.221,u,z+.226,.057,.889,.221,s.rail)
        for k in range(3):
            w.box(s.trim,.178,u+.168*(k-1),z+1.381,.021,.136,.053,s.pearl)
    for i in range(12):
        t=6.559+i*2.212
        g=s.ground(*w.p(6.015,t,0).xy)+.039
        for d in (1.023,5.43):
            h=z+(g-z)*(d-.008)/6.007
            w.box(s.site,d,t,h+.009,.146,2.169,.015,ink)
            for j in range(33):
                w.box(s.site,d,t-1.044+j*.065,h+.019,.141,.034,.009,s.rail)
        for u in (-1.076,1.076):
            p=w.p(.028,t+u,z+.014)
            q=w.p(5.987,t+u,g+.014)
            s.beam(p,q,.029,.016,s.stain,s.site)


def bridge(s,light):
    z=s.ground(353.125,-1093.954)+.093
    cedar=[s.basic('Sheltered fir '+str(i),(.305*t,.159*t,.061*t),.766)
           for i,t in enumerate((.737,.883,1.,1.143))]
    for i in range(41):
        y=-1097.536+.181*i
        s.trim.box((351.216,y,z+3.052),(4.158,.172,.081),s.rng.choice(cedar))
    for y in (-1097.427,-1090.433):
        s.trim.box((349.51,y,z+.132),(.344,.351,.319),s.stain)
        s.trim.box((349.51,y,z+2.957),(.48,.437,.163),s.rail)
        for t in (-1,1):
            s.beam((349.51,y,z+2.224),(349.51+.676*t,y,z+3.021),.105,.126,cedar[3])
    for x in (349.934,352.473):
        for j in range(3):
            light.disc(x,-1096.044+j*2.097,z+2.989,.118)
    for y in (-1096.321,-1091.574):
        for j in range(7):
            x=343.941+j*1.423
            g=s.ground(343.206,-1093.954)+.035
            h=g+(z-g)*(x-343.206)/10.122
            s.site.box((x,y,h-.019),(1.407,.119,.082),s.stain)


def build(scene):
    s=Addition(scene,'Rink arrival','VBL10307',515,'Thunderbird · East forecourt and west bridge',
               MODULE,'ArenaMall facade, UBC hardscape 522 and 481. D24 July 2019 and Vaughan Hoy photographs',
               (423.922,-1092.913,96.634))
    light=Lamps(s)
    w=Run((432.155,-1114.731),(432.155,-1075.27))
    z=s.ground(432.506,-1091.416)+.081
    brackets(s,w,light,z)
    east(s,w,light,z)
    bridge(s,light)
    s.eye('ArenaPorch',441.422,-1107.781,(432.786,-1097.032,z+2.487),22.811)
    s.eye('ArenaRise',341.518,-1098.941,(353.422,-1093.973,98.743),23.17)
    return s.finish()

