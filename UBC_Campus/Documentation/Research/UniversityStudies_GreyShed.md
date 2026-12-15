# Point Grey Apartments outbuilding

V066 [GreyShedMall](../../Scripts/UniversityStudies_GreyShed.py) adds the
freestanding western court structure beside [Point Grey Apartments](UniversityStudies_Grey.md).
The original VBL10145 building is unchanged. No retirement. Production
pending testing.

## Source alignment

[UBC hard landscape](../../References/GIS/ubcv_landscape_hard.geojson)
row 616, OBJECTID 3547, records a concrete polygon named Point Grey Apts
Outbuilding, area 151.746 m². The four corners are reproduced in the existing
Garden frame, with centre approximately (595.944, −1262.478) or 49.259873,
−123.238241. The west wall meets driveway 92. [Campus routes](../../References/GIS/ubcv_routes.geojson)
1312, 1451 and 1758 pass west of the structure. The model keeps their shared
centreline clear. The building has separate wall and roof contact.

[UBC Timeslider](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
OBJECTID 712, VBST10711, supplies a 94.380 m base and nominal 3.000 m height.
The [Google 3D west court](https://www.google.com/maps/@49.259261,-123.238235,84a,35y,39.47t/data=!3m1!1e3)
shows a detached reddish gable. The [campus terrain](../../References/Terrain/terrain_info.json)
varies from approximately 94.27 to 94.56 m across the wall lines. Surface
cells near x 596 and y −1253 to −1259 cluster between 99.16 and 99.32 m.
The nominal 97.38 m level is interpreted as the eave, with the ridge at
99.29 m. The much higher southern samples near existing trees and apartment
wings have lower confidence. Ridge height and slope remain estimates.

## Exterior interpretation

[Point Grey on Osoyoos](https://www.google.com/maps/@?api=1&map_action=pano&pano=UT3pypUEMSFvTzODZOL4nA&heading=246&pitch=11&fov=84)
and [UBC Living Lab](https://livinglabs.ubc.ca/news-events/interview-dr-inge-roecker-andrew-parr-dr-alina-mckay)
inform the surrounding light siding and trim palette. Neither resolves the
outbuilding doors. The seven closed sectional panels on the driveway side,
cream casing, drainage hardware, end vents and three lights are provisional.
The building use and exact number of bays are unknown. No imagery is bundled.

GreyShedEntry faces the long driveway side from (584.975, −1261.193).
GreyShedCourt faces the south gable from (590.026, −1282.034).
