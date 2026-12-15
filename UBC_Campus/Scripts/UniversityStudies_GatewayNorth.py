"""Gateway North · DP24035 design, not an as-built record. Pending testing."""
from math import pi,sin,cos
from UniversityStudies_Focal import Boulevard,SCANS


UPPER=((453.611,-235.318),(399.444,-235.149),(399.565,-259.048),(453.611,-259.218))
GROUND=((450.681,-236.691),(400.332,-236.534),(400.422,-257.367),
        (452.947,-257.533),(452.947,-239.506))
MECH=((450.22,-238.183),(402.77,-238.035),(402.83,-256.354),(450.22,-256.503))
LEVELS=(89.920,95.,101.,105.5,110.,114.5,120.,121.5,127.525)


def build(scene):
    from Maquette import Form
    s=Boulevard(scene,'Gateway North','228 | University Boulevard · Gateway North',
                'GatewayNorthMall','VBL10462',(0.,0.),(1.,0.))
    s.col['sources']='GATN · UBC DP24035 · Acton Ostry A101 A201 A301 A302 A303 · November 2024'
    s.col['design_stage']='Permit interpretation, under construction in inventory'
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    pearlmetal=s.paint('Soft silver',(.586,.604,.619),.437,.317)
    frost=s.paint('Ceramic frit',(.592,.711,.711),.42,.041)
    sea=s.paint('Sealed backpan',(.213,.299,.312),.243,.284)
    clay,glazing,trim,panels,plant,entry,paving,racks,seats=(Form() for _ in range(9))
    views=trim,glazing
    s.shell('Inset lane and passage',GROUND,87.91,94.606,cast,cast,cedar)
    s.shell('Market and upper floors',UPPER,94.606,120.,mortar,pearl,cedar)
    s.shell('Setback penthouse',MECH,120.,127.212,s.grey,white,s.grey)
    s.stats.update(parapet_m=127.525,level_datums=LEVELS,design='DP24035')

    def louvre(B,c,d,z,w,h):
        B(panels,c,d,z,w,.068,h,s.carbon)
        n=max(2,round(h/.105))
        for j in range(n):
            B(trim,c,d+.085,z-h*.5+h*(j+.5)/n,w,.121,.044,s.al)

    for side,a in enumerate(UPPER):
        L,P,B,R=s.edge(a,UPPER[(side+1)%4])
        B(panels,L*.5,-.119,120.732,L,.254,1.476,mortar)
        B(trim,L*.5,-.081,121.473,L+.06,.376,.054,s.al)
        B(trim,L*.5,.031,94.646,L+.047,.225,.083,s.enamel)
        if side in (1,3):
            # Stair ribbons interrupt the brick planes on both short returns.
            c=L*(.534 if side==1 else .466)
            for u,v in ((0.,c-1.927),(c+1.927,L)):
                B(panels,(u+v)*.5,.066,108.016,v-u,.146,26.728,pearl)
                s.brick(clay,P,u,v,.142,94.656,101.,(white,white,pearl,pearl))
                for j in range(95):
                    z=101.+.214*j
                    clay.add([P(x,.142,z+k) for x,k in ((u,0),(v,0),(v,.011),(u,.011))],
                             [(0,1,2,3)],mortar)
                for j in range(3):
                    x=u+(j+1)*(v-u)/4
                    B(trim,x,.144,108.023,.019,.009,26.719,mortar)
            for low,high in zip(LEVELS[1:7],LEVELS[2:8]):
                s.window(views,B,c,.064,3.781,low-.298,high-.387,3,s.al,(low+high)*.5)
                B(trim,c,.085,high-.345,3.831,.102,.106,s.enamel)
            continue
        # Four central 11 m spans. Slightly larger as-surveyed perimeter is
        # absorbed in the two end pieces, preserving the architect's module.
        end=(L-44.)*.5
        if side==0:
            for u,v in ((0.,.592),(L-.592,L)):
                B(panels,(u+v)*.5,.065,108.014,v-u,.142,26.731,white)
                s.brick(clay,P,u,v,.139,94.656,121.38,(white,pearl,white))
        for u,v,n in ((.598,end,3),(end,end+44.,32),(end+44.,L-.598,3)):
            pitch=(v-u)/n
            for j in range(n):
                c=u+(j+.5)*pitch
                if side==2 and n!=32:
                    B(panels,c,.077,108.002,pitch-.016,.177,26.722,pearlmetal)
                    continue
                B(trim,c-pitch*.5,.16,107.997,.057,.142,26.761,s.enamel)
                for level,(lo,hi) in enumerate(zip(LEVELS[1:6],LEVELS[2:7])):
                    z1=lo+(.232 if side==0 else 1.043)
                    z2=hi-(1.92 if level==4 else (.644 if side==0 else 1.101))
                    if side==2 and (level==0 or j in (0,1,30,31)):
                        B(panels,c,.092,(lo+hi)*.5,pitch-.019,.152,hi-lo-.021,pearlmetal)
                        continue
                    s.window(views,B,c,.073,pitch-.041,z1,z2,1,s.al)
                    if side==0:
                        B(trim,c,.101,z1+1.054,pitch,.079,.042,s.al)
                        nprint=3+((j+level*2)%5)
                        for k in range(nprint):
                            z=z2-.113-k*.143
                            glazing.add([P(c+x,.104,z+b) for x,b in
                                        ((-.44*pitch,0),(.44*pitch,0),(.44*pitch,.022),(-.44*pitch,.022))],
                                        [(0,1,2,3)],frost)
                    for z0,z3 in ((lo,z1-.057),(z2+.051,hi)):
                        B(panels,c,.068,(z0+z3)*.5,pitch-.017,.115,z3-z0,sea if side==0 else pearlmetal)
                B(panels,c,.072,120.693,pitch-.019,.148,1.358,sea if side==0 else pearlmetal)
        if side==2:
            for c in (.303,L-.303):
                B(panels,c,.087,108.014,.59,.16,26.731,pearlmetal)
        B(panels,L*.5,.059,94.804,L-.056,.14,.35,sea if side==0 else pearlmetal)

    for side,a in enumerate(MECH):
        L,P,B,R=s.edge(a,MECH[(side+1)%4])
        B(plant,L*.5,-.071,127.351,L,.21,.323,s.grey)
        B(plant,L*.5,-.077,127.484,L+.041,.325,.082,s.al)
        count=round(L/.238)
        for j in range(count):
            c=(j+.5)*L/count
            if side==2 and abs(c-L*.5)<8.:continue
            B(plant,c,.055,123.822,.137,.16,7.184,pearlmetal)
        if side==2:
            for j in range(8):louvre(B,L*.5+(j-3.5)*2.,.043,124.03,1.928,6.211)
    plant.box((426.5,-239.45,126.733),(17.09,3.711,1.643),s.zinc)
    for x in (420.53,424.53,428.53,432.53):
        for z,r,t,rr,k in ((127.41,1.34,128.119,1.34,s.al),(128.119,1.24,129.14,.697,s.enamel),
                           (129.14,.726,129.263,.726,s.zinc),(129.263,.672,129.765,.852,s.enamel),
                           (129.765,.784,129.78,.784,s.dark)):
            plant.stem((x,-239.63,z),(x,-239.63,t),r,rr,k,16)

    for side,a in enumerate(GROUND):
        L,P,B,R=s.edge(a,GROUND[(side+1)%5])
        if side==0:
            # Four distinct entries, right to left from the bus exchange.
            cuts=(0.,4.219,14.894,25.841,38.23,L)
            entries=(2.111,None,20.135,32.253,44.928)
            for j,c in enumerate(entries):
                u,v=cuts[j:j+2]
                runs=[(u,v)] if c is None else [(u,c-1.081),(c+1.081,v)]
                for x0,x1 in runs:
                    w=x1-x0
                    s.window(views,B,(x0+x1)*.5,.058,w-.078,88.773,93.774,
                             max(1,round(w/1.25)),s.zinc,92.961)
                if c is not None:
                    q=P(c,.137,0)
                    z=s.grade(q.x,q.y)+.034
                    s.window(views,B,c,.052,2.077,z,93.781,2,s.enamel,z+2.393)
                    for off in (-.145,.145):B(entry,c+off,.173,z+1.068,.027,.068,.721,s.enamel)
                    B(entry,c,.102,z+.137,2.068,.051,.262,s.zinc)
                    s.stats['shop_doors']+=2
                    if j in (0,4):
                        B(entry,c,.14,93.453,3.506,.128,.593,s.carbon)
                        s.lettering(entry,'market' if j==0 else 'lab',P(c,.211,93.431),
                                    R,1.596 if j==0 else .81,s.opal)
                louvre(B,(u+v)*.5,.034,94.196,v-u-.047,.699)
        elif side==4:
            s.window(views,B,L*.5,.057,L-.113,89.517,93.794,3,s.enamel,92.986)
            louvre(B,L*.5,.041,94.2,L-.036,.721)
        elif side==2:
            for c,w in ((8.092,4.18),(22.476,3.78),(32.639,4.04),(42.341,4.256)):
                B(entry,c,.073,91.665,w+.229,.165,4.516,s.carbon)
                for j in range(24):B(entry,c,.168,89.616+j*.18,w,.077,.168,s.al)
                louvre(B,c,.095,94.218,w,.611)
                for x in (c-.5*w-.442,c+.5*w+.442):
                    q=P(x,.723,0)
                    z=s.grade(q.x,q.y)
                    entry.stem(P(x,.723,z-.066),P(x,.723,z+.992),.089,.089,s.zinc,10)
                    s.proxy('Lane bollard',P(x,.723,z+.483),(.176,.176,1.),R)
        else:
            u,v=(.054,8.671) if side==1 else (L-6.657,L-.057)
            s.window(views,B,(u+v)*.5,.051,v-u,88.944,93.811,6,s.zinc,92.946)
            louvre(B,(u+v)*.5,.058,94.196,v-u,.695)
            x0,x1=(v+.075,L) if side==1 else (0.,u-.074)
            for j in range(12):B(panels,(x0+x1)*.5,.007,89.41+j*.443,x1-x0,.041,.015,drip)
    for y in (-235.832,-258.237):
        for j in range(36):
            x=400.309+j*1.482
            entry.box((x,y,94.589),(1.47,.627,.032),cedar if j%3 else teak)
            if j%3==0:entry.box((x,y,94.564),(.497,.056,.023),s.opal)

    s.strip(paving,399.64,453.528,-236.643,-230.463,81,11,pave,band)
    s.strip(paving,453.549,457.111,-258.91,-230.464,3,18,pearl,pave)
    for x0,n in ((407.755,3),(439.094,5)):
        for j in range(n):
            x=x0+j*1.083
            y=-233.737
            z=s.grade(x,y)
            curve=[(x,y-.411,z-.161)]+[(x,y-.411*cos(j*pi/10),z+.534+.411*sin(j*pi/10))
                                     for j in range(11)]+[(x,y+.411,z-.161)]
            for a,b in zip(curve,curve[1:]):racks.stem(a,b,.029,.029,s.enamel,8)
            s.proxy('Cycle rail',(x,y,z+.472),(.069,.883,.953))
    for x in (413.477,425.261,436.724):
        y=-231.446
        z=s.grade(x,y)
        seats.box((x,y,z+.082),(3.476,.471,.601),cast)
        for j in range(6):seats.box((x,y-.237+.095*j,z+.414),(3.557,.086,.072),teak if j%3 else cedar)
        s.proxy('Waiting bench',(x,y,z+.166),(3.554,.53,.571))
    for name,f in (('Brick end walls',clay),('Frit and curtain wall',glazing),
                   ('Mullions and flashings',trim),('South wall and backpans',panels),
                   ('Fluted plant screen',plant),('Ground floor and service lane',entry),
                   ('Bus exchange pavers',paving),('Cycle hoops',racks),('Waiting benches',seats)):
        s.put(name,f)
    s.view('GatewayNorthEast',457.608,-229.467,(445.62,-242.21,96.851),21.)
    s.view('GatewayNorthBus',397.732,-229.861,(420.637,-236.75,96.918),24.)
    return s.finish()
