"""University Boulevard divided-road crossing at Western Parkway."""
from math import pi, atan2
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Nobel import Avenue, crossing_sign, SCANS
from StreetStudies_Agronomy import zebra

MODULE = 'ParkwayWalk'
VIEWS = ['ParkwayRoad','ParkwayCrossing']


def build(scene):
    col = group(scene,'547 | Western Parkway · University Boulevard',MODULE)
    col['reference'] = 'UBC centre lines 6248, 6307, 6895–96, 7649–50, median crossing 6897,6899,7651.'
    site = Avenue(scene,col,(576.,-403.,92.),'Western Parkway | ',6897)
    site.orient(0.,0.,0.)
    roads,median,wires = Form(),Form(),Form()
    grass = [site.use('Science | Bent grass '+str(i)) for i in range(5)]
    def toe(x):
        return -409.211-max(0.,x-575.7)*.271+max(0.,575.7-x)*.207
    def section(x,X,l,r,k,h,form):
        count = max(1,round((X-x)/.858))
        n = max(1,round((r-l)/.864))
        for i in range(count):
            u = x+(X-x)*i/count
            v = x+(X-x)*(i+1)/count
            for j in range(n):
                pts = [(p,toe(p)+l+(r-l)*t/n) for p,t in ((u,j),(v,j),(v,j+1),(u,j+1))]
                form.add([(*p,site.z(*p)+h) for p in pts],[(0,1,2,3)],k)
    # Each carriageway is fitted separately about its UBC centre line. The
    # grass and aggregate separator is interrupted by the north-south street.
    for lo,hi in ((-3.281,3.312),(10.263,16.676)):
        section(533.72,575.7,lo,hi,site.asphalt,.011,roads)
        section(575.7,624.194,lo,hi,site.asphalt,.011,roads)
    for lo,hi in ((534.,569.796),(583.241,624.14)):
        section(lo,hi,3.322,10.253,grass[3],.019,median)
        for t in (3.523,10.062):
            for a,b in site.spans(((lo,toe(lo)+t),(hi,toe(hi)+t)),1.435):
                site.strip(site.curbs,a,b,.149,-.149,site.cast,.117,.149,.009)
    section(569.805,575.7,3.315,10.26,site.asphalt,.011,roads)
    section(575.7,580.692,3.315,10.26,site.asphalt,.011,roads)
    section(580.696,583.239,3.315,10.26,site.cast,.021,roads)
    for lo,hi in ((-36.,-3.286),(16.683,36.)):
        section(571.624,575.7,lo,hi,site.asphalt,.011,roads)
        section(575.7,579.732,lo,hi,site.asphalt,.011,roads)
    for x0,x1 in ((535.928,569.38),(584.472,623.44)):
        for edge in (-3.248,16.654):
            path = [(x,toe(x)+edge) for x in (x0,x1)]
            site.kerb(path if edge>0 else path[::-1],.123)
            for a,b in site.spans(path,.917):
                l,r = (2.27,.133) if edge>0 else (-.133,-2.36)
                site.strip(site.paving,a,b,l,r,site.cast,.012,gap=.008)
    for x in (571.608,579.745):
        for a,b in ((-34.962,-5.551),(18.327,35.72)):
            u,v = (x,toe(x)+a),(x,toe(x)+b)
            site.kerb((u,v) if x<575 else (v,u))
    site.stop(580.121,-417.112,0.)
    site.stop(570.981,-385.583,pi)
    for x,y,a in ((583.952,-406.838,pi/2),(583.781,-415.14,pi/2),
                  (580.376,-392.812,-pi/2),(583.714,-401.97,-pi/2)):
        crossing_sign(site,x,y,a,1 if y<-401 else -1)
    # Keep the route graphics above the separately draped local road mesh.
    zebra(site,(581.921,-413.936),(581.937,-407.801),4,2.253,.741)
    zebra(site,(581.922,-400.347),(581.936,-394.561),5,2.504,.651)
    for x,y,X,Y,w in ((571.739,-414.562,579.485,-416.258,.169),(571.704,-412.31,579.441,-414.03,.18),
                      (576.011,-417.029,579.373,-417.751,.308),
                      (589.517,-414.611,622.031,-423.412,.117),(536.01,-387.012,566.47,-393.302,.118)):
        site.line((x,y),(X,Y),w)
    for j,(x,y,h) in enumerate(site.paint.v):
        site.paint.v[j] = (x,y,h+.013)
    # Trolley poles and span wires. Only this segment between the visible
    # poles is modelled. Use the same bracket spacing on both conductors.
    poles = [((539.23,-405.957),(567.241,-411.782),(588.528,-416.981),(618.849,-425.223)),
             ((538.94,-384.218),(566.196,-389.798),(589.194,-395.348),(619.049,-403.46))]
    for row in poles:
        previous = []
        for x,y in row:
            side = 1 if row is poles[0] else -1
            h = site.z(x,y)
            site.metalwork.stem((x,y,h-.12),(x,y,h+8.392),.135,.093,site.iron,13)
            site.block('Trolley mast',(x,y,h+4.127),(.219,.217,8.361))
            def pos(w,t):
                return Vector((x+.232*w*side,y+w*side,h+t))
            wires.stem(pos(0,6.72),pos(5.08,6.72),.035,.024,site.iron,8)
            wires.stem(pos(0,8.196),pos(4.06,6.72),.014,.014,site.dark,6)
            ends = []
            for w in (3.897,4.552):
                wires.stem(pos(w,6.701),pos(w,6.311),.033,.027,site.dark,8)
                ends.append(pos(w,6.31))
            for start,end in zip(previous,ends):
                for i in range(19):
                    a,b = [start.lerp(end,t)-Vector((0,0,.441*t*(1-t))) for t in (i/19,(i+1)/19)]
                    wires.stem(a,b,.013,.013,site.iron,6)
            previous = ends
            c = pos(.618,4.274)
            site.metalwork.stem(pos(0,4.131),c,.042,.031,site.dark,8)
            for lo,hi,r,t,k in ((0.,.093,.095,.135,site.dark),(.093,.478,.137,.204,site.opal),
                                (.478,.531,.257,.257,site.dark),(.531,.728,.253,.044,site.dark)):
                f = site.glass if k==site.opal else site.metalwork
                f.stem(c+Vector((0,0,lo)),c+Vector((0,0,hi)),r,t,k,8)
            site.lamps.append(list(c.xy))
    site.put('Western Parkway and divided carriageways',roads)
    site.put('Grass separator and cut through',median)
    site.put('Trolley conductors and suspension',wires)
    site.finish_work()
    return site.finish([('ParkwayRoad',(593.841,-417.952),(575.18,-407.23),1.795,24.124),
                        ('ParkwayCrossing',(581.959,-403.581),(575.992,-418.69),1.288,25.67)])
