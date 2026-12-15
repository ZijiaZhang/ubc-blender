"""Iona service lane, Chancellor Mews and the paired boulevard crossing."""
from math import pi, sin, cos, atan2
from mathutils import Vector, Matrix
from Maquette import Form
from Campus_Access import group
from StreetStudies_Theology import Chancellor, SCANS

MODULE = 'CoastWalk'
VIEWS = ['CoastDrive','CoastGate']


def build(scene):
    col = group(scene,'357 | Coast · Chancellor Boulevard',MODULE)
    col['reference'] = 'Routes 7506,2684,3368,3486,1326/1327. Bollard anchors 8 and 9.'
    site = Chancellor(scene,col,(188.,352.,79.),'Coast | ',3486)
    site.setup()
    z,use,rng,block = site.z,site.use,site.rng,site.block
    worn = use('West crossing | Worn lines')
    tar = use('Thunderbird | Bitumen')
    blue = use('Southern | Porcelain blue')
    oxid = use('Agricultural | Oxidised drain')
    asphalt = use('Lower | Resurfaced',1.69)
    for path in (((179.14,341.89),(179.24,306.47),(180.12,302.32),(182.81,295.73),
                  (186.06,291.84),(190.33,288.4),(194.57,286.54),(200.89,284.74)),
                 ((202.28,290.63),(199.28,291.07),(194.73,292.86),(191.15,295.68),
                  (189.11,298.01),(187.49,300.68),(185.36,306.18),(184.97,309.33),(184.91,338.45)),
                 ((184.89,348.35),(184.89,362.75),(185.07,366.21),(185.57,368.72),
                  (188.5,375.24),(191.65,380.56)),
                 ((183.13,375.36),(182.83,373.36),(181.27,369.67),(180.26,365.11),
                  (180.26,347.25),(179.14,342.11)),
                 ((191.85,380.76),(193.56,381.62)),((196.27,383.15),(201.67,386.05),(223.38,391.49)),
                 ((220.19,396.48),(211.46,394.37),(198.14,390.68),(197.4,390.59)),
                 ((194.83,390.69),(192.83,391.48),(191.74,392.65),(190.73,394.38),
                  (190.5,396.14),(190.73,397.69),(191.39,398.87),(193.03,400.68),(197.11,401.94)),
                 ((199.95,402.82),(221.87,408.18))):
        # Gutter on the street side. Openings align with the median path.
        site.kerb(path[::-1],.092)
    for path,w in ((((201.72,291.49),(197.12,292.62),(193.82,294.55),(190.14,298.13),
                      (188.44,300.98),(186.35,306.53),(185.98,309.58),(185.98,338.75)),.911),
                   (((185.88,348.44),(185.9,365.1),(186.64,368.65),(189.02,373.83),
                      (191.87,377.94),(194.25,381.6)),.82),
                   (((196.166,390.58),(198.64,402.31)),.639)):
        for a,b in site.spans(path,1.512):
            site.strip(site.paving,a,b,w,-w,rng.choice((site.cast,site.cast,site.patch)),.011,gap=.009)
    site.herringbone(187.69,341.86,192.68,348.16,36,45)
    for a,b in site.spans([(185.99,338.77),(185.97,348.337)],1.59):
        site.strip(site.paving,a,b,.932,-.926,site.cast,.011,gap=.008)

    paint,iron = Form(),Form()
    for u,v,m in ((194.68,383.66,7),(198.89,403.2,6)):
        for j in range(m):
            p = Vector((u+j*.181,v+j*.973))
            d = Vector((.98,.216))
            for a,b in site.spans([p-d*1.041,p+d*1.041],.216):
                k = worn if rng.random()<.62 else site.white
                site.strip(paint,a,b,.221,-.231,k,.009,gap=.003)
                for _ in range(rng.randrange(3)):
                    t = rng.uniform(-.222,.18)
                    site.strip(paint,a.lerp(b,.137),a.lerp(b,rng.uniform(.31,.94)),
                               t+rng.uniform(.011,.06),t,asphalt,.011)
    for start,end in (((189.18,403.371),(221.866,411.674)),((199.17,386.784),(221.36,392.36))):
        for j,(a,b) in enumerate(site.spans([start,end],1.06)):
            if j>=14 or j%2==0:
                site.strip(paint,a,b,.044,-.044,worn,.008,gap=.012)
    for x,y in ((181.098,320.418),(180.89,342.14),(184.634,347.355),(190.412,344.169)):
        h = z(x,y)
        iron.stem((x,y,h-.044),(x,y,h+.015),.273,.274,oxid,22)
        iron.stem((x,y,h+.015),(x,y,h+.018),.237,.238,tar,21)
        for j in range(-5,6):
            l = (.223**2-(j*.04)**2)**.5
            iron.box((x+j*.04,y,h+.021),(.021,l*2,.008),site.iron)
    site.put('Weathered crossing paint',paint)
    site.put('Iron covers',iron)

    # Retain the middle and eastern post at survey anchors 9 and 8.
    for x,y in ((181.029,349.032),(184.411,349.159),(183.946,376.654)):
        h = z(x,y)
        for lo,hi,r,R,k in ((-.067,.087,.123,.109,site.dark),(.087,.71,.092,.092,site.dark),
                            (.71,.799,.096,.098,site.white),(.799,.883,.093,.089,site.dark),
                            (.883,.924,.121,.121,site.dark),(.924,1.004,.119,.051,site.dark)):
            site.metalwork.stem((x,y,h+lo),(x,y,h+hi),r,R,k,13)
        block('Fluted gate post',(x,y,h+.484),(.206,.206,1.039))
    for x,y in ((185.67,334.48),(181.86,373.29),(201.598,400.45),(219.13,400.32)):
        site.lantern(x,y)
    for x,y,a,name in ((185.67,334.48,pi*.5,'Chancellor Mews'),
                       (181.86,373.29,-.22,'Iona Drive')):
        o = Vector((x,y,z(x,y)+2.966))
        for title,theta,H in ((name,a,0.),('Iona Drive' if x>183 else 'Chancellor Blvd',a+pi*.5,.237)):
            M = Matrix.Rotation(theta,3,'Z')
            w = 1.447 if len(title)>10 else 1.079
            p = o+M@Vector((w*.5+.065,0,H))
            site.metalwork.box(p,(w,.042,.194),blue,M)
            for s in (-1,1):
                site.letters(title,p+M@Vector((0,s*.028,0)),w*.851,theta+(pi if s>0 else 0.),site.white)
    for x,y in ((201.55,401.671),(203.62,410.48)):
        h = z(x,y)
        p = Vector((x,y,h+2.019))
        M = Matrix.Rotation(-1.319,3,'Z')
        site.metalwork.stem((x,y,h-.048),(x,y,h+2.282),.032,.03,site.metal,9)
        site.metalwork.box(p+M@Vector((0,-.039,0)),(.597,.023,.662),site.white,M)
        site.metalwork.stem(p+M@Vector((0,-.051,0)),p+M@Vector((0,-.061,0)),.277,.277,site.red,28)
        site.metalwork.box(p+M@Vector((0,-.066,0)),(.444,.008,.089),site.white,M)
        block('No entry sign',(x,y,h+1.081),(.091,.091,2.207))
    x,y = 178.027,341.518
    h = z(x,y)
    p = Vector((x,y,h+2.074))
    M = Matrix.Rotation(.596,3,'Z')
    site.metalwork.stem((x,y,h-.058),p,.037,.035,site.metal,11)
    for u,v,r,R,k in ((0.,-.078,.216,.319,site.dark),(-.081,-.115,.312,.236,site.metal),
                      (-.115,-.138,.236,.056,site.metal)):
        site.metalwork.stem(p+M@Vector((0,u,0)),p+M@Vector((0,v,0)),r,R,k,24)
    site.metalwork.box(p+M@Vector((0,-.045,-1.529)),(.313,.028,.412),site.dark,M)
    for word,t in (('SLOW',-1.405),('DOWN',-1.502),('KIDS',-1.599)):
        site.letters(word,p+M@Vector((0,-.064,t)),.242,.596,site.white)
    block('Mews mirror',(x,y,h+1.07),(.094,.093,2.214))
    site.submit()
    return site.finish([
        ('CoastDrive',(182.293,335.796),(182.857,350.088),1.051,25.5),
        ('CoastGate',(198.357,399.983),(184.986,374.622),1.496,24.5)])
