"""Corus tower and eastern podium, plus the Esse townhouses."""
from RecreationStudies_Chancellor import Flats
from RecreationStudies_Estate import Plan
from RecreationStudies_Fabric import Site, Run, scan_table

MODULE='CorusMall'
VIEWS=('CorusEntry','EsseEntry')
SCANS=scan_table('CORS')

TOWER = [
    (456.912,182.775),(456.913,183.898),(455.427,183.901),(455.432,186.958),(449.145,186.967),
    (449.148,188.871),(436.214,188.892),(436.211,186.739),(430.503,186.748),(430.498,183.797),
    (429.215,183.799),(429.21,180.501),(426.233,180.746),(426.236,182.937),(423.868,182.94),
    (423.868,183.181),(420.409,183.188),(420.405,180.465),(420.576,180.464),(420.551,164.961),
    (423.915,164.91),(423.826,165.234),(433.03,165.233),(433.03,166.379),(436.319,166.378),
    (436.319,166.632),(436.911,166.633),(436.911,165.735),(440.402,165.733),(440.402,167.486),
    (440.875,167.486),(440.875,168.031),(444.919,168.031),(444.918,167.652),(445.456,167.651),
    (445.455,166.728),(452.461,166.726),(452.437,165.058),(460.833,165.052),(460.61,171.77),
    (457.788,171.855),(457.784,175.298),(456.896,175.243)]

PODIUM = [
    (460.833,165.052),(479.856,165.038),(479.927,182.737),(456.912,182.775),(456.896,175.243),
    (457.784,175.298),(457.788,171.855),(460.61,171.77)]

ESSE = [
    (560.753,214.5),(561.811,217.977),(556.868,219.484),(556.352,217.79),(553.855,218.551),
    (554.303,220.016),(547.69,222.031),(546.884,219.389),(543.405,220.448),(542.056,216.022),
    (540.236,216.577),(539.056,212.708),(540.95,212.13),(540.524,210.735),(538.666,211.3),
    (537.518,207.537),(539.444,206.95),(538.972,205.402),(537.185,205.946),(536.062,202.262),
    (538.107,201.639),(537.62,200.043),(535.686,200.633),(534.597,197.058),(536.524,196.47),
    (536.048,194.91),(534.156,195.485),(532.985,191.643),(534.937,191.05),(534.502,189.622),
    (532.68,190.177),(531.517,186.362),(533.465,185.77),(532.986,184.198),(531.111,184.77),
    (530.023,181.198),(531.955,180.61),(529.968,174.089),(532.173,173.417),(530.479,167.852),
    (534.867,166.514),(534.448,165.139),(537.657,164.161),(537.901,164.961),(542.272,163.63),
    (542.676,164.956),(546.9,163.669),(548.03,167.375),(547.428,167.559),(548.196,170.083),
    (548.813,169.895),(549.774,173.051),(548.501,173.439),(549.54,176.851),(550.673,176.506),
    (551.682,179.818),(550.464,180.19),(551.455,183.443),(552.468,183.135),(553.424,186.271),
    (552.3,186.614),(553.337,190.014),(554.529,189.651),(555.546,192.99),(554.188,193.404),
    (555.164,196.605),(556.349,196.243),(557.333,199.47),(556.061,199.857),(557.097,203.256),
    (558.118,202.944),(559.047,205.99),(557.873,206.348),(558.918,209.777),(560.082,209.422),
    (561.062,212.643),(559.735,213.047),(560.226,214.66)]


