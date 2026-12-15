"""Iona Drive. VST, Chapel of the Epiphany and St Andrew’s Hall. Pending user testing."""
from math import atan2, hypot, pi
from random import Random

import bpy
from mathutils import Matrix, Vector
import numpy as np

from Campus_Access import Grade, camera, group
import Garden_Materials as gm
from Maquette import Form

MODULE = "TheologyHall"
VIEWS = ("TheologyFront", "EpiphanyFront", "AndrewsFront")
UIDS = ("VBL10302", "VBL10392", "VBL10114")
TAG = "THEO | "
CAST = "Architecture/concrete_wall_007_base.jpg"
GRIT = "Ground/gravel_concrete_02_Diffuse.jpg"
WOOD = "Architecture/fine_grained_wood_base.jpg"
SCANS = {TAG+k:(CAST,v) for k,v in {
    "Board mark":[1.191,1.167,1.103], "Limestone":[1.461,1.374,1.206],
    "Pale return":[1.613,1.574,1.441], "Exposed edge":[.815,.807,.767],
    "Plinth":[.632,.669,.655], "Roof":[.354,.391,.426]}.items()}
SCANS.update({TAG+"Deck":(GRIT,[1.025,.946,.886]), TAG+"Washed":(GRIT,[.782,.778,.739]),
              TAG+"Ash":(WOOD,[1.35,.907,.52])})


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    world = frame.matrix_world.copy()
    tin = Grade(scene)
    col = group(scene,"284 | Chancellor Place · School of Theology",MODULE)
    col["source_uids"] = ", ".join(UIDS)
    col["sources"] = "UBC VST/CHPL/STH, pins 785, 138, 444, 335. Somerville and St Andrew’s plans, public photographs and HRDEM."
    col["status"] = "Pending user testing"
    rng = Random(10302)

    def g(x,y):
        return tin(*(world @ Vector((x,y,0))).xy)

    def use(name,tile=1.):
        key = "theo_"+name
        gm.materials[key] = bpy.data.materials[name]
        gm.meters[key] = tile
        return key

    def scan(label):
        image,rgb = SCANS[label]
        original,tile = {CAST:("Coping",2.523),GRIT:("Grit",2.4),WOOD:("Cedar",1.65)}[image]
        mat = bpy.data.materials["Garden | "+original].copy()
        mat.name = label
        mat["metres_per_tile"] = tile
        node = next(n for n in mat.node_tree.nodes if n.type=="MIX_RGB" and
                    n.blend_type=="MULTIPLY" and not n.inputs[2].is_linked)
        node.inputs[2].default_value = (*rgb,1.)
        return use(label,tile)

    def solid(name,x,y,z,w,d,h):
        ob = bpy.data.objects.new(TAG+name,None)
        col.objects.link(ob)
        ob.location = (x,y,z)
        ob.parent = frame
        ob.empty_display_size = .03
        ob["collider"] = "box"
        ob["size_m"] = [w,d,h]

    cast,cream,pale,edge,base,membrane,deck,grit,ash = map(scan,SCANS)
    glass = [use("Street | Reflected daylight "+str(i)) for i in range(5)]
    steel,zinc,black,white,soil = map(use,("Garden | Pewter","Garden | Aluminium",
                                         "Street | Black gasket","Barber | Opal","Garden | Earth"))
    def paint(label,rgb,rough,metal):
        key = "theo_"+label
        gm.basic(key,rgb,rough,metal,TAG+label)
        return key

    iron = paint("Iron",(.038,.042,.048),.337,.517)
    cap = paint("Gravel",(.205,.217,.221),.711,.0)
    warm = paint("Stained boards",(.274,.143,.063),.643,.001)
    panel = paint("Frosted",(.358,.456,.457),.296,.363)
    foliage = [paint("Plant "+str(i),color,.612,.0) for i,color in enumerate(
        ((.066,.114,.034),(.113,.151,.056),(.154,.208,.068)))]
    core,cladding,trim,panes,doors,rail,roof,terrace,plants = [Form() for _ in range(9)]
    count = dict(doors=0,lights=0,bays=0,posts=0)
    def block(form,x0,x1,y0,y1,z0,z1,key,hit=None):
        args = ((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5), (x1-x0,y1-y0,z1-z0)
        form.box(*args,key)
        if hit:solid(hit,*args[0],*args[1])

    def face(x,y,angle):
        rot = Matrix.Rotation(angle,3,"Z")
        def box(form,u,d,z,w,t,h,key):
            p = Vector((x,y,z))+rot @ Vector((u,-d,0.))
            form.box(p,(w,t,h),key,rot)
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

    # Somerville House. The central wall sits behind two framed returns.
    # Setback and canopy depth are secondary photo dimensions.
    z=g(316.721,208.128)+.282
    ax=208.128
    block(core,318.621,337.664,186.824,229.271,z-3.448,z+9.564,pale,"Somerville House")
    for a,c in ((186.786,193.185),(223.106,229.311)):
        block(core,316.762,318.662,a,c,z-3.345,z+9.596,pale,"West return")
        b=face(316.762,(a+c)*.5,-pi/2)
        for i in range(3):
            light(b,0,z+.511+i*3.004,3.37,1.702,3)
            if i:
                b(cladding,0,.035,z-.125+i*3.004,3.396,.118,1.121,ash)
        for s in (-1.,1.):
            b(trim,s*2.647,.168,z+4.912,.181,.381,9.302,edge)
            b(trim,s*2.647,.208,z+9.587,.257,.463,.089,zinc)
        b(rail,0,.017,z+10.102,c-a-.207,.072,.998,panel)
        for k in range(6):
            b(rail,((k/5)-.5)*(c-a-.207),.026,z+10.081,.067,.099,1.162,steel)
        b(rail,0,.031,z+10.671,c-a,.1,.061,zinc)
        b=face(317.747,c if c<ax else a,pi if c<ax else 0)
        for i in range(3):
            light(b,0,z+.527+i*3.004,1.323,1.635,2)
    b=face(318.621,ax,-pi/2)
    for j in range(10):
        u=(j-4.5)*2.969
        for i in range(3):
            if i<2 and j in (4,5):
                continue
            light(b,u,z+.514+3.004*i,1.938,1.562)
            if i and j not in (4,5):
                b(cladding,u,.042,z-.183+i*3.004,1.971,.119,1.285,ash)
                for dy in range(5):
                    b(trim,u,.11,z-.694+i*3.004+dy*.244,1.947,.026,.018,warm)
    b(doors,0,.133,z+3.,5.97,.366,6.059,black)
    for i in (-1,1):
        b(doors,3.096*i,.437,z+3.134,.325,.945,6.323,ash)
        light(b,2.025*i,z+.185,1.704,2.868,2,d=.312)
    b(doors,0,.476,z+6.16,6.519,1.041,.261,ash)
    light(b,0,z+3.204,5.777,2.728,6,d=.312)
    portal(face(318.214,ax,-pi/2),0,z)
    block(core,318.799,336.943,187.686,228.532,z+9.533,z+12.494,edge)
    for x,a in ((318.799,-pi/2),(336.943,pi/2)):
        for j in range(14):
            light(face(x,ax,a),(j-6.5)*2.863,z+9.704,2.711,2.512,3)
    for a,x,y,n,pitch in ((0.,328.002,186.824,5,3.581),(pi,328.002,229.271,5,3.581),
                           (pi/2,337.664,208.064,12,3.417)):
        for j in range(n):
            for i in range(3):
                light(face(x,y,a),(j-(n-1)*.5)*pitch,z+.76+3.01*i,1.998,1.503)
    for y in (ax-11.576,ax-5.963,ax+5.963,ax+11.576):
        for d in (-.195,.195):
            rail.stem((315.013,y+d,z),(315.679,y+d,z+12.54),.195,.195,ash,4)
        rail.stem((315.013,y,z),(315.679,y,z+12.54),.164,.164,iron,4)
        block(terrace,314.667,315.461,y-.52,y+.52,z-.317,z+.292,edge)
    block(roof,313.489,338.227,185.792,230.319,z+12.403,z+12.618,ash)
    block(roof,313.364,338.284,185.684,230.391,z+12.597,z+12.824,membrane)
    block(roof,313.301,313.524,185.641,230.419,z+12.737,z+12.921,zinc)
    for i in range(18):
        block(roof,313.607+i*.27,313.653+i*.27,185.851,230.221,z+12.35,z+12.416,warm)
    block(roof,326.788,333.124,202.498,212.421,z+12.811,z+14.461,edge)
    block(roof,326.627,333.263,202.357,212.583,z+14.448,z+14.621,steel)
    # Walkable terrace, lowered at the flanking ramp and centre stair.
    block(terrace,314.373,318.7,193.213,222.957,z-1.34,z,deck)
    for s in (-1,1):
        guard((314.341,ax+s*2.133,z),(314.341,ax+s*14.593,z))
        y= ax+s*13.211
        low=g(313.428,y)+.059
        for j in range(26):
            a=(j+.5)/26
            k=ax+s*(2.056+11.183*a)
            block(terrace,312.376,314.397,k-.218,k+.218,z-2.516,z+(low-z)*a,deck)
        guard((312.458,ax+s*2.064,z),(312.458,y,low))
        guard((312.466,ax+s*2.084,z),(314.362,ax+s*2.084,z))
    bottom=g(312.31,ax)+.026
    n=max(2,round((z-bottom)/.153))
    for i in range(n):
        block(terrace,314.381-.338*(i+1),314.396-.338*i,ax-2.034,ax+2.034,
              bottom-1.632,z+(bottom-z)*i/n,deck)
    for i in range(85):
        y=ax+rng.choice((-1.,1.))*rng.uniform(4.1,11.814)
        x=rng.uniform(311.073,311.632)
        size=rng.uniform(.28,.61)
        plants.crown((x,y,g(x,y)+size*.671),(size,size*.843,size*.814),rng.choice(foliage),rng,1)

    # Epiphany. Extend the cedar roof down to the lower eaves, retaining
    # the clear opening below the south walk and the west vestry.
    z=g(311.193,363.071)+.062
    block(core,298.074,323.614,365.563,376.157,z-2.362,z+5.127,pale,"Nave")
    block(core,294.857,302.603,360.914,365.613,z-2.135,z+3.42,cream,"West lobby")
    block(core,293.354,302.607,355.707,360.847,z-2.135,z+3.13,pale,"West return")
    # Separate outer and inner faces allow a visible eave from below.
    for a,c,d,f in ((364.232,370.847,3.994,10.875),(370.847,377.263,10.875,4.011)):
        for i in range(26):
            def pt(j,x,drop=0.):
                return (x,a+(c-a)*j/26,z+d+(f-d)*j/26-drop)
            p=[pt(i,297.471),pt(i,324.252),pt(i+1,324.252),pt(i+1,297.471),
               pt(i,297.471,.168),pt(i,324.252,.168),pt(i+1,324.252,.168),pt(i+1,297.471,.168)]
            roof.add(p,[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2),(0,4,5,1),(2,6,7,3)],warm)
            roof.stem(pt(i,297.483),pt(i,324.249),.017,.017,ash,5)
    block(roof,297.466,324.281,370.569,371.125,z+10.719,z+10.992,warm)
    for x,sgn in ((298.074,-1.),(323.614,1.)):
        roof.add([(x,y,z+h) for y,h in ((365.348,4.935),(376.18,4.935),(370.847,10.857))],
                 [(0,1,2) if sgn>0 else (0,2,1)],ash)
        b=face(x,370.847,sgn*pi/2)
        for j in range(11):
            light(b,(j-5)*.857,z+.378,.714,7.64-abs(j-5)*.778,1,d=.032)
    for y,a in ((365.563,0.),(376.157,pi)):
        b=face(310.846,y,a)
        for j in range(7):
            if a==0 and j in (0,3):
                continue
            light(b,(j-3)*3.564,z+.092,2.523,3.335,3)
            b(trim,(j-3)*3.564,.193,z+1.83,.096,.361,3.681,ash)
    block(core,308.472,313.804,363.116,365.602,z-1.883,z+3.718,iron,"Glazed foyer")
    b=face(311.193,363.116,0.)
    portal(b,0,z)
    for j in (-1.,1.):
        light(b,j*1.818,z+.075,1.244,3.018,1)
    block(roof,294.375,324.075,359.694,365.663,z+3.498,z+3.664,ash)
    block(roof,294.24,324.189,359.614,365.751,z+3.651,z+3.782,membrane)
    for x in (298.612,302.776,305.789,308.885,311.859,315.111,318.212,321.461,323.623):
        block(rail,x-.089,x+.089,360.172,360.355,z-.378,z+3.504,warm)
        block(rail,x-.096,x+.096,360.158,360.367,z-.214,z+.244,iron)
    for j in range(7):
        x=316.929+j*.862
        block(trim,x-.068,x+.068,362.939,365.653,z+.049,z+3.497,ash)
    # GIS wraps the low cloister, including the walk inside the perimeter.
    block(roof,299.662,323.644,352.19,354.713,z+2.917,z+3.102,membrane)
    block(roof,321.433,323.64,354.707,359.818,z+2.917,z+3.102,membrane)
    for i in range(9):
        x=299.864+i*2.938
        block(trim,x-.091,x+.091,352.373,352.55,z-.433,z+2.938,warm)
    block(core,299.677,303.09,352.873,355.794,z-1.797,z+2.922,cream,"South vestibule")
    portal(face(301.428,352.873,0),0,g(301.428,352.766)+.079,1.801)
    # Low central planting and small path lamps, keeping both surveyed
    # entrances accessible. The garden is open between the two walks.
    for x0,y0,w,d in ((305.136,355.136,3.405,3.866),(314.357,355.172,5.392,3.728)):
        for j in range(57):
            x=x0+rng.random()*w
            y=y0+rng.random()*d
            h=rng.uniform(.168,.371)
            plants.crown((x,y,g(x,y)+h*.493),(h*1.07,h*.952,h),rng.choice(foliage),rng,1)
    for x,y in ((309.156,355.362),(313.061,358.723)):
        h=g(x,y)
        rail.stem((x,y,h-.061),(x,y,h+.879),.066,.066,iron,10)
        rail.stem((x,y,h+.806),(x,y,h+.89),.075,.075,white,10)
        rail.stem((x,y,h+.889),(x,y,h+.956),.089,.064,iron,10)

    # St Andrew's Hall. Three separate residence ridges and the short
    # admin wing. Shallow cross gables are integral to the repeating bays.
    z=g(287.858,226.165)+.057
    def gable(x,y,yaw,length,depth,foot,rise,mat,over=.43):
        r=Matrix.Rotation(yaw,3,"Z")
        def p(u,v,h):
            return Vector((x,y,foot))+r @ Vector((u,v,h))
        a=length*.5
        c=depth*.5
        for s in (-1.,1.):
            u=s*a
            roof.add([p(u,-c,0),p(u,c,0),p(u,0,rise)],[(0,1,2) if s>0 else (0,2,1)],mat)
            for t in (-1.,1.):
                roof.stem(p(u+s*over,0,rise),p(u+s*over,t*(c+over),-.129),.115,.115,pale,4)
            pts=[p(-a-over,0,rise),p(a+over,0,rise),p(a+over,s*(c+over),-.129),p(-a-over,s*(c+over),-.129)]
            pts += [t+Vector((0,0,-.142)) for t in pts]
            faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(2,6,7,3),(0,3,7,4),(1,5,6,2)]
            roof.add(pts,faces if s>0 else [f[::-1] for f in faces],membrane)
            roof.stem(pts[2],pts[3],.139,.139,steel,7)
    block(core,271.51,288.00,249.844,265.969,z-2.152,96.512,pale,"Ross House")
    block(core,271.438,285.177,265.943,275.228,z-2.152,96.524,pale,"North return")
    block(core,274.69,282.029,275.185,277.859,z-2.152,96.528,cream,"Iona end")
    block(core,277.704,288.021,227.762,249.891,z-2.384,96.512,cast,"McLean Block")
    block(core,261.617,277.769,223.408,245.682,z-2.444,91.72,cast,"West offices")
    block(core,277.642,287.859,224.407,227.791,z-2.126,95.991,edge,"Portico")
    block(roof,261.276,277.964,223.134,245.941,91.655,92.038,membrane)
    gable(279.745,263.788,pi/2,27.915,16.532,96.488,5.162,pale)
    gable(282.822,237.178,pi/2,25.541,10.511,96.478,4.256,cream)
    b=face(287.859,226.165,pi/2)
    portal(b,0,z)
    b(roof,0,1.197,z+3.271,4.819,2.677,.283,steel)
    b(trim,0,1.166,z+3.091,4.691,2.584,.13,ash)
    for i in (-1,1):
        b(trim,i*1.929,2.123,z+1.441,.204,.204,3.351,ash)
        b(trim,i*1.929,2.123,z+.16,.389,.389,.457,cast)
    for i in range(3):
        light(b,0,z+3.672+i*2.478,2.772,2.062,3)
    for x,y,a,n in ((261.617,234.4,-pi/2,6),(269.693,223.408,0.,4),(269.695,245.682,pi,4)):
        for j in range(n):
            for k in range(2):
                light(face(x,y,a),(j-(n-1)*.5)*3.393,z+.468+2.884*k,2.285,1.756,3)
    block(core,273.553,287.63,183.283,220.871,z-2.447,97.012,pale,"Block B north")
    block(core,271.958,286.04,165.397,183.31,z-2.723,97.011,pale,"Block B south")
    block(core,276.745,285.868,162.278,165.452,z-2.635,97.038,cast,"Block B end")
    block(core,228.391,266.02,162.484,176.957,z-2.325,96.874,pale,"Lennox House")
    block(core,219.845,229.126,164.66,178.354,z-2.325,96.908,cream,"Lennox west")
    block(core,218.763,219.923,167.848,175.223,z-2.15,96.897,cast,"Stair end")
    gable(280.432,191.633,pi/2,58.672,15.227,96.951,5.249,cream)
    gable(242.339,170.11,0.,47.26,15.328,96.855,5.018,pale)
    for x0,x1,y0,y1 in ((265.821,272.177,167.898,171.832),(279.248,284.395,220.65,224.476)):
        block(roof,x0,x1,y0,y1,z+3.258,z+3.571,membrane)
        for a in (x0+.34,x1-.34):
            for c in (y0+.29,y1-.29):
                block(trim,a-.085,a+.085,c-.085,c+.085,z-.774,z+3.258,steel)

    def projection(x,y,angle,width,foot):
        b=face(x,y,angle)
        r=Matrix.Rotation(angle,3,"Z")
        b(cladding,0,-.643,(foot+z-1.789)*.5,width,1.286,foot-z+1.789,cream)
        q=Vector((x,y,0))+r @ Vector((0,.61,0))
        solid("Projecting bay",q.x,q.y,(foot+z-1.81)*.5,
              width if angle in (0.,pi) else 1.213,
              1.213 if angle in (0.,pi) else width,foot-z+1.81)
        q=Vector((x,y,0))+r @ Vector((0,1.776,0))
        gable(q.x,q.y,angle+pi/2,3.553,width,foot,2.578,cream,.294)
        for i in range(4):
            base_z=foot-11.595+i*2.889
            for s in (-1.,1.):
                light(b,s*width*.251,base_z+.563,2.524 if i<3 else 2.143,1.76 if i<3 else 1.58,3,pale)
                b(trim,s*(width*.5-.136),.063,base_z+1.418,.271,.238,2.895,cast)
            b(trim,0,.137,base_z+.158,width+.138,.315,.166,pale)
        b(trim,0,.141,foot+.803,.873,.171,1.037,edge)
        for i in range(8):
            b(trim,0,.235,foot+.428+i*.106,.757,.113,.039,steel)

    for y,w in ((232.288,8.941),(244.363,6.983),(257.091,7.752)):
        projection(288.974,y,pi/2,w,96.48)
    for y in (189.857,202.012,214.267):
        projection(288.505,y,pi/2,7.825,96.982)
        projection(272.647,y,-pi/2,7.833,96.987)
    projection(287.13,174.876,pi/2,8.155,96.99)
    projection(270.951,174.848,-pi/2,8.162,96.99)
    for x in (235.161,247.569,259.682):
        projection(x,161.647,0.,7.761,96.839)
        projection(x,177.877,pi,7.669,96.855)
    # Smaller stair lights and end returns.
    for x,y,a,n in ((285.177,270.475,pi/2,2),(271.438,262.489,-pi/2,6),
                    (278.38,277.859,pi,2),(281.193,162.278,0.,2),
                    (218.763,171.539,-pi/2,2),(224.414,164.66,0.,2),(224.414,178.354,pi,2)):
        b=face(x,y,a)
        for i in range(4):
            for j in range(n):
                light(b,(j-(n-1)*.5)*3.772,85.372+i*2.857,1.897,1.742,2,pale)
    for x,ys,a in ((287.63,[184.762,195.972,208.134,219.456],pi/2),
                   (273.553,[184.762,195.972,208.134,219.456],-pi/2),
                   (288.012,[238.785,251.088,263.399],pi/2)):
        for y in ys:
            b=face(x,y,a)
            for i in range(4):
                light(b,0,85.934+i*2.742,1.344,1.625,2,steel)
    for x in (229.861,241.239,253.692,264.597):
        for y,a in ((162.484,0.),(176.957,pi)):
            b=face(x,y,a)
            for i in range(4):
                light(b,0,85.862+i*2.755,1.462,1.626,2,steel)
    for x,y,aim,lens,key in ((293.465,207.885,(317.456,208.128,93.621),17.695,VIEWS[0]),
                             (311.002,348.62,(311.127,365.611,84.717),17.382,VIEWS[1]),
                             (303.727,222.419,(287.825,226.045,91.244),19.039,VIEWS[2])):
        camera(col,key,(x,y,g(x,y)+1.64),aim,lens).parent=frame
    for label,form,bevel in (("Masonry",core,.005),("Returns",cladding,.004),
            ("Casements",trim,0.),("Glass",panes,0.),("Entrance sets",doors,.004),
            ("Rails and supports",rail,0.),("Shingles and eaves",roof,0.),
            ("West terrace",terrace,0.),("Groundcover",plants,0.)):
        ob=gm.asset(col,TAG+label,form,bevel,np.mean(form.v,axis=0))
        ob.parent=frame
        if bevel:ob.modifiers[0].segments=2
        if form is terrace:ob["collider"]="mesh"
    return dict(uids=list(UIDS),cameras=list(VIEWS),meshes=sum(o.type=="MESH" for o in col.objects),
                boxes=sum(o.get("collider")=="box" for o in col.objects),trimeshes=1,**count)
