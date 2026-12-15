"""Acadia streetscape. Low timber wings with separate roof ridges."""
from math import pi

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Panhellenic import hip
from EastEngineering_Berwick import StreetExterior, finishes


MODULE = 'AcadiaStreet'
UID = 'VBL10272'
VIEWS = ('AcadiaRoadNorth','SalalCorner')
CCS1 = (
    ((874.3100,-1282.7191),-0.761749,18.5839,18.5219,[
        (871.7448,-1292.0099),(873.1216,-1293.3229),(874.3170,-1292.0694),(874.9767,-1292.6988),
        (876.8314,-1290.7550),(878.2216,-1292.0809),(886.6805,-1283.2119),(883.6343,-1280.3056),
        (884.3791,-1279.5249),(878.8346,-1274.2370),(877.1164,-1276.0383),(872.0919,-1271.5817),
        (863.1957,-1280.9089),(866.4481,-1284.0109),(864.9434,-1285.5213),(866.1184,-1286.7726),
        (865.6537,-1287.2603),(871.2151,-1292.5652),
    ]),
)
CCS2 = (
    ((792.3623,-1352.3201),1.554230,42.5675,20.3484,[
        (800.8404,-1340.7176),(802.7949,-1336.8053),(791.2028,-1331.0142),(788.2951,-1336.8321),
        (785.7082,-1335.5393),(782.3535,-1342.2555),(784.9257,-1343.5417),(783.7460,-1345.9033),
        (784.4635,-1346.2621),(783.5361,-1348.1191),(785.9790,-1349.3398),(785.5503,-1350.1992),
        (788.0233,-1351.4337),(786.6075,-1354.2666),(785.8193,-1353.8725),(782.3846,-1360.7455),
        (785.0524,-1362.0779),(782.1785,-1367.8300),(793.7883,-1373.6304),(796.6589,-1367.8845),
        (798.9299,-1369.0195),(802.3755,-1362.1217),(800.1354,-1361.0031),(801.4325,-1358.4061),
        (799.2764,-1357.3276),(800.0356,-1355.8082),(793.9782,-1352.7822),(794.7318,-1351.2734),
        (795.5319,-1351.6728),(795.7980,-1351.1404),(797.4341,-1351.9571),(798.2621,-1350.2998),
        (798.9880,-1350.6620),(802.4628,-1343.7072),(801.7439,-1343.3488),(802.6148,-1341.6044),
    ]),
)


def group_shell(a,ring,z,top,roofs,board,fascia,edges,vertical=False):
    e = a.e
    sage = e.paint('Sage accents',(.287,.37,.331),.586,.082)
    brick = e.paint('Oxide red',(.412,.122,.063),.638,.051)
    cream = e.paint('Butter yellow',(.792,.679,.422),.665,.071)
    a.walls(ring,z,top,board,a.frame,a.white,edges,vertical=False)
    for k in range(len(ring)):
        f,L = edge(ring,k)
        if L<.767:
            continue
        if L>2.46:
            f.put(a.sill,L*.5,.097,z+.274,L,.112,.302,brick if vertical else sage)
            f.put(a.trim,L*.5,.149,z+.454,L,.153,.062,a.white)
            f.put(a.trim,L*.5,.182,top-.349,L,.387,.176,fascia)
        elif k%3:
            f.put(a.battens,L*.5,.048,(top+z)*.5,L-.242,.077,top-z-.263,
                  cream if k%2 else sage)
        if vertical and k in edges:
            f.put(a.sill,.332,.114,(top+z)*.5,.304,.216,top-z-.124,brick)
    cupola = e.form('Painted roof monitors')
    for j,(x,y,angle,w,d,h) in enumerate(roofs):
        a.ridge(x,y,angle,w,d,top+.041+.014*j,h,a.slate,fascia)
        # Low white-trimmed ventilating cupola at the ridge.
        f = Face(x,y,angle)
        width = 1.367 if w<19 else 1.581
        f.put(cupola,0,0,h+.138,width,width,.788,a.white)
        for side in range(4):
            g = Face(x,y,angle+side*pi*.5)
            g.put(cupola,0,width*.5,h+.251,width-.188,.093,.516,a.gutter)
            for m in range(5):
                g.put(cupola,0,width*.5+.054,h+.069+.089*m,width-.224,.071,.034,a.frame)
        hip(e,f,width+.235,width+.235,h+.639,h+1.061,.116,a.slate,a.white,a.white,.067)
        # Subtle variation in the hip seams and in the cap over the peak.
        f = Face(x,y,angle)
        for side in (-1,1):
            for k in range(3):
                u = (.159*k-.159)*w
                a.e.span(a.trim,f.point(u,side*(d*.5+.389),top+.082+.014*j),
                         f.point(u,0,h+.024),.044,.038,a.gutter)
    a.e.stats.setdefault('ridge_heights',[]).append([p[-1] for p in roofs])


def build(scene):
    e = Exterior(scene,'Acadia streetscape',MODULE,UID,'CCS1',
                 'UBC CCS1 and CCS2 public exterior. EPSG 32610, NRCan 1 m elevations',finishes('CCS1'))
    e.stats['other_uids'] = ['VBL10273']
    a = StreetExterior(e)
    p = CCS1[0][4]
    group_shell(a,p,98.103,101.283,[(874.292,-1282.302,-.762,17.443,15.216,104.394)],
                a.grey,a.dark,(8,11,15),True)
    # The single tall roof has a short return falling to the west.
    a.gable(873.823,-1282.787,.806,17.728,6.144,101.275,103.441,a.slate,a.dark,a.grey)
    p = CCS2[0][4]
    group_shell(a,p,97.087,100.106,[(792.733,-1342.731,1.108,18.771,15.271,103.152),
                                     (792.064,-1361.89,1.107,19.026,15.619,103.51)],
                a.pale,a.cedar,(1,4,14,17,20),True)
    a.gable(792.297,-1352.194,-.463,12.039,4.931,100.172,101.433,a.slate,a.dark,a.pale)
    return e.finish(((VIEWS[0],856.66,-1287.854,(868.395,-1281.577,100.736),25),
                     (VIEWS[1],777.461,-1377.481,(788.07,-1367.07,99.886),24)))
