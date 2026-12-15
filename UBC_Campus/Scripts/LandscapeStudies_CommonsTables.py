"""University Commons, two movable picnic tables south of the v023 row."""
import bpy
from mathutils import Matrix, Vector
import Garden_Materials as gm
from LandscapeStudies_Community import Garden, SCANS, UP, ZINC, IRON, ALLOY
from Maquette import Form

MODULE = "CommonsTables"
VIEWS = ("CommonsPicnic", "CommonsBenches")
# Preserve the western singleton and pair the two eastern tables with these.
PLACES = ((144.890, -149.075, -.070), (148.720, -148.693, .087))
AGED = "Science | Aged seat"
GREY = "Science | Silvered slat"
BLEACHED = "Piper | Bleached cedar"
SPAN = 2.047
RAILS = (-.667, .667)


def board(form, point, v, h, width, depth, finish):
    """Ease the four long arrises and pin each plank to both transverse rails."""
    w, t, bevel = width*.5, depth*.5, .0045
    section = ((-w+bevel,-t), (w-bevel,-t), (w,-t+bevel), (w,t-bevel),
               (w-bevel,t), (-w+bevel,t), (-w,t-bevel), (-w,-t+bevel))
    verts = [point(end, v+dv, h+dh) for end in (-SPAN*.5, SPAN*.5)
             for dv,dh in section]
    sides = [(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]
    form.add(verts, [tuple(reversed(range(8))),tuple(range(8,16))]+sides, finish)
    for u in RAILS:
        bolt = point(u,v,h+t)
        form.stem(bolt-UP*.001,bolt+UP*.0016,.0115,.0115,ZINC,10)
        form.stem(bolt+UP*.0016,bolt+UP*.0048,.007,.0059,ALLOY,6)


def picnic(site, index, x, y, angle):
    base = site.pt(x,y,.012)
    rotation = Matrix.Rotation(angle,3,'Z')
    def point(u,v,h):
        return base + rotation @ Vector((u,v,h))

    form = Form()
    # The open joints and galvanized tube A frames match the adjacent tables.
    tops = (AGED, GREY, AGED, BLEACHED, GREY)
    for j in range(5):
        board(form,point,(j-2)*.152,.761,.146,.055,tops[(j+index)%5])
    for sign in (-1,1):
        board(form,point,sign*.641,.443,.137,.052,GREY)
        board(form,point,sign*.785,.443,.137,.052,AGED)
    form.box(point(0,0,.709),(1.266,.054,.050),IRON,rotation)
    for u in RAILS:
        form.box(point(u,0,.701),(.071,.721,.066),IRON,rotation)
        form.box(point(u,0,.379),(.079,1.701,.079),IRON,rotation)
        for sign in (-1,1):
            toe = point(u,sign*.631,0)
            # Each shoe meets the local grade. The timber stays level.
            foot = site.pt(toe.x,toe.y,.010)
            form.stem(foot-UP*.021,foot+UP*.004,.044,.041,IRON,10)
            form.stem(foot,point(u,sign*.17,.710),.032,.032,ZINC,12)
            # Round through-bolt visible on the outer face of the seat bearer.
            out = -1 if u<0 else 1
            form.stem(point(u+out*.038,sign*.391,.379),
                      point(u+out*.046,sign*.391,.379),.013,.010,ALLOY,8)
        form.stem(point(u,0,.392),point(u*.37,0,.691),.019,.019,ZINC,10)
    site.put("Timber picnic %d" % index,form)

    # One oriented proxy per complete table, including its two fixed benches.
    ob = bpy.data.objects.new("Commons picnic | Footprint %d" % index,None)
    site.col.objects.link(ob)
    ob.parent = site.frame
    ob.location = point(0.,0.,.391)
    ob.rotation_euler = rotation.to_euler()
    ob.empty_display_size = .037
    ob["collider"] = "box"
    ob["size_m"] = [SPAN,1.707,.806]


def build(scene):
    site = Garden(scene,"638 | University Commons · Picnic tables",MODULE,"Commons picnic",
                  "UBCV 692. UBC Studios June 2022, CIHM0ogKEICAgICOh8-iFA.")
    for key,scale in ((AGED,1.98),(GREY,2.35),(BLEACHED,2.35)):
        gm.materials[key] = bpy.data.materials[key]
        gm.meters[key] = scale
    for i,place in enumerate(PLACES,1):
        picnic(site,i,*place)
    site.view(VIEWS[0],(141.31,-149.59),(149.02,-148.23,.813),23.8)
    site.view(VIEWS[1],(151.58,-151.51),(147.98,-148.25,.610),28.4)
    return dict(cameras=list(VIEWS),picnic_tables=2,attached_benches=4,
                planks=18,colliders=2)
