"""Iona Building, 6000 Iona Drive. Pending user testing."""
from math import atan2, cos, hypot, pi, sin, tau
from random import Random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import Garden_Materials as gm
from Campus_Access import Grade, camera, group
from Maquette import Form

MODULE = "IonaHall"
VIEWS = ("IonaFront","IonaSouth")
UID = "VBL10292"
TAG = "IONA | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Gritty joints":[.557,.552,.531],"Silver":[.899,.901,.911],
    "Pale quartz":[1.14,1.102,1.069],"Split granite":[.967,.993,1.039],
    "Basalt":[.698,.718,.742],"Mica":[.83,.839,.884],"Lintels":[1.247,1.241,1.201],
    "Limestone":[1.336,1.286,1.176],"Runoff":[.479,.474,.466],
    "Roof gravel":[.327,.324,.299]}.items()}
SCANS[TAG+"Landings"] = (GRIT,[.976,.939,.904])


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"274 | Chancellor Place · Iona Building",MODULE)
    col["source_uid"]=UID
    col["sources"]="UBC IONA and entrances 516/546, HRDEM, UBC Archives and Vancouver School of Economics"
    col["status"]="Pending user testing"
    rng = Random(10292)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "iona_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        tex,rgb = SCANS[label]
        tile = 2.661 if tex==CAST else 2.351
        mat=bpy.data.materials["Garden | Coping" if tex==CAST else "Garden | Grit"].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    mortar,silver,pale,granite,dark,mica,stone,ivory,stain,cap,paver = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    black,steel,zinc,opal,ash = map(use,("Street | Black gasket","Garden | Pewter",
                                       "Garden | Aluminium","Barber | Opal","Garden | Cedar"))
    green = []
    for name,rgb in (("Moss",(.057,.123,.023)),("Box",(.037,.082,.02)),("Tip",(.111,.187,.03))):
        key = "iona_"+name
        gm.basic(key,rgb,.571,.005,TAG+name)
        green.append(key)
    block,rock,trim,lintels,lights,casements,doors,roof,site,garden = [Form() for _ in range(10)]
    count = dict(stones=0,windows=0,arch_blocks=0,pinnacles=0)

    def mass(a,b,c,d,top,key=mortar,low=83.353):
        block.box(((a+b)*.5,(c+d)*.5,(low+top)*.5),(b-a,d-c,top-low),key)
        roof.box(((a+b)*.5,(c+d)*.5,top+.097),(b-a,d-c,.196),cap)
        for y in (c,d):
            roof.box(((a+b)*.5,y,top+.103),(b-a+.146,.159,.293),stone)
        for x in (a,b):
            roof.box((x,(c+d)*.5,top+.096),(.154,d-c+.107,.268),stone)

    def plane(x,y,angle):
        rot = Matrix.Rotation(angle,3,"Z")
        def p(t,d,z):
            return Vector((x,y,z))+rot @ Vector((t,-d,0))
        def b(form,t,d,z,w,e,h,key):
            form.box(p(t,d,z),(w,e,h),key,rot)
        return p,b

    def field(pb,w,lo,hi):
        # Staggered quoin lengths with occasional double course blocks.
        # Geometry carries a sloped outer arris on the upper edge.
        p,b = pb
        z = lo
        while z<hi-.016:
            h = min(hi-z,rng.choice((.194,.22,.253,.261,.314)))
            t = -w*.5
            while t<w*.5-.065:
                length = min(w*.5-t,rng.uniform(.315,.817))
                d = rng.uniform(.016,.049)
                a,c = t+.006,t+length-.005
                bottom,top = z+.006,z+h-.005
                pts = [p(a,d,bottom),p(c,d,bottom),p(c,d,top-.016),p(a,d,top-.016),
                       p(a,.004,top),p(c,.004,top)]
                key=rng.choice((granite,silver,mica,silver,mica,pale,granite,dark))
                rock.add(pts,[(0,1,2,3),(3,2,5,4)],key)
                t+=length
                count["stones"]+=1
            z+=h

    def opening(pb,t,lo,w,h,n=2,arch=0.,pointed=False):
        p,b=pb
        hi=lo+h
        head=hi-arch
        b(lights,t,.061,(head+lo)/2,w+.113,.063,head-lo+.047,black)
        for i in range(n):
            u=t+w*((i+.5)/n-.5)
            b(lights,u,.101,(head+lo)/2,w/n-.041,.039,head-lo-.044,rng.choice(glass))
            for k in range(1,3):
                b(casements,u+(k/3-.5)*w/n,.136,(head+lo)/2,.021,.029,head-lo,opal)
        for i in range(n+1):
            u=t+w*(i/n-.5)
            b(casements,u,.146,(head+lo)/2,.063,.093,head-lo+.048,ivory)
        for z in np.linspace(lo,head,max(3,round((head-lo)/.359)+1)):
            b(casements,t,.148,z,w+.038,.041,.032,ivory)
        for side in (-1,1):
            b(lintels,t+side*(w*.5+.092),.097,(head+lo)/2,.141,.218,head-lo+.151,stone)
        b(lintels,t,.127,lo-.098,w+.444,.343,.142,ivory)
        b(trim,t,.178,lo-.194,w+.418,.237,.052,stain)
        if arch>0.:
            def xy(u,d,r):
                height = max(0.,1.-abs(u))**.644 if pointed else max(0.,1.-u*u)**.5
                return p(t+(w*.5+r)*u,d,head+(arch+r)*height)
            for i in range(18):
                u,v = -1+i/9.,-1+(i+1)/9.
                a,c=xy(u,.116,0.),xy(v,.116,0.)
                lights.add((p(t,.116,head-.01),c,a),[(0,1,2)],glass[2])
                pts = [xy(k,d,r) for d in (.063,.213) for k,r in
                       ((u+.001,0.),(v-.001,0.),(v-.001,.198),(u+.001,.198))]
                lintels.add(pts,[(4,5,6,7),(0,1,5,4),(7,6,2,3),(3,0,4,7)],ivory if i%3 else stone)
                count["arch_blocks"]+=1
            for i in range(1,n):
                q=xy(2*i/n-1,.145,0.)
                casements.stem(p(t+w*(i/n-.5),.145,head),q,.046,.046,ivory,8)
        else:
            b(lintels,t,.089,hi+.103,w+.367,.214,.147,stone)
        count["windows"]+=1

    # The west and east base lines, central buttresses, accessible lobby
    # and stair returns are dimensioned independently from the 55 corners.
    for a,b,c,d,z in ((360.198,392.791,235.119,248.351,101.554),
                      (418.194,450.925,235.641,249.028,101.682),
                      (392.791,418.194,235.412,251.551,102.642),
                      (392.812,399.937,251.558,252.942,102.937),
                      (410.964,418.196,251.558,252.897,102.937),
                      (399.412,411.421,233.022,235.416,96.718),
                      (416.55,423.445,227.216,235.386,96.141),
                      (423.445,427.727,227.204,231.64,96.182),
                      (371.761,377.315,226.729,232.839,102.121),
                      (371.761,374.951,232.839,235.176,102.121)):
        mass(a,b,c,d,z)
    # Pitched copper-coloured wing roofs trace the two distinct ridge
    # returns. Narrow strips continue the seam rhythm along both slopes.
    for a,b,c,d,top,z in ((360.11,392.95,235.038,248.526,104.221,101.558),
                           (418.01,451.125,235.434,249.118,104.851,101.724)):
        mid=(c+d)/2
        for y in (c,d):
            corners=((a,y,z),(b,y,z),(b,mid,top),(a,mid,top))
            roof.add(corners,[(0,1,2,3) if y==c else (3,2,1,0)],cap)
            for x in np.arange(a+.068,b,.537):
                roof.stem((x,y,z+.022),(x,mid,top+.022),.016,.016,steel,5)
        for x in (a,b):
            roof.add(((x,c,z),(x,d,z),(x,mid,top)),[(0,1,2) if x==b else (2,1,0)],granite)
        for y,ang in ((c,0.),(d,pi)):
            f = plane((a+b)/2,y,ang)
            if a<370 and y==c:
                f[1](rock,-10.459,.012,96.145,11.608,.061,10.547,ivory)
                field(f,b-a,86.267,90.866)
                field(plane(382.41,y,0.),20.79,90.867,z)
            else:
                field(f,b-a,86.267,z)
            for i in range(10):
                t=(i-4.5)*(b-a)/10
                for k,lo in enumerate((87.637,90.923,94.253,97.581)):
                    if y==c and ((a<400 and 371.06<t+(a+b)/2<377.868) or
                                 (a>400 and t+(a+b)/2<423.674 and k<3)):continue
                    opening(f,t,lo,2.144 if k==0 else 1.852,2.234,3 if k==0 else 2,.463 if k==0 else 0.)
            for h,key in ((87.291,stone),(90.361,granite),(100.635,stone),(101.398,stain)):
                f[1](trim,0.,.072,h,b-a+.168,.232,.146,key)
            for i in range(28):
                f[1](trim,(b-a)*((i+.5)/28-.5),.151,101.281,.185,.197,.305,stone)

    for x,y,ang,w,high in ((360.151,241.745,-pi*.5,13.25,101.62),
                            (450.996,242.442,pi*.5,13.406,101.781),
                            (396.31,252.957,pi,6.988,102.952),
                            (414.596,252.97,pi,7.073,102.96),
                            (374.527,226.718,0.,5.552,102.163),
                            (422.152,227.193,0.,11.112,96.146),
                            (396.156,235.293,0.,6.49,102.558),
                            (414.026,234.033,0.,5.144,102.648)):
        f=plane(x,y,ang)
        if x<361:
            field(f,w,86.248,90.866)
            f[1](rock,0.,.017,(high+90.866)*.5,w,.048,high-90.866,ivory)
        else:
            field(f,w,86.248,high)
        n=max(2,round(w/2.81))
        for j in range(n):
            t=w*((j+.5)/n-.5)
            for lo in (87.64,90.942,94.245,97.552,100.463):
                if lo+1.98>high:continue
                opening(f,t,lo,min(1.463,w/n-.744),1.721,2)
    # Stone centre tower and set-back side masses. The four corners
    # project above the connecting open bays and the flat central deck.
    mass(393.774,416.808,238.287,247.512,113.109,granite,102.588)
    mass(399.634,411.167,237.666,248.971,117.289,silver,102.305)
    cx=405.401
    cy=243.318
    for ang,x,y in ((0.,cx,237.652),(pi,cx,248.982),
                    (-pi/2,399.624,cy),(pi/2,411.177,cy)):
        f = plane(x,y,ang)
        field(f,11.469,102.646,117.38)
        if ang in (0.,pi):
            opening(f,0.,102.068,3.691,6.326,3,1.457,True)
            opening(f,0.,111.359,3.766,4.125,3)
        else:
            opening(f,0.,113.774,2.669,2.282,2)
        for k in range(9):
            t=(k-4)*.902
            f[1](trim,t,.268,117.077,.588,.338,.705,stone if k%2 else mica)
            if k%2==0:f[1](trim,t,.161,117.999,.382,.568,1.697,granite)
        for v in (-1,1):
            f[1](trim,v*3.102,.246,109.833,.567,.691,14.735,stone)
        f[1](trim,0.,.169,116.637,8.522,.597,.216,ivory)
        f[1](trim,0.,.006,117.619,8.64,.136,.224,steel)
    for x in (400.398,410.397):
        for y in (238.176,248.48):
            mass(x-.967,x+.967,y-.957,y+.957,119.71,silver,101.703)
            for a,u,v in ((0.,x,y-.961),(pi,x,y+.961),(-pi/2,x-.971,y),(pi/2,x+.971,y)):
                field(plane(u,v,a),1.926,102.528,119.678)
            count["pinnacles"]+=1
    for y,ang in ((247.543,pi),(238.267,0.)):
        for x in (396.609,414.094):
            f=plane(x,y,ang)
            field(f,5.479,102.613,113.085)
            for t in (-1.174,1.174):
                for h in (103.821,107.304,110.591):
                    opening(f,t,h,1.212,1.707,2)
    # Deep arched portal, mullioned lancet and side transoms. The two
    # approaches land at different elevations in the survey.
    for x,y,ang in ((405.444,251.57,pi),(405.064,233.013,0.)):
        p,b=plane(x,y,ang)
        north=y>240
        z=g(x,y)+.012
        field((p,b),10.783 if north else 11.989,z-.341,102.512 if north else 96.69)
        if north:
            opening((p,b),0.,94.168,4.267,5.781,4,1.117,True)
            b(trim,0.,.169,93.772,10.758,.352,.241,stone)
        else:
            for t in (-3.571,0.,3.571):opening((p,b),t,91.379,2.11,2.418,3,.351)
        opening((p,b),0.,z+.024,3.062,3.693,4,.934,True)
        for side in (-1,1):
            b(doors,side*.701,.238,z+1.321,1.361,.157,2.636,ash)
            b(doors,side*.703,.355,z+1.682,1.05,.087,1.451,glass[3])
            for u in (-.178,.178):b(doors,side*.703+u,.419,z+1.694,.028,.042,1.479,opal)
            for v in (1.219,1.715,2.158):b(doors,side*.703,.426,z+v,1.07,.041,.029,opal)
            b(doors,side*.244,.485,z+1.139,.041,.126,.447,zinc)
            b(doors,side*1.912,.208,z+1.98,.24,.344,.369,black)
            b(doors,side*1.912,.316,z+1.98,.183,.235,.276,opal)
            opening((p,b),side*3.491,z+.779,1.647,1.912,2,.376)
        b(doors,0.,.283,z+.034,3.276,.664,.061,stone)

    # The southwest trellis follows the curved interface of walk 713
    # and planting bed 3119. Parallel hoops are connected by short ties.
    z0=g(359.239,228.637)+2.493
    def hoop(t,r,z=z0):
        return (361.901+r*cos(t),231.284+r*sin(t),z)
    for k in range(21):
        a=pi+k*pi/40
        site.stem(hoop(a,2.563),hoop(a,4.235),.026,.026,black,7)
        for r in (2.663,4.116):
            if k%5==0:
                x,y,z=hoop(a,r)
                site.stem((x,y,g(x,y)-.106),(x,y,z),.048,.048,black,9)
            if k:
                site.stem(hoop(a-pi/40,r),hoop(a,r),.048,.048,black,9)
    # Keep the principal landings on the existing walking surface.
    for x,y,n,m in ((402.793,251.809,9,11),(401.829,226.951,11,10)):
        for i in range(n):
            for j in range(m):
                a=x+i*.599
                c=y+j*.573
                pts=[(u,v,g(u,v)+.013) for u,v in
                     ((a,c),(a+.592,c),(a+.592,c+.566),(a,c+.566))]
                site.add(pts,[(0,1,2),(0,2,3)],paver if rng.random()>.137 else silver)
    for x in (402.936,408.019):
        for j in range(4):
            y=252.1+j*1.394
            z=g(x,y)
            site.stem((x,y,z-.064),(x,y,z+.926),.029,.029,steel,8)
            if j:
                v=y-1.394
                site.stem((x,v,g(x,v)+.926),(x,y,z+.926),.032,.032,steel,8)
    for x,y,w,d in ((398.021,256.144,7.845,4.507),(413.356,256.322,7.815,4.984),
                    (397.961,225.618,4.859,4.367),(410.845,226.303,1.618,5.085)):
        z=g(x,y)
        for i in range(196):
            u=x+rng.uniform(-.49,.49)*w
            v=y+rng.uniform(-.48,.48)*d
            h=g(u,v)
            s=rng.uniform(.134,.426)
            garden.crown((u,v,h+s*.413),(s,s*.877,s*.883),rng.choice(green),rng,1)
    for label,form,bevel in (("Tower and wings",block,.007),("Facing stone",rock,0.),
            ("Projecting courses",trim,.005),("Voussoirs",lintels,0.),("Lancet panes",lights,0.),
            ("Glazing bars",casements,0.),("Lobby",doors,.004),("Ridges",roof,0.),
            ("Landings",site,0.),("Chancellor planting",garden,0.)):
        obj=gm.asset(col,TAG+label,form,bevel,np.mean(form.v,axis=0))
        obj.parent=frame
        if bevel:obj.modifiers[0].segments=2
        if form is block:obj["collider"]="mesh"
    for key,x,y,aim,lens in ((VIEWS[0],405.683,282.192,(405.444,249.691,99.239),19.218),
                              (VIEWS[1],392.161,218.726,(405.084,236.364,95.61),21.414)):
        camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent=frame
    return dict(uid=UID,cameras=list(VIEWS),meshes=sum(o.type=="MESH" for o in col.objects),
                trimeshes=1,**count)
