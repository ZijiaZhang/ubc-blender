"""The separate photovoltaic fields above Thunderbird Parkade.

Archive the two visual-only meshes in REPLACED when assembling. All old
concrete, deck striping, street features and stair towers stay in place.
"""
from math import atan, atan2, ceil, hypot, pi

from mathutils import Matrix, Vector

from Campus_Access import camera
from EastEngineering_Facades import Exterior, Face, edge
from EastEngineering_Streetside import Streetside
from EastEngineering_Thunderbird import SUB, P


MODULE = 'DeckDetail'
VIEWS = ('SolarCanopy','ThunderbirdEdge')
REPLACED = ('PART | 1584 solar collectors','PART | Solar canopy frame')
CAST = 'Architecture/concrete_wall_007_base.jpg'
SCANS = {
    'PRTX | Weathered concrete': (CAST,[1.376,1.332,1.192]),
    'PRTX | Apricot precast': (CAST,[1.485,1.136,.879]),
    'PRTX | Scuffed steel base': (CAST,[.796,.783,.746]),
    'PRTX | Warm grey cladding': (CAST,[1.449,1.446,1.388]),
    'PRTX | Path': (CAST,[1.201,1.183,1.151]),
}
LEVEL = 109.762
ROOF_Y = -922.058


def _contact(e):
    # The lower roof already has a physical contact surface. Fit ramps
    # under the original upper slab and guards in its perimeter wall.
    for xa,xb,za,zb in ((332.51,374.648,LEVEL,112.131),(374.648,399.576,112.131,112.131),
                         (399.576,433.512,112.131,LEVEL)):
        tilt = Matrix.Rotation(-atan2(zb-za,xb-xa),3,'Y')
        p = Vector(((xa+xb)/2,ROOF_Y,(za+zb)*.5))
        e.box('Raised parking surface',p+tilt@Vector((0.,0.,-.078)),
              (hypot(xb-xa,zb-za),36.182,.156),tilt)
        for y in (-940.149,-903.967):
            e.box('Deck wall',((xa+xb)/2,y,(za+zb)*.5+.547),
                  (hypot(xb-xa,zb-za),.27,1.111),tilt)
    for i in range(10,len(P)):
        a,b = P[i],P[(i+1) if i+1<len(P) else 10]
        f = Face(*a,atan2(b[1]-a[1],b[0]-a[0]))
        w = hypot(b[0]-a[0],b[1]-a[1])
        e.box('Open deck parapet',f.point(w*.5,-.048,LEVEL+.516),
              (w+.016,.321,1.036),f.R)


