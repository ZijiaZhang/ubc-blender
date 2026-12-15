"""West Flag Pole Plaza northern parkade shelter, additive v071.
The existing plaza deck and paths through it remain at their original grade.
"""
from math import asin, cos, pi, sin, tau

from Campus_Access import group
from Maquette import Form
from StreetStudies_Stadium import RoadDetail
import Garden_Materials as gm

MODULE = 'FlagBoard'
VIEWS = ('FlagDirectory', 'FlagCanopy')
UIDS = ('VBL10054',)
TAG = 'Flag Board | '
SCANS = {}


def build(scene):
    col = group(scene,'633 | Flag Pole Plaza · west shelter',MODULE)
    col['sources'] = 'PARR VBL10054, hardscape 684 and 754, route 1385, August 2024 Google, July 2019 UBC Studios.'
    col['source_uids'] = UIDS[0]
    col['status'] = 'Pending user testing'
    col['research'] = 'Documentation/Research/NorthArts_FlagBoard.md'
    site = RoadDetail(scene,col,(-100.,256.,87.),TAG,684)
    z,put,hit = site.z,site.put,site.block
    metal,fixing,glass,kerb,guard,case,display = [Form() for _ in range(7)]

    def finish(name,rgb,r=.416,m=.0):
        k = TAG+name
        gm.basic(k,rgb,r,m,k)
        return k

    graphite = finish('Steel',(.082,.092,.107),.352,.428)
    lip = finish('Satin aluminium',(.263,.282,.306),.286,.619)
    dark = site.use('Street | Black gasket')
    concrete = site.use('Garden | Coping',2.523)
    silver = site.use('Garden | Aluminium')
    ink = finish('Indigo',(.015,.024,.052),.438,.217)
    enamel = finish('Blue fascia',(.019,.057,.252),.279,.247)
    glass_key = site.use('Arrival | Laminated glass')
    card = finish('Cream card',(.729,.706,.593),.762)
    leaf = finish('Park print',(.161,.351,.174),.716)
    sand = finish('Sand print',(.462,.326,.193),.747)
    rust = finish('Red print',(.555,.071,.031),.681)
    teal = finish('Sea print',(.078,.238,.266),.657)

    # Route 6776 terminates at the surveyed, open stair entrance. Leave the
    # east side approach clear all the way from the plaza to the rose beds.
    cx = -103.273
    xs = (cx-1.565,cx+1.565)
    ys = (251.917,255.182,258.447,261.712)
    ymin,ymax = 250.661,263.037
    middle = .5*(ymin+ymax)
    base = z(cx,ys[0])+.014
    eave = base+2.816

    # Both faces of each steel H-post have flanges, small end plates and
    # visible anchorage. Only the columns and guards get physical volumes.
    for x in xs:
        for y in ys:
            grade = z(x,y)
            plinth = grade+.108
            kerb.box((x,y,grade-.036),(.481,.507,.288),concrete)
            fixing.box((x,y,plinth+.014),(.347,.376,.028),graphite)
            for i in (-1,1):
                for j in (-1,1):
                    u,v = x+.131*i,y+.147*j
                    fixing.stem((u,v,plinth+.027),(u,v,plinth+.035),.026,.026,lip,12)
                    fixing.stem((u,v,plinth+.034),(u,v,plinth+.055),.019,.019,graphite,6)
                    fixing.stem((u,v,plinth+.054),(u,v,plinth+.061),.011,.011,silver,8)
            top = eave-.184
            h = top-plinth-.027
            metal.box((x,y,top-h*.5),(.022,.204,h),graphite)
            for s in (-1,1):
                metal.box((x,y+s*.105,top-h*.5),(.235,.022,h),graphite)
                fixing.box((x+s*.102,y,top-.136),(.011,.188,.261),graphite)
            metal.box((x,y,top+.013),(.278,.288,.029),graphite)
            metal.box((x,y,eave+.092),(.113,.093,.141),graphite)
            fixing.box((x,y,eave+.057),(.221,.147,.026),lip)
            hit('Steel pier',(x,y,(grade+top)*.5),(.236,.233,top-grade))
        metal.box((x,middle,eave-.061),(.163,ymax-ymin-.044,.205),graphite)
        for v in (-.155,.038):
            metal.box((x,middle,eave+v),(.218,ymax-ymin-.036,.019),graphite)

    # True circular sections. The edge trims run in the tangent direction,
    # and the transparent roof spans meet at transverse rubber gaskets.
    half = 1.882
    rise = .733
    radius = (half*half+rise*rise)/(2*rise)
    sweep = asin(half/radius)
    centre_z = eave+rise-radius
    def arc_point(t,y,r):
        return (cx+(radius+r)*sin(t),y,centre_z+(radius+r)*cos(t))

    def arch(form,y0,y1,r0,r1,k,steps=32):
        pts = []
        faces = []
        for i in range(steps+1):
            a = sweep*(2*i/steps-1.)
            pts.extend(arc_point(a,y,r) for y,r in ((y0,r0),(y1,r0),(y1,r1),(y0,r1)))
            if i:
                start = 4*(i-1)
                for j in range(4):
                    p,q = start+j,start+(j+1)%4
                    faces.append((p,q,q+4,p+4))
        n = 4*steps
        faces += [(0,3,2,1),(n,n+1,n+2,n+3)]
        form.add(pts,faces,k)

    for y in (ymin,ymax,*ys):
        arch(metal,y-.044,y+.044,-.126,.006,graphite)
        arch(fixing,y-.051,y+.051,-.016,.029,lip)
        arch(fixing,y-.054,y+.054,-.137,-.119,graphite)
    stations = [ymin,*ys,ymax]
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        n = 1 if i in (0,4) else 3
        for j in range(n):
            y1 = a+(b-a)*j/n
            y2 = a+(b-a)*(j+1)/n
            arch(glass,y1+.006,y2-.006,.009,.022,glass_key)
            if j:
                arch(fixing,y1-.011,y1+.011,-.008,.028,dark)
    for s in (-1,1):
        x = cx+s*half
        for h,r,k in ((-.034,.078,lip),(-.067,.063,graphite)):
            metal.stem((x,ymin,eave+h),(x,ymax,eave+h),r,r,k,16)
        for y in (ymin+.056,*ys,ymax-.056):
            fixing.stem((x,y-.021,eave-.034),(x,y+.021,eave-.034),.082,.082,graphite,16)
            fixing.box((x-s*.146,y,eave-.094),(.219,.077,.064),graphite)
            fixing.stem((x+s*.075,y,eave-.034),(x+s*.09,y,eave-.034),.015,.015,silver,7)
    for t in (-.415,0.,.415):
        metal.stem(arc_point(t,ymin,-.079),arc_point(t,ymax,-.079),.034,.034,graphite,10)

    # Open rose-garden stair enclosure. The two lowered grab rails run into
    # the original grade. The underground parking level stays outside scope.
    def fence(a,b):
        x,y = a
        u,v = b
        dx,dy = u-x,v-y
        length = abs(dx)+abs(dy)
        n = max(1,round(length/1.56))
        def p(t,h):
            return (x+t*dx,y+t*dy,base+h)
        for h,r in ((.163,.019),(.995,.02),(1.068,.033)):
            guard.stem(p(0,h),p(1,h),r,r,graphite,10)
        for i in range(n+1):
            t = i/n
            ground = z(*p(t,0)[:2])-base
            guard.box(p(t,.553),(.038,.038,1.018),graphite)
            fixing.stem(p(t,ground-.036),p(t,.117),.034,.034,graphite,9)
            fixing.stem(p(t,.104),p(t,.142),.068,.068,lip,10)
        for i in range(round(length/.125)):
            t = (i+.5)/round(length/.125)
            guard.box(p(t,.575),(.018,.018,.849),graphite)
        for i in range(n*3):
            t = (i+.5)/(3*n)
            bottom = min(z(*p(t,0)[:2])-.154,base-.146)
            kerb.box(p(t,(bottom-base+.112)*.5),
                     (abs(dx)/(3*n)+(.158 if dy else -.006),
                      abs(dy)/(3*n)+(.158 if dx else -.006),base+.112-bottom),concrete)
        hit('Perimeter pickets',p(.5,.523),(abs(dx)+.06,abs(dy)+.06,1.106))

    west,east = xs[0]+.168,xs[1]-.168
    lower,upper = ys[1]+.127,ys[-1]-.105
    for x in (west,east):
        fence((x,lower),(x,upper))
    fence((west,upper),(east,upper))
    for x in (west+.134,cx,east-.134):
        grade = z(x,lower-.327)
        for h in (.677,.931):
            chain = [(x,lower-.344,base+h-.084)]
            for j in range(1,7):
                t = j*pi/12.
                chain.append((x,lower-.26-.084*cos(t),base+h-.084+.084*sin(t)))
            chain.append((x,lower+.049,base+h))
            chain.append((x,lower+2.462,base+h-1.584))
            for a,b in zip(chain,chain[1:]):
                guard.stem(a,b,.026,.026,graphite,11)
        guard.stem((x,lower-.344,grade-.071),(x,lower-.344,base+.848),.028,.028,graphite,10)
        fixing.stem((x,lower-.344,grade-.03),(x,lower-.344,grade+.046),.089,.087,lip,15)
        if x==cx:
            hit('Central grab rail',(x,lower+.301,base+.417),(.086,1.357,.915))

    # Case in the western leg of the first bay. Plane normal points toward
    # the island. The three leaves and fascia fit between the actual flanges.
    x0 = xs[0]+.049
    y0 = (ys[0]+ys[1])*.5
    def sheet(f,u,v,depth,w,h,t,k):
        f.box((x0+depth,y0+u,base+v),(t,w,h),k)
    sheet(case,0,1.442,0,2.962,.876,.112,graphite)
    sheet(case,0,1.931,.018,2.976,.207,.184,enamel)
    sheet(case,0,2.047,.017,2.989,.029,.221,lip)
    sheet(case,0,1.821,.072,2.979,.034,.103,ink)
    sheet(case,0,1.023,.077,2.974,.052,.103,graphite)
    for s in (-1,1):
        sheet(case,s*1.542,1.521,-.026,.178,.068,.065,graphite)
        sheet(case,s*1.542,1.135,-.026,.178,.068,.065,graphite)
        sheet(case,s*1.475,1.932,.014,.021,.209,.2,ink)
    for u in (-1.448,-.318,.725,1.448):
        sheet(case,u,1.433,.071,.047,.794,.064,ink)
        for h in (1.113,1.761):
            fixing.stem((x0+.104,y0+u,base+h),(x0+.114,y0+u,base+h),.009,.009,silver,8)
    for a,b in ((-1.448,-.318),(-.318,.725),(.725,1.448)):
        sheet(case,.5*(a+b),1.426,.062,b-a-.054,.741,.009,ink)
        sheet(glass,.5*(a+b),1.426,.099,b-a-.055,.748,.005,glass_key)
        for h in (1.136,1.704):
            sheet(fixing,a+.018,h,.111,.018,.077,.016,lip)
        fixing.stem((x0+.102,y0+b-.057,base+1.41),
                    (x0+.114,y0+b-.057,base+1.41),.016,.016,lip,14)
    hit('Directory case',(x0,y0,base+1.525),(.158,2.961,1.055))

    # Original diagram of the plaza, Main Mall, and the beds beyond the
    # turnaround. No notices, photographs, or reproductions of artwork.
    def graphic(u,h,w,t,k,d=.078):
        sheet(display,u,h,d,w,t,.004,k)
    graphic(-.883,1.43,1.047,.681,card,.071)
    graphic(-.883,1.681,.986,.113,teal,.076)
    graphic(-.883,1.158,.985,.04,ink,.076)
    for u in (-.973,-.793):
        for h in (1.551,1.608):
            graphic(u,h,.147,.04,leaf,.081)
    for u,v,w,h in ((-1.246,1.517,.148,.118),(-1.153,1.563,.099,.067),
                    (-.548,1.532,.208,.126),(-1.224,1.301,.177,.192),
                    (-.504,1.287,.159,.172),(-.672,1.276,.112,.112)):
        graphic(u,v,w,h,sand)
    graphic(-.883,1.238,.035,.114,leaf)
    for i in range(36):
        def dot(j,r):
            return (x0+.081,y0-.883+r*cos(j*tau/36),base+1.403+r*sin(j*tau/36))
        display.stem(dot(i,.082),dot(i+1,.082),.008,.008,ink,5)
    for u,h,r,k in ((-.883,1.403,.066,leaf),(-1.021,1.473,.024,rust)):
        display.stem((x0+.080,y0+u,base+h),(x0+.087,y0+u,base+h),r,r,k,20)
    for u,h,w,t,c in ((.012,1.405,.458,.624,rust),(.458,1.544,.271,.344,card),
                      (1.102,1.464,.458,.575,teal)):
        graphic(u,h,w,t,c)
        graphic(u,h+t*.338,w*.777,t*.084,ink if c==card else card,.085)
        for j in range(4):
            graphic(u-w*.046,h-t*(j*.107-.078),w*(.684-.068*(j%3)),t*.036,
                    ink if c==card else card,.085)
    put('H sections and rolled beams',metal)
    put('Clips anchors and caps',fixing)
    put('Laminated vault and directory panes',glass)
    put('Pier feet and guard kerbs',kerb,.005)
    put('Pickets and returned handrails',guard)
    put('Blue fascia and three display frames',case,.003)
    put('Plaza and garden diagram',display)
    result = site.finish([
        (VIEWS[0],(-102.788,251.335),(-104.756,y0),1.527,24.55),
        (VIEWS[1],(-94.891,244.261),(cx,255.97),1.849,25.863)])
    result.update(uids=list(UIDS),shelters=1,columns=8,notice_cases=1)
    return result
