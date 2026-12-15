"""Workshops and stores. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face
from ScienceStudies_CampusAnnex import Outbuildings, TINTS

MODULE='SouthWorkshopsMall'
UID='VBL10034'
VIEWS=('SouthWorkshopsFront','SouthWorkshopsWest')
SCANS={**ESB_SCANS,**{'TRF13 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF13A=((369.251,-2904.812),(377.538,-2878.956),(367.490,-2875.736),(359.203,-2901.591))
TRF15A=((427.766,-2924.676),(430.920,-2914.359),(413.458,-2909.020),(410.304,-2919.337))
TRF17A=((379.149,-2835.935),(381.110,-2829.745),(376.294,-2828.221),(374.593,-2833.591))
TRF17B=((388.807,-2850.661),(399.684,-2816.737),(386.733,-2812.585),(375.858,-2846.510))
SURVEY=(('TRF13','VBL10034',4.6071,(TRF13A,)),
        ('TRF15','VBL10035',5.9000,(TRF15A,)),
        ('TRF17','VBL10037',9.5200,(TRF17A,TRF17B,)),)
COLLECTION='404 | South campus · Workshops and stores'


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    f=b.f
    fir=e.paint('Golden soffit',(.431,.234,.116),.572,.028)
    cedar=e.paint('Reddish soffit',(.369,.166,.065),.593,.044)
    opal=e.paint('Spandrel glass',(.418,.573,.583),.278,.337)
    mint=e.paint('Corner reflections',(.116,.263,.261),.203,.497)
    p,z,h=b.sites['17B']
    ax=b.shell('17B','Two-storey long block',b.cream,b.grey,drop=.514)
    L=Face(p[0],p[1]).length
    B=Face(p[1],p[2]).length
    # The timber soffit wraps the glass corner and turns down one end.
    roof=Form()
    ax.box(roof,L/2-.611,B/2-.867,h-.292,L+2.174,B+2.623,.522,b.cream)
    ax.box(roof,L/2-.611,B/2-.867,h-.481,L+2.312,B+2.752,.127,f.silver)
    for j in range(14):
        ax.box(roof,L*.5-.587,-.067-j*.154,h-.591,L+2.151,.143,.127,fir if j%4 else cedar)
    for j in range(11):
        ax.box(roof,-.096-j*.152,B*.5,h-.591,.143,B,.127,cedar if j%3 else fir)
    for j in range(7):
        ax.box(roof,-.851,B-1.038-.159*j,h-2.738,1.682,.153,4.391,fir if j%2 else cedar)
    for i in range(31):
        ax.box(roof,.029+i*1.142,B*.497,h-.019,.021,B-.382,.024,b.grey)
    e.asset('Long roof and returning plank soffit',roof)
    walls=Form()
    for i in range(4):
        w=Face(p[i],p[(i+1)%4])
        a=w.length
        w.box(walls,a/2,.067,z-.117,a,.176,1.171,b.cast)
        w.box(walls,a/2,.131,z+.131,a,.099,.194,b.rain)
        f.ribbed(walls,w,a/2,a,z+.433,h-.556,b.cream)
        if i in (1,2):
            w.box(walls,a/2,.192,z+5.237,a,.183,.111,f.silver)
    e.asset('White standing ribs',walls)
    wall=Face(p[0],p[1])
    end=Face(p[3],p[0])
    glazing=Form()
    for w,u,a,n in [(wall,3.144,6.271,5),(end,B-4.668,9.313,7)]:
        d=a/n
        for j in range(n):
            x=u+(j+.5-n/2)*d
            for t,height in ((1.821,3.204),(6.763,3.632)):
                w.box(glazing,x,.248,z+t,d-.037,.116,height,
                      mint if (j%3) else f.glass[(j+2)%5])
                w.box(glazing,x,.361,z+t+.231,d,.132,.051,f.silver)
                e.stats['windows']+=1
            w.box(glazing,x,.236,z+4.179,d-.037,.097,1.514,opal)
            w.box(glazing,x-d/2,.329,z+4.459,.049,.133,8.297,f.silver)
        for y in (.241,3.458,4.926,8.593):
            w.box(glazing,u,.337,z+y,a,.162,.056,f.pale)
    for u in (8.472,31.272):
        wall.box(glazing,u,.527,z+4.392,4.123,.877,8.313,b.grey)
        for i in range(52):
            wall.box(glazing,u,.987,z+.446+i*.151,4.117,.066,.056,f.silver)
        wall.box(glazing,u-1.359,1.069,z+6.618,1.051,.117,2.967,f.glass[3])
        wall.box(glazing,u-1.359,1.069,z+1.978,1.051,.117,2.157,f.glass[2])
    f.ribbon(glazing,wall,19.873,18.274,z+6.572,1.917,16,frame=f.silver)
    wall.box(glazing,19.873,.419,z+6.578,18.311,.139,.055,f.silver)
    for j in range(5):
        f.ribbon(glazing,wall,12.337+j*3.604,3.127,z+3.177,.786,3,frame=f.silver)
    e.asset('Wrapped glazing and silver wall projections',glazing)
    b.shell('17A','Low separate shelter',b.cream,b.sand)
    b.edges('17A','Folded coping',b.grey,'flat')
    b.shell('13A','Lower workshop',b.sage,b.felt)
    b.edges('13A','Weatherboard and eaves',b.sage,'lap',trim=b.grey)
    b.shell('15A','Pale companion volume',b.grey,b.sand)
    b.edges('15A','Pressed vertical panels',b.cream,'vertical',trim=b.grey)
    b.seams('15A','Workshop roof seams',pitch=.726)
    return e.finish([b.view(VIEWS[0],'17B',0,-7.066,13.745,7.521,4.836,19.478),
                     b.view(VIEWS[1],'17B',3,B*.641,15.916,B*.572,4.187,22.915)],
                    uids=b.uids)
