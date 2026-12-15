"""WCOM · Café reveal, terrace datum, park soffit and the setback eastern porch."""
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Run, scan_table
from RecreationStudies_Lamps import Lamps
from RecreationStudies_WesbrookCentre import MAIN


MODULE='WesbrookArrivalMall'
VIEWS=('WesbrookCanopy','WesbrookCourt')
SCANS=scan_table('Wesbrook arrival')


def porch(s,w,light,fir):
    u=1.637
    z=s.ground(352.806,-1866.296)+.076
    edge=w.p(6.738,u,0)
    low=s.ground(*edge.xy)+.027
    s.strip(w.p(6.738,u,low),w.p(.067,u,z),2.874,seams=5)
    # Underside boards and retained folded canopy above the GIS entry.
    for i in range(22):
        a=u+(i-10.5)*.155
        w.box(s.trim,.934,a,z+2.778,2.069,.149,.041,s.rng.choice(fir))
    for sign in (-1,1):
        w.box(s.trim,.963,u+sign*1.738,z+2.844,2.117,.042,.172,s.al)
        w.box(s.trim,1.917,u+sign*1.572,z+2.767,.107,.104,.054,s.rail)
        light.disc(*w.p(1.247,u+sign*.839,z+2.698),.099)
    w.box(s.trim,1.988,u,z+2.841,.047,3.512,.196,s.al)
    w.box(s.trim,2.013,u,z+2.754,.027,3.529,.036,s.dark)
    for j in range(7):
        w.box(s.trim,.164+.042*j,1.038,z+.032,.019,1.024,.011,s.rail)
    for a in (.382,1.686,3.113):
        w.box(s.trim,.203,a,z+2.463,.126,.046,.66,s.pearl)
    for h in (z+2.815,z+2.934):
        w.box(s.trim,.127,1.636,h,.163,3.169,.046,s.dark)


def cafe(s,walls,light):
    # The three glazed returns share a continuous low concrete plinth.
    # At the western tip keep the three-riser flight clear of the curb.
    for i in (7,8,9):
        w=walls[i]
        a,b=(4.476,w.length) if i==7 else (0.,w.length-.319 if i==9 else w.length)
        n=max(2,round((b-a)/1.411))
        for j in range(n):
            u=a+(j+.5)*(b-a)/n
            p=w.p(.351,u,0)
            g=min(85.192,s.ground(*p.xy))
            w.box(s.trim,.269,u,(g+85.183)*.5,.563,(b-a)/n-.011,85.416-g,s.stone)
            w.box(s.trim,.301,u,85.36,.637,(b-a)/n-.009,.073,s.tread)
            w.box(s.trim,.168,u,85.438,.122,(b-a)/n-.007,.039,s.al)
        s.solid('Cafe sill',w.p(.276,(a+b)*.5,85.068),(.598,b-a,.645),w.r)
        w.box(s.trim,1.119,w.length/2,89.054,.051,w.length,.284,s.rail)
        w.box(s.trim,1.143,w.length/2,88.912,.032,w.length,.033,s.dark)
        count=round(w.length/1.598)
        for j in range(count):
            u=(j+.5)*w.length/count
            w.box(s.trim,.607,u,88.811,1.036,.101,.073,s.al)
            w.box(s.lights,.613,u,88.774,.877,.064,.019,light.lens)
            s.stats['additional_lenses']+=1
        for k in (.061,w.length-.061):
            w.box(s.trim,.176,k,87.112,.124,.081,3.487,s.pearl)
    # Terrace railing clamps, end returns and handrails.
    for index,d,a,b,h in ((8,.41,.188,walls[8].length-.191,89.293),
                          (12,1.409,.236,27.423,89.316)):
        w=walls[index]
        n=round((b-a)/1.627)
        for i in range(n+1):
            u=a+(b-a)*i/n
            w.box(s.trim,d,u,h+.053,.149,.141,.163,s.rail)
            for k in (.153,.989):
                w.box(s.trim,d+.037,u,h+k,.058,.158,.071,s.al)
        for u in (a,b):
            w.box(s.trim,d,u,h+.558,.077,.059,1.142,s.al)
            w.box(s.trim,d/2,u,h+1.117,d,.074,.051,s.al)


def eaves(s,wall,garden,light,fir):
    # The east deck projects 1.45 m beyond the photographed park frontage.
    for i in range(19):
        wall.box(s.trim,.111+i*.071,13.923,88.958,.066,27.698,.057,s.rng.choice(fir))
    for j in range(9):
        light.disc(*wall.p(.834,1.313+3.108*j,88.878),.117)
    for j in range(8):
        u=1.733+j*3.515
        q=wall.p(.829,u,0)
        z=96.46-2.188*((q.y+1867.197)/31.773)**2
        wall.box(s.trim,.728,u,z-.335,1.397,.144,.179,fir[0])
        light.box(wall,1.107,u,z-.449,.779)
    for a,b in ((10.196,14.674),(16.393,19.811),(25.451,27.598)):
        for z in (89.579,91.647,93.39):
            for end in (a,b):
                garden.box(s.trim,.422,end,z,.043,.127,.059,s.rail)
                for k in (-.037,.037):
                    s.trim.stem(garden.p(.441,end+k,z),garden.p(.457,end+k,z),.012,.012,s.al,6)
    # Light the bays between the glulam tails beneath the park terrace.
    for j in range(9):
        u=3.453+j*3.603
        light.disc(*garden.p(.79,u,88.941),.094)
    for u in (9.978,19.608,25.544):
        garden.box(s.trim,.082,u,87.487,.143,.161,.337,s.dark)
        garden.box(s.lights,.086,u,87.312,.131,.143,.024,light.lens)
        s.stats['additional_lenses']+=1


def build(scene):
    s=Addition(scene,'Wesbrook arrival','VBL10168',565,'Wesbrook · Café and park soffits',MODULE,
               'UBC DP12017, surface 327, UBC Properties Trust and Vision West photographs',
               (348.16,-1867.736,85.23))
    light=Lamps(s)
    fir=[s.basic('Fir lining '+str(i),(.481*t,.227*t,.099*t),.683)
         for i,t in enumerate((.628,.809,.981,1.171))]
    walls=[Run(a,b) for a,b in zip(MAIN,MAIN[1:]+MAIN[:1])]
    porch(s,walls[10],light,fir)
    cafe(s,walls,light)
    eaves(s,walls[12],walls[3],light,fir)
    s.stats.update(cafe_returns=3,east_entrance_width_m=2.874)
    s.eye('WesbrookCanopy',361.328,-1867.152,(354.486,-1866.034,87.721),22.197)
    s.eye('WesbrookCourt',362.584,-1879.782,(354.311,-1872.948,88.424),21.974)
    return s.finish()

