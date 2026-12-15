# GradeCoast · Point Grey cliffs and foreshore

The largest apparent trail gradient needs a horizontal check at the foot of the bluff. At Trail 3 the steep descent is supported by the surrounding terrain. The two locations need different treatment. Keep the bank, steps and landings separate in any later work.

## Scope and evidence

[TerrainRelief.csv](TerrainRelief.csv) contains 436 GradeCoast context cells outside the campus boundary, including 42 P1, 144 P2 and 250 P3. All 42 P1 targets are trail samples. Their stair fields are unknown. Among all priorities 69 targets reference routes, while 355 record local relief at the 20 m scale and 12 at 6 m. A route, road or building near a relief target is a locator only. No assets have been changed and no walkability is inferred.

The source of each route number is the zero-based index in [UBC routes](../../References/GIS/ubcv_routes.geojson). The park reference uses OBJECTID in [Pacific Spirit trails](../../References/GIS/ubcv_psrp_trail.geojson), matched by the route midpoint. All distances and heights are in metres. East and north are in EPSG 32610 relative to 481536 E, 5457152 N. The [terrain notes](../Terrain.md) describe the LiDAR vintage, 2 m spacing, CGVD2013 datum and source licence. The approximate 2016 survey predates more recent trail repairs.

## All P1 targets grouped by route

Each row identifies the highest route value in that group, with its location. These are ground-grid gradients in percent over about 10 m of route. The 6 m and 20 m bank statistics are independent of route direction.

| Trail | Route | Park OBJECTID | P1 cells | Peak cell | Rise/run (%) | East, north |
| --- | ---: | ---: | ---: | --- | ---: | --- |
| North foreshore toward Tower Beach | 1676 | 207 | 4 | TR099-117 | 117.33 | −24.40, 898.80 |
| Trail 3 upper | 1706 | 435 | 3 | TR098-111 | 75.06 | −72.97, 572.57 |
| Trail 3 lower | 2056 | 247 | 4 | TR096-113 | 37.67 | −158.91, 667.74 |
| Foreshore north of Trail 4 | 1823 | 342 | 2 | TR087-107 | 48.52 | −613.13, 393.15 |
| Trail 4 descent | 2053 | 248 | 4 | TR088-104 | 67.19 | −598.28, 239.17 |
| Foreshore between Trails 4 and 6 | 1098 | 335 | 2 | TR085-099 | 31.89 | −742.65, −12.04 |
| Trail 6 | 1677 | 184 | 7 | TR089-090 | 62.11 | −501.15, −481.03 |
| Foreshore south of Wreck Beach | 1564 | 411 | 3 | TR095-080 | 24.13 | −205.58, −989.11 |
| Foreshore approaching Trail 7 | 1353 | 69 | 4 | TR100-071 | 24.22 | 25.64, −1408.93 |
| Trail 7 upper | 2152 | 72 | 3 | TR104-067 | 62.01 | 222.24, −1605.07 |
| Trail 7 lower | 1830 | 397 | 1 | TR103-066 | 61.00 | 161.68, −1674.64 |
| Trail 7 boardwalk | 1806 | 194 | 1 | TR102-065 | 32.70 | 137.84, −1710.14 |
| Foreshore southeast | 1837 | 439 | 1 | TR107-061 | 21.71 | 386.17, −1935.97 |
| Foreshore southeast | 978 | 70 | 1 | TR110-059 | 19.43 | 511.51, −2011.14 |
| Foreshore southeast | 1990 | 140 | 2 | TR118-055 | 27.02 | 921.95, −2231.79 |

## Distinguishing a misplaced centreline from a steep hillside

I sampled the [bare-earth grid](../../References/Terrain/dem.tif) at the closest pixel on 2 m stations along the park lines, including the endpoints. A second check used a cross-section normal to each UBC route at the projection of its CSV target. A 10 m chord sets the tangent. These nearest-cell samples show sensitivity to horizontal placement. The CSV retains the survey team's original route calculation.

- **TR099-117, north foreshore.** The tabulated ground change is 11.726 m over 9.99 m. Near (49.27493492, −123.25417427), route 1676 and park line 207 agree to within a decimetre. At the projected station the ground is 8.6 m. Moving 2, 4 and 6 m seaward along the section gives 7.0, 1.3 and 1.3 m. Eight metres along the same path on either side of the station, the line samples 15.1 and 2.1 m. At the same two stations, the 8 m seaward parallel samples 1.2 and 0.8 m. This is compatible with a centreline touching the bluff, a changed bluff toe or both. The seaward samples illustrate sensitivity only. Moving the trail there would require evidence of the tide line and current access. Leave the bank intact and mark contact unresolved.
- **TR098-111, Trail 3.** Near (49.27199896, −123.25482692), route 1706 gives 60.8 m on the centreline. Eight metres before and after that station give 66.2 and 56.1 m. A 4 m lateral offset to one side gives 67.7 to 56.1 m across that same 16 m interval and 4 m to the other gives 65.7 to 56.4 m. A small change of plan position does little to remove the descent. Retain the hillside and obtain stair and landing controls separately.
- **Unmapped faces.** The highest 6 m local relief is in TR098-117, 13.572 to 36.450 m across 6 m. The highest 20 m relief is in TR087-103, 19.205 to 56.112 m across 19.7 m. The latter is P3. A large local height difference can be valid on an unbuilt face. Neither value defines a step height or indicates an automatic repair.

