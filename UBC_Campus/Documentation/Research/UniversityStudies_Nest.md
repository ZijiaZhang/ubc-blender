# AMS Student Nest · 6133 University Boulevard

NEST / VBL10407, SEC_006_012. Build [UniversityStudies_Nest](../../Scripts/UniversityStudies_Nest.py)
as `NestMall`, then retire `BLD_NEST_AMSStudentNest_Blockout` and
`NEST | Campus envelope`. Adjacent modules cover the roof planting, Knoll
and University Commons. The exterior study stops at the glazing.

## Geographic fit

The [UBC building polygon](../../References/Buildings/ubcv_buildings.geojson)
has 22 corners and covers 5,535.250 m². The ring rounded to millimetres
is within 0.520 mm of the transformed geographic source. The maximum
v017 corner match error is 0.981 mm. These are file checks, with no claim
of sub-centimetre survey accuracy. The Garden frame uses the CLCK pivot
and a 28° rotation in EPSG 32610, campus origin E 481536 N 5457152.
The closest polygon clearances are 1.845 m at LIFE, 4.839 m at ULOT and
8.788 m at ALUM. The stair beside MacInnes Field stays west of x 236.52.

The [six entrance points](../../References/Buildings/ubcv_building_entraces.geojson)
and [walks](../../References/GIS/ubcv_routes.geojson) define the recessed
ground level. The door datum follows the rounded survey point within 1 mm.
Frame faces and hardware are proud of that line. Visual leaf counts can
differ from the mapped group counts.

| Row | Position x, y | Distance to outer perimeter m | Exterior route |
|---|---|---:|---|
| 19 | 205.135, −160.994 | 6.934 | North passage 1670 and spur 1726 |
| 20 | 182.381, −172.064 | 6.168 | Knoll ramp 1123 and spur 1672 |
| 117 | 218.352, −206.431 | 10.958 | East entry by path 850 |
| 273 | 176.297, −221.595 | 0.096 | Lower terrace at the Knoll |
| 700 | 176.298, −230.539 | 0.062 | West steps 6792 and spur 7036 |
| 1454 | 204.814, −248.986 | 3.307 | Main entrance 5874 |

The elevated southern wing preserves the open arrivals court. Routes
5291, 5292, 5293 and 5876 cross beneath it. The original terrain near the
Knoll falls to 84.19 m near (179, −218.69). This dip and the relationship
of door 273 to the stairs remain uncertain. The west and northwest landings
are fitted at 86.678 and 87.548 m. Individual stair treads have separate
smooth contact planes. The landing widths and 37 steps on the long eastern
stair are estimated. The stair ends outside the glass at 92.914 m.

## Roof and structure

The [UBC 2021 LiDAR building service](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
assigns VBST10509 a base of 83.03 m. Its 30.15 m height gives 113.18 m
at the highest volume. The old mass applied that height to a higher
street-grade value, giving 117.391 m. The [DP10040 revision](https://planning.ubc.ca/sites/default/files/2020-02/sub%20Revised%20Architectural%20Plans%20-%20January%202012.pdf)
shows grade levels at 86.50 and 87.50 m, the first raised floor at
93.60 m, then 97.90, 102.20 and 106.50 m. Its roof reference is 112.50 m.
The [local 2 m DSM](../../References/Terrain/terrain_info.json) supports
the separate lower wings and eastern screen.

| Area | Cells | Median m | Model m |
|---|---:|---:|---:|
| Sawtooth | 208 | 109.440 | 108.415 to 110.846 |
| Northwest terrace | 30 | 106.909 | 106.933 |
| High gallery | 186 | 113.075 | 113.180 |
| Arrival canopy | 97 | 102.724 | 103.000 |
| Roof garden | 91 | 103.170 | 103.000 |
| Southern services | 18 | 109.166 | 108.738 |

The [UBC Commons aerial](https://planning.ubc.ca/sites/default/files/2024-06/UCOM08.jpg)
shows the folded roof, solar field, planting and skylight, the tiered
edge of the Knoll and the projecting west ends. A [3D check from the
south](https://www.google.com/maps/@49.2654904,-123.249262,159a,35y,39.47t/data=!3m1!1e3)
supports eight ranks of solar panels. Individual panel counts, roof pitch
and framing intervals are inferred. The southwest planting polygon
4861 in [the UBC landscape data](../../References/GIS/ubcv_landscape_soft.geojson)
sets the approximate roof garden extent. [Roots on the Roof](https://rootsontheroof.ca/garden/)
documents the use of the planted terrace.

## Exterior evidence

Three photographs from DIALOG supplied the strongest built references.
The [west overview](https://dialogdesign.ca/wp-content/uploads/projects/ams-student-nest-the-ubc-student-union-building/student_union_building_exterior_university_of_british_columbia_01.jpg-1400x875.jpg)
shows the two dark overhanging wings, staggered vertical openings and
corner glazing. The [folded roof](https://dialogdesign.ca/wp-content/uploads/projects/ams-student-nest-the-ubc-student-union-building/student_union_building_exterior_university_of_british_columbia_02.jpg-1400x934.jpg)
shows the relative lengths of the two slopes and the timber underside.
The [arrivals court](https://dialogdesign.ca/wp-content/uploads/projects/ams-student-nest-the-ubc-student-union-building/student_union_building_exterior_university_of_british_columbia_03.jpg-1400x1124.jpg)
establishes the V pier, horizontal sunshades, blue spandrels, civic number,
curved luminaires, stair and cycle stands. No architectural photography or
Google imagery was used as texture data.

The team's Street View comparison recorded these displacements between
requested and resolved camera points. Preserve the UBC footprints.

| Direction and date | Resolved Garden x, y | Shift m | Evidence |
|---|---|---:|---|
| [South E11, Nov 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICMsJXZigE&heading=350.65&pitch=21.68&fov=84) | 209.478, −294.428 | 8.235 | Soffit bands, curved glazing and eastern stair |
| [Door 1454, Jul 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3YrrjwE&heading=6.88&pitch=12) | 195.822, −251.250 | 6.683 | Four leaves, tall transoms, name at right and push button |
| [West, Jul 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa_YiP8AE&heading=62&pitch=14) | 161.522, −231.681 | 2.304 | Three risers, curved glass return, doors and brown panels |
| [Northwest, Sep 2015](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDqhdHJ2AE&heading=335.57&pitch=14.16) | 175.318, −180.777 | 9.116 | Split stair, columns, tall fins and glass entrance |
| [East, Nov 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICcuvaz2wE&heading=238.45&pitch=9) | 224.928, −207.353 | 8.932 | White soffit strips, four leaves, louvres and curved timber seats |

The direct north request snapped indoors and was excluded. The north
clerestory, rear service windows, east side retail doors and curved
glass returns still need direct photographs. The eastern screen pattern
and exact alignment of the glass link over the south passage are provisional.

## Validation

Run `.venv/Scripts/python.exe -B UBC_Campus/Scripts/UniversityStudies_Nest.py`
to check the source plan, routes and DSM. An unsaved Blender 4.5.10 run
on v017 passed mesh and geometry stream checks with 64 objects, 99,422
triangles, 42 colliders and 7,546,664 bytes. It produced 1,087 curtain
and spandrel units, 114 framed openings, 11 roof folds, 88 photovoltaic
panels, 50 treads and 1,056 pavement panels. Review the two street views
`NestCommons` and `NestArrival` plus the elevated `NestRoof` view at
155.72 m. The integrated checks should include all three stairs, main
entry, covered route and north and east approaches.
