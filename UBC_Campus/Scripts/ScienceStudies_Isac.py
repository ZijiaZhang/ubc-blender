"""ISAC public exterior envelopes. VBL10031 and VBL10032, Wesbrook Mall."""
from math import pi, sin, cos
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='IsacMall'
UID='VBL10031'
SECOND_UID='VBL10032'
VIEWS=('IsacFront','IsacNorth')
TINTS={'Concrete':(1.417,1.391,1.354),'Drip':(.746,.743,.727),
       'Path':(1.132,1.118,1.073),'Cast':(1.613,1.624,1.607)}
SCANS={**ESB_SCANS,**{'TRF09 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((495.333,-2736.788),(497.004,-2737.365),(496.536,-2738.722),(500.065,-2739.940),
      (497.984,-2745.965),(513.283,-2751.262),(509.497,-2762.225),(510.052,-2762.417),
      (509.661,-2763.547),(518.776,-2766.696),(519.215,-2765.424),(529.846,-2769.096),
      (530.638,-2766.803),(544.755,-2771.679),(547.115,-2764.850),(548.402,-2765.294),
      (550.152,-2760.230),(548.798,-2759.763),(550.160,-2755.819),(550.592,-2755.969),
      (557.637,-2733.404),(560.565,-2734.415),(562.332,-2729.301),(559.734,-2728.403),
      (560.390,-2726.506),(505.849,-2709.136),(501.606,-2722.019),(500.281,-2721.594))
SECOND=((512.735,-2711.329),(514.125,-2707.306),(566.980,-2724.578),(565.277,-2729.507),
      (566.377,-2731.966),(575.503,-2734.649),(577.474,-2733.541),(579.331,-2728.165),
      (587.775,-2730.861),(589.938,-2723.566),(596.417,-2725.805),(605.688,-2696.657),
      (564.422,-2683.714),(563.395,-2686.687),(558.532,-2685.007),(559.874,-2681.121),
      (556.820,-2680.067),(556.623,-2680.638),(522.329,-2669.608),(522.433,-2669.188),
      (519.514,-2668.208),(517.231,-2675.162),(515.263,-2674.631),(514.009,-2676.560),
      (511.999,-2680.328),(510.426,-2683.455),(509.238,-2686.181),(508.385,-2688.502),
      (507.795,-2690.550),(511.581,-2691.591),(505.855,-2709.117),(505.849,-2709.136))


def build(scene):
    e=Exterior(scene,'TRF09',UID,'296 | South campus · ISAC exteriors',MODULE)
    e.col['sources']='UBC Vancouver, TRIUMF exterior photography and UBC Advisory Urban Design Panel'
    e.col['second_uid']=SECOND_UID
    p,high=e.survey(RING)
    e.code,e.uid='TRF10',SECOND_UID
    q,rise=e.survey(SECOND)
    e.code,e.uid='TRF09',UID
    concrete,drip,path,cast=[e.scan(k,v) for k,v in TINTS.items()]
    f=Facade(e)
    sage=e.paint('Celadon',(.411,.548,.459),.481,.298)
    green=e.paint('Evergreen',(.079,.222,.157),.423,.529)
    pearl=e.paint('Pearl',(.633,.704,.657),.467,.282)
    steel=e.paint('Blue steel',(.157,.284,.371),.429,.418)
    teal=e.paint('Reflective teal',(.048,.134,.144),.206,.569)
    blue=e.paint('Opal backing',(.107,.218,.288),.261,.458)
    roof=e.paint('White roof',(.558,.577,.584),.792,.03)
    dark=e.use('Garden | Slate')
    ax=Axis(e,q[0],q[1],q[2])
    a=high-13.84
    b=rise-12.59
    # The first building steps down twice on the south side.
    for title,outline,lo,hi,mat in [
        ('ISAC I main',p[:1]+[p[1],p[2],p[3],p[4],p[5],p[14]]+p[15:],a-2.28,high-.195,sage),
        ('ISAC I south',p[5:15],a-2.28,high-4.244,sage),
        ('ISAC II',q[:-1],b-2.53,rise-.219,pearl)]:
        mass=Form()
        e.body(mass,outline,lo,hi,mat,roof,drip)
        e.asset(title+' outline',mass,solid=True)
    for phase,ring,grade,h in [(1,p,a,high),(2,q,b,rise)]:
        for i,start in enumerate(ring):
            w=Face(start,ring[(i+1)%len(ring)])
            L=w.length
            if L<.19:
                continue
            u=L*.5
            z=h-4.049 if phase==1 and 5<=i<14 else h
            tint=sage if phase==1 else pearl
            band=green if phase==1 else steel
            curve=phase==2 and 22<=i<=27
            faces=Form()
            w.box(faces,u,-.071,z-.118,L,.332,.236,f.pale)
            w.box(faces,u,-.068,z+.017,L+.059,.398,.071,f.silver)
            w.box(faces,u,.074,grade-.381,L,.232,1.793,concrete)
            w.box(faces,u,.147,grade+.115,L,.126,.157,drip)
            w.box(faces,u,.096,grade+.478,L,.241,.105,cast)
            if curve:
                # Short chords produce the bow seen above the west plaza.
                n=max(1,round(L/1.268))
                for row in range(3):
                    y0=grade+.658+row*3.564
                    f.ribbon(faces,w,u,L-.013,y0+1.339,2.658,n,frame=f.silver)
                    w.box(faces,u,.319,y0+3.124,L,.101,.871,blue)
                    w.box(faces,u,.385,y0+1.902,L,.132,.061,f.pale)
                for j in range(n):
                    w.box(faces,j*L/n,.416,grade+5.963,.089,.216,10.719,f.silver)
                w.box(faces,u,.243,z-.653,L,.549,1.301,steel)
                w.box(faces,u,.363,z-1.312,L,.701,.083,f.pale)
            else:
                f.ribbed(faces,w,u,L,grade+.518,z-.216,tint)
                w.box(faces,u,.152,z-.641,L,.169,.722,band)
                w.box(faces,u,.262,z-.272,L+.058,.326,.092,f.pale)
                if (phase==1 and i in (4,25,27)) or (phase==2 and i in (17,29)):
                    n=max(2,round(L/1.449))
                    for j in (0,1):
                        t=grade+2.185+j*3.721
                        f.ribbon(faces,w,u,L-.235,t,1.947,n,frame=f.silver)
                        w.box(faces,u,.398,t-.062,L-.23,.159,.063,f.silver)
                        w.box(faces,u,.284,t+1.447,L-.078,.419,.936,band)
                        w.box(faces,u,.491,t+1.004,L-.026,.115,.097,f.pale)
                elif L>14.68:
                    for j in range(1,round(L/5.721)):
                        v=L*j/round(L/5.721)
                        w.box(faces,v,.169,(grade+z)/2,.082,.182,z-grade-.819,f.pale)
                    if phase==2 and i==11:
                        for j in range(5):
                            f.ribbon(faces,w,(.5+j)*L/5,L/5-.463,z-2.167,1.118,6,frame=f.silver)
            e.asset('ISAC '+str(phase)+' · elevation '+str(i),faces)
    # Angled canopy with two light diagonal stays and deep jambs.
    portal=Form()
    w=Face(p[25],p[26])
    u=w.length*.617
    y=e.ground(*w.pt(u,.684,0).xy)
    w.box(portal,u,.507,(high+y)/2,4.333,1.018,high-y,concrete)
    w.box(portal,u,1.074,y+1.372,3.049,.229,2.744,dark)
    for x in (-.688,.688):
        w.box(portal,u+x,1.231,y+1.219,1.338,.136,2.438,teal)
        w.box(portal,u+x,1.329,y+.141,1.339,.127,.259,f.silver)
        w.box(portal,u+x*.237,1.432,y+1.011,.047,.127,.595,f.pale)
    for x in (-1.406,0.,1.406):
        w.box(portal,u+x,1.319,y+1.273,.085,.132,2.546,f.silver)
    w.box(portal,u,1.241,y+6.127,2.289,.549,2.761,teal)
    for x in (-1.184,1.184):
        w.box(portal,u+x,1.394,y+6.119,.095,.278,2.954,f.silver)
    for z in (4.681,6.122,7.562):
        w.box(portal,u,1.434,y+z,2.414,.273,.107,f.silver)
    for j in range(13):
        w.box(portal,u,1.028+.174*j,y+3.473-.041*j,4.446,.189,.153,green)
    for x in (-1.925,1.925):
        portal.stem(w.pt(u+x,1.061,y+4.116),w.pt(u+x,3.096,y+3.014),.034,.034,f.silver,10)
    e.asset('ISAC I · entry surround',portal,.006)
    e.collider('ISAC I · pier',w.pt(u,.53,y+3.61),(1.15,4.318,7.22),w.angle)
    e.stats['doors']['ISAC I']=2
    # Low mixed evergreen planting follows the radiused glass elevation.
    plants=Form()
    leaves=[e.paint('Foliage '+str(j),k,.809,.018) for j,k in enumerate(
            [(.047,.103,.041),(.114,.152,.062),(.073,.123,.038),(.146,.163,.058)])]
    for idx in range(22,28):
        wall=Face(q[idx],q[idx+1])
        for j in range(14):
            x,y=wall.pt(e.rng.random()*wall.length,e.rng.uniform(.954,1.771),0).xy
            z=e.ground(x,y)
            r=e.rng.uniform(.191,.419)
            plants.crown((x,y,z+r*.682),(r*1.251,r,r*1.183),e.rng.choice(leaves),e.rng,1)
    e.asset('ISAC II · curved planting bed',plants)
    return e.finish([ax.view('IsacFront',-28.889,31.107,-9.002,27.625,b+4.837,18.916),
                     ax.view('IsacNorth',53.792,62.873,36.675,42.411,b+6.117,18.374)],
                    uids=[UID,SECOND_UID],parapets_m=[round(high,3),round(rise,3)])
