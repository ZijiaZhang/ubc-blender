"""Open the two joins between the v066 split flights and the v026 aisles.

One local copy of the raked landings replaces the old visual mesh. The
eight shortened wall and coping pieces remain closed, with their existing
end faces and the original materials. The shared builder archives SOURCE.
"""
import bpy
from RecreationStudies_Additions import Addition
from RecreationStudies_Fabric import Form, Run, scan_table
from RecreationStudies_Stadium import BAY, DECK, RISE, p, xy, ring


MODULE='StadiumLinkMall'
VIEWS=('StadiumLinkNorth','StadiumLinkSouth')
SOURCE='STAD | Raked landings'
REPLACEMENT='Stadium link | Open raked landings'
SCANS={**scan_table('STAD'),**scan_table('Stadium link')}

# The lower chord and upper radial aisle are offset by about 66 mm.
LOWER=.092
UPPER=1.5*BAY
CENTRE=(LOWER+UPPER)/2
HALF=.00793
EDGE=5.5*BAY+.0061
COUNT=24
TRIM=((1,.033,.217,DECK-.151,DECK+.627),
      (2,.014,.241,DECK+.609,DECK+.697))


def segments():
    for i in range(COUNT):
        a,b=(i-12)*EDGE/12,(i-11)*EDGE/12
        left,right=a,b
        for axis in (-CENTRE,CENTRE):
            lo,hi=axis-HALF,axis+HALF
            if a<lo<b:
                right=lo
            if a<hi<b:
                left=hi
        yield i,a,b,left,right


def shorten(scene,s):
    src=scene.objects[SOURCE]
    # The original mesh may be linked from v026. Keep its UVs and material
    # slots on a local, independent mesh, including every unrelated terrace.
    mesh=src.data.copy()
    mesh.name=REPLACEMENT
    target=bpy.data.objects.new(REPLACEMENT,mesh)
    s.col.objects.link(target)
    target.parent=src.parent
    target.matrix_parent_inverse=src.matrix_parent_inverse.copy()
    target.matrix_basis=src.matrix_basis.copy()
    layer=mesh.uv_layers.get('Metric')
    affected=set()
    # terraces() finishes its Form with 24 sets of four isolated rings in
    # order: deck, wall, cap, rear ledge. Each ring owns eight vertices.
    base=len(mesh.vertices)-COUNT*4*8
    for i,a,b,left,right in segments():
        if left==a and right==b:
            continue
        for slot,d,e,z,h in TRIM:
            first=base+(4*i+slot)*8
            original,cut=Form(),Form()
            ring(original,d,e,a,b,z,h,'')
            ring(cut,d,e,left,right,z,h,'')
            for j,(before,after) in enumerate(zip(original.v,cut.v)):
                v=mesh.vertices[first+j]
                # Refuse an incompatible upstream topology instead of cutting
                # a seat or a stair if the older source is ever re-authored.
                if (v.co-(before-src.location)).length>.0015:
                    raise ValueError('Incompatible STAD raked landing layout')
                if (before-after).length>.0001:
                    v.co=after-src.location
                    affected.add(first+j)
    mesh.update()
    if layer is not None:
        # Match the 3.16 m orthogonal projection used by the original casts.
        for face in mesh.polygons:
            if not any(j in affected for j in face.vertices):
                continue
            axis=max(range(3),key=lambda j:abs(face.normal[j]))
            for i in face.loop_indices:
                x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co
                layer.data[i].uv=((y if axis==0 else x)/3.16,(y if axis==2 else z)/3.16)
        mesh.update()
    s.stats.update(replaces=SOURCE,replacement=REPLACEMENT,shifted_vertices=len(affected))


def contacts(s):
    # The old front-wall boxes stop 169 mm below the walking surface. Add
    # support across the retained apron as well as the two short crossings.
    for i,a,b,left,right in segments():
        w=Run(xy(.859,a),xy(.859,b))
        s.solid('Front deck',w.p(0,w.length/2,DECK-.089),
                (1.59,w.length+.032,.178),w.r)
        edge=Run(xy(.1275,left),xy(.1275,right))
        s.solid('Front parapet',edge.p(0,edge.length/2,DECK+.326),
                (.227,edge.length,.742),edge.r)
    s.stats.update(front_deck_spans=COUNT,parapet_spans=COUNT)


def connect(s,sign,view):
    a=sign*LOWER
    w=Run(xy(.152,a+.063),xy(.152,a-.063))
    u=w.length/2
    # A shallow sill covers the gap between the straight lower platform and
    # the curved apron. Its top is 11 mm proud and reaches the sloped contact
    # just under the first nosing of the existing aisle.
    start=w.p(.027,u,DECK+.011)
    end=p(1.668,sign*UPPER,DECK+.011)
    s.strip(start,end,1.493,depth=.136,seams=2)
    for ang,side in ((sign*CENTRE-HALF,-1),(sign*CENTRE+HALF,1)):
        # Recessed return strips sit on the new cut ends, off the walking line.
        edge=Run(xy(.013,ang),xy(.243,ang))
        for i in range(3):
            edge.box(s.trim,side*.004,edge.length/2,DECK+.105+.203*i,
                     .018,.159,.021,s.stain)
    # Lower and upper views share the measured axis, looking in opposite directions.
    if sign>0:
        at=w.p(1.371,u,DECK)
        aim=p(6.901,sign*UPPER,DECK+2.417)
    else:
        at=p(3.965,sign*UPPER,DECK+RISE*(3.965-1.651)/.774)
        aim=w.p(1.447,u,DECK+.133)
    s.eye(view,at.x,at.y,aim,20.531,z=at.z)


def build(scene):
    s=Addition(scene,'Stadium link','VBL10214',585,'Thunderbird · Field stair connections',MODULE,
               'STAD v026 terraces and v066 lower stair landings, UBC field and AFTN views',
               (-94.051,-1545.399,DECK))
    shorten(scene,s)
    contacts(s)
    connect(s,1,VIEWS[0])
    connect(s,-1,VIEWS[1])
    s.stats.update(openings=2,clear_arc_m=round(2*HALF*103.89648,3),sill_width_m=1.493)
    return s.finish()

