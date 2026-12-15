"""Graduate Centre, Thea Koerner House and ornamental pool. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "KoernerHouse"
VIEWS = ("TheaFront","TheaCourt",)
UIDS = ("VBL10249",)
TAG = "THEA | "
SCANS = surfaces(TAG,0.987)


def build(scene):
    m=assembly(scene,TAG,MODULE,"334 | Crescent Road · Thea Koerner House",
               "UBC THEA VBL10249, 2016 statement of significance, hard 754 and 668, pool VWF10020, 23 door records, HRDEM.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    timber=m.paint("Oiled timber",(.168,.081,.046),.648,.05)
    ochre=m.paint("Octagon",(.319,.119,.068),.71,.019)
    railcap=m.paint("Anodised",(.098,.083,.071),.374,.449)
    pool=m.paint("Pool",(.074,.191,.196),.127,.574)
    pavers=[m.paint("Brick "+str(i),rgb,.681,.014) for i,rgb in enumerate(
        ((.398,.197,.119),(.317,.165,.117),(.461,.248,.162),(.364,.181,.108)))]
    # Original 1961 north block and the inset entrance level beneath it.
    # Upper slabs are part of the collision mesh, leaving the porch open.
    block(core,-218.058,-185.454,256.427,272.641,88.597,93.342,pale)
    block(core,-216.212,-187.273,258.174,271.801,78.943,88.623,cast)
    block(core,-205.892,-198.039,256.424,258.212,84.353,88.625,m.iron)
    block(core,-216.118,-187.294,258.291,270.654,93.281,96.811,m.cream)
    block(roof,-217.24,-186.155,257.196,271.744,96.737,96.969,m.membrane)
    block(roof,-217.301,-186.113,257.111,271.817,96.544,96.741,pale)
    block(roof,-213.702,-190.555,262.312,266.039,96.914,97.278,ochre)
    for x in (-216.891,-211.721,-206.512,-197.143,-191.918,-186.725):
        for y in (257.155,271.899):
            h=g(x,y)
            block(core,x-.202,x+.202,y-.201,y+.201,h-.576,88.607,pale)
            block(trim,x-.268,x+.268,y-.262,y+.262,h-.044,h+.166,edge)
    # Three facades of heavy timber screens over the glazing grid.
    for x,y,a,n in ((-201.754,256.427,0.,78),(-218.058,264.543,-pi/2,39),
                    (-185.454,264.543,pi/2,39)):
        b=face(x,y,a)
        w=32.61 if a==0 else 16.21
        k=13 if a==0 else 7
        for i in range(k):
            light(b,(i-(k-1)*.5)*w/k,89.127,w/k-.15,3.414,2,railcap)
        for j in range(n):
            u=(j-(n-1)*.5)*w/n
            b(trim,u,.539,90.794,.146,.542,3.974,timber if j%7 else m.warm)
            for h in (89.143,92.478):
                b(trim,u,.428,h,.185,.729,.157,railcap)
                b(trim,u,.821,h,.056,.031,.053,steel)
        for h in (88.914,92.747):
            b(clad,0,.471,h,w+.413,.427,.187,m.ash)
        b(trim,0,.451,93.166,w+.539,1.318,.435,pale)
        b(trim,0,.262,88.661,w+.394,.958,.229,pale)
    for j in range(14):
        u=(j-6.5)*2.272
        light(face(-201.755,272.641,pi),u,88.914,2.174,3.837,2,railcap)
    for x,y,a,w,n in ((-201.729,258.291,0.,28.342,11),(-201.729,270.654,pi,28.342,11),
                       (-216.118,264.51,-pi/2,12.19,5),(-187.294,264.51,pi/2,12.19,5)):
        b=face(x,y,a)
        for j in range(n):
            u=(j-(n-1)*.5)*w/n
            if a==0. and j in (1,8):continue
            light(b,u,93.954,1.454 if j%3 else 2.164,2.116,2,railcap)
        b(trim,0,.693,96.422,w+1.212,1.723,.184,pale)
    for y,a in ((271.801,pi),(258.174,0.)):
        b=face(-201.724,y,a)
        for i in range(11):
            if a==0. and i in (3,4,5,6,7):continue
            if a==pi and i in (6,10):continue
            light(b,(i-5)*2.468,85.713,2.219,2.508,2,steel)
            if a==pi:light(b,(i-5)*2.468,82.134,2.083,2.643,2,steel)
    z=g(-201.831,256.428)+.058
    b=face(-201.831,256.424,0.)
    portal(b,0,z)
    for side in (-1.,1.):
        light(b,side*2.415,z+.084,2.43,2.729,2)
    # The cluster on the east face records multiple leaves of adjacent
    # openings. Set separates at the upper landing and lower garden path.
    for y,h,w in ((260.375,85.338,2.351),(264.538,81.933,2.326)):
        portal(face(-187.273,y,pi/2),0,h,w)
    for x in (-205.362,-215.131):
        portal(face(x,271.801,pi),0,g(x,272.206)+.107,1.846)

    # 1971 south wing has its own offset level and a flat glazed connector.
    for x0,x1,y0,y1,h in ((-238.617,-203.767,230.272,245.456,86.264),
                          (-233.396,-215.628,245.433,254.181,86.194),
                          (-215.69,-210.123,245.446,256.461,88.782),
                          (-210.141,-207.562,247.157,254.291,88.655),
                          (-233.319,-208.973,232.063,244.861,89.958)):
        block(core,x0,x1,y0,y1,76.541,h,pale)
        block(roof,x0-.187,x1+.174,y0-.211,y1+.206,h-.069,h+.124,m.membrane)
    for x,y,a,w,n in ((-221.143,232.063,0.,24.119,12),(-233.317,238.472,-pi/2,12.638,6),
                      (-208.973,238.472,pi/2,12.677,6),(-221.143,244.862,pi,24.151,12)):
        b=face(x,y,a)
        for i in range(n):
            light(b,(i-(n-1)*.5)*w/n,86.822,w/n-.149,2.573,2,railcap)
        for j in range(n*4):
            u=(j-(n*4-1)*.5)*w/(n*4)
            b(trim,u,.471,88.073,.138,.458,3.289,timber)
        b(trim,0,.414,89.861,w+.512,1.122,.217,pale)
    for x in (-233.062,-208.438):
        portal(face(x,230.272,0.),0,g(x,230.241)+.046,1.784)
    for x in (-228.778,-225.233,-221.71,-218.15,-214.594,-211.077):
        light(face(x,230.272,0.),0,82.686,2.928,2.319,3)
    portal(face(-238.617,238.575,-pi/2),0,79.27,2.157)
    portal(face(-232.089,254.181,pi),0,80.183,1.998)
    portal(face(-207.562,250.312,pi/2),0,85.378,1.832)
    for j in range(5):
        light(face(-224.47,254.181,pi),(j-2)*2.325,82.53,2.128,2.643,2)
    for j in range(4):
        light(face(-203.767,237.864,pi/2),(j-1.5)*3.242,83.114,2.564,2.336,2)
    block(roof,-209.944,-205.917,246.405,256.563,88.354,88.618,edge)

    # Surveyed pool VWF10020 is L-shaped. Its southern notch faces the walk.
    surface=84.717
    for x0,x1,y0,y1 in ((-192.744,-184.847,230.867,241.277),
                        (-192.744,-190.62,228.531,230.866)):
        block(site,x0,x1,y0,y1,83.741,surface-.022,edge)
        block(clad,x0,x1,y0,y1,surface-.036,surface+.021,pool)
    outline=[(-192.745,241.288),(-192.745,228.521),(-190.618,228.528),
             (-190.618,230.87),(-184.784,230.87),(-184.784,241.288)]
    for p,q in zip(outline,outline[1:]+outline[:1]):
        wall,w=m.run(*p,*q)
        wall(site,0,.052,84.51,w+.179,.298,.927,pale)
        wall(trim,0,.035,85.02,w+.187,.339,.156,cast)
    # The courtyard lies over the existing sloped ground. Paving surfaces
    # sample each TIN corner. Stepped risers use the same two end datums.
    for x0,x1,y0,y1,n,r in ((-201.231,-193.086,229.53,241.409,4,6),
                            (-203.734,-195.067,245.639,256.321,4,5),
                            (-194.721,-185.62,245.639,256.321,4,5)):
        for j in range(r):
            for i in range(n):
                a=x0+(x1-x0)*i/n
                c=y0+(y1-y0)*j/r
                w=(x1-x0)/n
                d=(y1-y0)/r
                for u,v,s,t,key in ((a,c,.095,d,pale),(a+.095,c,w-.095,.096,pale),
                         (a+.098,c+.098,w-.101,d-.101,m.rng.choice(pavers))):
                    verts=[(x,y,g(x,y)+.024) for x,y in ((u,v),(u+s,v),(u+s,v+t),(u,v+t))]
                    clad.add(verts,[(0,1,2),(0,2,3)],key)
                for k in range(1,9):
                    u=a+.101+(w-.101)*k/9
                    trim.stem((u,c+.106,g(u,c+.106)+.03),(u,c+d-.013,g(u,c+d-.013)+.03),
                              .007,.007,edge,4)
    lo,hi=84.426,85.548
    for j in range(7):
        h=lo+(j+1)*(hi-lo)/7
        block(site,-201.299,-194.804,241.48+j*.559,242.05+j*.559,83.769,h,m.deck)
        block(trim,-201.293,-194.806,241.452+j*.559,241.543+j*.559,h-.063,h+.006,pale)
    for x in (-201.199,-197.884,-194.891):
        m.guard((x,241.412,lo),(x,245.498,hi))
    for y in (232.421,235.558,238.707):
        h=g(-201.471,y)
        block(clad,-201.799,-201.226,y-1.485,y+1.485,h+.357,h+.467,cast)
        for s in (-1.,1.):
            block(trim,-201.697,-201.305,y+s*1.203-.087,y+s*1.203+.089,h-.274,h+.372,m.iron)
    for x,y,w,d in ((-202.815,236.16,1.047,9.723),(-193.316,243.08,2.37,1.003),
                    (-183.616,236.506,.683,9.981),(-219.894,227.612,9.331,.943)):
        m.plant(x,y,w,d,35)
    return m.publish(((VIEWS[0],-197.568,232.116,(-201.353,257.115,90.614),21.064),
                      (VIEWS[1],-190.926,247.237,(-209.532,247.138,87.343),17.222)))
