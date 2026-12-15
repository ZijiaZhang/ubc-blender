# David Strangway Building · 5950 University Boulevard

**Production stage, pending testing.** STRG / VBL10070 in SEC_007_012.
[UniversityStudies_Strangway](../../Scripts/UniversityStudies_Strangway.py)
provides `StrangwayMall` with `StrangwayWest`, `StrangwayBoulevard`
and `StrangwayEast`. The original mass and campus envelope are
superseded. The Nobel Biocare Oral Health Centre is part of this
building. It has a separate entrance at 2151 Wesbrook Mall.

## Plan

The [campus perimeter](../../References/Buildings/ubcv_buildings.geojson)
has 31 corners and 3,591.32 m². Coordinates are in the Garden frame
at CLCK, rotated 28° from EPSG 32610 project origin E 481536 N 5457152.
The southern shared corner is held to y −435.625 m for alignment with
the adjoining Macdonald building, 31 mm north of the source point.
[Subbuilding 77](../../References/Buildings/ubcv_subbuildings.geojson)
identifies the Nobel Biocare occupant VSBL10265. Its 543 m² polygon
overlaps the parent building and defines the low southeast bridge.

The older [UBC VBST10071 record](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
gives an 89.270 m base and 27 m height. The current general inventory
instead cites 28.0578 m above 90.0924 m terrain. The
[campus surface cells](../../References/Terrain/terrain_info.json)
support a broad rear podium near 101 m, wings near 114 m and central
plant near 117 m. The model uses 101.076 m, 114.361 m and 116.27 m
respectively, with vent caps above. The stepped line between low
and tall sections is inferred from those 2 m samples.

## Exterior evidence

[UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/strangway/)
and [Facilities](https://facilities.ubc.ca/resources/david-strangway-building/)
confirm the Boulevard address. [UBC Properties Trust](https://ubcproperties.com/project/david-strangway-building/)
describes retail, parking, a clinic level and three office levels.
The [southeast photograph](https://ubcproperties.com/wp-content/uploads/2023/08/David-Strangway-Bldg-SE-1-768x384.png)
shows stone piers, multiple aluminium blades across the windows,
dark horizontal panels, projecting upper bay, glass canopies and
the low link. The [construction report](https://www.cisc-icca.ca/wp-content/uploads/2017/03/advantage27_1.pdf#page=16)
describes granite and the fifth-floor projection.
[The Ubyssey entrance photo](https://storage.googleapis.com/ubyssey/media/renditions/Dentistry-Building_20141118_Nadya-.2e16d0ba.fill-800x600.jpg)
shows a pair of silver leaves, a directory, granite jambs, two-line
projecting sign, white railings and cylindrical planters.

The team's [south oblique](https://www.google.com/maps/@49.264385,-123.246043,175a,35y,39.47t/data=!3m1!1e3)
supports a long low parking edge, upper strips and the glazed join
to Macdonald. [August 2024 street imagery](https://www.google.com/maps/@?api=1&map_action=pano&pano=yACRe_qr6zs0gkpwAxIIcQ&heading=155&pitch=17)
shows grouped glazing, a cafe at the western end and adjacent optician.
The [July 2022 east panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu7OuzNw&heading=289&pitch=13)
shows the adjoining building. Retail labels use the [earlier tenant map](https://sitings.ca/wp-content/uploads/2024/07/focal-ubc.pdf#page=2).
Some current signs, cafe furnishings and parked vehicles are omitted.

## Passage and ramp

[Entrance points](../../References/Buildings/ubcv_building_entraces.geojson)
877 and 1308 place the principal doors. The
[route layer](../../References/GIS/ubcv_routes.geojson) shows public
paths 5408, 5416 and 5415 continuing under the connecting structure,
switchback 5418 and driveway 6533. The model opens the underside
to 95.471 m. The drive remains beneath the clinic. Actual clearances,
lower parking openings, entrance offsets and grade at the ramp
turn remain estimates. No imagery is bundled.
