"""Greenwood Commons. Four street houses and three angled rows above the lane."""
from math import atan2, ceil, cos, pi, sin
from mathutils import Matrix, Vector

from EastEngineering_Facades import Exterior, Face, edge

MODULE = 'GreenwoodMall'
UID = 'VBL10010'
VIEWS = ('GreenwoodNorth','GreenwoodWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'GRWC | Burnished buff': (CAST,[.995,.69,.488]),
    'GRWC | Pale ashlar': (CAST,[1.38,1.401,1.438]),
    'GRWC | Dark shingles': (CAST,[.428,.399,.376]),
    'GRWC | Pale weatherboard': (CAST,[1.657,1.51,1.282]),
    'GRWC | Fascia': (CAST,[2.01,1.936,1.706]),
    'GRWC | Charcoal': (CAST,[.196,.213,.236]),
}
PEAKS = (106.996,106.679,106.81,105.889,106.092,105.814,106.937)
PARTS = (
    ((552.3315,-1112.5938),1.345717,21.5336,20.2531,[
        (563.9471,-1104.2079),(557.5650,-1102.7467),(557.0551,-1104.9751),(545.4285,-1102.0969),
        (545.2628,-1102.8174),(544.2353,-1102.5814),(540.6750,-1118.1322),(541.6495,-1118.3548),
        (541.4958,-1119.0273),(553.0663,-1121.7534),(552.6197,-1123.7052),(558.2113,-1124.9852),
        (558.2526,-1124.8032),(558.9754,-1124.9690),(559.4666,-1122.8268),(560.3317,-1123.0252),
        (564.0191,-1106.9202),(563.3599,-1106.7691),
    ]),
    ((518.8009,-1064.6204),0.045247,27.6237,19.0533,[
        (530.9642,-1055.1691),(530.0801,-1055.2086),(530.0632,-1054.8486),(505.3099,-1055.6949),
        (505.5949,-1061.9793),(504.8569,-1062.0127),(505.0471,-1066.1877),(505.4081,-1066.1712),
        (505.6847,-1072.2733),(506.4743,-1072.2368),(506.5863,-1074.7099),(512.9729,-1074.4202),
        (512.8699,-1072.1558),(531.6907,-1071.4566),(531.6724,-1071.0437),(532.9152,-1070.9876),
        (532.3873,-1059.3280),(531.1556,-1059.3843),
    ]),
    ((555.3814,-1087.6240),-0.231617,26.8518,21.4323,[
        (569.9251,-1080.0440),(563.2840,-1078.4778),(562.7685,-1080.6637),(545.2658,-1076.2500),
        (545.0586,-1077.1297),(544.1149,-1076.9066),(540.4096,-1092.6170),(541.3261,-1092.8336),
        (541.2305,-1093.2415),(558.7305,-1097.3683),(558.2715,-1099.3157),(564.7658,-1100.8469),
        (565.3104,-1098.5383),(566.2007,-1098.7489),(567.5846,-1092.8830),(567.9163,-1092.9620),
        (568.8712,-1088.9145),(568.2179,-1088.7608),(569.6825,-1082.5493),(569.3525,-1082.4713),
    ]),
    ((520.5995,-1138.6082),0.013377,27.0426,21.5558,[
        (534.0076,-1130.0603),(532.8007,-1130.0766),(532.7927,-1129.5400),(514.8859,-1130.0783),
        (514.8571,-1127.9066),(508.0828,-1127.9968),(508.1156,-1130.4571),(507.5034,-1130.4646),
        (507.5854,-1136.5323),(507.0493,-1136.5395),(507.1270,-1142.3320),(507.7674,-1142.3225),
        (507.8300,-1146.9654),(508.6346,-1146.9538),(508.6694,-1149.5466),(515.0835,-1149.4608),
        (515.0542,-1147.2537),(533.0635,-1146.8209),(533.0562,-1146.1998),(534.2233,-1146.1838),
    ]),
    ((519.2744,-1089.0808),-0.006467,26.5658,21.6819,[
        (531.1585,-1079.5515),(513.3648,-1079.4364),(513.3725,-1078.2015),(506.5662,-1078.1580),
        (506.5510,-1080.3358),(506.0478,-1080.3321),(505.9390,-1097.1598),(507.1050,-1097.1670),
        (507.0877,-1099.8431),(513.6645,-1099.8857),(513.6844,-1096.7874),(531.4996,-1096.9026),
        (531.5030,-1096.2509),(532.5112,-1096.2570),(532.6136,-1080.4169),(531.1532,-1080.4072),
    ]),
    ((520.2006,-1113.8421),0.015011,26.7184,22.0387,[
        (532.1447,-1104.4205),(514.3606,-1104.6876),(514.3340,-1102.9101),(507.2878,-1103.0154),
        (507.3219,-1105.2454),(506.7110,-1105.2547),(507.0823,-1122.1825),(508.0253,-1122.1685),
        (508.0691,-1125.0448),(514.5698,-1124.9473),(514.5248,-1121.9198),(532.6441,-1121.6485),
        (532.6367,-1121.1576),(533.6709,-1121.1423),(533.4347,-1105.4088),(532.1602,-1105.4288),
    ]),
    ((557.6604,-1062.7097),-0.229007,32.2370,21.6459,[
        (570.8024,-1073.8464),(571.5731,-1074.0263),(575.8149,-1055.8286),(568.9719,-1054.2333),
        (568.5048,-1056.2364),(544.8705,-1050.7598),(544.7522,-1051.2654),(543.8280,-1051.0504),
        (540.1767,-1066.7125),(564.7069,-1072.4299),(564.0357,-1075.3088),(570.1302,-1076.7293),
    ]),
)


