# Place Vanier exteriors

**Production handoff · v032 through v035 · pending user testing**

The Place Vanier modules cover the mapped commons, northern and southern houses, newer western residences and pump enclosure. They supersede the corresponding inventory masses and campus envelopes in NorthTerrain and AcadiaTerrain. They retain the underlying terrain and surveyed trees.

| Release | Script | Site | Viewpoints |
|---|---|---|---|
| v032 | [VanierCommons](../../Scripts/NorthArts_Vanier.py) | VNR03 Commonsblock | VanierFront and VanierDining |
| v033 | [VanierNorth](../../Scripts/NorthArts_VanierNorth.py) | VNR01 Aldyen Hamber, VNR07 Margaret Mackenzie, VNR09 Phyllis Ross | HamberFront and MackenzieFront |
| v034 | [VanierSouth](../../Scripts/NorthArts_VanierSouth.py) | VNR04 Dorothy Mawdsley, VNR05 Kootenay, VNR08 Okanagan, VNR10 Robson, VNR11 Sherwood Lett and VNR13 Tweedsmuir | MawdsleyFront and KootenayFront |
| v035 | [VanierWest](../../Scripts/NorthArts_VanierWest.py) | VNR02 Cariboo, VNR06 Korea, VNR12 Tec de Monterrey and VNRP pump enclosure | KoreaFront and MonterreyFront |

## Commonsblock

The [UBC inventory](../../References/Buildings/ubcv_buildings.geojson) and [entry survey](../../References/Buildings/ubcv_building_entraces.geojson) locate VBL10108 and two door points. Main entry 411 sits below the projected edge of the northern wing at Garden (−460.971, −64.546). The east service door 255 sits within driveway polygon 146 at (−440.629, −92.255). [Pedestrian zone 1281](../../References/GIS/ubcv_landscape_hard.geojson) gives the north and field-side circulation. The [terrain surface model](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) places the main roof near 85 m and the eastern mechanical strip near 88 m.

The [UBC Public Affairs photograph](https://www.flickr.com/photos/ubcpublicaffairs/9602683962) informed the broad warm concrete bands, paired upper dining panes, projecting pergola and diagonal stair guards on the side facing the lawn. The [August 2024 entry view](https://www.google.com/maps/@?api=1&map_action=pano&pano=kbx3q-shE2_WPR99HqyacA&heading=207&pitch=6&fov=84) and [roof reference](https://www.google.com/maps/@49.263743,-123.258614,117a,35y,39.47t/data=!3m1!1e3) informed the north projection, brick supports, glazed lobby, red roof border, roof ducts and directory. Fine map information, exact plant arrangements and window hardware remain estimates. The stair geometry is visual and the building volumes provide collision. The upper landing is outside the current walking route.

## Older brick houses

The [UBC Conferences Place Vanier sheet](https://inpc2010.triumf.ca/Place%20Vanier.pdf) shows the four-storey brick elevations, repeated room spacing, narrow upper sashes, covered walks and planted entrance courts. The [Hamber view](https://www.google.com/maps/@?api=1&map_action=pano&pano=kbx3q-shE2_WPR99HqyacA&heading=315&pitch=6&fov=84) and [north aerial](https://www.google.com/maps/@49.264054,-123.258846,172a,35y,39.47t/data=!3m1!1e3) inform the masonry piers, lower sash rails, projecting brick accents and shaded approach. The same family is applied to the other early residences. Each uses the actual survey polygon, including its projecting end stairs, and individual entrance and roof levels.

| House | Inventory UID | Entry point | Main roof m |
|---|---|---:|---:|
| Hamber | VBL10325 | 776 | 88.218 |
| Mackenzie | VBL10326 | 778 | 87.922 |
| Ross | VBL10368 | 359 | 87.914 |
| Mawdsley | VBL10267 | 779 | 87.149 |
| Kootenay | VBL10268 | 429 | 89.064 |
| Okanagan | VBL10270 | 521 | 88.839 |
| Robson | VBL10358 | 382 | 88.403 |
| Sherwood Lett | VBL10365 | 428 | 89.304 |
| Tweedsmuir | VBL10369 | 520 | 89.027 |
| Cariboo | VBL10360 | 358 | 88.427 |

Roof elevations are DSM estimates, stored to permit repeatable generation. They do not imply millimetre survey precision. Window counts, covered walk lengths, return elevations, doors, accents and material tints require closer on-site references. The residences use collision meshes around their exterior volumes and pergola posts.

## West lawn

[UBC Properties Trust](https://ubcproperties.com/project/place-vanier/) documents the Korea and Tec de Monterrey additions. Its [courtyard view](https://ubcproperties.com/wp-content/uploads/2023/08/33680017-2-1536x878.jpg) shows the six storeys, vertically glazed circulation bays, buff walls with a paler top level and alternating single and paired lights. Two separate L-shaped outlines follow VBL10269 and VBL10367. The DSM places their main roof surfaces near 92.07 and 92.98 m respectively. Entrance 519 and the separate door at 163 belong to Korea, while point 780 belongs to Tec de Monterrey. VBL10416 is modelled only as a small flat-roofed service enclosure. Its visible fittings are provisional.

All modules remain pending user testing for ground contact, room spacing, approach clearances, tree interactions, appearance and runtime cost.
