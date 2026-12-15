"""Pulp and Paper Centre on the corner of Agronomy and East Mall."""
from math import ceil, pi

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Dempster import Approach


MODULE = 'PaperMall'
UID = 'VBL10045'
VIEWS = ('PaperEast','PaperSouth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PAPC | Fair face concrete': (CAST,[1.548,1.511,1.473]),
    'PAPC | Concrete in shade': (CAST,[1.012,1.016,.997]),
    'PAPC | Sand cast soffits': (CAST,[1.226,1.224,1.195]),
    'PAPC | Yard paving': (CAST,[1.154,1.123,1.097]),
    'PAPC | Rose modular pavers': (CAST,[1.197,.632,.48]),
    'PAPC | Red ochre pavers': (CAST,[.885,.437,.303]),
    'PAPC | Ballast': (CAST,[.752,.728,.713]),
}
PARTS = (
    ((78.7011,-790.3360),0.001206,56.6851,29.8133,[
        (103.8837,-783.6003),(103.8907,-775.4095),(60.8936,-775.4508),(60.8931,-781.1960),
        (50.3475,-781.2023),(50.4037,-805.2234),(64.7564,-805.2594),(64.7441,-803.9108),
        (68.5853,-803.9093),(69.8862,-805.1300),(105.1408,-805.0798),(105.1413,-798.3661),
        (107.0534,-798.3793),(107.0390,-786.4678),(102.7852,-786.4650),(102.7842,-783.5991),
    ]),
)


