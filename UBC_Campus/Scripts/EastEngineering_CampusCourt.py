"""Donald Rix return, McGavin entrance and connecting lane."""
from math import cos, pi, sin

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_McGavin import RIX, GMCG
from EastEngineering_Streetside import Streetside

MODULE = 'CampusCourt'
VIEWS = ('RixReturn','McGavinCourt')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'RIXX | Buff reveal': (CAST,[1.651,1.612,1.49]),
    'RIXX | Old precast': (CAST,[1.291,1.249,1.176]),
    'RIXX | Paving joint': (CAST,[.767,.738,.686]),
    'RIXX | Lane flags': (CAST,[1.22,1.257,1.227]),
}


def _gusset(e,f,u,paint):
    # Build both cheeks, each round opening and the inner cut surface.
    # A lower rail in v025 already follows the taper from 98.664 to 99.235.
    plate = e.form('Perforated red canopy supports')
    top = 99.261
    def base(d):
        return 98.726+(d-.171)*.25423
    for i in range(5):
        a = .182+i*.318
        b = a+.318
        x = .5*(a+b)
        h = .5*(base(x)+top)
        radius = min(.117,(top-base(b))*.325)
        pts = []
        for side in (-1,1):
            for k in range(16):
                v = k%4/4
                left,right = a+v*(b-a),b-v*(b-a)
                d,z = ((left,base(left)),(b,base(b)+v*(top-base(b))),
                       (right,top),(a,top-v*(top-base(a))))[k//4]
                pts.append(f.point(u+side*.031,d,z))
            for k in range(16):
                angle = -3*pi/4+k*pi/8
                pts.append(f.point(u+side*.031,x+radius*cos(angle),h+radius*sin(angle)))
        faces = []
        for k in range(16):
            q = (k+1)%16
            faces.extend(((k,q,q+16,k+16),(32+k,48+k,48+q,32+q),
                          (k+16,q+16,q+48,k+48)))
            if (k//4==1 and i<4) or (k//4==3 and i>0):
                continue
            faces.append((k,k+32,q+32,q))
        plate.add(pts,faces,paint)
    e.span(plate,f.point(u,.137,99.225),f.point(u,2.443,99.225),.214,.072,paint)
    f.put(plate,u,.122,98.949,.242,.102,.688,paint)
    for z in (98.757,99.173):
        for side in (-1,1):
            plate.stem(f.point(u+.084*side,.168,z),f.point(u+.084*side,.193,z),.019,.019,e.zinc,6)


def _rix(e,s):
    buff,cast,joint,walk = e.scans
    paint = e.paint('Canopy scarlet',(.591,.034,.012),.434,.316)
    older = e.paint('Deep red folds',(.347,.018,.008),.463,.328)
    yellow = e.paint('Flaked yellow',(.632,.351,.024),.548,.211)
    f,L = edge(RIX,1)
    tubes = e.form('Eaves and underside lighting')
    for u in (6.013,9.11,12.23,15.418,18.449):
        _gusset(e,f,u,paint)
    f.put(tubes,12.191,2.524,99.287,12.918,.048,.203,paint)
    f.put(tubes,12.191,2.56,99.37,12.95,.038,.039,older)
    for j in range(4):
        u = 7.538+j*3.104
        f.put(tubes,u,1.584,99.224,1.176,.163,.074,e.steel)
        f.put(tubes,u,1.584,99.183,1.094,.134,.04,e.opal)
        for i in range(8):
            f.put(tubes,u+.39*(i-3.5),1.268,99.246,.029,2.428,.033,older)
    for x in (181.626,185.791,188.772):
        y = -751.247
        z = e.ground(x,y)
        for dz,r,h,mat in ((.051,.179,.101,cast),(.109,.129,.057,e.steel),
                            (.78,.103,.05,e.white),(.963,.103,.026,yellow),(1.017,.094,.02,e.steel)):
            s.metal.stem((x,y,z+dz),(x,y,z+dz+h),r,r,mat,14)
    for x,y in ((203.02,-753.12),(203.028,-762.881),(197.252,-753.047)):
        z = e.ground(x,y)
        for dz,r,h,m in ((-.05,.162,.176,cast),(.126,.138,.056,older),(.182,.094,.112,paint)):
            tubes.stem((x,y,z+dz),(x,y,z+dz+h),r,r,m,16)
        tubes.box((x,y,99.29),(.32,.303,.086),paint)
    for x,y in ((198.562,-754.237),(201.37,-754.241),(202.294,-757.796),(202.293,-761.59)):
        tubes.stem((x,y,99.214),(x,y,99.312),.177,.177,older,16)
        tubes.stem((x,y,99.202),(x,y,99.217),.129,.129,e.opal,16)
    # July 2022 south view. Reuse the previous single glass door and
    # fill its irregular side panels inside the first structural bay.
    south = Face(190.4435,-806.116,0.)
    z = e.ground(190.4435,-806.116)+.019
    for left,right,n in ((-1.393,-.616,1),(.617,4.165,2)):
        e.window(south,left,right,z+.124,z+2.438,n,d=.122,mat=e.alloy,clear=True)
    e.window(south,-1.396,4.165,z+2.522,z+3.737,
             (-.593,.59,2.377),d=.121,mat=e.alloy,clear=True)
    # Red metal channels flank the glazing with paired diagonal stays.
    w = 5.969
    front = e.form('South red canopy',True)
    glass = e.use('Arrival | Laminated glass')
    for i in range(7):
        u = -1.587+i*w/6
        south.put(front,u,1.053,z+3.184,.073,2.118,.157,paint)
        if i<6:
            south.put(front,u+w/12,1.051,z+3.203,w/6-.061,2.017,.028,glass)
        if i in (0,6):
            tubes.stem(south.point(u,.172,z+4.296),south.point(u,1.939,z+3.246),.021,.021,s.pewter,9)
            south.put(tubes,u,.184,z+4.289,.145,.174,.181,paint)
    south.put(front,1.397,2.091,z+3.177,w+.117,.108,.163,paint)
    south.put(tubes,1.397,.116,z+3.156,w+.119,.162,.231,older)
    for u in (-.607,2.98):
        south.put(tubes,u,.762,z+3.078,.124,.643,.081,e.opal)
    mat = e.form('Dark entrance pavers')
    for j in range(11):
        for i in range(20):
            x = 189.173+i*.254+(j%2)*.127
            y = -806.409-j*.143
            p = [(x+dx,y+dy,e.ground(x+dx,y+dy)+.031)
                 for dx,dy in ((-.123,-.068),(.123,-.068),(.123,.068),(-.123,.068))]
            mat.add(p,[(0,1,2,3)],joint if e.rng.random()<.73 else s.brown)
    from EastEngineering_Dempster import Approach
    a = Approach(e)
    a.hoops(south,7.846,1.052,10,.56)
    e.stats['south_hoops'] = a.count
    e.pavement(177.615,189.012,-808.452,-806.437,walk)
    e.pavement(191.901,201.255,-808.449,-806.227,walk)
    e.pavement(171.219,177.872,-761.578,-752.109,walk,1.551)
    e.pavement(174.065,176.809,-806.327,-761.597,walk,1.59)
    s.channel((178.394,-808.18),(188.773,-808.18))
    s.channel((175.121,-766.451),(175.121,-755.12))
    s.channel((178.517,-751.683),(191.434,-751.683))
    # The driveway is jointed across three long strips. The rows of
    # parking bays touch the left verge where it widens toward McGavin.
    for start,stop,w in ((-781.716,-770.52,5.967),(-799.503,-786.436,8.749)):
        pitch = w/3
        for j in range(3):
            e.pavement(173.868-(j+1)*pitch,173.861-j*pitch,start,stop,walk,3.887)
    for y in (-799.345,-793.144,-786.943):
        e.span(s.edges,(165.253,y,e.ground(165.253,y)+.037),
               (167.493,y,e.ground(167.493,y)+.037),.077,.013,e.white)
    for j in range(8):
        y = -798.916+j*1.537
        e.span(s.edges,(167.453,y,e.ground(167.453,y)+.031),
               (167.453,y+.777,e.ground(167.453,y+.777)+.031),.067,.013,e.white)
    # Round riser terminations where projections meet the west path.
    for i in range(4,29,4):
        f,L = edge(RIX,i)
        x,y = f.point(L*.5,-.157,0.).xy
        z = e.ground(x,y)
        s.metal.stem((x,y,z-.056),(x,y,z+.216),.476,.464,cast,22)
        for k in range(3):
            h = z+.242+k*.918
            s.metal.stem((x,y,h),(x,y,h+.032),.424,.424,e.zinc,22)
    e.stats['bracket_perforations'] = 25


def _mcgavin(e,s):
    buff,cast,joint,walk = e.scans
    f = Face(138.901,-794.913,-pi/2)
    z = e.ground(138.901,-794.913)+.019
    frame = e.form('Glazed canopy connections')
    for i in range(7):
        u = (i/6-.5)*3.823
        f.put(frame,u,.118,z+3.983,.164,.144,.25,e.alloy)
        f.put(frame,u,2.464,z+2.776,.119,.243,.214,e.zinc)
        e.span(frame,f.point(u,.123,z+4.098),f.point(u,2.44,z+2.916),.057,.031,e.alum)
        for d in (.281,.626,1.416,2.219):
            h = z+4.128-(d-.098)*1.2/2.379
            frame.stem(f.point(u,d,h-.037),f.point(u,d,h+.007),.024,.024,e.alloy,8)
    for side in (-1,1):
        u = 1.906*side
        e.span(frame,f.point(u,.235,z+2.453),f.point(u,1.519,z+3.281),.044,.073,e.zinc)
        f.put(frame,u,.166,z+2.414,.183,.187,.241,e.alloy)
        f.put(frame,u*.59,.61,z+3.644,.139,.318,.079,e.zinc)
        f.put(frame,u*.59,.61,z+3.593,.11,.289,.041,e.opal)
    f.put(frame,0.,2.579,z+2.839,4.031,.093,.148,e.alloy)
    f.put(frame,0.,2.595,z+2.915,3.937,.056,.018,e.steel)
    e.pavement(126.08,132.468,-796.194,-793.256,walk,1.23)
    e.pavement(151.134,161.385,-758.073,-747.623,walk,1.694)
    e.pavement(157.723,161.387,-760.859,-758.146,walk,1.19)
    s.channel((137.974,-796.482),(137.974,-792.972))
    s.channel((158.762,-760.405),(158.762,-755.479))
    f = Face(157.657,-759.635,pi/2)
    z = e.ground(157.657,-759.635)
    f.put(e.frames,.0,.117,z+2.592,1.617,.318,.152,buff)
    s.wall_light(f,0.,.269,z+2.752)
    # Fine reveals along the exposed ends facing the shared driveway.
    for i in range(43,64,4):
        f,L = edge(GMCG,i)
        z = e.ground(*f.point(L/2,0.,0.).xy)
        f.put(s.edges,L*.5,.109,z+.089,L,.159,.273,cast)
        for u in (.093,L-.097):
            f.put(frame,u,.329,z+.369,.195,.034,.662,joint)
            f.put(frame,u,.333,z+.613,.185,.046,.037,e.zinc)
        f.put(frame,L*.5,.338,99.167,.358,.146,.081,e.steel)
        f.put(frame,L*.5,.38,99.113,.274,.118,.049,e.opal)


def build(scene):
    e = Exterior(scene,'Rix and McGavin court returns',MODULE,'VBL10129','RIXX',
                 'VBL10129 VBL10043. UBC sidewalk objects 547 and 557, Google 2024, Colliers McGavin exterior.',SCANS)
    e.stats['other_uids'] = ['VBL10043']
    s = Streetside(e)
    _rix(e,s)
    _mcgavin(e,s)
    return e.finish(((VIEWS[0],184.056,-748.29,(187.49,-752.621,98.964),24.),
                     (VIEWS[1],164.144,-753.985,(157.485,-759.374,98.734),24.)))
