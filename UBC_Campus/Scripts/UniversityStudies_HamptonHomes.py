"""Chatham and Pemberley · Hampton Place. Production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import CHAT,PEMB


def chatham(s):
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    brick=s.paint('Chatham brick',(.361,.151,.081),.746,.017)
    sandstone=s.paint('Portico stone',(.656,.543,.453),.676,.011)
    floor=90.512
    podium=99.66
    top=146.521
    s.volume('Chatham tower',CHAT[0],88.66,top,brick)
    for r,j,L,P,B,R in s.fronts(CHAT[0]):
        c=L*.5
        B(s.wall,c,.026,(floor+podium)*.5,L,.093,podium-floor+1.003,sandstone)
        for z in (floor+5.993,podium-.173,podium+.083,top-.195,top+.034):
            B(s.wall,c,.133,z,L+.133,.494,.134,pearl)
        if L<1.807:continue
        # Deep two-storey lobby lights, then the punched stone level.
        n=max(1,round(L/3.637))
        pitch=L/n
        for i in range(n):
            u=pitch*(i+.5)
            B(s.wall,i*pitch,.207,floor+4.323,.476,.529,9.514,sandstone)
            for t in range(10):
                B(s.trim,i*pitch,.486,floor+.822+t*.811,.469,.012,.018,cast)
            if j==16 and i==0:
                s.doors(P,B,u,2.392,s.al,floor+.036)
                s.window(s.lights,B,u,.115,pitch-.594,floor+2.711,floor+5.751,3,s.al)
            else:
                lo=max(floor+.568,s.grade(*P(u,.24,0.).xy)+.117)
                s.window(s.lights,B,u,.113,pitch-.556,lo,floor+5.621,3,s.al,max(lo+.51,94.196))
            s.window(s.lights,B,u,.133,pitch-.91,floor+6.684,podium-.693,2,s.enamel)
        if L<2.411:continue
        # Glazed vertical strips turn the brick corners. The upper
        # apartment stack changes rhythm above a projecting belt.
        s.courses(P,L,.009,podium+.174,top-.275,416,.007,band)
        longedge=L>7.11
        shaft=j in (8,10,16,26)
        if longedge:
            B(s.trim,c,.254,podium+10*2.756,L+.127,.577,.201,mortar)
        for f in range(17):
            z=podium+f*2.756
            for i in range(n):
                u=pitch*(i+.5)
                curtain=(shaft and f>=10 and i in (n//2,(n-1)//2)) or (i==0 and j in (5,16,17,19,22,26))
                terrace=longedge and i==(n-1 if j%2==0 else 0) and not curtain
                lo=z+(.111 if curtain or terrace else .521)
                hi=z+(2.676 if curtain else 2.386)
                w=pitch-(.094 if curtain else .447)
                if curtain:B(s.wall,u,.213,z+1.383,pitch-.036,.419,2.756,s.enamel)
                s.window(s.lights,B,u,.513 if curtain else .116,w,lo,hi,
                         max(2,round(w/1.39)),s.enamel,lo+.601 if curtain else None)
                if terrace:s.balcony((s.trim,s.rail),P,B,R,u,z,pitch-.169,1.296,pearl)
        if shaft:B(s.wall,c,.081,top+.268,L,.344,.729,brick)
    # The round drive is surveyed. The stone portico is oriented
    # perpendicular to route 4119 rather than the diagonal tower wall.
    _,P,B,R=s.edge((662.294,-1461.865),(668.768,-1460.704))
    for z,h,w,m in ((95.395,.458,9.572,sandstone),(95.681,.143,9.796,pearl),
                    (96.543,.157,9.818,pearl)):
        B(s.decor,0.,4.161,z,w,8.491,h,m)
    for c in (-4.199,4.199):
        for d in (4.347,7.636):
            z=s.grade(*P(c,d,0.).xy)
            B(s.wall,c,d,(z+95.171)*.5-.153,.803,.831,95.491-z,sandstone)
            B(s.wall,c,d,z+.141,.923,.946,.413,pearl)
            B(s.wall,c,d,95.043,1.069,.964,.293,pearl)
            s.proxy('Chatham column',P(c,d,z+2.396),(.808,.834,4.832),R)
    for i in range(49):
        u=-4.726+i*.197
        B(s.decor,u,8.322,96.116,.088,.114,.781,pearl)
        B(s.decor,u,8.322,95.903,.129,.151,.202,pearl)
    s.strip(s.path,659.707,665.189,-1469.673,-1463.699,16,16,pave,band)
    for i in range(8):
        c=-2.249+i*.647
        s.plant.crown((659.507+c,-1476.789,91.429),(.904,1.289,.597),s.ivy[i%3],s.rng,1)
    s.roof.box((666.09,-1450.731,top+.478),(10.332,6.467,1.013),cast,R)
    s.roof.box((666.09,-1450.731,top+.991),(10.557,6.72,.107),pearl,R)


def pemberley(s):
    from Maquette import Form
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    bark=s.paint('Pemberley shingle',(.235,.184,.139),.788,.028)
    sandstone=s.paint('Pemberley timber',(.396,.323,.242),.756,.023)
    bronze=s.paint('Pemberley railing',(.036,.034,.032),.417,.391)
    s.shingle=s.paint('Pemberley roofing',(.227,.182,.144),.842,.022)
    ring=PEMB[1][0][0]
    # Keep the passage visible under the saddle connecting the two
    # wings. Split both exterior runs at the surveyed recess edges.
    s.shell('Pemberley · garden wing',ring[44:92],89.339,96.239,bark,bark,cast)
    s.shell('Pemberley · street wing',ring[92:]+ring[:44],89.339,96.239,bark,bark,cast)
    s.shell('Pemberley · upper north',ring[92:]+ring[:44],99.827,105.722,sandstone,pearl,cast)
    for index,block in enumerate(PEMB):
        cap=99.827
        s.volume('Pemberley · stepped upper '+str(index+1),block,
                 96.239 if index else 89.612,cap,bark,3.057)
        for r,j,L,P,B,R in s.fronts(block):
            c=L*.5
            x,y=P(c,0.,0.).xy
            upper=index and (j<43 or j>=92)
            level=93.264 if upper else (91.551 if y<-1670. or index==0 else 92.671)
            bridge=index and j in (43,91)
            if bridge:level=96.366
            hi=105.746 if upper else cap
            if upper:
                B(s.wall,c,-.372,102.677,L+.023,.826,6.165,sandstone)
            B(s.trim,c,.112,hi-.073,L+.042,.367,.188,pearl)
            if L<.32:continue
            s.courses(P,L,.061,level+.034,hi-.194,round((hi-level)/.223),.012,umber)
            if j%5==0:s.trim.stem(P(.056,.121,level),P(.056,.121,hi-.088),.056,.056,pearl,7)
            if L<2.172:continue
            n=max(1,round(L/3.68))
            pitch=L/n
            for i in range(n):
                c=pitch*(i+.5)
                gable=(4.063<L<7.834 or upper and i%2==1)
                w=min(pitch*.651,2.527)
                if gable:s.gable(P,c,.226,min(pitch*.533,3.414),hi-.157,1.911,sandstone,white)
                count=4 if upper else 1 if bridge else 2
                for f in range(count):
                    z=level+f*3.066
                    rail=L>7. and (i+j)%3==0 and f>0
                    lo=z+(.119 if rail else .491)
                    top=z+2.526
                    B(s.trim,c,.107,(lo+top)*.5,w+.227,.202,top-lo+.239,white)
                    s.window(s.lights,B,c,.298,w,lo,top,3 if w>2.175 else 2,pearl,top-.473)
                    if rail:s.terrace(B,c,w+.5,z,1.178,bronze,sandstone)
    # Upper floors occupy the north block. Shallow top sits behind
    # the outer dormers. The rest of the U plan retains its low hips.
    s.roof.box((886.28,-1641.04,105.847),(50.023,17.032,.235),pearl)
    for x in (872.603,885.946,899.887):
        s.roof.box((x,-1638.75,106.242),(1.311,1.499,2.246),pearl)
        s.roof.box((x,-1638.75,107.379),(1.581,1.737,.159),white)
    # Front stair, short landing and paired metal rails. Grade already
    # rises through this part of the approach.
    _,P,B,R=s.edge((860.566,-1651.312),(860.572,-1660.))
    bottom=s.grade(*P(0.,3.222,0.).xy)
    rise=(93.328-bottom)/8
    steps=Form()
    for i in range(8):
        B(steps,0.,3.013-i*.391,bottom+(i+1)*rise-.243,2.198,.401,.486,cast)
        B(steps,0.,3.208-i*.391,bottom+(i+1)*rise-.022,2.217,.076,.044,mortar)
    B(steps,0.,-1.644,93.192,2.249,3.526,.273,pave)
    s.put('Pemberley · west flight',steps,True)
    for side in (-1.,1.):
        u=1.073*side
        s.trim.stem(P(u,3.121,bottom+1.031),P(u,.092,94.297),.044,.044,bronze,8)
        for d,z in ((3.121,bottom),(.092,93.232)):
            s.trim.stem(P(u,d,z),P(u,d,z+1.067),.038,.038,bronze,8)
        B(s.decor,side*1.39,.236,93.582,.638,.748,1.317,cast)
        s.hedge(P,B,R,min(side*1.735,side*6.295),max(side*1.735,side*6.295),.367,.637,.746,.913)
        B(s.wall,side*1.437,-3.17,94.697,.325,.629,3.063,pearl)
    B(s.decor,2.416,.759,93.338,1.412,.068,.401,bronze)
    s.lettering(s.decor,'PEMBERLEY',P(2.416,.813,93.338),R,1.163,pearl)


def build(scene):
    s=House(scene,'Hampton Homes','388 | Hampton Place · Chatham and Pemberley',
            'HamptonHomesMall','VBL10254','UBC CHAT PEMB, UEL transportation, MLS R3078987, R2971826, BC Condos')
    s.col['second_uid']='VBL10205'
    chatham(s)
    pemberley(s)
    s.view('HamptonHomesEntry',650.318,-1481.539,(666.307,-1457.281,105.131),17)
    s.view('HamptonHomesCourt',851.637,-1655.139,(862.257,-1651.296,95.431),23)
    return s.complete()
