"""Ponderosa Office Annexes A, B, C and E. Exterior porches and roof plant."""
import bpy
from WestStudies_Annex import Annex, SCANS, panels, along
from WestStudies_PonderosaNorth import porch, unit
from WestStudies_Audain import letters
from WestStudies_CIRS import span


VIEWS = ('PonderosaA','PonderosaB','PonderosaC','PonderosaE')
A = [(-276.998,-115.713),(-276.998,-113.788),(-301.754,-113.732),
     (-301.755,-115.695),(-304.333,-115.695),(-304.333,-123.016),
     (-301.613,-123.016),(-301.611,-127.115),(-277.546,-127.140),
     (-277.546,-123.039),(-274.652,-123.043),(-274.647,-115.708)]
B = [(-272.982,-186.716),(-272.951,-144.438),(-285.942,-144.429),
     (-285.971,-186.855),(-284.608,-186.856),(-284.610,-189.434),
     (-277.377,-189.440),(-277.376,-186.712)]
C = [(-292.661,-154.405),(-292.667,-141.258),(-306.391,-141.265),
     (-306.378,-165.851),(-303.974,-165.849),(-303.973,-167.993),
     (-296.585,-167.989),(-296.586,-167.750),(-293.993,-167.748),
     (-293.994,-165.174),(-292.634,-165.172),(-292.634,-163.983),
     (-290.156,-163.981),(-290.162,-154.404)]
E = [(-316.102,-155.391),(-316.099,-153.815),(-322.162,-153.804),
     (-322.164,-155.091),(-338.722,-155.061),(-338.713,-150.473),
     (-337.297,-150.475),(-337.287,-144.876),(-338.539,-144.873),
     (-338.537,-144.109),(-352.221,-144.083),(-352.253,-162.200),
     (-340.088,-162.222),(-340.099,-168.126),(-315.782,-168.155),
     (-315.776,-155.393)]


