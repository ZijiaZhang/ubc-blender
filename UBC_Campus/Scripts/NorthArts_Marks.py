"""St Mark’s College, library and duplexes on Chancellor Boulevard. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "SaintMarks"
VIEWS = ("MarksFront","MarksMews",)
UIDS = ("VBL10118","VBL10279",)
TAG = "STMK | "
SCANS = surfaces(TAG,0.989)


def build(scene):
    m=assembly(scene,TAG,MODULE,"304 | Chancellor · Saint Mark’s College",
               "UBC STMK two polygons and STMD four polygons. Pins 203, 536, 802. University Archives, St Mark’s College and HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    sage=m.paint("Sage",(.236,.258,.196),.722,.014)
    bronze=m.paint("Dark anodised",(.084,.073,.056),.388,.479)
    slate=m.paint("Slate",(.132,.145,.162),.499,.306)
    russet=m.paint("Russet",(.294,.107,.063),.683,.061)
    navy=m.paint("Blue board",(.009,.025,.086),.483,.195)
    # South block has a raised lantern over the central transverse volume.
    # Long shoulders to north and south terminate at the lower parapets.
    z=g(544.156,299.224)+.062
    for x0,x1,y0,y1,h in ((541.411,563.386,298.962,304.936,89.203),
                         (538.367,566.54,304.901,314.651,91.012),
                         (544.337,563.373,314.642,320.391,89.291)):
        block(core,x0,x1,y0,y1,80.264,h,pale)
        block(roof,x0-.226,x1+.226,y0-.247,y1+.247,h-.162,h+.104,pale)
        block(trim,x0-.253,x1+.258,y0-.272,y1+.276,h-.259,h-.16,m.zinc)
    block(core,538.612,566.335,306.857,312.873,90.783,92.405,m.iron)
    for x,y,a,n,w in ((538.612,309.87,-pi/2,3,1.865),(566.335,309.87,pi/2,3,1.865),
                      (552.455,306.857,0.,13,2.087),(552.455,312.873,pi,13,2.087)):
        for j in range(n):
            light(face(x,y,a),(j-(n-1)*.5)*w,91.07,w-.187,1.166,2,bronze)
    block(roof,537.911,567.027,306.191,313.52,92.338,92.521,slate)
    for j in range(4):
        for x,a in ((538.367,-pi/2),(566.54,pi/2)):
            light(face(x,309.786,a),(j-1.5)*2.222,85.003,.566,4.887,1,bronze)
    for y,a,x,n in ((298.962,0.,554.992,8),(320.391,pi,553.817,9)):
        b=face(x,y,a)
        for j in range(n):
            u=(j-(n-1)*.5)*1.89
            light(b,u,85.863,.719,2.123,1,bronze)
    b=face(544.156,298.962,0.)
    portal(b,0,z,1.992)
    for i in (-1.,1.):
        light(b,i*1.634,z+.174,.903,2.612,1)
        b(trim,i*2.328,.184,z+1.582,.183,.536,3.306,m.ash)
    b(roof,0,.937,z+3.121,5.628,2.175,.217,m.membrane)
    b(trim,0,.941,z+2.994,5.541,2.151,.065,steel)
    # August 2024 frontage. An aggregate approach, ramp handrail and
    # white-edged sign sit between the entry bed and narrow slot lights.
    for j in range(11):
        y=298.74-(j+.5)*.534
        h=g(544.151,y)+.018
        block(site,542.979,545.31,y-.266,y+.266,h-.089,h,m.grit)
    m.guard((542.829,293.092,g(542.829,293.092)),(542.829,298.857,z))
    h=g(546.315,294.935)
    block(trim,545.716,546.977,294.843,295.011,h+.169,h+1.415,pale)
    block(trim,545.754,546.941,294.798,294.868,h+.207,h+1.377,navy)
    for x in (545.772,546.893):
        block(trim,x-.035,x+.035,294.864,294.935,h-.122,h+.325,steel)
    for i in range(6):
        for j in range(7):
            b(m.panes,2.92+i*.184,.089,z+.732+j*.194,.173,.087,.184,m.panel)
    # Two principal wings meet at a small angle. The outer edge follows
    # the survey as far as the three-metre inset at the eastern door.
    block(core,526.229,534.175,321.972,342.196,78.876,90.893,pale)
    block(roof,526.051,534.421,321.818,342.317,90.852,91.055,m.membrane)
    pts=[(528.112,337.631),(534.177,342.171),(565.426,351.762),
         (563.094,359.78),(557.695,358.203),(557.082,360.347),(524.372,350.776)]
    for ids in ((0,1,6),(1,2,3,4),(1,4,5,6)):
        ring=[pts[i] for i in ids]
        m.prism(core,ring,78.671,90.096,pale)
        m.prism(roof,ring,90.091,90.239,m.membrane)
    # Library curtain and lower masonry plinth.
    for x,a in ((526.229,-pi/2),(534.175,pi/2)):
        b=face(x,330.178,a)
        b(clad,0,.051,82.615,15.941,.162,1.758,edge)
        for i in range(6):
            u=(i-2.5)*2.419
            light(b,u,83.012,2.234,2.489,2,steel)
            light(b,u,86.617,2.34,2.252,2,m.iron)
            light(b,u,89.211,2.329,.613,1,steel)
            b(clad,u,.167,86.118,2.443,.473,.792,pale)
        for i in range(7):
            u=(i-3)*2.419
            p=b.point(u,.536,82.036)
            m.rail.stem(p,b.point(u,.536,89.201),.079,.079,m.iron,10)
        b(trim,0,.191,89.041,14.749,.612,.189,m.zinc)
    for j in range(3):
        light(face(530.242,321.972,0.),(j-1)*2.205,85.01,.77,4.638,1,steel)
    for k,j,n in ((1,2,14),(5,6,15),(6,0,5)):
        b,w=m.run(*pts[k],*pts[j])
        b(clad,0,.037,81.303,w,.129,1.887,cast)
        for i in range(n):
            u=w*((i+.5)/n-.5)
            if k==1 and abs(u-8.64)<1.811:continue
            for h in (82.512,86.173):
                light(b,u,h,.774 if k==1 else 1.628,2.452,1 if k==1 else 2,bronze)
            if k!=1:
                b(clad,u,.135,85.556,w/n-.156,.257,1.049,m.ash)
        b(trim,0,.165,89.795,w+.375,.512,.216,m.zinc)
    b,w=m.run(*pts[1],*pts[2])
    portal(b,8.65,g(558.097,349.209)+.104,1.951)
    b(roof,8.655,.958,85.061,4.129,2.052,.177,steel)
    for i in (-1.,1.):
        b(trim,8.661+i*1.636,1.742,83.276,.117,.129,3.424,m.iron)
    # Paired white piers, glazed link and seamed barrel cap on the tower.
    # The 1 m raster resolves a small 97–99 m peak east of the library.
    for y in (326.348,335.279):
        for x in (535.228,538.888):
            block(core,x-.418,x+.418,y-.458,y+.458,80.245,97.341,pale)
        block(clad,535.223,538.869,y-.441,y+.431,89.871,97.321,pale)
        light(face(537.058,y-.458 if y<330 else y+.458,0. if y<330 else pi),
              0,84.06,2.722,5.987,3,steel)
    block(core,535.166,538.875,326.302,335.315,82.241,93.726,cast)
    for x,a in ((538.875,pi/2),(535.166,-pi/2)):
        for j in range(4):
            light(face(x,330.784,a),(j-1.5)*1.837,84.841,1.705,7.692,2,steel)
    def barrel(i,y):
        a=(i/16-.5)*1.955
        return 537.072+3.131*sin(a),y,95.714+3.131*cos(a)
    for i in range(16):
        points=[barrel(i,325.662),barrel(i+1,325.662),barrel(i+1,335.931),barrel(i,335.931)]
        roof.add(points,[(0,1,2,3)],steel)
        roof.stem(points[0],points[-1],.043,.043,m.zinc,6)
        for y in (325.651,335.948):
            roof.stem(barrel(i,y),barrel(i+1,y),.137,.137,m.zinc,8)
    for x,y,w,d in ((540.138,331.034,.86,6.617),(551.329,345.88,6.364,.813),
                    (550.131,321.312,8.689,.826),(562.623,297.851,2.028,.857)):
        m.plant(x,y,w,d,29)

    # Four paired houses step east with the curved street. Establish local
    # axes from each front edge, rather than averaging them into a row.
    def house(x,y,angle,width,depth,ridge,apron,variant):
        b=face(x,y,angle)
        z=g(x,y)+.121
        e=ridge-1.941
        b(core,0,-depth*.5,(z+e-2.597)*.5,width,depth,e-z+2.597,
          sage if variant in (1,2) else m.cream)
        b(clad,0,.028,z+.257,width+.066,.19,.511,edge)
        a,c,_=b.point(0,-depth*.5,0.)
        m.hip(a,c,angle,width,depth,e,1.942,.432,russet)
        for i in (-1.,1.):
            u=i*width*.265
            b(core,u,.492,e-3.556,width*.387,1.163,7.131,cast)
            b(roof,u,.564,e+.066,width*.401,1.382,.216,m.membrane)
            for k in range(2):
                foot=e-5.896+2.986*k
                light(b,u,foot+.588,3.817,1.956,4,bronze,1.101)
                b(trim,u,1.185,foot+.323,width*.394,.281,.187,pale)
                for side in (-1.,1.):
                    b(trim,u+side*(width*.183),1.111,foot+1.492,.153,.133,2.937,m.ash)
            # A narrow entry beside the projecting pair.
            q=b.point(i*1.127,0.,0.)
            portal(b,i*1.127,g(q.x,q.y)+.063,1.048,1)
            b(roof,i*1.132,.761,z+3.107,2.086,1.671,.174,slate)
            b(trim,i*(width*.461),.204,e-3.473,.196,.358,6.839,edge)
        for side in (-1.,1.):
            a,c,_=b.point(side*width*.5,-depth*.5,0.)
            wall=face(a,c,angle+side*pi/2)
            for i in range(3):
                for j in range(2):
                    light(wall,(i-1)*depth*.286,e-5.394+j*2.896,1.322,1.654,2,bronze)
        # Low garden-facing wings step down off the larger duplex volume.
        a,c,_=b.point(0,-depth,0.)
        back=face(a,c,angle+pi)
        h=g(a,c)
        back(core,0,apron*.5,h+.764,12.655,apron,5.64,cast)
        back(roof,0,apron*.5,h+3.659,12.996,apron+.232,.216,slate)
        for side in (-1.,1.):
            back(clad,side*3.07,apron+.136,h+1.396,4.984,.173,2.571,edge)
            for j in range(9):
                back(trim,side*3.07,apron+.248,h+.379+j*.252,4.916,.064,.035,steel)
            light(back,side*3.997,e-2.424,3.335,1.786,3,bronze)
            q=back.point(side*5.292,.523,0.)
            m.plant(q.x,q.y,.783,.537,8)
    for i,(x,y,a,w,d,h,c) in enumerate((
            (528.331,396.839,3.015,17.892,13.244,90.433,10.375),
            (547.363,394.758,2.998,17.726,13.327,90.658,9.794),
            (566.785,391.477,2.963,18.114,13.661,91.183,9.646),
            (585.317,387.371,2.966,17.429,13.894,91.417,9.617))):
        house(x,y,a,w,d,h,c,i)
    # The end pair turns out to the eastern path near door 802.
    wall=face(594.372,382.637,1.398)
    z=g(594.372,382.637)+.043
    wall(core,0,-1.273,z+1.562,3.117,2.546,3.611,cast)
    portal(wall,0,z,1.031,1)
    wall(roof,0,-.781,z+3.418,3.737,3.877,.249,m.membrane)
    return m.publish(((VIEWS[0],554.171,333.341,(537.055,333.814,89.898),17.118),
                      (VIEWS[1],580.795,404.142,(565.811,390.985,84.753),17.981)))
