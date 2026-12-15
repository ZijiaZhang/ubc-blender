"""Botanical Garden Nursery at 3929 Wesbrook Mall. Greenhouse ranges and workshop."""
from math import atan2, hypot, cos, sin, pi
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Farm import slope
from ScienceStudies_Fuel import Axis
from ScienceStudies_FieldHouse import Greenhouse
from ScienceStudies_Ocean import Face

MODULE='BotanicsMall'
UID='VBL10196'
WORK='VBL10195'
VIEWS=('BotanicsFront','BotanicsCourt')
TINTS={'Gravel':(.942,.927,.899),'Sill':(1.266,1.203,1.159),'Cast':(1.431,1.423,1.419)}
SCANS={**ESB_SCANS,**{'BON1 | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((259.681,-2405.431),(250.454,-2391.789),(222.378,-2410.776),(231.604,-2424.418),
      (259.681,-2405.431),(293.125,-2383.853),(282.617,-2368.340),(255.636,-2386.617),
      (266.145,-2402.129))
SHOP=((314.981,-2393.289),(312.829,-2390.059),(313.061,-2389.906),(309.299,-2384.260),
      (304.389,-2387.531),(308.125,-2393.136),(308.536,-2392.860),(310.715,-2396.132),
      (314.981,-2393.289),(323.017,-2403.901),(317.568,-2396.195),(312.091,-2400.067),
      (317.538,-2407.774),(323.017,-2403.901),(310.895,-2401.618),(302.176,-2389.071),
      (295.834,-2393.479),(301.053,-2400.990),(297.175,-2403.685),(292.055,-2396.315),
      (284.671,-2401.445),(289.741,-2408.743),(285.555,-2411.651),(280.309,-2404.099),
      (273.111,-2409.100),(285.570,-2427.032),(292.662,-2422.103),(287.656,-2414.899),
      (291.677,-2412.105),(296.694,-2419.325),(304.061,-2414.206),(299.008,-2406.934),
      (302.971,-2404.181),(304.350,-2406.166))


def range_house(e,g,title,outline,z,top,drop,cast,entry=False):
    """Two matched gothic spans, with the centre gutter at eave height."""
    ax=Axis(e,outline[0],outline[0],outline[1])
    L=Face(outline[0],outline[1]).length
    B=Face(outline[1],outline[2]).length
    w=B/2
    h=top-drop
    n=round(L/1.856)
    body,glass,frame=Form(),Form(),Form()
    e.body(body,outline,z-.963,z+.267,cast,cast,cast)
    e.body(body,outline,z+.267,h,g.translucent[0],g.f.ash,g.dark)
    for side in range(2):
        m=w*(side+.5)
        profile=[]
        for j in range(13):
            r=abs((j-6)/6)
            p=(m+(j-6)*w/12,top-drop*(.518*r+.482*r*r))
            profile.append(p)
        for j,(a,c) in enumerate(profile[:-1]):
            b,d=profile[j+1]
            slope(glass,ax,-.052,L+.052,a,b,c,d,.058,
                  g.cover if j%6 in (0,1,4,5) else g.translucent[3])
            ax.box(frame,L/2,a,c+.029,L+.12,.044,.063,g.frame)
            for i in range(n+1):
                u=L*i/n
                slope(frame,ax,u-.033,u+.033,a,b,c+.041,d+.041,.057,g.rail)
        for x,s in [(0,-1),(L,1)]:
            glass.add([ax.v(x,a,b) for a,b in profile],
                      [tuple(range(13)) if s<0 else tuple(range(12,-1,-1))],g.translucent[2])
            for j in range(7):
                a,b=profile[j*2]
                ax.box(frame,x+s*.113,a,(b+z+.211)/2,.084,.089,b-z-.211,g.frame)
            for j in range(6):
                a,b=profile[j*2]
                for r in range(3):
                    ht=(h-z-.214)/3
                    ax.box(glass,x+s*.043,a+w/12,z+.218+(r+.5)*ht,.049,w/6-.032,ht-.019,
                           e.rng.choice(g.translucent))
                    e.stats['windows']+=1
            for i in range(4):
                ax.box(frame,x+s*.121,m,z+.214+i*(h-z-.214)/3,.081,w+.078,.071,g.rail)
        ax.box(frame,L/2,m,top+.053,L+.143,.164,.125,g.rail)
    for v,s in [(0,-1),(B,1)]:
        for i in range(n):
            x=(i+.5)*L/n
            ax.box(glass,x,v+s*.051,(h+z+.199)/2,L/n-.013,.071,h-z-.199,
                   e.rng.choice([g.cover,g.translucent[3],g.translucent[1]]))
            ax.box(frame,x-L/(2*n),v+s*.094,(h+z+.165)/2,.061,.111,h-z-.159,g.frame)
        for t in (z+.218,z+1.107,(h+z)/2,h):
            ax.box(frame,L/2,v+s*.167,t,L+.206,.218,.079,g.rail)
    ax.box(frame,L/2,w,h+.063,L+.074,.212,.153,g.frame)
    if entry:
        for x,s,ident,y in [(0,-1,835,8.644),(L,1,229,7.934)]:
            ax.box(frame,x+s*.176,y,z+1.661,.181,3.126,3.347,g.dark)
            for d in (-1,1):
                ax.box(frame,x+s*.301,y+d*.744,z+1.647,.087,1.448,3.225,g.translucent[2])
                ax.box(frame,x+s*.366,y+d*.744,z+.855,.081,1.458,.084,g.rail)
                ax.box(frame,x+s*.402,y+d*.127,z+1.168,.099,.051,.453,g.frame)
            ax.box(frame,x+s*.327,y,z+3.347,.168,5.518,.128,g.rail)
            e.stats['doors'][str(ident)]=2
    e.asset(title+' base and walls',body,solid=True)
    e.asset(title+' glazing',glass)
    e.asset(title+' gutter and rafters',frame)
    return ax


def build(scene):
    e=Exterior(scene,'BON1',UID,'341 | Wesbrook Mall · Botanical Garden Nursery',MODULE)
    e.col['sources']='UBC Vancouver, 2022 NRCan surface, UBC Botanical Garden, UBC Today and Google oblique'
    e.col['workshop_uid']=WORK
    p,high=e.survey(RING)
    e.code,e.uid='BON2',WORK
    q,shop=e.survey(SHOP)
    e.code,e.uid='BON1',UID
    gravel,sill,cast=[e.scan(k,v) for k,v in TINTS.items()]
    g=Greenhouse(e)
    ax=range_house(e,g,'West ranges',[p[3],p[0],p[1],p[2]],70.649,76.769,1.781,cast)
    bx=range_house(e,g,'East ranges',[p[8],p[5],p[6],p[7]],71.299,high,1.918,cast,True)
    cx=Axis(e,q[14],q[14],q[15])
    wood=e.paint('Weatherboard',(.343,.276,.206),.613,.043)
    charcoal=e.paint('Charcoal',(.102,.119,.113),.587,.273)
    mint=e.paint('Sage',(.286,.379,.329),.552,.224)
    felt=e.paint('Felt',(.247,.241,.218),.753,.023)
    rust=e.paint('Oxide brick',(.284,.102,.059),.664,.022)
    joint=e.paint('Pointing',(.357,.263,.208),.792,.017)
    membrane=e.paint('Light roof',(.541,.567,.579),.738,.047)
    # The east run has eight short raised sections along one pitched face.
    vents=Form()
    for j in range(8):
        a=1.032+j*3.921
        b=a+3.348
        slope(vents,bx,a,b,4.748,6.712,high+.217,high-.498,.046,g.translucent[2])
        for v,z in [(4.748,high+.217),(6.712,high-.498)]:
            bx.box(vents,(a+b)/2,v,z+.042,b-a+.053,.054,.069,g.rail)
        for k in range(5):
            x=a+(b-a)*k/4
            slope(vents,bx,x-.023,x+.023,4.748,6.712,high+.251,high-.464,.063,g.rail)
    e.asset('East stepped rooflights',vents)
    # Two glasshouses stand perpendicular to the long production ranges.
    # Their unequal ridge heights come from the NRCan roof surface.
    def wing(name,outer,top,rise,material):
        wx=Axis(e,outer[0],outer[0],outer[1])
        l=Face(outer[0],outer[1]).length
        b=Face(outer[1],outer[2]).length
        z=wx.ground(l,3.327)
        h=top-rise
        mass,skin=Form(),Form()
        e.body(mass,outer,z-1.149,h,material,felt,cast)
        for s in (-1,1):
            x=0 if s<0 else l
            skin.add([wx.v(x,0,h),wx.v(x,b,h),wx.v(x,b/2,top)],
                     [(0,1,2) if s>0 else (0,2,1)],material)
            y0,y1=(-.244,b/2) if s<0 else (b/2,b+.244)
            c,d=(h-.091,top) if s<0 else (top,h-.091)
            slope(skin,wx,-.263,l+.263,y0,y1,c,d,.158,felt)
            for j in range(round(l/.535)+1):
                u=l*j/round(l/.535)
                slope(skin,wx,u-.018,u+.018,y0,y1,c+.093,d+.093,.049,g.frame)
            for u in (-.231,l+.231):
                slope(skin,wx,u-.046,u+.046,y0,y1,c-.052,d-.052,.267,charcoal)
        for j,a in enumerate(outer):
            w=Face(a,outer[(j+1)%len(outer)])
            L=w.length
            g.f.ribbed(skin,w,L/2,L,z+.154,h,material)
            w.box(skin,L/2,.121,z-.109,L,.171,.551,sill)
            if j in (0,2) and L>4:
                n=max(1,round(L/4.914))
                for k in range(n):
                    g.f.ribbon(skin,w,(.5+k)*L/n,min(2.824,L/n-.491),z+1.921,.967,3,frame=g.frame)
        e.asset(name+' body',mass,solid=True)
        e.asset(name+' gables',skin)
    g.gable('Central workshop glazing',[q[30],q[19],q[20],q[29]],75.143,70.992,1.169,
            cast,(348,1,4.483))
    g.gable('Tall west glasshouse',[q[26],q[23],q[24],q[25]],78.824,70.779,2.312,cast)
    wing('East shed',q[9:13],74.136,.578,mint)
    blocks=Form()
    office=[q[14],q[15],q[16],q[33]]
    low=shop-.977
    e.body(blocks,office,69.916,low,rust,membrane,cast)
    for pts in ([q[32],q[17],q[18],q[31]],[q[28],q[21],q[22],q[27]]):
        e.body(blocks,pts,69.976,74.069,rust,membrane,cast)
    e.body(blocks,q[:8],70.063,74.484,wood,membrane,cast)
    e.asset('Workshop links and small office',blocks,solid=True)
    detail=Form()
    for i,a in enumerate(office):
        w=Face(a,office[(i+1)%4])
        L=w.length
        w.box(detail,L*.5,.049,low-.111,L+.135,.348,.256,g.frame)
        w.box(detail,L*.5,.043,71.124,L,.169,.517,sill)
        for j in range(37):
            h=71.413+j*.096
            w.box(detail,L*.5,.011,h,L,.026,.007,joint)
        n=max(1,round(L/4.262))
        for k in range(n):
            g.f.ribbon(detail,w,L*(k+.5)/n,L/n-.518,73.297,1.418,3,frame=charcoal)
    for i in range(8):
        w=Face(q[i],q[(i+1)%8])
        w.box(detail,w.length/2,.033,74.469,w.length+.133,.552,.223,charcoal)
        if w.length>3.117:
            g.f.ribbon(detail,w,w.length/2,w.length-.789,72.952,1.164,3)
    e.asset('Office windows and fascia',detail)
    # Two low nursery benches leave the centre of the workshop court open.
    leaves=[e.paint('Foliage '+str(i),c,.744,.013) for i,c in enumerate(
        [(.041,.117,.031),(.098,.179,.039),(.179,.236,.079),(.191,.121,.054)])]
    for j,y in enumerate((9.234,24.904)):
        pots=Form()
        for i in range(8):
            x=8.147+.795*i
            z=cx.ground(x,y)
            cx.box(pots,x,y,z+.881,.801,1.204,.077,g.frame)
            for d in (-1,1):
                cx.box(pots,x-.376,y+.449*d,z+.439,.044,.044,.914,g.frame)
            for r in range(2):
                for t in range(3):
                    a=x+(r-.5)*.387
                    b=y+(t-1)*.372
                    pots.stem(cx.v(a,b,z+.919),cx.v(a,b,z+1.086),.094,.143,charcoal,12)
                    h=e.rng.uniform(.176,.444)
                    pots.stem(cx.v(a,b,z+1.098),cx.v(a,b,z+1.087+h),.019,.009,wood,6)
                    for k in range(9):
                        ang=e.rng.random()*2*pi
                        c=e.rng.uniform(.122,h)
                        pots.crown(cx.v(a+.092*cos(ang),b+.092*sin(ang),z+1.113+c),
                                   (.114,.091,.113),e.rng.choice(leaves),e.rng,0)
        e.asset('Nursery bench '+str(j),pots)
        cx.collider('Bench '+str(j),10.909,y,cx.ground(10.909,y)+.459,6.412,1.204,.939)
    return e.finish([bx.view('BotanicsFront',-4.848,-9.626,3.279,6.067,74.625,19.486),
                     cx.view('BotanicsCourt',21.094,10.887,12.186,16.165,73.211,18.162)],
                    uids=[UID,WORK],greenhouse_peaks_m=[76.769,round(high,3)])
