"""Life Sciences Centre, VBL10111. Exterior only.

The surveyed ring keeps both radiused lecture wings and their individual
fins. The atrium fronts and long laboratory roofs are independent meshes.
"""
from math import pi, sin, cos, atan2, hypot
import bpy
from mathutils import Matrix, Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10111'
MODULE='LifeSciencesMall'
VIEWS=('LifeAtrium','SciencesEast')
TINTS={'Paving':(1.284,1.238,1.139),'Piers':(1.611,1.554,1.482),
       'Plinth':(.657,.697,.676),'Stains':(.413,.387,.354)}
SCANS={**ESB_SCANS,**{'LSC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()},
       'LSC | Sandstone brick':('Architecture/stone_brick_wall_001_base.jpg',[2.177,1.216,.728])}
RING=((357.442,-744.125),(357.456,-719.983),(327.637,-719.877),(327.638,-727.091),
      (318.632,-727.092),(318.633,-729.885),(311.418,-729.884),(310.763,-729.946),
      (310.192,-728.806),(309.785,-727.771),(310.181,-727.360),(310.404,-727.763),
      (311.041,-727.551),(310.390,-726.530),(309.945,-725.961),(309.219,-725.300),
      (308.340,-724.528),(307.974,-724.261),(308.202,-723.854),(308.597,-724.210),
      (309.025,-723.716),(308.632,-723.307),(307.926,-722.745),(306.924,-722.180),
      (306.066,-721.783),(305.218,-721.487),(305.352,-720.981),(305.795,-721.201),
      (306.149,-720.679),(305.560,-720.335),(304.882,-720.052),(304.060,-719.824),
      (302.911,-719.616),(301.883,-719.482),(301.860,-718.943),(302.396,-719.147),
      (302.629,-718.621),(301.187,-717.994),(299.912,-717.629),(298.543,-717.275),
      (297.114,-717.106),(295.478,-716.984),(293.842,-717.020),(292.297,-717.218),
      (290.722,-717.570),(289.495,-717.852),(288.685,-718.084),(287.653,-718.520),
      (287.896,-719.227),(288.354,-719.109),(288.265,-719.577),(286.974,-719.657),
      (285.789,-720.026),(284.758,-720.328),(284.131,-720.664),(284.439,-721.320),
      (284.855,-721.125),(284.956,-721.631),(284.637,-721.700),(283.541,-722.110),
      (282.732,-722.458),(281.987,-722.960),(281.429,-723.404),(281.120,-723.685),
      (281.584,-724.217),(281.914,-724.005),(282.142,-724.476),(281.528,-724.830),
      (280.688,-725.708),(279.990,-726.550),(279.590,-727.127),(279.369,-727.622),
      (279.427,-727.644),(279.819,-727.913),(279.991,-727.583),(280.464,-727.991),
      (280.378,-728.082),(279.634,-729.120),(279.158,-730.198),(278.729,-731.354),
      (278.538,-731.845),(279.266,-732.062),(279.532,-731.418),(279.909,-731.545),
      (279.537,-732.674),(279.533,-733.779),(279.536,-734.500),(279.638,-735.017),
      (263.490,-734.982),(263.522,-733.862),(263.468,-733.117),(263.275,-732.005),
      (263.180,-731.655),(263.684,-731.438),(263.880,-731.910),(264.549,-731.688),
      (264.270,-731.003),(263.715,-729.724),(263.275,-728.976),(262.834,-728.311),
      (262.497,-727.889),(262.914,-727.455),(263.079,-727.903),(263.798,-727.655),
      (263.677,-727.469),(263.326,-726.913),(262.631,-726.015),(261.994,-725.338),
      (261.655,-725.088),(261.049,-724.587),(260.839,-724.402),(261.058,-723.996),
      (261.481,-724.271),(261.868,-723.718),(260.840,-722.928),(260.080,-722.504),
      (259.400,-722.187),(258.730,-721.874),(258.032,-721.630),(258.136,-721.176),
      (258.651,-721.388),(258.943,-720.746),(258.804,-720.662),(257.658,-720.206),
      (256.778,-719.888),(255.261,-719.717),(254.624,-719.649),(254.599,-719.112),
      (255.167,-719.355),(255.390,-718.755),(253.924,-718.089),(252.242,-717.657),
      (250.674,-717.344),(249.426,-717.229),(247.771,-717.148),(245.843,-717.256),
      (244.207,-717.516),(242.558,-717.920),(240.413,-718.815),(240.696,-719.483),
      (241.180,-719.334),(241.144,-719.740),(240.710,-719.702),(239.970,-719.749),
      (239.149,-719.967),(238.437,-720.208),(237.514,-720.553),(236.859,-720.854),
      (237.196,-721.512),(237.709,-721.325),(237.793,-721.728),(237.284,-721.861),
      (236.206,-722.311),(235.489,-722.665),(234.715,-723.148),(234.161,-723.594),
      (233.871,-723.831),(234.433,-724.443),(234.771,-724.132),(235.041,-724.542),
      (234.729,-724.785),(233.568,-725.718),(232.830,-726.482),(232.348,-727.173),
      (232.005,-727.681),(232.235,-727.808),(232.645,-728.093),(232.955,-727.554),
      (233.362,-727.975),(233.144,-728.217),(232.672,-728.967),(232.280,-729.628),
      (232.046,-730.119),(231.802,-730.651),(231.580,-731.252),(231.479,-731.731),
      (231.448,-731.920),(232.025,-732.051),(232.122,-731.416),(232.812,-731.768),
      (232.596,-732.698),(232.493,-733.359),(232.445,-734.031),(232.447,-734.534),
      (232.498,-735.058),(232.573,-735.657),(232.654,-736.127),(233.290,-736.043),
      (233.112,-735.306),(235.554,-735.390),(236.090,-736.618),(236.671,-737.745),
      (237.987,-739.275),(239.631,-740.444),(243.131,-742.115),(243.031,-743.713),
      (233.320,-743.665),(233.315,-744.448),(228.040,-744.423),(228.009,-750.869),
      (233.340,-750.895),(233.342,-806.590),(262.965,-806.576),(262.975,-804.648),
      (280.634,-804.733),(280.627,-806.289),(310.360,-806.434),(310.370,-804.464),
      (327.836,-804.549),(327.828,-806.247),(357.203,-806.390),(357.366,-750.684),
      (362.153,-750.670),(362.140,-744.122))


def build(scene):
    e=Exterior(scene,'LSC',UID,'205 | Health Sciences Mall · Life Sciences Centre',MODULE)
    e.col['sources']='UBC GIS, UBC Properties Trust, UBC Learning Spaces, FLEX 2023 and NRCan DSM'
    p,high=e.survey(RING)
    paving,cast,wet,drip=[e.scan(k,v) for k,v in TINTS.items()]
    m=bpy.data.materials['IBLC | Ashlar'].copy()
    m.name='LSC | Sandstone brick'
    n=m.node_tree.nodes
    slot=n.get('Principled BSDF').inputs['Base Color']
    tex=slot.links[0].from_socket
    mix=n.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    mix.inputs[2].default_value=(*(v/2.10 for v in SCANS[m.name][1]),1.)
    m.node_tree.links.new(tex,mix.inputs[1])
    m.node_tree.links.new(mix.outputs[0],slot)
    brick=e.use(m.name,1.731)
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    iron=e.paint('Charcoal frames',(.033,.035,.042),.317,.596)
    teal=e.paint('Laminated glass',(.103,.192,.206),.168,.373)
    roof=e.paint('Grey membrane',(.166,.172,.191),.781,.031)
    grey=e.paint('Silver panels',(.331,.361,.382),.476,.462)
    clay=e.paint('Terracotta',(.413,.197,.088),.714,.048)
    silver=e.paint('Bright rails',(.578,.598,.619),.284,.696)
    blue=e.paint('Campus blue',(.019,.058,.176),.318,.169)
    lab,edge,low,plant=Form(),Form(),Form(),Form()
    # Low volumes and stepped-down access centred between the rotundas.
    q=p[:2]+[(347.569,-719.945),(347.569,-720.769),(345.657,-720.769),(345.657,-719.942)]+p[2:4]+[(327.597,-727.096),(327.597,-734.245),(326.174,-734.245),(326.174,-727.096)]+p[4:87]+[p[87],(275.512,-735.015),(275.512,-735.549),
       (266.698,-735.533),(266.698,-734.989)]+p[88:197]
    e.body(low,q,86.716,100.984,brick,roof,cast)
    e.asset('North lecture rooms and service court',low,solid=True)
    for i in list(range(87))+list(range(88,196)):
        w=Face(p[i],p[i+1])
        w.box(edge,w.length/2,0,101.057,w.length+.031,.183,.179,zinc)
        z=e.ground(*w.pt(w.length/2,0,0).xy)
        if w.length<5 and (7<=i<87 or 88<=i<194):
            w.box(edge,w.length/2,.014,z+.194,w.length+.019,.047,.861,wet)
            if i in (10,18,26,34,48,55,64,73,81,93,101,111,119,127,139,148,157,165,177):
                w.box(edge,w.length/2,.057,(z+101.064)*.5,w.length,.163,101.064-z,iron)
    e.asset('Curved brick walls, cap and plinth',edge)
    def cut(a,b,c,d):
        return [(a,b),(a,d),(c,d),(c,b)]
    # Under the projecting glass ends the west and east doors return to
    # the UBC entrance points. Deep south porches use their own control.
    q=[p[196],p[197],(229.138,-744.441),(229.122,-750.871),
       p[200],p[201],p[202],p[203]]+cut(268.662,-804.671,274.161,-802.317)+[
       p[204],p[205],p[206],p[207]]+cut(316.958,-804.497,321.713,-804.195)+[
       p[208],p[209],p[210],p[211],(357.664,-750.688),(357.656,-744.123),p[0]]
    e.body(lab,q,88.054,100.348,brick,roof,wet)
    e.body(lab,p[196:]+[p[0]],100.326,118.979,brick,roof,cast)
    e.asset('Laboratories and recessed atrium doors',lab,solid=True)
    for wing,(a,b) in enumerate([(233.342,262.965),(280.627,310.360),(327.828,357.203)]):
        x=(a+b)*.5
        plant.box((x,-775.018,119.013),(b-a-.08,62.686,.136),roof)
        for y in (-748.985,-793.971):
            plant.box((x,y,120.301),(12.582,9.762,2.593),grey)
            plant.box((x,y,121.627),(12.763,9.921,.154),zinc)
            for j in range(13):
                plant.box((x,y-4.917,119.222+j*.169),(11.925,.183,.089),slate)
            for k in range(-1,2):
                u=x+2.777*k
                z=max(122.839,high if wing==1 and y<-780 else 124.591)
                for a0,a1,r0,r1,tone in [(121.677,122.291,.829,.823,zinc),
                         (122.291,z-.252,.727,.527,silver),(z-.252,z,.585,.588,zinc)]:
                    plant.stem((u,y,a0),(u,y,a1),r0,r1,tone,16)
                plant.stem((u,y,z-.003),(u,y,z+.005),.474,.474,gap,16)
        for y in (-758.041,-773.202,-784.163):
            plant.box((x,y,119.686),(6.564,5.723,1.285),zinc)
            for u in (x-1.55,x+1.55):
                plant.stem((u,y,120.309),(u,y,120.473),1.08,1.08,slate,18)
                for j in range(7):
                    plant.box((u,y,120.516),(.041,2.128,.044),alu,Matrix.Rotation(j*pi/7,3,'Z'))
    e.asset('Roof fans and clustered stacks',plant)

    def pane(f,w,u,z,b,h,metal=iron):
        w.box(f,u,.058,z,b,.161,h,gap)
        w.box(f,u,.164,z,b-.099,.071,h-.115,e.rng.choice(glass))
        for s in (-1,1):
            w.box(f,u+s*(b-.047)/2,.183,z,.056,.096,h,metal)
            w.box(f,u,.197,z+s*(h-.047)/2,b,.097,.053,metal)
        e.stats['windows']+=1

    def punched(w,n,label,first=0):
        f=Form()
        step=w.length/n
        for j in range(n):
            u=(j+.5)*step
            b=step*.628
            w.box(f,u-step/2,.166,107.491,step-b,.381,22.947,brick)
            for row in range(first,5):
                z=96.238+row*4.479
                mid=z+2.282
                w.box(f,u,.169,z+.343,b+.019,.372,.743,brick)
                w.box(f,u,.169,z+4.089,b+.019,.372,.789,brick)
                pane(f,w,u,mid,b,3.077)
                w.box(f,u-.196*b,.212,mid,.064,.119,3.064,iron)
                w.box(f,u,.219,mid+.939,b,.094,.063,iron)
                w.box(f,u-.347*b,.218,mid-.563,.298*b,.096,.054,iron)
                w.box(f,u,.228,mid-1.299,b-.095,.076,.359,slate)
                w.box(f,u,.331,mid-1.577,b+.079,.311,.051,iron)
                w.box(f,u,.369,mid-1.651,b+.035,.041,.041,drip)
        w.box(f,w.length,.169,107.509,step*.176,.375,22.896,brick)
        w.box(f,w.length/2,.108,118.779,w.length+.027,.433,.813,brick)
        w.box(f,w.length/2,.069,119.192,w.length+.165,.542,.076,zinc)
        e.asset(label,f)

    for i in [201,205,209]:
        punched(Face(p[i],p[i+1]),9,'Agronomy Road '+str(i))
    for j,(a,b) in enumerate([(233.334,263.144),(280.429,310.178),(327.763,357.419)]):
        punched(Face((b,-743.869),(a,-743.763)),9,'North labs '+str(j+1),1)
    # Two glazed atria have narrow transverse fins at the street and
    # shallow twin pitches over the full depth of the lab bars.
    for j in (203,207):
        w=Face(p[j],p[j+1])
        f=Form()
        for row in range(12):
            z=101.113+row*1.537
            for k in range(10):
                pane(f,w,(k+.5)*w.length/10,z,w.length/10,1.528,zinc)
            w.box(f,w.length/2,.503,z-.747,w.length,.936,.138,slate)
            w.box(f,w.length/2,.978,z-.724,w.length,.072,.047,alu)
        for k in (1,3,7,9):
            w.post(f,w.length*k/10,.317,96.275,100.457,.158,cast,14)
        a,b=p[j][0],p[j+1][0]
        for i in range(7):
            s=-803.896+i*8.731
            for k in range(10):
                x=a+(b-a)*k/10
                y=a+(b-a)*(k+1)/10
                for v,t,h0,h1 in [(s,s+6.821,119.079,120.983),
                                  (s+6.821,s+8.731,120.983,119.079)]:
                    f.add([(x,v,h0),(y,v,h0),(y,t,h1),(x,t,h1)],[(0,1,2,3)],teal)
                    f.stem((x,v,h0),(x,t,h1),.044,.044,alu,7)
                    f.box(((x+y)*.5,t,h1),(y-x,.101,.132),zinc)
        e.asset('Atrium glass and shades '+str(j),f)

    for label,i,j in [('East',210,211),('West',200,201)]:
        f=Form()
        w=Face(p[i],p[j])
        w.box(f,w.length/2,.106,107.496,w.length-9.78,.236,22.882,grey)
        for k in range(62):
            w.box(f,w.length/2,.213,96.236+k*.364,w.length-9.776,.081,.024,slate)
        for k in range(19):
            w.box(f,4.889+k*(w.length-9.78)/18,.198,107.568,.026,.097,22.679,zinc)
        for row in range(5):
            z=98.331+4.475*row
            for k in range(7):
                u=8.086+k*6.511
                w.box(f,u,.22,z,5.777,.172,2.667,iron)
                for l in range(6):
                    v=u+(l-2.5)*.926
                    w.box(f,v,.332,z,.863,.054,2.482,glass[(k+l+row)%5])
                    w.box(f,v,.382,z+.588,.889,.058,.053,zinc)
                    e.stats['windows']+=1
                w.box(f,u,.419,z-1.322,5.815,.371,.074,zinc)
        w.box(f,w.length/2,.175,119.144,w.length,.532,.149,zinc)
        e.asset(label+' metal lab panels',f)
    for label,i,j in [('East',212,213),('West',198,199)]:
        w=Face(p[i],p[j])
        f=Form()
        for row in range(4):
            for k in range(4):
                pane(f,w,w.length*(k+.5)/4,102.637+row*4.491,w.length/4,4.456,alu)
        for k in range(13):
            w.box(f,w.length/2,.287,100.565+k*1.496,w.length+.181,.266,.109,zinc)
        w.box(f,w.length/2,.091,119.126,w.length+.159,.417,.194,alu)
        e.asset(label+' entry shaft',f)
    for j,(a,b) in enumerate([(263.144,280.426),(310.178,327.763)]):
        f=Form()
        f.box(((a+b)/2,-742.501,110.067),(b-a,3.291,18.273),grey)
        for k in range(47):
            f.box(((a+b)/2,-740.844,101.194+k*.381),(b-a,.071,.027),slate)
        for row in range(4):
            for u in (a+2.415,b-2.415):
                f.box((u,-740.771,102.825+row*4.479),(1.714,.161,.882),iron)
                f.box((u,-740.667,102.825+row*4.479),(1.596,.088,.758),glass[3])
                e.stats['windows']+=1
        e.asset('North return '+str(j),f)
    # Porches, western public entry and north court access points.
    doors,rail,canopy,hard=Form(),Form(),Form(),Form()
    def portal(idx,x,y,a,n,z=None):
        if z is None:
            z=e.ground(x,y)+.018
        R=Matrix.Rotation(a,3,'Z')
        def block(u,d,h,b,t,H,k):
            doors.box(Vector((x,y,z))+R@Vector((d,u,h)),(t,b,H),k,R)
        width=.982*n
        block(0,0,1.514,width+.221,.317,3.042,iron)
        for k in range(n):
            u=(k-(n-1)/2)*.982
            block(u,.192,1.172,.966,.105,2.323,alu)
            block(u,.253,1.252,.886,.039,2.011,glass[k%5])
            block(u,.259,1.041,.919,.051,.106,slate)
            block(u+.321,.317,1.132,.047,.083,.651,silver)
            block(u,.172,2.678,.932,.061,.581,glass[1])
        block(0,.246,.045,width+.173,.273,.071,alu)
        block(0,.154,3.092,width+.251,.281,.107,zinc)
        e.stats['doors'][idx]=[x,y,round(z,3),n]

    portal(436,229.044,-747.938,pi,3)
    portal(543,271.479,-802.224,-pi/2,3)
    portal(866,319.434,-804.088,-pi/2,3)
    portal(874,357.763,-747.476,0,3)
    portal(943,295.325,-806.811,-pi/2,1)
    portal(1002,268.057,-735.416,pi/2,1)
    portal(1004,273.991,-735.407,pi/2,1)
    portal(1005,326.908,-734.112,pi/2,1)
    portal(1006,346.504,-720.665,pi/2,1)
    portal(1007,346.731,-717.819,pi/2,1)
    doors.box((346.701,-719.311,94.417),(3.175,3.243,.268),cast)
    for x in (345.171,348.231):
        doors.box((x,-719.372,92.861),(.157,3.216,3.179),slate)
    doors.box((346.732,-717.978,92.903),(3.121,.134,2.899),glass[4])
    for x,y,n in [(271.568,-735.128,8),(271.564,-804.721,15),(319.016,-804.516,15)]:
        step=1.083
        for k in range(n):
            u=x+(k-(n-1)/2)*step
            if y>-800 and abs(u-x)>1.951 or y<-800 and abs(u-x)<2.819:
                continue
            z=96.357 if y<-800 else 93.269
            doors.box((u,y,z+1.853),(step-.036,.215,3.647),iron)
            doors.box((u,y+(-.128 if y<-800 else .128),z+1.821),(step-.085,.058,3.51),glass[k%5])
            e.stats['windows']+=1
    for x,y,z,sign in [(229.044,-747.938,96.233,-1),(357.763,-747.476,94.392,1)]:
        for s in (-1,1):
            doors.box((x+sign*.047,y+s*2.382,z+1.983),(.216,1.583,3.953),iron)
            doors.box((x+sign*.174,y+s*2.382,z+1.983),(.077,1.452,3.862),glass[2])
        doors.box((x+sign*.259,y,z+3.524),(.129,5.816,.441),iron)
        e.text('Life Sciences Centre',x+sign*.338,y,z+3.536,4.977,white,pi if sign==-1 else 0)
    e.asset('Nine access points and north vestibule',doors)
    # Rod-hung cafe canopy across the western laboratory bar.
    w=Face(p[201],p[202])
    for i in range(18):
        u=(i+.5)*w.length/18
        w.box(canopy,u,1.427,99.942,w.length/18-.013,2.672,.048,teal)
        w.box(canopy,u-w.length/36,1.437,99.886,.083,2.799,.132,alu)
        w.box(canopy,u,2.758,99.932,w.length/18+.016,.082,.113,zinc)
        if i%2==0:
            w.post(canopy,u,.373,100.912,101.032,.068,zinc,10)
            canopy.stem(w.pt(u,.384,100.947),w.pt(u,2.591,99.975),.021,.021,alu,8)
    canopy.box((247.806,-809.191,99.531),(3.366,.123,.539),iron)
    e.text('CAFE PERUGIA',247.806,-809.289,99.547,2.921,white,-pi/2)
    e.asset('Perugia glass canopy and suspension rods',canopy)
    for a,b,c,d,n,k in [(220.087,229.095,-750.791,-744.479,7,5),
                        (357.73,367.413,-750.422,-744.263,8,5),
                        (263.172,280.573,-809.281,-804.715,14,4),
                        (268.687,274.122,-804.698,-802.311,5,2),
                        (310.527,327.703,-809.298,-804.496,14,4),
                        (233.384,262.932,-809.217,-806.632,22,2),
                        (266.789,276.158,-735.482,-731.838,8,3)]:
        e.paving(hard,a,b,c,d,n,k,[broom,broom,paving,broom])
    e.asset('Aprons and west plaza joints',hard)
    for x,y in [(269.293,-733.919),(271.635,-734.313),(272.724,-732.473),
                (282.496,-713.824),(225.661,-740.181),(361.994,-744.16)]:
        z=e.ground(x,y)
        rail.stem((x,y,z-.048),(x,y,z+3.651),.071,.047,iron,12)
        rail.stem((x,y,z+3.641),(x,y,z+3.759),.089,.191,slate,14)
        for i in range(8):
            t0,t1=i*pi/8,(i+1)*pi/8
            rail.stem((x,y,z+3.93-.234*cos(t0)),(x,y,z+3.93-.234*cos(t1)),
                      max(.004,.234*sin(t0)),max(.004,.234*sin(t1)),opal,14)
        e.collider('Globe light',(x,y,z+1.861),(.157,.157,3.746))
    for x in (266.289,270.067,275.969):
        z=e.ground(x,-733.993)
        rail.stem((x,-735.041,z+.992),(x,-732.836,z+.992),.026,.026,zinc,12)
        for y in (-735.023,-732.867):
            rail.stem((x,y,e.ground(x,y)),(x,y,z+.992),.027,.027,zinc,12)
    e.asset('Globe lights and north rails',rail)
    return e.finish([('LifeAtrium',260.944,-815.073,(271.812,-804.469,103.701),15.922),
                     ('SciencesEast',367.487,-756.285,(357.352,-747.484,101.166),16.541)],
                    main_roof_m=118.979,highest_m=round(high,4),lecture_roof_m=100.984)
