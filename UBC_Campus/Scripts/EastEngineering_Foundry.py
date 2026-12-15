"""Additive street and roof detailing for the Forward and Design buildings."""
from math import ceil, cos, pi, sin

from EastEngineering_Facades import Exterior, Face
from EastEngineering_Streetside import Streetside

MODULE = 'FoundryDetail'
VIEWS = ('ForwardLane','DesignWest')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'FORWX | Loading apron': (CAST,[1.316,1.201,1.062]),
    'FORWX | Step edges': (CAST,[1.551,1.522,1.421]),
    'FORWX | Design paving': (CAST,[1.138,1.17,1.193]),
}


def _threshold(e,s,mat):
    # Make up the low side of the approach only. Much of the TIN on
    # the other side of the opening already rises above the old sill.
    corners = [(-148.946,-616.191,94.307),(-148.354,-616.191,94.267),
               (-148.354,-615.451,94.267),(-148.946,-615.451,94.307)]
    s.pad.add([(x,y,93.95) for x,y,z in corners]+corners,
              [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    for i in range(4):
        x = -148.912+i*.028
        s.edges.box((x,-615.918,94.308-(x+148.946)*.068),(.012,.483,.008),s.pewter)
    east = Face(-149.642,-615.543,pi/2)
    east.put(s.small,.661,.134,95.396,.152,.109,.249,e.steel)
    east.put(s.small,.661,.196,95.397,.134,.031,.201,s.pewter)
    east.put(s.small,.661,.218,95.421,.084,.022,.087,e.navy)
    east.put(s.small,.661,.221,95.332,.107,.012,.011,e.opal)
    for side in (-1,1):
        east.put(s.small,.667*side,.682,97.065,.123,1.342,.081,e.steel)
        east.put(s.small,.667*side,.854,97.018,.073,.531,.029,e.opal)

    # East service threshold on the south wall, just above the driveway.
    x,y = -152.914,-620.247
    h = e.ground(x,y)+.019
    last = -622.194
    t = e.ground(x,last)+.01
    w = 1.547
    start = -621.019
    s.pad.box((x,(start+y)/2,h-.368),(w,y-start,.736),mat)
    p = [(x-w/2,last,t),(x+w/2,last,t),(x+w/2,start,h),(x-w/2,start,h)]
    # Continuous walking surface sits inside the stepped leading edges.
    s.pad.add(p,[(0,1,2,3)],mat)
    for j in range(4):
        j0 = start-(j+1)*(start-last)/4
        k = h+(t-h)*j/4
        s.edges.box((x,j0+(start-last)/8,k-.207),(w,(start-last)/4+.002,.414),mat)
        s.edges.box((x,j0+.023,k-.02),(w+.001,.05,.041),s.pewter)
    xx = x-w*.5+.058
    s.rail((xx,start,h),(xx,last,t),.914,0)
    s.rail((xx,y-.083,h),(xx,start,h),.914,0)
    s.wall_light(Face(x,y,0.),-.884,-.039,h+2.576)


def _foundry(e,s):
    walk,step,_ = e.scans
    _threshold(e,s,step)
    # West entrance 133. The five-storey return is the dark recess
    # immediately over the door, between two tall plain brick piers.
    f = Face(-182.199,-643.91,0.)
    bronze = e.paint('Oxidised lintel',(.118,.083,.048),.379,.539)
    for i in range(5):
        lo = 94.874+i*4.41
        e.window(f,-.898,.898,lo,lo+3.978,2,2,.109,bronze)
        for u in (-1.019,1.019):
            f.put(e.frames,u,.167,lo+1.968,.16,.4,4.391,bronze)
        f.put(s.edges,0.,.197,lo-.049,2.269,.392,.106,step)
    s.wall_light(f,1.394,.131,93.094)
    e.pavement(-185.229,-179.356,-645.419,-643.943,walk,.876)
    s.channel((-184.941,-645.372),(-179.517,-645.372))
    # Only event 1348 sits on the exposed east-side face, between
    # the north pair of piers and below the existing window sill.
    x,y = -166.602,-625.2488
    h = e.ground(-166.5175,y)+.023
    f,_ = e.door('1348',x,y,pi/2,1,bronze,False,.962,h)
    f.put(e.frames,0.,.207,h+1.674,.362,.036,.689,e.black)
    e.pane(f,0.,.229,h+1.677,.313,.636,True)
    f.put(s.edges,0.,.312,h+2.572,1.626,.667,.077,e.zinc)
    s.wall_light(f,.913,.143,h+2.086)
    e.pavement(-166.588,-164.492,-626.534,-623.874,walk,.866)
    e.pavement(-160.427,-153.699,-622.284,-620.157,walk,1.331)
    e.pavement(-152.133,-148.463,-622.284,-620.157,walk,1.331)
    s.channel((-160.384,-622.231),(-153.775,-622.231))
    e.stats['forward_aperture_row'] = 5


def _design(e,s):
    roof = 109.7026
    ivory = e.paint('Roof screen',(.652,.672,.675),.371,.399)
    ice = e.paint('Metal seam',(.521,.55,.569),.475,.414)
    fins = e.form('Design Centre roof screening')
    def screen(x,y,angle,w):
        f = Face(x,y,angle)
        n = ceil(w/1.82)
        for i in range(n):
            u = (i+.5)*w/n
            f.put(fins,u,.0,roof+.772,w/n-.016,.093,1.381,ivory)
            for j in range(7):
                f.put(fins,(i+(j+.5)/7)*w/n,.054,roof+.787,.023,.038,1.354,ice)
        for j in range(n+1):
            u = j*w/n
            f.put(fins,u,-.086,roof+.698,.069,.148,1.561,ice)
            f.put(fins,u,-.105,roof-.018,.276,.377,.072,e.slate)
            if not j%2:
                e.span(fins,f.point(u,-.168,roof+1.148),
                       f.point(u,-.737,roof-.015),.041,.052,e.zinc)
        f.put(fins,w*.5,0.,roof+1.484,w+.083,.19,.073,ivory)
        e.box('Design Centre roof enclosure',f.point(w*.5,0.,roof+.739),(w,.115,1.534),f.R)
    screen(74.087,-684.371,0.,24.21)
    screen(101.746,-684.371,0.,6.212)
    screen(107.958,-684.371,pi/2,13.547)
    screen(107.958,-670.824,pi,33.871)
    screen(74.087,-670.824,-pi/2,13.547)
    # Keep clear of the v018 pair of air handlers and three standpipes.
    for x,y,w,d,h in ((75.995,-677.09,2.242,3.87,2.227),(85.515,-680.446,6.177,1.742,1.897),
                      (93.189,-677.594,5.904,3.583,1.381)):
        e.body.box((x,y,roof+h*.5-.029),(w,d,h),ice)
        fins.box((x,y,roof+h-.017),(w+.116,d+.113,.065),ivory)
        f = Face(x,y-d/2,0.)
        e.grille(f,0.,roof+h*.507,w-.218,h-.379,11)
        for i in range(2):
            a = x+(i-.5)*w*.461
            r = min(w*.188,d*.346)
            for dz,rad,m in ((.053,r,e.zinc),(.098,r*.867,e.black),(.154,r*.211,e.zinc)):
                fins.stem((a,y,roof+h+.015),(a,y,roof+h+dz),rad,rad,m,16)
            for j in range(6):
                dx,dy = r*.863*cos(pi*j/6),r*.863*sin(pi*j/6)
                e.span(fins,(a-dx,y-dy,roof+h+.125),(a+dx,y+dy,roof+h+.125),.019,.031,e.alloy)
    # Rainwater leaders at the west perimeter, entirely within the
    # planted return of the existing stairs. Maintain workshop access.
    for y in (-684.421,-671.109):
        x = 66.882
        g = e.ground(x,y)
        fins.stem((x,y,g-.085),(x,y,roof-.517),.053,.053,e.zinc,12)
        for j in range(7):
            z = g+.247+j*2.164
            fins.stem((x,y,z),(x,y,z+.062),.075,.075,e.alloy,12)
            fins.box((x+.106,y,z+.034),(.197,.055,.033),e.zinc)
    s.carts(65.582,-681.491,-pi/2,3)
    e.pavement(66.611,109.991,-669.79,-667.796,e.scans[2],1.24)
    s.channel((91.683,-668.213),(100.226,-668.213))
    e.stats['design_screen_opening_m'] = [98.297,101.746]


def build(scene):
    e = Exterior(scene,'Forward service lane and Design roof',MODULE,'VBL10044','FORWX',
                 'VBL10044, VBL10064, UBC door centres 132, 133, 376, 1348. EDC roof plan, HRDEM, west stair and south lane imagery.',SCANS)
    e.stats['other_uids'] = ['VBL10064']
    s = Streetside(e)
    _foundry(e,s)
    _design(e,s)
    return e.finish(((VIEWS[0],-159.143,-629.171,(-166.364,-625.341,92.134),26.),
                     (VIEWS[1],60.934,-692.879,(67.612,-681.313,100.179),23.)))
