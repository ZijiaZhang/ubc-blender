"""The Regency and Wyndham Hall. West-facing curtain wall and Y-shaped court."""
from math import atan2, ceil, cos, pi, sin

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Panhellenic import hip
from EastEngineering_Stratford import Hampton, finishes


MODULE = 'RegencyMall'
UID = 'VBL10287'
VIEWS = ('RegencyFront','WyndhamHall')
REGENCY = (
    ((900.5151,-1522.5975),-0.044722,32.3986,25.4384,[
        (916.1295,-1536.0282),(917.2663,-1510.6152),(885.2957,-1509.1844),(885.0881,-1513.8456),
        (884.6922,-1513.8276),(884.4822,-1518.5147),(885.9070,-1518.6063),(885.7793,-1521.2577),
        (884.3607,-1521.2418),(883.9444,-1530.5363),(884.5321,-1530.5622),(884.3577,-1534.4686),
        (887.1572,-1534.5947),(887.1750,-1534.1885),(910.2246,-1535.2204),(910.2003,-1535.7624),
    ]),
)
WYNDHAM = (
    ((827.4216,-1459.9692),1.552481,58.1104,51.9800,[
        (847.4763,-1433.1469),(846.3369,-1431.2556),(844.1560,-1432.5715),(843.6932,-1431.7821),
        (833.4626,-1437.7870),(833.5517,-1438.6759),(824.8337,-1438.6153),(825.1026,-1437.8326),
        (813.7126,-1431.2781),(813.0367,-1432.4533),(809.7914,-1430.5862),(809.1459,-1431.7085),
        (807.6320,-1430.8367),(805.0068,-1435.3971),(806.7403,-1436.3947),(805.7553,-1438.1067),
        (804.9946,-1437.6693),(801.7318,-1443.3392),(803.5399,-1444.3799),(802.4450,-1446.2814),
        (805.0434,-1447.7763),(804.4597,-1448.7910),(805.4378,-1449.3541),(804.8064,-1450.4522),
        (809.1105,-1452.9288),(809.6460,-1451.9983),(815.5545,-1455.3981),(816.3108,-1454.8704),
        (820.5529,-1462.3414),(819.7958,-1462.8981),(819.7412,-1469.0292),(818.6592,-1469.0021),
        (818.6445,-1469.5730),(817.5000,-1469.5443),(817.3816,-1474.2891),(818.5927,-1474.3203),
        (818.5752,-1475.0348),(819.7792,-1475.0645),(819.7343,-1476.8742),(818.8997,-1476.8529),
        (818.8569,-1478.5607),(816.8965,-1478.5116),(816.8650,-1484.2114),(819.3517,-1484.2737),
        (819.3084,-1485.9824),(819.6057,-1485.9899),(819.5439,-1488.4747),(821.3577,-1488.5206),
        (821.3486,-1488.8657),(829.2511,-1489.0628),(829.3059,-1486.8766),(837.5957,-1486.9779),
        (837.6288,-1483.3434),(839.2396,-1483.3833),(839.3201,-1476.6482),(838.6796,-1476.6321),
        (838.7799,-1472.6434),(839.4134,-1472.6864),(839.5117,-1463.0557),(838.6881,-1462.5407),
        (842.6651,-1455.7171),(843.3519,-1456.1038),(851.7179,-1451.2908),(851.3541,-1450.7137),
        (853.1740,-1449.7662),(852.5158,-1448.6460),(853.6350,-1448.0066),(849.6265,-1441.3167),
        (852.1573,-1439.8864),(848.1327,-1432.7726),
    ]),
)


