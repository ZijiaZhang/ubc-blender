"""Liu Institute. Three-storey office slab and lower seminar wing."""
from math import pi, sin, cos
import random

import bpy
import numpy as np
from mathutils import Vector

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form
from WestStudies_Audain import palette, letters, SCANS
from WestStudies_CIRS import span, prism


VIEWS = ('LiuWest','LiuEast','LiuRoad')
MAIN = [(-332.826,198.940),(-332.796,235.547),(-342.857,235.555),
        (-342.872,217.136),(-343.020,211.250),(-343.030,198.948)]
HALL = [(-351.237,217.142),(-351.233,223.483),(-366.230,223.495),
        (-366.247,201.209),(-365.086,200.065),(-365.178,198.933),
        (-365.607,197.709),(-365.828,196.631),(-365.924,195.808),
        (-365.944,194.704),(-365.693,193.383),(-365.082,192.344),
        (-364.321,191.594),(-363.229,190.829),(-361.998,190.239),
        (-361.160,189.890),(-359.412,189.702),(-358.734,189.747),
        (-356.877,190.294),(-355.487,190.846),(-353.715,192.732),
        (-353.278,193.699),(-352.814,195.539),(-353.024,197.212),
        (-353.365,198.407),(-353.999,199.564),(-354.494,200.450),
        (-351.374,211.256)]
LINK = [MAIN[3],(-343.341,217.140),HALL[0],HALL[-1],
        (-343.710,211.241),MAIN[4]]


