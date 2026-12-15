"""Mathematics Building and Annex. Keep the two v016 ornamental fronts."""
import bpy
from math import pi
from Maquette import Form
import Garden_Materials as gm
from WestStudies_CIRS import span
from WestStudies_Angus import Returns, SCANS as BASE
from Mall_Math import SCANS as HISTORIC


VIEWS = ('MathsCourt','MathsLane')
SCANS = dict(BASE,**HISTORIC)
MATH = [(-154.165,9.208),(-184.818,9.143),(-184.782,-7.856),
        (-183.429,-7.853),(-183.428,-8.239),(-168.582,-8.208),
        (-168.572,-13.727),(-178.116,-13.747),(-178.115,-14.095),
        (-178.893,-14.096),(-178.866,-26.544),(-182.054,-26.55),
        (-182.044,-31.478),(-178.136,-31.481),(-178.137,-32.006),
        (-168.588,-31.986),(-168.587,-37.412),(-183.744,-37.415),
        (-183.732,-37.616),(-184.98,-37.629),(-185.049,-54.79),
        (-169.839,-54.814),(-169.839,-55.202),(-165.94,-55.194),
        (-165.941,-54.889),(-154.215,-54.865)]
MATX = [(-166.224,-71.65),(-166.257,-88.581),(-162.852,-88.587),
        (-162.855,-89.923),(-148.488,-89.951),(-148.494,-92.101),
        (-135.218,-92.127),(-135.213,-89.84),(-120.593,-89.87),
        (-120.591,-88.388),(-116.905,-88.395),(-116.898,-84.178),
        (-118.129,-84.175),(-118.114,-76.079),(-117.155,-76.082),
        (-117.147,-71.737)]


def build(scene):
    k = Returns(scene,'MATH','VBL10229','Mathematics courts','MathsCourtMall')
    annex = k.height(scene,'MATX','VBL10216')
    k.col['source'] = 'VBL10229 and VBL10216 service entries. UBC Studios July 2019, Mall_Math.'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = k.pal
    paint,sill,metal,amber,mahogany = ['Math | '+v for v in
        ('Linseed paint','Runoff','Oxidized flashing','Porch lens','Mahogany')]
    stu = 'Math | Pebbledash'
    for v in [paint,sill,metal,amber,mahogany,stu]:
        gm.materials[v] = bpy.data.materials[v]
        gm.meters[v] = 2.085 if v in (stu,sill) else 1.
    fittings,gutters,seat = Form(),Form(),Form()
    k.stats['window_groups'] = 0

    def triplet(w,u,z,width,tall,n):
        height = 3.497 if tall else 2.607
        k.window(w,u,z,width,height,n,None,paint)
        k.stats['window_groups'] += 1
        for j in range(n):
            b = width/n
            mid = u+((j+.5)/n-.5)*width
            split = height-.861
            w.box(fittings,.381,mid,z+split,.064,b,.057,paint)
            w.box(fittings,.384,mid,z+height-.423,.063,b,.026,paint)
            for v in (-.167,.167):
                w.box(fittings,.392,mid+v*b,z+height-.429,.056,.027,.862,paint)
            if tall:
                for h in range(1,4):
                    w.box(fittings,.377,mid,z+h*split/4,.052,b,.028,paint)
                w.box(fittings,.382,mid,z+split/2,.064,.031,split,paint)
        for sign in (-1,1):
            w.box(k.trim,.349,u+sign*(width/2+.083),z+height/2,.189,.095,height+.21,stu)
        w.box(k.trim,.358,u,z-.171,.176,width+.414,.123,sill)
        w.box(k.trim,.401,u,z+height+.087,.21,width+.413,.137,stu)

    def wing(points,top,layout,entries,low):
        walls = [span(a,b) for a,b in zip(points,points[1:])]
        for idx,w in enumerate(walls):
            N = layout.get(idx,0)
            k.base(w,stu,top)
            w.box(k.trim,.214,w.span/2,low+.481,.141,w.span,.179,sill)
            w.box(k.cap,.253,w.span/2,top+.136,.411,w.span+.071,.084,metal)
            if N:
                step = w.span/N
                for j in range(N):
                    u = (j+.5)*step
                    if not any(abs(v-u)<step*.61 for t,v in entries.values() if t==idx):
                        triplet(w,u,low+1.54,min(2.713,step-.583),False,3 if step>2.862 else 2)
                    triplet(w,u,low+5.786,min(2.704,step-.589),
                            idx in ((0,5) if points is MATX else (9,11)),3 if step>2.849 else 2)
                    w.box(fittings,.274,j*step+.088,low+4.842,.127,.164,8.508,stu)
                for side in (.198,w.span-.194):
                    w.box(k.cap,.203,side,top+.254,.347,.616,.326,stu)
                    w.box(k.cap,.215,side,top+.437,.388,.697,.057,metal)
                v = w.span-.312
                gutters.stem(w.p(.463,v,low-.089),w.p(.463,v,top+.109),.051,.051,metal,9)
                for t in range(5):
                    gutters.stem(w.p(.463,v,low+.123+t*2.097),w.p(.463,v,low+.215+t*2.097),
                                 .068,.068,al,9)
        for idx,(i,u) in entries.items():
            w = walls[i]
            z = k.door(w,u,idx,pair=idx in (568,598,1265),mat=mahogany)
            w.box(fittings,.483,u,z+2.736,.333,.373,.199,metal)
            w.box(fittings,.516,u,z+2.655,.261,.274,.112,amber)
            if idx in (568,598,1265):
                w.box(k.cap,.927,u,z+3.056,1.874,3.163,.162,metal)
                for sign in (-1,1):
                    fittings.stem(w.p(.297,u+sign*1.417,z+3.754),
                                  w.p(1.724,u+sign*1.417,z+3.076),.018,.018,al,7)
        return walls

    main = wing(MATH,k.top,{0:9,1:5,4:4,5:1,6:3,9:4,11:2,14:3,15:1,16:4,
                            19:5,20:4,24:3},
                {970:(0,13.927),1379:(1,4.917),598:(5,4.981),1378:(14,3.471),
                 469:(15,1.197),1377:(19,8.547),1376:(19,13.071),568:(22,2.635)},87.092)
    south = wing(MATX,annex,{0:5,1:1,3:4,5:4,7:4,9:1,10:1,12:2,14:1},
                 {968:(0,8.547),1431:(0,13.387),1430:(3,7.13),1429:(7,7.825),1265:(12,4.086)},88.137)
    # Three benches from the south-facing approach, outside door 568.
    for x in (-181.633,-176.557,-158.73):
        y = -56.821
        z = k.grade((x,y))
        for i in range(5):
            seat.box((x,y-.203+i*.106,z+.466),(1.879,.093,.064),wood)
        for i in range(3):
            seat.box((x,y+.258+i*.023,z+.613+i*.108),(1.879,.067,.097),wood)
        for s in (-1,1):
            k.blocks.box((x+s*.641,y,z+.154),(.069,.523,.573),metal)
            k.blocks.stem((x+s*.641,y+.332,z+.175),(x+s*.641,y+.364,z+.914),
                          .036,.036,metal,8)
    k.stats['uids'] = ['VBL10229','VBL10216']
    return k.publish([(VIEWS[0],-192.281,-19.182,(-178.88,-21.564,91.127),23.172),
                      (VIEWS[1],-173.065,-86.432,(-166.236,-80.191,91.292),20.167)],
                     [(fittings,'Painted transoms'),(gutters,'Rainwater leaders'),
                      (seat,'Court seating')])
