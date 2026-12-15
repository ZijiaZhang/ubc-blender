"""Finish both open ends of Unit 1 and the pedestrian concourse between the units."""
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, scan_table
from RecreationStudies_Lamps import Lamps


MODULE='OsborneArrivalMall'
VIEWS=('OsborneCourt','OsborneArch')
SCANS=scan_table('Osborne arrival')


def concourse(s):
    # Continue the scored slabs through the breezeway. Follow the terrain
    # at every corner, leaving the existing walking contacts uninterrupted.
    grain=(s.stone,s.tread,s.tread,s.tread,s.tread)
    panels=0
    for x0,x1,y0,y1,n,m in ((239.021,241.98,-1067.351,-1043.668,2,13),
                              (232.752,245.774,-1043.668,-1035.824,7,4),
                              (228.813,232.752,-1043.51,-1036.333,2,4),
                              (245.774,249.023,-1040.419,-1035.824,2,3),
                              (238.996,243.494,-1035.824,-1029.675,3,4),
                              (239.008,241.971,-1029.675,-1015.999,2,8)):
        for i in range(n):
            for j in range(m):
                pts=[]
                for a,b in ((.004,.004),(.996,.004),(.996,.996),(.004,.996)):
                    x=x0+(x1-x0)*(i+a)/n
                    y=y0+(y1-y0)*(j+b)/m
                    pts.append((x,y,s.ground(x,y)+.029))
                s.site.add(pts,[(0,1,2),(2,3,0)],s.rng.choice(grain))
                panels+=1
    for x,y in ((234.57,-1043.681),(243.354,-1043.681),(234.57,-1035.857),(243.354,-1035.857)):
        g=s.ground(x,y)
        s.trim.box((x,y,g+.092),(.466,.457,.293),s.stain)
        s.trim.box((x,y,g+.238),(.459,.446,.035),s.stone)
        s.trim.box((x,y,98.499),(.447,.446,.094),s.stain)
        for h in (96.711,97.698,98.268):
            s.trim.box((x,y,h),(.423,.421,.017),s.stain)
        for q in (-.13,.13):
            for h in (97.624,98.193):
                s.trim.stem((x+q,y-.214,h),(x+q,y+.214,h),.014,.014,s.stain,8)
    s.stats.update(paving_panels=panels)


def passage(s,lamp):
    # Fourteen diagonal panels on each of the nine v028 timber-coloured webs.
    m=s.basic('Red oxide steel',(.264,.084,.027),.611,.342)
    for i in range(9):
        x=229.841+2.22*i
        for j in range(15):
            y=-1043.506+j*.534
            h=99.814 if j%2 else 99.327
            s.trim.box((x,y,h),(.081,.112,.091),m)
            s.trim.stem((x-.048,y,h),(x+.048,y,h),.021,.021,s.rail,6)
        if i%2:
            continue
        y=-1039.688
        s.lights.stem((x,y,98.983),(x,y,99.001),.147,.154,lamp.lens,16)
        s.lights.stem((x,y,99.088),(x,y,99.115),.232,.235,s.rail,16)
        lamp.s.stats['additional_lenses']+=1
    for y,side in ((-1043.681,-1),(-1035.857,1)):
        w=Run((228.747,y),(249.122,y)) if side<0 else Run((249.122,y),(228.747,y))
        for x,width in ((236.836,2.401),(239.114,.851),(241.592,2.401)):
            u=abs(x-w.o.x)
            for k in (-1,1):
                w.box(s.trim,.213,u,98.883+k*.198,.054,width+.315,.021,s.al)
                w.box(s.trim,.215,u+k*(width*.5+.153),98.883,.054,.019,.392,s.al)
                for h in (98.748,99.016):
                    v=u+k*(width*.5+.093)
                    s.trim.stem(w.p(.219,v,h),w.p(.246,v,h),.014,.014,s.al,8)
        w.box(s.trim,.161,w.length/2,98.554,.041,w.length,.051,s.stain)
    # Match the paired pendant lenses already recessed at the side portals.
    for x,y,d in ((288.105,-1035.801,1.829),(244.203,-1029.62,-.622)):
        for u in (1.751,4.416):
            v=y+u if d>0 else y-u
            s.lights.stem((x+.53*d,v,102.296),(x+.53*d,v,102.307),.113,.114,lamp.lens,12)
            s.stats['additional_lenses']+=1


def ends(s,lamp):
    for door,x,outer,road,roof in ((-1067.393,266.572,-1070.598,-1076.666,98.692),
                                   (-999.375,265.991,-994.833,-993.614,99.241)):
        g=s.ground(x,door)+.046
        u=266.847 if door<-1050 else 266.563
        h=s.ground(u,outer)+.041
        s.strip((u,door,g),(u,outer,h),6.843,seams=3)
        s.strip((u,outer,h),(u,road,s.ground(u,road)+.029),6.843,seams=3 if road<-1050 else 0)
        y=(outer+door)*.5
        for i in range(8):
            q=262.531+i*1.197
            s.trim.box((q,y,roof-.454),(1.176,abs(door-outer)-.019,.045),s.stone)
            if i in (1,3,4,6):
                lamp.disc(q,y,roof-.528,.124)
        for q in (261.825,271.62):
            for k in (96.613,97.622):
                s.trim.box((q,y,k),(.229,abs(door-outer)+.009,.021),s.stain)
            for t in (.137,.848):
                v=door+(outer-door)*t
                for k in (96.478,97.511,98.174):
                    s.trim.stem((q-.121,v,k),(q+.121,v,k),.018,.018,s.stain,8)
        # End wall lights have separate lenses so their metal cases stay dark.
        for t in (2.04,9.06,30.88,37.72):
            q,v=(246.745+t,door-.177) if road<-1050 else (286.566-t,door+.177)
            s.lights.box((q,v,99.637),(.515,.182,.011),lamp.lens)
            s.stats['additional_lenses']+=1
    for x in (196.324,203.638,210.953):
        s.lights.box((x,-1080.28,99.364),(.388,.146,.012),lamp.lens)
        s.stats['additional_lenses']+=1


def build(scene):
    s=Addition(scene,'Osborne arrival','VBL10251',545,'Osborne · Open court and end porches',MODULE,
               'UBC hardscape 470, 498 and walks 6810 and 6815–6819. Chris Miller 2021 and UBC Archives',
               (243.411,-1039.804,96.035))
    lamp=Lamps(s)
    concourse(s)
    passage(s,lamp)
    ends(s,lamp)
    s.stats.update(second_uid='VBL10296',truss_plates=135,graded_end_connections=2)
    s.eye('OsborneCourt',240.469,-1045.866,(232.361,-1038.614,97.858),24.815)
    s.eye('OsborneArch',266.917,-1076.352,(266.386,-1067.915,98.211),24.006)
    return s.finish()

