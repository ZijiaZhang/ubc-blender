"""Copper elevation and companion roofs. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face
from ScienceStudies_CampusAnnex import Outbuildings, TINTS

MODULE='CampusOfficesMall'
UID='VBL10027'
VIEWS=('CampusOfficesFront','CampusOfficesWest')
SCANS={**ESB_SCANS,**{'TRF05 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF05A=((448.066,-2839.575),(448.254,-2838.985),(430.474,-2833.305),(430.125,-2834.397),
      (430.470,-2834.507),(426.533,-2846.830),(425.804,-2846.597),(425.518,-2847.493),
      (443.413,-2853.209),(443.688,-2852.348),(443.350,-2852.239),(447.457,-2839.380))
TRF06A=((395.425,-2808.279),(384.030,-2804.577),(382.929,-2808.359),(394.247,-2812.137))
TRF08A=((479.597,-2863.522),(483.383,-2851.845),(476.020,-2849.458),(472.233,-2861.133))
SURVEY=(('TRF05','VBL10027',9.1952,(TRF05A,)),
        ('TRF06','VBL10028',3.9666,(TRF06A,)),
        ('TRF08','VBL10030',3.0500,(TRF08A,)),)
COLLECTION='386 | South campus · Copper elevation and companion roofs'


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    f=b.f
    copper=e.paint('Burnished copper',(.489,.179,.076),.444,.421)
    cedar=e.paint('Cedar battens',(.357,.133,.053),.581,.064)
    honey=e.paint('Glulam',(.527,.269,.109),.546,.029)
    bronze=e.paint('Brown trim',(.168,.053,.026),.461,.313)
    b.shell('05A','Folded white walls',b.cream,b.grey)
    b.edges('05A','Pale vertical sheets',b.cream,skip=(4,))
    p,z,h=b.sites['05A']
    w=Face(p[4],p[5])
    L=w.length
    a=Form()
    f.ribbed(a,w,L/2,L,z+3.712,h-.458,copper)
    w.box(a,L/2,.129,z+3.798,L,.293,.197,bronze)
    w.box(a,L/2,.143,h-.488,L,.352,.164,bronze)
    for j in range(28):
        w.box(a,L*.232,.113,z+.341+j*.116,L*.454,.168,.103,cedar if j%4 else honey)
    w.box(a,L/2,1.968,z+3.677,L+.282,4.188,.169,bronze)
    w.box(a,L/2,4.071,z+3.681,L+.327,.152,.239,copper)
    w.box(a,L/2,3.491,z+3.296,L+.194,.327,.428,honey)
    for j in range(16):
        u=(j+.5)*L/16
        w.box(a,u,2.026,z+3.526,.112,4.226,.202,cedar)
    for j in range(5):
        u=.354+j*(L-.708)/4
        ground=e.ground(*w.pt(u,3.491,0).xy)
        w.box(a,u,3.491,ground+.227,.417,.431,.552,b.cast)
        a.stem(w.pt(u,3.491,ground+.398),w.pt(u-.191,3.491,z+3.187),.126,.122,f.silver,8)
        e.collider('Canopy pier '+str(j),w.pt(u-.077,3.491,z+1.503),(.285,.321,3.314),w.angle)
    e.asset('Copper fascia and timber shelter',a)
    furniture=Form()
    for j in range(14):
        u=.648+j*(L-1.296)/13
        t=e.ground(*w.pt(u,1.662,0).xy)
        w.post(furniture,u,1.267,t-.053,t+.576,.035,f.silver,10)
        w.post(furniture,u,2.057,t-.053,t+.576,.035,f.silver,10)
        for k in range(12):
            def hoop(a):
                return w.pt(u,1.662+.395*cos(a),t+.576+.329*sin(a))
            furniture.stem(hoop(k*pi/12),hoop((k+1)*pi/12),.035,.035,f.silver,8)
    for j in (0,1,2):
        u=1.849+j*(L-.708)/4
        t=e.ground(*w.pt(u,3.811,0).xy)
        for i in range(5):
            w.box(furniture,u,3.617+i*.095,t+.426,2.256,.084,.107,cedar)
        for s in (-1,1):
            w.box(furniture,u+s*.826,3.813,t+.184,.156,.367,.427,f.iron)
        e.collider('Bench '+str(j),w.pt(u,3.812,t+.239),(.484,2.266,.492),w.angle)
    e.asset('Bicycle hoops and plank seats',furniture)
    b.shell('06A','Low metal return',b.grey,b.sand)
    b.edges('06A','Grey panels',b.grey,'flat',trim=b.steel)
    b.seams('06A','Light metal seams',pitch=.871)
    b.shell('08A','Compact outbuilding',b.sage,b.felt)
    b.edges('08A','Pale horizontal boarding',b.sage,'lap')
    return e.finish([b.view(VIEWS[0],'05A',4,L*.282,13.831,L*.467,4.542,20.681),
                     b.view(VIEWS[1],'05A',4,L+8.051,8.362,L-.987,4.351,19.374)],
                    uids=b.uids)
