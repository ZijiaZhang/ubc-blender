"""Two low laboratory roofs. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face
from ScienceStudies_CampusAnnex import Outbuildings, TINTS

MODULE='NorthLabsMall'
UID='VBL10033'
VIEWS=('NorthLabsFront','NorthLabsWest')
SCANS={**ESB_SCANS,**{'TRF11 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF11A=((396.288,-2807.603),(407.258,-2772.479),(392.338,-2767.819),(381.366,-2802.942))
TRF12A=((429.309,-2880.453),(432.939,-2868.885),(425.325,-2866.496),(421.695,-2878.065))
SURVEY=(('TRF11','VBL10033',5.4883,(TRF11A,)),
        ('TRF12','VBL10061',4.4087,(TRF12A,)),)
COLLECTION='395 | South campus · Two low laboratory roofs'


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    f=b.f
    cream=e.paint('Warm white siding',(.596,.573,.513),.643,.139)
    gravel=e.paint('Pale gravel',(.492,.485,.447),.776,.014)
    oxide=e.paint('Oxide cap',(.206,.086,.052),.577,.188)
    pitch=e.paint('Grey seam',(.312,.317,.309),.713,.152)
    ax=b.shell('11A','Long low block',cream,gravel)
    b.edges('11A','Jointed light siding',cream,'flat',trim=b.grey)
    p,z,h=b.sites['11A']
    roof=Form()
    L=Face(p[0],p[1]).length
    B=Face(p[1],p[2]).length
    for j in range(24):
        u=.216+(j+.5)*(L-.432)/24
        for k in range(2):
            ax.box(roof,u,B*(.253+.493*k),h-.107,(L-.432)/24-.021,B*.481,.036,
                   e.rng.choice([gravel,gravel,gravel,b.sand,pitch]))
    for i in (0,2):
        w=Face(p[i],p[i+1])
        w.box(roof,w.length*.5,.218,h-.744,w.length,.191,.218,b.grey)
        w.box(roof,w.length*.5,.247,h-.627,w.length,.139,.039,f.pale)
        for k in range(5):
            u=(k+.5)*w.length/5
            w.box(roof,u,.167,z+2.136,.097,.187,3.794,b.grey)
        for k in range(6):
            u=1.479+k*(w.length-2.958)/5
            w.box(roof,u,.097,h-.476,2.817,.116,.107,oxide)
    e.asset('Long eaves and patched felt',roof)
    # Shallow upper glazing uses the proportions of the neighbouring low wings.
    stripe=Form()
    for j in (0,1):
        w=Face(p[j],p[j+1])
        n=6 if j==0 else 2
        for k in range(n):
            u=(.5+k)*w.length/n
            f.ribbon(stripe,w,u,w.length/n-1.189,z+2.463,1.132,4,frame=f.silver)
            w.box(stripe,u,.356,z+3.143,w.length/n-1.031,.691,.089,f.pale)
    e.asset('Low glazing and shallow shade',stripe)
    b.shell('12A','Short detached volume',b.grey,b.cream)
    b.edges('12A','Pale folded sheets',b.grey,'vertical',trim=b.cream)
    b.seams('12A','Short roof ribs',pitch=.571)
    return e.finish([b.view(VIEWS[0],'11A',1,6.873,16.546,6.921,2.707,22.864),
                     b.view(VIEWS[1],'11A',2,6.013,12.974,18.216,2.519,20.326)],
                    uids=b.uids)
