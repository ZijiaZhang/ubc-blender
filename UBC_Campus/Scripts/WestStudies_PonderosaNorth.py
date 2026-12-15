"""Ponderosa office annexes F and G. Details shared with A, B, C and E."""
from math import pi, cos, sin

import bpy
from WestStudies_Annex import Annex, SCANS, panels, along
from WestStudies_CIRS import span, prism
from WestStudies_Audain import letters


VIEWS = ('PonderosaG','PonderosaF')
G = [(-308.155,-178.429),(-308.169,-173.829),(-314.859,-173.848),
     (-314.850,-177.249),(-316.614,-177.254),(-316.626,-172.544),
     (-324.569,-172.566),(-324.543,-181.830),(-327.661,-181.839),
     (-327.668,-179.118),(-327.088,-179.115),(-327.105,-172.858),
     (-330.973,-172.869),(-330.969,-174.087),(-336.091,-174.102),
     (-336.065,-183.147),(-343.744,-183.169),(-343.766,-175.122),
     (-348.002,-175.134),(-347.983,-182.147),(-349.677,-182.151),
     (-349.660,-187.960),(-350.367,-187.961),(-350.353,-192.835),
     (-346.322,-192.824),(-344.332,-191.534),(-324.361,-191.478),
     (-324.363,-190.723),(-318.756,-190.707),(-318.755,-191.285),
     (-315.318,-191.276),(-315.326,-188.431),(-313.827,-188.356),
     (-306.266,-188.335),(-306.294,-178.424)]
F = [(-340.266,-111.459),(-340.266,-109.678),(-364.789,-109.660),
     (-364.790,-126.782),(-340.357,-126.774),(-340.354,-119.552),
     (-337.636,-119.545),(-337.635,-111.458)]


def unit(k,x,y,h,count=2):
    """Compact outdoor equipment on an isolated curb. Position estimated."""
    for i in range(count):
        u = x+1.281*i
        k.roof.box((u,y,h+.109),(1.232,1.116,.211),k.cast)
        k.roof.box((u,y,h+.684),(1.114,.991,.987),k.ivory[1])
        for j in range(11):
            k.roof.box((u,y-.503,h+.384+j*.062),(.973,.043,.027),k.grey)
        k.fittings.stem((u,y,h+1.166),(u,y,h+1.212),.41,.398,k.metal,16)
        for j in range(9):
            a,b = j*pi/9,(j+9)*pi/9
            k.fittings.stem((u+.389*cos(a),y+.389*sin(a),h+1.22),
                            (u+.389*cos(b),y+.389*sin(b),h+1.22),.009,.009,k.al,5)
    k.roof.box((x+.5*(count-1)*1.281,y+1.017,h+.184),
               (.818+(count-1)*1.281,.407,.341),k.al)


def porch(k,w,u,z,idx,width=2.192,end=2.871,title=None,sub='',pair=False):
    grade = k.grade(w.p(end,u,0).xy)
    depth = max(.855,end-min(end-.851,max(.578,(z-grade)*1.844)))
    if pair:
        for j in (-1,1):
            k.entry(w,u+j*.547,z,z+3.077,str(idx)+('_R' if j>0 else '_L'))
        k.coords[str(idx)] = [round(v,3) for v in w.p(.161,u,z)]
    else:
        k.entry(w,u,z,z+3.077,idx)
    w.box(k.deck,depth*.5,u,z-.118,depth,width,.215,k.oak)
    for s in (-1,1):
        v = u+s*(width/2-.057)
        w.box(k.rails,depth*.5,v,z+.812,depth,.113,.191,k.rail)
        w.box(k.rails,depth*.5,v,z+.42,depth,.093,.141,k.oak)
        w.box(k.posts,depth-.062,v,z+.163,.139,.143,1.519,k.dark)
    if z-grade>.117:
        axis = span(w.p(depth,u,0).xy,w.p(end,u,0).xy)
        k.flight(axis,0.,axis.span,0.,grade,z,width-.094)
    if title:
        k.sign(w,u+width*.5+.616,z+1.743,title,sub,1.578)


