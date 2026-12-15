"""West gable detail on the existing IBLC survey shell. Units in metres."""
from math import atan2, hypot, sqrt
from random import Random

from mathutils import Matrix
from Campus_Access import camera, group
from Maquette import Form
from Exterior_Light import bind
import Garden_Materials as gm


MODULE = "BarberGable"
VIEWS = ("BarberHighWest", "BarberHighAngle")
UID = "VBL10080"
# Same sill and roof constraint as Real_Barber, only the upper storeys scale.
CY = -17.08
SZ = (85.312 + 26.87 - 87.56 - 4.9) / (27.553 - 4.9)
RADIUS = 2.07
SPRING = 13.89 + 7.36 - RADIUS * 1.14


def z(t):
    return 87.56 + 4.9 + SZ * (t - 4.9)


def head(y):
    return SPRING + sqrt(max(0., (1.15*RADIUS)**2 - (abs(y)+.15*RADIUS)**2))


def build(scene):
    frame = scene.objects["EPSG 32610 · Garden frame"]
    col = group(scene, "610 | Barber · West gable and high lights", MODULE)
    col["source_uids"] = UID
    col["sources"] = "Documentation/Research/Library_Gable.md"
    col["status"] = "Pending user testing"
    rng = Random(10080)
    lights, stops, hood = Form(), Form(), Form()
    for key, rgb, rough, metal in (
        ("came",(.041,.043,.042),.36,.57), ("putty",(.137,.128,.101),.67,.04),
        ("edge",(.325,.297,.249),.78,0.), ("drip",(.111,.101,.084),.83,0.)):
        gm.basic("gable_"+key,rgb,rough,metal,"IBLC gable | "+key)
    for i, (rgb, warm) in enumerate((
            ((.041,.055,.062),(.116,.087,.054)), ((.051,.062,.066),(.156,.118,.078)),
            ((.043,.059,.056),(.125,.105,.061)), ((.052,.055,.051),(.166,.109,.048)))):
        key = "gable_pane"+str(i)
        mat, surface = gm.basic(key,rgb,.205,.14,"IBLC high | Cast "+str(i))
        surface.inputs["Emission Color"].default_value = (*warm,1.)
        surface.inputs["Emission Strength"].default_value = 0.
        bind(surface.inputs["Emission Strength"],scene)
        surface.inputs["IOR"].default_value = 1.53

    def rail(form, x, a, b, width, depth, finish):
        y0,h0 = a
        y1,h1 = b
        z0,z1 = z(h0),z(h1)
        form.box((x,CY+(y0+y1)*.5,(z0+z1)*.5),
                 (depth,hypot(y1-y0,z1-z0)+.002,width),"gable_"+finish,
                 Matrix.Rotation(atan2(z1-z0,y1-y0),3,"X"))

    def pane(x,l,r,b,tl,tr):
        # West-facing quads, each slightly rotated in its bed. Their four
        # corners tuck behind the existing deep lead. No overlaid coplanar film.
        dx = rng.uniform(-.0014,.0014)
        lights.add([(x-dx,CY+l,z(b)), (x-dx,CY+l,z(tl)),
                    (x+dx,CY+r,z(tr)), (x+dx,CY+r,z(b))],
                   [(0,1,2,3)],"gable_pane"+str(rng.choice((0,0,1,1,2,3))))

    def light(centre,width,sill,spring,divisions,arched):
        x = 51.143 if arched else 51.149
        step = (spring-sill)/9.
        left = centre-width*.5
        for i in range(divisions):
            lo,hi = left+i*width/divisions,left+(i+1)*width/divisions
            for j in range(9):
                bottom = sill+j*step
                pane(x,lo,hi,bottom,bottom+step,bottom+step)
            if arched:
                # Match the twenty chords per half arch of the stone intrados.
                cuts = [lo]+[k*RADIUS/20 for k in range(-19,20) if lo+.0001<k*RADIUS/20<hi-.0001]+[hi]
                for a,b in zip(cuts,cuts[1:]):
                    cap0,cap1 = head(a),head(b)
                    if min(cap0,cap1)>spring+.0001:
                        pane(x,a,b,spring,cap0,cap1)
                    else:
                        pts = [(x,CY+a,z(spring)),(x,CY+b,z(spring))]
                        if cap1>cap0:
                            pts.insert(1,(x,CY+b,z(cap1)))
                        else:
                            pts.insert(1,(x,CY+a,z(cap0)))
                        lights.add(pts,[(0,1,2)],"gable_pane0")
        # Putty beds and narrow inner stops follow the two masonry transoms.
        for s in (-1,1):
            for gap,thickness,kind in ((.061,.019,"came"),(.073,.009,"putty")):
                u = centre+s*(width/2-gap)
                rail(stops,x-.047,(u,sill),(u,spring),thickness,.022,kind)
        for n in range(3):
            a,b = sill+3*n*step,sill+3*(n+1)*step
            for h in (a+.066,b-.063):
                rail(stops,x-.049,(left+.055,h),(left+width-.055,h),.017,.019,"came")
        if arched:
            for side in (-1,1):
                # A second, smaller moulding inset inside each existing cusp.
                r = width/2
                path = [(centre+side*(r-.052)*q, spring-.28*r+1.77*r*sqrt(1.-q**1.45)-.066)
                        for q in (i/12 for i in range(13))]
                for a,b in zip(path,path[1:]):
                    rail(hood,50.885,a,b,.035,.119,"edge")

    for side in (-1,1):
        for i in (-1,1):
            light(side*3.876+i*1.41/4,1.41/2,13.78,19.12,3,False)
        # Twin weathered lips on the original arched hood and a crossed
        # return below the central fork. Keep the radius of the old stone.
        path = [(side*RADIUS*k/20,head(RADIUS*k/20)) for k in range(21)]
        for a,b in zip(path,path[1:]):
            rail(hood,50.724,a,b,.027,.051,"drip")
            rail(hood,50.687,(a[0],a[1]+.068),(b[0],b[1]+.068),.059,.105,"edge")
        rail(hood,50.858,(0.,SPRING+.42),(side*.385,SPRING+.069),.087,.154,"edge")
        rail(hood,50.774,(side*3.876-.786,13.683),(side*3.876+.786,13.683),.021,.045,"drip")
    for j in range(-2,3):
        light(j*4.14/5,4.14/5,13.89,SPRING,3,True)
    for form,label,edge in ((lights,"Recessed cast sheets",0.), (stops,"Cames and bedding",0.),
                            (hood,"Limestone quirks",.003)):
        obj = gm.asset(col,"IBLC gable | "+label,form,edge,origin=(51.,CY,102.))
        obj.parent = frame
        obj["campus_code"] = "IBLC"
    # A pedestrian eye over the fountain court and a second from the southern
    # approach. Both are composition cameras, independent of the GPS metadata.
    camera(col,VIEWS[0],(11.9,-17.08,88.05),(51.,CY,103.62),84).parent=frame
    camera(col,VIEWS[1],(25.6,-25.41,88.05),(51.,CY,103.68),60).parent=frame
    return dict(uid=UID,lights=9,arched=5,cast_pieces=len(lights.f),
                sill_m=z(13.89),spring_m=z(SPRING),arch_crown_m=z(head(0.)),
                calibrated="UBC Studios 2019-07. Counts and profile only")
