"""Acadia modular buildings, public street elevations from permit DP19002."""
from math import atan2, ceil, pi

from EastEngineering_Facades import Exterior, Face, edge


MODULE = 'RevelstokeMall'
UID = 'VBL10372'
VIEWS = ('SalmoStreet','RevelstokeWest','RevelstokeNorth')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'MCC1 | Graphite cement board': (CAST,[.428,.439,.46]),
    'MCC1 | Panel variation': (CAST,[.535,.521,.513]),
    'MCC1 | Light grey apron': (CAST,[1.113,1.142,1.201]),
    'MCC1 | Soffit': (CAST,[1.574,1.599,1.62]),
}
MCC1 = (
    ((735.4524,-1271.9356),0.285146,29.5501,16.1486,[
        (751.8384,-1275.3105),(747.3189,-1260.1241),(719.0027,-1268.3436),(723.5452,-1283.8401),
        (734.3953,-1280.6109),(733.3662,-1277.1508),(747.3393,-1272.9919),(748.3386,-1276.3524),
    ]),
)
MCC2 = (
    ((802.5553,-1298.0408),0.399850,33.7355,16.5304,[
        (816.1193,-1296.8418),(811.3848,-1285.5765),(783.8006,-1296.9939),(790.2419,-1312.2089),
        (793.9799,-1310.6379),(792.4444,-1306.9866),(805.8116,-1301.3685),(807.3239,-1304.9656),
        (821.3019,-1299.0912),(819.7208,-1295.3274),
    ]),
)
MCC3 = (
    ((832.9379,-1269.1291),0.001867,25.7389,16.7273,[
        (845.6265,-1277.4690),(845.7917,-1260.7414),(820.0531,-1260.8779),(820.0838,-1277.3151),
    ]),
)


def build(scene):
    e = Exterior(scene,'Revelstoke and Salmo',MODULE,UID,'MCC1',
                 'UBC campus outlines, DP19002 Architectural A2.01, A2.02, A2.03, ROC Modular',SCANS)
    e.stats['other_uids'] = ['VBL10373','VBL10375']
    graphite,grey,concrete,soffit = e.scans
    reveal = e.paint('Panel joints',(.046,.042,.043),.651,.169)
    grey_metal = e.paint('Parapet',(.181,.193,.201),.375,.493)
    folded = e.paint('Window hoods',(.372,.361,.344),.437,.316)
    pale = e.paint('Birch reflection',(.53,.563,.538),.264,.386)
    panels = e.form('Vertical fluted siding')
    drip = e.form('Folded caps')
    hood = e.form('Glazed hoods')
    foliage = e.form('Street groundcover')
    green = e.paint('Kinnikinnick',(.104,.148,.032),.659,.054)
    dark = e.paint('Salal',(.052,.102,.023),.735,.036)
    # The short ends and the mirrored pair have different rhythms. Quantities
    # describe glazing groups on outward-facing elevations, in local metres.
    for j,(part,base) in enumerate(zip((MCC1[0],MCC2[0],MCC3[0]),(97.263,97.628,97.971))):
        (x,y),angle,w,d,ring = part
        roof = base+4.29
        e.prism(ring,base-1.237,base+.103,concrete)
        e.prism(ring,base+.103,roof,graphite)
        frame = Face(x,y,angle)
        for i in range(len(ring)):
            f,L = edge(ring,i)
            f.put(drip,L*.5,.033,roof-.045,L+.092,.172,.124,grey_metal)
            f.put(drip,L*.5,.018,roof-.157,L,.112,.068,reveal)
            f.put(drip,L*.5,.045,base+.109,L,.108,.064,e.zinc)
            n = ceil(L/.519)
            for k in range(n):
                u = L*(k+.5)/n
                f.put(panels,u,.016,base+2.147,L/n-.019,.031,4.014,
                      grey if k%7 in (2,3) else graphite)
                f.put(panels,u+L/(2*n),.027,base+2.149,.024,.054,4.034,reveal)
            if L<3.202:
                continue
            az = atan2(f.R[1][0],f.R[0][0])-angle
            side = round(2*az/pi)%4
            if side==2 and L>19:
                pattern = ([.047,.204,.366,.51,.655,.854,.928],
                           [.079,.225,.353,.508,.646,.825,.954],
                           [.079,.245,.421,.58,.748,.909])[j]
                peaks = ([.494,1.17,1.774,1.774,1.172,.993,1.774],
                         [1.774,.993,1.172,1.774,1.774,1.17,.494],
                         [1.798,1.798,1.798,1.798,1.798,1.798])[j]
                bands = [(L*t,1.086 if h<1.25 else 2.123,base+2.957-h,h)
                         for t,h in zip(pattern,peaks)]
            elif side in (1,3) and L>9.053:
                bands = [(L*.167,2.281,base+.962,1.726),
                         (L*.528,1.028,base+1.408,1.262),
                         (L*.812,1.456,base+2.046,.587)]
            elif L>5.918:
                count = max(1,round(L/4.372))
                bands = [((k+.5)*L/count,min(2.613,L/count*.731),
                          base+(.185 if (k+j)%2==0 else .817),
                          (2.452 if (k+j)%2==0 else 1.846)) for k in range(count)]
            else:
                bands = [(L*.446,1.197,base+1.223,1.454)]
            for k,(u,width,z,h) in enumerate(bands):
                u = max(width*.5+.129,min(L-width*.5-.129,u))
                split = [u+.195*width*(-1 if (k+j)%2 else 1)] if width>1.47 else []
                e.window(f,u-width*.5,u+width*.5,z,z+h,split,d=.097,mat=e.steel)
                if split:
                    f.put(e.frames,split[0]+(.153*width if split[0]>u else -.153*width),
                          .171,z+.417,.308*width,.077,.063,e.steel)
                f.put(drip,u,.168,z+h+.081,width+.236,.313,.068,folded)
            if side==0 and L>9:
                widths = (min(L-.582,7.133),) if j<2 else (6.973,6.973)
                for k,span in enumerate(widths):
                    u = L*.5 if j<2 else L*(.224+.552*k)
                    f.put(hood,u,.971,base+3.389,span,2.094,.062,pale)
                    for t in range(5):
                        v = u+span*(t/4-.5)
                        f.put(hood,v,.991,base+3.324,.079,2.186,.107,grey_metal)
                        if t%2==0:
                            e.span(hood,f.point(v,.123,base+4.008),
                                   f.point(v,1.867,base+3.418),.031,.029,grey_metal)
                    f.put(drip,u,2.039,base+3.326,span+.089,.113,.182,grey_metal)
        for sign in (-1,1):
            frame.put(e.vents,sign*w*.249,-1.812,roof+.233,1.447,.872,.495,e.zinc)
            for t in range(7):
                frame.put(e.vents,sign*w*.249+(t-3)*.181,-1.812,roof+.502,.089,.722,.051,reveal)
        # Short patches of groundcover, outside the narrow glazed ledges.
        for i in range(7):
            u = w*.28+.391*(i-3)
            g = e.ground(*frame.point(u,-d*.5-.559,0).xy)
            foliage.crown(frame.point(u,-d*.5-.559,g+.121),(.361,.309,.227),
                          green if i%2 else dark,e.rng,1)
    e.stats.update(buildings=3,parapet_height=4.29,drawing_set='DP19002 A2.01 to A2.03')
    return e.finish(((VIEWS[0],754.472,-1292.563,(740.619,-1275.342,99.173),29),
                     (VIEWS[1],775.408,-1292.899,(791.347,-1300.531,99.548),25),
                     (VIEWS[2],856.203,-1268.889,(839.433,-1269.572,100.14),26)))
