"""West reading room returns, IKB. Additive, pending user testing.
See NorthArts_BarberStone.md for the four panorama registration controls.
"""
from math import hypot
from random import Random

import bpy
from mathutils import Vector
from Campus_Access import camera, group
from Maquette import Form
import Garden_Materials as gm

MODULE = "BarberStone"
VIEWS = ("BarberStoneWest", "BarberTracery")
UIDS = ("VBL10080",)
Y, Z = -17.08, 87.56
TAG = "IBLC west | "
# The existing shader evaluates mineral staining relative to the library datum.
# Use the same CC0 stone maps with a short range of reflected values.
DRESS = (("Quartz grey",1.55),("Silver",1.77),("Warm grey",1.63),
         ("Iron rich",.741),("Weathered",1.281),("Cut edge",1.954))
SCANS = {TAG+name:("Architecture/concrete_wall_004_base.jpg",
        [gain*1.012,gain,gain*.965]) for name,gain in DRESS}


def height(z):
    return min(z,4.9)+max(0.,z-4.9)*(19.722/22.653)


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    col = group(scene,"601 | IKB · West stonework",MODULE)
    col["source_uids"] = "VBL10080"
    col["sources"] = "UBC Studios, July 2019 N1, S2, S3 adjacent. A, August 2021. NorthArts_BarberStone.md."
    col["status"] = "Pending user testing"
    rng = Random(1925068)
    stone = []
    for i,(name,gain) in enumerate(DRESS):
        key = "barber_stone_"+str(i)
        mat = bpy.data.materials["IBLC | Stone"].copy()
        mat.name = TAG+name
        for node in mat.node_tree.nodes:
            if node.type == "HUE_SAT":
                node.inputs["Value"].default_value = gain
                node.inputs["Saturation"].default_value = .31 if i==2 else .14
            if node.type == "GROUP" and node.inputs.get("Exposure") is not None:
                node.inputs["Exposure"].default_value = 1.39 if i==4 else 1.04
        gm.materials[key] = mat
        gm.meters[key] = 1.82
        stone.append(key)

    def use(name):
        key = "barber_stone_"+name
        gm.materials[key] = bpy.data.materials["IBLC | "+name]
        gm.meters[key] = 1.
        return key

    lead, zinc, pewter, glass, shade = map(use,("Lead","Zinc","Pewter","Glass0","Glass3"))
    mortar = "west_ikb_mortar"
    gm.basic(mortar,(.121,.119,.111),.951,.0,TAG+"Pointing")
    blocks, dress, iron, panes, carving = [Form() for _ in range(5)]
    nstones = 0

    def west(x,y):
        # u cross z points towards the viewer.
        return lambda u,d,z:(x-d,y-u,z)

    def side(x,s):
        return lambda u,d,z:(x+s*u,s*(7.56-d),z)

    def bar(f,p,a,b,d0,d1,z0,z1,k):
        lo = Vector(p(a,d0,z0))
        hi = Vector(p(b,d1,z1))
        f.box((lo+hi)*.5,tuple(abs(c) for c in hi-lo),k)

    def cut(p,a,b,z,t,k,depth=.032,rough=.005):
        """A shallow facing stone with a dressed margin and a chipped arris."""
        nonlocal nstones
        nstones += 1
        width, tall = b-a,t-z
        bevel = min(.013,width*.104,tall*.142)
        face = depth+rng.uniform(-rough,rough)
        outline = [(0,0),(.58,0),(1,0),(1,.46),(1,1),(.43,1),(0,1),(0,.5)]
        pts = []
        for level in range(3):
            for i,(u,v) in enumerate(outline):
                r = (0.,.0015,bevel*rng.uniform(.71,1.52))[level]
                if level==2 and i%2 and rng.random()<.19:
                    r *= 1.93
                d = (-.008,face-bevel*.63,face+rng.uniform(-.0013,.0013))[level]
                pts.append(p(a+r+u*(width-2*r),d,z+r+v*(tall-2*r)))
        faces = [tuple(reversed(range(8)))]
        for j in (0,8):
            for i in range(8):
                h = (i+1)%8
                faces.append((j+i,j+h,j+h+8,j+i+8))
        pts.append(p((a+b)*.5,face+.001,(z+t)*.5))
        faces += [(16+i,16+(i+1)%8,24) for i in range(8)]
        blocks.add(pts,faces,k)

    def courses(p,width,base,top,count,average,accents=()):
        bar(blocks,p,-width*.5,width*.5,-.05,.001,base,top,mortar)
        # Course heights line through the corners. Dark granite headers stay
        # scattered, including measured short inclusions in the two aprons.
        step = (top-base)/count
        for j in range(count):
            lo = base+j*step
            u = -width*.5
            while u < width*.5-.005:
                w = rng.uniform(.57,1.33)*average
                end = width*.5 if u+w > width*.5-average*.39 else u+w
                tone = rng.choice([0,0,1,2,2,4 if j==count-1 else 1])
                if any(r==j and u <= c*width < end for r,c in accents):
                    tone = 3
                elif not accents and rng.random()<.065:
                    tone = 3
                cut(p,u+.005,end-.005,lo+.006,lo+step-.005,stone[tone])
                u = end

    def bay_return(s):
        # Inward-facing paired lights on the two previously blank returns.
        # The outer glass is proud of the original host wall by 13 mm.
        p = side(37.775,s)
        courses(p,1.841,3.94,height(5.94),11,.482,((2,-.19),(9,.32)))
        for base,h,rows in ((1.34,2.18,1),(6.22,3.92,2)):
            z0,z1 = height(base),height(base+h)
            bar(dress,p,-.914,.914,.021,.168,z0-.184,z0-.049,stone[5])
            bar(dress,p,-.934,.934,.093,.206,z0-.133,z0-.092,stone[4])
            bar(dress,p,-.909,.909,.004,.154,z1-.024,z1+.186,stone[0])
            for a in (-.805,.805):
                for j in range(rows*4):
                    rise = (z1-z0)/(rows*4)
                    cut(p,a-.086,a+.086,z0+j*rise+.003,z0+(j+1)*rise-.003,stone[5],.166,.002)
            for i in range(rows):
                lo,hi = height(base+h*i/rows),height(base+h*(i+1)/rows)
                bar(dress,p,-.735,.735,.014,.158,lo-.048,lo+.055,stone[5])
                for c in (-.37,.37):
                    bar(panes,p,c-.352,c+.352,-.002,.013,lo+.014,hi-.009,
                        glass if (c>0)==(s>0) else shade)
                    for u in (c-.317,c+.317):
                        bar(iron,p,u-.019,u+.019,.008,.071,lo+.029,hi-.027,lead)
                    for v in (lo+.072,hi-.063):
                        bar(iron,p,c-.326,c+.326,.013,.064,v-.017,v+.017,lead)
                    for j in (1,2):
                        u = c+(j-1.5)*.203
                        bar(iron,p,u-.007,u+.007,.009,.036,lo+.066,hi-.063,lead)
                    for j in range(1,6):
                        v = lo+(hi-lo)*j/6
                        bar(iron,p,c-.308,c+.308,.014,.039,v-.007,v+.007,lead)
            bar(dress,p,-.061,.061,.008,.183,z0-.05,z1+.014,stone[5])
            bar(dress,p,-.042,.042,.175,.199,z0-.052,z1+.035,stone[0])

    def six_lights(s):
        # Do not replace Real_Barber's panes, leadwork, or the black channels
        # and pins from Barber_Enrichment. Complete the thinner intermediate
        # cames and emphasise the operable outer pair on each register.
        cy = s*10.15
        p = west(36.61,cy)
        for base,w,h,rows in ((1.34,4.20,2.18,1),(6.22,4.25,3.92,2)):
            pitch = w/6
            low,high = height(base),height(base+h)
            bar(dress,p,-w*.5-.177,w*.5+.177,.098,.139,high+.052,high+.322,stone[1])
            for j in range(6):
                c = (j-2.5)*pitch
                left,right = c-pitch/2,c+pitch/2
                cut(p,left+.004,right-.004,low-.188,low-.085,stone[0],.231,.002)
                bar(dress,p,left+.005,right-.005,.186,.244,low-.102,low-.078,stone[5])
                bar(iron,p,left+.012,right-.012,.208,.227,low-.197,low-.184,lead)
                for r in range(rows):
                    bot,top = height(base+r*h/rows),height(base+(r+1)*h/rows)
                    if j in (1,4):
                        for u in (left+.077,right-.077):
                            bar(iron,p,u-.021,u+.021,-.071,-.011,bot+.057,top-.049,lead)
                            for t in (.21,.8):
                                z = bot+(top-bot)*t
                                bar(iron,p,u-.013,u+.013,-.035,-.002,z-.056,z+.056,pewter)
                        for z in (bot+.081,top-.078):
                            bar(iron,p,left+.078,right-.078,-.089,-.013,z-.023,z+.023,lead)
                    for t in (1,3,5):
                        mid = height(base+(r+t/6)*h/rows)
                        bar(iron,p,left+.068,right-.068,-.154,-.116,mid-.007,mid+.007,lead)
                if j:
                    # Fine raised arrises terminate at the stone transom.
                    for u in (left-.043,left+.043):
                        bar(dress,p,u-.009,u+.009,.068,.099,low+.071,high-.059,stone[5])
                        bar(dress,p,u-.013,u+.013,.078,.106,low+.036,low+.105,stone[1])

        accents = ((0,-.197),(1,.092),(3,-.36),(5,.134),(6,.332),(9,.235),
                   (10,-.06)) if s>0 else ((0,.06),(1,-.434),(3,-.22),(5,.301),(9,-.305),(10,.056))
        courses(west(36.761,cy),4.195,3.861,height(5.762),11,.443,accents)
        courses(west(36.673,cy),5.356,height(10.741),height(11.649),4,.683)
        # Shallow horizontal stone joints on the pale outer jambs. The
        # projection has its own stone sill and a separate dark metal drip.
        for sign in (-1,1):
            q = west(36.469,cy+2.352*sign)
            for a,b,n in ((.331,3.761,6),(3.766,5.78,4),(5.981,10.304,8)):
                for i in range(n):
                    low = height(a+(b-a)*i/n)
                    high = height(a+(b-a)*(i+1)/n)
                    tone = stone[4] if i==n-1 else stone[rng.choice((1,1,2,5))]
                    cut(q,-.211,.211,low+.005,high-.005,tone,.026,.002)
            for low,high in ((1.34,3.52),(6.22,10.14)):
                bar(dress,q,-.187,-.16,.017,.039,height(low),height(high),stone[5])
        for j in range(4):
            u = (j-2)*1.329
            cut(west(36.677,cy),u+.005,u+1.324,.343,1.092,stone[rng.choice((0,1,2))],.084,.002)
        q = west(36.16,cy)
        for j in range(6):
            u = (j-3)*.948
            bar(iron,q,u+.003,u+.944,.001,.014,height(10.611),height(10.681),lead)
            bar(iron,q,u+.004,u+.943,.012,.024,height(10.605),height(10.623),pewter)

    def pier(s,r):
        # Jointed buttresses below existing chequerwork. A projecting open
        # rainwater chute at the shoulder turns away from the centre bay.
        p = west(38.237,s*r)
        for lo,hi,n in ((.394,5.658,24),(5.877,10.891,22)):
            courses(p,.987,height(lo),height(hi),n,.493)
        for j in range(8):
            v = height(5.907+.61*j)
            cut(p,.175,.488,v,v+.464,stone[1],.061,.0016)
        direction = 1 if r>10 else -1
        z = height(10.365)
        def spout(t,w,h):
            return (38.217-.662*t,s*(r+direction*(.279+.536*t)+w),z+t*.264+h)
        for edge in (-1,1):
            iron.stem(spout(0,.091*edge,.071),spout(1,.091*edge,.071),.018,.014,pewter,7)
            # Dark open channel, folded at both edges.
            for pt,other in (((.092*edge,.069),(.092*edge,-.052)),
                             ((.092*edge,-.052),(0.,-.052))):
                shape = [spout(t,*c) for c,t in ((pt,0),(other,0),(other,1),(pt,1))]
                iron.add(shape,[(0,1,2,3),(3,2,1,0)],lead)
        bar(dress,p,-.314,.314,.021,.131,z-.185,z-.048,stone[4])

    def tracery(s):
        # Narrow raised bead inside each open diamond on the parapet,
        # clear of the portal and shield. The existing diagonal band is
        # at x 38.51. Three sockets support the lower pointed returns.
        for j in range(3):
            c = s*(2.78+.54*j)
            def pt(u,h,x=38.462):
                return (x,c+u*s,height(h))
            for sign in (-1,1):
                path = [pt(sign*u,z) for u,z in ((.193,5.585),(.193,5.902),
                       (.186,5.978),(.155,6.027),(.111,6.049),(.095,6.106),
                       (.052,6.149),(0,6.192))]
                for a,b in zip(path,path[1:]):
                    carving.stem(a,b,.027,.027,stone[5],8)
                carving.stem(pt(sign*.187,6.717,38.434),pt(0.,6.918,38.434),
                             .018,.018,stone[1],8)
                for offset in (-.028,.028):
                    carving.stem(pt(sign*.245+offset,6.849,38.497),
                                 pt(-sign*.245+offset,6.111,38.497),.013,.013,stone[0],7)
                carving.stem(pt(sign*.194,5.537),pt(sign*.194,5.606),
                             .049,.036,stone[1],8)

    for s in (-1,1):
        six_lights(s)
        bay_return(s)
        pier(s,6.49)
        pier(s,15.22)
        tracery(s)
        # Small field between the porch and its inner projecting buttress.
        courses(west(38.555,s*5.207),1.496,.657,height(5.228),21,.487)

    for label,f,bevel in (("Ashlar returns",blocks,0.),("Carved arrises",dress,.002),
                          ("Leaded casements",iron,0.),("Inward lights",panes,0.),
                          ("Pierced parapet",carving,0.)):
        ob = gm.asset(col,TAG+label,f,bevel)
        ob.parent = frame
        ob.location = (0.,Y,Z)
        if bevel:
            ob.modifiers[0].segments=2

    # N1 has a public path beneath it. S2's raw pin is on the stairs, so
    # use the approved path-side composition from IKB_Stations at S2.
    for label,eye,target,lens,station in (
        (VIEWS[0],(26.818455,-7.352515,88.04),(36.61,-6.93,91.90),29.39,"N1"),
        (VIEWS[1],(24.41,-21.45,88.02),(38.462,-20.49,93.76),34.01,"S2")):
        cam = camera(col,label,eye,target,lens)
        cam.parent = frame
        cam["station"] = station
    return dict(uids=list(UIDS),meshes=5,cameras=list(VIEWS),stones=nstones,
                return_lights=12,trefoil_pairs=6,trimeshes=0)
