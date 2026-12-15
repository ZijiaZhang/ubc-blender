"""TRIUMF public office exterior, 4004 Wesbrook Mall, VBL10132."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='ResearchMall'
UID='VBL10132'
VIEWS=('ResearchFront','ResearchCourt')
TINTS={'Plinth':(.964,.976,.958),'Walk':(1.173,1.195,1.152),
       'Edge':(1.367,1.319,1.229),'Cast':(1.511,1.517,1.542)}
SCANS={**ESB_SCANS,**{'TRF14 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((471.542,-2708.741),(471.830,-2707.838),(433.590,-2695.653),(433.280,-2696.629),
      (430.495,-2695.741),(430.306,-2696.334),(427.399,-2695.408),(426.633,-2697.813),
      (426.422,-2697.747),(425.849,-2699.548),(426.951,-2699.900),(426.427,-2701.547),
      (425.356,-2701.206),(423.779,-2706.157),(426.818,-2707.125),(426.452,-2708.273),
      (421.938,-2706.834),(419.914,-2713.185),(425.681,-2715.023),(425.399,-2715.904),
      (423.886,-2715.421),(421.422,-2723.152),(416.570,-2721.605),(415.598,-2724.656),
      (417.715,-2725.331),(413.783,-2737.671),(451.809,-2749.788),(455.807,-2737.240),
      (454.351,-2736.775),(455.129,-2734.334),(459.671,-2735.781),(460.321,-2733.738),
      (466.306,-2735.645),(467.380,-2732.276),(475.547,-2734.879),(479.185,-2723.461),
      (470.717,-2720.763),(471.110,-2719.529),(472.176,-2719.868),(474.178,-2713.584),
      (473.398,-2713.335),(474.556,-2709.701),(471.542,-2708.741),(450.189,-2715.018),
      (458.354,-2717.662),(458.133,-2718.346),(455.102,-2717.365),(452.967,-2723.960),
      (455.872,-2724.901),(455.664,-2725.544),(431.546,-2717.736),(431.772,-2717.035),
      (433.121,-2717.471),(435.268,-2710.839),(449.997,-2715.608))


def build(scene):
    e=Exterior(scene,'TRF14',UID,'305 | South campus · TRIUMF public frontage',MODULE)
    e.col['sources']='UBC Vancouver GIS, TRIUMF and UBC exterior photography'
    p,high=e.survey(RING)
    ax=Axis(e,p[25],p[25],p[26])
    f=Facade(e)
    plinth,walk,edge,cast=[e.scan(k,v) for k,v in TINTS.items()]
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    broom=e.use('Earth | Broom finish',3.33)
    silver=e.paint('Galvanized ribs',(.265,.344,.407),.489,.358)
    blue=e.paint('Cerulean',(.019,.217,.481),.721,.017)
    sky=e.paint('Screen print',(.286,.569,.773),.543,.053)
    dark=e.paint('Graphite',(.016,.022,.028),.481,.392)
    yellow=e.paint('Ochre kerb',(.732,.489,.068),.684,.027)
    timber=e.paint('Park bench',(.356,.185,.091),.571,.017)
    roof=e.paint('Felt',(.287,.289,.282),.769,.031)
    glass=e.paint('Court glass',(.032,.078,.113),.198,.581)
    grade=ax.ground(.962,20.414)
    z=grade+7.825
    # Break the outline at the interior ring. Four spans leave the court open.
    north=list(range(15))+[53,54,43,44,45]+list(range(36,42))
    west=[14,15,16,17,18,51,52,53]
    south=list(range(18,35))+[48,49,50,51]
    east=[34,35,36,45,46,47,48]
    def block(name,indices,level):
        mass=Form()
        e.body(mass,[p[i] for i in indices],grade-1.589,level-.241,f.ash,roof,plinth)
        e.asset(name,mass,solid=True)
    block('North offices',north,z)
    block('West bay',west,z)
    block('South offices',south,z)
    block('Tall east wing',east,high)
    def siding(indices,level,light):
        for i in indices:
            j={41:0,54:43}.get(i,i+1)
            w=Face(p[i],p[j])
            L=w.length
            if L<.126:
                continue
            trim=Form()
            m=L/2
            w.box(trim,m,-.047,level-.113,L,.282,.226,f.silver)
            w.box(trim,m,-.044,level+.009,L+.061,.365,.079,f.pale)
            w.box(trim,m,.024,grade-.275,L,.154,.932,plinth)
            f.ribbed(trim,w,m,L,grade+.173,level-.21,silver)
            w.box(trim,m,.145,grade+3.911,L,.087,.082,f.silver)
            if light and L>3.479:
                n=max(2,round((L-.57)/1.443))
                for row in range(2):
                    h=grade+1.974+row*3.686
                    f.ribbon(trim,w,m,L-.482,h,1.623,n,frame=dark)
                    w.box(trim,m,.389,h+.407,L-.48,.113,.081,dark)
                    w.box(trim,m,.412,h+.93,L-.381,.593,.083,f.silver)
            e.asset('Office skin '+str(i),trim)
    siding([0,2,3,4,5,6,7,8,9,10,11,13,14,15,16,18,19,22,23,26,27,28,29,30,31,32,33,37,39,40,41],z,False)
    siding([1,12,17,21,24,25,38,43,44,48,49,50,51,52,53,54],z,True)
    siding([34,35,36,45,46,47],high,False)
    # Finish the recessed, black-framed front wall and projecting fascia.
    entry=Form()
    ax.box(entry,2.784,20.215,grade+3.875,.257,8.092,7.737,dark)
    for j in range(7):
        y=16.184+(j+.5)*1.151
        ax.box(entry,2.591,y,grade+1.419,.115,1.082,2.793,f.glass[j%5])
        ax.box(entry,2.591,y,grade+5.523,.115,1.082,3.362,glass)
        ax.box(entry,2.502,y-.571,grade+3.621,.132,.072,7.274,dark)
        ax.box(entry,2.496,y,grade+5.896,.146,1.161,.063,dark)
        ax.box(entry,2.488,y,grade+.091,.168,1.157,.171,dark)
        if j in (2,3):
            ax.box(entry,2.416,y+(.459 if j==2 else -.459),grade+1.124,.129,.035,.628,f.pale)
    e.stats['doors']['West entrance']=2
    ax.box(entry,.311,20.144,grade+3.271,4.542,8.099,.991,dark)
    ax.box(entry,.362,20.144,grade+2.768,4.371,7.983,.048,f.ash)
    for i in range(4):
        t=17.066+i*2.054
        entry.stem(ax.v(-1.297,t,grade+2.735),ax.v(-1.297,t,grade+2.775),.112,.112,opal,16)
    e.text('TRIUMF',*ax.v(-1.971,22.458,grade+3.287),2.023,white,ax.angle+pi)
    e.text('4004 Wesbrook Mall',*ax.v(-1.971,17.897,grade+3.239),2.654,white,ax.angle+pi)
    # The two public exhibition graphics use simplified abstract linework.
    ax.box(entry,-1.867,28.506,grade+3.916,.115,6.428,6.968,blue)
    for i in range(9):
        ax.box(entry,-1.929,25.619+.724*i,grade+3.952,.016,.011,6.741,sky)
    for i in range(6):
        ax.box(entry,-1.929,28.506,grade+1.193+1.087*i,.016,6.261,.012,sky)
    for c in range(7):
        for j in range(16):
            def ring(a):
                return ax.v(-1.949,28.514+(.465+.214*c)*cos(a),
                            grade+3.836+(.561+.201*c)*sin(a)+.579*cos(a))
            entry.stem(ring(j*pi/8),ring((j+1)*pi/8),.014,.014,sky,6)
    ax.box(entry,-2.467,14.551,grade+3.969,.083,2.942,7.051,f.iron)
    e.text('ISAC',*ax.v(-2.518,14.551,grade+1.735),1.794,white,ax.angle+pi)
    e.asset('Canopy, glazing and graphics',entry)
    # Nested rectangular roof lines and a glazed slope at the edge of the lightwell.
    court=Form()
    for i in range(19):
        ax.box(court,12.819+i*1.073,30.394,grade+3.968,1.025,3.017,.108,glass)
        ax.box(court,12.283+i*1.073,30.394,grade+4.021,.052,3.144,.115,f.silver)
    for x,y,w,d in [(25.639,40.17,34.912,7.738),(19.951,6.645,38.412,11.673),
                    (24.282,19.811,32.875,6.608)]:
        for s in (-1,1):
            ax.box(court,x+s*w/2,y,z-.117,.193,d,.269,silver)
            ax.box(court,x,y+s*d/2,z-.117,w,.193,.269,silver)
    for x in (5.316,35.734):
        ax.box(court,x,38.216,z+.202,4.073,2.052,.934,f.silver)
        ax.box(court,x,38.216,z+.702,4.183,2.127,.083,f.pale)
    e.asset('Office roof edges and court glazing',court)
    edgework=Form()
    for i in range(6):
        for j in range(12):
            x0=-3.648+i*1.009
            y0=15.916+j*.759
            pts=[ax.v(x,y,ax.ground(x,y)+.021) for x,y in
                 [(x0,y0),(x0+.998,y0),(x0+.998,y0+.747),(x0,y0+.747)]]
            edgework.add(pts,[(0,1,2),(0,2,3)],e.rng.choice([walk,broom,broom,edge]))
            e.stats['pavers']+=1
    for i in range(26):
        y=8.907+i*.984
        ax.box(edgework,-3.679,y,ax.ground(-3.679,y)+.045,.167,.969,.128,yellow if 8<i<17 else edge)
    for i in range(6):
        ax.box(edgework,1.542+.089*i,22.432,grade+.471,.076,2.274,.057,timber)
        ax.box(edgework,2.068,22.432,grade+.533+i*.078,.049,2.274,.064,timber)
    for y in (21.637,23.227):
        ax.box(edgework,1.771,y,grade+.196,.368,.073,.465,dark)
        ax.box(edgework,2.119,y,grade+.623,.043,.074,.643,dark)
    ax.collider('Bench',1.811,22.432,grade+.413,.683,2.268,.904)
    e.asset('Plank seat and sidewalk',edgework,.004)
    plants=Form()
    k=[e.paint('Leaves '+str(i),c,.743,.037) for i,c in enumerate(
       [(.036,.064,.023),(.079,.109,.048),(.135,.158,.083),(.054,.084,.032)])]
    for x,y,r in [(-.412,17.034,.622),(-.575,18.251,.657),(-.518,19.256,.494),
                  (-.672,33.365,.575),(-.539,34.243,.487)]:
        h=ax.ground(x,y)
        plants.crown(ax.v(x,y,h+r),(r,r,r),k[0],e.rng,2)
        for i in range(140):
            a=e.rng.random()*pi*2
            b=e.rng.uniform(-1.072,1.571)
            plants.crown(ax.v(x+r*cos(a)*cos(b),y+r*sin(a)*cos(b),h+r*(1+sin(b))),
                         (.101,.091,.081),e.rng.choice(k),e.rng,0)
    e.asset('Clipped shrubs',plants)
    return e.finish([ax.view('ResearchFront',-15.783,21.431,-.913,21.618,grade+3.507,19.346),
                     ax.view('ResearchCourt',16.195,27.112,25.053,31.993,grade+3.398,18.103)],
                    parapet_m=round(high,3))
