"""VBL10409, Biological Sciences, west wing plus the NW entrance from Main Mall.
UBC Studios 2019-07 CIHM0ogKEICAgIDavb3XjQE and CIHM0ogKEICAgIDa_a_H-QE.
UBC Studios 2022-06 CIHM0ogKEICAgICOh5et6gE, CIHM0ogKEICAgICOh5_sLg,
CIHM0ogKEICAgICOx6jbJg. UBC Facilities west and south wings, photograph 9:
https://facilities.ubc.ca/biological-sciences-west-and-south-wings-ubc-renew/
F12 (2011) predates the new entrance. Existing roof datum retained. Enclosed
recess at the outer shell in place of the through passage to the courtyard.
All dimensions and material colours other than mapped features are estimates.
"""
from math import sin,cos,pi,tau,atan2,hypot
from mathutils import Vector,Matrix
import bpy,bmesh,random
import Garden_Materials as gm
from Campus_Access import group,Grade,camera
from Maquette import Form

VIEWS=[('BiologyFront',-56.28,-308.66,(-46.61,-315.40,96.22),16.3),
       ('BiologyPath',-69.28,-352.08,(-51.23,-361.79,97.848),20.4)]
TINTS={'Aggregate':(1.12,1.08,.97),'Silicate':(1.235,1.167,1.014),
       'Rain wash':(.758,.749,.697),'Drip':(.514,.507,.478),'Joint':(.289,.293,.279),
       'Bed':(.667,.639,.554),'Weathered edge':(.859,.814,.73)}
SCANS={'Biology | '+k:('Architecture/concrete_wall_007_base.jpg',list(c)) for k,c in TINTS.items()}
SCANS.update({'IBLC | Granite':('Architecture/granite_wall_base.jpg',[1.12]*3),
              'Biology | Cedar':('Architecture/fine_grained_wood_base.jpg',[.815,.535,.331]),
              'Garden | Earth':('Ground/yellow_flower_mulch_Diffuse.jpg',[.49,.55,.55])})

