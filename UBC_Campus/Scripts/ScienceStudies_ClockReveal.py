"""Recess the Ladner plaque and raise four existing pane strips, v069.

Ten source visuals are archived by the shared assembly after build().
Edit independent geometry only. Preserve earlier UVs, material slots,
pivots, parents, hour markings, dial light targets and walking surfaces.
"""
from math import pi
from mathutils import Vector, Matrix
from Maquette import Form
from Mall_Science import SCANS as SCIENCE
from NorthArts_Threshold import SCANS as THRESHOLD
from ScienceStudies_Biomedical import Exterior
from Real_CLCK import DATUM

MODULE='ClockReveal'
UID='VBL10376'
VIEWS=('ClockRecess','ClockTowerWest')
SCANS={**SCIENCE,**THRESHOLD}
SIDES=('East','North','West','South')
FACES=('East Mall','North garden','Main Mall','Fountain')
ARCHITECTURE=tuple('CLCK | '+key+' | Form ties and louvres' for key in FACES)
THRESHOLD_TRIM='GRDTH | Casements'
EDGE_TRIM='LCT | East leaf · channel edging and plaque bevel'
JAMBS=tuple('LCT | '+key+' · glazing jambs' for key in SIDES)
VISUALS=ARCHITECTURE+(THRESHOLD_TRIM,)+JAMBS+(EDGE_TRIM,)

# The upper stop stays below the separate grey return and speaker slots.
# The first visible opening is a little above the projecting concrete sill.
TOP=22.7765
PREVIOUS=.1735
SILL=2.443
SCALE=(TOP-SILL)/(TOP-PREVIOUS)


def private_mesh(e,label,title):
    """Keep local coordinates and the UVs of every unrelated fitting."""
    old=e.scene.objects[label]
    obj=old.copy()
    obj.data=old.data.copy()
    obj.name=e.label(title)
    obj.data.name=obj.name
    obj['replaces_visual']=label
    e.col.objects.link(obj)
    mat=e.world.inverted()@old.matrix_world
    return obj.data,mat,mat.inverted()


def raise_strip(e,j):
    name=SIDES[j]
    diag=Matrix.Rotation(-(j+.5)*pi/2,3,'Z')
    mesh,mat,inv=private_mesh(e,ARCHITECTURE[j],name+' · coloured lights and retained ties')
    # Rectangular lights and transoms lie close to the corner diagonal.
    # The side ties, vertical post and high deck rails are outside this band.
    # Preserve the precise transverse coordinates at every original vertex.
    for v in mesh.vertices:
        p=mat@v.co
        q=diag@p
        h=p.z-DATUM
        if 2.517<q.x<2.642 and abs(q.y)<.323 and PREVIOUS-.001<h<TOP:
            p.z=DATUM+SILL+(h-PREVIOUS)*SCALE
            v.co=inv@p
    mesh.update()
    # Alternate the original blue and amber finishes behind the pale
    # frame. The old amber on every fourth pane left long blue runs.
    slots={m.name:i for i,m in enumerate(mesh.materials) if m}
    blue=slots['Garden | Blue']
    amber=slots['Garden | Amber']
    steel=slots['Garden | SteelBlue']
    for face in mesh.polygons:
        if face.material_index in (blue,amber,steel):
            h=(mat@face.center).z-DATUM
            row=round(((h-SILL)/SCALE+PREVIOUS-.37)/.41)
            face.material_index=amber if row%2 else (blue if row%6 else steel)
    mesh.update()
    # ClockDetail leaves the dark upper return in the same object as
    # the long jambs. Its lowest vertex is above the 22.7765 m stop.
    mesh,mat,inv=private_mesh(e,JAMBS[j],name+' · revised long channels')
    for v in mesh.vertices:
        p=mat@v.co
        h=p.z-DATUM
        if h<TOP+.004:
            p.z=DATUM+SILL+(h-PREVIOUS)*SCALE
            v.co=inv@p
    mesh.update()


def relocate_plate(e,label,title):
    # Both merged meshes also contain details other than the inscription
    # plate. The rectangle selects only the two slabs, pins and edge strips.
    mesh,mat,inv=private_mesh(e,label,title)
    diagonal=Matrix.Rotation(-pi/4,3,'Z')
    for v in mesh.vertices:
        p=mat@v.co
        h=p.z-DATUM
        if .577<p.x<1.035 and -2.112<p.y<-2.015 and 1.049<h<2.149:
            d=-p.y-2.021
            local=Vector((2.517+.677*d,(p.x-.806)*.677,DATUM+1.127+(h-1.598)*.677))
            v.co=inv@(diagonal@local)
    mesh.update()


def build(scene):
    e=Exterior(scene,'CLCK',UID,'617 | Library Garden · Ladner recessed corners',MODULE)
    e.code='LCR'
    e.col['sources']='UBC Studios CIHM0ogKEICAgIDavf_XiwE, contributor CIHM0ogKEICAgIDUmZjDEQ, UBC GIS VBL10376'
    e.col['replaced_visuals']='\n'.join(VISUALS)
    for j in range(4):
        raise_strip(e,j)
    relocate_plate(e,THRESHOLD_TRIM,'Garden and tower trim · relocated corner plaque')
    relocate_plate(e,EDGE_TRIM,'Service leaf trim · recessed plaque bevel')

    cast=e.use('Science | Patched concrete',1.817)
    raw=e.use('Garden | Cast',2.67)
    edge=e.use('Garden | Pewter')
    shadow=e.paint('Sill underside',(.075,.071,.059),.842,.046)
    wash=e.paint('Recess patina',(.151,.146,.128),.894,.017)
    r=e.rng
    for j,label in enumerate(SIDES):
        angle=(j+.5)*pi/2
        turn=Matrix.Rotation(angle,3,'Z')
        def p(d,u,z):return turn@Vector((d,u,DATUM+z))
        def box(f,d,u,z,depth,width,height,k):
            f.box(p(d,u,z),(depth,width,height),k,turn)
        f=Form()
        # The side blades narrow behind the glass. Press the side edges into
        # the existing concrete so there are no open seams at grazing angles.
        box(f,2.456,0,1.234,.126,.448,2.126,cast)
        box(f,2.481,0,2.335,.226,.501,.146,raw)
        box(f,2.502,0,2.417,.224,.513,.047,cast)
        box(f,2.503,0,2.253,.173,.433,.019,shadow)
        box(f,2.582,0,2.428,.041,.519,.027,edge)
        box(f,2.553,0,.193,.147,.451,.042,raw)
        for side in (-1,1):
            box(f,2.515,side*.173,1.232,.018,.017,2.049,wash)
        for i in range(21):
            x=r.uniform(-.161,.161)
            h=r.uniform(.026,.326)
            box(f,2.521,x,2.241-h*.5,.006,r.uniform(.003,.013),h,wash)
        e.asset(label+' · corner cheek and drip sill',f)
    return e.finish([('ClockRecess',3.941,-4.448,(1.814,-1.799,DATUM+1.395),36.86),
                     ('ClockTowerWest',-10.632,12.875,(-1.238,1.439,DATUM+9.312),21.48)],
                    sill_m=SILL,retained_panes_per_strip=55,visual_sources=VISUALS)
