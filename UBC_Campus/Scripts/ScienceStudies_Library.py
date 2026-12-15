"""Woodward Library. VBL10262, 2198 Health Sciences Mall.

Main entrance 357 is on the enclosed IRC connection. Leave that joint
closed. Exterior side door 933 is at the head of the north approach.
"""
from math import cos, hypot, pi, sin
import numpy as np
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face


UID='VBL10262'
MODULE='WoodwardLibrary'
VIEWS=('LibraryCorner','LibraryCourt')
TINTS={'Board form':(1.314,1.316,1.236),'Cast sill':(1.799,1.768,1.687),
       'Tile':(.948,.927,.919),'Drip':(.524,.542,.493),'Rib':(1.489,1.481,1.423)}
SCANS={**ESB_SCANS,**{'WLIB | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((269.037,-466.748),(266.088,-466.752),(266.085,-463.743),
      (262.858,-463.748),(262.851,-458.936),(222.060,-458.992),
      (222.072,-468.045),(219.238,-468.049),(219.277,-496.498),
      (221.129,-496.494),(221.135,-500.664),(222.106,-500.663),
      (222.113,-505.633),(262.758,-505.576),(262.751,-500.699),
      (265.995,-500.694),(265.990,-497.561),(269.041,-497.560))


def build(scene):
    e=Exterior(scene,'WLIB',UID,'153 | Health Sciences Mall · Woodward Library',MODULE)
    e.col['sources']='UBCV, 2022 FBIC A002 southwest view, UBC Archives, UBC Library and NRCan DSM'
    xy,high=e.survey(RING)
    poured,white,tile,drip,rib=[e.scan(k,v) for k,v in TINTS.items()]
    broom=e.use('Earth | Broom finish',3.33)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    porcelain=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    dark=e.paint('Bronze aluminum',(.042,.052,.051),.291,.547)
    ivory=e.paint('Ivory frames',(.531,.529,.477),.347,.581)
    navy=e.paint('UBC blue',(.009,.031,.132),.379,.17)
    lead=e.paint('Roof flashing',(.162,.182,.213),.339,.441)
    red=e.paint('Enamel',(.518,.041,.023),.369,.197)

    main,upper,roof,trim=Form(),Form(),Form(),Form()
    z0,z1=104.529,108.397
    # The stepped-down eastern connector reaches the large IRC shell.
    lower=xy[:4]+[xy[4],(258.074,-458.948),(258.064,-459.434),
        (255.826,-459.437),(255.819,-458.956)]+xy[5:13]+[
        (257.496,-505.588),(257.495,-502.804),(260.558,-502.799),
        (260.554,-501.323),(262.739,-501.314)]+xy[14:]
    e.body(main,lower,85.736,93.408,tile,drip,poured)
    e.body(main,xy,93.392,102.427,tile,drip,poured)
    e.body(upper,xy[4:14],102.39,z0,poured,tile,rib)
    west_top=xy[7:9]+[(234.365,-496.477),(234.315,-468.029)]
    e.body(upper,west_top,z0-.017,z1,poured,tile,rib)
    for pts,z in [(xy[4:14],z0),(west_top,z1)]:
        for a,b in zip(pts,pts[1:]+pts[:1]):
            w=Face(a,b)
            w.box(trim,w.length/2,.018,z+.019,w.length+.035,.192,.058,zinc)
            w.box(trim,w.length/2,.052,z-.132,w.length,.166,.249,poured)
    roof.box((235.567,-483.065,105.136),(2.236,23.079,1.348),lead)
    roof.box((233.479,-482.033,(z1+high)/2),(1.707,4.291,high-z1),lead)
    roof.box((258.655,-493.429,104.941),(3.182,4.618,.884),lead)
    for i in range(15):
        trim.box((235.577,-493.774+i*1.486,105.856),(2.367,.082,.147),zinc)
    e.asset('Library and lower court recesses',main,solid=True)
    e.asset('Reading room and raised west roof',upper)
    e.asset('Stepped rooftop screen and ventilation',roof)
    e.asset('Parapet drips and pressed metal caps',trim)

    glasswork,shutters,cladding,ribs,shade,seams=Form(),Form(),Form(),Form(),Form(),Form()
    def aperture(w,l,r,lo,hi,n,d=.076):
        pitch=(r-l)/n
        for i in range(n):
            u=l+pitch*(i+.5)
            w.box(glasswork,u,d,(lo+hi)/2,pitch-.031,.071,hi-lo-.044,glass[(i//3+int(hi))%5])
            w.box(shutters,u-pitch/2,d+.076,(lo+hi)/2,.056,.145,hi-lo,dark)
            e.stats['windows']+=1
        w.box(shutters,r,d+.076,(lo+hi)/2,.056,.145,hi-lo,dark)
        for z in (lo,hi):
            w.box(shutters,(l+r)/2,d+.084,z,r-l,.167,.074,dark)

    def clerestory(w,n,base,top,split):
        # Inclined dark glass sits inside deep precast fins. The outer
        # beam has a horizontally textured, board-marked concrete face.
        pitch=w.length/n
        w.box(cladding,w.length/2,.579,top-.841,w.length,1.291,1.707,poured)
        w.box(cladding,w.length/2,.395,base-.683,w.length,.936,1.368,white)
        w.box(cladding,w.length/2,.626,top-.022,w.length+.174,1.364,.087,zinc)
        w.box(seams,w.length/2,.829,base-1.335,w.length,.118,.054,drip)
        high=top-1.714
        for i in range(n):
            u=i*pitch
            if i:
                w.box(shade,u,.658,(base+high)/2,.173,1.248,high-base+.286,poured)
                w.box(seams,u,1.215,top-.816,.018,.038,1.668,drip)
            for j in range(split):
                a=u+j*pitch/split+.035
                b=u+(j+1)*pitch/split-.035
                v=[w.pt(a,.236,base),w.pt(b,.236,base),w.pt(b,.986,high),w.pt(a,.986,high)]
                glasswork.add(v,[(0,1,2,3)],glass[(i+j//2)%4])
                e.stats['windows']+=1
                for q in (a-.02,b+.02):
                    shutters.stem(w.pt(q,.235,base),w.pt(q,.984,high),.042,.042,dark,6)
            for h in (base,high):
                w.box(shutters,u+pitch/2,.251 if h==base else 1.003,h,pitch,.116,.069,dark)
            for j in range(18):
                z=top-.145-j*.085
                al=e.rng.uniform(.021,.278)*pitch
                length=min(pitch-al,e.rng.uniform(.266,.975)*pitch)
                w.box(seams,u+al+.5*length,1.226,z,length,.015,.015 if j%4 else .024,
                      tile if j%4 else drip)
    south=Face(xy[12],xy[13])
    north=Face(xy[4],xy[5])
    west=Face(xy[7],xy[8])
    for w,n in [(south,7),(north,7),(west,5)]:
        base=104.538 if w is west else 101.186
        top=z1 if w is west else z0
        clerestory(w,n,base,top,3)
        # Paired fluted piers and deep vertical openings between broad
        # expanses of small, horizontal grey facing tile.
        step=w.length/(n*2)
        bottom=92.356 if w is not west else 92.182
        high=base-1.372
        for i in range(n*2):
            u=(i+.5)*step
            w.box(cladding,u,.086,(bottom+high)/2,step-.283,.193,high-bottom,tile)
            for j in range(int((high-bottom)/.119)):
                w.box(seams,u,.183,bottom+.052+j*.119,step-.297,.008,.008,
                      drip if j%6 else poured)
            for d in (-1,1):
                p=u+d*(step*.5-.081)
                w.box(ribs,p,.321,(bottom+high)/2,.139,.646,high-bottom+.141,white)
                w.box(ribs,p,.641,(bottom+high)/2,.098,.079,high-bottom+.073,rib)
            w.box(shade,u,.356,high-.034,step-.202,.765,.168,rib)
            w.box(ribs,u,.086,bottom-.424,step,.243,.907,poured)
            if i%4==1:
                w.box(seams,u,.21,bottom+.019,step-.234,.195,.049,drip)
    for j in (5,11):
        w=Face(xy[j],xy[j+1])
        clerestory(w,2,101.186,z0,3)
        for i in range(7):
            u=(i+.5)*w.length/7
            w.box(ribs,u,.212,96.059,.135,.494,7.683,white)
        for i in range(3):
            w.box(shade,w.length*(i+.5)/3,.239,99.759,w.length/3,.615,.121,poured)
    for a,b in [(xy[6],xy[7]),(xy[8],xy[9])]:
        w=Face(a,b)
        for i in range(4):
            w.box(ribs,(i+.5)*w.length/4,.209,97.696,.137,.412,10.78,white)
        aperture(w,.064,w.length-.052,103.322,106.337,3)
    # Service court under the eastern end, and the recessed north return.
    for a,b in [((240.398,-505.622),(257.083,-505.593)),((224.486,-458.992),(222.141,-458.991)),
                ((255.518,-458.941),(239.107,-458.977))]:
        w=Face(a,b)
        aperture(w,.121,w.length-.127,90.337,91.464,max(2,round(w.length/1.31)))
    for i in (0,1,2,3,13,14,15,16):
        w=Face(xy[i],xy[i+1])
        aperture(w,.164,w.length-.159,99.128,99.932,max(1,round(w.length/.978)))
        for z in (93.501,96.411,98.892,100.337):
            w.box(seams,w.length/2,.021,z,w.length,.051,.036,drip)
    e.asset('Inclined clerestories and yard openings',glasswork)
    e.asset('Bronze mullions and transoms',shutters)
    e.asset('Board formed beams, tiled infill and downstands',cladding)
    e.asset('Paired vertical fins and plinth',ribs)
    e.asset('Sunshade returns and soffit divisions',shade)
    e.asset('Board grain, mortar beds and streaking',seams)


    furniture,doors,hardware,well=Form(),Form(),Form(),Form()
    def door(key,x,y,angle,public=False):
        w=Face((x,y),(x-sin(angle),y+cos(angle)))
        z=e.ground(x,y)+.032
        w.box(doors,0.,.068,z+1.199,1.236,.137,2.439,dark)
        w.box(doors,0.,.149,z+1.201,1.043,.063,2.303,glass[1] if public else lead)
        w.box(hardware,0.,.153,z+.025,1.253,.299,.042,alu)
        for d in (-.542,.542):
            w.box(hardware,d,.181,z+1.206,.072,.142,2.349,ivory)
        for h,t in ((.143,.194),(.973,.087),(2.319,.129)):
            w.box(hardware,0.,.191,z+h,1.136,.106,t,ivory)
        w.post(hardware,.396,.306,z+.812,z+1.246,.018,alu,10)
        for h in (.854,1.219):
            hardware.stem(w.pt(.396,.214,z+h),w.pt(.396,.31,z+h),.016,.016,alu,8)
        w.box(hardware,-.726,.114,z+1.081,.143,.243,.287,lead)
        w.box(hardware,-.726,.243,z+1.091,.097,.02,.144,opal)
        e.collider('Door '+key,w.pt(0.,.124,z+1.217),(.227,1.274,2.491),angle)
        e.stats['doors'][key]=[x,y,round(z,4)]
        return z
    # Record 357 lies on the enclosed seam with IRC and is omitted.
    z=door('933',268.198,-466.718,pi/2,True)
    doors.box((268.149,-466.648,z+2.741),(1.701,.163,.597),glass[0])
    furniture.box((267.734,-466.128,z+3.135),(2.609,1.429,.182),poured)
    furniture.box((267.771,-465.391,z+3.142),(2.651,.121,.226),lead)
    furniture.box((267.739,-465.337,z+3.112),(2.343,.057,.294),navy)
    e.text('Woodward Library',267.744,-465.298,z+3.117,1.624,porcelain,pi/2)
    for key,x,y,angle in [('63',256.9251,-459.3251,pi/2),('812',221.936,-460.3773,pi),
                         ('1462',219.182,-495.716,pi),('1463',259.6007,-502.6717,-pi/2),
                         ('1464',261.54,-501.198,-pi/2),('1465',268.0726,-497.612,-pi/2)]:
        door(key,x,y,angle)
    # Square screen on the raised west roof with a visible fan opening.
    x,y=226.043,-473.524
    well.box((x,y,z1+.131),(4.236,4.315,.284),lead)
    for ax in (-1,1):
        well.box((x+ax*2.079,y,z1+.673),(.119,4.309,1.36),rib)
        well.box((x,y+ax*2.087,z1+.673),(4.125,.116,1.36),rib)
    well.stem((x,y,z1+.252),(x,y,z1+.892),1.426,1.437,zinc,32)
    well.stem((x,y,z1+.894),(x,y,z1+.923),1.292,1.292,gap,32)
    for i in range(14):
        a=i*pi/7
        well.stem((x,y,z1+.944),(x+1.327*cos(a),y+1.327*sin(a),z1+.946),.011,.011,zinc,6)
    e.asset('North portal and service leaves',doors)
    e.asset('Aluminium rails, actuators and thresholds',hardware,.002)
    e.asset('Courtyard canopy and sign plate',furniture)
    e.asset('West rooftop fan and acoustic screen',well)

    paving,rails,retaining,fixtures=Form(),Form(),Form(),Form()
    e.paving(paving,266.442,269.036,-466.699,-454.572,4,15,[broom,broom,poured])
    e.paving(paving,255.814,257.98,-459.291,-451.729,3,9,[broom,white,broom])
    e.paving(paving,216.892,218.978,-497.479,-468.373,3,34,[broom,broom,poured])
    e.paving(paving,257.57,260.532,-505.502,-502.858,4,4,[broom,tile,broom])
    e.paving(paving,252.641,264.934,-509.826,-505.721,12,5,[broom,broom,tile])
    # Retaining edge of planting bed 2425, just uphill of the service
    # apron in A002. The long rail follows the fall towards the east.
    for a,b,n in [((234.761,-506.136),(248.321,-506.144),11),
                  ((248.321,-506.144),(251.364,-510.647),5)]:
        w=Face(a,b)
        for i in range(n):
            u=w.length*(i+.5)/n
            x,y=w.pt(u,0.,0.).xy
            z=e.ground(x,y)
            h=91.224-(x-234.761)*.05
            w.box(retaining,u,.016,(h+z-.489)/2,w.length/n+.014,.337,h-z+.489,poured)
            w.box(retaining,u,.041,h,w.length/n+.018,.396,.101,white)
            l,r=w.length*i/n,w.length*(i+1)/n
            p,q=w.pt(l,0.,0.),w.pt(r,0.,0.)
            p.z=91.224-(p.x-234.761)*.05
            q.z=91.224-(q.x-234.761)*.05
            for k in (.511,1.046):
                rails.stem(p+Vector((0,0,k)),q+Vector((0,0,k)),.019,.019,alu,8)
            rails.stem(p,p+Vector((0,0,1.077)),.023,.023,zinc,10)
            e.collider('Yard guard',w.pt(u,.008,(z+h+1.11)/2),(.31,w.length/n,h+1.126-z),w.angle)
    for x,y in [(218.495,-506.287),(248.266,-510.764),(258.596,-507.107)]:
        z=e.ground(x,y)
        fixtures.stem((x,y,z-.096),(x,y,z+.317),.144,.099,slate,14)
        fixtures.stem((x,y,z+.294),(x,y,z+3.612),.066,.046,dark,12)
        fixtures.stem((x,y,z+3.571),(x,y,z+3.676),.149,.172,opal,14)
        fixtures.stem((x,y,z+3.663),(x,y,z+3.796),.347,.103,dark,18)
        e.collider('Lane lamp',(x,y,z+1.837),(.184,.184,3.718))
    x,y=218.495,-506.287
    z=e.ground(x,y)
    fixtures.box((x,y,z+2.092),(.057,.603,.789),porcelain)
    fixtures.stem((x-.033,y,z+2.214),(x-.059,y,z+2.214),.238,.238,red,22)
    fixtures.box((x-.068,y,z+2.214),(.023,.371,.066),porcelain)
    fixtures.box((x,y-.326,z+2.878),(.068,1.258,.231),navy)
    e.text('Hospital Lane',x-.047,y-.327,z+2.881,.994,porcelain)
    e.asset('Portal, lane and walkway joints',paving)
    e.asset('Service court coping',retaining)
    e.asset('Tubular guardrails',rails)
    e.asset('Street corner marker and path lights',fixtures)
    greens=[e.paint('Shrub '+str(i),v,.712,.013) for i,v in enumerate([
        (.018,.043,.015),(.031,.071,.022),(.052,.119,.026),(.121,.157,.049),
        (.146,.043,.028),(.184,.103,.029)])]
    bushes,crowns=Form(),Form()
    for a,b,n in [((221.704,-506.617),(236.941,-506.619),42),
                  ((218.016,-502.417),(219.675,-505.431),18),
                  ((222.469,-457.113),(253.122,-457.444),68),
                  ((260.158,-458.019),(263.671,-462.416),17)]:
        for i in range(n):
            t=(i+.5)/n
            x=a[0]+t*(b[0]-a[0])+e.rng.uniform(-.128,.128)
            y=a[1]+t*(b[1]-a[1])+e.rng.uniform(-.247,.269)
            z=e.ground(x,y)
            h=e.rng.uniform(.471,.823)
            bushes.crown((x,y,z+h*.386),(.493,.514,h*.662),e.rng.choice(greens[:3]),e.rng,1)
            for j in range(27):
                a0=e.rng.random()*2*pi
                rad=e.rng.uniform(.064,.452)
                p=Vector((x+rad*cos(a0),y+rad*sin(a0),z+h*(1.05-.493*rad)))
                r=Matrix.Rotation(a0,3,'Z')
                s=e.rng.uniform(.047,.149)
                v=[p+r@Vector(q) for q in ((-.041,0.,-.134),(.027,-.031,.014),
                     (s,0.,.031),(.027,.031,.014),(.033,0.,.047))]
                crowns.add(v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],
                           e.rng.choices(greens,[3,3,5,2,1,1])[0])
    e.asset('Lane planting and north beds',bushes)
    e.asset('Broadleaf canopy tips',crowns)
    return e.finish([
        ('LibraryCorner',204.916,-516.612,(229.716,-499.645,97.662),22.764),
        ('LibraryCourt',265.965,-452.541,(267.403,-466.734,94.237),17.651)],
        main_roof_m=z0,west_roof_m=z1,highest_m=round(high,4))
