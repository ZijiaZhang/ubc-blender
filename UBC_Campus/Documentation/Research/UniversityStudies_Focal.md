# Focal · 6111 University Boulevard

**Production stage, pending testing.** FOCL / VBL10232 in SEC_006_012.
[UniversityStudies_Focal](../../Scripts/UniversityStudies_Focal.py)
produces `FocalMall` and its three views `FocalBoulevard`, `FocalWest`
and `FocalField`. The driver supersedes the original FOCL blockout and
campus envelope. Adjacent MacInnes Field and the underground parkade
remain separate. No interiors are included.

## Calibration

The [UBC plan](../../References/Buildings/ubcv_buildings.geojson) covers
1,351.52 m². The 20-corner outline is rotated into a building frame
at Garden (239.592, −296.154) with axis (0.962301, −0.271986). The
Garden basis uses 28° at CLCK from EPSG 32610 project origin E 481536
N 5457152. [UBC's VBST10282](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
has a base of 83.6862 m and height of 25.1538 m. This gives 108.840 m
to the top of the modeled mechanical screen. The outdoor ground is
several metres higher than that base. Treating the entire height as
above ground would put the top at 112.76 m. The available surface
model predates the building. The eave at 107.681 m and upper floor
spacing of 3.067 m are estimates.

The plan combines overhangs, projecting terraces and a field-facing
commercial wedge in one perimeter. The model separates the recessed
street glazing, angular low field extension, two apartment bars and
setback upper terrace. Their divisions are estimated from the images,
while the projection corners and principal axes follow the survey.
[Door rows 67, 72 and 74](../../References/Buildings/ubcv_building_entraces.geojson)
anchor the retail frontage and residential lobby. Adjacent row 760
belongs to the parkade. Additional shop door positions are inferred.

## Reference images

[UBC Properties Trust](https://ubcproperties.com/project/focal/)
records the six-storey building by GBL Architects, completed in 2020.
Its [southwest view](https://ubcproperties.com/wp-content/uploads/2023/08/Focal-1536x878.jpg)
shows staggered strip openings in white brick, glass guards, timber
soffits, canopy brackets, bicycle stands and banded paving.
The [architect's photographs](https://www.gblarchitects.com/projects/focal)
include the east arcade, four charcoal balcony stacks facing MacInnes
Field, the field-side commercial extension, west patio, close views of
the brick infill and two framed end elevations with timber reveals.
The [property manager](https://www.wesbrookproperties.com/properties/focal/)
and [leasing brochure](https://sitings.ca/wp-content/uploads/2024/07/focal-ubc.pdf#page=4)
identify the storefronts. The [street oblique](https://www.google.com/maps/@49.2657153,-123.2483991,54a,35y,39.51t/data=!3m1!1e3)
supports the west-to-east order of Browns Crafthouse, Kinton Ramen,
Sesame and Body Energy Club. The modeled parasols reflect the newer
imagery. The [roof view](https://www.google.com/maps/@49.2652614,-123.2484337,116a,35y,39.47t/data=!3m1!1e3)
shows a pale surface and screened service equipment to the east.

The team's [June 2022 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4_O_gE&heading=338.51&pitch=4)
shows silver signage, dark lobby doors and a temporary blue canopy.
The [November 2019 view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICMsJXZigE&heading=67.82&pitch=5)
shows the western balcony frame under construction. Exact north
tenant divisions, projected balcony corners, canopy and furniture
positions, bedroom window spacing, roof equipment and glazing tones
remain estimates. The eastern public artwork is omitted. All imagery
is referenced for visual study only.
