"""Two extant structures outside the active administrative building register.

Footprints from UBC Timeslider objects 721 and 718 and roof sections
from the public NRCan DSM. Ordinary exterior context, no interiors.
"""
from mathutils import Vector
from Maquette import Form
from Mall_Science import SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face
from ScienceStudies_BeatyGarden import Planting,IRIS,UP

UID='VBL10021'
MODULE='OutbuildingsMall'
VIEWS=('ResearchShed','LowerAnnex')
# Clockwise in Garden metres. 721 has a short additional west projection.
SHED=((-29.589,-1392.784),(-38.683,-1392.798),(-38.684,-1391.987),
      (-40.469,-1391.989),(-40.475,-1387.988),(-38.788,-1387.986),
      (-38.882,-1327.033),(-29.689,-1327.019))
ANNEX=((-399.676,-626.010),(-407.433,-626.013),(-407.437,-616.673),(-399.680,-616.670))


def build(scene):
    e=Exterior(scene,'FPIN',UID,'559 | Research · two outbuildings',MODULE)
    e.code='OUSE'
    e.col['timeslider']='VBST10720 721 and VBST10717 718'
    e.col['sources']='UBC Timeslider, NRCan DSM and DTM, public Maps obliques, OSM visual correspondence'
    sheet=e.paint('Charcoal sheet',(.071,.082,.089),.49,.403)
    shade=e.paint('Damp graphite',(.041,.054,.066),.535,.411)
    dust=e.paint('Dry folds',(.104,.113,.122),.577,.321)
    coating=e.paint('Galvanized grey',(.359,.383,.407),.433,.445)
    zinc=e.use('Garden | Pewter')
    bright=e.use('Garden | Aluminium')
    dark=e.use('Street | Graphite')
    concrete=e.use('Science | Patched concrete',1.97)
    raw=e.use('Garden | Cast',2.919)
    wood=e.use('Science | Aged seat',1.57)
    sill=e.use('Garden | Coping',2.288)
    g=e.ground
    r=e.rng
    for name,outline,uid,lo,eave,ridge,frac,modules in (
        ('FPIN west',SHED,'VBST10720',88.42,92.276,94.889,.716,17),
        ('Header House east',ANNEX,'VBST10717',81.61,85.094,86.171,.498,3)):
        long=outline is SHED
        shell,foot,gable=Form(),Form(),Form()
        perimeter=list(reversed(outline))
        e.body(shell,perimeter,lo,eave-.177,raw if long else sill,raw,raw)
        obj=e.asset(name+' · surveyed walls',shell,solid=True)
        obj['historical_uid']=uid
        obj['estimated_ridge_m']=ridge
        south=Face(outline[1],outline[0])
        north=Face(outline[-1],outline[-2])
        wm=shade if long else coating
        flashing=dust if long else bright
        for w,t in ((south,frac),(north,1-frac)):
            L=w.length
            gable.add([w.pt(0,0,eave-.179),w.pt(L,0,eave-.179),w.pt(L,0,eave),
                       w.pt(t*L,0,ridge-.047),w.pt(0,0,eave)],[(0,1,2,3,4)],wm)
            for i in range(25):
                u=(i+.5)*L/25
                h=(ridge-eave)*min(u/(t*L),(L-u)/((1-t)*L))+.047
                w.box(gable,u,.022,eave-.154+h*.5,.029,.076,h,flashing)
            for d in (-1,1):
                x=t*L+d*.634
                w.box(gable,x,.062,eave+.266,.969,.077,.599,dark)
                for i in range(8):w.box(gable,x,.118,eave+.033+.065*i,.921,.082,.031,flashing)
        e.asset(name+' · gables and vents',gable)
        # Model the side returns in the survey order. Thin flashed sheets
        # and a dark channel at grade stop at the exact exterior corners.
        for j,(a,b) in enumerate(zip(perimeter,perimeter[1:]+perimeter[:1])):
            w=Face(a,b)
            L=w.length
            n=max(1,round(L/1.108))
            wall=Form()
            for i in range(n):
                u=L*(i+.5)/n
                h=g(*w.pt(u,.07,0).xy)
                w.box(foot,u,.027,h-.053,L/n-.012,.152,.614,concrete)
                z0=h+.178
                w.box(wall,u,.051,(eave+z0)*.5,L/n-.011,.113,eave-z0,wm)
                for m in range(6):
                    x=u+L/n*(m-2.5)/6
                    w.box(wall,x,.133,(eave+z0)*.5,.039,.052,eave-z0-.018,flashing)
                w.box(wall,u,.133,z0+.043,L/n,.087,.101,zinc)
                w.box(wall,u,.123,eave-.117,L/n,.129,.179,wm)
            e.asset(name+' · folded siding '+str(j),wall)
        e.asset(name+' · stepped footing',foot)
        # A tapered pair of planes follows the slightly non-parallel ends.
        A,B,C,D=[Vector(v) for v in (outline[1],outline[0],outline[-1],outline[-2])]
        def p(u,v,h):
            pt=A.lerp(B,u).lerp(D.lerp(C,u),v)
            return Vector((pt.x,pt.y,h))
        L=(D-A).length
        for start in range(0,modules,6):
            roof,clips=Form(),Form()
            for j in range(start,min(start+6,modules)):
                t0=j/modules+.002/L if j else -.194/L
                t1=(j+1)/modules if j+1<modules else 1+.194/L
                for u,v,h,k in ((-.022,frac,eave,ridge),(frac,1.022,ridge,eave)):
                    q=[p(u,t0,h),p(v,t0,k),p(v,t1,k),p(u,t1,h)]
                    roof.add(q+[a-UP*.092 for a in q],
                             [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],
                             r.choice((sheet,sheet,sheet,shade)) if long else coating)
                    for m in range(8):
                        t=t0+(t1-t0)*m/8
                        clips.stem(p(u,t,h),p(v,t,k),.019,.019,flashing,7)
                clips.stem(p(frac,t0,ridge),p(frac,t1,ridge),.084,.084,flashing,9)
                for u in (-.022,1.022):
                    clips.stem(p(u,t0,eave-.073),p(u,t1,eave-.073),.084,.084,zinc,10)
                    if j%5==0 or j+1==modules:
                        a=p(u,t0+.011,eave-.101)
                        b=Vector((a.x,a.y,g(a.x,a.y)+.112))
                        clips.stem(a,b,.037,.037,zinc,9)
                        for h in (.247,1.37):clips.stem(b+UP*h,b+UP*(h+.047),.057,.057,bright,10)
            e.asset(name+' · weathered roof '+str(start),roof,solid=True)
            e.asset(name+' · ridge and drainage '+str(start),clips)

        fitting=Form()
        # Door positions beneath the eaves are inferred. Keep the roof
        # estimate and the UBC footprints independent of these details.
        w=south if long else north
        u=w.length*.5
        z=g(*w.pt(u,.239,0).xy)
        span=2.985 if long else 2.282
        w.box(fitting,u,.211,z+1.179,span+.211,.161,2.423,dark)
        for side in (-1,1):
            t=u+side*span*.25
            w.box(fitting,t,.292,z+1.157,span*.5-.028,.079,2.274,wood if long else zinc)
            for j in range(9):
                w.box(fitting,t+span*(j-4)/18,.341,z+1.154,.023,.034,2.211,wm)
            for h in (.192,2.11):
                w.box(fitting,t,.367,z+h,span*.5-.019,.061,.084,flashing)
            w.box(fitting,u+.103*side,.394,z+1.051,.051,.091,.208,bright)
        w.box(fitting,u,.359,z+2.421,span+.374,.619,.086,flashing)
        if long:
            fitting.box((-39.574,-1389.972,92.306),(2.092,4.281,.139),sheet)
            for i in range(13):
                fitting.box((-39.574,-1391.971+i*.334,92.386),(2.094,.024,.034),dust)
        else:
            fitting.box((-408.965,-620.617,83.428),(3.048,6.989,3.042),zinc)
            fitting.box((-408.965,-620.617,85.009),(3.306,7.161,.147),coating)
            e.collider('Lean-to',(-408.965,-620.617,83.661),(3.051,6.99,2.868))
        e.asset(name+' · small return and threshold',fitting)
        plants=Planting(e)
        for i in range(128 if long else 45):
            t=r.uniform(.103,.927)
            x,y=A.lerp(D,t)
            x-=r.uniform(.291,.918)
            if not long:x-=3.142
            plants.tuft(x,y,g(x,y),r.uniform(.126,.327),IRIS,9)
        plants.finish(name+' · herbaceous verge',uid)

    # North–south six-metre storage boxes visible in a row along the
    # smaller annex. The middle roof carries a pale replacement panel.
    skins=[e.paint('Storage '+str(i),c,.598,.194) for i,c in enumerate((
        (.281,.108,.036),(.327,.127,.034),(.449,.162,.036),(.598,.206,.042),(.522,.155,.029)))]
    rust=e.paint('Oxide patches',(.137,.058,.026),.773,.096)
    moss=e.paint('Weathered green',(.119,.126,.044),.837,.051)
    yard,wear=Form(),Form()
    for i in range(5):
        x=-398.254+2.521*i
        y=-622.937
        z=g(x,y)-.093
        k=skins[i]
        yard.box((x,y,z+1.319),(2.377,6.041,2.588),k)
        e.collider('Storage '+str(i+1),(x,y,z+1.319),(2.422,6.078,2.617))
        for s in (-1,1):
            for h in (.087,2.553):
                yard.box((x+s*1.169,y,z+h),(.091,6.084,.141),k)
                yard.box((x,y+s*2.977,z+h),(2.409,.136,.13),k)
            for t in (-1,1):
                yard.box((x+s*1.144,y+t*2.976,z+1.287),(.154,.146,2.596),k)
            for j in range(24):
                yard.box((x+s*1.194,y+(j-11.5)*.239,z+1.328),(.073,.124,2.291),k)
            yard.box((x+s*.564,y+3.042,z+1.324),(1.088,.057,2.251),k)
            for u in (.181,.924):
                yard.box((x+s*u,y+3.106,z+1.339),(.043,.058,2.197),zinc)
        for j in range(23):
            yard.box((x,y+(j-11)*.239,z+2.634),(2.188,.111,.066),k)
        if i==2:
            yard.box((x-.673,y+.139,z+2.708),(.909,4.934,.091),coating)
            for j in range(7):
                yard.box((x-.673+(j-3)*.127,y+.139,z+2.769),(.052,4.918,.041),bright)
        for j in range(73 if i<2 else 17):
            u,v=x+r.uniform(-1.036,1.019),y+r.uniform(-2.636,2.634)
            t=r.uniform(.039,.169)
            wear.crown((u,v,z+2.639),(t,t*.68,.046),moss if i<2 and j%3==0 else rust,r,0)
    e.asset('Header yard · corrugated storage row',yard)
    e.asset('Header yard · weathered roof paint',wear)
    return e.finish([('ResearchShed',-18.946,-1403.616,(-34.814,-1380.163,92.333),24.3),
                     ('LowerAnnex',-390.177,-604.625,(-403.161,-620.188,84.217),24.6)],
                    historical_ids=['VBST10720','VBST10717'],storage_boxes=5)
