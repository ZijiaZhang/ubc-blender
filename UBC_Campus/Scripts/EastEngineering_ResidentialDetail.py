"""Street additions at the two Thunderbird porches and the Agronomy tower."""
from math import atan2, ceil, pi

from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Fraser import P as FRAS
from EastEngineering_Sitka import P as SITK
from EastEngineering_Streetside import Streetside


MODULE = 'ResidentialDetail'
VIEWS = ('SitkaEdge','FraserCorner','TriumfPorch')
UID = 'VBL10112'
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'RESX | Warm white stucco': (CAST,[1.825,1.814,1.733]),
    'RESX | Cut basalt': (CAST,[.743,.731,.708]),
    'RESX | Deep basalt': (CAST,[.513,.525,.539]),
    'RESX | Shingles': (CAST,[.356,.358,.384]),
    'RESX | Portico': ('Architecture/fine_grained_wood_base.jpg',[2.017,1.357,.768]),
    'RESX | Court': (CAST,[1.127,1.154,1.138]),
}


def build(scene):
    e = Exterior(scene,'Thunderbird residential street edges',MODULE,UID,'RESX',
                 'UBC SITK FRAS TRFH, NRCan HRDEM, ground photographs 2009-2024',SCANS)
    e.stats['other_uids'] = ['VBL10117','VBL10320']
    white,stone,basalt,shingle,wood,paving = e.scans
    chalk = e.paint('Porcelain frame',(.854,.871,.874),.404,.146)
    sage = e.paint('Olive siding',(.357,.36,.294),.47,.096)
    trim = e.paint('Cream trim',(.796,.773,.69),.442,.228)
    dark = e.paint('Powder coated grey',(.046,.057,.069),.371,.414)
    clear = e.use('Arrival | Laminated glass')
    s = Streetside(e)
    fins = e.form('Reveals and window lights')
    wall = e.form('Address wall',True)
    block = e.form('Course work')
    floor = e.form('Staggered south slab extensions')
    bars = e.form('Balcony guards')
    roof = e.form('Shingles and ridge caps')
    porch = e.form('Entry fascia and rafters')
    # Clear the existing hedge ends, paving and square entrance posts.
    sign = Face(522.224,-827.637,pi)
    h = e.ground(522.224,-827.637)
    sign.put(wall,0.,0.,h+.646,4.289,.328,1.565,basalt)
    sign.put(wall,0.,0.,h+1.457,4.411,.419,.091,white)
    for j in range(9):
        a = -2.137
        while a<2.119:
            b = min(2.136,a+e.rng.uniform(.371,.871))
            sign.put(block,(a+b)*.5,.166,h+.073+j*.156,b-a-.009,.071,.148,
                     e.rng.choice((stone,stone,basalt)))
            a = b
    e.letters(sign,'5868',0.,.24,h+1.048,1.117,white)
    e.letters(sign,'AGRONOMY ROAD',0.,.239,h+.639,2.934,white)
    f,L = edge(SITK,2)
    pitch = L/5
    step = (136.241-95.913)/14
    lo = 95.913+3*step
    for u in (pitch+.327,L-pitch-.327):
        f.put(fins,u,.27,(lo+136.241)/2,.217,.45,136.241-lo,chalk)
    for z in (lo+.193,136.115):
        f.put(fins,L/2,.281,z,L-2*pitch-.464,.449,.313,chalk)
    for j in range(3,14):
        z = 95.913+j*step
        for i in (1,2,3):
            a = i*pitch+.453
            b = (i+1)*pitch-.453
            u = a+.476 if i==3 else b-.476
            v = a+.238 if i==3 else b-.238
            f.put(fins,u,.213,z+step/2+.18,.042,.092,step-.671,dark)
            f.put(fins,v,.221,z+1.44,.469,.094,.058,dark)
            f.put(fins,v,.242,z+1.397,.101,.076,.027,e.alloy)
    # Fill the two recessed bays on the long southern elevation. Return
    # the glass guards separately to preserve the survey's dogleg at 21.
    for index,a,b,depth in ((19,3.788,7.561,2.243),(20,.043,6.298,2.612),(26,.078,3.629,1.673)):
        f,L = edge(SITK,index)
        n = ceil((b-a)/1.48)
        for j in range(2,14):
            z = 95.936+j*step
            f.put(floor,(a+b)/2,depth*.5,z-.112,b-a,depth+.111,.224,white)
            f.put(floor,(a+b)/2,depth+.062,z-.038,b-a+.023,.062,.076,chalk)
            for k in range(n):
                u = a+(k+.5)*(b-a)/n
                f.put(bars,u,depth-.028,z+.573,(b-a)/n-.036,.022,.969,clear)
            for k in range(n+1):
                f.put(bars,a+k*(b-a)/n,depth-.027,z+.566,.042,.044,1.09,dark)
            f.put(bars,(a+b)/2,depth-.027,z+1.102,b-a+.044,.058,.048,dark)
            for u in (a,b):
                f.put(bars,u,depth/2,z+.573,.023,depth-.234,.96,clear)
                f.put(bars,u,depth/2,z+1.102,.047,depth-.049,.043,dark)

    # Fraser Hall. The north door is an image-derived secondary pair.
    # Its narrow canopy fits between the three established casement bays.
    f,L = edge(FRAS,5)
    p = f.point(L/3,.151,.0)
    entry,h = e.door('Fraser north',p.x,p.y,pi+.02229,2,dark,True,.837)
    entry.put(s.pad,0.,.789,h+2.521,2.348,1.818,.124,dark)
    entry.put(porch,0.,1.677,h+2.549,2.391,.082,.16,s.pewter)
    for i in range(16):
        entry.put(porch,(i-7.5)*.137,.831,h+2.438,.128,1.565,.048,wood)
    for side in (-1,1):
        u = side*1.016
        s.wall_light(entry,u,.142,h+2.042)
        s.metal.stem(entry.point(u,1.579,h+2.575),entry.point(u,.072,h+3.297),
                     .017,.017,e.alloy,8)
    # Short angled spur avoids the survey maple (4785) beside 778.
    for k in range(12):
        x = 516.343+k*.121
        y = -992.881+k*.307
        z = e.ground(x,y)
        a,b = (x-1.028,y-.151),(x+1.028,y-.151)
        q,r = (x+1.149,y+.152),(x-.907,y+.152)
        block.add([(u,v,e.ground(u,v)+.021) for u,v in (a,b,q,r)],[(0,1,2,3)],paving)
    s.channel((515.43,-992.66),(517.327,-992.61),.11)
    for idx,n in ((1,3),(3,1),(5,3),(7,1),(33,3),(35,4),(37,3)):
        f,L = edge(FRAS,idx)
        for k in range(n):
            u = (k+.5)*L/n
            for signum in (-1,1):
                f.put(fins,u+signum*(L/n-.299)*.25,.273,105.557,.039,.089,1.751,trim)
    # The short outbuilding is an isolated pitched return on the DSM,
    # between the planted strip and the edge of driveway 109.
    x,y = 528.661,-1042.965
    h = e.ground(x,y)
    s.pad.box((x,y,h+1.31),(7.75,4.071,2.886),sage)
    for f,L in ((Face(x,y-2.036,0.),7.75),(Face(x,y+2.036,pi),7.75),
                (Face(x+3.876,y,pi/2),4.072),(Face(x-3.876,y,-pi/2),4.072)):
        for j in range(18):
            f.put(block,0.,.012,h+.082+j*.152,L,.062,.144,sage)
        f.put(porch,0.,.271,h+2.762,L+.641,.239,.186,trim)
        for end in (-1,1):
            f.put(porch,end*(L/2-.066),.069,h+1.34,.142,.141,2.793,trim)
    e.door('Fraser yard',x,y-2.109,0.,2,dark,False,.966)
    def cap(x,y,z,w,l,rise):
        a,b,c,d = ((x+i*w/2,y+j*l/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1)))
        p,q = (x-(w-l)*.5,y,z+rise),(x+(w-l)*.5,y,z+rise)
        roof.add([a,b,c,d,p,q],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],shingle)
        for i,j in ((a,p),(b,q),(c,q),(d,p),(p,q)):
            e.span(roof,i,j,.13,.083,shingle)
    cap(x,y,h+2.798,8.551,4.867,.793)
    for x,y,z in ((512.312,-996.876,108.393),(519.12,-996.714,108.367),
                  (530.399,-1013.836,109.066),(530.45,-1018.225,109.059)):
        porch.box((x,y,z-.567),(1.313,1.173,1.201),trim)
        cap(x,y,z,1.593,1.379,.226)

    # Paired southern peaks on TRIUMF House. Leave the original sashes
    # in place. The lateral white jambs tie the upper openings together.
    for x,y,w in ((514.793,-955.47,4.354),(531.428,-954.937,4.236)):
        f = Face(x,y-1.979,0.)
        for j in range(21):
            z = 107.424+j*.151
            span = w*(110.689-z)/3.333
            f.put(block,0.,.034,z,span,.071,.143,sage)
        e.grille(f,0.,108.497,.462,1.117,14,.12)
        for signum in (-1,1):
            e.span(porch,f.point(0.,.402,110.668),
                   f.point(signum*(w/2+.311),.402,107.108),.151,.197,trim)
            f.put(porch,signum*.284,.152,108.498,.088,.111,1.266,trim)
            f.put(porch,0.,.161,108.498+.598*signum,.663,.128,.089,trim)
            u = signum*1.384
            e.window(f,u-.312,u+.312,105.049,106.56,1,1,.196,trim)
            f.put(fins,u,.282,105.588,.644,.113,.063,trim)
            f.put(fins,u,.239,106.643,.719,.15,.136,trim)
        f.put(porch,0.,.255,104.96,3.531,.241,.142,trim)
    west = Face(504.739,-953.241,-pi/2)
    for x,w in ((1.381,.764),(-1.977,1.541)):
        for signum in (-1,1):
            west.put(porch,x+signum*(w/2+.067),.225,103.103,.136,.112,6.891,trim)
    for xa,xb,y0,y1,level,posts in (
            (535.605,538.116,-957.03,-942.093,99.139,(-956.563,-953.943,-950.332,-946.614,-942.643)),
            (502.264,504.56,-957.534,-950.116,99.006,(-956.99,-954.433,-950.64))):
        n = ceil((xb-xa)/.118)
        for j in range(n):
            porch.box((xa+(j+.5)*(xb-xa)/n,(y0+y1)/2,level-.115),
                      ((xb-xa)/n-.006,y1-y0,.024),wood)
        for y in posts:
            x = 537.968 if xa>530 else 502.437
            h = e.ground(x,y)
            for signum in (-1,1):
                for z in (h+.423,level-.348):
                    porch.box((x,y+signum*.127,z),(.16,.167,.071),s.pewter)
                    for side in (-1,1):
                        s.small.stem((x+side*.072,y+signum*.127,z),
                                     (x+side*.091,y+signum*.127,z),.018,.018,dark,7)
    for xa,xb,y in ((539.329,541.404,-953.322),(539.329,541.298,-945.914),(500.55,503.818,-952.821)):
        s.rail((xa,y,e.ground(xa,y)+.49),(xb,y,e.ground(xb,y)+.49),.471,1,dark)
    for x,y0,y1 in ((542.457,-952.904,-946.577),(495.223,-952.493,-951.261)):
        s.channel((x,y0),(x,y1),.112)
    return e.finish((
        (VIEWS[0],528.043,-820.64,(523.05,-828.52,99.184),20.69),
        (VIEWS[1],521.365,-988.175,(516.336,-993.237,98.194),20.11),
        (VIEWS[2],542.035,-950.421,(535.54,-948.481,98.32),20.78)))