def build(scene):
    k = Annex(scene,'Ponderosa office annexes F and G','PonderosaPairMall','PONF','VBL10152')
    g = next(o for o in scene.objects if o.name.startswith('BLD_PONG_'))
    assert g['uid']=='VBL10153'
    k.code = 'Ponderosa F and G'
    k.col['source'] = 'VBL10152, VBL10153, VBST10180 and 10181, UBC Facilities, HRDEM'
    # The two-storey F block. Preserve the projection towards the lane.
    floor,H = 79.079,86.61
    levels = [floor,82.859]
    k.block(F,F,floor,H)
    fw = panels(F)
    for i,w in enumerate(fw):
        if i==6:
            k.siding(w,floor,H,0,levels,(),True)
            for j,z in enumerate(levels):
                for u in ((3.91,6.931) if j==0 else (1.343,3.91,6.931)):
                    k.window(w,u,z,z+3.141)
        elif i==2:
            k.siding(w,floor,H,4,levels,[(0,9.618,273)])
        else:
            n = {1:6,3:6,4:2,5:1,7:1}.get(i,0)
            k.siding(w,floor,H,n,levels)
    porch(k,fw[6],1.297,floor,655,2.224,2.197,'Ponderosa Annex F','Lower Mall')
    w = fw[2]
    w.box(k.deck,.742,9.618,floor-.112,1.466,1.842,.211,k.oak)
    path = span(w.p(1.457,9.618,0).xy,w.p(3.689,9.618,0).xy)
    k.flight(path,0.,path.span,0.,k.grade(path.p(0,path.span,0).xy),floor,1.831)
    for j in range(6):
        w.box(k.posts,.023,1.561+j*2.722,78.187,.352,.292,1.941,k.cast)
    unit(k,-357.203,-117.711,H,3)

    # G has one storey and a deeply notched plan. Keep all the short
    # returns at the three north courts. Follow the low surveyed roof
    # instead of extruding the annex to the height of its tallest vents.
    base,roof = 79.887,83.846
    prism(k.hull,G,77.117,base-.078,k.cast)
    prism(k.hull,G,base-.097,roof-.216,k.lumber[1])
    prism(k.roof,G,roof-.229,roof-.083,k.gravel)
    gw = panels(G)
    for i,w in enumerate(gw):
        L = w.span
        w.box(k.fascia,.014,L*.5,roof-.212,.253,L,.465,k.dark)
        w.box(k.roof,.022,L*.5,roof+.016,.296,L,.07,k.al)
        w.box(k.fascia,.037,L*.5,base+.023,.151,L,.157,k.oak)
        n = max(1,round(L/.243))
        for j in range(n):
            w.box(k.skin,.018,(j+.5)*L/n,(base+roof)/2-.153,.059,L/n-.012,
                  roof-base-.146,k.rng.choice(k.lumber[:3]))
        if L>3.6 and i not in (4,9,10,18,22):
            n = max(1,round(L/3.004))
            for j in range(n):
                u = (j+.5)*L/n
                for s in (-1,1):
                    v = u+s*.49
                    w.box(k.frames,.094,v,81.713,.139,.984,2.118,k.dark)
                    w.sheet(k.glass,.173,v-.417,v+.417,80.721,82.725,k.rng.choice(k.blue))
                    w.box(k.frames,.197,v,82.327,.068,.882,.053,k.al)
                    k.counts['lights'] += 1
                w.box(k.fascia,.139,u,80.626,.267,2.139,.088,k.rail)
        for j in range(max(1,round(L/3.217))):
            w.box(k.posts,.087,j*L/max(1,round(L/3.217)),81.672,.152,.136,3.879,k.oak)
    w = gw[3]
    z = max(base,k.grade(w.p(.916,.779,0).xy)+.063)
    k.entry(w,.764,z,z+3.054,776)
    w.box(k.roof,1.437,.889,z+2.848,3.169,2.003,.214,k.rail)
    w.box(k.deck,.779,.886,z-.148,1.568,1.721,.274,k.pave)
    k.sign(gw[1],5.173,81.712,'Ponderosa Annex G','2044 Lower Mall',1.734)
    for x,y in [(-343.729,-186.991),(-333.774,-185.722),(-315.313,-182.469)]:
        unit(k,x,y,roof,2)
    result = k.put([(VIEWS[0],-317.448,-168.49,(-315.653,-177.123,81.447),23.636),
                    (VIEWS[1],-327.807,-122.815,(-338.094,-117.414,82.256),25.261)])
    result['uids'] = ['VBL10152','VBL10153']
    return result
