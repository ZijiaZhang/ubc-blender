"""Koerner Library on Main Mall. Approximate built exterior over the VBL10154 shell."""
import math
import random
import bpy
from mathutils import Vector, Matrix
from Maquette import Form
import Garden_Materials as gm


def build(scene):
    col=bpy.data.collections.new('40 | Koerner · Main Mall glazing')
    scene.collection.children.link(col)
    col['godot_module']='Koerner'
    col['photo']='https://research-commons-2019.sites.olt.ubc.ca/files/2019/10/library4.jpg'
    lib=next(o for o in scene.objects if o.name.startswith('BLD_KLIB_'))
    assert lib['uid']=='VBL10154'
    # Local horizontal coordinate runs south to north along the frontage.
    xyz=[lib.matrix_world@p.co for p in lib.data.vertices]
    origin=(xyz[120]+xyz[121])*.5
    crown=origin.z
    origin.z=0
    base=lib['grade_m']
    ledge=base+20.
    upper=base+23.3
    tx=(xyz[121]-xyz[120]).normalized()
    dy=Vector((tx.y,-tx.x,0))
    assert abs(crown-base-29.2789)<.02 and dy.x>.8
    rng=random.Random(10154)
    for label,color,rough,metal in [
            ('KRecess',(.012,.025,.034),.41,.39),
            ('KAlloy',(.31,.335,.341),.32,.69),
            ('KFin',(.097,.245,.223),.21,.43),
            ('KDrum',(.203,.189,.161),.38,.57),
            ('KSill',(.174,.206,.172),.42,.47),
            ('KCap',(.443,.448,.405),.34,.71),
            ('KPane',(.026,.077,.083),.137,.44),
            ('KReflection',(.037,.103,.107),.151,.38),
            ('KSky',(.046,.163,.211),.118,.42),
            ('KBlue',(.032,.114,.161),.126,.42)]:
        _,bs=gm.basic(label,color,rough,metal,'Koerner | '+label[1:])
        if rough<.2:
            bs.inputs['Coat Weight'].default_value=.46
            bs.inputs['Coat Roughness'].default_value=.07
    gm.materials['KRubble']=bpy.data.materials['Garden | Coping']
    gm.meters['KRubble']=2.18
    def point(x,y,z):
        p=origin+tx*x+dy*y
        p.z=z
        return p
    def band(a,b,z,h,k,thick=.08):
        p,q=point(*a,z),point(*b,z)
        d=q-p
        f.box((p+q)*.5,(d.length,thick,h),k,Matrix.Rotation(math.atan2(d.y,d.x),3,'Z'))
    def strip(x,y,z,w,d,h,k):
        band((x-w*.5,y),(x+w*.5,y),z,h,k,d)
    def publish(label):
        result=gm.asset(col,'KLIB | '+label,f,0,lib.location)
        result['uid_source']=lib['uid']
        result['status']='Exterior elevation study, inferred spacing and projection'
        return result
    # Existing v008 returns remain in place. All new exterior finishes cover
    # the GIS and earlier bay fronts by at least 0.2 m to avoid shimmering.
    col.objects.link(scene.objects['KLIB | Distant bay study'])
    f=Form()
    for side,end,front in [(-1,35.54,2.98),(1,30.48,2.85)]:
        x0=6.2
        w=(end-x0)/8.
        middle=side*(x0+end)*.5
        for row in range(3):
            z=ledge-2.55-5.1*row
            strip(middle,front,z,end-x0,.24,5.1,'KRecess')
            for j in range(8):
                x=side*(x0+(j+.5)*w)
                strip(x,front+.15,z+.14,w-.066,.082,4.55,
                      rng.choice(['KBlue','KReflection']) if row==0 else rng.choice(['KPane','KReflection','KPane']))
                for dz in [-1.93,.33,1.873]:
                    strip(x,front+.218,z+dz,w,.084,.069,'KAlloy')
                strip(x,front+.223,z-2.14,w,.13,.34,'KFin')
            for j in range(9):
                x=side*(x0+j*w)
                strip(x,front+.231,z,.09,.172,5.10,'KAlloy')
                if j%2: continue
                strip(x,front+.43,z,.225,.58,5.09,'KFin')
                strip(x,front+.74,z,.06,.065,5.09,'KAlloy')
                for dz in [2.08,2.37]:
                    strip(x,front+.54,z+dz,.44,.72,.095,'KCap')
            strip(middle,front+.27,z-2.456,end-x0,.44,.148,'KSill')
        strip(middle,front,ledge-.07,end-x0+.3,.92,.24,'KCap')
        strip(middle,front+.04,ledge+.53,end-x0,.054,.90,'KReflection')
        strip(middle,front+.04,ledge+1.,end-x0,.086,.068,'KAlloy')
        for j in range(17):
            strip(side*(x0+w*j*.5),front+.08,ledge+.47,.048,.078,1.,'KAlloy')
        # Recessed fourth storey under a ribbed, overhanging crown.
        edge=30 if side==-1 else 29
        ww=(edge-4.)/14
        for j in range(14):
            x=side*(4.+ww*(j+.5))
            strip(x,1.42,ledge+1.61,ww-.034,.136,3.36,rng.choice(['KBlue','KSky']))
            strip(x+ww*.5,1.55,ledge+1.61,.083,.165,3.37,'KAlloy')
        strip(side*(edge+4)*.5,1.43,upper-.15,edge-3.57,2.45,.56,'KDrum')
        for j in range(77):
            strip(side*(4.+(edge-4)*j/76),1.43,upper+.167,.05,2.49,.084,'KCap')
    for p in f.v:
        x=abs(tx.dot(p-origin))
        y=dy.dot(p-origin)
        if x<17 and y>2.30 and p.z<ledge+1.2:
            p+=dy*(max(0,17.-x)**2*.028)
    publish('Twin curtain walls and projecting fins')
    f=Form()
    # Two metal cheeks bracket the recessed centre at the mapped entrance.
    for side in (-1,1):
        for j in range(14):
            t=j/14
            u=(j+1)/14
            def cheek(q):
                return side*(4.26+2.05*q),6.12+.56*math.sin(math.pi*(q+.064))
            band(cheek(t),cheek(u),ledge-7.60,15.35,'KDrum',.26)
            x,y=cheek(t)
            strip(x,y+.142,ledge-7.6,.028,.045,15.35,'KAlloy')
        strip(side*6.37,6.05,ledge-7.60,.266,.67,15.35,'KFin')
    def bow(x):
        return 5.20-.026*x*x
    for j in range(12):
        x=-4.32+.72*j
        u=x+.72
        for r in range(5):
            z=ledge-15.3+r*5.10
            k=rng.choice(['KSky','KBlue']) if r>=3 else rng.choice(['KBlue','KPane','KPane'])
            h=min(5.10,crown+.32-z)
            band((x,bow(x)),(u,bow(u)),z+h*.5,h,k,.125)
            for dz in [.07,2.56,4.79]:
                if dz>h: continue
                band((x,bow(x)+.1),(u,bow(u)+.1),z+dz,.085,'KAlloy')
        strip(x,bow(x)+.15,(ledge-15.3+crown+.32)*.5,.069,.179,crown+.32-ledge+15.3,'KFin')
    # Cover the existing stepped central shell. Fanlight ribs converge at
    # the clerestory springing, following the UBC Library front elevation.
    for side in (-1,1):
        for j in range(5):
            x=side*(4.3+(.5+j)*.75)
            strip(x,.55,(crown+upper)*.5,.75,.25,crown-upper,'KBlue')
            strip(x+.34,.773,(crown+upper)*.5,.083,.31,crown-upper,'KFin')
    def roof(x):
        return crown+1.04-3.67*(x/8.45)**2
    for j in range(32):
        x=-8.48+.53*j
        u=x+.53
        z=roof(x)
        z2=roof(u)
        # Blunt barrel vault and projecting outer edge.
        for y in [.82,5.49]:
            f.add([point(x,y,upper-.35),point(u,y,upper-.35),point(u,y,z2),point(x,y,z)],
                  [(0,1,2,3)],'KSky' if j%3 else 'KBlue')
        f.add([point(x,.4,z),point(x,5.88,z),point(u,5.88,z2),point(u,.4,z2)],[(0,1,2,3)],'KCap')
        f.stem(point(x,5.9,z),point(u,5.9,z2),.139,.139,'KCap')
        f.stem(point(x,5.78,z-.31),point(u,5.78,z2-.31),.058,.058,'KDrum')
        f.stem(point(x,5.61,upper-.4),point(x,5.61,z),.044,.044,'KFin')
        if not j%2:
            f.stem(point(x,5.95,z),point(x,.31,z),.066,.066,'KAlloy')
            f.stem(point(x*.54,5.65,upper-.51),point(x,5.70,z-.3),.079,.079,'KCap')
    publish('Glazed atrium and radial skylight')
    f=Form()
    z0=ledge-15.29
    def apron(x):
        return 3.25+max(0,17-abs(x))**2*.023
    for side,end in [(-1,35.54),(1,30.48)]:
        for j in range(28):
            x=side*(5.27+(end-5.27)*j/28)
            u=side*(5.27+(end-5.27)*(j+1)/28)
            a,b=apron(x),apron(u)
            band((x,a),(u,b),z0-3.74,4.54,'KRubble',.39)
            band((x,a),(u,b),z0-.92,1.24,'KPane',.35)
            band((x,a+.21),(u,b+.21),z0-1.54,.119,'KCap',.39)
            band((x,a),(u,b),z0-.23,.47,'KSill',1.4)
            strip(x,a+.21,z0-.91,.101,.18,1.22,'KCap')
    for j in range(-5,6):
        strip(j,5.86,z0-2.51,.95,.12,4.97,'KRecess')
        strip(j,6.,z0-2.91,.858,.111,3.61,'KPane')
        strip(j-.5,6.,z0-2.91,.064,.13,3.61,'KAlloy')
    strip(0,6.355,z0-.45,11.24,4.01,.31,'KAlloy')
    strip(0,8.37,z0-.47,11.28,.092,.22,'KCap')
    publish('Entrance canopy and garden plinth')
    report=dict(meshes=len(col.objects),uid=lib['uid'],front_bays=16,peak_m=round(roof(0),3))
    print('Koerner',report,flush=True)
    return report
