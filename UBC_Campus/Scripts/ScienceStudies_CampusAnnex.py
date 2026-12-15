"""Two low annexes. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face

MODULE='CampusAnnexMall'
UID='VBL10023'
VIEWS=('CampusAnnexFront','CampusAnnexWest')
TINTS={'Plinth':(1.156,1.131,1.097),'Splash':(.716,.684,.647),
       'Precast':(1.493,1.512,1.538),'Walk':(1.217,1.194,1.168)}
SCANS={**ESB_SCANS,**{'TRF03 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF03A=((437.208,-2817.464),(428.944,-2814.873),(428.238,-2817.257),(436.557,-2819.705))
TRF04A=((456.418,-2753.525),(459.333,-2744.100),(455.599,-2742.946),(452.685,-2752.370))
SURVEY=(('TRF03','VBL10023',2.3243,(TRF03A,)),
        ('TRF04','VBL10026',3.4515,(TRF04A,)),)
COLLECTION='377 | South campus · Two low annexes'


class Outbuildings:
    """Measured shells with shallow seams and individual surface finishes."""
    def __init__(self,scene,module,collection,survey):
        key,uid=survey[0][:2]
        e=self.e=Exterior(scene,key,uid,collection,module)
        e.col['sources']='UBC Vancouver exterior outlines and TRIUMF public campus photographs'
        self.uids=[s[1] for s in survey]
        self.sites={}
        for code,ref,h,rings in survey:
            e.code,e.uid=code,ref
            for i,ring in enumerate(rings):
                p,z=e.survey(ring)
                self.sites[code[3:]+chr(65+i)]=(p,z-h,z)
        e.code,e.uid=key,uid
        self.base,self.rain,self.cast,self.walk=[e.scan(k,v) for k,v in TINTS.items()]
        self.f=Facade(e)
        self.cream=e.paint('Off white',(.634,.658,.654),.563,.179)
        self.grey=e.paint('Dusty silver',(.397,.419,.433),.569,.333)
        self.sage=e.paint('Pale sage',(.347,.419,.354),.618,.228)
        self.steel=e.paint('Weathered steel',(.216,.257,.289),.473,.396)
        self.blue=e.paint('Blue grey',(.204,.318,.421),.519,.291)
        self.roof=e.paint('Roofing',(.279,.275,.263),.751,.037)
        self.felt=e.paint('Dark felt',(.118,.116,.113),.813,.022)
        self.sand=e.paint('Roof gravel',(.464,.431,.384),.774,.024)
        self.green=e.paint('Turf',(.107,.162,.071),.842,.018)

    def shell(self,key,title,wall,cap,drop=.118,base=None,axis=0):
        e=self.e
        p,z,h=self.sites[key]
        a=Form()
        e.body(a,p,z-1.695 if base is None else base,h-drop,wall,cap,self.base)
        e.asset(title,a,solid=True)
        return Axis(e,p[axis],p[axis],p[(axis+1)%len(p)])

    def edges(self,key,title,finish,style='vertical',trim=None,skip=(),coping=True):
        e=self.e
        p,z,h=self.sites[key]
        cap=trim or self.cream
        skin=Form()
        for j,a in enumerate(p):
            w=Face(a,p[(j+1)%len(p)])
            b=w.length
            if b<.148:
                continue
            u=b/2
            w.box(skin,u,.034,z-.237,b,.167,.951,self.base)
            w.box(skin,u,.131,z+.102,b,.074,.092,self.rain)
            if coping:
                w.box(skin,u,-.013,h-.114,b,.322,.224,cap)
                w.box(skin,u,-.013,h+.009,b+.087,.407,.048,self.f.silver)
            if j in skip:
                continue
            if style=='vertical':
                self.f.ribbed(skin,w,u,b,z+.227,h-.172,finish)
            elif style=='flat':
                self.f.panels(skin,w,u,b,z+.218,h-.177,max(1,round(b/1.346)),
                              max(1,round((h-z)/1.327)),finish)
            elif style=='lap':
                n=max(1,round((h-z-.366)/.171))
                dz=(h-z-.366)/n
                for i in range(n):
                    w.box(skin,u,.046,z+.222+(i+.5)*dz,b,.119,dz-.014,finish)
                    w.box(skin,u,.104,z+.222+i*dz,b,.027,.017,cap)
            w.box(skin,.024,.109,(h+z)/2,.077,.184,h-z-.358,cap)
        e.asset(title,skin)

    def seams(self,key,title,offset=.0,pitch=.631):
        p,z,h=self.sites[key]
        L=Face(p[0],p[1]).length
        b=Face(p[1],p[2]).length
        ax=Axis(self.e,p[0],p[0],p[1])
        n=max(1,round(L/pitch))
        r=Form()
        for j in range(n):
            ax.box(r,(j+.5)*L/n,b*.5,h-.117+offset,.034,max(.141,b-.285),.048,self.f.silver)
        self.e.asset(title,r)

    def view(self,name,key,index,u,d,target,offset,lens):
        p,z,h=self.sites[key]
        w=Face(p[index],p[(index+1)%len(p)])
        x,y=w.pt(u,d,0).xy
        return (name,x,y,tuple(w.pt(target,0,z+offset)),lens)


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    ax=b.shell('03A','Low rectangle',b.grey,b.sand)
    b.edges('03A','Light small-panel siding',b.cream,'flat',trim=b.grey)
    b.seams('03A','Narrow standing seams',pitch=.496)
    bx=b.shell('04A','Second low volume',b.sage,b.roof)
    b.edges('04A','Horizontal laps',b.sage,'lap',trim=b.grey)
    p,z,h=b.sites['04A']
    details=Form()
    for i in (0,2):
        w=Face(p[i],p[i+1])
        w.box(details,w.length/2,.171,h-.496,w.length,.178,.137,b.steel)
        w.box(details,w.length/2,.102,h-.231,w.length+.074,.199,.074,b.f.pale)
    e.asset('Eave band and cap',details)
    return e.finish([b.view(VIEWS[0],'03A',2,1.077,8.741,4.617,1.218,25.128),
                     b.view(VIEWS[1],'04A',0,6.221,6.827,4.211,1.823,20.377)],
                    uids=b.uids)
