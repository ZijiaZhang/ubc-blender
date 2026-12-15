"""J.B. Macdonald Building, 2199 Wesbrook Mall, VBL10366.

A public walk crosses under the two clinic floors. North edge meets STRG.
Source paths 1545, 3511 and 3517 set the axes of the covered crossing.
"""
from math import pi, hypot, atan2, cos, sin
from mathutils import Matrix, Vector
from Maquette import Form
from Mall_Earth import SCANS as ESB_SCANS
from ScienceStudies_Biomedical import Exterior
from ScienceStudies_Ocean import Face

UID='VBL10366'
MODULE='DentistryMall'
VIEWS=('DentistryFront','DentistryLane')
TINTS={'Washed concrete':(1.016,.998,.922),'Granite':(1.541,1.383,1.221),
       'Weather streak':(.539,.547,.492),'Limestone':(1.756,1.718,1.621),
       'Ground brick':(1.291,.982,.712),'Cast slab':(1.331,1.295,1.183)}
SCANS={**ESB_SCANS,**{'MCDN | '+k:('Architecture/concrete_wall_007_base.jpg',list(v))
                     for k,v in TINTS.items()}}
RING=((441.711,-435.566),(416.933,-435.653),(416.688,-496.936),(404.977,-496.891),
      (404.967,-515.139),(416.788,-515.188),(416.764,-521.173),(440.967,-521.270),
      (440.964,-521.930),(447.467,-521.956),(447.569,-496.574),(441.686,-496.516))


