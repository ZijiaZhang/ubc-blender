# Totem Park pedestrian landscape

v024 · TotemBeds · **Pending user testing**

[LandscapeStudies_Totem.py](../../Scripts/LandscapeStudies_Totem.py) connects the residential approaches at the north side of the central lawn to the beech and cedar beds near West Mall. [ThunderbirdHomes_Totem.py](../../Scripts/ThunderbirdHomes_Totem.py) owns the immediate door approaches and the southern planting by TPR5.

## Geography

- The [UBCV hard landscape layer](../../References/GIS/ubcv_landscape_hard.geojson) supplies pedestrian polygon 446 and the diagonal return in polygon 472. The module models selected stretches of these paths. The western paved square leaves a roughly 2.74 m tree island for oak 9982. The eastern route changes width and direction along the edge of beech bed 3673.
- [UBCV soft landscape](../../References/GIS/ubcv_landscape_soft.geojson) records the central oak well, north beds and eastern infill margins as objects 1099, 1137, 1154, 1162, 1169, 3673 and 10551. The height and surface class at each planting point come from the project terrain. The [existing trees](../../References/GIS/ubcv_campus_trees.geojson) are left in place.
- [UBCV pedestrian routes](../../References/GIS/ubcv_routes.geojson) include links 1314, 1987 and 2167 by these beds. A surface of individual concrete panels follows the ground with recessed edges. Existing terrain provides walking contact. The seat and table volumes have separate contact boxes.

## Design references

[UBC Planning DP12013](https://planning.ubc.ca/totem-park-residence-landscape) and [PWL Partnership’s project account](https://www.pwlpartnership.com/projects/ubc-totem-park-student-housing) place pedestrian connections and the communal lawn at the centre of the project. [The landscape plan set](https://planning.ubc.ca/sites/default/files/2019-12/LandscapePlans_TotemParkResidence.pdf) includes close photographs, construction sections and a species palette. It documents long timber seats with metal bands and anchored end tables. The modeled square tables use its 440 mm width and 463 mm top elevation above paving.

Sedge and iris groups occupy low bed margins. The cooler planting beneath trees uses folded shrub leaves and paired fern leaflets based on the plan’s groundcover, fern and rain-garden lists. Plant locations and density, summer bloom, concrete panel layout, timber lengths and placement of the six seating groups are inferred. No new water surface or terrain depression is implied.

**OakSquare**, **BeechWalk** and **CedarGrove** are pedestrian navigation stations. Testing and visual review remain with the user.
