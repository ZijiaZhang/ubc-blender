# Nine on the Park · NINE · VBL10158

**Exterior study in SEC_006_009, 6282–6298 Eagles Drive.** The south end faces Logan Lane, the nine entrances face Eagles Drive and the east side overlooks the vehicle approach from Thunderbird Boulevard. [UBC address map](https://planning.ubc.ca/sites/default/files/2024-08/V_AddressMap_Aug2024_0.pdf) and [the 2026 campus map](https://planning.ubc.ca/sites/default/files/2026-09/V_CampusMapPortrait_Sep2026.pdf) locate the row across from Eagles Park.

## Geographic controls

| Control | Result |
|---|---|
| Footprint | [UBC locations 885732d](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv/locations), [local polygon](../../References/Buildings/ubcv_buildings.geojson) edited 2024-02-20. All 53 unique projected corners matched the v016 Context GLB within 0.00016 m. This measures transfer precision only. |
| Local frame | EPSG 32610 with (481536, 5457152) m subtracted. First GIS corner (508.33100, −854.97888) m, east edge 48.0052 m, local X turned +27.93909° from grid east. The Garden frame uses +28°. |
| Height | [Building inventory](../Building_Inventory.csv) lists grade 94.3420 m and height 13.73202 m. The model preserves the 108.0741 m ridge datum. Three visible levels fit the exterior photographs. The UBC count of four includes below-grade levels in this dataset. No interior geometry was added. |
| Door | The single [entrance point](../../References/Buildings/ubcv_building_entraces.geojson) projects to (492.4903, −862.7019) m. Its distance to the west recess was 0.4537 m in [the earlier study](../../Build/Elevations/Doorways.csv). The current door reference at (492.7895, −862.5433) m lies 0.3386 m from the pin. The other eight doors follow GIS recesses and photographs. |
| Imagery | [Street View D13](https://www.google.com/maps/@?api=1&map_action=pano&pano=gPnR7lBMBFAuJ-8v5FAODA&heading=186.03&pitch=5.77&fov=84), August 2024, is 9.62 m from the proposed north route camera in [Facade_Routes.csv](../Facade_Routes.csv). These are distinct camera locations. No correction was applied to the surveyed geometry. |

## Visual checks and estimates

The [University Homes gallery](https://theuniversityhomes.ca/nine-on-the-park.html) shows the west entry sequence, the Logan corner and the rear hedged retaining wall. [Living in UBC](https://livinginubc.com/nine-on-the-park.html) documents the nine-unit Formwerks development and shows the alternating five pointed and four flat dormers from across the park. The [tilted satellite view](https://www.google.com/maps/@49.2583377,-123.2466362,87a,35y,332h,52.07t/data=!3m1!1e3) informed the hip, side gable, ridge and paired skylight pattern. D13 provided the north view including the pale roughcast, chimney cap and downpipes. Imagery informed visual choices only.

The [module](../../Scripts/RecreationStudies_Nine.py) fits individual bays to the source plan. Window divisions, doors, canopies, cast sills, Juliet rails, brick courses, rainwater fittings, gable proportions, eaves, skylight positions and garden walls are visual estimates. Four narrow trees use [existing bark and leaf assets](../Trees.md) on GIS curb extensions. Their locations and growth are estimated. They have no survey tree IDs. The nine stoops rise from sampled grade 93.148–93.763 m to an estimated shared 94.520 m threshold, with smooth collision beneath separate treads.

The precise east terrace and north trellis, vehicle ramp cut, vines and low retaining wall alignment require further work. Public pavement and trees are incomplete beyond the study. Retain in-progress status pending these checks and a street-level review of all four sides.

## Reproduction and verification

In a fresh Blender v017, call `RecreationStudies_Nine.build(scene)`, retire the old `BLD_NINE_NineonthePark_Blockout` and `NINE | Campus envelope` for presentation, register `SCANS` and export `NineMall`. The in-memory Blender 4.5.10 check yielded 13 evaluated meshes, 178,770 triangles, no triangles below 1e−10 m², 22 materials and 101 box shapes. Central rays from `NinePark` and `NineEagles` reached the new glazing and wall at 22.05 m and 20.68 m. Use the integrated version's preview and walk reports for render and controller approval.

| Suggested controller leg, Garden XY in metres | Start | Finish | Target landing Z |
|---|---|---|---|
| Public footway | −11.55735, −1039.66858 | −11.50313, −988.66861 | terrain |
| South entry | −11.55459, −1037.06958 | −6.37459, −1037.07509 | 94.520 |
| Central entry | −11.53184, −1015.67160 | −6.43184, −1015.67702 | 94.520 |

## Garden revision

The [v018 Cycles view](../Previews/v018/NinePark.png) showed conspicuously flat planting between gateposts. [EaglesHedges](../../Scripts/RecreationStudies_Hedges.py) keeps all 18 prior bounds, the four tree wells and their existing collision proxies. Rounded, irregular planting with 8,140 shoots and 40,715 folded leaves replaces two earlier mesh labels, `NINE | Hedge bodies` and `NINE | Clipped hebe tips`. Only the visual meshes should be retired. The replacement produced 189,580 triangles in a Blender 4.5.10 in-memory export check. The inspection view is `NineGardens`. Plant species, trimming profiles and placement are inferred from the exterior photographs above.
