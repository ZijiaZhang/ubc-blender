"""UBC Farm. Harvest outbuilding and the small tool shed under the trees.

Additive to FarmMall. UBC Timeslider geometry and NRCan local sections
in the campus Garden frame. See ScienceStudies_Harvest.md for offsets.
"""
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10245'
MODULE='HarvestMall'
VIEWS=('HarvestGable','HarvestShed')
# Clockwise. Point 0 to 1 follows the low edge of the tool shed.
TOOL=((79.018,-2142.109),(73.200,-2146.535),(69.153,-2141.214),(74.971,-2136.788))
EAST=((148.325,-2175.589),(144.742,-2170.036),(149.595,-2167.096),(153.087,-2172.533))
UP=Vector((0,0,1))


def build(scene):
    e=Exterior(scene,'FRM2',UID,'593 | UBC Farm · Harvest annex and tool shed',MODULE)
    e.code='HARV'
    e.col['sources']='UBC Timeslider 742 and 748, NRCan 1 m DSM, Google Maps obliques'
    e.col['reference_credit']='Location comparison © OpenStreetMap contributors, ODbL 1.0'
    wood=e.use('Science | Aged seat',2.19)
    concrete=e.use('Science | Patched concrete',1.91)
    pale=e.use('Garden | Coping',2.675)
    zinc=e.use('Garden | Pewter')
    steel=e.use('Garden | Aluminium')
    dark=e.use('Street | Graphite')
    white=e.paint('Pale enamel',(.569,.593,.591),.478,.288)
    cladding=e.paint('Weathered fir',(.423,.343,.233),.714,.038)
    silver=e.paint('Aged galvanized sheet',(.345,.369,.373),.527,.442)
    streak=e.paint('Oxidized folds',(.204,.228,.217),.639,.331)
    sage=e.paint('Lichen',(.111,.143,.052),.868,.016)
    r=e.rng
    g=e.ground

    def cover(name,ring,profile,skin,flash):
        """Cross sections in the direction from 0 to 3. Fold down each end."""
        a,b,c,d=[Vector((*p,0)) for p in ring]
        def at(u,v,h):
            return a.lerp(b,u).lerp(d.lerp(c,u),v)+UP*h
        roof,trim=Form(),Form()
        n=round((b-a).length/.152)
        for idx,((v,h),(vv,hh)) in enumerate(zip(profile,profile[1:])):
            if ring is EAST and idx==1:skin=silver
            quad=[at(-.029,v,h),at(-.029,vv,hh),at(1.029,vv,hh),at(1.029,v,h)]
            roof.add(quad+[q-UP*.111 for q in quad],
                     [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],skin)
            for j in range(n+1):
                t=-.029+j*1.058/n
                trim.stem(at(t,v,h),at(t,vv,hh),.023,.023,flash if j%7==0 else skin,7)
                for s in (.097,.518,.902):
                    p=at(t,v+s*(vv-v),h+s*(hh-h))
                    trim.stem(p+UP*.017,p+UP*.035,.017,.012,zinc,6)
            for t in (-.029,1.029):
                trim.stem(at(t,v,h-.052),at(t,vv,hh-.052),.077,.077,flash,8)
        for i,(v,h) in enumerate(profile):
            if 0<i<len(profile)-1:
                trim.stem(at(-.036,v,h),at(1.036,v,h),.103,.103,flash,10)
            else:
                trim.stem(at(-.031,v,h-.086),at(1.031,v,h-.086),.087,.087,flash,9)
        e.asset(name+' · pitched metal sheets',roof,solid=True)
        e.asset(name+' · corrugations, screws and folded edge',trim)

    def walls(name,ring,uid,low,high,entrance):
        tool=uid=='VBST10747'
        block,finish=Form(),Form()
        e.body(block,list(reversed(ring)),min(g(*q) for q in ring)-.519,low-.135,
               wood if tool else pale,dark,concrete)
        e.asset(name+' · shell',block,solid=True)['timeslider_uid']=uid
        for j in range(4):
            a,b=(j+1)%4,j
            w=Face(ring[a],ring[b])
            L=w.length
            top=lambda i: high if i>=2 else low
            n=round(L/(.197 if tool else .313))
            for i in range(n):
                t=(i+.5)/n
                h=(1-t)*top(a)+t*top(b)-.061
                z=g(*w.pt(t*L,.081,0).xy)
                w.box(finish,L*t,.021,z-.018,L/n,.184,.515,concrete)
                k=r.choice((cladding,cladding,cladding,pale)) if tool else pale
                w.box(finish,L*t,.035,(h+z+.133)*.5,L/n-.006,.089,h-z-.133,k)
                w.box(finish,L*i/n,.092,(h+z+.209)*.5,.038,.052,h-z-.209,
                      cladding if tool else white)
                w.box(finish,L*t,.096,z+.182,L/n,.076,.078,zinc)
            for u,t in ((.059,a),(L-.059,b)):
                z=g(*w.pt(u,.089,0).xy)
                w.box(finish,u,.109,(z+top(t))*.5,.119,.096,top(t)-z,wood if tool else steel)
            if j==entrance:
                m=L*.472
                z=g(*w.pt(m,.209,0).xy)
                w.box(finish,m,.161,z+1.021,2.377,.127,2.091,dark)
                for side in (-1,1):
                    u=m+side*.562
                    for i in range(7):
                        w.box(finish,u+(i-3)*.159,.233,z+1.009,.154,.066,1.962,
                              wood if tool else silver)
                    for h in (.168,1.879):
                        w.box(finish,u,.287,z+h,1.101,.054,.098,cladding if tool else zinc)
                        w.box(finish,u+side*.353,.328,z+h,.411,.051,.059,dark)
                    w.box(finish,m+side*.098,.319,z+.995,.041,.11,.187,steel)
                w.box(finish,m,.214,z+2.116,2.555,.469,.074,silver)
        e.asset(name+' · weather boards and paired closures',finish)

    walls('Tool shed',TOOL,'VBST10747',76.326,76.326,1)
    cover('Tool shed',TOOL,[(-.036,76.386),(.5,77.083),(1.036,76.386)],silver,white)
    end=Form()
    for j in (1,3):
        w=Face(TOOL[(j+1)%4],TOOL[j])
        L=w.length
        end.add([w.pt(0,0,76.206),w.pt(L,0,76.206),w.pt(L/2,0,76.976)],[(0,1,2)],cladding)
        for i in range(35):
            t=(i+.5)/35
            h=.051+min(t,1-t)*1.316
            w.box(end,t*L,.044,76.241+h*.5,L/35-.006,.091,h,cladding)
    e.asset('Tool shed · pale gables',end)
    # The July panorama shows flowers and green runners along the blank face.
    w=Face(TOOL[1],TOOL[0])
    vine=Form()
    for j in range(28):
        u=r.uniform(.122,7.185)
        z=g(*w.pt(u,.18,0).xy)
        start=w.pt(u,.198,z-.119)
        h=r.uniform(.286,1.81)
        for i in range(12):
            pt=w.pt(u+r.uniform(-.114,.114),.193+r.uniform(.012,.133),z+h*(i+1)/12)
            vine.stem(start,pt,.011,.009,wood,5)
            vine.crown(pt,(.129,.117,.087),sage,r,0)
            if r.random()<.214:vine.crown(pt+w.R@Vector((.098,0,.033)),(.048,.049,.037),white,r,0)
            start=pt
    e.asset('Tool shed · flowering runners',vine)

    # The two roof halves are legible in oblique views. The gable is absent
    # from the older surface grid. Leave its underside open between posts.
    cover('Harvest gable',EAST,[(-.032,78.118),(.5,79.044),(1.032,78.118)],white,silver)
    a,b,c,d=[Vector((*p,0)) for p in EAST]
    structure=Form()
    def beam(p,q,width,k):
        structure.stem(p,q,width,width,k,4)
    for i in range(9):
        t=i/8
        p=a.lerp(b,t)+UP*77.949
        q=d.lerp(c,t)+UP*77.949
        mid=p.lerp(q,.5)+UP*.898
        for pt in (p,q):
            beam(pt,mid,.104,wood)
            if i%4==0:
                foot=Vector((pt.x,pt.y,g(pt.x,pt.y)-.144))
                beam(foot,foot+UP*.467,.205,concrete)
                beam(foot+UP*.261,pt,.133,wood)
                e.collider('Harvest post '+str(i),(pt+foot)*.5,(.21,.21,pt.z-foot.z))
                beam(pt-UP*.594,pt.lerp(mid,.306),.072,wood)
        if i%2==0:
            beam(p,q,.109,cladding)
            beam(p.lerp(q,.5),mid,.074,wood)
    for u,v in ((a,b),(c,d)):
        beam(u+UP*77.896,v+UP*77.896,.124,wood)
    e.asset('Harvest · timber truss and post lines',structure)['timeslider_uid']='VBST10741'

    # Low flat roof between the new gable and the older detached FRM2
    # building. Stop short of the previous wall and preserve FarmMall.
    off=(a-d).normalized()*2.47
    annex=[tuple(p.xy) for p in (a+off,b+off,b,a)]
    walls('Low addition',annex,'VBST10741',77.562,77.562,1)
    cover('Low addition',annex,[(-.042,77.621),(1.026,77.723)],pale,silver)
    weather=Form()
    for i in range(82):
        t=r.uniform(.022,.976)
        s=r.uniform(.076,.941)
        p=a.lerp(b,t)+off*s+UP*(77.717-.096*s)
        weather.crown(p,(.143,.118,.026),streak if i%6 else sage,r,0)
    e.asset('Harvest · weathered seams on the lower roof',weather)
    return e.finish([('HarvestGable',154.538,-2166.803,(148.314,-2171.178,77.211),21.23),
                     ('HarvestShed',81.151,-2151.217,(74.467,-2142.449,75.129),25.15)],
                    historical_ids=['VBST10741','VBST10747'])
