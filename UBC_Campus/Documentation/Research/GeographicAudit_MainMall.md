# Southern Main Mall survey check · v016 and v017

13 December 2026 · [Machine-readable residuals by UID](GeographicAudit_MainMall.json) · [Blender and Godot verification script](../../Scripts/Check_Neighbours.py)

Run from the repository root with the existing virtual environment. Add `--write` to the geographic audit only when refreshing the report. The second command uses the existing sightlines. Run it with `--project` to regenerate those from the Blender export. The optional `--reopen-log UBC_Campus/Build/Resume17.log` checks the local Blender log, which is excluded from Git.

```powershell
.\.venv\Scripts\python.exe -B UBC_Campus\Scripts\GeographicAudit_MainMall.py
.\.venv\Scripts\python.exe -B UBC_Campus\Scripts\Check_Neighbours.py
```

## Registration

[UBC geographic open data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv/locations) is the geometry reference. Input digests are checked against the [local manifest](../../References/Buildings/manifest.json). WGS84 coordinates project to EPSG 32610. Subtract 481,536 m east and 5,457,152 m north to obtain Blender XY. Godot uses east, height, negative north. The Garden frame rotates 28° around local (10.44009164, 55.54872128) m. Heights retain the project's CGVD2013 datum. Street View camera elevations were excluded from the height tests.

All 449 UBC records matched the [building inventory](../Building_Inventory.csv) and all 266 sector origins matched the 256 m grid. The largest centroid discrepancy was 0.000070 m, the largest discrepancy after projecting rounded inventory longitude and latitude was 0.000664 m and the maximum footprint area difference was 0.005 m². These measure numerical consistency with the same source. They give no independent estimate of field survey accuracy. The subbuilding join assigned 1,456 current entrance points to a parent. Feature index 941 lacks a UID and remains unassigned.

The audit checked nine module payload digests and matched all 17 exported camera origins and forward vectors to the Godot captures. [v016](../Previews/v016/Sightlines.csv) and [v017](../Previews/v017/Sightlines.csv) use true headings computed along short WGS84 geodesics. Each model entrance is compared to one designated UBC feature. The JSON uses zero-based indices in [the pinned entrance data](../../References/Buildings/ubcv_building_entraces.geojson), avoiding ambiguity between object labels that use different numbering conventions. For nine declared build axes the audit additionally slices the exported visual doorway triangles 1.10 m above the sill. The closest slice was within 0.047 m of each declared axis. The remaining eleven checks measure exported collision-box centres. Surface, centre and GIS offsets differ at recessed and multi-leaf doors.

| Building | Selected main entrance offset | Other checked points | Model reference |
|---|---:|---|---|
| MacLeod | 1.225 m | | Build axis |
| Computing | 0.935 m | Grouped leaves shift along the frontage | Build axis |
| The Barn | 0.059 m | | Collider |
| MacMillan | 0.707 m | East tertiary 1.086 m | Collider |
| Landscape Architecture Annex | <0.001 m | Accessible and exit <0.001 m | Build axis |
| Old Barn Community Centre | 0.049 m | Two other doors within 0.054 m | Collider |
| Forest Sciences | 0.108 m | | Collider |
| Engineering Student Centre | <0.001 m | | Build axis |
| Frank Forward | 0.187 m | Accessible 0.165 m, two tertiary 0.661 m and 0.545 m | Collider |
| Monashee | 0.229 m | | Build axis |
| Selkirk | 1.472 m | Outer 0.312 m | Build axis |

The thresholds in the script catch regressions relative to these particular models. MacLeod, MacMillan east and Selkirk require another door-plane check as each exceeds one metre. No source coordinates were moved.

## Evidence and limitations

