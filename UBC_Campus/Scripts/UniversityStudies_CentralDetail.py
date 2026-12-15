"""Central at UBC · commercial threshold trims and lit cafe aprons."""
from math import atan2
from UniversityStudies_Detail import Detail,SCANS
from UniversityStudies_Central import PLAN,DOORS


def build(scene):
    from mathutils import Matrix,Vector
    s=Detail(scene,'Central frontage','568 | University Boulevard · Central cafe aprons',
             'CentralDetailMall','VBL10356','UBC CNTL, RWA east and cafe detail, entrances 0–15')
    s.rot=Matrix.Rotation(atan2(-.27117753,.96252935),3,'Z')
    s.base=Vector((318.05,-320.528,0))
    white,pearl,mortar,umber,coal,cast,drip,cedar,teak,pave,band=s.finishes
    # The two double-height cafe walls have extra rails in the lower
    # openings. Keep the original transoms, signs and dark sills.
    _,P,B,R=s.edge((68.021,.512),(73.768,.512))
    for i in range(4):
        u=5.747*(i+.5)/4
        z=s.grade(*P(u,.226,0).xy)
        for j in range(1,6):
            B(s.trim,u,.219,z+.639+j*.372,5.747/4-.018,.083,.043,s.enamel)
        B(s.trim,u,.202,94.921,5.747/4-.029,.132,.059,s.al)
    B(s.trim,2.873,.403,96.119,5.914,.759,.152,s.grey)
    # Glazed east end facing the crossing. Deep horizontal divisions
    # return around the southeast corner behind the cafe columns.
    L,P,B,R=s.edge((73.768,.512),(73.687,10.582))
    n=round(L/1.521)
    for i in range(n):
        c=L*(i+.5)/n
        z=s.grade(*P(c,.226,0).xy)
        if i<n-2:
            for h in range(1,6):
                B(s.trim,c,.218,z+.639+h*.372,L/n-.034,.079,.038,s.enamel)
        B(s.trim,c,.212,92.748,L/n-.037,.107,.072,s.al)
        if i in (1,3,5):
            B(s.trim,c,.189,93.777,.096,.206,1.986,s.al)
    # The existing east sign stands off its glass. Give the lettering
    # two backing bars and suspended side clips.
    for k in (94.869,95.244):
        B(s.trim,2.833,.381,k,2.693,.043,.039,s.carbon)
        for u in (1.561,4.107):
            B(s.trim,u,.283,k,.035,.224,.047,s.zinc)
    for x in (2.61,4.03,72.21):
        for j in range(5):
            y=2.183+j*1.814
            s.lenses.stem((x,y,96.135),(x,y,96.149),.087,.087,s.globe,12)
            s.stats['downlights']+=1
    for a,b in (((9.642,1.666),(18.219,1.666)),((18.219,.876),(38.671,.876)),
                ((38.671,.686),(50.423,.686)),((50.423,1.842),(56.792,1.842)),
                ((56.792,.512),(68.021,.512)),((70.652,13.393),(67.271,24.764)),
                (PLAN[2],PLAN[3])):
        L,P,B,R=s.edge(a,b)
        n=max(1,round(L/1.521))
        for j in range(n):
            c=L*j/n
            # Original awning tongues and base attachment points.
            B(s.trim,c,.189,92.498,.179,.214,.471,s.carbon)
            B(s.accents,c,1.897,92.474,.086,.026,.121,s.al)
            for k in (92.321,92.676):
                s.bolt(P,c,.301,k,.013)
            s.bolt(P,c,1.91,92.474,.011)
            if j%2==0:
                B(s.lantern,c+.5*L/n,.806,92.432,.121,.147,.017,s.sconce)
                s.stats['sconces']+=1
    # Use the same offset as the modeled shop exit at each GIS point.
    for i,(x,y) in enumerate(DOORS):
        if i in (10,12):d=(0,-1)
        elif i in (4,5,6,15):d=(-.272,.962)
        elif i==14:d=(0,1)
        elif i in (7,9):d=(-.962,-.272) if i==7 else (-1,0)
        else:d=(1,0)
        _,P,B,R=s.edge((x,y),(x+d[0],y+d[1]))
        z=s.grade(x,y)+.036
        t={4:.063,5:-.949,6:-.223,7:-1.833,10:.833,14:-.116,15:-.31}.get(i,0.)
        B(s.accents,0,t+.421,z+.031,1.187,.237,.023,s.al)
        B(s.accents,0,t+.435,z+.144,.949,.018,.149,s.zinc)
        for side in (-1.,1.):
            s.bolt(P,.407*side,t+.447,z+.195,.009)
            for h in (.255,1.231,2.341):
                s.bolt(P,.536*side,t+.446,z+h,.009)
        if i==13:
            for c in (-1.081,1.081):
                s.down(P,c,.974,z+2.798,.078)
            B(s.trim,-.877,.332,z+1.177,.174,.204,.361,s.carbon)
            s.accents.stem(P(-.877,.418,z+1.177),P(-.877,.46,z+1.177),.053,.053,s.al,12)
            for c in (-.602,.602):s.bolt(P,c,.445,z+2.628,.011)
    # Steel clips bridge the inset wood pieces of the existing concrete
    # seat walls under the row of cafe tables.
    for x in (9.296,30.537,55.223,62.169):
        g=s.grade(x,-3.087)
        for j in range(4):
            u=x+(j-1.5)*.731
            s.trim.box((u,-3.087,g+.516),(.033,.517,.016),s.al)
            for v in (-3.337,-2.837):
                s.trim.box((u,v,g+.467),(.033,.016,.102),s.al)
        for k in (-.977,.977):
            s.trim.box((x+k,-3.087,g+.026),(.129,.558,.106),drip)
    for x0,n in ((18.117,3),(24.613,5),(46.224,4),(67.081,5)):
        for i in range(n):
            x=x0+i*.895
            z=s.grade(x,-3.739)
            for d in (-.284,.284):
                y=-3.739+d
                s.accents.stem((x,y,z-.039),(x,y,z+.046),.074,.073,s.zinc,12)
                for side in (-.051,.051):
                    s.accents.stem((x+side,y,z+.036),(x+side,y,z+.056),.011,.011,s.enamel,6)
    s.view('CentralDetailEntry',53.728,-4.586,(54.064,1.536,90.831),27)
    s.view('CentralDetailCourt',77.032,-4.563,(70.876,.771,92.173),22)
    return s.complete()
