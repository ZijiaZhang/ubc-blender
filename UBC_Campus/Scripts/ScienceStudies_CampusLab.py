"""TRIUMF campus. Public exterior shell on the 87 survey corners of TRF02."""
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='CampusLabMall'
UID='VBL10022'
VIEWS=('CampusLabFront','CampusLabWest')
TINTS={'Concrete':(1.686,1.633,1.518),'Low cast':(1.216,1.231,1.242),
       'Rain wash':(.693,.672,.642),'Pale plinth':(1.851,1.884,1.906)}
SCANS={**ESB_SCANS,**{'TRF02 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((593.494,-2770.204),(596.403,-2771.143),(601.830,-2754.792),(586.849,-2749.944),
      (583.950,-2758.905),(583.470,-2758.962),(582.522,-2758.941),(581.066,-2759.027),
      (579.620,-2759.265),(578.199,-2759.659),(576.856,-2760.194),(575.836,-2760.734),
      (574.926,-2761.353),(574.543,-2761.721),(567.965,-2759.593),(567.394,-2761.354),
      (561.264,-2759.371),(560.838,-2760.688),(559.826,-2760.361),(555.917,-2772.442),
      (556.853,-2772.745),(555.155,-2777.995),(554.284,-2777.712),(547.512,-2798.646),
      (549.474,-2799.280),(548.809,-2801.336),(539.520,-2798.330),(542.368,-2789.524),
      (534.024,-2786.826),(532.377,-2791.915),(525.829,-2789.797),(524.614,-2793.555),
      (422.674,-2760.575),(411.969,-2793.664),(417.878,-2795.576),(414.165,-2807.051),
      (416.175,-2807.701),(415.868,-2808.652),(440.155,-2816.510),(439.202,-2819.451),
      (465.634,-2828.003),(462.068,-2839.028),(474.838,-2843.159),(483.387,-2816.734),
      (503.238,-2823.156),(498.056,-2839.169),(510.935,-2843.336),(516.037,-2827.565),
      (520.843,-2829.120),(515.929,-2844.311),(517.676,-2844.876),(516.951,-2847.114),
      (532.189,-2852.044),(533.309,-2848.581),(532.501,-2848.319),(536.387,-2836.304),
      (540.284,-2837.566),(538.419,-2843.332),(541.456,-2844.315),(539.911,-2849.088),
      (542.121,-2849.803),(541.820,-2850.734),(565.328,-2858.339),(565.673,-2857.273),
      (567.873,-2857.985),(571.901,-2845.534),(576.515,-2847.027),(587.269,-2813.787),
      (563.357,-2806.051),(571.347,-2781.356),(570.675,-2781.139),(571.474,-2778.672),
      (572.361,-2778.959),(573.512,-2776.053),(576.638,-2777.064),(574.886,-2782.845),
      (582.591,-2785.305),(581.480,-2788.900),(581.070,-2788.752),(578.596,-2796.115),
      (583.772,-2797.994),(584.763,-2795.053),(585.782,-2795.407),(587.519,-2790.488),
      (587.647,-2790.526),(590.116,-2783.089),(589.319,-2782.853))


def build(scene):
    e=Exterior(scene,'TRF02',UID,'314 | South campus · main building exterior',MODULE)
    e.col['sources']='UBC Vancouver building outline and TRIUMF public exterior aerials'
    p,high=e.survey(RING)
    f=Facade(e)
    ax=Axis(e,p[33],p[33],p[34])
    grade=high-16.55
    concrete,cast,rain,white=[e.scan(k,v) for k,v in TINTS.items()]
    sage=e.paint('Sage panels',(.314,.452,.368),.487,.358)
    moss=e.paint('Weathered aqua',(.208,.357,.268),.456,.421)
    blue=e.paint('Ocean blue',(.156,.314,.449),.502,.392)
    sky=e.paint('Faded blue',(.201,.389,.518),.512,.357)
    pale=e.paint('Light metal',(.633,.697,.711),.391,.441)
    felt=e.paint('Gravel grey',(.305,.297,.282),.787,.012)
    ivory=e.paint('Ivory membrane',(.622,.611,.577),.733,.022)
    peat=e.paint('Roof patina',(.174,.162,.129),.831,.012)
    brown=e.paint('Wet roof',(.108,.101,.097),.739,.022)
    olive=e.paint('Lichen',(.213,.214,.114),.818,.019)
    # One connected roof line is broken into separate visual volumes.
    # Split at the height change visible on the aerial. Retain the short
    # outline jogs on the outer side and the rounded north return.
    k0=ax.xy(35.813,.017)
    k1=ax.xy(35.813,34.779)
    def volume(name,corners,z,clad,cap):
        form=Form()
        e.body(form,corners,grade-2.443,z-.241,clad,cap,cast)
        e.asset(name,form,solid=True)
    volume('West volume',[p[32],p[33],p[34],k0,k1],high,sage,ivory)
    volume('East volume',[k1,k0]+[p[i] for i in (43,44,47,48,55,56,65,66,67,68,25,26,31)],
           high-.604,sage,peat)
    volume('North projection',p[26:32],grade+8.091,sky,felt)
    volume('Curved east wing',p[68:]+p[:26],grade+11.821,pale,felt)
    for j,(a,b,h) in enumerate(((34,43,8.286),(44,47,7.651),(48,55,8.178),(56,65,8.783))):
        volume('South wing '+str(j),p[a:b+1],grade+h,blue,felt)
    def elevation(label,l,r,z,mat,tall=False,ribbon=False):
        w=Face(l,r)
        L=w.length
        if L<.142:
            return
        mid=L*.5
        skin=Form()
        wall=grade+(3.628 if tall else .588)
        w.box(skin,mid,.045,(wall+grade-1.422)/2,L,.175,wall-grade+1.422,white if tall else cast)
        w.box(skin,mid,.111,grade+.081,L,.142,.163,rain)
        w.box(skin,mid,.163,wall-.039,L,.263,.126,concrete)
        if tall:
            for i in range(1,round(L/2.841)):
                w.box(skin,i*L/round(L/2.841),.136,grade+1.788,.017,.012,3.374,rain)
        f.ribbed(skin,w,mid,L,wall,z-.165,mat)
        w.box(skin,mid,-.027,z-.162,L,.341,.324,mat)
        w.box(skin,mid,-.027,z+.013,L+.094,.435,.064,pale)
        w.box(skin,mid,.193,z-.751,L,.173,.104,f.silver)
        if L>3.721:
            count=max(1,round(L/4.783))
            for i in range(1,count):
                w.box(skin,i*L/count,.149,(z+wall)/2,.054,.138,z-wall-.454,f.silver)
            if ribbon:
                for j in range(count):
                    if j%6==4:
                        continue
                    u=(j+.5)*L/count
                    for row in range(1 if tall else 2):
                        t=grade+2.012+row*3.716
                        f.ribbon(skin,w,u,L/count-.384,t,1.141 if tall else 1.582,3,frame=f.silver)
                        w.box(skin,u,.389,t+.231,L/count-.327,.093,.047,f.silver)
                        w.box(skin,u,.245,t+.942,L/count-.244,.533,.117,pale)
        e.asset('Elevation '+label,skin)
    elevation('31 east',p[31],k1,high-.604,moss,True)
    elevation('31 west',k1,p[32],high,sage,True,True)
    elevation('32',p[32],p[33],high,sage,True,True)
    elevation('33',p[33],p[34],high,sage,True)
    elevation('step',k0,k1,high,sage,True)
    for i in range(len(p)):
        if 31<=i<=33:
            continue
        if (34<=i<43 or 44<=i<47 or 48<=i<55 or 56<=i<65):
            h=8.286 if i<43 else 7.651 if i<47 else 8.178 if i<55 else 8.783
            elevation(str(i),p[i],p[i+1],grade+h,blue if i%2 else sky,False,
                      i in (34,37,39,40,41,42,44,45,46,48,51,54,61,64))
        elif i in (43,47,55,65,66,67):
            elevation(str(i),p[i],p[i+1],high-.604,moss,True)
        elif 26<=i<31:
            elevation(str(i),p[i],p[i+1],grade+8.091,sky,False,i in (27,29))
        else:
            elevation(str(i),p[i],p[(i+1)%len(p)],grade+11.821,
                      pale if i<18 or i>=73 else sage,False,i in (1,2,18,22,68))
    # The gravel surface of the long lower roof shows large patches of
    # weathering. Place tone changes within the roof outline at true scale.
    for i in range(4):
        wear=Form()
        x=36.102+i*34.086
        for j in range(14):
            ax.box(wear,x+(j+.5)*2.435,17.146,high-.835,2.399,33.869,.032,
                   e.rng.choice([peat,peat,brown,peat]))
        for j in range(225):
            u=e.rng.uniform(x+1.492,x+32.513)
            v=e.rng.uniform(1.615,32.791)
            a=e.rng.uniform(.271,1.157)
            b=e.rng.uniform(.161,.721)
            wear.crown(ax.v(u,v,high-.816),(a,b,.008),e.rng.choice([olive,peat,brown]),e.rng,0)
        e.asset('Weathering '+str(i),wear)
    cap=Form()
    for x in (45.163,74.217,103.271,132.325,161.379):
        ax.box(cap,x,17.392,high-.51,3.252,3.176,.721,f.ash)
        ax.box(cap,x,17.392,high-.104,3.422,3.348,.102,pale)
    for x in (14.418,21.146):
        for y in (9.293,25.071):
            ax.box(cap,x,y,high-.155,1.679,1.747,.413,f.silver)
            ax.box(cap,x,y,high+.068,1.697,1.762,.064,ivory)
    for j in range(22):
        ax.box(cap,17.968,1.156+j*1.54,high-.234,34.986,.036,.028,pale)
    e.asset('Gravel roof profile',cap)
    # Preserve the open grass strip between the reception wing and this wall.
    grasses=Form()
    colours=[e.paint('Verge '+str(j),c,.791,.009) for j,c in enumerate(
            [(.039,.076,.017),(.068,.107,.036),(.144,.172,.053),(.201,.193,.068)])]
    for j in range(716):
        x=e.rng.uniform(1.716,32.133)
        y=e.rng.uniform(35.134,36.174)
        z=ax.ground(x,y)-.023
        for n in range(8):
            a=e.rng.uniform(-.088,.088)
            b=e.rng.uniform(-.078,.078)
            r=e.rng.uniform(.132,.251)
            grasses.add([ax.v(x+a-.014,y+b,z),ax.v(x+a+.014,y+b,z),ax.v(x+a*2,y+b*2,z+r)],
                        [(0,1,2)],e.rng.choice(colours))
    e.asset('West grass verge',grasses)
    return e.finish([ax.view('CampusLabFront',88.161,-32.218,62.513,-14.846,grade+5.643,18.874),
                     ax.view('CampusLabWest',-16.681,29.234,1.689,14.667,grade+6.785,17.127)],
                    parapet_m=round(high,3))
