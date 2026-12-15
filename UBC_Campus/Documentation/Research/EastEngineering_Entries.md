# Engineering Student Centre, Frank Forward and EDC entrances

[Entry refinements](../../Scripts/EastEngineering_Entries.py) · EngineeringEntries · VBL10073, VBL10044 and VBL10064

## Registration audit

The [UBCV entrance layer](../../References/Buildings/ubcv_building_entraces.geojson) is indexed from zero here. The previous Forward script uses one-based entrance numbers. Positions below refer to the exterior door group centres, excluding handle projection. Comparison uses the EPSG 32610 origin (481536, 5457152), the Garden frame and the south roof edge of [ESC](../../References/Buildings/ubcv_buildings.geojson) to recover its final 0.21° local rotation.

| Door group | GIS rows | Model discrepancy in plan |
|---|---|---|
| ESC courtyard | 479 | <1 mm |
| ESC west | 1185 | 0.099 m |
| ESC east service | 1181, 1180, 1154 | 0.076, 0.095, 0.127 m |
| ESC upper gallery | 1183 | 0.048 m |
| ESC under stair | 1182 | 1.021 m in the recess |
| ESC north | 1153 | 3.454 m to the outer wall |
| Forward main pair | 1271 | 0.187 m |
| Forward accessible | 376 | 0.165 m |
| Forward service | 132, 133 | 0.661, 0.545 m |

ESC 1184 and Forward 1347–1350 lack confirmed exterior matches. The north opening and two southeast service entrances need field checks. No additional service doors have been inferred from these uncertain points. The 2019 [F19 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9MagRA&heading=150.5&pitch=12.88&fov=84) projects to Garden (−181.380, −583.034). The new sheltered camera has a different vantage point to inspect the stairs and door frames.

## Exterior work

- [Urban Arts Architecture](https://www.urban-arts.ca/engineering-student-centre-1) photographs MKPhoto-3053, 3211 and 3618 show a solid service door beneath the ESC flight, the vent, light guard infill and courtyard wall bracket. [UBC's courtyard record](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/engineering-student-centre-esc-courtyard) also shows the stair approach. The model extends the gallery landing by 1.329 m to reach the existing service wall. New guard returns, post plates, wall grilles, catch drain and threshold strip are fitted estimates. The upper deck at 97.873 m is 18 mm below the landing. The 23 staircase risers and their earlier support geometry remain in place.
- The [2017 exterior photographs](https://www.builtraincity.com/buildings/2017/10/16/frank-a-forward-building) show the recessed entrance, darkening along the parapet, and red blocks at the base of the relief. Added details include hairline formwork joints, bronze meeting stiles, hinges, pull bars and tread grooves. Hardware dimensions and wear patterns are estimates. The remaining stairwell and entry recesses need current photographs.
- The v017 Cycles view showed dark triangles breaking through the approach. Each of the existing 226 paving panel outlines is clipped against the evaluated SEC_005_010 terrain triangles. The resulting 653 fragments cover 170.1806 m² in plan, with a 14.5 mm visual finish and separate cut edges. The underlying terrain collider remains continuous. The original visual object `Forward | Concrete approaches` needs to be hidden when the replacement is enabled.

- The earlier [EDC](EastEngineering_Design.md) previews [DesignFront](../Previews/v018/DesignFront.png) and [DesignStair](../Previews/v018/DesignStair.png) revealed turf between the glazing and path and a gap between the canopy soffit and the outer ends of the timber shade. Added a small paved return around the lower glazing and west flight, a slot drain along the existing east apron and zinc outriggers under both end brackets. These details are fitted estimates. EngineeringBeds handles the related vegetation masks.

The isolated Blender 4.5.10 test used the real linked terrain, Garden frame, ESC block, materials and v017 paving. Both new camera centre rays hit the module, at 7.83 m for ForwardEntry and 7.38 m for StudentLanding. All eleven meshes passed a positive triangle area check. An in-memory run of the street export stream produced 18,467 triangles, 14 materials and 1,428,996 bytes, with seven additional colliders. Check integrated previews and walking logs separately.
