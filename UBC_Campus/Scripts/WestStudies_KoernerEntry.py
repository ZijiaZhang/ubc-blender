"""Walter C. Koerner Library. Street-level finishes under the v008 bowed sill.

Keep the original glazing as the back of the closed vestibule. The v055
Main Mall lettering on the fascia stays in place. See WestStudies_KoernerEntry.
"""
import bpy
import numpy as np
from random import Random
from Campus_Access import Grade, camera, group
from Maquette import Form
from WestStudies_Audain import palette, letters, SCANS
from WestStudies_CIRS import span
from WestStudies_GeographyWalk import opal
import Garden_Materials as gm

VIEWS = ('KoernerEntryClose','KoernerSoffit')


def build(scene):
    frame = scene.objects['EPSG 32610 · Garden frame']
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    lib = next(o for o in scene.objects if o.name.startswith('BLD_KLIB_'))
    pose = world.inverted() @ lib.matrix_world
    a,b = [pose@lib.data.vertices[i].co for i in (120,121)]
    mid = ((a+b)*.5).xy
    w = span(mid,b.xy)
    col = group(scene,'606 | Koerner · Main Mall lobby','KoernerEntryDetail')
    col['source'] = 'VBL10154, door 479, Main Mall 2235, Sep 2022 CIHM0ogKEICAgIDun_j3Kw'
    pale,blue,frit,grey,cast,pave,gravel,wood,fir,al,black,seal,white,navy = palette('KEntry')
    pane,reflex,rim,cap = tones = ['Koerner | '+k for k in ('Pane','Reflection','Alloy','Cap')]
    for key in tones:
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = 1.
    light = opal()
    metal,glass,trim,stone,under,sign,stop = [Form() for _ in range(7)]

    def floor(d,u):
        return tin(*(world@w.p(d,u,0)).xy)

    z0 = lib['grade_m']+4.71
    z = floor(6.21,-.5)+.022
    head = min(z+2.367,z0-.941)
    roof = z0-.605

    # Six leaves on the GIS approach, inset weather seals, alternating hands.
    # Keep the original one-metre spacing and frame depth as the inner skin.
    w.box(stop,6.096,0,(z+roof)/2-.165,.122,10.754,roof-z+.31,black)
    for j in range(-5,6):
        door = -3 <= j <= 2
        w.sheet(glass,6.161,j-.493,j+.493,z-.14,head,pane if door else reflex)
        w.sheet(glass,6.165,j-.493,j+.493,head,roof-.034,reflex if j%3 else pane)
        for u in (j-.472,j+.472):
            w.box(trim,6.177,u,(z+roof)/2,.051,.042,roof-z,seal)
            w.box(metal,6.209,u,(z+head)/2,.065,.031,head-z,al)
            w.box(metal,6.206,u,(head+roof)/2,.084,.028,roof-head,rim)
        for h,r in [(z+.079,.158),(head-.011,.094),(roof-.076,.085)]:
            w.box(metal,6.195,j,h,.092,.983,r,rim)
            w.box(trim,6.214,j,h-r/2,.049,.915,.016,seal)
        if not door:
            w.box(metal,6.197,j,z+1.009,.071,.932,.043,al)
            continue
        side = 1 if j%2 else -1
        for h in (.274,1.143,head-z-.219):
            u = j-.451*side
            metal.stem(w.p(6.241,u,z+h-.059),w.p(6.241,u,z+h+.059),.017,.017,cap,10)
        for u in (j-.324,j+.324):
            w.box(trim,6.213,u,z+1.011,.092,.082,.133,seal)
            metal.stem(w.p(6.252,u,z+1.011),w.p(6.322,u,z+1.011),.025,.025,rim,10)
        metal.stem(w.p(6.322,j-.342,z+1.011),w.p(6.322,j+.342,z+1.011),.022,.022,al,14)
        w.box(metal,6.263,j-.224*side,head-.113,.061,.343,.079,cap)
        w.box(trim,6.269,j-.224*side,head-.157,.063,.258,.015,seal)
        w.box(metal,6.197,j,z+.012,.431,.991,.027,al)
        for k in range(4):
            w.box(trim,6.279+k*.034,j,z+.026,.011,.984,.005,rim)

    # Silver finish, push-button pedestal and blue access decals.
    for u in (-4.,3.):
        w.box(sign,6.18,u,z+1.395,.016,.184,.184,navy)
        for du,h,r,R in ((0,1.435,.022,.022),(-.012,1.374,.041,.041)):
            sign.stem(w.p(6.19,u+du,z+h),w.p(6.198,u+du,z+h),r,R,white,14)
        sign.stem(w.p(6.198,u-.012,z+1.374),w.p(6.202,u-.012,z+1.374),.032,.032,navy,14)
        for p,q in [((0,1.419),(0,1.38)),((0,1.38),(.037,1.38)),((.037,1.38),(.061,1.344))]:
            sign.stem(w.p(6.205,u+p[0],z+p[1]),w.p(6.205,u+q[0],z+q[1]),.006,.006,white,7)
    d,u = 7.29,-4.736
    h = floor(d,u)
    w.box(stop,d,u,h+.477,.139,.174,1.154,al)
    w.box(metal,d,u,h+.033,.224,.239,.073,rim)
    w.box(sign,d+.077,u,h+.914,.024,.133,.193,navy)
    sign.stem(w.p(d+.092,u,h+.914),w.p(d+.107,u,h+.914),.051,.051,cap,18)
    w.box(sign,6.182,4.,z+1.429,.021,.362,.493,white)
    w.box(sign,6.197,4.,z+1.234,.013,.361,.099,frit[5])
    # Complete the surviving MainMallWalk name, without reprinting it.
    letters(sign,col,w,'THE',8.427,-3.083,z0-.47,.572,white)

    # Seam grid and deep trim rings, set behind the existing raised fascia letters.
    w.box(under,7.279,0,roof-.019,2.192,11.231,.044,seal)
    for i in range(12):
        u = (i-5.5)*.931
        for j in range(3):
            d = 6.583+j*.693
            w.box(under,d,u,roof-.051,.682,.92,.032,cap if (i+j)%4 else al)
        if i%2:
            for top,bot,r,R,m in [(.063,.081,.139,.143,seal),(.081,.094,.131,.118,al),
                                  (.094,.101,.106,.091,black),(.101,.105,.077,.076,light)]:
                under.stem(w.p(7.276,u,roof-bot),w.p(7.276,u,roof-top),R,r,m,20)
    for u in (-5.598,5.598):
        w.box(under,7.255,u,roof-.021,2.206,.042,.147,rim)
    w.box(under,8.382,0,roof-.027,.071,11.283,.099,cap)
    w.box(under,8.341,0,roof-.084,.018,11.257,.027,rim)

    # Stone dressed back to a raking face with pitched edges. Courses follow
    # the same 28 segments on either side as the original bowed plinth.
    rng = Random(10154)
    granite = 'KLIBR | Washed'
    if bpy.data.materials.get(granite):
        gm.materials[granite] = bpy.data.materials[granite]
        gm.meters[granite] = 1.31
    else:
        granite = gravel

    def rough_block(s,a,b,r,course_base,course_height):
        lo = course_base+r*course_height+.013
        hi = lo+course_height-.026
        def setback(e):
            return .286+.132*(course_base+course_height*4-e)
        # Each stone has an irregular octagonal rim and five broad facets
        # per half. Positive depth is the outer face of the bowed wing.
        pts = [(a+.065,lo),((a+b)/2,lo),(b-.057,lo),(b,lo+.057),
               (b,hi-.048),(b-.059,hi),((a+b)/2,hi),(a+.078,hi),
               (a,hi-.041),(a,lo+.061)]
        outer = [s.p(setback(h)+rng.uniform(-.026,.023),u,h) for u,h in pts]
        inner = [s.p(.194,u,h) for u,h in pts]
        crest = [s.p(setback((lo+hi)/2)+rng.uniform(.03,.074),a+(b-a)*t,
                     (lo+hi)/2+rng.uniform(-.059,.059)) for t in (.267,.718)]
        fs = [(i+10,10+(i+1)%10,(i+1)%10,i) for i in range(10)]
        fs += [(i,(i+1)%10,21 if 1 <= i <= 5 else 20) for i in range(10)]
        fs += [(20,1,21),(20,21,6)]
        stone.add(outer+inner+crest,fs,rng.choice((granite,granite,granite,gravel,pave)))
    def apron(u):
        return w.p(3.25+.023*max(0,17-abs(u))**2,u,0).xy

    course_base = z+.492
    course_height = (z0-1.671-course_base)/4
    for side,end in ((-1,35.54),(1,30.48)):
        points = [side*(5.27+(end-5.27)*j/28) for j in range(29)]
        for j in range(28):
            a,b = sorted(points[j:j+2])
            s = span(apron(a),apron(b))
            L = s.span
            # Extend to local ground along each wing. A simple backer
            # provides contact instead of the small facets of the blocks.
            bottom = floor(3.25+.023*max(0,17-abs((a+b)/2))**2+.5,(a+b)/2)-.296
            bottom = min(course_base-.23,bottom)
            s.box(stop,.291,L/2,(bottom+course_base)/2,.539,L-.012,course_base-bottom,cast)
            s.box(stone,.563,L/2,course_base-.05,.054,L-.019,.097,pale[1])
            s.box(stop,.223,L/2,(course_base+z0-1.671)/2,.161,L-.009,course_height*4,grey)
            for r in range(4):
                # Break at the shallow bow kinks to avoid crossing joints.
                if r%2:
                    split = L*(.419 if j%2 else .577)
                    rough_block(s,.012,split-.013,r,course_base,course_height)
                    rough_block(s,split+.013,L-.012,r,course_base,course_height)
                else:
                    rough_block(s,.012,L-.012,r,course_base,course_height)
            s.box(trim,.269,L/2,z0-1.627,.339,L-.013,.082,pale[1])
            s.box(trim,.437,L/2,z0-1.585,.044,L-.011,.017,seal)
            # High narrow lights. Preserve KPane, use its returns as the
            # central sightline for each new mullion pressure plate.
            s.box(metal,.324,.012,z0-.973,.051,.057,1.009,al)
            s.box(trim,.295,.012,z0-.986,.041,.086,.996,seal)
            s.box(metal,.423,L/2,z0-1.455,.041,L-.017,.044,rim)
            s.box(trim,.656,L/2,z0-.487,.067,L-.018,.056,seal)
            s.box(metal,.71,L/2,z0-.416,.047,L-.014,.049,cap)
        if side==1:
            t = span(apron(5.96),apron(7.72))
            t.box(sign,.456,t.span/2,z0-1.819,.084,1.377,.232,black)
            letters(sign,col,t,'1958 Main Mall',.508,t.span/2,z0-1.819,1.158,white)

    for f,name in ((metal,'Stiles and push bars'),(glass,'Lobby and transoms'),
                   (trim,'Seals and drips'),(stone,'Rock faced granite courses'),
                   (under,'Soffit and recessed lighting'),(sign,'Address and access controls'),
                   (stop,'Vestibule stop and plinth')):
        o = gm.asset(col,'Koerner entry | '+name,f,origin=np.mean(f.v,axis=0))
        o.parent = frame
        o['uid_source'] = 'VBL10154'
        if f is stop:
            o['collider'] = 'mesh'
    for name,d,u,h,D,U,H,lens in [(VIEWS[0],14.286,-3.129,1.628,6.305,-.348,z+1.747,26.8),
                                  (VIEWS[1],9.226,4.816,1.539,6.637,-.649,z+2.224,24.2)]:
        camera(col,name,w.p(d,u,floor(d,u)+h),w.p(D,U,H),lens).parent = frame
    return dict(uids=['VBL10154'],cameras=list(VIEWS),testing='pending',meshes=7,colliders=1,
                leaves=6,outer_door_xy=list(w.p(6.161,-.5,0).xy),courses=4,threshold=z)
