# University Boulevard and adjacent studies · unresolved evidence

This document describes the production geometry through the proposed
v066 additions. Registration, rendering, collision and playthrough of
the new work are pending testing. All coordinates below are in metres
in the Garden frame at CLCK. Scope is the exterior public realm. Detailed
source links, evidence dates and coordinate assumptions accompany the
individual studies.

## Highest-priority level differences

| Place | What is modeled | Uncertainty |
|---|---|---|
| [Life Building](UniversityStudies_Life.md) | Raised pedestrian connection near the northeast loading court. Main terrace z 87.783, lower apron door estimate 83.642. | The [UBC routing](../../References/GIS/ubcv_routes.geojson) line 1541 and [oblique view](https://www.google.com/maps/@49.2671014,-123.2504253,96a,35y,39.47t/data=!3m1!1e3) support the crossing. The terrain cannot encode two surfaces in one cell. The grade beneath the link and the tie to the eastern return remain uncertain. |
| [Life southwest](UniversityStudies_LifeDetail.md) | Two flights near y −120.781 connect to the modeled upper platform at z 87.739, including doors 1443 and 1444. | [UBC Studios July 2019](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavb6ARg&heading=62&pitch=10) shows a lower recessed stair near a red maple. The lower cut has unresolved depth in the sloping terrain and is not separately built. |
| [Life south and the Nest](UniversityStudies_Nest.md) | Above-grade passage 7623 remains open. The portal at 123 is fitted within the south recess. | The 1984 expansion was beneath the south plaza. Current slab levels and the extent retained after construction of the Nest remain uncertain. See the metric evidence below. |
| [Wesbrook and Cunningham](UniversityStudies_Cunningham.md) | Two links with estimated undersides at 93.464 and 91.819. Door 366 assigned provisionally to the east passage. | Surveyed door 366 is attributed to Wesbrook even though it is over 20 m from the Wesbrook outline. Exact ramp tie and short stair counts near both links are uncertain. |
| [Exchange Residence](UniversityStudies_Residence.md) | The raised court is separate from the bus lane below. The [east platform](UniversityStudies_BusReturn.md) is outside both, west of road 557. | Terrain alone cannot support the garden planting. Keep the podium-specific tree offsets. The shelter alignment has independent plan support, while the timber bracket pitch and bench placement use adjacent shelter evidence. |
| [Point Grey outbuilding](UniversityStudies_GreyShed.md) | West court structure on UBC hardscape OBJECTID 3547. Modeled eave 97.38 and ridge 99.29. | The building record gives three metres above base. The higher ridge follows the central surface raster. Nearby trees raise parts of that surface well above the roof. The number and form of west openings are provisional. |

## LIFE and the Nest · elevation and path controls

**Keep the pedestrian surface open across the historic south addition.**
[UBC Reports, 4 July 1984, front page](https://www.library.ubc.ca/archives/pdfs/ubcreports/UBC_Reports_1984_07_04.pdf#page=1)
documents expansion under the existing paved south plaza between the
Student Union Building and the former Aquatic Centre. It describes prior
excavation, columns, a concrete slab and waterproofing. The
[UBC Timeslider record for addition 2](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0/query?objectIds=591&outFields=*&returnGeometry=true&outSR=32610&f=pjson)
has the same year, site and building. Its six-corner plan is directly
south of the original SUB. The historical article gives approximately
15,000 square feet of new space, about 1,394 m², while this polygon
measures 665.71 m². The two areas need not cover the same rooms.
The evidence supports a below-plaza interpretation of VBST10590.
It does not resolve the slab profile or the exact boundary of the
original project surviving today.

The [2019 Nest close-out report, p. 4](https://bog3.sites.olt.ubc.ca/files/2019/05/3i_2019.06_SUB-AMS-Nest-B4.pdf#page=4)
documents a basement connection to LIFE. The
[2026 UBC Recreation accessibility map](https://recreation.ubc.ca/wp-content/uploads/2026/08/2026_ARC_LIFE-Building.pdf)
marks directions to the Nest and Rec North at the ARC lower level and
shows the ground level separately. [UBC Recreation](https://recreation.ubc.ca/inclusive-rec/facility-features-maps/)
identifies accessible automatic entrances on the north and south sides
and an elevator to the lower level. This supports distinct elevations.
The map does not establish a continuous exterior lower-level route.

### South plaza footprint

The Garden coordinates below use UBC EPSG 32610 and the campus rotation
at CLCK. Values are rounded to centimetres. They describe the source
data, with no claim of centimetre survey accuracy. The 1984 feature's
plan vertices, proceeding clockwise from its northeast corner, are
(281.95, −151.18), (281.97, −156.87), (266.78, −156.82),
(266.76, −166.47), (228.95, −166.50) and (228.93, −151.15).
The 83.018 m base plus nominal 6 m height yields 89.018 m. This is
1.418 m above the 87.600 m main-floor reference on the
[existing 2014 elevations](https://planning.ubc.ca/sites/default/files/2020-02/lb%20Elevations%20%2B%20Sections.pdf).
Treating that sum as an outdoor walking surface would introduce an
unsupported rise. The historical polygon even reaches about 2.7 m
inside the newer Nest outline near the northeast corner.

| UBC route row | Measured plan relationship |
|---|---|
| 7623 | East–west from (300.24, −154.20) to (233.71, −154.23). Approximately 48.25 m lies over VBST10590. |
| 6980 | Continues to (220.10, −154.22). About 4.77 m crosses the western end of the historical polygon. |
| 1097 | Joins 7623 at (233.71, −154.23) from the south. Its northern 12.26 m lies over the addition. |
| 6979 and 1671 | The first turns toward LIFE to (220.10, −147.48). The second continues west to (205.21, −154.22). Both run outside the historical addition. |

The [campus route data](../../References/GIS/ubcv_routes.geojson) classifies
these as pedestrian local access paths. Their endpoint heights are
empty. Plan overlap measures the extent affected by a hypothetical
extrusion. It supplies no vertical clearance. The south branch ends
about 2.68 m short of [entrance 123](../../References/Buildings/ubcv_building_entraces.geojson)
at (219.89, −144.81). The final recess and threshold remain interpreted.

### Northeast and southwest interfaces

The [Rec North project description](https://recreation.ubc.ca/home/activate-ubc/)
identifies an exterior ground-level pedestrian passage through the
former northern plaza. The 17 June 2025 route edits place a four-way
junction at (220.82, −76.14). Path 1643 approaches from Rec North,
1546 from the west and 1539 from the LIFE entrance recess. The ramp
1541 runs east via (264.37, −76.46) to (300.25, −78.22), about 79.47 m
in plan. Its eastward turn is approximately 0.44 m south of the modeled
guard at y −76.018. No mapped endpoint heights or slope resolve the
vertical transition. The 87.783 m platform remains 0.183 m above the
historical main floor. The lower apron at 83.642 m is within 4 mm of
the historic 83.638 m basement reference. These differences describe
the modeling choices, with no assertion of surveyed external grade.

West of the building, 5688 runs north along x 176.9. The junction at
(176.89, −101.53) connects to ramp 5695 and the branches 5697 and
5698 farther north. These paths do not extend to the maple-side lower
stair. [UBC soft landscape](../../References/GIS/ubcv_landscape_soft.geojson)
beds 4610 and 4553 end near y −128.62 and −132.89 respectively at
x 186.95. This leaves approximately 4.27 m of frontage free of those
two beds, a plausible location for the lower approach in the
[July 2019 west panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavb6ARg&heading=62&pitch=10).
The gap is south of the mapped centre of entrance 1444 at y −126.62.
Neither the planting limits nor the entrance points assign a landing
level to that stair. Its destination and exact grade remain unresolved.

## Date and appearance limits

- [Gateway North](UniversityStudies_GatewayNorth.md) represents permit
  information. Earlier panoramas and visible works cannot confirm the
  finished cladding, public entrances and planting.
- [Focal](UniversityStudies_FocalDetail.md) and [Central](UniversityStudies_CentralDetail.md)
  use observations from different seasons and years. Temporary patio covers,
  tenant graphics and furniture can change. The eastern Focal mural is
  omitted. The bench colours represent the visible installation approximately.
- [Exchange shelters](UniversityStudies_BusIsland.md) retain simplified stop
  boards. The east arm has generic transit flags, without claimed current
  route allocations. Western turnaround details beyond the southern pair
  remain incomplete. The additional canopy geometry in
  [BusReturnMall](UniversityStudies_BusReturn.md) uses alignment data ©
  [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)
  under the Open Database License.
- The small warm lenses and pole diffusers in the detail series use the
  existing runtime lighting materials. Light levels, colour temperature
  and spacing are visual estimates. Exterior imagery supported those
  interpretations without being imported as a model texture.