def build(scene):
    frame=scene.objects['EPSG 32610 · Garden frame']
    W=frame.matrix_world.copy()
    inv=W.inverted()
    grade=Grade(scene)
    shell=next(o for o in scene.objects if o.name.startswith('BLD_BIOL_'))
    old=scene.objects['BIOL | Campus envelope']
    assert old['source_building']==shell['uid']=='VBL10409'
    m=inv@shell.matrix_world
    roof=max((m@v.co).z for v in shell.data.vertices)
    assert abs(roof-113.763)<.005
    col=group(scene,'63 | Main Mall · Biological Sciences','BiologyMall')
    col['source_uid']='VBL10409'
    col['entry_note']='Use entrance axis y=-319.725 on the v013 west face. No through passage.'
    rng=random.Random(10409)
    def hit(x,y):return grade.hit(*(W@Vector((x,y,0))).xy)
    def ground(x,y):return hit(x,y)[0]
    def use(name,step=1.):
        gm.materials[name]=bpy.data.materials[name];gm.meters[name]=step
        return name
    def basic(k,c,r=.74,metal=0.):
        key='Biology | '+k
        gm.basic(key,c,r,metal,key)
        return key
    def scan(k):
        name='Biology | '+k
        wood=k=='Cedar'
        m=bpy.data.materials['Garden | Cedar' if wood else 'Garden | Coping'].copy()
        m.name=name
        bs=m.node_tree.nodes.get('Principled BSDF')
        slot=bs.inputs['Base Color']
        orig=slot.links[0].from_socket
        mx=m.node_tree.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY'
        mx.inputs[0].default_value=1.
        mx.inputs[2].default_value=(*(a/b for a,b in zip(SCANS[name][1],(.71,.66,.57) if wood else (1.03,1.11,1.36))),1)
        m.node_tree.links.new(orig,mx.inputs[1]);m.node_tree.links.new(mx.outputs[0],slot)
        return use(name,2.91 if wood else 3.15)
    agg,light,rain,drip,joint,bed,nose=map(scan,TINTS)
    cedar=scan('Cedar')
    flash=use('Garden | Aluminium')
    tin=use('Garden | Pewter')
    dark=use('Garden | Slate')
    black=use('IBLC | Shadow')
    bright=use('IBLC | Porcelain')
    granite=use('IBLC | Granite',2.86)
    earth=use('Garden | Earth',1.92)
    opal=use('Barber | Opal')
    blue=basic('Enamel',(.009,.021,.074),.4,.2)
    frit=basic('Ceramic dots',(.362,.403,.376),.39,.16)
    silver=basic('Anodized',(.357,.364,.354),.41,.64)
    green=basic('Trellis',(.054,.076,.034),.61,.35)
    glass=[use('Street | Reflected daylight '+str(i)) for i in range(5)]
    sky=[basic('Sky '+str(i),c,.177,.43) for i,c in enumerate([
        (.098,.163,.187),(.156,.235,.252),(.078,.122,.165),(.119,.184,.215)])]
    leaves=[basic('Foliage '+str(i),c) for i,c in enumerate([
        (.024,.043,.008),(.032,.062,.011),(.042,.089,.009),(.075,.115,.02),
        (.115,.176,.031),(.18,.216,.047),(.203,.164,.038)])]
    stats=dict(uid='VBL10409',west_m=97.73,bays=0,racks=0,trees=[],leaf_count=0,climbers=0,
               glazing=0,cameras=[row[0] for row in VIEWS])
    def emit(f,title,edge=0):
        obj=gm.asset(col,'BIOL | '+title,f,edge,(-50,-340,95))
        obj.parent=frame
        if edge:obj.modifiers[0].segments=1
        return obj
    def solid(k,pos,size,az=0,tilt=0):
        o=bpy.data.objects.new('BIOL | '+k,None)
        col.objects.link(o);o.parent=frame;o.location=pos
        o['collider']='box';o['size_m']=size;o.rotation_euler=(0,tilt,az)
        o.empty_display_size=.046
    walls=Form();lights=Form();trim=Form();stains=Form();etch=Form();crown=Form()
    climbers=Form();vines=Form();under=Form();site=Form();soil=Form()
    def leaf(f,p,a,size,k):
        v=Vector((cos(a),sin(a),rng.uniform(-.74,.27)))*size
        u=Vector((v.y,-v.x,rng.uniform(-.01,.01)))*.62
        f.add([p-v,p+u,p+v,p-u,p+Vector((0,0,.186*size))],
              [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],k)
        stats['leaf_count']+=1
    # Edge direction is rightwards in the elevation, d is towards the observer.
    class Face:
        def __init__(self,a,b):
            self.org=Vector((*a,0.))
            dx=b[0]-a[0];dy=b[1]-a[1]
            self.w=hypot(dx,dy);self.az=atan2(-dx,dy)
            self.R=Matrix.Rotation(self.az,3,'Z')
        def p(self,d,t,z):return self.org+self.R@Vector((d,t,z))
        def box(self,f,d,t,z,dep,w,h,k):
            assert min(dep,w,h)>0,(d,t,z,dep,w,h)
            f.box(self.p(d,t,z),(dep,w,h),k,self.R)
        def skin(self):
            L=self.w
            self.box(walls,.058,L*.5,(roof+88.)*.5,.353,L+.048,roof-87.97,joint)
            solid('Wall',self.p(.127,L*.5,92.16),(.41,L,7.65),self.az)
        def glyph(self,d,u,z,v,h,w,k=frit):
            # Thin silk-screen strokes on the exterior pane.
            a=Vector((u,z));b=Vector((v,h));ort=Vector((h-z,u-v)).normalized()*w*.5
            etch.add([self.p(d,*q) for q in [a+ort,b+ort,b-ort,a-ort]],[(0,1,2,3)],k)
        def cap(self):
            L=self.w
            box=self.box
            box(crown,.595,L*.5,109.64,1.441,L+.247,1.843,rain)
            box(crown,1.277,L*.5,110.551,.149,L+.283,.073,tin)
            box(crown,.388,L*.5,112.134,.41,L+.106,3.225,silver)
            n=max(1,round(L/1.484))
            for i in range(n):
                t=L*(i+.5)/n
                box(crown,.619,t,112.108,.104,L/n-.022,3.191,rng.choice((flash,silver)))
                if i%5==1:box(crown,.677,t,111.627,.129,.384,2.235,tin)
                box(crown,1.41,t,108.897,.241,.146,.388,drip)
                for j in range(5):
                    h=rng.uniform(.22,1.613)/(1+.33*j)
                    box(stains,1.321+.0014*j,t+rng.uniform(-.37,.37),110.504-h*.5,.006,rng.uniform(.018,.103),h,drip)
            box(crown,.597,L*.5,roof+.003,.489,L+.164,.172,silver)
        def plant(self,t,max_h):
            stats['climbers']+=1
            p=self.p
            bottom=ground(*p(.596,t,0).xy)-.076
            for n in range(4):
                u=t+(n-1.5)*.288
                self.box(vines,.593,u,bottom+max_h*.5,.017,.013,max_h,green)
                h=max_h*rng.uniform(.52,1.01)
                phase=rng.uniform(-.4,.4)
                previous=p(.609,u,bottom)
                for j in range(1,int(h/.224)+1):
                    v=j*.224
                    off=u+phase+.116*sin(v*1.5+phase)+.046*cos(v*3.4)
                    q=p(.631,off,bottom+v)
                    vines.stem(previous,q,.009,.008,green,4)
                    previous=q
                    for _ in range(rng.randint(3,8)):
                        a=rng.uniform(0,tau)
                        centre=p(.641+rng.uniform(.02,.14),off+rng.uniform(-.148,.148),bottom+v+rng.uniform(-.138,.138))
                        leaf(climbers,centre,a,rng.uniform(.057,.127),rng.choice(leaves[1:6] if v/h<.8 else leaves[3:]))
        def bay(self,c,w,ivy):
            stats['bays']+=1
            box=self.box
            # Pale sandblasted pier and paired metal-framed slit windows.
            box(walls,.386,c,99.086,.317,w-1.293,19.56,rng.choice((agg,agg,agg,light)))
            for i in range(11):
                box(trim,.545,c,90.062+i*1.677,.004,w-1.322,.009,rain)
            for i in range(4):
                h=rng.uniform(.24,2.413)
                box(stains,.549+i*.001,c+rng.uniform(-.57,.57),108.653-h*.5,.003,rng.uniform(.015,.051),h,rain)
            if ivy and w>2.88:self.plant(c,rng.uniform(8.,17.542))
            for s in (-1,1):
                t=c+s*(w*.5-.297)
                box(trim,.409,t+s*.236,99.322,.381,.085,19.174,silver)
                box(trim,.362,t-s*.226,99.322,.217,.042,19.174,flash)
                box(lights,.266,t,99.295,.051,.557,19.293,black)
                for j in range(4):
                    z=89.822+j*4.713
                    box(lights,.315,t,z+.676,.054,.452,1.328,glass[4])
                    box(lights,.316,t,z+2.355,.056,.45,1.99,rng.choice(glass[:4]))
                    box(lights,.317,t,z+4.026,.057,.45,1.306,rng.choice(glass[:4]))
                    stats['glazing']+=3
                    for e in [0.,1.349,3.356]:box(trim,.358,t,z+e,.077,.492,.046,silver)
                    # White branching frit along the windows. Cover only the spandrel bands.
                    x=t+.057*sin(c+j)
                    for n in range(7):
                        y=t+.147*sin(n*1.33+c)
                        self.glyph(.345,x,z+.202+n*.145,y,z+.347+n*.145,.019)
                        self.glyph(.346,y,z+.347+n*.145,t+(.211 if n%2 else -.211),z+.457+n*.145,.012)
                        x=y
    west=[(-50.849,-329.471),(-50.724,-340.445),(-52.225,-341.379),(-52.206,-342.456),
          (-50.87,-343.424),(-50.973,-376.807),(-52.333,-377.907),(-52.316,-378.935),
          (-50.842,-380.113),(-50.942,-413.861),(-52.19,-414.545),(-52.174,-415.529),
          (-50.816,-416.888),(-50.854,-427.201)]
    for a,b in zip(west,west[1:]):
        f=Face(a,b);f.skin();L=f.w
        if L>6.:
            n=round(L/3.594)
            for j in range(n):f.bay(L*(j+.5)/n,L/n,True)
            f.cap()
        else:
            f.box(walls,.321,L*.5,101.017,.248,L+.206,25.573,granite)
            f.box(trim,.446,L*.5,113.779,.152,L+.146,.158,tin)
            for j in range(15):
                z=90+j*1.542
                f.glyph(.454,0,z,L,z+.873,.031,rain)
                f.glyph(.459,L*.51,z+.445,L*.077,z+1.314,.024,silver)
            if L<1.234:
                for u in [0,L]:f.box(walls,.419,u,101.071,.339,.206,25.668,rain)
    # Northern return continues the slit window family, east wing left intact.
    for a,b,n in [((-45.958,-329.482),(-50.849,-329.471),1),
                  ((-29.032,-307.726),(-29.019,-312.888),1),
                  ((46.44,-307.698),(-29.032,-307.726),21)]:
        f=Face(a,b);f.skin();f.cap()
        for j in range(n):f.bay(f.w*(j+.5)/n,f.w/n,False)
    # The dark glazed return marks the revised north-west entry. Panels project
    # across both faces of the old solid. No changes to through-campus collisions.
    screen=Form();porch=Form();entry=Form();stairs=Form();rail=Form()
    def post(a,b,r,k=tin):
        rail.stem(a,b,r,r,k,12)
    def bridge(f,extra,axis,count,label):
        f.skin()
        w=f.w
        a,b=(-extra,w+.132) if label=='west' else (-.132,w+extra)
        t=(a+b)/2
        box=f.box
        for d,z,x,h,k in [(.273,94.19,.075,4.981,black),(.335,104.731,.24,17.98,dark),
                          (1.079,96.998,1.914,1.238,black),(1.178,110.775,2.136,.381,dark),
                          (1.344,110.971,2.671,.088,tin)]:
            box(screen,d,t,z,x,b-a,h,k)
        # Shallow, silver service panels and the cap align to the surveyed shell.
        for j in range(12):
            u=w*(j+.5)/12
            box(screen,.549,u,112.26,.257,w/12-.016,2.968,silver)
        box(screen,.524,w*.5,roof,.406,w+.192,.138,tin)
        step=(b-a)/14
        for j in range(14):
            u=a+(j+.5)*step
            box(screen,1.79,u,104.085,.079,step-.009,12.986,rng.choice(sky))
            box(screen,1.856,u-step*.5,104.099,.132,.042,12.962,flash)
            for h in [101.934,106.204]:
                box(screen,1.839,u,h,.025,step,.036,silver)
            if (label=='west' and j>=7) or (label=='north' and j<7):
                box(screen,2.091,u,104.188,.559,.061,12.663,silver)
                box(screen,2.376,u,104.188,.033,.055,12.655,flash)
            for k in range(10):
                v=u+rng.uniform(-.389,.39)*step
                h=rng.uniform(97.689,99.06)
                f.glyph(1.836,v,h,v+rng.uniform(-.14,.14),h+rng.uniform(.081,.233),.024,silver)
            stats['glazing']+=1
        for u in (a,b):box(screen,1.049,u,104.19,1.694,.151,12.86,black)
        # Steel supports hold the board soffit and recessed lights.
        for j in range(20):
            box(porch,.251+j*.144,t,96.339,.141,b-a,.084,cedar)
        box(porch,3.124,t,96.391,.126,b-a,.254,dark)
        for j in range(5):
            u=a+(j+.5)*(b-a)/5
            box(porch,2.564,u,96.284,.189,.188,.025,black)
            box(porch,2.564,u,96.266,.146,.147,.014,opal)
        for u in [axis-3.141,axis+3.141]:
            box(porch,2.324,u,94.017,.769,.718,4.592,agg)
            box(porch,2.324,u,92.38,.824,.757,.574,rain)
            solid('Porch pier',f.p(2.324,u,94.017),(.754,.714,4.591),f.az)
        # Glazed backing closes the passage at the retained structural shell.
        for i in range(12):
            u=w*(i+.5)/12
            box(entry,.337,u,94.094,.052,w/12-.018,4.349,glass[4 if i%3 else 2])
            box(entry,.384,u-w/24,94.094,.072,.068,4.32,tin)
        # The steps and the handrail are fitted to the external TIN. Do not
        # infer absolute finished floor level from Street View camera altitude.
        toe=3.692
        low=ground(*f.p(toe,axis,0).xy)+.018
        n=5 if label=='west' else 4
        z=low+.157*n
        top=toe-.352*n
        width=count*.982
        box(entry,.414,axis,z+1.515,.089,width+.328,3.097,black)
        for j in range(count):
            u=axis+(j-(count-1)*.5)*.982
            box(entry,.465,u,z+1.334,.04,.925,2.538,glass[2])
            box(entry,.468,u,z+2.689,.043,.928,.417,sky[0])
            for s in (-1,1):box(entry,.507,u+s*.459,z+1.497,.081,.061,2.933,silver)
            for v in [.112,1.016,2.388,2.945]:
                box(entry,.509,u,z+v,.092,.948,.085,flash)
            box(entry,.548,u,z+.128,.043,.901,.234,tin)
            y=u+(.364 if j%2==0 else -.364)
            for v in (.822,1.457):post(f.p(.514,y,z+v),f.p(.673,y,z+v),.015,silver)
            post(f.p(.673,y,z+.793),f.p(.673,y,z+1.49),.021,flash)
            for j in range(8):box(entry,.496,u+(j-3.5)*.096,z+1.311,.009,.052,.033,bright)
        box(entry,.53,axis,z+3.004,.176,width+.427,.247,tin)
        box(entry,.63,axis,z+2.102,.017,.206,.206,blue)
        stats[label+'_entry']=list(f.p(.529,axis,z))
        solid('Threshold',f.p(.424,axis,z+1.48),(.318,width+.276,3.),f.az)
        box(stairs,(top+.289)/2,axis,z-.795,top-.289,4.93,1.59,rain)
        solid('Landing',f.p((top+.289)/2,axis,z-.27),(top-.289,4.925,.54),f.az)
        for i in range(n):
            d=top+.352*(i+.5)
            h=z-.157*i
            box(stairs,d,axis,h-.617,.351,4.911,1.183,bed)
            for j in range(4):box(stairs,d+.008,axis+(j-1.5)*1.23,h-.034,.382,1.223,.068,nose)
            box(stairs,d+.153,axis,h+.002,.044,4.907,.006,drip)
        solid('Stair pitch',f.p((top+toe)/2,axis,z-.157*n*.5-.031),(n*hypot(.157,.352),4.912,.08),f.az,atan2(.157,.352))
        for s in [-1,1]:
            u=axis+s*2.328
            for d,v in [(top-.368,z),(top,z),(toe,low),(toe+.329,low)]:
                post(f.p(d,u,v-.177),f.p(d,u,v+.937),.024)
                post(f.p(d,u,v),f.p(d,u,v+.039),.063)
                solid('Post',f.p(d,u,v+.442),(.057,.057,.964),f.az)
            for v in [.49,.926]:
                post(f.p(top-.368,u,z+v),f.p(top,u,z+v),.025)
                post(f.p(top,u,z+v),f.p(toe,u,low+v),.025)
                post(f.p(toe,u,low+v),f.p(toe+.329,u,low+v),.025)
            solid('Stair handrail',f.p((top+toe)/2,u,z-.157*n*.5+.436),(n*hypot(.157,.352),.061,1.),f.az,atan2(.157,.352))
    bridge(Face((-45.957,-312.176),(-45.958,-329.482)),1.836,7.549,4,'west')
    bridge(Face((-29.384,-312.266),(-45.957,-312.176)),1.836,6.884,4,'north')
    # Seven brushed metal hoops beside the west portico, bolted to the grade.
    for j in range(7):
        x=-49.834-.902*j;y=-315.689;z=ground(x,y)+.636
        points=[(x,y-.356,ground(x,y-.356)-.042)]
        for k in range(13):
            phi=pi*k/12
            points.append((x,y-.356*cos(phi),z+.234*sin(phi)))
        points.append((x,y+.356,ground(x,y+.356)-.042))
        for l,r in zip(points,points[1:]):post(l,r,.026,flash)
        for u in [y-.356,y+.356]:
            h=ground(x,u)
            post((x,u,h-.07),(x,u,h+.031),.076,silver)
        solid('Cycle loop',(x,y,z-.258),(.052,.763,.983))
        stats['racks']+=1
    # Graded beds, wall ties and timber edging. Keep the existing trees.
    def shrub(x,y,r,h,z=None):
        if z is None:z=ground(x,y)
        c=Vector((x,y,z+h*.421))
        under.crown(c,(r,r*.85,h*.55),rng.choice(leaves[:2]),rng,2)
        for j in range(112):
            a=rng.uniform(0,tau)
            b=rng.uniform(-.881,1.)
            k=rng.uniform(.913,1.129)
            q=(1-b*b)**.5
            pt=c+k*Vector((r*q*cos(a),r*.85*q*sin(a),h*.555*b))
            leaf(under,pt,a,rng.uniform(.072,.143),rng.choice(leaves[1:4] if b<.2 else leaves[2:6]))
    for i in range(98):
        shrub(-57.44+rng.uniform(-.29,.29),-330.455-.964*i,rng.uniform(.911,1.167),rng.uniform(1.35,1.83))
    for x,y,w,l in [(-53.213,-316.941,4.975,1.226),(-43.635,-306.541,1.279,4.467)]:
        z=max(ground(x+i*w*.5,y+j*l*.5) for i in (-1,1) for j in (-1,1))+.211
        site.box((x,y,z-.532),(w,l,1.064),bed)
        solid('Rain garden',(x,y,z-.473),(w,l,.954))
        site.box((x,y,z+.016),(w-.216,l-.201,.04),earth)
        for s in [-1,1]:
            site.box((x,y+s*(l*.5-.044),z+.038),(w,.114,.129),nose)
            site.box((x+s*(w*.5-.045),y,z+.038),(.121,l,.129),nose)
            for j in range(7):
                xx=x+(j-3)*w/7
                post((xx,y+s*l*.5,z-.103),(xx,y+s*(l*.5+.017),z-.103),.024)
        for _ in range(11):shrub(x+rng.uniform(-.41,.41)*w,y+rng.uniform(-.41,.41)*l,rng.uniform(.264,.536),rng.uniform(.236,.64),z+.011)
    # Soil rims and leaf litter sit on the actual surveyed contours. No extra
    # trunks, raised discs, or collision surfaces on the adjacent walk.
    for uid in [1466,474,850,1336,5406,339,480,590,14786,14787,14582,14585]:
        tree=scene.objects['VEG_Tree_'+str(uid)]
        x,y,_=inv@tree.matrix_world.translation
        stats['trees'].append(uid)
        rings=[]
        radius=1.084 if uid<10000 else .688
        for k in range(3):
            ring=[]
            for j in range(24):
                a=tau*j/24
                r=radius*(.165+.408*k)*rng.uniform(.908,1.031)
                u=x+r*cos(a);v=y+r*sin(a)
                ring.append((u,v,ground(u,v)+[.089,.046,.017][k]))
            rings.append(ring)
        for a,b in zip(rings,rings[1:]):
            for j in range(24):
                soil.add([a[j-1],b[j-1],b[j],a[j]],[(0,1,2),(0,2,3)],earth)
        for j in range(49):
            angle=tau*rng.random()
            length=radius*rng.uniform(.854,1.66)
            u=x+length*cos(angle);v=y+length*sin(angle)
            leaf(soil,Vector((u,v,ground(u,v)+.018)),angle,rng.uniform(.039,.075),rng.choice([leaves[5],leaves[6],bed]))
    # Freestanding campus sign at the north garden, facing the main approach.
    x=-44.28;y=-304.643;z=ground(x,y)
    for s in [-1,1]:site.box((x,y+s*.987,z+.746),(.094,.102,1.667),silver)
    site.box((x,y,z+1.169),(.073,1.906,.751),blue)
    solid('Sign',(x,y,z+.766),(.105,2.072,1.63))
    for line,h,size in [('Biological Sciences',1.385,.172),('Building',1.194,.169),
                        ('Faculty of Science',1.001,.112),('6270 University Boulevard',.884,.087)]:
        cv=bpy.data.curves.new('Sign','FONT')
        cv.body=line;cv.align_x='CENTER';cv.align_y='CENTER';cv.size=size;cv.extrude=.002;cv.resolution_u=3
        o=bpy.data.objects.new('Text',cv);col.objects.link(o)
        try:me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        finally:bpy.data.objects.remove(o,do_unlink=True);bpy.data.curves.remove(cv)
        me.transform(Matrix(((0,0,-1,0),(-1,0,0,0),(0,1,0,0),(0,0,0,1))))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-10],context='FACES')
        bm.to_mesh(me);bm.free();me.update();me.materials.append(gm.materials[bright])
        obj=bpy.data.objects.new('BIOL | '+line,me);obj.parent=frame;obj.location=(x-.043,y,z+h);col.objects.link(obj)
    for f,title,edge in [(walls,'Sandblasted piers',.005),(trim,'Slit frames',0),(lights,'Vertical glazing',0),
        (stains,'Rain streaks',0),(etch,'Branching frit',0),(crown,'Weathered canopy and service screens',0),
        (climbers,'Climbing vines',0),(vines,'Trellis',0),(under,'Hedgerow',0),(screen,'NW glass corner',.004),
        (porch,'Soffit returns',.005),(entry,'Vestibules',.003),(stairs,'Entry nosings',.004),
        (rail,'Hoops and rails',0),(site,'Concrete beds',.005),(soil,'Tree basins',0)]:
        emit(f,title,edge)
    for name,x,y,target,lens in VIEWS:
        camera(col,name,(x,y,ground(x,y)+1.64),target,lens).parent=frame
    bpy.context.view_layer.update()
    stats['boxes']=sum('collider' in ob for ob in col.objects)
    return stats
