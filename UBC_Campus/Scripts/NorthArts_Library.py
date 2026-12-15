"""Irving K. Barber Learning Centre, East Mall entrance and north service wing. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

from NorthArts_Detail import out, lettering, glass_canopy

MODULE = "LibraryReturn"
VIEWS = ("LibraryReturnNorth","LibraryReturnEast",)
UIDS = ("VBL10080",)
TAG = "IBLCE | "
SCANS = surfaces(TAG,1.001)


def build(scene):
    m=assembly(scene,TAG,MODULE,"464 | East Mall · Irving K. Barber modern wings",
               "VBL10080, twelve entrance records, UBC Library eastern photograph, August 2024 north view.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    navy=m.paint("Deep blue",(.029,.078,.126),.146,.51)
    blue=m.paint("Reflected blue",(.071,.158,.239),.173,.433)
    dusk=m.paint("Blue overcast",(.092,.139,.187),.164,.478)
    aluminium=m.paint("Silver frame",(.428,.437,.442),.299,.624)
    slate=m.paint("Seal",(.021,.037,.047),.298,.439)
    # The preserved Real_Barber survey volume has an eastern plane at
    # x=96.31 m with projections up to 99.19 m and a 103.73 m parapet.
    # Its west-facing reading room, glass and stairs are unchanged.
    def rack(b,width,base,top,n,rows,key,opaque=False):
        h=top-base
        b(clad,0.,.066,base+h*.5,width,.14,h,slate)
        for j in range(n):
            u=width*((j+.5)/n-.5)
            for k in range(rows):
                z=base+h*(k+.5)/rows
                mat=m.rng.choice([navy,navy,dusk,blue]) if key==slate else m.rng.choice(m.glass[1:4])
                b(m.panes,u,.175,z,width/n-.052,.061,h/rows-.061,mat)
                if m.rng.random()<.111 and not opaque:
                    b(trim,u,.212,z+h/rows*.272,width/n-.122,.015,h/rows*.391,m.panel)
            m.count["lights"]+=rows
        for j in range(n+1):
            u=(j/n-.5)*width
            b(trim,u,.221,(top+base)*.5,.078,.117,h+.08,key)
            if j in (0,n):
                b(trim,u,.269,base+h*.5,.222,.312,h+.331,pale)
        for j in range(rows+1):
            b(trim,0.,.216,base+h*j/rows,width,.104,.071,key)
        b(trim,0.,.16,top+.151,width+.286,.563,.179,aluminium)
        b(trim,0.,.194,base-.095,width+.198,.398,.154,steel)
        m.count["bays"]+=n

    def return_wall(p,q,slots=True,top=103.651):
        b,w=m.run(*p,*q)
        h=top-83.243
        b(clad,0.,.044,top-h*.5,w+.013,.133,h,edge)
        rows=round(h/.817)
        n=max(1,round(w/1.626))
        for j in range(n):
            u=((j+.5)/n-.5)*w
            for k in range(rows):
                b(trim,u,.121,83.243+h*(k+.5)/rows,w/n-.017,.064,h/rows-.018,pale)
        if slots:
            for k in range(4):
                z=86.738+k*4.109
                b(trim,0.,.177,z,.734*w,.069,.695,m.black)
                for j in range(4):
                    b(m.panes,(j-1.5)*w*.178,.223,z,.173*w,.033,.533,m.glass[(k+j)%4])
        b(trim,0.,.136,top,w+.162,.372,.162,aluminium)
        b(trim,0.,.193,89.072,w+.178,.639,.147,pale)

    # Central glazed projection. Two pairs flank the third pair at the
    # UBC entrance pin. The neighbouring bays follow the surveyed returns.
    b=face(99.194,-16.55,pi/2)
    rack(b,15.071,89.079,106.538,10,7,slate,True)
    block(roof,96.219,99.186,-24.113,-8.973,103.452,106.549,m.membrane)
    for y in (-24.1,-9.):
        block(clad,97.729,99.198,y-.11,y+.117,88.932,106.586,pale)
    h=g(99.434,-17.304)+.078
    b(clad,0.,.093,(89.069+h)*.5,15.065,.208,89.069-h,m.black)
    for u in (-3.981,-.754,2.473):
        portal(out(b,.201),u,h,2.238)
        for sign in (-1.,1.):
            b(m.panes,u+sign*1.371,.236,h+1.479,.434,.081,2.828,m.glass[0])
            b(trim,u+sign*1.538,.279,h+1.446,.064,.107,2.956,steel)
    for s in (-1.,1.):
        for j in range(2):
            u=(-.754+s*4.857)+(j+.5)*s*(1.929+.754*s)*.5
            b(m.panes,u,.221,h+1.51,.942+.377*s,.069,2.898,m.glass[1+j])
            b(trim,u,.285,h+1.503,.068,.088,2.986,steel)
    b(trim,0.,.307,h+3.089,15.192,.298,.67,slate)
    lettering(trim,b,-.411,.472,h+3.114,"IRVING K BARBER LEARNING CENTRE",.401,pale,1.185)
    b(trim,0.,.414,h+3.466,15.211,.632,.115,aluminium)
    b(site,-.754,.459,h-.204,10.117,1.103,.408,m.grit)
    for j in range(4):
        b(trim,-.754,.597+j*.082,h+.008,9.627,.025,.018,steel)
    for a,c,x,n in ((-58.,-45.,98.3,9),(-31.3,-24.1,97.901,4),(-8.4,-1.4,97.78,4),
                    (6.8,13.,97.42,4),(16.,22.3,97.46,4),(25.,31.4,97.41,4),
                    (34.4,40.5,97.17,4),(43.3,49.6,97.16,4)):
        x+=.037
        y=(a+c)*.5
        if a==-31.3:
            block(core,96.29,x-.014,a,c,83.225,103.417,edge)
        b=face(x,y,pi/2)
        rack(b,c-a-.107,88.801,103.659,n,6,aluminium)
        b(clad,0.,.121,86.031,c-a,.212,5.363,pale)
        b(trim,0.,.239,88.581,c-a+.084,.468,.231,m.zinc)
        for s in (-1.,1.):
            block(clad,96.254,x+.019,y+s*(c-a)*.5-.056,y+s*(c-a)*.5+.056,88.741,103.794,steel)
        for k in range(n+1):
            b(trim,(k/n-.5)*(c-a),.18,88.204,.116,.431,.684,steel)
    for a,c,x,slot in ((-71.7,-62.6,97.4,False),(-62.6,-58.,96.329,False),
                       (-44.1,-31.3,97.87,True),(-1.4,6.8,96.373,True),
                       (13.,16.,96.382,False),(22.3,25.,96.351,False),
                       (31.4,34.4,96.349,False),(40.5,43.3,96.347,False),
                       (49.6,53.3,96.333,False)):
        return_wall((x,a),(x,c),slot)
    for y,x,n in ((-67.113,97.4,2),(.879,96.373,1)):
        b=out(face(x,y,pi*.5),.271)
        h=g(x+.354,y)+.062
        portal(b,0.,h,n*1.142,n)
        b(site,0.,.273,h-.241,3.184,.797,.481,m.grit)
        glass_canopy(m,b,0.,h+3.082,n*1.228+.535,1.112)
    # Three north boxes, louvred service wall and seven steel bollards.
    # The projecting centre is 1.08 m ahead of the original loft shell.
    block(core,62.982,91.048,51.873,52.349,83.291,103.448,cast)
    block(clad,64.545,79.948,60.378,61.571,88.319,103.57,edge)
    for a,c,y,n in ((62.962,70.741,60.648,5),(70.769,79.941,61.662,6),(83.424,91.055,60.749,5)):
        b=face((a+c)*.5,y,pi)
        rack(b,c-a-.143,88.673,103.651,n,6,aluminium)
        for x in (a,c):
            block(clad,x-.112,x+.101,60.347,y+.212,88.561,103.714,pale)
        b(clad,0.,.094,85.565,c-a,.179,5.873,edge)
    b=face(87.132,60.762,pi)
    h=g(87.132,61.479)+.043
    b(trim,0.,.192,h+1.764,4.758,.221,3.665,m.iron)
    for j in range(22):
        b(m.doors,0.,.288,h+.088+.154*j,4.204,.134,.143,m.white)
    for s in (-1.,1.):
        b(trim,s*2.218,.314,h+1.718,.145,.244,3.516,steel)
    b(site,0.,.362,h-.214,4.647,.819,.431,cast)
    b=face(75.554,61.628,pi)
    b(trim,0.,.218,86.73,8.316,.228,2.873,slate)
    for i in range(22):
        b(trim,0.,.374,85.419+i*.124,8.214,.212,.057,steel)
    for j in range(5):
        b(trim,(j-2)*2.063,.422,86.737,.067,.14,2.776,aluminium)
    for x in (66.251,69.138,73.037,76.694,80.336,83.574,90.353):
        y=62.841
        z=g(x,y)
        core.stem((x,y,z-.148),(x,y,z+.981),.093,.093,m.iron,12)
        trim.stem((x,y,z+.976),(x,y,z+1.031),.094,.037,steel,12)
        trim.stem((x,y,z+.789),(x,y,z+.827),.096,.096,aluminium,12)
    return_wall((62.926,52.173),(48.639,52.173),False)
    b=face(59.137,52.337,pi)
    portal(b,0.,g(59.137,53.216)+.105,1.144,1)
    glass_canopy(m,b,0.,88.182,2.133,1.461)
    return m.publish(((VIEWS[0],80.918,80.117,(80.103,61.134,92.334),17.134),
                      (VIEWS[1],124.683,-19.23,(99.222,-16.373,93.695),20.924)))