def build(scene):
    e=Exterior(scene,'MCDN',UID,'195 | Wesbrook Mall · J.B. Macdonald Building',MODULE)
    e.col['sources']='UBC GIS, UBC Dentistry 2018 photographs and PDLC directions, Archives, NRCan DSM'
    p,high=e.survey(RING)
    cast,chip,streak,pale,brick,slab=[e.scan(k,v) for k,v in TINTS.items()]
    zinc,alu,slate=[e.use('Garden | '+k) for k in ('Pewter','Aluminium','Slate')]
    broom=e.use('Earth | Broom finish',3.33)
    white=e.use('IBLC | Porcelain')
    opal=e.use('Barber | Opal')
    gap=e.use('IBLC | Shadow')
    glass=[e.use('Street | Reflected daylight '+str(i)) for i in range(5)]
    bronze=e.paint('Smoked frames',(.073,.062,.056),.274,.611)
    grey=e.paint('Roof',(.164,.166,.158),.738,.024)
    blue=e.paint('Directory blue',(.012,.061,.196),.376,.189)
    silver=e.paint('Painted posts',(.227,.289,.281),.361,.592)
    sand=e.paint('Buff grout',(.219,.188,.146),.762,.026)
    north,hall,link,upper,brow,plant=tuple(Form() for _ in range(6))
    # The main footprint continues overhead across both public paths.
    plan=p[:3]+[p[5],p[6],p[7],(441.686,-521.273),p[11]]
    e.body(upper,plan,94.293,103.067,cast,grey,pale)
    e.asset('Upper clinic spanning the walk',upper,solid=True)
    q=[(441.673,-441.56),(438.293,-441.56),(438.293,-440.686),(436.283,-440.686),
       (436.283,-442.297),(433.121,-442.297),(433.121,-443.049),(429.614,-443.049),
       (429.614,-441.614),(421.618,-441.614),(421.618,-440.802),(417.002,-440.802),
       (416.732,-485.798),(441.676,-485.792),(441.677,-459.294),
       (441.468,-459.294),(441.468,-457.409),(441.674,-457.409),
       (441.674,-444.818),(439.863,-444.818),(439.863,-443.346),(441.67,-443.346)]
    e.body(north,q,85.648,94.321,brick,cast,cast)
    e.asset('Ground block and recessed north service bays',north,solid=True)
    q=[(416.681,-496.934),(428.622,-496.895),(428.622,-498.629),
       (432.248,-498.629),(432.248,-496.856),p[11]]
    q.reverse()
    e.body(hall,q+[p[5],p[6],p[7],(441.686,-521.273)],86.937,94.317,brick,pale,cast)
    e.asset('South entrance recess',hall,solid=True)
    e.body(link,[p[2],p[3],p[4],p[5]],86.719,99.293,cast,grey,pale)
    e.body(link,[(441.677,-521.267),(441.677,-521.939),p[9],p[10],p[11]],
           88.758,98.969,cast,grey,pale)
    e.asset('Low west and east returns',link,solid=True)
    for x,y,b,d,h in [(429.085,-450.206,13.159,10.815,104.613),
                      (428.684,-477.566,8.148,7.418,105.348),
                      (427.877,-507.258,12.363,15.416,104.474)]:
        plant.box((x,y,(103.03+h)/2),(b,d,h-103.03),slab)
        plant.box((x,y,h),(b+.194,d+.182,.137),zinc)
        for j in range(6):
            plant.box((x+b/2,y,103.332+j*.162),(.146,d-.647,.082),slate)
    plant.box((428.729,-478.201,(105.248+high)/2),(1.755,1.649,max(.052,high-105.248)),zinc)
    for x in (416.821,441.739):
        plant.box((x,-478.398,103.233),(.49,85.622,.517),slab)
        plant.box((x,-478.398,103.532),(.521,85.644,.088),zinc)
    plant.box((429.21,-521.263,103.261),(25.419,.431,.562),cast)
    e.asset('Roof cap and three plant banks',plant)

    def bay(f,w,u,step,z,h,n):
        b=(step-.498)/n
        w.box(f,u,.019,z+h*.5,step-.324,.107,h,streak)
        for k in range(n):
            c=u+(k-(n-1)*.5)*b
            w.box(f,c,.097,z+.591,b-.034,.187,1.114,chip)
            w.box(f,c,.109,z+h-.35,b-.036,.177,.638,chip)
            w.box(f,c,.151,z+(h+.439)*.5,b-.107,.083,h-1.704,bronze)
            w.box(f,c,.194,z+(h+.439)*.5,b-.186,.049,h-1.801,e.rng.choice(glass))
            w.box(f,c,.222,z+h-.662,b-.085,.091,.066,zinc)
            w.box(f,c,.217,z+h-1.55,b-.095,.058,.051,alu)
            w.box(f,c,.223,z+1.139,b-.021,.131,.049,streak)
            w.box(f,c-b/2,.252,z+h*.5,.062,.424,h-.043,cast)
            w.box(f,c-b/2,.481,z+h*.5,.048,.069,h-.051,pale)
            e.stats['windows']+=2
        w.box(f,u,.188,z-.037,step-.398,.376,.101,streak)
        w.box(f,u,.163,z+h+.115,step-.144,.379,.284,cast)

    # Long elevations separated into three export groups per side.
    for label,a,b in [('East',(441.687,-521.271),p[0]),('West',p[1],p[6]),
                      ('South',p[6],(441.687,-521.271))]:
        w=Face(a,b)
        n=11 if label!='South' else 3
        step=w.length/n
        for lo in range(0,n,4):
            f=Form()
            for j in range(lo,min(lo+4,n)):
                u=step*(j+.5)
                for z in (95.419,99.18):
                    bay(f,w,u,step,z,3.436,8)
                w.box(f,u,.139,94.912,step-.044,.319,.956,cast)
                w.box(f,u,.112,94.392,step-.028,.284,.083,streak)
                w.box(f,u,.161,102.994,step-.047,.343,.651,cast)
                w.box(f,j*step,.316,98.678,.424,.704,9.427,cast)
                w.box(f,j*step+.148,.672,98.719,.031,.019,9.045,streak)
                for k in range(9):
                    h=e.rng.uniform(.062,.286)
                    w.box(f,u+e.rng.uniform(-3.361,3.272),.302,
                          95.321-h/2,.027,.016,h,streak)
                if j==n-1:
                    w.box(f,(j+1)*step,.281,98.678,.417,.642,9.427,cast)
            e.asset(label+' concrete fins '+str(lo+1),f)
    for label,a,b,n,z in [('West wing',p[3],p[4],3,95.298),
                          ('West south',p[4],p[5],2,95.288),
                          ('East wing',p[9],p[10],3,94.923)]:
        w=Face(a,b)
        f=Form()
        for j in range(n):
            u=w.length*(j+.5)/n
            bay(f,w,u,w.length/n,z,3.458,7)
            w.box(f,w.length*j/n,.178,z-.661,.331,.479,8.176,cast)
            w.box(f,u,.136,z+3.793,w.length/n,.425,.577,cast)
        e.asset(label+' low parapet and openings',f)
    # Public crossing, large opening between the two portal frames.
    for x in (416.85,425.163,433.546,441.928):
        for y in (-485.981,-493.729,-437.084):
            z=e.ground(x,y)
            brow.box((x,y,(94.387+z)/2),(.644,.522,95.029-z),cast)
        brow.box((x,-491.106,94.118),(.454,11.459,.469),pale)
    for x in (420.576,429.482,437.162):
        for y in (-487.681,-492.311,-495.382):
            brow.box((x,y,94.256),(1.388,.263,.121),opal)
    e.asset('Crossing columns and exposed soffit',brow,solid=True)

    entrances,frames,brickwork=Form(),Form(),Form()
    # East retail-height glass and painted metal rails. The PDLC occupies
    # the first bay north of the covered walk under the classroom floors.
    for x,y,b,n in [(441.713,-481.744,7.641,9),(441.713,-473.862,7.648,8),
                    (441.713,-466.115,7.628,8),(441.713,-451.109,7.597,8)]:
        frames.box((x,y,92.084),(.234,b,3.671),gap)
        frames.box((x+.094,y,93.861),(.239,b,.691),white)
        for k in range(n):
            c=y+b*((k+.5)/n-.5)
            frames.box((x+.163,c,91.928),(.094,b/n-.052,3.061),glass[k%5])
            frames.box((x+.189,c-b/(2*n),91.982),(.139,.049,3.174),white)
            e.stats['windows']+=1
        frames.box((x+.207,y,91.124),(.099,b,.055),white)
    for i in range(36):
        brickwork.box((429.201,-485.811,90.301+i*.107),(24.839,.021,.012),sand)
    e.asset('Ground glazing and PDLC signboard',frames)
    e.asset('Arcade brick courses',brickwork)
    e.text('Patterson Dental Learning Centre',441.939,-481.743,93.867,5.321,gap,0)
    e.text('JOHN BARFOOT MACDONALD BUILDING',442.069,-489.548,94.884,6.627,gap,0)
    def door(idx,x,y,a,z=None):
        if z is None:
            z=e.ground(x,y)+.026
        r=Matrix.Rotation(a,3,'Z')
        def part(u,d,h,b,t,H,k):
            entrances.box(Vector((x,y,z))+r@Vector((d,u,h)),(t,b,H),k,r)
        part(0,.039,1.234,1.183,.183,2.476,bronze)
        part(0,.149,1.126,1.01,.089,2.221,alu)
        part(0,.213,1.203,.923,.039,1.848,glass[idx%5])
        part(0,.222,1.117,.940,.061,.074,zinc)
        part(.391,.297,1.021,.043,.101,.541,alu)
        part(0,.139,.032,1.149,.314,.052,zinc)
        part(0,.161,2.325,1.067,.074,.152,glass[3])
        e.stats['doors'][idx]=[x,y,round(z,3)]
    for idx,x,y in [(825,437.366,-440.641),(826,435.317,-442.246),
                    (827,431.088,-442.986),(955,424.632,-441.547),
                    (956,419.041,-440.746),(934,430.347,-498.547)]:
        door(idx,x,y,pi/2)
    door(823,441.525,-458.378,0)
    door(824,439.913,-444.009,0)
    door(1101,404.892,-506.701,pi)
    door(1102,404.892,-505.499,pi)
    door(628,413.208,-515.236,-pi/2,93.027)
    entrances.box((413.095,-515.941,96.053),(4.798,1.851,.334),slab)
    e.text('2199',413.084,-516.889,96.055,.717,gap,-pi/2)
    for y in (-501.648,-511.433):
        entrances.box((404.791,y,93.226),(.411,4.913,1.659),slate)
        for i in range(13):
            entrances.box((404.561,y,92.514+i*.117),(.146,4.842,.063),zinc)
    e.asset('Entrance leaves, western louvres and head',entrances)
    # Build the south switchback above the coarse sloping terrain.
    # The terrain interpolator runs through the inner planted bed.
    ramp,rail,walk=Form(),Form(),Form()
    def ramp_section(a,b,width):
        v1,v2=Vector(a),Vector(b)
        dx,dy,dz=v2-v1
        run=hypot(dx,dy)
        r=Matrix.Rotation(atan2(dy,dx),3,'Z')@Matrix.Rotation(-atan2(dz,run),3,'Y')
        ramp.box((v1+v2)*.5-Vector((0,0,.086)),((v2-v1).length+.009,width,.176),broom,r)
        for i in range(1,max(1,round(run))):
            pt=v1.lerp(v2,i/round(run))
            ramp.box(pt,(.015,width,.013),streak,r)

    for a,b,w in [((413.147,-523.497,93.519),(406.947,-523.497,93.949),1.634),
                  ((406.052,-522.705,93.949),(406.052,-516.815,93.337),1.669),
                  ((406.876,-516.712,93.337),(413.188,-516.712,93.043),1.556),
                  ((413.188,-516.719,93.043),(413.188,-515.149,93.027),1.556)]:
        ramp_section(a,b,w)
    for x,y,z in [(406.051,-523.515,93.949),(406.052,-516.521,93.337)]:
        ramp.box((x,y,z-.094),(1.804,1.699,.188),slab)
    e.asset('South access ramp',ramp,solid=True)
    def guard(a,b):
        a,b=Vector(a),Vector(b)
        n=max(1,round((a-b).length/1.641))
        for h in (.181,.628,1.014):
            v=Vector((0,0,h))
            rail.stem(a+v,b+v,.021,.021,alu,10)
        for j in range(n+1):
            p0=a.lerp(b,j/n)
            rail.stem(p0-Vector((0,0,.067)),p0+Vector((0,0,1.019)),.032,.032,silver,10)
        dx,dy,dz=b-a
        e.collider('Handrail',(a+b)*.5+Vector((0,0,.516)),(hypot(dx,dy),.069,1.013),atan2(dy,dx))
    guard((411.386,-522.684,93.636),(406.919,-522.684,93.949))
    guard((406.919,-522.684,93.949),(406.919,-517.528,93.337))
    guard((406.919,-517.528,93.337),(411.416,-517.528,93.111))
    guard((405.228,-522.793,93.949),(405.228,-516.192,93.337))
    guard((441.821,-487.553,90.273),(449.981,-487.553,90.559))
    guard((441.836,-492.521,90.281),(448.662,-492.521,90.439))
    # Bicycle hoops inside the south edge of the crossing.
    for j in range(5):
        x=435.173+j*1.166
        y=-495.612
        z=e.ground(x,y)
        q=[(x,y-.294,z)]+[(x,y-.294*cos(i*pi/12),z+.523+.294*sin(i*pi/12))
                            for i in range(13)]+[(x,y+.294,z)]
        for a,b in zip(q,q[1:]):
            rail.stem(a,b,.024,.024,alu,9)
        e.collider('Inverted U',(x,y,z+.411),(.063,.662,.822))
    e.asset('Crossing rails and hoops',rail)
    for a,b,c,d,n,m in [(414.875,455.702,-492.488,-487.713,29,4),
                         (428.381,432.369,-498.529,-492.502,4,5),
                         (411.891,413.994,-525.163,-517.517,2,8),
                         (413.986,446.169,-526.011,-524.267,31,2)]:
        e.paving(walk,a,b,c,d,n,m,[broom,broom,slab,broom])
    e.asset('Wesbrook walk joints',walk)
    signs,beds=Form(),Form()
    x,y=448.219,-485.524
    z=e.ground(x,y)
    signs.box((x,y,z+1.286),(.113,2.627,1.328),blue)
    for t in (-1,1):
        signs.box((x,y+t*1.339,z+.988),(.159,.133,2.004),white)
    for s,h,d in [('J.B. Macdonald',1.778,2.065),('Building',1.536,1.169),
                  ('Patterson Dental Learning Centre',1.243,2.357),
                  ('Faculty of Dentistry',.992,1.916),('2199 Wesbrook Mall',.759,2.19)]:
        e.text(s,x+.076,y,z+h,d,white,0)
    for h in (1.391,1.115,.867):
        signs.box((x+.064,y,z+h),(.026,2.609,.023),gap)
    e.asset('Wesbrook directory',signs)
    greens=[e.paint('Hedge '+str(i),c,.718,.016) for i,c in enumerate(
        [(.018,.047,.014),(.032,.067,.019),(.054,.096,.025),(.102,.146,.043)])]
    for x,y,w,d in [(446.257,-485.394,4.834,3.323),(446.792,-495.157,5.047,3.787),
                    (409.135,-519.741,4.124,4.466),(415.346,-518.133,2.132,5.783)]:
        z=e.ground(x,y)
        h=93.932 if x<418 else z+.694
        beds.box((x,y,h-1.517),(w,d,3.034),cast)
        e.collider('Raised bed',(x,y,h-1.517),(w,d,3.034))
        beds.box((x,y,h),(w-.154,d-.154,.073),streak)
        for i in range(round(w*d*1.436)):
            a=x+e.rng.uniform(-w*.42,w*.42)
            b=y+e.rng.uniform(-d*.404,d*.404)
            t=e.rng.uniform(.113,.442)
            beds.crown((a,b,h+t),(.584,.556,.434),e.rng.choice(greens[:2]),e.rng,1)
            for j in range(13):
                az=e.rng.uniform(0,2*pi)
                r=e.rng.uniform(.113,.533)
                beds.crown((a+r*cos(az),b+r*sin(az),h+t+.413-r*r),
                           (.137,.134,.109),e.rng.choice(greens),e.rng,0)
    e.asset('Ramp and Patterson planters',beds)
    return e.finish([('DentistryFront',453.029,-490.938,(441.592,-488.057,94.591),16.347),
                     ('DentistryLane',412.183,-525.021,(413.229,-515.221,95.024),18.478)],
                    highest_m=round(high,4),roof_m=103.067,soffit_m=94.293)