def build(scene):
    e = Exterior(scene,'Regency and Wyndham Hall',MODULE,UID,'REGE',
                 'REGE VBL10287, WYND VBL10293. NRCan HRDEM. VADA and Pixilink views',finishes('REGE'))
    e.stats['other_uids'] = ['VBL10293']
    a = Hampton(e)
    glass = e.paint('Glacier blue',(.417,.51,.603),.198,.506)
    putty = e.paint('Window fins',(.633,.646,.644),.396,.374)
    skylight = e.form('Skylight glazing')
    ribs = e.form('Exterior columns')
    rail = e.form('Corner balcony rails')
    (x,y),ang,w,l,p = REGENCY[0]
    z,top = 94.233,144.876
    h = (top-z-3.416)/17
    # The route ends just beyond the inset central strip of the west wall.
    # Upper floors carry two glass banks, the wider one nearest the south.
    e.prism(p,z-2.726,top,a.grey)
    for i in range(len(p)):
        f,L = edge(p,i)
        if i==6:
            for j in range(17):
                v = z+3.416+j*h
                e.window(f,.204,L-.203,v+.156,v+h-.177,2,mat=putty)
                a.rail(f,L*.5,v,L-.082,1.674,e.alloy)
            continue
        if L<2.331:
            continue
        n = max(1,round(L/3.937))
        for k in range(n):
            left = L*k/n
            right = L*(k+1)/n
            c = (left+right)*.5
            corner = i in (1,13) and k in (0,n-1)
            if i!=8:
                e.window(f,left+.123,right-.123,z+.217,z+3.011,2,mat=putty)
            else:
                e.window(f,left+.104,right-.104,z+.13,z+3.041,3,mat=e.alloy)
            for j in range(17):
                v = z+3.416+j*h
                e.window(f,left+.084,right-.084,v+.13,v+h-.555,3,mat=putty)
                f.put(a.bays,c,.073,v+h-.26,right-left-.027,.149,.571,glass)
                f.put(a.trim,c,.184,v+h-.021,right-left,.12,.081,putty)
                if (j+2*k)%6==2:
                    f.put(a.bays,left+.516,.187,v+1.724,.793,.057,.056,e.alloy)
                if corner:
                    a.rail(f,c,v,right-left-.032,1.981,a.metal)
            f.put(ribs,left+.019,.139,(z+top)*.5,.141,.286,top-z,putty)
    west = Face(884.478,-1519.889,ang-pi*.5)
    for side in (-1,1):
        west.put(ribs,side*1.481,.223,(top+z)*.5,.157,.373,top-z+.711,a.cream)
    # Glazed canopy stands out from the recessed pair of mullions.
    ff,base = e.door(643,883.9686,-1520.5285,ang-pi*.5,z=z,colour=putty)
    ff.put(e.body,-.581,-.978,z+1.51,2.612,1.943,3.043,glass)
    e.window(ff,-1.831,-.625,z+.117,z+2.879,2,mat=putty,clear=True)
    ff.put(a.soffits,0,2.448,base+3.098,7.552,4.941,.201,a.stone)
    ff.put(skylight,0,2.389,base+3.213,7.387,4.662,.067,glass)
    for j in range(8):
        ff.put(ribs,j-3.5,2.526,base+3.271,.077,4.844,.117,e.alloy)
    for u in (-3.117,0,3.117):
        g = ff.point(u,4.514,0)
        if u:
            a.soffits.stem((g.x,g.y,e.ground(*g.xy)-.139),(g.x,g.y,base+3.147),.188,.188,a.cream,14)
            a.bed(ff,u*1.831,5.145,3.281,.327)
    e.letters(ff,'5639',0,4.971,base+3.086,.781,a.bronze)
    # H-shaped upper service core and projecting pergola at the roof edge.
    roof = Face(x,y,ang)
    for u in (-5.414,5.414):
        roof.put(a.plant,u,-1.477,147.006,4.937,13.683,4.348,a.white)
        roof.put(a.plant,u,-1.477,149.218,5.181,13.896,.182,e.zinc)
    roof.put(a.plant,0,-.816,147.241,7.836,7.951,4.843,a.cream)
    roof.put(a.plant,-4.865,-1.882,148.579,6.176,7.558,7.239,a.white)
    roof.put(a.plant,-4.865,-1.882,152.203,6.454,7.801,.166,e.slate)
    for u,d in ((-5.423,-6.814),(.246,-3.27),(5.392,-5.691)):
        roof.put(a.plant,u,d,149.926,1.799,1.838,1.433,a.white)
    for side in (-1,1):
        roof.put(a.trim,side*14.708,0,146.484,.296,22.749,.263,e.slate)
        for k in range(7):
            roof.put(a.trim,side*14.708,k*3.641-10.923,145.694,.15,.15,1.641,e.slate)

    # Wyndham Hall. Its angled wings meet above a sheltered court.
    p = WYNDHAM[0][4]
    z,h = 95.409,3.108
    top = z+h*4
    front,L = edge(p,59)
    inset = [tuple(front.point(u,d,0).xy) for u,d in
             ((1.621,0),(1.621,-4.148),(L-1.61,-4.148),(L-1.61,0))]
    e.prism(p[:60]+inset+p[60:],92.113,z+h,a.chestnut)
    e.prism(p,z+h,top,a.taupe)
    a.facade(p,z,h,4,a.stone,a.metal,excluded=(59,))
    for j in range(1,4):
        v = z+j*h
        e.window(front,1.739,L-1.739,v+.184,v+h-.371,4,mat=putty)
        a.rail(front,L*.5,v,L-3.293,.785)
        front.put(ribs,L*.5,.377,v+h*.5,.227,.796,h,a.cream)
        for side in (-1,1):
            u = L*.5+side*(L*.5-.793)
            e.window(front,u-.535,u+.535,v+.763,v+h-.435,2,mat=putty)
    # The GIS point marks the sheltered entrance. Leave an open approach
    # through the columns and terminate the passage at the glazed lobby.
    f = Face(841.3172,-1458.2061,atan2(front.R[1][0],front.R[0][0]))
    end = front.point(L*.5,-4.119,z)
    door,_ = e.door(405,end.x,end.y,atan2(front.R[1][0],front.R[0][0]),z=z,colour=putty)
    for side in (-1,1):
        u = side*1.368
        e.window(door,u-.688,u+.688,z+.271,z+2.674,2,mat=putty)
    for u,d,w,l in ((-2.764,2.607,2.318,5.393),(2.764,2.607,2.318,5.393),
                    (0,.555,3.258,1.209),(0,4.562,3.258,1.533)):
        f.put(a.soffits,u,d,z+3.031,w,l,.249,a.stone)
        f.put(a.trim,u,d,z+3.221,w+.076,l+.076,.122,a.cream)
    f.put(skylight,0,2.452,z+3.063,3.24,2.669,.118,a.laminated)
    for u in (-2.599,2.599):
        a.bed(f,u*1.71,4.08,2.759,.394)
        p0 = f.point(u,4.294,0)
        low = e.ground(*p0.xy)
        f.put(a.soffits,u,4.294,low+.382,.939,.939,.986,a.chestnut)
        f.put(a.trim,u,4.294,low+.918,.992,.992,.113,a.cream)
        a.soffits.stem((p0.x,p0.y,low+.971),(p0.x,p0.y,z+2.971),.174,.174,a.cream,16)
        for j in range(7):
            t = j*2*pi/7
            e.span(ribs,(p0.x,p0.y,z+2.466),(p0.x+.409*cos(t),p0.y+.409*sin(t),z+2.929),
                   .063,.067,a.cream)
    a.pediment(front,L*.5,.212,top,L+2.61,6.034,3.221,a.taupe)
    for x,y,r,w,d in ((828.347,-1471.79,pi*.5,34.237,22.125),
                       (818.073,-1446.783,-.527,29.062,20.288),
                       (839.429,-1446.283,.528,29.574,20.702)):
        roof = Face(x,y,r)
        hip(e,roof,w,d,top+.018,111.171,w-9.108,a.taupe,a.cream,a.stone)
        roof.put(a.plant,0,0,111.122,w-8.275,2.687,.442,a.roof)
        for side in (-1,1):
            roof.put(a.plant,side*w*.24,1.527,110.209,1.128,.948,2.664,a.taupe)
            roof.put(a.plant,side*w*.24,1.527,111.602,1.234,1.066,.181,a.cream)
    e.stats.update(surveyed_approaches={'643':[883.9686,-1520.5285],'405':[841.3172,-1458.2061]})
    return e.finish(((VIEWS[0],863.709,-1515.566,(889.541,-1520.16,113.012),17),
                     (VIEWS[1],847.723,-1463.657,(838.762,-1456.826,99.358),19)))