def build(scene):
    k = Annex(scene,'West and Lower Mall | Ponderosa offices','PonderosaGroupMall','PONA','VBL10146')
    uids = dict(PONA='VBL10146',PONB='VBL10343',PONC='VBL10344',PONE='VBL10151')
    for code,uid in uids.items():
        shell = next(o for o in scene.objects if o.name.startswith('BLD_'+code+'_'))
        assert shell['uid']==uid
    k.col['source'] = 'UBC VBL10146 10343 10344 10151. 2016 Annex B, UBC Legacies, HRDEM'
    k.code = 'Ponderosa offices'

    def block(poly,z,h,bays,omitted):
        k.block(poly,poly,z,h)
        w = panels(poly)
        for j,face in enumerate(w):
            if j in omitted:
                continue
            n = bays.get(j,0)
            k.siding(face,z,h,n,[z,(h+z)/2],front=n==0)
        return w

    def porch_face(w,floor,H,windows,upper):
        k.siding(w,floor,H,0,[floor,(floor+H)/2],front=True)
        for z,bays in ((floor,windows),((floor+H)/2,upper)):
            for u in bays:
                k.window(w,u,z,z+(H-floor)*.5-.588)
        for u in (0.,w.span):
            w.box(k.posts,.092,u,(H+floor-.803)/2,.181,.175,H-floor-.097,k.dark)

    def shield(w,a,b,z):
        w.box(k.fascia,.726,(a+b)*.5,z,1.647,b-a,.163,k.ivory[1])
        outer = along(w,1.529,a,b)
        k.band(outer,0.,outer.span,z-.314)
        for v in (a+.094,b-.094):
            w.box(k.posts,1.362,v,z-1.628,.113,.121,3.259,k.char)
            w.box(k.posts,.77,v,z-.169,1.424,.133,.202,k.dark)

    # A. The ground falls by over three metres toward the rear access.
    az,ah = 83.274,90.8
    a = block(A,az,ah,{1:7,4:2,6:1,7:6,8:1,10:2},[9])
    porch_face(a[9],az,ah,[],[1.42])
    porch(k,a[9],1.421,az,317,2.153,1.846)
    shield(a[9],.043,2.821,86.442)
    k.sign(a[10],2.892,85.237,'Ponderosa Annex A','West Mall')
    for w in (a[4],a[7],a[1]):
        n = max(2,round(w.span/3.527))
        for j in range(n):
            u = (j+.5)*w.span/n
            z = k.grade(w.p(.371,u,0).xy)
            if az-z>1.928:
                w.box(k.frames,.062,u,az-1.702,.172,1.826,.721,k.grey)
                for t in range(6):
                    w.box(k.frames,.159,u,az-1.959+t*.101,.142,1.749,.042,k.al)
    unit(k,-293.449,-119.269,ah,3)

    # B. Entrance panel photographed in 2016, with paired leaves, side
    # window, three open treads and fascia address under the tall overhang.
    bz,bh = 84.214,92.0
    b = block(B,bz,bh,{1:3,2:12,5:2},[0,6])
    w = b[0]
    bays = [1.244,5.899,7.413,12.204,13.742,18.638,20.122,
            24.876,26.341,31.048,32.521,36.016,41.223]
    porch_face(w,bz,bh,bays,[*bays,38.937])
    for j in range(11):
        u = 2.96+j*3.593
        w.box(k.posts,.138,u,87.897,.159,.131,7.739,k.dark)
        w.box(k.fittings,.282,u,91.521,.644,.139,.169,k.char)
    porch(k,w,38.811,bz,490,2.621,1.997,pair=True)
    shield(w,35.378,42.136,87.777)
    w.box(k.site,1.713,38.861,87.687,.068,1.752,.278,k.dark)
    letters(k.site,k.col,w,'2029  West Mall',1.752,38.861,87.688,1.511,k.white)
    k.sign(w,40.337,bz+1.755,'Ponderosa Annex B','UBC Press',1.313)
    w.box(k.doors,.149,37.315,bz+1.186,.124,.843,2.346,k.gold)
    w.sheet(k.doors,.221,36.937,37.693,bz+.496,bz+2.197,k.blue[5])
    for u in (33.638,37.097,40.993):
        w.box(k.fittings,.201,u,bz+2.539,.172,.215,.197,k.metal)
        w.box(k.fittings,.306,u,bz+2.531,.056,.174,.131,k.white)
    porch_face(b[6],bz,bh,[],[1.395])
    porch(k,b[6],1.276,bz,281,1.716,1.462)
    unit(k,-282.618,-153.835,bh,2)
    unit(k,-282.301,-177.138,bh,2)

    # C. The upper timber stair along the eastern return connects the
    # protruding central landing to the upper office door.
    cz,ch = 82.114,89.6
    c = block(C,cz,ch,{1:3,2:7,5:2,12:2},[0,8])
    w = c[0]
    porch_face(w,cz,ch,[2.413,4.012,6.441,10.764,12.344],
               [3.914,5.527,8.731,10.773,12.354])
    porch(k,w,8.663,cz,654,1.996,1.593)
    k.sign(w,7.361,83.807,'Ponderosa Annex C','West Mall',1.553)
    upper = .5*(cz+ch)
    k.entry(w,1.289,upper,ch-.546,'C upper')
    w.box(k.deck,1.221,1.279,upper-.142,2.512,2.589,.267,k.oak)
    k.flight(w,1.349,8.761,2.559,cz,upper,1.234)
    k.barrier(w,2.409,.042,2.593,upper)
    for u in (.173,2.408):
        w.box(k.posts,2.172,u,83.476,.157,.154,5.109,k.dark)
    porch_face(c[8],cz,ch,[],[1.28])
    porch(k,c[8],1.392,cz,282,1.697,1.237)
    unit(k,-302.259,-159.119,ch,2)

    # E. L-shaped wing with the entry facing the internal court, opposite
    # the path from the Lower Mall campus parking area.
    ez,eh = 80.271,87.35
    e = block(E,ez,eh,{1:2,3:5,6:2,9:4,10:5,11:3,12:1,13:7,14:3},[2,4])
    porch_face(e[4],ez,eh,[.842],[1.323,3.503])
    porch(k,e[4],2.678,ez,500,2.449,2.164)
    shield(e[4],.583,4.514,83.361)
    k.sign(e[4],4.013,82.136,'Ponderosa Annex E','2034 Lower Mall',1.168)
    porch_face(e[2],ez,eh,[],[])
    porch(k,e[2],.609,ez,283,1.267,1.626)
    unit(k,-349.047,-154.106,eh,3)
    unit(k,-328.244,-161.371,eh,2)
    result = k.put([(VIEWS[0],-268.249,-128.745,(-277.012,-122.991,85.567),21.536),
                    (VIEWS[1],-264.284,-151.338,(-272.996,-148.259,86.041),22.152),
                    (VIEWS[2],-287.128,-143.536,(-292.671,-148.196,84.069),17.426),
                    (VIEWS[3],-330.321,-147.307,(-338.721,-152.354,82.431),23.156)])
    result['uids'] = list(uids.values())
    return result