## Beach descents and forest

The [regional park map](https://metrovancouver.org/boards/Parks/PAR-2024-04-03-AGE.pdf#page=37) places Trails 3, 4, 6 and 7. The [2025 access study summary](https://metrovancouver.org/boards/GVRD/RD-2025-02-28-ADD-I1.pdf#page=23) identifies timber stairs on those four descents. This supports reviewing **23 P1 cells** as approaches, stairs and landings, with an explicit boardwalk exception below. The other **19 P1 cells** follow the foreshore. Neither the regional stair-count range nor a GIS surface category establishes individual riser counts, landing locations or walking elevations.

| Park line in travel order | Ground profile at joined line ends | Interpretation for the model |
| --- | --- | --- |
| Trail 3, 435 → 247 | 73.3 → 27.2 → 3.2 over 320 m | Short gravel entry followed by substantial descent in deep canopy. Preserve the transition. |
| Trail 4, 249 → 248 | 76.3 → 71.6 → 1.5 over 339 m | Most of the drop is concentrated in the last 197 m. Connector 409 approaches the junction at roughly 70 m. Avoid a continuous downhill grade on the connector. |
| Trail 6, 184 | 77.3 → 2.6 over 239 m | The largest number of P1 cells on a single descent. [UBC’s visitor guide](https://visit.ubc.ca/see-and-do/gardens-and-nature/wreck-beach/) independently places the stair access at the end of University Boulevard. Review its upper landing and lower beach junction first. |
| Trail 7, 72 → 397 → 194 → 405 | 58.2 → 29.3 → 11.7 → 7.4 → 5.9 over 174 m | Park object 194 is explicitly flagged `BOARDWAL` and has a mapped 1.2 m width and 10.8 m plan length. The bare-earth change below it cannot specify the deck profile. |
| Acadia Picnic Area, 323 → 92 | 12.6 → 9.7 → 3.4 over 187 m | A gentler reference north of the audited extent. Keep the short bridge on 142 separate. The [park brochure](https://metrovancouver.org/services/regional-parks/Documents/pacific-spirit-regional-park-brochure.pdf) distinguishes Acadia from the steep beach trails. |

The median [surface](../../References/Terrain/dsm.tif) minus bare-earth height along the same 2 m samples is about 36 m on upper Trail 3, 21 m on lower Trail 4, 25 m on Trail 6 and 29 m on upper Trail 7. On foreshore object 335 it is about 0.4 m. These returns are consistent with a wooded approach and an open foreshore. They do not identify trunks, species or exact clearance. [Metro Vancouver’s 2024 trail photographs and notes](https://metrovancouver.org/boards/Parks/PAR-2024-04-03-AGE.pdf#page=39) document Grand Fir Trail, the retained understorey and the reroute near Trail 7. Do not restore older cliff-edge tracks from terrain texture alone. The [Wreck Beach photographs on p. 38](https://metrovancouver.org/boards/Parks/PAR-2024-04-03-AGE.pdf#page=38) show that log positions change with maintenance.

## Street-level evidence and limits

[Trail 3 entry on Google Maps](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhDY__5D3Gj00-PCf-KtU371&viewpoint=49.2714915%2C-123.2542784&heading=315&pitch=-7&fov=87) is a contributor panorama by Run Ride Record. The footer gives May 2025 and the header shows July. The returned position is 49.2714915, −123.2542784, approximately 9 m from the park line's upper endpoint. The view shows a light granular path into deep shade, timber rails at the entry, signage and a substantial branching tree on the right. It establishes the character of the upper approach only.

The [TR098-111 trail request](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.27209412%2C-123.25492977&heading=144.7&pitch=-8&fov=84) returned a [second May 2025 contributor image](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhBMFS3ERzyW3wDSEDL_9IaD&viewpoint=49.2721492%2C-123.2547942&heading=144.7&pitch=-8&fov=84) at 49.2721492, −123.2547942, roughly 17 m from the steep target. Looking uphill at 144.7°, the steps bend right. Dark timber risers retain granular treads with leaf litter. A continuous round top rail follows the right side on spaced posts above lower horizontal members. Ferns cover the bank beyond it. This is direct evidence of a built stair flight near the steep target. The panorama offset and obscured upper end leave the exact landing positions and step count unresolved.

No direct panorama was verified at the [north bluff toe](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.27486406%2C-123.25431620&heading=52.7&pitch=-8&fov=84), [Trail 4](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26894965%2C-123.26218821&heading=71.4&pitch=-8&fov=84), [Trail 6](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26255517%2C-123.26050358&heading=246.0&pitch=-8&fov=84) or [Trail 7](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25251163%2C-123.25049042&heading=231.9&pitch=-8&fov=84). These four links are requested views from the audit table. Coverage remains uncertain. In particular, the road alternatives for TR099-117, TR088-104 and TR089-090 are about 130, 212 and 144 m away. Those distances and the forest cover preclude treating a roadside sightline as a vertical control for the lower trail.

Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/). Terrain source is [Natural Resources Canada, High Resolution Digital Elevation Model Mosaic](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b). The original survey and park vectors are linked in [the project GIS manifest](../../References/GIS/UBC_manifest.json).
