"""Comparative Medicine and Research Ponds.

Exterior studies of VBL10017 and VBL10222. Five independent rings belong
to the former building record. Preserve the garden openings between wings.
"""
from math import cos, sin, atan2, pi
from mathutils import Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Ocean import Face

MODULE='ComparativeMall'
UID='VBL10017'
POND='VBL10222'
VIEWS=('ComparativeFront','PondShelter')
TINTS={'Concrete':(1.416,1.431,1.361),'Silver':(1.754,1.762,1.699),
       'Gunmetal':(.792,.796,.773),'Walk':(1.173,1.127,1.067)}
SCANS={**ESB_SCANS,**{'CCM | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((207.099,-2676.122),(202.301,-2669.458),(198.233,-2672.388),(203.029,-2679.052),
      (207.099,-2676.122),(193.939,-2657.515),(189.141,-2650.851),(185.071,-2653.779),
      (189.870,-2660.444),(193.939,-2657.515),(173.113,-2713.348),(164.225,-2701.236),
      (155.969,-2707.295),(164.856,-2719.407),(173.113,-2713.348),(191.356,-2611.984),
      (185.359,-2603.525),(152.599,-2627.393),(158.291,-2635.422),(191.356,-2611.984),
      (195.738,-2623.659),(191.534,-2626.611),(191.802,-2626.992),(188.795,-2629.103),
      (196.141,-2639.565),(199.212,-2637.408),(200.377,-2639.066),(197.303,-2641.224),
      (204.569,-2651.569),(207.779,-2649.316),(209.128,-2651.238),(205.957,-2653.464),
      (213.423,-2664.098),(216.672,-2661.816),(217.954,-2663.642),(214.870,-2665.808),
      (222.126,-2676.141),(225.318,-2673.899),(226.562,-2675.672),(221.249,-2679.401),
      (228.660,-2689.956),(233.940,-2686.249),(235.096,-2687.894),(229.936,-2691.517),
      (237.656,-2702.509),(202.604,-2727.123),(199.607,-2722.855),(214.943,-2712.087),
      (210.319,-2705.502),(195.177,-2716.135),(190.923,-2710.295),(205.835,-2699.434),
      (201.315,-2693.229),(186.740,-2703.844),(182.752,-2698.369),(197.625,-2687.538),
      (192.791,-2680.900),(177.928,-2691.726),(173.880,-2686.169),(188.869,-2675.251),
      (184.059,-2668.646),(169.219,-2679.456),(165.248,-2674.004),(180.199,-2663.114),
      (175.371,-2656.484),(160.374,-2667.407),(156.329,-2661.853),(171.410,-2650.869),
      (166.616,-2644.289),(141.259,-2662.488),(146.441,-2669.868),(147.263,-2669.292),
      (157.901,-2684.443),(163.029,-2680.842),(165.661,-2684.591),(163.192,-2686.324),
      (170.733,-2697.063),(173.374,-2695.208),(174.445,-2696.734),(172.089,-2698.388),
      (179.558,-2709.025),(182.003,-2707.308),(183.148,-2708.938),(180.765,-2710.611),
      (188.213,-2721.218),(190.645,-2719.512),(191.886,-2721.281),(186.464,-2725.089),
      (193.537,-2735.163),(198.123,-2731.944),(214.026,-2754.340),(223.922,-2747.392),
      (229.202,-2754.911),(214.576,-2765.182),(221.920,-2775.641),(278.519,-2735.898),
      (273.661,-2728.978),(264.878,-2734.490),(259.170,-2726.363),(266.401,-2721.287),
      (248.157,-2695.305),(247.359,-2695.865),(240.093,-2685.516),(240.693,-2685.095),
      (238.639,-2682.169),(237.767,-2682.783),(231.095,-2673.281),(231.882,-2672.728),
      (230.046,-2670.113),(229.285,-2670.647),(222.477,-2660.951),(223.243,-2660.413),
      (221.425,-2657.824),(220.593,-2658.409),(213.664,-2648.543),(214.297,-2648.099),
      (212.564,-2645.632),(211.800,-2646.169),(204.999,-2636.483),(205.740,-2635.961),
      (203.875,-2633.304),(202.962,-2633.945))
HUT=((286.565,-2693.172),(276.772,-2699.805),(278.730,-2702.695),(288.523,-2696.062))


def build(scene):
    e=Exterior(scene,'CCM',UID,'266 | South campus · comparative medicine and research ponds',MODULE)
    e.col['pond_uid']=POND
    e.col['sources']='UBCV, Public Architecture project exterior photographs and NRCan DSM'
    p,high=e.survey(RING)
    e.code,e.uid='RESP',POND
    q,pond_high=e.survey(HUT)
    e.code,e.uid='CCM',UID
    # A separate projection supplies outdoor alignment at this site.
    ax=Axis(e,(215.6259,-2770.1846),p[94],p[95])
    cast,pale,grey,walk=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    opal=e.use('Barber | Opal')
    white=e.use('IBLC | Porcelain')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    iron=e.paint('Oxide',(.048,.057,.067),.317,.522)
    silver=e.paint('Painted silver',(.481,.511,.549),.367,.358)
    frosted=e.paint('Pale glass',(.317,.415,.434),.337,.283)
    roof=e.paint('Membrane',(.241,.243,.231),.679,.074)
    soil=e.paint('Pea gravel',(.131,.129,.112),.849,.009)
    cmu=[e.paint('Masonry '+str(i),v,.739,.014) for i,v in enumerate(
         [(.243,.236,.204),(.213,.215,.203),(.298,.294,.262),(.263,.268,.248)])]
    mass,trim,roofing=Form(),Form(),Form()
    # Main ground plate, its four surveyed satellites and a separate
    # narrow pond shelter have their own roof heights.
    e.body(mass,p[20:],56.718,64.453,grey,roof,cast)
    for j,z in [(0,62.349),(5,62.401),(10,62.719),(15,66.026)]:
        points=list(RING[j:j+4])
        e.body(mass,points,57.182,z,grey,roof,cast)
        for a,b in zip(points,points[1:]+points[:1]):
            w=Face(a,b)
            w.box(trim,w.length*.5,0,z,w.length+.134,.278,.152,alu)
            for i in range(max(1,round(w.length/1.611))):
                w.box(trim,(i+.5)*w.length/max(1,round(w.length/1.611)),.053,z-1.707,
                      .049,.123,3.337,zinc)
    e.asset('Five outdoor building outlines',mass,solid=True)
    # Folded perimeter and the high clerestory strips across the low roof.
    for a,b in zip(p[20:],p[21:]+[p[20]]):
        w=Face(a,b)
        w.box(trim,w.length/2,.014,64.457,w.length+.089,.327,.181,alu)
        w.box(trim,w.length/2,.013,64.298,w.length+.109,.237,.093,slate)
    def clerestory(x,y,width,length,h):
        pts=[ax.xy(x+s*width/2,y+t*length/2) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
        z=64.409
        top=[h-.158,h,h,h-.158]
        verts=[(*v,z) for v in pts]+[(*v,H) for v,H in zip(pts,top)]
        roofing.add(verts,[(0,1,5,4),(2,3,7,6)],silver)
        roofing.add(verts,[(1,2,6,5),(3,0,4,7)],frosted)
        roofing.add(verts,[(4,5,6,7)],roof)
        for j in range(4):
            a,b=pts[j],pts[(j+1)%4]
            w=Face(a,b)
            n=max(1,round(w.length/.643))
            for k in range(n):
                u=w.length*(k+.5)/n
                w.box(roofing,u,.039,(h+z)/2-.037,.053,.146,h-z-.107,alu)
            w.box(roofing,w.length/2,.033,h-.087,w.length+.151,.291,.192,zinc)
    for x,y,b,d,h in [(10.382,-1.946,3.608,12.765,high),(30.128,-1.936,4.191,12.314,high-.097),
                      (47.687,-1.937,4.017,12.091,high-.092),(63.051,-3.887,4.112,8.219,high-.134),
                      (11.467,72.274,4.061,99.973,66.431),(65.491,75.274,4.124,109.726,66.383)]:
        clerestory(x,y,b,d,h)
    for y in (19.602,32.721):
        clerestory(38.242,y,42.086,5.173,66.984)
    e.asset('High bands and folded eaves',roofing)
    e.asset('Caps and seams',trim)

    def masonry(f,w,start,end,z0,z1):
        n=max(1,round((z1-z0)/.194))
        h=(z1-z0)/n
        for i in range(n):
            x=start-.204*(i%2)
            while x<end-.023:
                a,b=max(x,start),min(x+.408,end)
                if b-a>.027:
                    w.box(f,(a+b)/2,.019,z0+(i+.5)*h,b-a-.012,.093,h-.012,
                          e.rng.choices(cmu,[4,2,1,4])[0])
                x+=.408

    def curtain(f,w,u,z,b,h,k):
        w.box(f,u,.139,z,b,.219,h,slate)
        w.box(f,u,.251,z,b-.069,.061,h-.083,k)
        w.box(f,u-b/2,.279,z,.048,.093,h,silver)
        w.box(f,u,.263,z-h/2+.823,b,.093,.048,alu)
        w.box(f,u,.268,z-h/2+.411,b-.077,.042,.733,frosted)
        e.stats['windows']+=1

    front,covered=Form(),Form()
    w=Face(p[94],p[95])
    # A long white soffit and slim steel columns define the public face.
    for j in range(16):
        u=(j+.5)*w.length/16
        b=w.length/16
        if j in (0,1,7,8,9,14,15):
            masonry(front,w,u-b/2,u+b/2,59.362,64.154)
        else:
            for k in (-1,0,1):
                curtain(front,w,u+k*b/3,61.572,b/3,3.672,glass[(k+j)%5])
            for k in range(6):
                w.box(front,u,.171,63.466+.129*k,b-.011,.241,.102,zinc)
        w.box(covered,u,1.533,64.078,b-.017,3.417,.349,pale)
        for k in range(12):
            w.box(covered,u,.014+k*.276,63.881,b,.232,.041,white)
        w.box(covered,u,3.176,64.216,b+.021,.174,.349,zinc)
        v=u-b/2+.109
        x,y=w.pt(v,2.953,0).xy
        z=e.ground(x,y)
        w.post(covered,v,2.953,z-.038,63.984,.081,silver)
        e.collider('Colonnade',(x,y,(z+63.982)/2),(.164,.164,63.982-z))
    e.asset('Public blockwork and vision glass',front)
    e.asset('Long silver colonnade',covered)
    for offset,indices in enumerate([(45,46,47,48),(49,50,51,52),(53,54,55,56),
                                      (57,58,59,60),(61,62,63,64),(65,66,67,68)]):
        f=Form()
        for j in indices[:3]:
            w=Face(p[j],p[j+1])
            n=max(1,round(w.length/1.511))
            for k in range(n):
                u=w.length*(k+.5)/n
                if k==0 or k==n-1:
                    masonry(f,w,u-w.length/(2*n),u+w.length/(2*n),59.481,64.219)
                else:
                    curtain(f,w,u,61.269,w.length/n,3.601,glass[(k+offset)%5])
            for k in range(9):
                w.box(f,w.length/2,.113,63.132+.128*k,w.length,.264,.098,silver)
        e.asset('Recessed garden '+str(offset+1),f)

    side,entrance,walkway,bike=Form(),Form(),Form(),Form()
    for i in list(range(20,44))+list(range(69,93))+list(range(96,122)):
        w=Face(p[i],p[(i+1) if i<121 else 20])
        n=max(1,round(w.length/1.239))
        w.box(side,w.length/2,.101,62.917,w.length,.167,2.711,slate)
        for k in range(17):
            w.box(side,w.length/2,.178,61.745+.151*k,w.length,.105,.122,silver)
        for k in range(n):
            w.box(side,k*w.length/n,.171,61.931,.046,.168,4.407,zinc)
    e.asset('Horizontal metal cladding',side)
    w=Face(p[93],p[94])
    u=4.676
    z=e.ground(*w.pt(u,.288,0).xy)+.031
    # Control 719 is outside the measured face. Keep its approach open
    # from path 5571 to the rebated glazed end.
    for j in range(8):
        curtain(entrance,w,(j+.5)*w.length/8,z+1.788,w.length/8,3.593,glass[j%5])
    for s in (-1,1):
        w.box(entrance,u+s*.548,.395,z+1.171,1.089,.113,2.318,silver)
        w.box(entrance,u+s*.548,.478,z+1.182,.981,.078,2.119,glass[3])
        w.box(entrance,u+s*.163,.571,z+1.111,.049,.086,.613,alu)
    w.box(entrance,u,.514,z+.029,2.266,.384,.052,alu)
    w.box(entrance,w.length/2,1.524,64.009,w.length+.164,3.463,.253,pale)
    e.stats['doors'][719]=list(w.pt(u,.45,z))
    label=Face(ax.xy(-8.587,5.724),ax.xy(.822,5.724))
    z0=ax.ground(-3.88,5.724)
    label.box(entrance,label.length/2,0,z0+.624,label.length,.463,1.514,cast)
    e.collider('Garden name wall',label.pt(label.length/2,0,z0+.624),
               (.467,label.length,1.514),label.angle)
    e.text('CENTRE FOR COMPARATIVE MEDICINE',*label.pt(label.length/2,.264,z0+1.102),
           8.346,slate,label.angle)
    for x in (-5.991,-2.711,.412):
        ax.box(entrance,x,5.466,z0+.463,.233,.091,.166,opal)
    e.asset('Approach and cast name wall',entrance)
    for i in range(11):
        x=43.471+1.156*i
        y=-9.171
        z=ax.ground(x,y)
        ring=[ax.v(x,y-.384,z)]+[ax.v(x,y-.384*cos(j*pi/16),z+.383+.381*sin(j*pi/16))
              for j in range(17)]+[ax.v(x,y+.384,z)]
        for a,b in zip(ring,ring[1:]):
            bike.stem(a,b,.021,.021,iron,10)
        ax.collider('Cycle rack',x,y,z+.386,.053,.801,.773)
    for x in (3.239,6.261,9.277,12.327,15.362):
        y=-11.553
        z=ax.ground(x,y)
        bike.stem(ax.v(x,y,z),ax.v(x,y,z+.831),.071,.069,iron,12)
        ax.collider('Forecourt post',x,y,z+.416,.142,.142,.833)
    e.asset('Dark hoops and short posts',bike)
    for x0,x1,y0,y1,n,m in [(-3.911,2.054,-8.193,3.816,6,12),
            (2.066,71.211,-11.428,-8.115,56,3),(-3.951,22.722,-16.825,-11.443,68,14)]:
        for i in range(n):
            for j in range(m):
                a=x0+(x1-x0)*i/n+.006
                b=x0+(x1-x0)*(i+1)/n-.006
                c=y0+(y1-y0)*j/m+.006
                d=y0+(y1-y0)*(j+1)/m-.006
                pts=[ax.v(x,y,ax.ground(x,y)+.018) for x,y in [(a,c),(b,c),(b,d),(a,d)]]
                walkway.add(pts,[(0,1,2),(2,3,0)],e.rng.choice([walk,broom,pale] if m<14 else [grey,walk]))
                e.stats['pavers']+=1
    e.asset('Jointed apron and cycle walk',walkway)
    # Low courtyard beds and flowering tufts are exterior landscape only.
    leaves=[e.paint('Garden '+str(i),colour,.795,.015) for i,colour in enumerate([
        (.027,.078,.022),(.082,.157,.034),(.154,.179,.045),(.297,.245,.081),(.412,.134,.266)])]
    for y in (51.899,67.399,82.717,97.001,112.716,127.214):
        bed=Form()
        for i in range(28):
            x=e.rng.uniform(16.937,30.115)
            v=y+e.rng.choice((-1,1))*e.rng.uniform(.737,2.637)
            z=ax.ground(x,v)
            bed.crown(ax.v(x,v,z+.214),(.571,.461,.463),e.rng.choice(leaves[:3]),e.rng,1)
            for k in range(9):
                t=e.rng.random()*pi*2
                r=e.rng.uniform(.09,.479)
                tip=ax.v(x+r*cos(t),v+r*sin(t),z+e.rng.uniform(.317,.761))
                bed.stem(ax.v(x,v,z+.142),tip,.016,.006,e.rng.choice(leaves[1:4]),4)
                if k%3==0:
                    bed.crown(tip,(.049,.047,.061),leaves[4],e.rng,0)
        e.asset('Garden beds '+str(round(y)),bed)

    # Separate low rectangular structure in the UBC Research Ponds record.
    hut=Form()
    e.body(hut,q,60.347,pond_high-.181,grey,roof,pale)
    for a,b in zip(q,q[1:]+q[:1]):
        w=Face(a,b)
        w.box(hut,w.length/2,.028,pond_high-.113,w.length+.492,.558,.199,zinc)
        for j in range(16):
            w.box(hut,w.length/2,.043,pond_high-.386-.167*j,w.length,.11,.149,silver)
        for u in (.041,w.length-.041):
            w.box(hut,u,.092,pond_high-1.556,.103,.126,2.87,alu)
    w=Face(q[3],q[0])
    u=w.length/2
    z=e.ground(*w.pt(u,.154,0).xy)+.021
    w.box(hut,u,.129,z+1.169,1.217,.15,2.321,slate)
    w.box(hut,u,.226,z+1.117,1.052,.11,2.197,alu)
    w.box(hut,u+.364,.298,z+1.102,.139,.087,.043,slate)
    w.box(hut,u,.321,z+.023,1.311,.433,.037,zinc)
    e.stats['doors'][803]=list(w.pt(u,.197,z))
    e.asset('Research Ponds shelter',hut,solid=True)
    return e.finish([ax.view('ComparativeFront',-9.394,-16.171,7.662,-7.837,62.833,20.249),
                     ('PondShelter',297.345,-2693.231,(284.793,-2696.816,z+1.537),24.791)],
                    uids=[UID,POND],roof_m=64.453,highest_m=round(high,4),pond_m=round(pond_high,4))
