# UBC Life Building · 6138 Student Union Boulevard

**Production stage, pending testing.** LIFE / VBL10248, SEC_006_013.
[UniversityStudies_Life](../../Scripts/UniversityStudies_Life.py) contributes
`LifeMall` and its material mapping. The driver retires the LIFE blockout
and inferred envelope. NEST, Recreation Centre North, the terrain and the
existing trees remain separate. This study covers exteriors only.

## Footprint and heights

The four roof corners in [the UBC GIS building layer](../../References/Buildings/ubcv_buildings.geojson)
span about 95.71 by 73.61 m and enclose 7,045.14 m². The script takes
those corners from the existing project mass. Garden coordinates use the
28° basis at CLCK in EPSG 32610, with campus origin E 481536 N 5457152.
The northern approach faces a 5.88 m minimum gap to RCN. The upper edge
of NEST comes within 1.85 m of the south fascia. Recessing each lower
wall leaves room for the shared exterior passage.

The [UBC structure layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
gives VBST10299 and VBST10591 an 83.018 m base and an 18 m height.
The [campus surface model](../../References/Terrain/terrain_info.json)
places most eaves near 96 m, the inner roof between 97 and 98 m, and the
highest plant room near 101 m. The production model uses 95.964, 97.64
to 97.70 and 101.018 m respectively. The earlier mass applied the listed
18.7017 m height to a 87.6922 m outdoor grade. The 6 m high VBST10590
extension extends south to y −166.50, crossing the shared exterior
route 7623 near NEST. Its top would be 89.018 m. It is excluded from
the above-grade model because the current campus building outline
omits it and no clear contemporary photograph of an above-grade room
in that lane was available. Its below-grade extent remains unresolved.

## Reference evidence

UBC marks [development permit 14023](https://planning.ubc.ca/life-building)
as withdrawn. The project therefore uses only the **existing** levels
and material annotations on [the 2014 elevations](https://planning.ubc.ca/sites/default/files/2020-02/lb%20Elevations%20%2B%20Sections.pdf).
They identify ribbed precast, copper fascia and roof, clerestories and
levels of 83.638, 87.600, 91.562 and 95.068 m. The proposed new curtain
walls and skylight have no standing as evidence of construction.
[The existing site survey](https://planning.ubc.ca/sites/default/files/2020-02/lb%20Project%20Statistics%20%2B%20Area%20Schedules%20%2B%20Site%20Plan%20%2B%20Existing%20Site%20Photos.pdf#page=4)
documents the older north loading court and west canopy. The
[2013 elevation sheets](https://planning.ubc.ca/sites/default/files/2019-12/DP13029-SUBAntenna.pdf#page=7)
show narrow bays, deep ribs, roof projections and repeated glazing.
The 2018 tenant work was separately permitted.

[Robert Morton's entrance photograph](https://robertbrucemorton.medium.com/bringing-life-to-life-ubc-life-building-case-study-e953815b6fd1)
shows a small black 6138 address plaque, grey piers with deeply
grooved vertical panels, surface conduits, cylindrical downlights and
dark metal doors with a high transom. Its specific door group is
uncertain. [UBC Student Services](https://students.ubc.ca/about-student-services/ubc-life-building/)
confirms the civic address.

The team's [June 2022 western panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOx6jacQ&heading=62&pitch=11)
at 49.2673963, −123.251046 places a dark teal canopy and brown edge
above weathered concrete, a split stair, a green cabinet and about
14 cycle loops. The [July 2019 southwest view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavb6ARg&heading=62&pitch=10)
at 49.2671004, −123.2507823 shows the lower access near the maple,
an upper flight and a shorter group of roughly seven stands.
The east request landed about 65 m away near SRC. South and northeast
street images did not provide reliable exterior detail.

The [3D approach survey](https://www.google.com/maps/@49.2671014,-123.2504253,96a,35y,39.47t/data=!3m1!1e3)
and [2022 RCN site plans](https://planning.ubc.ca/sites/default/files/2022-06/220303%20-%20UBC%20REC%20NORTH%20-%20Re-Issued%20for%20DP%20-%20Architectural.pdf#page=5)
support a raised pedestrian route with a dark guard at the northeast
loading cut. Its modeled alignment follows [route 1541](../../References/GIS/ubcv_routes.geojson).
The portal groups are keyed by row in the [UBC entrance layer](../../References/Buildings/ubcv_building_entraces.geojson).
Rows 1439 to 1441 are interpreted as lower service accesses because
their points project beyond the main upper perimeter beside the cut.
The remaining northern doors use the higher walkway. Clearances and the
exact levels around the loading bay remain provisional.

The southwest dual-level entry is approximate. The low stair behind the
maple is unresolved where the current terrain rises to the building.
The upper platform occupies the modeled west opening. Exact panel spacing,
clerestory widths, weathering, rack placement, service equipment, roof
depression depth and eastern glazing remain estimates. Photographs and
panoramas guided the modeling without contributing textures.