def build(scene):
    e = Exterior(scene,'Greenwood Commons',MODULE,UID,'GRWC',
                 'UBC GRWC, route 4117. HRDEM 1 m. UBC Properties, Wesbrook Properties.',SCANS)
    brick,stone,dark,warm,trim,roof = e.scans
    black = e.paint('Iron rails',(.032,.026,.024),.371,.404)
    sage = e.paint('Clipped shrub',(.116,.149,.043),.729,.016)
    fir = e.paint('Emerald cedar',(.054,.101,.027),.808,.007)
    cornice = e.form('Eaves and cornices')
    gable = e.form('Dormers and gables')
    shingle = e.form('Asphalt roofs')
    clap = e.form('Weatherboard')
    steps = e.form('Steps and galleries',True)
    rails = e.form('Pickets')
    posts = e.form('Garden walls',True)
    leaf = e.form('Hedges')
    bushes = e.rng

    def rail(f,u,d,z,L,n):
        for h in (.139,1.031):
            f.put(rails,u,d,z+h,L,.076,.064,black)
        for j in range(n+1):
            t = .063 if j in (0,n) else .024
            f.put(rails,u+L*(j/n-.5),d,z+.547,t,t,1.034 if t>.03 else .889,black)

    def dormer(f,u,d,L,z,mat):
        top = z+2.652
        f.put(gable,u,d-1.66,(z+top)/2,L,3.34,top-z,mat)
        for v in (-.5,.5):
            f.put(cornice,u+v*(L-.121),d+.027,z+1.35,.135,.121,2.645,trim)
        for dh,res,matl in ((0,.627,trim),(.129,.651,dark),(.208,.691,trim),(.32,.776,roof)):
            f.put(cornice,u,d-1.352,top+dh,L+res,3.62+res*.298,.117,matl)
        bays = max(1,round(L/2.641))
        for j in range(bays):
            t = u+L*((j+.5)/bays-.5)
            wd = min(.847,L/bays*.401)
            e.window(f,t-wd,t+wd,z+.419,top-.284,2,2,d=d+.062,mat=trim)
            if mat == dark:
                rail(f,t,d+.349,z+.225,2*wd+.094,ceil(wd*9))

    for i,((x,y),ang,w,l,ring) in enumerate(PARTS):
        if i==0:
            w,l,ang = l,w,ang-pi/2
        # Split level over the half-basement gives three exposed rows at the
        # end gable and a fourth row in the paired shed dormers.
        c = Face(x,y,ang)
        ridge = PEAKS[i]
        base = ridge-12.053
        porch = ridge-9.139
        eave = ridge-4.17
        halfspan = 8.676
        if i==0:
            door = Face(548.3455,-1118.7807,-.229)
            reveal = [tuple(door.point(u,d,0).xy) for u,d in
                      ((-1.381,1.73),(-1.381,-.015),(1.381,-.015),(1.381,1.75))]
            e.prism(ring[:11]+reveal+ring[11:],base-2.71,96.692,brick)
            e.prism(ring,96.692,porch+2.846,brick)
        else:
            e.prism(ring,base-2.71,porch+2.846,brick)
        e.prism(ring,porch+2.846,eave,dark)
        # Three-dimensional pitched roof with closed end triangles, ridge
        # flashing and two-piece painted bargeboards.
        for s in (-1,1):
            sides = [(-1,0,ridge),(1,0,ridge),(1,s*halfspan,eave),(-1,s*halfspan,eave)]
            if s>0:
                sides.reverse()
            shingle.add([c.point(a*(w*.5+.352),d,h) for a,d,h in sides],[(0,1,2,3)],roof)
            c.put(cornice,0,s*halfspan,eave-.067,w+.736,.144,.221,trim)
            c.put(cornice,0,s*(halfspan+.078),eave+.022,w+.766,.055,.124,e.slate)
            f = Face(*c.point(s*w*.5,0,0).xy,ang+s*pi/2)
            gable.add([f.point(a,-.176,h) for a,h in ((-halfspan,eave),(halfspan,eave),(0,ridge))],
                      [(0,1,2)],dark)
            for side in (-1,1):
                for ht,mat in ((-.071,trim),(.074,roof)):
                    e.span(cornice,f.point(side*(halfspan+.25),.369,eave-.119+ht),
                           f.point(0,.369,ridge+ht),.196,.147,mat)
        c.put(cornice,0,0,ridge+.035,w+.89,.341,.119,roof)
        for j in range(len(ring)):
            f,L = edge(ring,j)
            direction = atan2(f.R[1][0],f.R[0][0])
            front = cos(direction-ang)
            if L<.79:
                continue
            for h in (porch+2.746,eave-.117):
                f.put(cornice,L*.5,.044,h,L,.105,.152,trim)
            if L<3.19:
                continue
            end = abs(front)<.5
            # Projecting two-storey gable windows over the central doors.
            mid = f.point(L*.5,0,0)
            local_y = (c.R.transposed() @ (mid-c.origin)).y
            axis = L*.5-(1 if sin(direction-ang)>0 else -1)*local_y
            centre = end and 1.345<axis<L-1.345
            if centre:
                f.put(gable,axis,.281,porch+3.453,2.474,.61,5.948,trim)
                for k,dh in enumerate((.684,3.281)):
                    e.window(f,axis-.984,axis+.984,porch+dh,porch+(2.698,6.104)[k],
                             2,k+2,d=.617,mat=trim)
                for h,depth in ((.383,.736),(.541,.85),(6.409,.788),(6.588,.959)):
                    f.put(cornice,axis,depth*.5,porch+h,2.774,depth,.141,trim)
            bay_count = max(1,round(L/3.063))
            for k in range(bay_count):
                u = (k+.5)*L/bay_count
                if centre and abs(u-axis)<2.041:
                    continue
                width = min(1.976,L/bay_count*.666)
                for lo in (base+.465,porch+.712,porch+3.302):
                    if i==0 and j==10 and abs(u-6.95)<2.57 and lo<porch:
                        continue
                    if not end and L>=17.2 and i!=0 and abs(u-L*.5)<2.68 and abs(lo-porch-.712)<.1:
                        continue
                    e.window(f,u-width/2,u+width/2,lo,lo+1.526,2,2,mat=trim)
            if end:
                continue
            # Clapboard pairs above the masonry plinth.
            if L>10:
                f.put(clap,L*.5,.021,porch+3.86,L,.034,2.259,warm)
                for k in range(12):
                    f.put(clap,L*.5,.044,porch+2.794+.182*k,L,.023,.024,trim)
                midu = L*.5
                if L>=17.2 and i!=0:
                    f.put(steps,midu,.8,porch-.118,4.396,1.622,.237,stone)
                    f.put(cornice,midu,.808,porch+2.596,4.842,1.718,.171,roof)
                    for side in (-1,1):
                        v = midu+1.27*side
                        f.put(e.doors,v,.156,porch+1.107,.988,.146,2.228,black)
                        e.window(f,v-.303,v+.303,porch+1.335,porch+1.976,2,2,d=.223,mat=black)
                        rail(f,v+.17*side,1.57,porch,1.377,10)
                    z = e.ground(*f.point(midu,2.191,0).xy)
                    for k in range(7):
                        t = max(.114,porch-z)
                        f.put(steps,midu,1.692+.151*k,porch-(k+.5)*t/7-.071,
                              1.458,.167,.154,stone)
        for side in (-1,1):
            f = Face(x,y,ang if side>0 else ang+pi)
            # White street-end dormer corners and contrasting warm inset pair.
            outer = -1 if i in (1,3,4,5) else 1
            dormer(f,outer*side*(.5*w-3.624),7.851,5.759,ridge-3.391,dark)
            N = 1 if w<23 else 2
            span = w-8.479
            for k in range(N):
                u = -outer*side*3.035+span*((k+.5)/N-.5)
                dormer(f,u,6.481,span/N-.747,ridge-3.741,warm)

    # GIS 422 falls inside the overhang. Take a setback in the lower wall
    # under that upper row for its porch, preserving the original entry pin.
    entry,z = e.door(422,548.3455,-1118.7807,-.229,colour=black,glass=False)
    e.window(entry,-.299,.299,z+1.62,z+2.145,3,2,d=.148,mat=black)
    entry.put(cornice,0,1.353,z+2.564,2.791,2.706,.196,roof)
    for u in (-1.087,1.087):
        entry.put(steps,u,1.982,z+1.232,.136,.136,2.491,trim)

    # Surveyed lawn fingers are split at the public walks along Wesbrook.
    for idx,(y0,y1) in enumerate(((-1063.74,-1055.11),(-1074.87,-1065.26),
                                  (-1088.25,-1078.59),(-1099.75,-1090.71),
                                  (-1112.89,-1102.98),(-1125.06,-1115.47),
                                  (-1137.65,-1128.17),(-1150.32,-1140.52))):
        y = (y0+y1)*.5
        x = 502.86+(-1098-y)*.033
        hz = e.ground(x,y)
        f = Face(x,y,-pi*.5+.033)
        span = y1-y0
        f.put(posts,0,0,hz+.196,span,.334,.579,stone)
        f.put(cornice,0,.006,hz+.521,span+.147,.412,.103,trim)
        for side in (-1,1):
            f.put(posts,side*span*.5,0,hz+.492,.461,.461,1.29,stone)
            f.put(cornice,side*span*.5,0,hz+1.151,.514,.51,.111,trim)
        for k in range(12):
            u = span*((k+.5)/12-.5)
            pt = f.point(u,-.633,hz+.853)
            leaf.crown(pt,(.384,.382,bushes.uniform(.691,1.089)),fir,bushes,1)
            leaf.crown(f.point(u,.601,hz+.179),(.419,.31,.281),sage,bushes,1)
        if idx==0:
            f.put(posts,0,.011,hz+.499,3.591,.396,1.229,stone)
            f.put(cornice,0,.012,hz+1.133,3.681,.475,.141,trim)
            f.put(e.signs,0,.232,hz+.723,3.271,.069,.606,trim)
            e.letters(f,'GREENWOOD COMMONS',0,.274,hz+.811,2.879,e.steel)
            e.letters(f,'2660 Wesbrook Mall',0,.274,hz+.612,1.611,e.steel)
    e.stats.update(survey_parts=7,roof_levels=PEAKS)
    return e.finish(((VIEWS[0],539.94,-1048.59,(553.474,-1056.984,99.253),24),
                     (VIEWS[1],496.978,-1074.931,(505.21,-1063.79,99.119),20)))
