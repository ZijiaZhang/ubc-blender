"""Ritsumeikan–UBC House. Production exterior pending testing."""
from UniversityStudies_House import House,SCANS
from UniversityStudies_HousingGIS import RITS


def build(scene):
    s=House(scene,'Ritsumeikan','368 | Agronomy · Ritsumeikan–UBC House','RitsMall',
            'VBL10250','UBC RITS, 584, 764, 595, 2562, housing photos September 2026, Ritsumeikan')
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    buff=[s.paint('Dune '+str(k),rgb,.775,.014) for k,rgb in enumerate(
        ((.358,.277,.208),(.306,.234,.18),(.339,.268,.213),(.292,.216,.178)))]
    ivory=s.paint('Pale frame',(.594,.558,.438),.454,.256)
    z0=84.601
    cap=95.494
    s.volume('Three residential levels',RITS[0],81.855,cap,buff[0])
    for r,j,L,P,B,R in s.fronts(RITS[0]):
        c=L*.5
        B(s.wall,c,.035,z0-.222,L,.089,1.195,cast)
        for z in (z0+3.053,z0+3.648,z0+6.464,z0+7.055,cap-.655):
            B(s.trim,c,.045,z,L+.032,.116,.063,cast)
        B(s.trim,c,.022,cap-.266,L+.023,.176,.503,mortar)
        B(s.trim,c,.035,cap-.032,L+.097,.221,.079,pearl)
        if L<.413:continue
        s.courses(P,L,.008,z0+.389,cap-.702,104,.007,band)
        if j in (9,11,15,79,81):
            s.brick(s.wall,P,0.,L,.014,z0+.359,cap-.735,buff)
        if L<2.215:continue
        if j in (9,79):
            u=P(0.,0.,0.).x+336.95 if j==9 else c
            s.doors(P,B,u,2.857,ivory)
            if j==9:
                for side in (-1.,1.):
                    v=u+side*(3.021 if side<0 else 2.376)
                    B(s.wall,v,.487,z0+4.993,.751,1.061,10.29,buff[2])
                    B(s.trim,v,.489,z0+.216,.779,1.096,.42,cast)
                s.window(s.lights,B,2.427,.135,4.017,z0+.471,z0+2.727,3,ivory,z0+1.012)
                for k in (1,2):
                    z=z0+3.399*k
                    B(s.wall,c,.079,z-.267,L-.029,.142,1.105,mortar)
                    for i in range(7):B(s.trim,c,.169,z-.661+i*.128,L,.061,.024,ivory)
                    for v in (2.427,u):
                        s.window(s.lights,B,v,.134,4.012,z+.452,z+2.723,3,ivory,z+1.057)
                continue
        bay=j in (3,17,28,41,61,75,81,96,105,110)
        n=max(1,round(L/(4.652 if bay else 3.482)))
        pitch=L/n
        for i in range(n):
            u=(i+.5)*pitch
            projection=bay and i==n//2
            w=min(pitch*.752,3.062 if projection else 1.594)
            if projection:
                B(s.wall,u,.259,z0+5.038,w+.438,.647,10.131,ivory)
                B(s.trim,u,.317,z0+10.159,w+.633,1.141,.168,drip)
            for k in range(1 if j==79 else 0,3):
                z=z0+k*3.392
                lo=z+(.426 if projection else .813)
                top=z+(2.864 if projection else 2.373)
                d=.633 if projection else .139
                B(s.wall,u,d-.072,(lo+top)*.5,w+.169,.156,top-lo+.211,pearl)
                s.window(s.lights,B,u,d+.051,w,lo,top,3 if projection else 2,ivory,
                         lo+.498 if projection else None)
        if j in (22,26,28,30,47,53,104,106,108,112):
            s.hedge(P,B,R,.046,L-.049,1.019,1.044,1.17)
    # Twin wisteria frames stand on either side of the lettering.
    # The UBC pin falls in the opening to the west of the low wall.
    _,P,B,R=s.edge((-331.152,-701.447),(-349.266,-701.447))
    z=s.grade(*P(0.,0.,0.).xy)
    for side in (-1.,1.):
        u=side*6.235
        for x in (side*3.991,side*8.461):
            B(s.decor,x,0.,z+1.597,1.075,1.115,3.438,buff[0])
            B(s.decor,x,0.,z+.139,1.156,1.18,.459,cast)
            B(s.decor,x,0.,z+2.954,1.161,1.18,.507,band)
            s.brick(s.wall,P,x-.533,x+.533,.564,z+.389,z+2.682,buff)
            for dx in (-.331,.331):
                B(s.decor,x+dx,-.637,z+3.451,.168,3.523,.298,mortar)
            s.proxy('Pergola pier',P(x,0.,z+1.664),(1.075,1.115,3.321),R)
        for j in range(8):
            B(s.decor,u,.741-j*.422,z+3.671,6.485,.172,.233,cast)
        for j in range(49):
            x=u+s.rng.uniform(-3.,3.)
            d=s.rng.uniform(-2.29,.846)
            s.plant.crown(P(x,d,z+3.882),(.598,.549,.261),s.rng.choice(s.ivy),s.rng,1)
        for k in range(10):
            x=side*8.27
            d=-1.121-.491*k
            s.trim.stem(P(x,d,z+.057),P(x,d,z+.661),.023,.023,s.zinc,7)
            s.trim.stem(P(x,d,z+.661),P(x,d-.218,z+.661),.023,.023,s.zinc,7)
            s.trim.stem(P(x,d-.218,z+.661),P(x,d-.218,z+.057),.023,.023,s.zinc,7)
    B(s.decor,0.,.628,z+.214,7.982,.834,.644,buff[2])
    for d in (-1.,1.):B(s.decor,d*3.451,.628,z+.4,.948,.833,1.053,buff[0])
    B(s.decor,0.,.639,z+.758,5.998,.581,.416,mortar)
    s.lettering(s.decor,'RITSUMEIKAN   –   UBC  HOUSE',P(0.,.946,z+.758),R,5.062,white)
    B(s.decor,3.991,.595,z+1.957,.677,.051,.347,coal)
    s.lettering(s.decor,'6460',P(3.991,.639,z+1.957),R,.579,white)
    s.proxy('Letter wall',P(0.,.628,z+.433),(7.989,.831,.913),R)
    s.strip(s.path,-340.925,-321.464,-708.176,-700.149,20,9,pave,band)
    for x,y in ((-341.803,-734.989),(-346.335,-744.937),(-331.631,-743.371)):
        g=s.grade(x,y)
        s.decor.stem((x,y,g-.11),(x,y,g+2.778),.058,.051,s.enamel,8)
        s.decor.stem((x,y,g+2.641),(x,y,g+2.896),.113,.194,s.opal,10)
        s.decor.stem((x,y,g+2.894),(x,y,g+3.062),.297,.037,s.enamel,10)
    s.view('RitsEntry',-331.591,-693.764,(-334.324,-707.459,87.455),20)
    s.view('RitsCourt',-344.311,-744.849,(-337.921,-727.582,88.272),26)
    return s.complete()