def _arrays(e,s):
    cast,ochre,stain,cream,_ = e.scans
    frame = e.form('Solar steel and trusses')
    spans = e.form('Parking canopy lamps and drains')
    panel = e.form('Two photovoltaic fields')
    polish = e.form('Frame clips and joint plates')
    cells = (e.paint('Cell glass',(.013,.025,.061),.183,.521),
             e.paint('Silver blue modules',(.024,.043,.081),.187,.568),
             e.paint('Deep blue modules',(.012,.018,.043),.219,.556))
    iron = e.paint('Charcoal tube',(.037,.044,.049),.389,.572)
    rim = e.paint('Galvanized rims',(.38,.402,.428),.361,.534)
    pale = e.paint('Weathered metal',(.472,.509,.542),.392,.497)
    def slab(x):
        return LEVEL+2.369*max(0.,min(1.,(x-332.51)/42.138,(433.512-x)/33.936))
    def az(y):
        return 116.925+.041*(y-ROOF_Y)
    # 44 by 18 per field, a clear lane of sky at the centre. Both
    # fields slope south over the existing raised parking deck.
    W,D = 44*1.119,18*2.026
    R = Matrix.Rotation(atan(.041),3,'X')
    y0,y1 = ROOF_Y-D/2,ROOF_Y+D/2
    for centre in (347.891,413.092):
        x0,x1 = centre-W/2,centre+W/2
        for j in range(18):
            y = y0+(j+.5)*D/18
            h = az(y)
            for k in range(44):
                x = x0+(k+.5)*W/44
                panel.box((x,y,h),(1.093,2.012,.046),cells[(k//11+j//6)%3],R)
            # Fine glints on the module frames and cell separators.
            for k in range(3):
                u = y+(k-1)*.504
                panel.box((centre,u,az(u)+.028),(W-.056,.011,.008),rim,R)
            frame.box((centre,y-1.01,az(y-1.01)-.128),(W,.103,.242),iron,R)
            polish.box((centre,y-1.01,az(y-1.01)+.02),(W,.025,.041),pale,R)
        for j in range(45):
            x = x0+j*W/44
            e.span(polish,(x,y0,az(y0)+.011),(x,y1,az(y1)+.011),.024,.042,pale)
        for sign in (-1,1):
            y = ROOF_Y+sign*D/2
            frame.box((centre,y,az(y)-.166),(W+.212,.16,.321),rim)
            frame.box((centre,y,az(y)+.024),(W+.241,.224,.065),pale)
            x = centre+sign*W/2
            e.span(frame,(x,y0,az(y0)-.124),(x,y1,az(y1)-.124),.174,.375,rim)
            e.span(polish,(x,y0,az(y0)+.044),(x,y1,az(y1)+.044),.191,.057,pale)
        for j in range(7):
            x = centre+(j-3)*8.093
            deck = slab(x)
            # Open cross-plane trusses under the roof, bolted seats
            # on cast pedestals and bent knees either side of the span.
            e.span(frame,(x,y0,az(y0)-.319),(x,y1,az(y1)-.319),.266,.206,iron)
            e.span(frame,(x,y0,az(y0)-.879),(x,y1,az(y1)-.879),.223,.176,iron)
            for k in range(16):
                a,b = y0+k*D/16,y0+(k+1)*D/16
                c,d = (.831,.359) if k%2 else (.359,.831)
                e.span(frame,(x,a,az(a)-c),(x,b,az(b)-d),.114,.133,iron)
            for sign in (-1,1):
                y = ROOF_Y+sign*17.639
                z = az(y)-.823
                frame.box((x,y,(deck+z)/2),(.281,.298,z-deck),iron)
                frame.box((x,y,deck+.266),(.618,.689,.609),cast)
                polish.box((x,y,deck+.59),(.44,.499,.044),rim)
                e.box('Canopy column',(x,y,(deck+z)/2),(.288,.304,z-deck))
                e.box('Canopy shoe',(x,y,deck+.274),(.623,.688,.59))
                for dx in (-.165,.165):
                    for dy in (-.192,.192):
                        polish.stem((x+dx,y+dy,deck+.597),(x+dx,y+dy,deck+.694),.031,.031,iron,6)
                e.span(frame,(x,y,z-.94),(x,y-sign*1.18,az(y-sign*1.18)-.838),.156,.188,iron)
                if j in (0,5):
                    e.span(frame,(x,y,deck+.679),(x+8.069,y,z-.121),.203,.201,iron)
                    e.span(frame,(x+8.069,y,slab(x+8.069)+.679),(x,y,z-.121),.199,.183,iron)
                if j%2==0:
                    e.span(spans,(x,y,z-.049),(x,y+1.456*sign,z+.134),.107,.095,iron)
                    spans.box((x,y+1.455*sign,z+.132),(.257,.693,.106),iron)
                    spans.box((x,y+1.46*sign,z+.075),(.209,.537,.044),e.opal)
                for off in (0.,1.867):
                    spans.box((x,y-sign*(6.064+off),az(y-sign*(6.064+off))-.99),
                              (.154,1.526,.067),e.opal)
                if sign<0 and j in (0,3,6):
                    # Paired rainwater branches beside the outer pier.
                    for off in (-.504,.504):
                        spans.stem((x+off,y0,az(y0)-.24),(x+off,y0,az(y0)-.816),.061,.061,e.zinc,10)
                        spans.stem((x+off,y0,az(y0)-.816),(x+.204,y,z-.22),.058,.058,e.steel,10)
                    spans.stem((x+.204,y,z-.22),(x+.204,y,deck+.326),.069,.069,e.steel,10)
                    for dz in (1.,2.214,3.428):
                        if deck+dz<z-.31:
                            spans.stem((x+.204,y,deck+dz),(x+.204,y,deck+dz+.042),.084,.084,e.zinc,10)
        e.box('Solar roof',(centre,ROOF_Y,az(ROOF_Y)-.076),(W,D*1.00084,.171),R)
    e.stats['roof_fields'] = 2
    e.stats['roof_modules'] = 1584
    e.stats['open_gap_m'] = round(413.092-347.891-W,3)


def _edge(e,s):
    cast,ochre,stain,pale,walk = e.scans
    rib = e.form('Substation folded roof and ridge')
    zinc = e.paint('Dull aluminium',(.435,.445,.447),.512,.477)
    # The broad flat slab remains under a shallow pitched cap, its
    # ridge parallel with the long axis of the substation.
    for j in range(2):
        a,b = (274.058,280.225) if j==0 else (280.225,286.402)
        z0,z1 = (101.139,101.693) if j==0 else (101.693,101.139)
        e.span(rib,(a,-907.478,z0),(b,-907.478,z1),32.661,.105,pale)
        for k in range(77):
            y = -923.699+k*.426
            e.span(rib,(a,y,z0+.058),(b,y,z1+.058),.044,.067,zinc)
        for y in (-923.773,-891.184):
            e.span(rib,(a,y,z0),(b,y,z1),.104,.194,e.alloy)
    rib.box((280.221,-907.46,101.748),(.327,32.766,.098),zinc)
    for y in (-923.659,-891.257):
        rib.add(((274.104,y,101.091),(286.369,y,101.091),(280.225,y,101.721)),
                [(0,1,2) if y<-900 else (2,1,0)],pale)
    for i in (0,2):
        f,L = edge(SUB,i)
        for j in range(132):
            u = (j+.5)*L/132
            # Keep the three original grilles on each side exposed.
            if int(u*13/L) not in (1,5,10):
                f.put(rib,u,.186,99.031,.028,.039,3.704,zinc)
        f.put(rib,L/2,.231,100.947,L+.279,.143,.174,e.alloy)
    for area in ((282.179,286.451,-926.444,-923.833),(274.254,280.151,-926.437,-923.897),
                 (286.518,289.427,-923.803,-891.465)):
        e.pavement(*area,walk,1.772)
    # The green strip runs between the two surveyed pavements.
    leaves = e.form('Clipped hedge along the parkade')
    yew = e.paint('Deep green yew',(.031,.092,.026),.823,.017)
    fresh = e.paint('Clipped tips',(.09,.151,.037),.791,.021)
    for i in range(96):
        x,y = 296.793+e.rng.uniform(-.084,.093),-923.633+i*.334
        h = e.ground(x,y)
        leaves.crown((x,y,h+.824),(.846,.662,1.052),yew,e.rng,1)
        for j in range(3):
            v = x+.467*(j-1)
            z = h+1.671-.103*abs(j-1)+e.rng.uniform(-.067,.042)
            leaves.crown((v,y,z),(.343,.483,.339),fresh if (i+j)%5==0 else yew,e.rng,1)
    for j in range(8):
        y = -921.815+j*4.031
        h = e.ground(296.789,y)
        e.box('Hedge',(296.789,y,h+.789),(1.138,4.051,1.66))
    # Concrete reveal trim on the southeast stair; the original leaf
    # remains in front of the survey chamfer.
    f,L = edge(P,70)
    for u in (.083,L-.075):
        f.put(s.edges,u,.137,104.531,.374,.381,16.996,ochre)
        for k in range(32):
            f.put(s.edges,u,.332,96.561+.502*k,.374,.021,.023,stain)
    angle = atan2(P[71][1]-P[70][1],P[71][0]-P[70][0])
    for v in (.252,.748):
        q = f.point(L*v,1.777,99.928)
        s.small.stem(q,q+Vector((0.,0.,.081)),.124,.124,e.opal,14)
    for j in (1,2,3):
        f.put(e.flash,L*j/4,.247,105.313,.04,.109,16.278,e.alloy)
    # The approach to the chamfer runs diagonally through object 554.
    f = Face(443.793,-953.751,angle)
    for i in range(3):
        for j in range(8):
            u,d = (i-1)*1.372,.647+j*1.71
            verts = []
            for a,b in ((-.68,.842),(.68,.842),(.68,-.842),(-.68,-.842)):
                p = f.point(u+a,d+b,0.)
                p.z = e.ground(p.x,p.y)+.018
                verts.append(p)
            s.edges.add(verts,[(0,1,2,3)],walk if j%4 else cast)
    # Yellow guidance stripes and green approach panel backs on the
    # existing south lanes. The old signs remain visible on the beam.
    yellow = e.paint('Weathered yellow',(.713,.44,.05),.547,.052)
    green = e.paint('Traffic green',(.014,.187,.094),.416,.152)
    red = e.paint('Traffic red',(.49,.028,.013),.411,.181)
    for x,mat in ((317.828,red),(329.512,green)):
        g = Face(x,-959.023,0.)
        for side in (-1,1):
            g.put(s.edges,side*2.691,.153,100.072,1.413,.118,.489,mat)
            g.put(s.edges,side*2.691,.223,100.075,.586,.037,.057,e.white)
            if mat==green:
                for span in (-1,1):
                    e.span(s.edges,g.point(side*2.691+span*.146,.223,100.159),
                           g.point(side*2.691,.223,99.983),.034,.049,e.white)
    for x in (314.182,317.731,321.247,325.627,329.33,333.068):
        for i in range(7):
            y = -966.232+i*1.023
            e.span(s.edges,(x,y,e.ground(x,y)+.047),(x,y+1.003,e.ground(x,y+1.003)+.047),.092,.017,yellow)


def build(scene):
    e = Exterior(scene,'Thunderbird solar fields and east approach',MODULE,'VBL10113','PRTX',
                 'VBL10113 VBL10192. UBC Facilities, Sunport Structures, BC Hydro array aerial, Google oblique, entrance 92.',SCANS)
    e.stats['other_uids'] = ['VBL10192']
    e.stats['replaced_visuals'] = list(REPLACED)
    s = Streetside(e)
    _contact(e)
    _arrays(e,s)
    _edge(e,s)
    camera(e.col,VIEWS[0],(321.62,-919.42,LEVEL+1.64),(343.7,-926.618,114.621),22.).parent = e.frame
    e.stats['cameras'].append(VIEWS[0])
    e.stats['solar_eye_on_upper_deck'] = LEVEL+1.64
    return e.finish(((VIEWS[1],451.604,-962.143,(443.441,-953.759,101.757),24.),))