def corus(c):
    s=c.s
    k=s.basic('Honey limestone',(.445,.365,.261),.797)
    c.frame=s.dark
    # UBC 2023 structure 645 shares a boundary with tower 386. Its rectangular
    # roof must stop below the terraces at the east side of the tower.
    low=s.volume(PODIUM,88.608,95.691,k)
    for j in (0,1,2):
        w=low[j]
        n=round(w.length/4.13)
        for i in range(n):
            a,b=w.length*i/n,w.length*(i+1)/n
            w.box(c.details,.082,(a+b)/2,91.157,.194,b-a,.579,s.stone)
            for z in (91.227,93.368):
                c.bay(w,a+.28,b-.291,z,z+1.881,3)
            w.box(c.details,.116,a,93.28,.243,.171,4.798,s.stone)
        w.box(c.ems,.126,w.length*.5,95.704,.359,w.length+.241,.199,s.tread)
        c.edge(w,-.174,.164,w.length-.144,95.794,True)
    base=91.113
    top=134.153
    walls=s.volume(TOWER,88.642,top,k)
    step=(top-96.841)/13
    for j,w in enumerate(walls):
        length=w.length
        w.box(c.ems,.084,length/2,top+.07,.276,length+.062,.143,s.al)
        if length<2.981:
            continue
        if j not in (31,38,40,42):
            c.stone(w,90.265,96.793)
            for h in (91.612,94.186):
                c.floor(w,max(1,round(length/3.861)),h,2.66,.093,.422,True)
        for level in range(13):
            z=96.841+step*level
            if j in (27,31):
                c.floor(w,1,z,step,.034,.131,True)
                w.box(c.details,.123,length*.5,z,.314,length,.11,c.frame)
                for u in (.033,length-.033):
                    w.box(c.details,.146,u,z+step/2,.348,.126,step,c.frame)
            else:
                c.floor(w,max(1,round(length/2.922)),z,step,.274,.498,True)
                w.box(c.details,.103,length*.5,z-.028,.214,length,.071,c.joint)
            if j in (19,38):
                u=.036 if j==38 else length-6.534
                c.balcony(w,u,min(u+6.479,length-.047),z,1.673,True)
            if j in (3,7,21,37):
                x=.063 if j in (7,21) else length-5.716
                w.box(c.details,.377,x+2.825,z-.113,.928,5.694,.195,s.stain)
    w=walls[31]
    pin=(442.902,168.031)
    z=s.ground(*pin)+.134
    s.door(w,pin,z,2,.165)
    for a,b in ((.107,.861),(3.188,3.944)):
        c.bay(w,a,b,z+.06,z+2.338,1)
    c.bay(w,.139,3.947,z+2.439,96.73,4,True)
    c.awning(w,-1.931,w.length+1.935,4.151,z+3.157,s.stain)
    for u in (-1.492,w.length+1.471):
        w.box(c.joints,3.406,u,z+1.431,.549,.53,3.143,s.stone)
        s.solid('Entry pier',w.p(3.406,u,z+1.431),(.557,.545,3.156),w.r)
    a=w.p(4.273,2.013,0)
    s.strip((a.x,a.y,s.ground(*a.xy)+.031),w.p(.028,2.013,z),6.041,seams=4)
    w.box(c.details,4.16,2.031,z+3.16,.058,2.144,.291,s.dark)
    s.sign(w,2.037,z+3.161,4.219,1.57,'CORUS')
    # Low projecting west pergola and elevated terrace on the north side.
    w=walls[19]
    for i in range(14):
        w.box(c.ems,1.386,2.893+i*.684,94.49,2.952,.123,.217,c.frame)
    for u in (2.873,7.416,11.824):
        z=s.ground(*w.p(2.517,u,0).xy)
        w.box(c.details,2.517,u,(94.465+z)/2,.169,.17,94.5-z,c.frame)
        s.solid('Pergola post',w.p(2.517,u,(94.465+z)/2),(.17,.17,94.5-z),w.r)
    w.box(c.ems,2.521,7.393,94.321,.22,9.573,.198,c.frame)
    p=Plan((440,175),(441,175))
    h=p.rectangle(s,-4.461,8.246,-6.364,12.384,134.011,136.294,c.sand,False)
    for w in h:
        c.floor(w,round(w.length/3.231),134.017,2.219,.097,.364,True)
        w.box(c.ems,.33,w.length*.5,136.292,.839,w.length+.828,.19,s.stain)
    p.rectangle(s,-3.32,4.879,-2.15,6.937,136.217,138.56,c.paint,False)
    for i in range(17):
        p.box(c.ems,5.247+i*.522,5.013,136.619,.113,5.654,.177,s.rail)
    for x in (5.974,12.741):
        for y in (2.768,7.302):
            p.box(c.ems,x,y,135.345,.168,.172,2.662,s.dark)
    s.eye('CorusEntry',433.905,153.187,(442.673,167.116,98.243),20.8)


def roof(c,p,a,b,top):
    s=c.s
    ridge=14.041
    for y,z in ((6.627,97.214),(20.183,97.124)):
        q=[p.p(a,y,z),p.p(b,y,z),p.p(b,ridge,top),p.p(a,ridge,top)]
        c.ems.add(q,[(0,1,2,3) if y<ridge else (3,2,1,0)],s.dark)
        c.ems.add(q,[(3,2,1,0) if y<ridge else (0,1,2,3)],c.oak[1])
        n=round((b-a)/.366)
        for i in range(n):
            x=a+(i+.5)*(b-a)/n
            c.ems.stem(p.p(x,y,z+.014),p.p(x,ridge,top+.014),.092,.089,s.rng.choice(c.tile),7)
        for j in range(17):
            t=(j+.5)/17
            p.box(c.ems,(a+b)*.5,y+t*(ridge-y),z+t*(top-z)+.037,b-a,.315,.092,s.rng.choice(c.tile))
        p.box(c.ems,(a+b)*.5,y,z-.084,b-a,.168,.233,s.rail)
        for x in (a,b):
            c.ems.add([p.p(x,y,z),p.p(x,ridge,z),p.p(x,ridge,top)],
                      [(0,1,2),(0,2,1)],c.sand)
    p.box(c.ems,(a+b)*.5,ridge,top,b-a+.181,.231,.211,c.tile[2])


