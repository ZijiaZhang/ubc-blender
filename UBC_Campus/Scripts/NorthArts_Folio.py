"""Folio at Iona Drive, Chancellor Mews and Chancellor Boulevard. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "FolioHall"
VIEWS = ("FolioFront","FolioMews",)
UIDS = ("VBL10309","VBL10316","VBL10291",)
TAG = "FOLIO | "
SCANS = surfaces(TAG,1.052)


def build(scene):
    m=assembly(scene,TAG,MODULE,"344 | Chancellor · Folio",
               "UBC FOL1 FOL2 FOL3, pin 61, sectional DSM and DTM, photographs of 5955 Iona Drive.",
               UIDS,SCANS,residential=True)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    clay=m.paint("Salmon brick",(.425,.276,.208),.672,.013)
    grey=m.paint("Cladding",(.387,.419,.423),.481,.137)
    slate=m.paint("Standing seam",(.13,.153,.162),.389,.486)
    amber=m.paint("Louvres",(.357,.151,.058),.538,.105)
    def deck(wall,u,h,w):
        wall(clad,u,.696,h,w+.327,1.641,.187,slate)
        wall(m.rail,u,1.398,h+.564,w,.046,.914,m.panel)
        for s in (-1.,1.):
            wall(m.rail,u+w*.5*s,.796,h+.564,.044,1.239,.916,m.panel)
            wall(m.rail,u+w*.5*s,.776,h+1.104,.053,1.318,.061,m.iron)
            for d in (.216,1.404):
                wall(m.rail,u+w*.5*s,d,h+.571,.065,.065,1.127,m.iron)
        wall(m.rail,u,1.409,h+1.106,w+.077,.064,.065,m.iron)

    def run(x,y,a,n,pitch,top,levels,seed):
        wall=face(x,y,a)
        for j in range(n):
            u=(j-(n-1)*.5)*pitch
            style=(j+seed)%5
            for i in range(levels):
                z=top-3.023*(levels-i)
                if style==1:
                    light(wall,u,z+.211,pitch*.739,2.316,3,m.iron)
                    if i:deck(wall,u,z,pitch*.769)
                elif style==2:
                    wall(clad,u,.313,z+1.561,pitch-.097,.729,3.028,m.cream)
                    light(wall,u-.27,z+.731,pitch*.523,1.762,2,m.iron,.758)
                    light(wall,u+.381*pitch,z+1.442,pitch*.15,.911,1,steel,.752)
                else:
                    wall(clad,u,.056,z+1.553,pitch-.047,.183,3.01,grey)
                    light(wall,u,z+.638,pitch*.693,1.953,3,steel,.174)
                    wall(trim,u,.161,z+.126,pitch-.094,.102,.053,steel)
            if style==1:
                wall(trim,u-pitch*.416,1.126,top-levels*1.473,.196,.226,levels*3.017,slate)
        wall(roof,0,.386,top,n*pitch+.597,1.523,.201,m.membrane)
        wall(trim,0,.385,top-.125,n*pitch+.592,1.496,.077,pale)
    def mass(x0,x1,y0,y1,h,key):
        block(core,x0,x1,y0,y1,77.432,h,key)
        block(roof,x0-.354,x1+.381,y0-.287,y1+.309,h-.079,h+.173,m.membrane)
    # Light brick front with a four-storey screen below a raked parapet.
    mass(480.343,489.199,299.471,320.229,96.277,m.cream)
    mass(489.184,498.263,298.095,320.231,96.224,m.cream)
    mass(498.232,514.394,297.313,321.632,96.231,cast)
    mass(489.235,512.217,320.177,344.417,96.283,cast)
    mass(488.271,514.133,344.301,367.787,93.492,m.cream)
    mass(498.408,514.128,367.745,368.717,93.456,cast)
    block(roof,496.569,507.607,343.37,351.468,93.532,97.878,edge)
    block(roof,496.278,507.982,343.135,351.758,97.842,98.031,slate)
    # Entry crown falls toward the regular apartment block.
    pts=[(479.347,298.163,99.339),(497.779,296.846,96.654),
         (497.779,313.106,96.654),(479.347,313.106,99.339)]
    roof.add(pts+[(x,y,h-.223) for x,y,h in pts],
             [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],slate)
    roof.add([(480.335,299.473,96.269),(496.974,298.047,96.251),
              (496.974,298.047,96.639),(480.335,299.473,99.059)],[(0,1,2,3)],m.cream)
    block(core,480.323,489.218,299.471,312.038,96.215,97.592,m.cream)
    z=g(485.123,301.35)+.066
    wall=face(485.123,299.471,0.)
    portal(wall,0,z,1.99)
    for side in (-1.,1.):
        light(wall,side*1.895,z+.146,1.449,2.663,2,m.iron)
        wall(clad,side*2.984,.451,z+6.574,.262,1.038,13.016,m.ash)
    for i in range(4):
        low=z+3.016+i*2.854
        light(wall,0,low,5.557,1.752,4,slate)
        wall(clad,0,.095,low-.489,5.583,.242,.881,m.ash)
        for k in range(4):
            wall(trim,0,.557,low+.157+k*.484,5.744,.565,.095,amber)
        for k in range(5):
            wall(trim,0,.229,low-.813+k*.142,5.548,.038,.021,m.warm)
    wall(roof,0,1.872,z+3.468,7.141,3.891,.163,slate)
    block(core,481.357,482.913,298.195,299.47,82.215,97.537,m.cream)
    block(core,488.253,489.241,298.032,299.49,82.209,97.324,m.cream)
    run(493.73,298.095,0.,2,4.383,96.217,4,2)
    run(506.291,297.313,0.,4,3.962,96.219,4,4)
    for x,y,a,n,p,h,k in ((480.343,309.866,-pi/2,5,4.026,96.277,2),
            (484.774,320.229,pi,2,4.212,96.277,4),(489.235,332.269,-pi/2,6,3.908,96.283,1),
            (488.271,356.011,-pi/2,5,4.219,93.492,3),(514.394,309.461,pi/2,6,3.894,96.231,2),
            (512.217,332.964,pi/2,5,4.386,96.283,1),(514.133,356.074,pi/2,6,3.837,93.492,0),
            (493.288,367.787,pi,2,4.869,93.492,1),(506.26,368.717,pi,4,3.807,93.456,0)):
        run(x,y,a,n,p,h,4,k)
    for x0,x1 in ((480.018,483.736),(486.554,488.704)):
        block(site,x0,x1,296.628,297.242,z-1.082,z+1.051,cast)
        block(trim,x0-.043,x1+.051,296.592,297.289,z+1.031,z+1.177,pale)
        for i in range(4):
            block(trim,x0+.017,x1-.026,296.611,296.634,z+.175+i*.221,z+.193+i*.221,edge)
    m.guard((486.841,296.598,z),(486.841,299.332,z))
    for x in (492.622,502.894,512.132):
        m.plant(x,295.831,3.229,.699,24,.412,.665)
    # FOL2 attaches to CHHT at x 471.1, so the shared end has no exposed panels.
    mass(471.129,486.779,353.781,367.721,91.208,cast)
    mass(486.734,487.953,355.892,367.764,91.169,cast)
    run(478.911,353.781,0.,4,3.79,91.209,3,2)
    for j in range(3):
        x=474.074+j*5.382
        b=face(x,367.722,pi)
        h=g(x,367.7)+.589
        portal(b,1.106,h,1.081,1)
        light(b,-.913,h+.536,2.316,1.763,2,m.iron)
        for i in range(2):
            light(b,0,85.962+2.736*i,3.896,1.914,3,m.iron)
            b(trim,0,.213,85.878+2.736*i,4.324,.147,.137,amber)
        for i in range(4):
            b(site,1.106,.208+i*.337,h-.456-i*.074,1.91,.364,.911-i*.148,m.deck)
        b(roof,1.097,.847,h+3.146,2.333,1.992,.194,slate)
        m.plant(x+.891,368.645,1.651,.526,12,.382,.694)

    # Separate Chancellor Boulevard duplexes, taller flanking roofs around
    # the two lower central ones. Keep clear slots between the short returns.
    for i,(x,y,d,w,h) in enumerate(((430.689,403.336,16.531,16.374,89.847),
            (450.871,404.466,17.466,17.334,87.86),(470.988,403.743,17.429,17.577,88.056),
            (492.218,402.634,19.403,16.238,90.087))):
        e=h-(2.67 if i in (0,3) else .267)
        mass(x-w*.5,x+w*.5,y-d,y,e,m.cream if i in (0,3) else cast)
        if i in (0,3):
            m.hip(x,y-d*.5,pi/2,d,w,e+.096,h-e,.463,slate)
        b=face(x,y,pi)
        for side in (-1.,1.):
            pos=x-side*1.712
            z=g(pos,y)+.153
            portal(b,side*1.712,z,1.047,1)
            b(roof,side*1.703,.738,z+3.108,2.276,1.883,.21,slate)
            for j in range(2):
                light(b,side*5.11,e-5.392+2.846*j,3.21,1.847,3,m.iron)
                b(clad,side*5.113,.137,e-5.719+j*2.846,3.323,.312,.444,m.ash)
            light(b,side*1.712,e-2.277,1.537,1.565,2,steel)
            wall=face(x+side*w*.5,y-d*.5,side*pi/2)
            for j in (-1.,0.,1.):
                for k in range(2):
                    light(wall,j*(d*.316),e-5.375+2.847*k,1.702,1.679,2,m.iron)
            m.plant(x+side*5.456,y+1.132,2.883,.887,14,.341,.636)
        x0=(425.925,441.912,461.891,482.701)[i]
        x1=(439.41,459.378,479.096,496.547)[i]
        y0=(379.41,379.071,378.452,377.341)[i]
        h0=g((x0+x1)*.5,y0)+3.523
        block(core,x0,x1,y0,y-d+.162,76.507,h0,clay)
        block(roof,x0-.145,x1+.149,y0-.163,y-d+.286,h0-.031,h0+.224,m.membrane)
        for j in range(2):
            b=face(x0+(x1-x0)*(.251+j*.499),y0,0.)
            b(clad,0,.141,h0-1.886,5.092,.293,2.572,slate)
            for k in range(9):
                b(trim,0,.322,h0-3.018+k*.273,5.007,.082,.048,steel)
            light(face(x0+(x1-x0)*(.251+j*.499),y-d,0.),0,e-2.307,3.428,1.581,3)
    return m.publish(((VIEWS[0],481.193,282.515,(490.123,298.228,90.517),18.842),
                      (VIEWS[1],477.922,374.435,(481.474,366.808,85.827),14.896)))
