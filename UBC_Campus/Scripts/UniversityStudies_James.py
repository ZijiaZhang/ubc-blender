"""St James House, Hampton Place. Exterior production pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import STJA


def build(scene):
    s=House(scene,'St James','358 | Hampton Place · St James House','JamesMall','VBL10115',
            'UBC STJA, 410, 4118, 6096, 6271, Condos.ca 3403, R2596951')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    cream=s.paint('Sand stucco',(.642,.512,.348),.729,.007)
    patina=s.paint('Copper oxide',(.042,.154,.126),.573,.362)
    floor=90.62
    eave=104.278
    s.volume('Hampton courtyard',STJA[0],88.022,eave,cream,2.389)
    for r,j,L,P,B,R in s.fronts(STJA[0]):
        c=L*.5
        main=(not r and abs(P(c,0,0).x-579.409)<.5 and P(c,0,0).y<-1488.)
        bank=L>=8.5
        cap=eave+(.414 if bank else 0.)
        B(s.wall,c,.012,floor-.214,L,.061,1.321,cast)
        B(s.wall,c,.053,cap-.399,L,.183,.938,cream)
        for z,t,d in ((-.544,.104,.243),(-.399,.154,.331),(-.168,.211,.407),(-.037,.073,.483)):
            B(s.trim,c,d*.44,cap+z,L+.038,d,t,white if d!=.331 else pearl)
        if main:
            # Bilateral entrance composition. Decorative central gable
            # over the long, flat coffered porch roof.
            z=s.doors(P,B,c,2.285,teak)
            s.window(s.lights,B,c,.159,2.473,z+2.843,z+5.379,4,pearl,z+4.188)
            for d in (-1.,1.):
                u=c+d*2.445
                B(s.wall,u,.182,z+3.103,.592,.452,6.208,cream)
                s.window(s.lights,B,c+d*3.424,.116,1.091,z+.368,z+5.543,2,white,z+2.889)
            for k in range(2,4):
                for offset in (-2.722,0.,2.722):
                    lo=floor+3.344*k+.514
                    s.window(s.lights,B,c+offset,.127,1.328,lo,lo+2.463,2,white,lo+1.616)
            s.gable(P,c,.227,2.981,z+6.338,1.425,cream,white)
            continue
        corner=r and L<1.297 and 0.582<L
        if L<2.32 and not corner:continue
        balcony=2.873<L<4.532 and (r or (548.36<P(c,0.,0.).x<607.1) or j%3==1)
        n=max(1,round(L/(2.271 if bank else 2.686)))
        if corner or balcony:n=1
        pitch=L/n
        for k in range(n):
            u=pitch*(k+.5)
            width=min(2.279 if balcony else 1.269,pitch*(.739 if balcony or corner else .612))
            for f in range(4):
                z=floor+f*3.344
                lo=z+(.097 if balcony else .602)
                hi=z+(3.087 if f==3 else 2.677)
                s.window(s.lights,B,u,.129,width,lo,hi,1 if corner else 2,white,lo+.548)
                if not corner:
                    B(s.trim,u,.201,hi-.733,width,.035,.033,white)
                    B(s.wall,u,.139,lo-.103,width+.153,.291,.207,pearl)
                    if f<3:B(s.wall,u,.084,hi+.083,width+.179,.249,.169,white)
                if balcony and f:s.terrace(B,u,width+.779,z,1.487,white,cream)
        if bank and not r:
            for x in (.676,L-.676):
                B(s.roof,x,-1.297,eave+1.09,.878,2.253,2.931,cream)
                B(s.roof,x,-1.297,eave+2.52,1.106,2.464,.178,white)
                B(s.roof,x,-1.297,eave+2.799,.346,.526,.401,drip)
    # Route 4118 enters the west jamb. The doorway axis instead
    # bisects the courtyard recess and the two driveway arms.
    _,P,B,R=s.edge((579.409,-1488.96),(585.88,-1488.978))
    grade=s.grade(*P(0.,9.,0.).xy)
    spring=grade+5.931
    B(s.decor,0.,5.99,spring-.147,8.614,12.08,.425,cream)
    B(s.decor,0.,5.99,spring+.137,8.694,12.106,.114,patina)
    for c in (-4.007,-2.137,0.,2.137,4.007):
        B(s.decor,c,6.021,spring-.452,.156,12.043,.217,white)
    for i in range(8):B(s.decor,0.,.611+i*1.533,spring-.412,8.003,.143,.147,pearl)
    for d in (6.693,11.726):
        for c in (-4.058,-2.247,2.247,4.058):
            z=s.grade(*P(c,d,0.).xy)
            B(s.decor,c,d,(spring+z)*.5-.196,.603,.686,spring-z+.142,cream)
            B(s.decor,c,d,z+.102,.787,.864,.347,cast)
            B(s.decor,c,d,spring-.572,.768,.837,.391,pearl)
            s.proxy('Porch column',P(c,d,(spring+z)*.5),(.603,.686,spring-z),R)
    for i in range(24):
        u=-3.196+i*6.392/24
        v=u+6.392/24
        def arch(x,h):return P(x,12.217,spring+h+.753*(1.-(x/3.196)**2))
        s.decor.add([arch(u,-.518),arch(v,-.518),arch(v,.159),arch(u,.159)],[(0,1,2,3)],cream)
        s.decor.stem(arch(u,.162),arch(v,.162),.046,.046,patina,6)
    B(s.decor,0.,12.258,spring+.284,.461,.132,.592,white)
    for u,v in ((-22.,-7.635),(7.635,22.)):
        s.hedge(P,B,R,u,v,6.143,1.074,1.614,.722)
    s.hedge(P,B,R,-5.282,5.282,13.402,.711,.419)
    for c in (-1.663,1.663):
        s.hedge(P,B,R,c-.813,c+.813,12.036,1.032,1.469,.157)
    s.strip(s.path,576.575,582.179,-1495.52,-1488.985,8,9,pave,band)
    s.view('JamesEntry',579.121,-1510.56,(579.409,-1489.127,96.181),23)
    s.view('JamesCourt',572.084,-1453.537,(590.264,-1470.841,96.085),26)
    return s.complete()