def esse(c):
    s=c.s
    c.frame=c.paint
    c.tile=[s.basic('Russet tile '+str(i),(.223*t,.083*t,.041*t),.839)
            for i,t in enumerate((.679,.79,.872,.938,1.044,1.169))]
    brick=s.basic('Ochre masonry',(.353,.225,.154),.921)
    mortar=s.basic('Sand joints',(.372,.308,.232),.899)
    p=Plan((546.9,163.669),(548.03,167.375))
    walls=s.volume(ESSE,84.788,94.846,brick)
    p.rectangle(s,-.535,55.413,6.514,19.672,94.703,97.142,c.sand,False)
    roof(c,p,-.93,21.467,100.05)
    roof(c,p,21.474,41.014,99.622)
    roof(c,p,41.023,55.617,99.064)
    for j,w in enumerate(walls):
        length=w.length
        w.box(c.ems,.091,length*.5,94.911,.342,length+.097,.179,s.stain)
        if length<2.273:
            continue
        g=s.ground(*w.p(.258,length/2,0).xy)
        for n in range(62):
            z=89.1+n*.087
            w.panel(c.joints,0,length,z,z+.007,z+.007,.005,mortar)
            x=.109 if n%2 else .223
            if n%3==0:
                while x<length-.013:
                    w.panel(c.joints,x,x+.008,z,z+.087,z+.087,.006,mortar)
                    x+=.223
        if j==41:
            continue
        n=max(1,round(length/3.643))
        front=j in (48,52,56,60,64,68,72)
        rear=j in (10,14,18,22,26,30,34)
        if front or rear:
            a=min(.952,length*.271)
            pin=tuple(w.p(0,a,0).xy)
            s.door(w,pin,max(g+.077,88.464),1)
            c.bay(w,a+.627,length-.18,max(g+.418,88.931),91.324,2)
            c.balcony(w,.026,length-.023,91.695,1.022 if front else 1.367,rear)
            if front:
                for side in (.215,length-.212):
                    w.box(c.details,1.407,side,g+.494,.363,.367,1.168,s.stone)
                    w.box(c.details,1.407,side,g+1.102,.412,.418,.099,s.tread)
                    s.solid('Garden pier',w.p(1.407,side,g+.494),(.368,.37,1.196),w.r)
                for q in range(11):
                    w.box(c.guards,1.397,.529+.093*q,g+.511,.029,.027,.947,c.paint)
                for dz in (.098,.977):
                    w.box(c.guards,1.397,.994,g+dz,.048,1.072,.053,c.paint)
        else:
            c.floor(w,n,88.962,2.667,.495,.571)
        c.floor(w,n,91.811,2.764,.263,.513)
        if (j<=10 or j in (36,38,39,43)) and length>2.604:
            c.floor(w,n,94.774,2.381,.319,.571)
        if g<87.625:
            c.floor(w,n,86.446,2.531,.415,.693)
    # Narrow iron balconies face the street. The longer upper west wall
    # stands behind the small brick bays of the garden courts.
    front=p.edge((-.51,6.504),(55.391,6.504))
    back=p.edge((55.387,19.673),(-.501,19.673))
    c.floor(front,15,94.683,2.373,.382,.714)
    c.floor(back,13,94.683,2.373,.231,.567)
    for x in (6.15,27.3,48.947):
        p.box(c.ems,x,15.842,99.435,.838,.634,1.037,s.stone)
        p.box(c.ems,x,15.842,99.978,.986,.817,.108,c.paint)
    w=walls[41]
    pin=(536.766,164.433)
    z=s.ground(*pin)+.031
    s.door(w,pin,z,1)
    c.bay(w,.201,1.587,z+.373,z+2.218,2)
    c.awning(w,-.183,w.length+.162,1.597,z+2.546,c.paint)
    c.bay(w,.366,w.length-.393,z+3.081,z+5.07,3)
    w.box(c.details,.118,.892,z+2.351,.121,1.117,.202,c.paint)
    s.sign(w,.901,z+2.351,.192,.911,'1863')
    s.eye('EsseEntry',539.941,151.805,(537.516,165.138,92.395),22.43)


def build(scene):
    s=Site(scene,'CORS','VBL10303',315,'Chancellor · Corus and Esse',MODULE,
           'UBC CORS 386 and 645, ESSE 358, NRCan and exterior views')
    s.stats.update(roof_peak_m=138.56,podium_uid='VBST10644',podium_peak_m=95.691,
                   esse_uid='VBL10280',esse_peak_m=100.05)
    c=Flats(s)
    corus(c)
    esse(c)
    c.finish()
    return s.finish()