def build(scene):
    e = Exterior(scene,'Pulp and Paper Centre',MODULE,UID,'PAPC',
                 'VBL10045, survey, HRDEM, UBC BioProducts Institute and PPC exterior, July 2022',SCANS)
    a = Approach(e)
    cast,darker,soffit,paving,clay,paver,gravel = e.scans
    red = e.paint('Enamel carmine',(.335,.014,.022),.306,.317)
    trim = e.paint('Burgundy trim',(.218,.012,.021),.395,.312)
    blue = e.paint('High windows',(.154,.221,.215),.237,.53)
    bronze = e.paint('Brown address rails',(.127,.043,.027),.411,.269)
    dirt = e.paint('Formwork traces',(.204,.207,.194),.724,.053)
    rolling = e.paint('Roller door',(.286,.291,.283),.554,.329)
    caps = e.form('Painted roof caps')
    screens = e.form('Plant enclosures')
    blades = e.form('Deep concrete fins')
    panels = e.form('Cast panel joints')
    soffits = e.form('Entrance soffits')
    upper = e.form('Continuous spandrels')
    frames = e.form('Painted steel')
    forecourt = e.form('Clay pavers')
    p = PARTS[0][4]
    # At ground level the east edge turns back under the window band. The
    # south and east doors are at surveyed setbacks inside the outer line.
    base = p[:6]+[(56.32,-805.236),(56.321,-805.641),(58.051,-805.641),
                  (58.051,-805.247),(63.462,-805.254),(63.462,-802.758),
                  (64.642,-802.759),(64.64,-805.257)]+p[6:8]+[
                  (65.411,-803.911),(65.412,-801.151),(68.504,-801.151)]+p[8:10]+[
                  (94.211,-805.098),(94.211,-803.955),(95.979,-803.953),
                  (95.98,-805.105)]+p[10:12]+[(107.045,-798.365),(107.049,-791.014),
                  (102.291,-791.014),(102.297,-782.456),(103.884,-782.456)]
    e.prism(base,93.114,100.408,cast)
    # Above the glass lobby, set glass behind the outer concrete frames. The
    # long low roofs do not continue up through the two-storey office bar.
    high = [(104.391,-786.492),(94.891,-786.494),(94.887,-781.207),
            (50.37,-781.207),(50.409,-805.223),(64.727,-805.258),
            (64.731,-798.867),(104.37,-798.36)]
    e.prism(high,100.408,109.272,cast)
    plant = [(95.117,-781.712),(55.384,-781.681),(55.396,-792.459),
             (60.831,-792.454),(60.837,-796.494),(69.494,-796.494),
             (69.488,-792.486),(95.126,-792.516)]
    e.prism(plant,109.272,113.622,darker)
    for ring,z in ((p,100.408),(high,109.272),(plant,113.622)):
        for i in range(len(ring)):
            f,L = edge(ring,i)
            if ring is p and i not in (0,1,2,9,10,11,13,14,15):
                continue
            f.put(caps,L*.5,.025,z-.016,L+.049,.186,.196,red)
            f.put(caps,L*.5,.026,z+.103,L+.059,.207,.073,trim)
    # Formwork pattern is split into full panels and shallow circular tie
    # holes. Faces use the local survey tangent so returns stay registered.
    def formwork(f,start,end,z0,z1,bays,rows,depth=.034,holes=True):
        dx = (end-start)/bays
        h = (z1-z0)/rows
        for j in range(rows+1):
            z = z0+h*j
            f.put(panels,(start+end)*.5,depth,z,end-start,.026,.019,dirt)
        for i in range(bays+1):
            u = start+i*dx
            f.put(panels,u,depth,(z0+z1)*.5,.014,.024,z1-z0,dirt)
            if i==bays or not holes:
                continue
            for j in range(rows):
                for a0,b0 in ((.178,.226),(.831,.774)):
                    x,y = u+dx*a0,z0+h*(b0+j)
                    panels.stem(f.point(x,depth-.015,y),f.point(x,depth+.006,y),.017,.019,dirt,7)

    east = Face(104.382,-798.357,pi*.5-.0012)
    # The two staggered banks have five twin windows, each behind a sloping
    # sill and full depth vertical fins. Use the reveal to cast real shadows.
    for j in range(2):
        bottom = 100.417+4.379*j
        lo,hi = bottom+1.098,bottom+3.238
        pitch = 11.872/5
        east.put(soffits,5.934,1.286,bottom+.037,11.879,2.655,.186,soffit)
        east.put(upper,5.934,1.326,bottom+.566,11.88,2.678,1.121,cast)
        east.put(upper,5.934,1.326,hi+.586,11.88,2.678,1.207,cast)
        formwork(east,0,11.872,bottom,lo,5,1,2.671)
        formwork(east,0,11.872,hi,bottom+4.373,5,1,2.671)
        for k in range(6):
            u = pitch*k
            # Trapezoidal fins extend towards the pedestrian path.
            pts = [east.point(u+s*.097,t,h) for s in (-1,1) for t,h in
                   ((.058,lo-.277),(1.082,lo-.277),(2.651,hi+.071),(.058,hi+.071))]
            blades.add(pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],darker)
            if k==5:
                continue
            v = u+.5*pitch
            east.put(blades,v,.519,(lo+hi)*.5,pitch-.168,1.046,hi-lo,darker)
            e.window(east,u+.133,u+pitch-.133,lo+.117,hi-.117,2,d=1.082,mat=red)
            east.put(frames,v,1.231,lo+.776,pitch-.248,.163,.078,red)
            east.put(blades,v,1.221,lo+.039,pitch-.111,.577,.102,cast)
    east.put(caps,5.936,1.329,109.262,12.049,2.814,.129,red)
    # Street-level corner glazing. The plinth returns into the entrance.
    east.put(soffits,5.936,1.326,100.279,12.024,2.727,.221,soffit)
    f,z = e.door(443,102.2967,-787.8103,pi*.5,count=2,colour=red,width=1.082,z=96.138)
    for low,high0 in ((-3.049,-1.182),(1.174,5.237)):
        e.window(f,low,high0,z+.116,z+2.467,2 if low<0 else 4,mat=red,clear=True)
    e.window(f,-3.049,5.237,z+2.551,100.131,7,mat=red,clear=True)
    for s in (-1,1):
        f.put(e.signs,.552*s,.246,z+.769,.683,.029,.348,e.white)
        for j in range(3):
            f.put(e.signs,.552*s,.265,z+.711+.043*j,.442,.017,.01,trim)
    g = Face(107.047,-798.374,pi*.5)
    e.window(g,.156,7.226,96.873,99.245,5,mat=red,clear=True)
    g.put(frames,3.691,.157,97.671,7.071,.137,.087,red)
    e.window(Face(107.049,-791.014,pi),.126,4.526,96.879,99.224,3,mat=red,clear=True)
    # Tall glazed return immediately north of the sheltered opening.
    f0 = Face(103.885,-786.433,pi*.5)
    f0.put(upper,2.018,-.768,103.588,4.08,1.651,6.358,darker)
    e.window(f0,.047,3.905,100.421,106.442,4,4,d=.089,mat=red)
    e.window(Face(103.883,-782.457,pi),.039,1.543,96.379,106.435,2,6,mat=red)
    position = (106.449,-787.234)
    foot = e.ground(*position)
    e.body.stem((*position,foot-.162),(*position,100.344),.238,.238,cast,20)
    frames.stem((*position,foot),(*position,foot+.052),.442,.442,soffit,20)
    east.put(e.signs,10.177,2.743,100.918,3.104,.089,.264,bronze)
    east.put(e.signs,10.177,2.743,100.608,2.253,.089,.234,bronze)
    e.letters(east,'Pulp and Paper Centre',10.177,2.799,100.918,2.79)
    e.letters(east,'2385 East Mall',10.177,2.799,100.606,1.914)
    # East Mall pavers in running bond, fitted to the survey surface.
    for j in range(42):
        y = -790.913+j*.198
        for k in range(21):
            x = 102.498+k*.38-(.19 if j%2 else 0)
            if x<102.329 or x>110.3:
                continue
            h = e.ground(x,y)
            forecourt.box((x,y,h-.023),(.375,.193,.087),e.rng.choice((clay,clay,clay,paver)))
    a.directory(Face(109.147,-782.711,pi*.5-.064),('Pulp and Paper','Centre'),'2385 East Mall',1.765)
    a.bed(Face(104.283,-781.724,pi*.5),.188,4.231,.789)
    a.hoops(Face(108.173,-790.566,pi*.5),.018,0,3,.768)

    # Low south and north wings return against the taller research bar.
    f = Face(69.894,-805.129,.00141)
    for lo,hi,L in ((.206,22.935,7),(26.403,35.014,3)):
        formwork(f,lo,hi,96.343,100.237,L,3)
    e.door(1103,95.1027,-803.9585,.00141,colour=red,glass=False)
    e.door(1104,63.4654,-804.7932,pi*.5,colour=red,glass=False)
    e.door(1105,57.2464,-805.645,0,colour=red,glass=False)
    e.door(150,67.2346,-801.1496,0,colour=trim,glass=False)
    f = Face(105.14,-805.079,pi*.5)
    formwork(f,.074,6.654,96.212,100.273,3,3)
    # The tall loading bay is tucked into the southwest return alongside
    # the narrow metal door. Each slat carries its own narrow bevel line.
    f = Face(50.406,-805.223,-.00254)
    f.put(e.doors,3.081,.098,97.658,4.61,.194,5.013,rolling)
    for j in range(52):
        f.put(frames,3.081,.201,95.203+j*.096,4.397,.047,.026,e.zinc)
    for u in (.829,5.351):
        f.put(frames,u,.183,97.726,.187,.267,5.178,red)
        f.put(blades,u,.183,103.117,.299,.283,5.424,cast)
    for u in (.606,6.367):
        f.put(e.flash,u,.167,100.133,.317,.322,.189,e.opal)
    formwork(f,.039,14.207,100.531,109.183,5,6)
    e.window(f,.793,5.07,105.287,106.614,4,mat=red)
    for j in range(3):
        f.put(caps,2.93,.217,105.167+.035*j,4.707,.303,.073,e.zinc)
    g = Face(64.745,-798.888,pi*.5)
    for j in range(2):
        e.window(g,-5.611,-.414,101.409+j*4.081,103.665+j*4.081,5,2,mat=red)
    # The west strip alongside Dempster stays clear. No curb projects into
    # its two-metre passage beyond the footprint of planting bed 3357.
    f,L = edge(p,4)
    formwork(f,.161,L-.163,95.299,109.126,8,9,holes=False)
    for j in range(3):
        e.window(f,2.268,13.236,95.819+j*4.446,98.217+j*4.446,8,2,mat=red)
    e.door(1132,52.3379,-781.2526,pi,colour=red,glass=False)
    e.door(1133,60.929,-779.7728,-pi*.5,colour=red,glass=False)
    f = Face(103.889,-775.409,pi+.00096)
    for j in range(6):
        mid = 3.569+j*7.107
        e.window(f,mid-2.786,mid+2.786,97.224,98.997,4,mat=red)
        f.put(e.frames,mid,.178,98.527,5.603,.114,.079,red)
        f.put(blades,mid+3.341,.12,98.173,.282,.293,4.251,cast)
    f = Face(94.887,-781.207,pi)
    formwork(f,.157,44.256,100.578,109.129,12,5,holes=False)
    # North mechanical wall with a long inset upper louvre bank.
    f = Face(95.109,-781.712,pi-.00078)
    for j in range(8):
        u = 2.562+j*4.94
        e.grille(f,u,111.586,3.841,2.638,21)
        f.put(frames,u,.206,110.186,4.026,.397,.132,red)
    f = Face(64.731,-798.868,.01276)
    for j in range(2):
        z = 101.308+j*4.22
        for k in range(8):
            x = 2.446+k*4.919
            e.window(f,x-1.978,x+1.977,z,z+2.302,3,2,mat=red)
            f.put(blades,x+2.199,.154,z+.908,.254,.326,4.107,cast)
    # Low parapets and roof service equipment on the stepped volumes.
    for x,y,w,d in ((79.171,-802.097,17.843,4.344),(81.84,-778.11,36.114,4.992)):
        screens.box((x,y,100.411),(w,d,.023),gravel)
    for i in range(9):
        x = 58.478+4.276*i
        y = -786.42+(.718 if i%2 else -.644)
        screens.box((x,y,113.918),(1.574,2.181,.628),e.zinc)
        screens.box((x,y,114.277),(1.671,2.25,.116),e.alloy)
        for dy in (-.523,.523):
            screens.stem((x,y+dy,114.331),(x,y+dy,114.438),.418,.421,e.steel,16)
            for k in range(4):
                screens.box((x-.26+k*.171,y+dy,114.449),(.056,.679,.031),e.alloy)
    for x,y in ((60.93,-791.135),(66.234,-785.887),(74.079,-785.551),
                (80.744,-789.013),(87.339,-787.889)):
        screens.stem((x,y,113.605),(x,y,114.815),.228,.211,e.zinc,14)
        screens.stem((x,y,114.793),(x,y,114.98),.311,.338,e.alloy,14)
    a.bed(Face(70.362,-805.124,0),.493,10.741,.94)
    a.bed(Face(83.273,-805.101,0),.317,8.641,.862,True)
    a.bed(Face(96.368,-805.081,0),.411,8.426,1.647)
    a.bed(Face(88.99,-775.394,pi),1.381,15.483,.854)
    e.pavement(50.454,58.58,-812.476,-805.692,paving,1.477)
    e.pavement(64.831,69.868,-812.535,-805.06,paving,1.231)
    e.stats.update(hoops=a.count,roof_steps=[100.408,109.272,113.622],
                   surveyed_return_1133=[61.184,-779.7728])
    return e.finish(((VIEWS[0],119.274,-793.181,(105.631,-788.866,101.345),21),
                     (VIEWS[1],46.123,-818.761,(61.428,-804.112,101.312),24)))
