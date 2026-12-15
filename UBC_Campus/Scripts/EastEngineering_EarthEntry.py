"""Main Mall entry and CLT canopy edges, ESB VBL10072.
Uses the same endpoints and 14 eastern bays as Mall_Earth. The underlying
doors remain behind the corrected entrance face. No removals.
"""
from math import atan2, hypot, pi, cos, sin, tau
from mathutils import Vector
from EastEngineering_Facades import Exterior, Face


MODULE = 'EarthEntryDetail'
VIEWS = ('EarthTimber','EarthPortal')
UID = 'VBL10072'
WOOD = 'Architecture/fine_grained_wood_base.jpg'
SCANS = {
    'ESTM | Fir heart': (WOOD,[1.913,1.004,.436]),
    'ESTM | Fir sap': (WOOD,[2.238,1.361,.672]),
    'ESTM | End grain': (WOOD,[1.511,.816,.349]),
    'ESTM | Aggregate': ('Architecture/concrete_wall_007_base.jpg',[.448,.421,.391]),
}


def build(scene):
    e = Exterior(scene,'625 | Earth Sciences · CLT walk and main entrance',MODULE,UID,'ESTM',
                 'UBCV 491, July 2019 UBC Studios CIHM0ogKEICAgICu4tKRgAE, UBC Forestry Wood Tour, Bird Construction and UBC Facilities.',SCANS)
    fir,pale,cut,pebble = e.scans
    al = e.paint('Clear anodized frames',(.592,.618,.622),.331,.466)
    steel = e.paint('Powder coat',(.279,.301,.314),.394,.337)
    charcoal = e.paint('Edge vent',(.031,.038,.047),.43,.218)
    diffuser = e.paint('Warm baffle',(.53,.47,.343),.337,.387)
    gasket = e.paint('Gasket',(.014,.015,.017),.417,.107)
    yellow = e.paint('Automation disk',(.831,.642,.028),.415,.053)
    washed = e.paint('Washed gravel',(.277,.258,.227),.783,.034)
    veneer = e.form('Laminations and arrises')
    joint = e.form('Shoe plates and seats')
    channel = e.form('Open perimeter flashing')
    sleeve = e.form('Cylindrical downlights')
    grain = e.form('Stone drainage strip')
    shop = e.form('Main Mall vestibule')
    frame = e.form('Narrow doors and pressure bars')
    trim = e.form('Door hardware')
    south = (-110.275,-519.479)
    north = (-110.29,-434.82)
    west = (-170.195,-434.777)
    def run(a,b):
        dx,dy = b[0]-a[0],b[1]-a[1]
        return Face(a[0],a[1],atan2(dy,dx)),hypot(dx,dy)
    east,L = run(south,north)
    ret,W = run(north,west)
    stations = [i*L/14. for i in range(15)]
    stations[9] = -465.053-south[1]
    nstations = (0.,4.29,8.676,14.432,19.923,25.986,32.66,39.43,46.21,53.05,W)
    def grade(f,u,d):
        return e.ground(*f.point(u,d,0.).xy)

    # Light bodies below the two flush circles in each existing soffit
    # panel. Each light has its own socket, collar, tapered rim and lens.
    for f,grid in ((east,stations),(ret,nstations)):
        for a,b in zip(grid,grid[1:]):
            w = b-a
            for r in (.29,.71):
                u = a+w*r
                def disk(top,bot,rt,rb,k):
                    sleeve.stem(f.point(u,2.081,top),f.point(u,2.081,bot),rt,rb,k,20)
                disk(99.047,99.001,.117,.115,steel)
                disk(99.006,98.972,.067,.067,charcoal)
                disk(98.98,98.661,.096,.096,steel)
                disk(98.665,98.648,.097,.094,al)
                disk(98.647,98.641,.088,.079,charcoal)
                disk(98.644,98.636,.075,.067,diffuser)
                disk(98.638,98.631,.064,.064,e.opal)
            # Narrow interrupted gap along the exposed outer metal return.
            f.put(channel,(a+b)/2,3.742,99.025,w-.012,.182,.047,al)
            f.put(channel,(a+b)/2,3.842,99.183,w-.016,.025,.281,steel)
            f.put(channel,(a+b)/2,3.665,99.006,w-.021,.083,.023,charcoal)
            count = max(3,round(w/.881))
            for i in range(count):
                u = a+w*(i+.5)/count
                f.put(channel,u,3.618,98.986,.069,.25,.032,steel)
                f.put(channel,u,3.721,98.974,.038,.042,.013,e.alloy)
            # Join lines subdivide the 430 mm modeled soffit courses.
            for i in range(14):
                for r in (1/3.,2/3.):
                    u = a+w*(i+r)/14.
                    f.put(veneer,u,2.105,99.042,.0031,2.691,.0038,cut)
        for i,u in enumerate(grid):
            if f is ret and i==0: continue
            base = grade(f,u,.48)
            # Narrow risers on the flush outer face, side laminations and
            # trimmed edges. The original two bolt pairs remain exposed.
            lo,hi = base+.457,98.54
            for j in range(9):
                colour = (fir,fir,pale,fir,cut,fir,pale,fir,fir)[j]
                f.put(veneer,u+(j-4)*.04,.733,(lo+hi)/2,.0391,.004,hi-lo,colour)
            for sign in (-1,1):
                f.put(veneer,u+sign*.179,.73,(lo+hi)/2,.012,.015,hi-lo,pale)
                for j in range(8):
                    f.put(veneer,u+sign*.189,.339+j*.05,(lo+hi)/2,.004,.0488,hi-lo,(fir,pale,fir,fir)[j%4])
                f.put(joint,u+sign*.209,.505,base+.303,.012,.472,.199,steel)
                for d in (.399,.644):
                    joint.stem(f.point(u+sign*.213,d,base+.328),f.point(u+sign*.225,d,base+.328),.018,.015,al,8)
            f.put(joint,u,.751,base+.246,.432,.028,.016,charcoal)
            f.put(joint,u,.747,base+.424,.394,.019,.021,al)
            f.put(joint,u,.791,98.56,.423,.042,.032,steel)
            for d in (-.132,.132):
                joint.stem(f.point(u+d,.795,98.635),f.point(u+d,.813,98.635),.019,.016,al,8)

    # A thin aggregate drain, not a second walk surface. The bed stops at
    # each timber shoe and at the two concrete landing bays. Sparse stones
    # are individuated close to the public eye, with the scan between them.
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        if i in (8,9): continue
        for j in range(1,4):
            u = a+(b-a)*j/4.
            h = grade(east,u,.391)
            east.put(frame,u,.314,(h+98.551)*.5,.018,.02,98.522-h,gasket)
        a += .224
        b -= .224
        for j in range(14):
            u,v = a+(b-a)*j/14.,a+(b-a)*(j+1)/14.
            zz = [grade(east,s,d) for s,d in ((u,.376),(u,.713),(v,.713),(v,.376))]
            q = [east.point(s,d,height+.022) for (s,d),height in zip(
                ((u,.376),(u,.713),(v,.713),(v,.376)),zz)]
            grain.add(q,[(0,1,2),(0,2,3)],pebble)
            for k in range(13):
                t = e.rng.uniform(.06,.94)
                s = e.rng.uniform(.087,.913)
                c = q[0].lerp(q[3],t).lerp(q[1].lerp(q[2],t),s)
                r = e.rng.uniform(.014,.037)
                contour = [c+Vector((r*.759*cos(jj*tau/5.),r*sin(jj*tau/5.),-.002)) for jj in range(5)]
                grain.add(contour+[c+Vector((.004,0.,r*.685))],
                          [(j1,(j1+1)%5,5) for j1 in range(5)],e.rng.choice((washed,pebble,washed,e.slate)))
    # The photo shows each silver pair near the middle of a full timber
    # bay. Older frames are closer to the centre pier. A new continuous
    # front at d=.66 covers the old bars (furthest d=.634) in these two
    # bays only. Keep the building datum, silver address fascia and posts.
    P,B = east.point,east.put
    for i,s in ((8,-1),(9,1)):
        a,b = stations[i]+.201,stations[i+1]-.201
        mid = (a+b)/2.
        z = grade(east,mid,.391)
        centre = mid-.172
        # Extend into the back of the address header when the graded
        # threshold leaves too little headroom for a separate top light.
        hi = max(96.074,z+2.563)
        B(shop,mid,.648,(z-.053+hi)*.5,b-a,.022,hi-z+.053,gasket)
        B(frame,mid,.699,z+2.504,b-a,.104,.063,al)
        B(frame,mid,.671,z+.044,b-a,.068,.084,steel)
        ends = (a,centre-1.267,centre-.276,centre+.276,centre+1.267,b)
        for j,(left,right) in enumerate(zip(ends,ends[1:])):
            m = (left+right)*.5
            w = right-left
            B(shop,m,.665,z+1.259,w-.021,.023,2.398,e.glass[(j+i)%4])
            B(shop,m,.666,(hi+z+2.531)*.5,w-.014,.019,hi-z-2.531,e.glass[(j+i+1)%4])
            if j not in (1,3):
                B(frame,m,.682,z+.062,w-.004,.038,.114,al)
                continue
            for sign in (-1,1):
                u = m+sign*(w*.5-.079)
                B(frame,u,.683,z+1.253,.154,.071,2.433,al)
                B(frame,u-sign*.079,.689,z+1.239,.011,.031,2.17,gasket)
                B(frame,u+sign*.058,.719,z+1.262,.009,.014,2.402,steel)
            for h,t in ((.105,.154),(.944,.107),(2.389,.175)):
                B(frame,m,.687,z+h,w-.292,.073,t,al)
                B(frame,m,.707,z+h-t*.5,w-.291,.039,.009,steel)
            sign = -1 if j==1 else 1
            for h in (.182,1.218,2.281):
                t = m+sign*.448
                trim.stem(P(t,.726,z+h-.064),P(t,.726,z+h+.064),.016,.016,steel,12)
            t = m-sign*.391
            for h in (.804,1.151):
                trim.stem(P(t,.715,z+h),P(t,.802,z+h),.011,.011,al,12)
            trim.stem(P(t,.802,z+.774),P(t,.802,z+1.181),.013,.013,steel,14)
            if s==1 and j==3:
                trim.stem(P(m,.679,z+1.106),P(m,.687,z+1.106),.09,.09,yellow,24)
                B(trim,m,.688,z+1.106,.168,.003,.014,gasket)
        for u in ends[1:-1]:
            B(frame,u,.673,(hi+z+2.531)*.5,.024,.019,hi-z-2.531,gasket)
        e.box('Vestibule '+str(i),P(mid,.546,z+1.26),(b-a,.267,2.606),east.R)
    # Short push plate bollard just beyond the north pair. The high and
    # low plates share a narrow metal shaft and a thin base casting.
    u = stations[9]+4.247
    d = 1.352
    h = grade(east,u,d)
    B(trim,u,d,h+.527,.14,.145,1.04,steel)
    B(trim,u,d,h+.046,.199,.194,.057,al)
    B(trim,u,d,h+1.056,.159,.157,.025,al)
    for q in (.333,.892):
        B(trim,u,d+.076,h+q,.112,.021,.114,e.navy)
        trim.stem(P(u,d+.087,h+q),P(u,d+.101,h+q),.044,.044,al,16)
    e.box('Operator post',P(u,d,h+.536),(.151,.15,1.075),east.R)
    e.stats['east_joint_garden_m'] = [-110.285,-465.053]
    e.stats['reference_panos'] = ['CIHM0ogKEICAgICu4tKRgAE','CIHM0ogKEICAgICu4vya_QE','CIHM0ogKEICAgIDa_e2RYA']
    return e.finish(((VIEWS[0],-107.776,-450.834,(-109.423,-460.221,97.554),19.6),
                     (VIEWS[1],-103.882,-464.864,(-109.593,-465.149,95.44),16.5)))
