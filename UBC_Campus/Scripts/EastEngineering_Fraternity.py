"""Fraternity Village. Seven houses on distinct footprints flanking the central walk."""
from math import atan2, ceil, cos, pi, sin

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Panhellenic import hip


MODULE = 'FraternityMall'
UID = 'VBL10404'
VIEWS = ('FraternityWest','FraternitySouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'FRAT | Red wirecut': (CAST,[1.161,.446,.289]),
    'FRAT | Brown brick': (CAST,[.914,.557,.408]),
    'FRAT | Buff brick': (CAST,[1.156,.794,.596]),
    'FRAT | Stone plinth': (CAST,[1.293,1.304,1.333]),
    'FRAT | Slate blue': (CAST,[.588,.667,.721]),
    'FRAT | Shakes': (CAST,[1.316,1.141,.863]),
    'FRAT | Off-white trim': (CAST,[1.922,1.894,1.722]),
    'FRAT | Charcoal shingles': (CAST,[.307,.318,.332]),
    'FRAT | Oxide shingles': (CAST,[.596,.283,.198]),
}
PARTS = (
    ((555.6869,-1282.5372),-1.558732,31.1633,15.4682,[
        (563.6084,-1298.0241),(563.2325,-1266.8643),(547.7658,-1267.0500),(547.9047,-1278.5966),
        (550.4393,-1278.5659),(550.4675,-1280.8578),(551.3001,-1280.8478),(551.4607,-1294.1994),
        (550.6967,-1294.2090),(550.7443,-1298.1797),
    ]),
    ((537.0259,-1283.3316),-1.550425,31.3760,17.3050,[
        (544.0600,-1268.1506),(540.5992,-1268.2213),(540.5862,-1267.5702),(535.1870,-1267.6778),
        (532.5464,-1267.7340),(528.0557,-1267.8260),(528.3546,-1282.4951),(531.9151,-1282.4272),
        (531.9964,-1282.4201),(532.1581,-1290.3211),(530.9903,-1290.3449),(531.0692,-1294.2267),
        (532.2921,-1294.2021),(532.3918,-1299.1167),(544.6997,-1298.8665),(544.1484,-1280.8576),
        (545.6283,-1280.7847),(545.4407,-1277.0362),(544.2415,-1277.0510),
    ]),
    ((536.1746,-1237.2959),-1.569055,32.5074,16.8204,[
        (543.1495,-1225.9132),(544.5649,-1225.8815),(544.4538,-1221.0277),(530.7351,-1221.3407),
        (531.1334,-1238.8729),(527.7672,-1238.9494),(528.0993,-1253.5636),(533.4340,-1253.4427),
        (533.4179,-1252.7365),(543.5429,-1252.5063),(543.3473,-1243.9339),(544.5963,-1243.9052),
        (544.4900,-1239.2269),(543.4528,-1239.2512),
    ]),
    ((518.5438,-1239.4916),-1.516209,35.6207,14.7273,[
        (523.7122,-1229.2346),(523.9857,-1229.2317),(523.9244,-1221.6823),(522.0741,-1221.6975),
        (522.0765,-1221.9593),(511.3737,-1222.0465),(511.4063,-1225.9885),(511.3547,-1225.9832),
        (510.6485,-1225.9948),(510.6868,-1230.6623),(511.6807,-1230.6339),(512.0816,-1256.1902),
        (513.9772,-1256.2028),(513.9862,-1257.3455),(518.9628,-1257.3056),(518.9542,-1256.3007),
        (524.6766,-1256.2537),(524.5789,-1244.2789),(525.6839,-1244.2699),(525.5959,-1233.5896),
        (523.7479,-1233.6048),
    ]),
    ((575.5854,-1282.4293),-1.541488,31.4346,16.9518,[
        (582.3141,-1266.5082),(566.6525,-1266.9671),(567.1412,-1283.6347),(570.3347,-1283.5407),
        (570.7664,-1298.2942),(584.4311,-1297.8940),(584.2978,-1293.3308),(583.0915,-1293.3667),
        (582.7150,-1280.5283),(584.0081,-1280.4895),(583.8677,-1275.7063),(582.5853,-1275.7442),
    ]),
    ((517.6613,-1282.1703),-1.546058,34.1195,15.3448,[
        (524.9322,-1265.8475),(520.5882,-1265.9542),(520.5655,-1265.0340),(509.5693,-1265.3055),
        (510.0481,-1284.6575),(511.4824,-1284.6020),(511.7520,-1299.3814),(525.7505,-1298.9848),
    ]),
    ((574.4333,-1238.7735),1.528462,37.3137,16.8039,[
        (581.5822,-1220.4027),(569.2573,-1220.4538),(569.3361,-1239.2917),(566.3793,-1239.3036),
        (566.4033,-1244.8566),(565.7660,-1244.8589),(565.7903,-1250.6862),(566.7740,-1250.6830),
        (566.7957,-1256.0390),(575.7360,-1256.0022),(576.8877,-1257.5510),(578.5645,-1255.5223),
        (582.1339,-1255.5070),(582.0727,-1240.7691),(582.7584,-1240.7657),(582.7422,-1237.1854),
        (581.8221,-1237.1890),(581.7858,-1228.5391),(582.4589,-1228.5358),(582.4449,-1225.1865),
        (581.6021,-1225.1899),
    ]),
)
RIDGE = (104.819,106.739,104.315,105.917,104.846,105.312,105.409)


