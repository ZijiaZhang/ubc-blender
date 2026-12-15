"""Old Barn additions. All existing v015 entry and porch geometry stays in place."""
from math import cos, sin, tau
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Estate import Estate


MODULE='OldBarnInfillMall'
VIEWS=('BarnApproach','BarnCourt')
SCANS=scan_table('Barn garden')


def edges(s):
    e=Estate(s)
    # Low masonry stays on the bed side of the Larkin Drive pavement.
    for a,b in (((-110.484,-988.817),(-110.656,-1010.994)),
                ((-108.061,-988.763),(-110.484,-988.817)),
                ((-110.656,-1010.994),(-108.617,-1010.997))):
        w=Run(a,b)
        n=max(1,round(w.length/2.773))
        for i in range(n):
            u=w.interval(i*w.length/n,(i+1)*w.length/n)
            g=s.ground(*u.p(.048,u.length/2,0).xy)
            h=g+.448
            u.box(s.site,-.168,u.length/2,g+.109,.338,u.length,.663,s.stain)
            e.ashlar(u,g-.052,h,.173)
            u.box(s.trim,-.148,u.length/2,h+.073,.453,u.length-.016,.092,s.tread)
            s.solid('Larkin planter wall',u.p(-.147,u.length/2,g+.144),(.421,u.length,.788),u.r)
    s.put(e.stones,'Larkin irregular granite')


def roof(s):
    # The narrow lap wing behind the entrance has a pale cap and low roof forms.
    m=s.basic('Silver folded seams',(.203,.215,.21),.591,.446)
    s.shell.box((-94.605,-999.781,98.771),(2.926,19.892,.109),s.roof)
    for j in range(18):
        y=-1009.55+1.118*j
        s.trim.box((-94.612,y,98.84),(2.967,.019,.026),s.stain)
    for y,x,l in ((-1006.773,-94.42,1.427),(-1003.149,-94.653,.942),(-997.341,-94.621,1.674),
                  (-993.414,-94.461,1.229)):
        s.trim.box((x,y,98.882),(1.067,l+.136,.131),s.stain)
        s.trim.box((x,y,99.059),(.922,l,.296),s.stone)
        s.trim.box((x,y,99.217),(.991,l+.051,.064),m)
        for k in range(5):
            s.trim.box((x+.466,y,98.949+.049*k),(.024,l-.123,.023),s.rail)
    # Folded rake trim and layered returns at the north-facing gambrel.
    p=(-102.131,-987.888)
    for side in (-1,1):
        q=[(p[0]+side*x,p[1]-.021,z) for x,z in
           ((0.,101.567),(4.924,99.431),(6.221,95.017),(6.829,94.467))]
        for a,b in zip(q,q[1:]):
            s.beam(a,b,.171,.179,s.stain)
            s.beam((a[0],a[1]+.076,a[2]+.038),(b[0],b[1]+.076,b[2]+.038),.063,.082,m)
        x=-102.131+side*6.126
        for i in range(3):
            y=-1007.558+i*7.756
            s.line((x,y,94.595),(x+.077*side,y,94.082),.047,m)


def patio(s):
    # South part of UBC hardscape 458. The east walk terminates at y=-1031.881.
    for j in range(10):
        for i in range(17):
            uv=[((i+a)/17,(j+b)/10) for a,b in ((.007,.007),(.993,.007),(.993,.993),(.007,.993))]
            pts=[]
            for u,v in uv:
                y=-1042.26+v*10.277
                x=(-94.939+.243*v)*(1-u)-76.978*u
                pts.append((x,y,s.ground(x,y)+.019))
            s.site.add(pts,[(0,1,2),(0,2,3)],s.rng.choice((s.stone,s.stone,s.tread)))
    # Wooden bench strips under the projecting cafe eave, clear of glazing.
    palette=[s.basic('Sunlit cedar '+str(i),(.321*t,.16*t,.077*t),.748)
             for i,t in enumerate((.72,.82,.98,1.,1.18))]
    for x in (-104.615,-101.144,-97.786,-92.734):
        y=-1032.738
        z=s.ground(x,y)+.021
        for t in (-.818,.818):
            s.site.box((x+t,y,z+.167),(.128,.417,.429),s.stain)
            s.trim.box((x+t,y,z+.364),(.104,.495,.083),s.dark)
        for j in range(6):
            s.site.box((x,y+(j-2.5)*.079,z+.437),(2.303,.071,.072),s.rng.choice(palette))
        for j in range(3):
            s.site.box((x,y+.233,z+.574+.109*j),(2.303,.063,.091),s.rng.choice(palette))
        for t in (-.817,.817):
            s.trim.box((x+t,y+.273,z+.551),(.083,.062,.516),s.dark)
        s.solid('South bench',(x,y,z+.187),(2.303,.534,.581))
    for i in range(7):
        x=-86.153-i*3.368
        s.trim.box((x,-1032.219,94.608),(3.066,.256,.121),palette[2])
        for v in (-1.274,1.274):
            s.beam((x+v,-1032.182,94.509),(x+v,-1032.412,94.584),.063,.075,s.rail)
    # Small courtyard parasol with a shaped underside and radial ribs.
    cloth=[s.basic('Denim shade '+str(i),rgb,.808) for i,rgb in enumerate(
        ((.027,.077,.141),(.037,.097,.187),(.031,.089,.174)))]
    x,y=-90.254,-1037.514
    z=s.ground(x,y)+.023
    s.site.stem((x,y,z-.06),(x,y,z+.119),.332,.296,s.stain,12)
    s.line((x,y,z+.094),(x,y,z+2.862),.043,s.rail)
    for j in range(8):
        def arc(i,d,h):
            a=tau*i/8
            return (x+d*cos(a),y+d*sin(a),z+h)
        a,b,e,f=arc(j,1.633,2.176),arc(j+1,1.633,2.176),arc(j,1.644,2.011),arc(j+1,1.644,2.011)
        m=arc(j+.5,1.546,2.134)
        s.site.add([(x,y,z+2.837),a,m,b,e,f],[(0,1,2),(0,2,3),(2,1,0),(3,2,0),
                   (1,4,5,3),(3,5,4,1)],cloth[j%3])
        s.line((x,y,z+2.803),a,.016,s.al)
        s.line((x,y,z+1.926),arc(j,.787,2.473),.014,s.rail)
    s.site.stem((x,y,z+.674),(x,y,z+.738),.695,.699,palette[3],24)
    s.solid('Patio table',(x,y,z+.333),(1.127,1.127,.867))
    for j in range(3):
        a=j*tau/3+.161
        u,v=x+1.048*cos(a),y+1.048*sin(a)
        h=s.ground(u,v)
        s.site.stem((u,v,h-.053),(u,v,h+.425),.097,.089,s.rail,8)
        s.site.stem((u,v,h+.408),(u,v,h+.466),.264,.262,palette[1],12)
        s.solid('Round seat',(u,v,h+.208),(.424,.424,.55))


def build(scene):
    s=Addition(scene,'Barn garden','VBL10157',465,'Larkin · Barn garden and terrace',MODULE,
               'OldBarnMall and UBC paving 458, bed 1194. UBC Properties Trust and UNA aerials',
               (-97.484,-1012.661,91.532))
    edges(s)
    roof(s)
    patio(s)
    s.stats.update(terrace_panels=170,benches=4,parasols=1)
    s.eye('BarnApproach',-113.721,-981.927,(-105.426,-989.389,95.719),21.648)
    s.eye('BarnCourt',-81.884,-1040.632,(-91.756,-1032.576,93.379),22.137)
    return s.finish()

