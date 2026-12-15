# South campus exterior corrections

The three changes in `Scripts/Corrections/South.py` use the Garden frame in metres.
The building records, paths and hardscape are from the local UBC GIS snapshot.
The surface and terrain controls come from the matching one-metre Natural Resources
Canada HRDEM crops in `References/Terrain`. A return at the top of a canopy does
not identify its underside, columns or materials. Those details are approximations.
The [ancillary survey](../GeographicAudit_Ancillary.md) records the earlier aerial
review. No photograph or Street View imagery is embedded in the meshes.

## Braeburn and Open Kitchen

The [DP13034 landscape plan, L1.1](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Landscape_0.pdf#page=5)
shows the deck between planted beds. [L1.2](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Landscape_0.pdf#page=6)
gives 87.80, 89.60 and 90.50 m at successive levels, with drains at 90.45 m.
The [architectural plan](https://planning.ubc.ca/sites/default/files/2019-12/DP13034-Plans_0.pdf#page=2)
and [2024 photographs, DP G0.04](https://planning.ubc.ca/sites/default/files/2024-03/DP24010%20Orchard%20-%20ARCH%20-%20DP%20Set.pdf#page=3)
provide context for the bleachers, podium and courtyard finishes. The photographs
do not cover every part of the upper terrace.

At (−213.74, −715.69) the DSM reads 90.62 m and the terrain reads 87.99 m.
The existing mesh stops at x = −218.56. Its short upper guard crosses UBC path
681 where this continues to 679. Path 5362 turns south near x = −213.4.
Open just that upper guard and continue at 90.50 m to x = −195.32, with a
6.5 m transition fitted to the existing terrain. Keep the lower guard, the
inclined rails, all stair flights, seats, landing and original UVs. The new
planter positions, timber spacing, drainage grilles and apron slope are fitted
to this model. The grilles are visual details with no simulated drainage.

The old landing export contains 15,440 vertices. Its final 288 vertices are
the 12 isolated guard tubes with 528 triangles. The replacement checks their
extents and isolation before retiring the original collision mesh.

## Totem Park, TPR4 and TPR5

The [UBC landscape drawing L4.01](https://planning.ubc.ca/sites/default/files/2019-12/LandscapePlans_TotemParkResidence.pdf#page=7)
shows the West Mall opening and intersecting pedestrian paths between the two
infill residences. [ITC courtyard photographs](https://itc-group.com/portfolio/ubc-totem-park-student-residence)
and [MCW project photographs](https://www.mcw.com/project/ubc/) provide context
for the exposed steel, overhangs and finishes. The [mapped footprint](https://www.openstreetmap.org/way/691140428)
helps locate the opening. The DSM has a roughly 88 m plateau there, compared
with 83.41 m paving at (−284.25, −899.23) in the previous model.

Keep the existing entrance hoods and a clear crosswalk at y = −899.27.
Use a lightweight shelter with a 87.54 m underside, 87.96 m planted surface
and slender supports set back from both paths. The planting interpretation
comes from the earlier aerial review. Species, soffit profile, structure and
support spacing are estimates. No enclosed floor was added.

## Balmoral, 5615 Hampton Place

The [mapped roof](https://www.openstreetmap.org/way/1116106003) crosses the
vehicle approach. The [REW exterior](https://www.rew.ca/buildings/7964/balmoral-vancouver-bc)
and [entry photographs](https://www.zillow.com/b/5615-hampton-pl-greater-vancouver-bc-BgBtbQ/)
inform the brick, pale accents and glazing. The existing short door hood
is offset from the vehicle loop and remains in place.

The DSM near (857.92, −1572.27) reads 97.68–98.02 m over paving at about
92.72 m. Use a pale parapet and a gravel roof at 97.94 m, with a sloping
glazed return toward the tower. The long axis is perpendicular to approach
6091 through UBC hardscape 72. The four brick piers flank the route. The
exact roof split, glazing pitch, trims and support layout are estimates.

Map references © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
