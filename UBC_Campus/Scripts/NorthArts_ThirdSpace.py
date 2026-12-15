"""Third Space Commons, 6363 Biological Sciences Road. Pending user testing."""
from math import pi, sin, cos, atan2, hypot

from NorthArts_Architecture import assembly, surfaces

MODULE = "ThirdSpace"
VIEWS = ("ThirdSpaceFront","ThirdSpaceNorth",)
UIDS = ("VBL10447",)
TAG = "THSP | "
SCANS = surfaces(TAG,1.004)
SCANS[TAG+"Ash"]=("Architecture/fine_grained_wood_base.jpg",[.547,.669,.807])


def build(scene):
    m=assembly(scene,TAG,MODULE,"414 | Biological Sciences Road · Third Space Commons",
               "THSP VBL10447, entrance 52, Accoya, Ledcor, Third Quadrant and UBC Sustainability.",
               UIDS,SCANS,residential=False)
    block,face,g,light,portal=m.block,m.face,m.g,m.light,m.portal
    core,trim,roof,clad,site=m.core,m.trim,m.roof,m.cladding,m.terrace
    steel,pale,edge,cast=m.steel,m.pale,m.edge,m.cast

    zinc=m.paint("Folded aluminium",(.743,.759,.771),.379,.302)
    cedar=m.paint("Sash cedar",(.432,.208,.076),.439,.077)
    deep=m.paint("Stained door",(.157,.066,.032),.485,.057)
    pv=m.paint("Monocrystalline",(.026,.059,.117),.228,.337)
    grid=m.paint("Cell edges",(.209,.26,.336),.321,.338)
    x0,x1=-204.873,-198.021
    y0,y1=-452.751,-426.874
    xx,yy=(x0+x1)*.5,(y0+y1)*.5
    z=g(x1,-442.569)+.758
    eave=z+3.196
    block(core,x0,x1,y0,y1,z-.372,eave,m.ash)
    block(core,x0+.282,x1-.289,y0+.223,y1-.285,88.233,z-.267,m.black)
    block(roof,x0-.163,x1+.163,y0-.2,y1+.21,eave-.123,eave+.041,steel)
    # Charcoal vertical boards, distinct grains and separate shadow seams.
    for p,q in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        b,w=m.run(*p,*q)
        n=round(w/.157)
        for j in range(n):
            u=((j+.5)/n-.5)*w
            b(clad,u,.012,z+1.384,w/n-.008,m.rng.uniform(.041,.078),3.403,m.ash)
            b(trim,u-w/(2*n),.014,z+1.384,.011,.052,3.403,m.black)

    # The short flat south nose turns into the long PV incline. A folded
    # aluminium valley separates this pitch from the shorter north gable.
    rise=[(-450.806,eave+.093),(-441.332,98.804),(-437.341,96.051),
          (-430.602,98.568),(-426.719,96.319)]
    for (a,za),(b,zb) in zip(rise,rise[1:]):
        def high(y):
            return za+(zb-za)*(y-a)/(b-a)
        def end(x):
            return [(x,a,eave-.146),(x,b,eave-.146),(x,b,zb),(x,a,za)]
        roof.add(end(x0-.117)+end(x1+.117),[(3,2,1,0),(4,5,6,7),(3,7,6,2),(1,2,6,5),(0,4,7,3)],zinc)
        for i in range(20):
            x=x0-.121+i*(x1-x0+.244)/19
            roof.stem((x,a,za+.031),(x,b,zb+.031),.027,.027,zinc,5)
        n=round((b-a)/.341)
        for side,x in ((-1,x0-.132),(1,x1+.132)):
            for i in range(n):
                y=a+i*(b-a)/n
                block(roof,x-.032,x+.034,y-.017,y+.017,eave-.181,high(y),zinc)
            roof.stem((x,a,za+.02),(x,b,zb+.02),.053,.053,zinc,5)
            block(trim,x-.046,x+.049,a,b,eave-.228,eave-.117,steel)
        roof.stem((x0-.182,a,za+.047),(x1+.182,a,za+.047),.064,.064,zinc,6)
        if a==rise[0][0]:
            for row,count in enumerate((5,5,5,3)):
                y=b-.924-1.791*row
                for j in range(count):
                    x=xx+(j-(count-1)*.5)*1.067
                    def node(u,v,h=.173):
                        return (x+u,y+v,high(y+v)+h)
                    pts=[node(u,v) for u,v in ((-.508,-.861),(.508,-.861),(.508,.861),(-.508,.861))]
                    roof.add(pts,[(0,1,2,3)],pv)
                    for p,q in zip(pts,pts[1:]+pts[:1]):
                        roof.stem(p,q,.024,.024,m.zinc,4)
                    for t in range(1,6):
                        u=.508*(t/3-1)
                        roof.stem(node(u,-.846,.18),node(u,.846,.18),.005,.005,grid,4)
                    for t in range(1,10):
                        v=.861*(t/5-1)
                        roof.stem(node(-.497,v,.181),node(.497,v,.181),.005,.005,grid,4)
    east=face(x1,-442.569,pi/2)
    east(m.doors,0,.092,z+1.206,2.226,.252,2.504,m.black)
    for s in (-1.,1.):
        v=s*.494
        east(m.doors,v,.236,z+1.176,.976,.085,2.352,deep)
        for a,h in ((.668,.819),(1.721,.987)):
            east(m.panes,v,.281,z+a,.709,.036,h,m.glass[2 if s<0 else 3])
        east(trim,s*.109,.31,z+1.129,.066,.104,.297,m.zinc)
        east(trim,s*.167,.384,z+1.169,.152,.066,.027,steel)
        east(trim,s*1.022,.208,z+1.196,.082,.244,2.402,deep)
    east(trim,0,.236,z+2.41,2.103,.242,.122,deep)
    east(trim,-1.036,.272,z+2.586,.147,.08,.126,m.iron)
    east(trim,1.377,.181,z+1.092,.092,.211,.963,steel)
    m.count["doors"]+=1
    for u in (-3.715,-2.257):
        east(trim,u,.096,z+1.573,1.303,.171,1.489,m.ash)
        light(east,u,z+.927,1.046,1.274,1,m.white,.142)
    # Reclaimed painted frames sit inside the broader oiled timber grid.
    south=face(xx,y0,0.)
    south(trim,0,.091,z+1.397,6.241,.173,2.68,m.black)
    for j in range(6):
        u=(j-2.5)*.991
        for k,(h,top) in enumerate(((.158,.884),(1.064,1.968),(2.111,2.616))):
            if (j,k) in ((0,1),(2,0),(4,1)):
                south(clad,u,.241,z+(h+top)*.5,.92,.149,top-h,cedar)
            else:
                light(south,u,z+h,.871,top-h,1 if k<2 else 2,m.white,.188)
    for j in range(7):
        south(trim,(j-3)*.991,.313,z+1.411,.093,.117,2.731,cedar)
    for h in (.091,.974,2.038,2.684):
        south(trim,0,.309,z+h,6.061,.129,.139,cedar)
    west=face(x0,yy,-pi/2)
    for y,w in ((-432.692,3.891),(-446.096,2.676)):
        light(west,yy-y,z+.737,w,1.578,3,m.white,.097)
        for side in (-1.,1.):
            west(clad,yy-y+side*w*.409,.251,z+1.563,w*.171,.106,1.623,m.panel)
    north=face(xx,y1,pi)
    light(north,-.944,z+1.24,2.638,1.12,2,m.white,.078)

    # Timber stair wraps around the south corner. An inclined walk carries
    # the landing north to grade beside the building.
    a,b=-450.786,-437.894
    block(site,x1,x1+2.052,a,b,z-.447,z,m.ash)
    for i in range(14):
        block(trim,x1+.022+.147*i,x1+.029+.147*i,a,b,z-.004,z+.006,m.black)
    for i in range(4):
        dx=2.052+(4-i)*.362
        top=z-(4-i)*.153
        block(site,x1,x1+dx,a-(4-i)*.362,b,89.99,top,m.ash)
        block(trim,x1+dx-.037,x1+dx+.036,a-(4-i)*.362,b,top-.039,top+.007,edge)
        block(trim,x1,x1+dx,a-(4-i)*.362-.025,a-(4-i)*.362+.038,top-.037,top+.006,edge)
    for y in (-441.287,-438.015):
        h=g(x1+3.71,y)
        p=[(x1+1.457,y,z),(x1+1.976,y,z),(x1+3.639,y,h+.043)]
        for j,t in enumerate(p):
            if j!=1:
                x,c,k=t
                m.rail.stem(t,(x,c,k+.901),.026,.026,steel,8)
        for (x,c,k),(u,d,v) in zip(p,p[1:]):
            m.rail.stem((x,c,k+.901),(u,d,v+.901),.031,.031,steel,9)
    m.rail.stem((x1+.155,a+.291,z+.894),(x1+.155,a-1.632,z+.211),.028,.028,steel,8)
    t=-428.405
    h=g(x1+1,t)+.048
    verts=[(x,y,k) for y,k in ((b,z),(t,h)) for x in (x1+.022,x1+2.052)]
    site.add(verts+[(x,y,k-.357) for x,y,k in verts],[(0,1,3,2),(4,6,7,5),(0,4,5,1),
             (2,3,7,6),(0,2,6,4),(1,5,7,3)],m.ash)
    for x in (x1+.131,x1+1.983):
        m.guard((x,b,z),(x,t,h))
    m.plant(xx,y0-.483,5.767,.654,42,.183,.486)
    return m.publish(((VIEWS[0],-185.974,-456.417,(-198.446,-443.281,94.627),19.483),
                      (VIEWS[1],-186.066,-423.927,(-198.085,-435.239,94.745),23.643)))