- The [August 2024 Google Street View at 6312 Thunderbird Boulevard](https://www.google.com/maps/@?api=1&map_action=pano&pano=htNfSRe80nCqjpDxcNbaDg&heading=321&pitch=1&fov=84) was viewed in both directions and along the road. Compare [v016 Cycles](../Previews/v016/ThunderbirdWalk.png). At the north apron, three capped bollards have square planting openings and the eastern post has a yellow sleeve. The threshold has red basketweave brick, grey edge units and a curb taper. The [western crossing](https://www.google.com/maps/@?api=1&map_action=pano&pano=gqbXYF4YiHVAh0oa_13Tpw&heading=140&pitch=-16&fov=75) also has three posts per side and the sleeve on the west. Dark crack repairs cross the paint. The v016 preview simplifies these transitions, the lawns, the wayfinding graphic and the distant pole. The street detail pass tracks this work separately.
- [Google Maps 3D from the south](https://www.google.com/maps/@49.2563533,-123.2464065,295a,35y,332h,52t/data=!3m1!1e3) shows the central lawn and the stepped east edge, the dark Forest Sciences roof glazing, open residence courtyards and the contrasting roof-edge strips. [Closer view over Jim Taylor Park](https://www.google.com/maps/@49.2575203,-123.2463387,160a,35y,332h,52.02t/data=!3m1!1e3). The [Monashee](../Previews/v017/MonasheeFront.png) and [Selkirk](../Previews/v017/SelkirkFront.png) views establish entrance orientation and window depth. Recheck the quantity of pale render, roof edges and the transition to the older courtyard windows. Selkirk's tree trunks need planting openings at the tiled plaza.
- [Engineering precinct in 3D](https://www.google.com/maps/@49.2607655,-123.248417,111a,35y,332h,52.11t/data=!3m1!1e3) shows the ESC roof setback, red stair and open court between adjoining buildings. Compare [UBC's courtyard photographs](https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_ESCC.pdf) with the [Student Centre preview](../Previews/v017/StudentFront.png). The secondary wall behind the stair is visibly generic. The appearance of the door glass and detailed tread geometry still need closer reference.
- [Frank Forward, UBC Studios](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2619577%2C-123.2520679&heading=150.5&pitch=12.88&fov=84) resolved to July 2022 at 49.2619622, −123.2520553 during review, 1.044 m from the archived F19 coordinates. The projecting brick relief, vertical west ribs and silver cycle stands agree broadly with the [Cycles view](../Previews/v017/ForwardFront.png). Dense foreground foliage hides the main entrance in that composition. Check the planted slope, glazing proportions and climbing ivy against [additional elevations](https://www.builtraincity.com/buildings/2017/10/16/frank-a-forward-building).
- [MacMillan west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26118125%2C-123.25154452&heading=80.92&pitch=22.78&fov=84), [north loading court](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2613729%2C-123.2515332&heading=108&pitch=13&fov=75) and [south doors](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26048546%2C-123.25022807&heading=310&pitch=-4&fov=64) show different window and masonry rhythms. North has high projecting fins and a recessed loading ledge. West has dark grilles and a substantial blank upper band. South has a recessed glazed double door at a flush concrete path. The proposed north and south route searches snapped 30.951 m and 26.539 m from their requested stations. The north view above was found separately via the service road. Site dimensions must be taken from GIS and plans.

Map station shifts measure the distance between a requested viewpoint and the panorama returned during this review. They can change with imagery availability. Tilted imagery provides visual context only. No satellite geometry, screenshots or panorama textures were stored.

## Coverage

The historical [four-side table](../Facade_Review.csv) has 1,796 rows. There are 1,720 route cameras, 57 model-only cameras, 18 blocked directions and one missing face. Only 134 rows were tagged matched in that historical pass. A successful walk validates a route and a render validates a viewpoint. Neither establishes a complete four-sided exterior. Keep partially reviewed buildings in progress and use verified state only for the exact inspected scope. The [separate OSM comparison](../OSM_Comparison.md) lists 50 candidate low-overlap outlines, including roofs and ancillary structures. None have been promoted to the primary inventory on overlap evidence alone.
