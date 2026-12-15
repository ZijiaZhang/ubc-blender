"""Courtyard and low roofs. Public exterior context from UBC Vancouver."""
from math import pi, cos, sin
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_Imaging import Facade
from ScienceStudies_Ocean import Face
from ScienceStudies_CampusAnnex import Outbuildings, TINTS

MODULE='CampusShedsMall'
UID='VBL10038'
VIEWS=('CampusShedsFront','CampusShedsWest')
SCANS={**ESB_SCANS,**{'TRF18 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
TRF18A=((408.174,-2845.576),(413.049,-2830.340),(404.258,-2827.527),(399.383,-2842.764))
TRF20A=((452.118,-2931.548),(464.739,-2891.444),(443.214,-2884.669),(438.389,-2900.002),
      (452.633,-2904.485),(449.694,-2913.823),(435.878,-2909.476),(431.022,-2924.909))
TRF21A=((470.059,-2662.193),(474.910,-2648.054),(459.909,-2642.905),(455.058,-2657.045))
TRF21B=((492.238,-2669.493),(497.355,-2654.489),(479.637,-2648.445),(474.519,-2663.449))
TRF22A=((379.994,-2792.351),(384.887,-2777.321),(381.500,-2776.219),(376.607,-2791.250))
SURVEY=(('TRF18','VBL10038',3.9845,(TRF18A,)),
        ('TRF20','VBL10063',4.3600,(TRF20A,)),
        ('TRF21','VBL10049',4.3700,(TRF21A,TRF21B,)),
        ('TRF22','VBL10050',3.9458,(TRF22A,)),)
COLLECTION='413 | South campus · Courtyard and low roofs'


def build(scene):
    b=Outbuildings(scene,MODULE,COLLECTION,SURVEY)
    e=b.e
    f=b.f
    sand=e.paint('Pale gravel',(.421,.406,.362),.803,.022)
    clay=e.paint('Warm joint',(.243,.191,.157),.711,.037)
    chalk=e.paint('Warm siding',(.599,.574,.499),.649,.131)
    b.shell('18A','Small annex',b.grey,b.sand)
    b.edges('18A','Broad panels',b.grey,'flat',trim=b.steel)
    b.seams('18A','Fine roof seams',pitch=.477)
    # Continuous roof around the inset court. Use separate edge lengths
    # from each arm to keep the opening and unequal end walls intact.
    ax=b.shell('20A','Open-sided court',chalk,sand)
    b.edges('20A','Court siding',chalk,'lap',trim=b.cream)
    p,z,h=b.sites['20A']
    wear=Form()
    for i in (0,1,2,3,4,5,6,7):
        w=Face(p[i],p[(i+1)%len(p)])
        L=w.length
        n=max(2,round(L/4.844))
        for j in range(n):
            u=(j+.5)*L/n
            w.box(wear,u,.182,h-.319,L/n-.023,.371,.229,b.cream)
            w.box(wear,u,.117,z+.287,L/n-.029,.152,.219,b.base)
            w.box(wear,u-L/(2*n),.127,z+2.031,.037,.073,3.317,b.grey)
    for j in range(6):
        for i in range(16):
            if 6<=i<=9 and j>=2:
                continue
            x=1.581+i*2.565
            y=1.632+j*3.259
            ax.box(wear,x,y,h-.105,2.541,3.197,.044,e.rng.choice([sand,sand,sand,b.sand]))
            for k in range(4):
                wear.crown(ax.v(x+e.rng.uniform(-.826,.826),y+e.rng.uniform(-1.157,1.157),h-.079),
                           (.287,.318,.009),e.rng.choice([sand,clay,b.sand]),e.rng,0)
    e.asset('Aged court roof and broad fascia',wear)
    # The two neighbouring shallow roofs have different survey dimensions.
    for name,title in [('21A','West pavilion'),('21B','East pavilion')]:
        b.shell(name,title,b.sage,b.roof)
        b.edges(name,title+' edges',b.sage,'flat',trim=b.grey)
        p,z,h=b.sites[name]
        furring=Form()
        for i in (0,1,2,3):
            w=Face(p[i],p[(i+1)%4])
            w.box(furring,w.length/2,.192,h-.557,w.length+.031,.471,.173,b.steel)
            for j in range(round(w.length/.416)):
                w.box(furring,(j+.5)*w.length/round(w.length/.416),.308,h-.727,.061,.227,.231,b.grey)
        e.asset(title+' eave brackets',furring)
    b.shell('22A','Narrow detached roof',b.grey,b.cream)
    b.edges('22A','Vertical metal strips',b.grey,'vertical')
    return e.finish([b.view(VIEWS[0],'20A',1,5.726,18.633,13.616,2.167,21.668),
                     b.view(VIEWS[1],'21A',2,3.116,15.536,9.224,2.296,19.817)],
                    uids=b.uids)
