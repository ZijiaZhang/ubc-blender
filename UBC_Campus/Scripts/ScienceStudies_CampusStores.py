"""Warehouse roof and smaller annexes. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face
from ScienceStudies_CampusAnnex import Outbuildings, TINTS

MODULE='CampusStoresMall'
UID='VBL10053'
VIEWS=('CampusStoresFront','CampusStoresWest')
SCANS={**ESB_SCANS,**{'TRF24 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF24A=((469.618,-2892.837),(466.008,-2904.518),(470.220,-2906.011),(474.068,-2894.171))
TRF25A=((399.182,-2808.863),(402.499,-2799.313),(399.692,-2798.338),(396.630,-2807.977))
TRF26A=((408.460,-2771.099),(410.867,-2763.954),(396.423,-2759.087),(394.016,-2766.232))
TRF28A=((422.588,-2872.216),(424.505,-2866.089),(413.466,-2862.634),(413.630,-2862.113),
      (398.077,-2857.246),(386.990,-2892.672),(402.423,-2897.503),(402.697,-2896.631),
      (413.580,-2900.037),(415.302,-2894.535),(412.735,-2893.731),(419.747,-2871.327))
SURVEY=(('TRF24','VBL10053',2.3857,(TRF24A,)),
        ('TRF25','VBL10056',3.2234,(TRF25A,)),
        ('TRF26','VBL10057',3.7137,(TRF26A,)),
        ('TRF28','VBL10059',6.8885,(TRF28A,)),)
COLLECTION='422 | South campus · Warehouse roof and smaller annexes'


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    f=b.f
    buff=e.paint('Pale siding',(.618,.582,.476),.618,.083)
    grey=e.paint('Muted sheet',(.338,.369,.374),.562,.282)
    rib=e.paint('Warm zinc',(.494,.489,.448),.527,.356)
    oxide=e.paint('Brown cap',(.209,.127,.076),.596,.177)
    b.shell('24A','Low narrow rectangle',b.sage,b.felt)
    b.edges('24A','Pale laps',b.sage,'lap',trim=b.grey)
    b.shell('25A','Short rectangular annex',b.grey,b.cream)
    b.edges('25A','Spaced light sheets',b.grey,'flat',trim=b.steel)
    b.seams('25A','Standing metal seams',pitch=.434)
    b.shell('26A','Broad low return',buff,b.grey)
    b.edges('26A','Muted standing ribs',buff,'vertical',trim=oxide)
    # The long body is articulated by the small steps at both ends and
    # the offset on the longer elevation traced by the UBC polygon.
    ax=b.shell('28A','Stepped warehouse',b.grey,b.cream)
    b.edges('28A','Broad metal siding',grey,'vertical',trim=rib)
    p,z,h=b.sites['28A']
    profile=Form()
    for i in (1,3,4,5,7,10):
        w=Face(p[i],p[i+1])
        L=w.length
        n=max(1,round(L/5.839))
        for j in range(n):
            u=(j+.5)*L/n
            w.box(profile,u,.192,h-.518,L/n-.033,.198,.496,rib)
            w.box(profile,u,.213,h-.756,L/n-.031,.264,.069,b.steel)
            w.box(profile,u,.179,z+.773,L/n-.021,.149,.946,b.cast)
            w.box(profile,u,.244,z+.296,L/n-.023,.159,.143,b.rain)
            w.box(profile,u-L/(2*n),.174,z+3.467,.091,.162,4.441,f.silver)
        w.box(profile,L/2,.222,z+1.279,L,.278,.091,b.grey)
    for j in range(44):
        x=-29.526+j*.818
        y=12.053 if x<-29.056 else .773 if x<-23.476 or x>.043 else 3.118
        ax.box(profile,x,(27.513+y)/2,h-.097,.053,27.513-y,.052,f.silver)
    ax.box(profile,-11.491,11.826,h-.064,35.622,.067,.107,rib)
    e.asset('Warehouse roof and concrete apron band',profile)
    w=Face(p[4],p[5])
    for j in range(2):
        shade=Form()
        for k in range(3):
            u=(j*3+k+.5)*w.length/6
            f.ribbon(shade,w,u,w.length/6-.843,h-1.886,.817,4,frame=f.silver)
            w.box(shade,u,.394,h-1.347,w.length/6-.649,.549,.081,b.cream)
        e.asset('High side lights '+str(j),shade)
    return e.finish([b.view(VIEWS[0],'28A',4,8.711,18.779,20.713,3.615,18.974),
                     b.view(VIEWS[1],'28A',5,2.997,17.868,11.095,3.111,22.286)],
                    uids=b.uids)
