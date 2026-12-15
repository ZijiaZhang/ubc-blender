# Recreation Centre North · RCN · VBL10441

[RecNorthMall](../../Scripts/RecreationStudies_RecNorth.py) models the exterior of 6140 Student Union Boulevard, including the open public passage between its two lower wings. The [2025 UBC project record](https://ubcproperties.com/project/recreation-centre-north/) places the centre north of UBC Life. The anchor is in SEC_005_013, and the eastern service end extends into SEC_006_013.

## Exterior evidence

- [SHAPE's permit drawings](https://planning.ubc.ca/sites/default/files/2022-06/220303%20-%20UBC%20REC%20NORTH%20-%20Re-Issued%20for%20DP%20-%20Architectural.pdf) establish the inset north vestibule, open passage, angled service undercroft, west stair and southeastern plant terrace. See A2.00–A2.04 on pages 6–10 and A3.00–A3.01 on pages 11–12. [UBC's planning record](https://planning.ubc.ca/rec-north) dates the drawings. [UBC Recreation](https://recreation.ubc.ca/home/activate-ubc/) confirms public access to the exterior passage.
- [UBC Properties Trust photographs](https://ubcproperties.com/project/recreation-centre-north/) show the completed exterior. DSC3366 and DSC2336 show the deep west curtain-wall fins, circular cycle stands, eight-step approach and ribs of varying pitch. DSC3331 shows recessed glazing on the Life side. DSC2293 and DSC2343 show the metal soffit, illuminated edges and pale panelled return. DSC3684 shows the continuous band of glass above the north walk.
- [UBC Studios’ September 2026 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhBFAYD-SElUIYOK4NCuNjun&heading=188&pitch=7&fov=84) confirms the northeast louvre, blue marker, ribbing and deep reveal. The [oblique satellite view](https://www.google.com/maps/@49.2669758,-123.2505445,166a,35y,39.47t/data=!3m1!1e3) informed the pale roof, four penetrations, west hatch and southeast terrace. Other available west and north panorama dates predate the building. Image and map coordinates provide visual references only.

## Geographic fit

The module reads the six existing roof vertices and compares them to the [UBC polygon](../../References/Buildings/ubcv_buildings.geojson) in Garden metres. The UTM origin is (481536, 5457152) m, EPSG 32610. The Garden frame translates by (10.44009164, 55.54872128) m and rotates +28°. The [UBC building record](../Building_Inventory.csv) gives a nominal 20 m building height and model grade 85.4569 m. The fitted exterior crest is 105.4569 m. The permit calls out top of roof at 104.190 m. A parapet or different height datum could account for 1.267 m. The exact roof falls, cladding, fixture dimensions and west landscaping remain estimates.

The six [UBC entrance points](../../References/Buildings/ubcv_building_entraces.geojson) control placement. Offsets below are horizontal distances from rounded GIS points to the model's door references, with no claim of survey-level vertical accuracy. These points were used during fitting, so residuals measure consistency with the input.

| Opening | Garden X (m) | Garden Y (m) | Fitted Z (m) | XY offset (m) |
|---|---:|---:|---:|---:|
| North main, four leaves | 216.148 | −37.012 | 85.769 | 0.000 |
| Southeast | 262.574 | −68.859 | 87.691 | 0.009 |
| Northeast | 289.208 | −28.373 | 86.432 | 0.000 |
| South exit | 252.917 | −68.859 | 87.691 | 0.020 |
| South secondary | 213.886 | −66.576 | 87.690 | 0.000 |
| West secondary | 209.420 | −69.488 | 87.690 | 0.000 |

[UBC pedestrian routes](../../References/GIS/ubcv_routes.geojson) locate the main walk at Garden X 221.46–221.82 m and support the recessed south threshold. The permit shows a projecting vestibule here. The model follows the current pins. The north plan threshold of 84.805 m falls below today's model terrain of 85.249 m. The model raises this doorway to 85.769 m to meet the fitted paving. The south threshold is about 0.09 m above the 87.600 m plan level. A 3.316 m low spot in the underlying terrain required a separate supported deck. The original terrain remains intact.

## Checks and remaining work

The in-memory Blender 4.5.10 check over v018 found 12 evaluated meshes, 100,531 triangles, no triangles below 1e−10 m², 108 box contacts and one continuous walk mesh. The two sightlines reached the new glazing and shell at 28.30 and 27.29 m. The Blender build reports 515 panel sections, 2,337 vertical folds, 214 panes and 12 cycle stands. The public passage, main door and southern approach have proposed controller legs in the build report. The integrated preview and controller logs determine final review status.

Retire both the v006 ground shell and prior RCN envelope when loading this module. The service court, exact stair and rail profiles, southwest vestibule depth, final mechanical roof configuration, lettered notices, pavement beyond the apron and east retaining edges still need field review. Exterior-only scope applies throughout.
