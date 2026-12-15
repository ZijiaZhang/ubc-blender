"""PARC library preservation building. 6049 Nurseries Road.

The small interior GIS ring records the open skylight above the entrance
walk. Leave it open to the exterior and preserve the circular stone bed.
"""
from math import sin, cos, atan2, pi, sqrt
from mathutils import Matrix, Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Innovations import body_with_courts
from ScienceStudies_Fuel import Axis
from ScienceStudies_Ocean import Face

UID='VBL10351'
MODULE='ArchiveMall'
VIEWS=('ArchiveWest','ArchiveSouth')
TINTS={'Panels':(1.701,1.681,1.621),'Porch':(1.821,1.797,1.721),
       'Base':(.928,.921,.889),'Edge':(1.113,1.118,1.059)}
SCANS={**ESB_SCANS,**{'PARC | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((371.895,-2980.549),(369.877,-2969.028),(353.348,-2967.921),(349.270,-2976.570),
      (345.957,-2976.603),(342.117,-3019.875),(368.572,-3015.242),(375.045,-3052.192),
      (390.712,-3049.447),(378.443,-2979.402),(371.895,-2980.549),(344.511,-3013.188),
      (348.633,-3013.408),(348.428,-3017.247),(344.263,-3017.844))


def build(scene):
    e=Exterior(scene,'PARC',UID,'276 | Nurseries Road · Library PARC',MODULE)
    e.col['sources']='UBC Vancouver, UBC Properties Trust, Ema Peter Photography, DGBK and NRCan DSM'
    p,high=e.survey(RING[:10])
    ax=Axis(e,p[5],p[5],p[6])
    panel,pale,base,edge=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    dark=e.paint('Weathered slat',(.123,.098,.083),.71,.057)
    umber=e.paint('Umber',(.091,.066,.048),.693,.045)
    silver=e.paint('Silver mullions',(.583,.613,.638),.337,.489)
    ivory=e.paint('Porcelain white',(.746,.728,.688),.347,.214)
    asphalt=e.paint('Membrane',(.234,.243,.229),.689,.008)
    timber=[e.paint('Cedar '+str(i),v,.56,.036) for i,v in enumerate(
        [(.352,.131,.037),(.519,.229,.052),(.428,.184,.046),(.467,.214,.083)])]
    main,vault,cap=Form(),Form(),Form()
    nw=ax.xy(26.859,33.599)
    lower=p[:5]+[ax.xy(2.083,7.46),ax.xy(7.651,6.188),ax.xy(7.639,3.688),
          ax.xy(9.283,3.684),ax.xy(9.281,4.006),ax.xy(13.891,3.999),ax.xy(13.894,2.482),
          ax.xy(19.279,2.482),ax.xy(19.279,3.755),ax.xy(26.86,3.747),nw]
    e.body(main,lower,50.646,57.501,panel,asphalt,pale)
    e.body(vault,[nw,p[7],p[8],p[9]],50.602,high-.108,panel,asphalt,base)
    e.asset('Low entry block',main,solid=True)
    e.asset('Long high volume',vault,solid=True)
    outer=p[:7]+[nw]
    inner=list(RING[11:15])
    body_with_courts(cap,[outer,inner],57.438,58.028,ivory,asphalt)
    for q in (outer,inner,[nw,p[7],p[8],p[9]]):
        for a,b in zip(q,q[1:]+q[:1]):
            w=Face(a,b)
            z=high if q[0]==nw else 58.056
            w.box(cap,w.length/2,0,z,w.length+.088,.241,.126,alu)
            n=max(1,round(w.length/2.143))
            for j in range(n):
                u=w.length*(j+.5)/n
                w.box(cap,u,.064,z-.343,w.length/n-.018,.119,.579,ivory)
                for s in (-1,1):
                    w.box(cap,u+s*w.length/n*.37,.138,z-.529,.021,.019,.021,slate)
    e.asset('White folded fascia and open light slot',cap,solid=True)
    # Deep timber screens over stepped pale metal and a raised base.
    # Vary the intervals while preserving the dark vertical rhythm visible
    # in the south and west views.
    for a,b,n in [(nw,p[7],24),(p[7],p[8],7),(p[8],p[9],30),(p[9],nw,7)]:
        w=Face(a,b)
        f=Form()
        for j in range(n):
            dx=w.length/n
            u=(j+.5)*dx
            z0=54.518
            z1=high-.721
            w.box(f,u,.102,53.161,dx-.011,.261,2.723,base)
            for k in range(8):
                dz=(z1-z0)/8
                w.box(f,u,.061,z0+(k+.5)*dz,dx-.017,.147,dz-.019,pale)
            if a==nw and u<32.465:
                continue
            width=dx*e.rng.choice((.471,.534,.594))
            for k in range(6):
                x=u+width*((k+.5)/6-.5)
                w.box(f,x,.294,(z0+z1)/2,width/6-.023,.147,z1-z0,
                      e.rng.choices([dark,umber,slate],[7,5,2])[0])
            for k in range(7):
                w.box(f,u,.175,z0+.428+k*(z1-z0-.854)/6,width+.139,.126,.063,zinc)
            w.box(f,u-width/2,.356,(z0+z1)/2,.036,.096,z1-z0,umber)
        e.asset('Screened face '+str(round(a[1]))+' '+str(round(a[0])),f)
    f=Form()
    for a,b in zip(p[:4],p[1:5]):
        w=Face(a,b)
        n=max(1,round(w.length/2.889))
        for j in range(n):
            for k in range(3):
                w.box(f,w.length*(j+.5)/n,.058,54.296+1.213*k,w.length/n-.023,.146,1.191,pale)
    w=Face(p[4],lower[5])
    for j in range(14):
        w.box(f,w.length*(j+.5)/14,.116,55.291,w.length/14-.019,.167,4.001,panel)
    e.asset('Opaque north and west panels',f)
    # Timber soffit pieces clipped to the real quadrilateral opening.
    # Split the soffit into four planes. The ring is angled in both axes.
    soffit,posts,glasswork=Form(),Form(),Form()
    walk_edge=ax.xy(26.858,8.971)
    corners=[p[5],p[6],walk_edge,ax.xy(2.405,8.971)]
    ring=[inner[3],inner[2],inner[1],inner[0]]
    for j in range(4):
        a,b=corners[j],corners[(j+1)%4]
        c,d=ring[(j+1)%4],ring[j]
        soffit.add([(*v,57.417) for v in [a,b,c,d]],[(3,2,1,0)],timber[j])
    ax.box(soffit,13.432,.241,57.301,26.849,.171,.352,timber[1])
    ax.box(soffit,26.681,1.898,55.391,.259,3.766,4.121,timber[3])
    for x in (2.053,9.572,11.618,13.674,16.064,18.511,21.035,23.386,25.752):
        ax.box(soffit,x,1.437,57.402,.169,.173,.035,opal)
    for x in (8.421,8.771):
        z=ax.ground(x,1.144)
        posts.stem(ax.v(x,1.144,z-.021),ax.v(x,1.144,57.397),.076,.073,silver,14)
        ax.collider('Porch post',x,1.144,(z+57.397)/2,.154,.154,57.397-z)
    z=ax.ground(2.836,1.087)
    a,b=ax.v(3.128,1.113,z+.293),ax.v(1.496,1.021,57.388)
    posts.stem(a,b,.091,.082,alu,16)
    ax.box(posts,2.707,3.964,58.068,.191,6.819,.184,zinc)
    e.asset('Timber soffit with through opening',soffit)
    e.asset('Twin columns and raked steel post',posts,solid=True)

    for start,end,n in [(7.891,13.816,6),(19.378,26.729,8)]:
        step=(end-start)/n
        y=3.603 if n==8 else 3.876
        for i in range(n):
            x=start+(i+.5)*step
            ax.box(glasswork,x,y,55.448,step-.022,.211,3.909,alu)
            ax.box(glasswork,x,y-.129,55.434,step-.076,.058,3.773,glass[i%5])
            ax.box(glasswork,x-step/2,y-.186,55.452,.042,.116,3.874,ivory)
            ax.box(glasswork,x,y-.157,56.66,step,.062,.043,white)
            e.stats['windows']+=1
    for s in (-1,1):
        a=ax.v(24.517+.984*s,3.346,53.67)
        b=ax.v(24.517-.984*s,3.346,57.311)
        glasswork.stem(a,b,.027,.027,silver,10)
    ax.box(glasswork,16.561,2.362,55.099,4.209,.173,1.317,gap)
    for j in range(4):
        ax.box(glasswork,15.014+1.031*j,2.232,55.112,.989,.111,1.191,glass[j])
    x,y=10.5715,3.8232
    z=ax.ground(x,y)+.021
    ax.box(glasswork,x,y-.094,z+1.226,1.387,.228,2.434,ivory)
    ax.box(glasswork,x,y-.239,z+1.264,1.133,.074,2.072,glass[3])
    ax.box(glasswork,x,y-.299,z+1.123,1.126,.062,.071,alu)
    ax.box(glasswork,x-.464,y-.363,z+1.113,.047,.092,.545,slate)
    ax.box(glasswork,x,y-.347,z+.031,1.413,.362,.051,zinc)
    e.stats['doors'][790]=[351.8703,-3014.2857,round(z,3)]
    e.asset('South glazing, window slot and main door',glasswork)
    gravel,bed,paving=Form(),Form(),Form()
    # Round planted basin visible from the approach, including stones of
    # different sizes and a sloping post entering its top.
    x,y=3.128,1.113
    z=ax.ground(x,y)
    bed.stem(ax.v(x,y,z-.223),ax.v(x,y,z+.464),1.287,1.287,panel,52)
    bed.stem(ax.v(x,y,z+.467),ax.v(x,y,z+.482),1.181,1.181,base,52)
    e.collider('Round basin',ax.v(x,y,z+.193),(2.218,2.22,.531),ax.angle)
    for j in range(173):
        t=e.rng.random()*2*pi
        r=sqrt(e.rng.random())*1.071
        w=e.rng.uniform(.036,.152)
        gravel.crown(ax.v(x+cos(t)*r,y+sin(t)*r,z+.506),(w,w*.874,w*.709),
                     e.rng.choice([base,edge,pale,slate]),e.rng,0)
    for j in range(2):
        x=5.651+1.213*j
        y=4.521
        z=ax.ground(x,y)
        q=[ax.v(x,y-.334,z)]+[ax.v(x,y-.334*cos(i*pi/12),z+.486+.334*sin(i*pi/12)) for i in range(13)]
        q.append(ax.v(x,y+.334,z))
        for a,b in zip(q,q[1:]):
            bed.stem(a,b,.021,.021,silver,10)
        ax.collider('Hoop',x,y,z+.419,.057,.716,.833)
    for a,b,c,d,n,m in [(6.947,13.864,-5.161,3.811,6,8),
                        (4.545,6.929,-4.172,4.871,2,8),
                        (13.897,26.595,-4.647,-1.558,11,3)]:
        for i in range(n):
            for j in range(m):
                u0=a+(b-a)*i/n+.006
                u1=a+(b-a)*(i+1)/n-.006
                v0=c+(d-c)*j/m+.006
                v1=c+(d-c)*(j+1)/m-.006
                pts=[ax.v(x,y,ax.ground(x,y)+.022) for x,y in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
                paving.add(pts,[(0,1,2),(2,3,0)],e.rng.choice([broom,broom,panel,pale]))
                e.stats['pavers']+=1
    e.paving(paving,350.643,353.355,-3032.469,-3022.891,2,9,[broom,panel])
    e.asset('South porch aprons',paving)
    foliage=[e.paint('Shrub '+str(i),c,.714,.026) for i,c in enumerate([
        (.021,.042,.017),(.038,.071,.019),(.065,.092,.038),(.116,.142,.056)])]
    for i in range(59):
        if i<22:
            x=14.542+i*.529
            y=e.rng.uniform(-1.147,.376)
        else:
            x=e.rng.uniform(24.941,26.112)
            y=-4.951-(i-22)*.836
        z=ax.ground(x,y)
        bed.crown(ax.v(x,y,z+.182),(.534,.527,.365),e.rng.choice(foliage[:2]),e.rng,1)
        for j in range(12):
            t=e.rng.random()*2*pi
            r=e.rng.uniform(.101,.497)
            bed.crown(ax.v(x+cos(t)*r,y+sin(t)*r,z+.529-r*r),
                      (.137,.124,.103),e.rng.choice(foliage),e.rng,0)
    e.asset('Smooth stones',gravel)
    e.asset('Circular bed, stands and shrubs',bed)
    return e.finish([ax.view('ArchiveWest',-4.517,-7.381,5.183,2.372,55.822,17.676),
                     ax.view('ArchiveSouth',11.827,-17.712,14.609,1.928,56.821,20.163)],
                    eave_m=58.028,highest_m=round(high,4))
