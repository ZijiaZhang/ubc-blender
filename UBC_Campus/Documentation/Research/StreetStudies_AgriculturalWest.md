# Agricultural Road from Main Mall to West Mall

[AgriculturalWest](../../Scripts/StreetStudies_AgriculturalWest.py) extends [the eastern walking route](StreetStudies_Agricultural.md) past Mathematics Annex, David Lam, LSK and Geography. The model crosses West Mall and continues down the stair beside the First Nations Longhouse in SEC_004_012. The production source is authored. Renders and movement tests are pending.

## Evidence and alignment

[UBC's public space account](https://planning.ubc.ca/agricultural-road) describes the corridor from East Mall to Lower Mall. [UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) provides [hardscape](../../References/GIS/ubcv_landscape_hard.geojson) 160, 197, 628, 649 and 692. [Routes](../../References/GIS/ubcv_routes.geojson) 4145–4146, 4332, 4261, 4302, 742, 7389, 7391, 4303, 7338–7339 and 528 follow the corridor. The LSK approach uses 6830, 6831 and 965. The west stair and return follow 402 and 6469. Route references use zero-based file order.

Returned panorama locations and their offsets from the requested viewpoint are Garden metres. These offsets measure snapping to available images. The camera locations retain additional registration error.

| Source | Returned position | Offset | Visible details |
| --- | --- | ---: | --- |
| [July 2019 at Main Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26615532%2C-123.25418999&heading=242&pitch=-5&fov=82) | −91.031, −99.152 | 5.979 | Pole with two-colour blades, David Lam plaza edge and return toward Mathematics Annex |
| [July 2019 beside Mathematics Annex](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26604908%2C-123.25449286&heading=244&pitch=-6&fov=82) | −121.631, −99.538 | 0.825 | Grey modular walk, globe lights along the north, inspection lid and existing access post in the distance |
| [July 2019 at the LSK approach](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26579124%2C-123.25521739&heading=164&pitch=-6&fov=88) | −182.119, −98.610 | 0.563 | Four steps, slatted landing seat, sloped east approach, steel hoops and a red hydrant |
| [July 2019 east from Geography](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26565855%2C-123.25559215&heading=62&pitch=-7&fov=78) | −213.519, −98.301 | 1.108 | Lawn edge, pole alignment and LSK parking row |
| [July 2019 looking across West Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2655005%2C-123.25603973&heading=240&pitch=-5&fov=82) | −250.165, −98.738 | 0.663 | Raised brick crossing, two white approach bands, broken peripheral stripes, four teeth and two manholes |
| [May 2018 facing west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26543251%2C-123.25623356&heading=242&pitch=-7&fov=87) | −266.575, −99.477 | 0.583 | Pedestrian sign, First Nations Longhouse sign, blue assistance tower and West Mall blade |
| [May 2018 facing southwest](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26535042%2C-123.25638465&heading=224&pitch=-12&fov=86) | −266.635, −103.053 | 13.391 | Tower number 6 and light pole. Snapped to the road, unsuitable for locating the lower stair. |
| [July 2019, lower walk](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26529926%2C-123.25652989&heading=63&pitch=4&fov=98) | −298.802, −103.266 | 6.878 | Narrow descending run, black rails on both sides, scored concrete cheek and ramp rail |

## Scope and uncertainty

The new paving ends at x = −92.019 m to meet the eastern module. It follows the original ground at the driveway transition. The striped crossing uses the underlying West Mall surface as its contact mesh. At LSK the four risers and adjacent sloped connection terminate before the building threshold. Existing Mathematics and Business modules retain their entrance details.

The surveyed route 402 spans approximately 7 m. A smoothed elevation field gives 81.076 m and 82.381 m at the route ends. Twelve interpreted treads occupy a shorter 4.6 m central run and two landings, spanning 80.937–82.487 m. The extra relief allows for the blur of the elevation model across the wall. The adjacent hairpin retains the campus terrain and has a short guard. Wall profiles, post intervals, riser count, exact lamp and inspection cover positions and the surface at landings are estimates. Terrain may intrude around the flight and ramp. Printed sublabels were too small to transcribe.

AgriculturalWestGate looks across West Mall toward the tower. AgriculturalLane looks up the lower stair. Both use a 1.64 m eye height.
