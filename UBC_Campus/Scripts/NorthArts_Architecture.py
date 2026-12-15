"""Common exterior details for NorthArts projects from v038 onward."""
from math import atan2, hypot, pi
from random import Random
from types import SimpleNamespace

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"

def surfaces(tag,warmth=1.):
    scans = {tag+k:(CAST,[v[0]*warmth,v[1],v[2]/warmth]) for k,v in {
        "Board mark":[1.191,1.167,1.103], "Limestone":[1.461,1.374,1.206],
        "Pale return":[1.613,1.574,1.441], "Exposed edge":[.815,.807,.767],
        "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
    scans.update({tag+"Deck":(GRIT,[1.025,.946,.886]),tag+"Washed":(GRIT,[.782,.778,.739]),
                  tag+"Ash":(WOOD,[1.35,.907,.52])})
    return scans


def assembly(scene,tag,module,title,sources,uids,scans,residential=False):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,title,module)
    col["source_uids"] = ", ".join(uids)
    col["sources"] = sources
    col["status"] = "Pending user testing"
    if residential:
        col["residential_windows"] = True
    prefix = module.lower()+"_"
    rng = Random(int(uids[0][3:]))

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = prefix+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        image,rgb = scans[label]
        original,tile = {CAST:("Coping",2.523),GRIT:("Grit",2.4),WOOD:("Cedar",1.65)}[image]
        mat = bpy.data.materials["Garden | "+original].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    cast,cream,pale,edge,base,membrane,deck,grit,ash = map(scan,scans)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,white,soil = map(use,("Garden | Pewter","Garden | Aluminium",
                                         "Street | Black gasket","Barber | Opal","Garden | Earth"))
    def paint(label,rgb,rough,metal):
        key = prefix+label
        gm.basic(key,rgb,rough,metal,tag+label)
        return key

    iron = paint("Iron",(.038,.042,.048),.337,.517)
    cap = paint("Gravel",(.205,.217,.221),.711,.0)
    warm = paint("Stained boards",(.274,.143,.063),.643,.001)
    panel = paint("Frosted",(.358,.456,.457),.296,.363)
    foliage = [paint("Plant "+str(i),color,.612,.0) for i,color in enumerate(
        ((.066,.114,.034),(.113,.151,.056),(.154,.208,.068)))]
    core,cladding,trim,panes,doors,rail,roof,terrace,plants = [Form() for _ in range(9)]
    count = dict(doors=0,lights=0,bays=0,posts=0)
    def block(form,x0,x1,y0,y1,z0,z1,key):
        args = ((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5), (x1-x0,y1-y0,z1-z0)
        form.box(*args,key)


    def face(x,y,angle):
        rot = Matrix.Rotation(angle,3,"Z")
        def box(form,u,d,z,w,t,h,key):
            p = Vector((x,y,z))+rot @ Vector((u,-d,0.))
            form.box(p,(w,t,h),key,rot)
        box.point=lambda u,d,z: Vector((x,y,z))+rot @ Vector((u,-d,0.))
        return box

    def portal(b,u,z,w=1.992,n=2):
        b(doors,u,.039,z+1.465,w+.148,.186,2.925,black)
        b(doors,u,.143,z+2.588,w-.045,.033,.54,rng.choice(glass))
        for i in range(n):
            v = u+w*((i+.5)/n-.5)
            b(doors,v,.145,z+1.203,w/n-.114,.047,2.014,glass[3])
            b(doors,v,.163,z+.142,w/n-.047,.098,.216,steel)
            b(doors,v,.185,z+.109,w/n-.088,.081,.112,zinc)
            a = v+(1 if i==0 else -1)*(w/n*.5-.136)
            for h in (.876,1.287):
                b(doors,a,.236,z+h,.031,.137,.031,zinc)
            b(doors,a,.291,z+1.081,.032,.04,.468,zinc)
            b(doors,v,.184,z+2.165,.265,.076,.094,zinc)
        for i in range(n+1):
            b(doors,u+w*(i/n-.5),.174,z+1.457,.085,.128,2.883,steel)
        for h in (.024,2.263,2.898):
            b(doors,u,.173,z+h,w+.091,.129,.074,steel)
        b(doors,u,.217,z+.021,w+.184,.204,.048,zinc)
        count["doors"] += 1


    def light(b,u,z,w,h=1.524,n=2,key=iron,d=.07):
        b(trim,u,d,z+h*.5,w+.09,.15,h+.098,black)
        for j in range(n):
            v=u+((j+.5)/n-.5)*w
            b(panes,v,d+.083,z+h*.5,w/n-.063,.041,h-.067,rng.choice(glass))
            if rng.random()<.176:
                b(panes,v,d+.108,z+h*.824,w/n-.082,.011,h*.239,panel)
        for j in range(n+1):
            b(trim,u+(j/n-.5)*w,d+.128,z+h*.5,.062,.072,h+.072,key)
        for c in (0.,h,h*.697):
            b(trim,u,d+.112,z+c,w+.089,.083,.058 if c==h else .042,key)
        b(trim,u,d+.102,z-.061,w+.189,.253,.093,zinc)
        count["lights"]+=n
        count["bays"]+=1

    def guard(p,q,h=.951):
        x,y,z=p
        u,v,w=q
        n=max(1,round(hypot(u-x,v-y)/1.338))
        for i in range(n+1):
            a=x+(u-x)*i/n
            c=y+(v-y)*i/n
            k=z+(w-z)*i/n
            rail.stem((a,c,k-.06),(a,c,k+h),.025,.025,steel,8)
            rail.stem((a,c,k-.023),(a,c,k+.055),.077,.077,zinc,8)
            count["posts"]+=1
        for value in (h*.5,h):
            rail.stem((x,y,z+value),(u,v,w+value),.032,.032,zinc,9)


    def run(x1,y1,x2,y2):
        """Counterclockwise perimeter edge. Returned plane has positive outward depth."""
        return face((x1+x2)*.5,(y1+y2)*.5,atan2(y2-y1,x2-x1)),hypot(x2-x1,y2-y1)

    def prism(form,pts,z0,z1,key):
        # Convex CCW footprints, paired end caps.
        n=len(pts)
        form.add([(x,y,z) for z in (z0,z1) for x,y in pts],
                 [tuple(reversed(range(n))),tuple(range(n,2*n))]+
                 [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],key)

    def hip(x,y,a,length,width,foot,rise,over=.49,mat=membrane):
        r=Matrix.Rotation(a,3,"Z")
        def p(u,v,h):
            return Vector((x,y,foot))+r @ Vector((u,v,h))
        # U axis follows the longer direction. Keep a narrow ridge on square pavilions.
        w=length*.5+over
        d=width*.5+over
        t=max(w-d,.137)
        q=[p(-w,-d,0),p(w,-d,0),p(w,d,0),p(-w,d,0),p(-t,0,rise),p(t,0,rise)]
        roof.add(q,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],mat)
        roof.box(p(0,0,-.077),(2*w,2*d,.162),mat,r)
        for i in range(4):
            roof.stem(q[i],q[4+(i in (1,2))],.061,.061,steel,6)
            roof.stem(q[i],q[(i+1)%4],.073,.073,steel,7)
        roof.stem(q[4],q[5],.084,.084,steel,7)
        for i in range(1,max(2,round(length/.529))):
            u=-w+i*(2*w)/max(2,round(length/.529))
            f=max(0.,(abs(u)-t)/(w-t))
            for s in (-1,1):
                roof.stem(p(u,s*d,0),p(u,s*d*f,rise*(1-f)),.018,.018,steel,5)

    def plant(x,y,w,d,n,low=.184,high=.507):
        for j in range(n):
            a=x+(rng.random()-.5)*w
            c=y+(rng.random()-.5)*d
            h=rng.uniform(low,high)
            plants.crown((a,c,g(a,c)+h*.51),(h*1.096,h*.93,h),rng.choice(foliage),rng,1)

    def publish(views):
        for key,x,y,aim,lens in views:
            camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent=frame
        n=0
        for label,form,bevel in (("Masonry",core,0.),("Returns",cladding,.004),
                ("Casements",trim,0.),("Glass",panes,0.),("Entrance sets",doors,.004),
                ("Rails and supports",rail,0.),("Roof",roof,0.),
                ("Landings",terrace,0.),("Groundcover",plants,0.)):
            if not form.v:
                continue
            ob=gm.asset(col,tag+label,form,bevel,np.mean(form.v,axis=0))
            ob.parent=frame
            if bevel:ob.modifiers[0].segments=2
            if form in (core,terrace):
                ob["collider"]="mesh"
                n+=1
        return dict(uids=list(uids),cameras=[v[0] for v in views],
                    meshes=sum(o.type=="MESH" for o in col.objects),trimeshes=n,**count)

    return SimpleNamespace(
        core=core,cladding=cladding,trim=trim,panes=panes,doors=doors,rail=rail,
        roof=roof,terrace=terrace,plants=plants,cast=cast,cream=cream,pale=pale,
        edge=edge,base=base,membrane=membrane,deck=deck,grit=grit,ash=ash,
        glass=glass,steel=steel,zinc=zinc,black=black,white=white,soil=soil,
        iron=iron,cap=cap,warm=warm,panel=panel,foliage=foliage,g=g,rng=rng,
        paint=paint,block=block,face=face,run=run,portal=portal,light=light,guard=guard,
        prism=prism,hip=hip,plant=plant,publish=publish,count=count)
