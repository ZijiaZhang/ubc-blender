# Thunderbird Stadium Upper Plaza

v026 · StadiumGround · **Pending user testing**

[LandscapeStudies_Stadium.py](../../Scripts/LandscapeStudies_Stadium.py) addresses the parking side of the stadium and the eight islands east of the spectator entrance. StadiumMall owns the building and field.

## Recorded geometry

The [campus hardscape inventory](../../References/GIS/ubcv_landscape_hard.geojson) defines the parking area as 43. It contains two curved pedestrian strips, 336 and 338. A common circle fitted through both outlines has centre (−186.629, −1544.957) and radius 143.399 m in Garden coordinates. The model uses the original polygon edges for the paths and the fitted centre for the fan of stalls and concrete panel joints. The entrance follows the recorded centres of [pedestrian routes 490 and 5959](../../References/GIS/ubcv_routes.geojson).

The [soft landscape inventory](../../References/GIS/ubcv_landscape_soft.geojson) separates planting beds 545, 586, 618, 631, 632, 635 and 10521 from lawn 660. The latter’s outline is slightly irregular. Each perimeter follows survey vertices and receives graded concrete kerbstones with a rolled arris. Short grass and low shrub foliage are constrained by terrain type. No additional tree positions were inferred.

## Visual evidence and assumptions

[UBC Sport Facilities](https://sportfacilities.ubc.ca/thunderbird-stadium/) describes the concrete upper plaza by the entrance and its daily parking use. The [stadium heritage assessment](https://planning.ubc.ca/sites/default/files/2019-12/HERITAGE_UBC_ThunderbirdSOS.pdf#page=5) documents the relationship between the spectator approach, upper stands, retaining walls and sloped landscape. [UBC Parking](https://parking.ubc.ca/map) identifies the surface lot.

The 102-panel central apron, painted bays, wear, crossing, planting density, kerb profiles and pedestrian paving widths are estimates. The bay layout represents an ordinary parking day. It does not establish a capacity or traffic plan. The existing terrain remains the walking surface. Kerb volumes have their own mesh contact.

**UpperPlaza**, **RoundLawn** and **StadiumIsland** are authored pedestrian stations. There are no new preview renders or test results.
