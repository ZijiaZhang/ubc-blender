"""Carey campus buildings at Iona Drive and Wesbrook Mall. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "CareyCentre"
VIEWS = ("CareyFront","CareyHallFront","TimothyFront",)
UIDS = ("VBL10257","VBL10208","VBL10450",)
TAG = "CAREY | "
SCANS = surfaces(TAG,1.052)


def build(scene):
    m=assembly(scene,TAG,MODULE,"294 | Chancellor · Carey campus",
               "UBC CRYC, CRYH, TMHL. Pins 782, 283, 400 and 89. DP22001 A-7.02 and A-7.03. CRYC1 planned only.",
               UIDS,SCANS,residential=True)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    rose=m.paint("Clay",(.371,.242,.202),.762,.046)
    bronze=m.paint("Brass",(.548,.319,.097),.461,.354)
    blue=m.paint("Ceramic",(.03,.055,.15),.291,.251)
    pewter=m.paint("Seam",(.214,.236,.282),.412,.466)
    # Carey Centre. The 2022 permit drawings include the existing building
    # datum chain and soffit measured against the new south wing.
    z=87.38
    levels=(z,90.67,93.67,96.30,98.93)
    block(core,511.336,527.16,238.936,271.149,83.74,101.372,rose)
    block(core,511.318,526.111,271.143,274.779,83.897,101.375,cast)
    block(core,511.144,526.855,221.694,238.949,83.593,101.363,rose)
    block(core,527.113,544.169,229.299,245.734,83.731,94.157,cast)
    block(core,529.704,544.173,245.708,247.932,83.731,94.141,rose)
    block(roof,526.996,544.499,228.978,248.182,94.119,94.368,m.membrane)
    m.hip(519.066,254.973,pi/2,39.726,15.878,101.363,1.849,1.129,pewter)
    m.hip(519.007,230.705,pi/2,18.158,15.791,101.364,1.891,1.157,pewter)
    block(core,508.362,519.675,232.421,238.929,83.682,105.094,cast)
    block(core,506.555,508.397,232.512,235.864,83.446,102.884,edge)
    block(roof,508.23,519.794,232.326,239.065,105.077,105.273,steel)
    for i,h in enumerate(levels):
        for x,y,a in ((506.555,234.181,-pi/2),(507.471,232.512,0.),(507.471,235.864,pi)):
            w=3.073 if a<0 else 1.639
            b=face(x,y,a)
            light(b,0,h+.194,w,2.46 if i<2 else 2.278,3 if a<0 else 1,steel)
            b(trim,0,.167,h+.075,w+.555,.464,.179,pale)
    # Projecting upper pairs with slightly deeper vertical side cheeks.
    for j in range(7):
        y=242.377+j*4.491
        b=face(511.336,y,-pi/2)
        for i,h in enumerate(levels):
            if i==0 and j==0:
                continue
            d=.081
            if i in (2,3):
                b(clad,0,.356,h+1.312,3.512,.795,2.647,m.cream)
                d=.786
            light(b,0,h+.572,2.526 if i in (2,3) else 1.944,1.578,3,steel,d=d)
            if i in (2,3):
                b(trim,0,.81,h+.191,3.453,.099,.333,edge)
                for t in (-1.,1.):
                    b(trim,t*1.747,.816,h+1.306,.058,.148,2.667,steel)
        for i in range(3):
            b(trim,0,.025,91.21+i*.646,4.476,.089,.099,m.cream)
    for x,y,a,n,pitch,skip in ((527.16,258.414,pi/2,7,3.467,1),
            (518.714,274.779,pi,4,3.541,0),(519.004,221.694,0.,4,3.562,0),
            (511.144,227.01,-pi/2,3,3.356,0),(544.169,238.607,pi/2,5,3.411,0),
            (535.609,229.299,0.,5,3.221,0),(536.924,247.932,pi,4,3.293,0)):
        b=face(x,y,a)
        for i,h in enumerate(levels[:2] if x>529 else levels):
            if i<skip: continue
            for j in range(n):
                light(b,(j-(n-1)*.5)*pitch,h+.593,pitch*.62,1.516,3,steel)
            b(trim,0,.047,h+.174,n*pitch,.153,.196,pale)
    block(roof,508.072,511.482,238.927,271.449,90.415,90.564,steel)
    for j in range(25):
        y=239.261+j*1.317
        block(trim,508.095,511.422,y-.063,y+.063,90.238,90.419,pewter)
    for j in range(5):
        x,y=508.392,243.493+j*6.792
        m.rail.stem((x,y,g(x,y)-.078),(x,y,90.44),.064,.064,pewter,10)
    b=face(511.336,240.478,-pi/2)
    portal(b,0,z,2.292)
    block(site,509.462,511.475,239.045,242.018,z-2.939,z,m.deck)
    bottom=g(507.627,240.487)+.03
    n=max(3,round((z-bottom)/.155))
    for i in range(n):
        block(site,509.469-(i+1)*.315,509.476-i*.315,239.274,241.709,bottom-.428,
              z+(bottom-z)*i/n,m.deck)
    for y in (239.282,241.688):
        m.guard((509.497,y,z),(509.467-.315*n,y,bottom))
    m.plant(505.908,236.457,.772,4.301,31)
    m.plant(507.012,231.933,1.913,.688,18)

    # The documented low Carey Hall and pinched glass link remain here.
    # CRYC1 is the planned Lot 40 replacement on the same parcel.
    z=g(554.706,229.689)+.092
    for x0,x1,y0,y1,h in ((551.216,565.35,229.328,242.273,90.671),
                         (551.62,564.089,242.268,249.513,90.627),
                         (551.521,568.257,252.225,264.574,90.472),
                         (551.526,566.581,264.56,274.065,90.364),
                         (553.152,566.548,274.041,277.365,90.364),
                         (556.944,559.808,249.509,252.237,90.183)):
        block(core,x0,x1,y0,y1,84.038,h,cast)
        block(roof,x0-.328,x1+.344,y0-.346,y1+.341,h-.01,h+.179,m.membrane)
        block(trim,x0-.351,x1+.38,y0-.379,y1+.378,h-.138,h-.007,edge)
    for x,y,a,n,step,h in ((551.414,239.477,-pi/2,5,3.595,90.62),
            (565.35,235.79,pi/2,3,3.6,90.67),(564.089,245.784,pi/2,2,3.158,90.61),
            (551.521,263.114,-pi/2,6,3.283,90.35),(568.257,258.409,pi/2,3,3.442,90.44),
            (566.581,270.958,pi/2,3,3.586,90.34),(559.86,277.365,pi,4,3.097,90.34),
            (561.475,229.328,0.,2,3.61,90.65)):
        b=face(x,y,a)
        for j in range(n):
            u=(j-(n-1)*.5)*step
            light(b,u,h-2.406,step*.703,1.697,3,steel,d=.27 if a==-pi/2 else .08)
            b(trim,u,.148,h-.503,step-.012,.472,.116,pewter)
    for x,y,h in ((554.706,229.328,z),(561.191,252.225,g(561.191,252.014)+.066)):
        b=face(x,y,0.)
        portal(b,0,h,1.816)
        b(roof,0,.801,h+3.105,3.862,1.714,.209,steel)
    m.plant(561.692,228.301,4.761,.653,26)

    # Timothy Hall, Lot 42. Convert the DP section chain from geodetic feet.
    low=284.5*.3048
    datums=[v*.3048 for v in (295.,304.25,313.5,322.75,332.)]
    top=341.25*.3048
    cap=351.583*.3048
    pts=[(500.587,166.916),(515.149,166.88),(515.882,180.945),
         (523.505,212.624),(502.305,212.804),(502.244,205.79),(500.509,205.79)]
    # Break the kinked footprint into two convex parts so the cap remains planar.
    m.prism(core,[pts[0],pts[1],pts[2],(514.738,205.79),pts[6]],low-2.454,top,cast)
    m.prism(core,[(514.44,180.948),pts[2],pts[3],(514.339,212.702)],low-2.46,top,cast)
    m.prism(core,[pts[5],(514.773,205.79),(514.79,212.702),pts[4]],low-2.454,top,cast)
    for i in (0,1,2,3,4,6):
        b,w=m.run(*pts[i],*pts[(i+1)%7])
        for z in datums:
            b(trim,0,.048,z,w+.065,.122,.078,m.cream)
        b(trim,0,.083,top-.118,w+.054,.241,.22,pale)
        if i in (0,3,4,6):
            centers={0:[-3.635,.117],3:[-2.375,1.566],4:[0.],6:[-14.637,-5.336,2.327,9.917]}[i]
        else:
            centers=[-3.126,3.574] if i==1 else [-9.112,-1.342,5.626,11.512]
        for u in centers:
            width=1.967 if (i==1 or (i==2 and u==5.626)) else 3.549
            for level,z in enumerate(datums):
                light(b,u,z+.33,width,1.904,3 if width>2 else 2,steel)
                b(trim,u,.264,z+2.396,width+.696,.688,.137,pale)
                b(clad,u,.078,z+.084,width,.175,.451,m.cream)
                if i in (0,3):
                    for side in (-1,1):
                        b(trim,u+side*width*.411,.165,z+1.349,.096,.104,2.772,blue)
        # The south end of the ground level is cut into the rising grade.
        if i in (3,4,6):
            b(roof,0,.641,datums[0]-.138,w+.771,1.963,.257,m.membrane)
            b(trim,0,1.623,datums[0]-.155,w+.767,.161,.239,pale)
    block(core,501.369,514.837,167.807,207.392,top-.041,cap-.187,rose)
    m.prism(core,[(514.829,184.864),(521.879,211.639),(503.491,211.718),
                  (503.36,184.864)],top-.015,cap-.184,rose)
    block(roof,499.877,515.962,166.43,207.191,cap-.235,cap,m.membrane)
    m.prism(roof,[(499.856,187.412),(517.872,187.412),(524.195,213.939),
                  (501.23,213.994)],cap-.219,cap,pewter)
    for x,y,a,n,pitch in ((501.369,186.93,-pi/2,9,4.011),(508.087,167.807,0.,3,3.691),
                          (512.69,211.717,pi,4,4.112),(514.837,176.061,pi/2,4,3.913)):
        b=face(x,y,a)
        for j in range(n):
            light(b,(j-(n-1)*.5)*pitch,top+.448,pitch*.81,1.806,3,m.black)
    b,w=m.run(514.829,184.864,521.879,211.639)
    for j in range(6):
        light(b,(j-2.5)*4.32,top+.448,3.579,1.806,3,m.black)
    # Glazed vertical band, gold blade, roof screen and a street-level shelter.
    block(core,499.483,501.692,199.135,203.902,low-.051,cap+.282,m.iron)
    for z in datums+[top]:
        b=face(499.483,201.519,-pi/2)
        light(b,0,z+.09,4.19,2.613,5,m.steel)
        b(trim,0,.256,z,4.917,.659,.127,pale)
    block(trim,499.063,500.13,198.702,199.158,datums[0]-.118,cap+.574,bronze)
    for j in range(16):
        block(trim,506.171+j*.379,506.239+j*.379,191.281,191.454,cap,cap+1.837,steel)
    block(roof,506.548,511.377,191.47,195.43,cap-.026,cap+1.593,edge)
    b=face(500.509,204.628,-pi/2)
    portal(b,0,g(500.29,204.695)+.057,1.483)
    for i in range(6):
        light(face(513.08,212.719,pi),-7.166+i*2.946,low+.476,2.671,2.169,2,steel,d=.16)
    m.plant(498.428,191.449,1.026,10.621,61)
    return m.publish(((VIEWS[0],493.481,242.538,(511.214,241.311,94.253),18.317),
                      (VIEWS[1],553.586,216.748,(555.516,229.33,89.091),21.174),
                      (VIEWS[2],480.339,218.054,(503.132,202.112,96.944),18.792)))