def build(scene):
    shell = next(o for o in scene.objects if o.name.startswith('BLD_LIU_'))
    assert shell['uid']=='VBL10177'
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,'West | Liu Institute and conference centre','LiuMall')
    col['source'] = 'VBL10177, VBST10204 + VBST10641, UBC SPPGA, route 2439, 2016/2023 views'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,mullion,letter,navy = palette('liu')
    gm.basic('liu_green',(.097,.199,.174),.217,.413,'Liu | Forest reflection')
    gm.basic('liu_shade',(.189,.292,.273),.218,.313,'Liu | Cloud reflection')
    gm.basic('liu_lime',(.463,.586,.128),.473,.087,'Liu | Lime labels')
    gm.basic('liu_leaf',(.094,.189,.076),.752,.0,'Liu | Bamboo leaves')
    daylight = [blue[1],blue[5],'liu_green','liu_green','liu_shade']
    shell,cap,glass,frames,fins,sill,roundhouse,cedar,doors,monument,printwork,plant = [
        Form() for _ in range(12)]
    r = random.Random(10177)
    stats = dict(panes=0,openers=0,metal_fins=0,rotunda_panels=0,bamboo_culms=0)
    entries = {}

    def walls(ring):
        return [span(a,b) for a,b in zip(ring,ring[1:]+ring[:1])]

    def grade(q):
        return tin(*(world@Vector((*q,0))).xy)

    def body(poly,z,m):
        prism(shell,poly,74.411,z-.219,m)
        prism(cap,poly,z-.226,z-.096,gravel)
        for w in walls(poly):
            w.box(cap,.021,w.span*.5,z-.142,.223,w.span,.297,al)
            w.box(cap,.032,w.span*.5,z+.018,.272,w.span,.061,pale[1])

    body(MAIN,87.026,grey)
    body(HALL,80.787,cast)
    body(LINK,81.549,cast)
    rotunda = HALL[4:27]
    body(rotunda,83.826,wood)
    E,N,W,_,SW,S = walls(MAIN)
    east,north,west = walls(HALL)[:3]

    def pane(w,a,b,z,h,d=.136,material=None):
        w.sheet(glass,d,a,b,z,h,material or r.choice(daylight))
        w.box(frames,d+.042,a,(z+h)*.5,.093,.054,h-z,al)
        w.box(frames,d+.042,(a+b)/2,h,.088,b-a,.061,al)
        stats['panes'] += 1

    # Three distinctive awning lights across each end, grouped lights
    # along the office elevations. Each bay is framed individually.
    for w,n in [(E,33),(N,9),(W,17),(SW,11),(S,9)]:
        L = w.span
        start = 76.973 if w is E or w is S else 76.558
        for j in range(3):
            z = 77.126+j*3.193
            for k in range(n):
                a,b = k*L/n,(k+1)*L/n
                if k%3==1:
                    pane(w,a,b,z+.128,z+1.665)
                    w.box(sill,.18,(a+b)/2,z+.283,.144,b-a,.293,pale[1])
                    w.box(frames,.229,a+.043,z+.886,.099,.076,1.522,letter)
                    w.box(frames,.229,b-.043,z+.886,.099,.076,1.522,letter)
                    w.box(frames,.229,(a+b)/2,z+1.645,.099,b-a,.079,letter)
                    w.box(frames,.253,(a+b)/2,z+.499,.125,b-a,.064,al)
                    stats['openers'] += 1
                else:
                    pane(w,a,b,z+.128,z+1.665)
                pane(w,a,b,z+1.664,z+2.491)
                w.box(sill,.094,(a+b)/2,z+2.849,.102,b-a-.016,.669,cast)
                w.box(frames,.144,a,z+2.846,.091,.047,.719,al)
            for h in (.123,1.655,2.486,3.224):
                w.box(fins,.178,L/2,z+h,.411,L+.242,.059,al)
                w.box(fins,.371,L/2,z+h+.037,.049,L+.264,.043,letter)
                stats['metal_fins'] += 1
        w.box(sill,.083,L*.5,start-.237,.196,L,.576,grey)
        for u in (.019,L-.019):
            w.box(frames,.109,u,81.908,.182,.068,10.082,al)
        if w in (W,N,E):
            for j in range(n):
                pane(w,j*L/n,(j+1)*L/n,75.941,76.667,.194,blue[5])
    # The lower conference side has a salvaged timber roof. Vertical
    # timber reveals along the curved edge follow the full set of GIS chords.
    for j,w in enumerate(walls(rotunda)[:-1]):
        w.box(roundhouse,.104,w.span*.5,80.052,.169,w.span,7.197,wood)
        w.box(cedar,.192,0.,80.019,.113,.085,7.389,fir)
        for h in (76.672,78.912,81.144,83.317):
            w.box(cedar,.166,w.span*.5,h,.146,w.span,.072,wood)
        if j in range(4,19):
            pane(w,.038,w.span-.038,81.308,83.166,.203)
        w.box(cedar,.271,w.span/2,83.629,.706,w.span+.032,.147,fir)
        stats['rotunda_panels'] += 1
    for w,n in [(east,5),(north,12),(west,17),(walls(HALL)[26],9),
                (walls(LINK)[1],6),(walls(LINK)[3],6)]:
        for j in range(n):
            a,b = j*w.span/n,(j+1)*w.span/n
            pane(w,a,b,76.427,79.222)
            pane(w,a,b,79.224,80.392)
            if j%3==0:
                w.box(cedar,.215,a,78.447,.26,.139,4.336,wood)
                w.box(cedar,.329,a,80.465,.849,.174,.193,fir)
        w.box(cedar,.183,w.span/2,80.527,.478,w.span,.162,wood)
    # Entry and circulation strip to International House.
    def door(w,u,idx,n=1,d=.313):
        z = grade(w.p(d+.167,u,0).xy)+.048
        entries[str(idx)] = [round(v,3) for v in w.p(d,u,z)]
        width = n*.957
        w.box(doors,d,u,z+1.274,.153,width+.189,2.542,al)
        for j in range(n):
            c = u+(j-(n-1)/2)*.957
            w.sheet(doors,d+.088,c-.431,c+.431,z+.14,z+2.194,blue[5])
            w.box(doors,d+.154,c+(.358 if not j else -.358),z+1.017,.159,.059,.456,letter)
            w.box(doors,d+.106,c,z+.902,.046,.943,.058,al)
        w.sheet(doors,d+.087,u-width/2,u+width/2,z+2.291,z+2.487,'liu_green')
        w.box(doors,d+.189,u,z+.014,.562,width+.164,.044,pave)
    for w,u,idx,n in [(E,16.037,454,2),(E,29.082,1158,1),(E,13.642,1165,1),
                      (SW,9.711,1166,1),(north,6.483,1157,1),(west,11.45,1156,1),
                      (walls(LINK)[1],3.532,216,1),(walls(LINK)[3],6.582,1167,1),
                      (walls(LINK)[3],1.508,1168,1),(walls(HALL)[26],4.417,1169,1),
                      (walls(rotunda)[21],.362,1170,1)]:
        door(w,u,idx,n)
    E.box(cap,.842,15.602,80.035,1.887,5.213,.159,al)
    for u in (13.437,17.781):
        trim = E.p(1.718,u,80.056)
        fins.stem(trim,E.p(.311,u,80.768),.025,.025,mullion,8)
    E.box(printwork,1.731,15.969,80.036,.085,3.076,.253,grey)
    letters(printwork,col,E,'Liu Institute',1.787,15.969,80.034,2.319,letter)
    # Three concrete panels on the north approach.
    for j,(d,u,text) in enumerate([(1.069,5.927,'SUSTAINABILITY'),
                                    (1.273,8.393,'LIU INSTITUTE'),
                                    (1.836,10.911,'SOCIAL JUSTICE')]):
        z = grade(N.p(d,u,0).xy)
        N.box(monument,d,u,z+1.298,.336,2.178,2.798,cast)
        for a in (-.869,.869):
            for h in (.287,1.482,2.329):
                N.box(printwork,d+.169,u+a,z+h,.031,.022,.024,grey)
        if j==1:
            letters(printwork,col,N,text,d+.181,u,z+1.617,1.892,mullion)
            letters(printwork,col,N,'FOR GLOBAL ISSUES',d+.184,u,z+1.354,1.394,mullion)
            N.box(printwork,d+.181,u+.749,z+2.124,.042,.361,.354,frit[5])
        else:
            N.box(printwork,d+.173,u,z+1.588,.036,1.96,.362,'liu_lime')
            letters(printwork,col,N,text,d+.202,u,z+1.587,1.557,mullion)
    for a,b in ((10.728,12.461),(18.182,20.871)):
        for j in range(13):
            u,d = r.uniform(a,b),r.uniform(.641,1.313)
            z = grade(E.p(d,u,0).xy)
            h = z+r.uniform(2.067,4.213)
            plant.stem(E.p(d,u,z-.079),E.p(d+.066,u+.084,h),.024,.012,wood,6)
            for k in range(6):
                v = h-r.uniform(.106,1.513)
                s = r.choice((-1,1))
                plant.add([E.p(d,u,v),E.p(d+.108,u+s*.19,v+.098),
                           E.p(d+.151,u+s*.459,v+.143),E.p(d+.087,u+s*.192,v+.048)],
                          [(0,1,2,3),(3,2,1,0)],'liu_leaf')
            stats['bamboo_culms'] += 1
    for f,title in [(shell,'Office and seminar masses'),(cap,'Parapets'),(glass,'Green glass'),
                    (frames,'Silver mullions'),(fins,'Four ledges'),(sill,'Spandrels'),
                    (roundhouse,'Rotunda'),(cedar,'Timber deck'),(doors,'Thresholds'),
                    (monument,'Concrete markers'),(printwork,'Institute lettering'),(plant,'Bamboo')]:
        o = gm.asset(col,'Liu Institute | '+title,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        if f in (shell,monument):
            o['collider'] = 'mesh'
    for name,x,y,aim,lens in [
        (VIEWS[0],-349.416,191.231,(-358.173,196.416,79.858),21.872),
        (VIEWS[1],-321.37,214.968,(-332.797,215.029,80.457),21.152),
        (VIEWS[2],-326.737,244.257,(-337.117,235.569,81.927),23.236)]:
        camera(col,name,(x,y,grade((x,y))+1.642),aim,lens).parent = frame
    return dict(uid='VBL10177',testing='pending',doors=entries,cameras=list(VIEWS),
                meshes=sum(o.type=='MESH' for o in col.objects),
                colliders=sum('collider' in o for o in col.objects),**stats)