def build(scene):
    e = Exterior(scene,'Fraternity Village',MODULE,UID,'FRAT',
                 'UBC VBL10404, NRCan HRDEM, UBC Fraternities, Wesbrook views',SCANS)
    red,brown,buff,stone,blue,tan,ivory,slate,rust = e.scans
    dark = e.paint('Stained entry',(.064,.033,.018),.433,.057)
    paint = e.paint('Bronze',(.057,.054,.048),.354,.476)
    green = e.paint('Laurel',(.043,.071,.011),.794,.031)
    boards = e.form('Clapboards')
    doors = e.form('Porch recesses',True)
    trees = e.form('Low hedges')
    dormer = e.form('Dormers')
    bays = e.form('Projecting lights')
    chim = e.form('Masonry stacks')
    cornice = e.form('Trim')
    court = e.form('Courtyard paving')
    for i,((x,y),angle,w,l,ring) in enumerate(PARTS):
        north = i in (2,3,6)
        front = (1,3,7,13,0,2,8)[i]
        house = Face(x,y,angle)
        ridge = RIDGE[i]
        brick = (brown,red,buff,red,brown,red,buff)[i]
        shake = blue if i in (3,4,5) else tan
        roof = rust if i in (1,4,6) else slate
        lo = e.ground(x,y)+.143
        eave = (101.097,102.494,100.546,102.838,100.915,102.682,101.446)[i]
        split = min(lo+5.963,eave-1.628)
        e.prism(ring,lo-2.306,split,brick)
        e.prism(ring,split,eave-.073,shake)
        hip(e,house,w,l,eave,ridge,w-.736*l,roof,ivory,stone,.461)
        # Asymmetric returns are kept for each hall. The axis of the long
        # roof follows the local envelope, the fenestration follows each return.
        for j in range(len(ring)):
            f,L = edge(ring,j)
            if L<.632:
                continue
            for z,depth,thickness,mat in ((eave-.271,.173,.113,ivory),
                                          (split,.152,.142,ivory),(lo+.164,.108,.296,stone)):
                f.put(cornice,L*.5,.032,z,L,depth,thickness,mat)
            if L<1.578:
                continue
            for k in range(int((eave-split-.228)/.204)):
                f.put(boards,L*.5,.027,split+.181+k*.204,L,.037,.027,shake)
            entry = j==front
            n = max(1,round(L/(3.192 if not entry else 3.733)))
            for k in range(n):
                u = (k+.5)*L/n
                width = min(L/n*.631,1.836)
                if not entry or abs(u-L*.5)>1.92:
                    e.window(f,u-width*.5,u+width*.5,lo+.786,lo+2.411,2,2,mat=ivory)
                e.window(f,u-width*.456,u+width*.456,lo+3.737,lo+5.233,2,2,mat=ivory)
                if eave-lo>8.452:
                    e.window(f,u-width*.429,u+width*.429,lo+6.646,eave-.427,2,mat=ivory)
            if L>4.443:
                e.flash.stem(f.point(.141,.112,lo+.125),f.point(.141,.112,eave-.093),
                             .048,.048,paint,9)
            if not entry:
                continue
            centre = L*.5
            # Main campus pin 1274 records a site entrance on the central
            # walk. The individual residential thresholds are separate.
            mid = f.point(centre,.052,0)
            threshold,z = e.door('house-'+str(i+1),mid.x,mid.y,atan2(f.R[1][0],f.R[0][0]),
                                 colour=dark,glass=False)
            e.window(threshold,-.31,.31,z+1.239,z+2.143,2,2,d=.161,mat=ivory)
            threshold.put(doors,0,.932,z+2.844,3.442,1.924,.172,ivory)
            threshold.put(cornice,0,.932,z+2.953,3.546,2.023,.118,roof)
            for side in (-1,1):
                threshold.put(doors,side*1.299,1.369,z+.453,.496,.496,1.111,brick)
                threshold.put(cornice,side*1.299,1.369,z+1.044,.564,.564,.121,stone)
                threshold.put(doors,side*1.299,1.369,z+1.924,.213,.213,1.771,ivory)
                threshold.put(e.flash,side*.725,.146,z+1.987,.159,.172,.324,e.opal)
            # Entry slabs are laid as narrow flags to follow the site grade.
            for jx in range(3):
                for jy in range(5):
                    a = (jx-1)*.814
                    t = jy*.629
                    pts = []
                    for du,dd in ((-.402,.625),(.402,.625),(.402,.005),(-.402,.005)):
                        px,py = threshold.point(a+du,t+dd,0).xy
                        pts.append((px,py,e.ground(px,py)+.021))
                    court.add(pts,[(0,1,2,3)],stone)
            for side in (-1,1):
                for h in range(max(0,int((L*.5-2.139)/.575))):
                    u = side*(2.154+.575*h)
                    trees.crown(threshold.point(u,.811,z+.361),(.478,.46,.449),green,e.rng,1)
        # Side dormers, projecting timber lintels and short chimney stacks
        # show at both sides of the narrow inter-house gardens.
        for side in (-1,1):
            f = Face(x,y,angle if side>0 else angle+pi)
            d = l*.5-.071
            for j in (-1,1):
                u = j*w*.207
                h = eave+1.878
                f.put(dormer,u,d-2.153,eave+.876,3.68,4.382,2.182,shake)
                f.put(cornice,u,d-2.102,h+.079,4.138,5.193,.106,ivory)
                f.put(cornice,u,d-2.102,h+.218,4.252,5.298,.178,roof)
                e.window(f,u-1.156,u+1.156,eave+.277,h-.146,3,2,d=d+.077,mat=ivory)
        if i in (3,5):
            # Street-facing cross gable, white rakes and inset pale sashes.
            fw = Face(x,y,angle if sin(angle)<0 else angle+pi)
            d = l*.5+.316
            u = 7.474 if i==3 else -6.978
            base = eave-.325
            h = ridge+.084
            a = 4.549
            pts = [fw.point(u+t,v,z) for v in (d,d-7.258) for t,z in
                   ((-a,base),(a,base),(0,h))]
            dormer.add(pts,[(0,1,2),(5,4,3),(0,2,5,3),(2,1,4,5)],shake)
            for side in (-1,1):
                e.span(cornice,fw.point(u+side*(a+.346),d+.094,base-.208),
                       fw.point(u,d+.094,h+.065),.248,.181,ivory)
                e.window(fw,u+side*1.123-.812,u+side*1.123+.812,
                         base+.407,base+1.858,2,2,d=d+.046,mat=ivory)
        if i in (0,1,2,4,6):
            f,L = edge(ring,front)
            u = L*.5
            # A segmental arched dormer above a low porch.
            z = eave+.146
            pts = [f.point(u+2.386*cos(j*pi/16),d,z+1.924*sin(j*pi/16))
                   for d in (.328,-4.63) for j in range(17)]
            dormer.add(pts,[tuple(range(17))],shake)
            for j in range(16):
                e.span(cornice,pts[j],pts[j+1],.223,.193,ivory)
                dormer.add([pts[j],pts[j+17],pts[j+18],pts[j+1]],[(0,1,2,3)],roof)
            e.window(f,u-1.304,u+1.304,z+.114,z+1.27,3,d=.355,mat=ivory)
        u = w*(.265 if north else -.298)
        d = l*.374
        h = ridge+.358
        house.put(chim,u,d,(eave+h)*.5,1.037,1.51,h-eave,brick)
        house.put(chim,u,d,h+.116,1.211,1.68,.261,stone)
        for dh in (.277,.458,.639,.82):
            house.put(chim,u,d,h+dh,1.181,1.65,.054,paint)
        for v in (-.413,.413):
            for a in (-.69,.69):
                house.put(chim,u+v,d+a,h+.542,.046,.046,.658,paint)
    e.stats.update(route_pin=[1274,534.8409,-1261.979],survey_parts=7,ridge_m=RIDGE)
    return e.finish(((VIEWS[0],503.306,-1248.642,(513.94,-1252.737,98.174),21),
                     (VIEWS[1],543.92,-1261.771,(536.985,-1270.389,98.664),19)))
