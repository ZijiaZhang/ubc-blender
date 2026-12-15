# Tamarack House · 6230 Thunderbird Boulevard

The [UBC Properties Trust project](https://ubcproperties.com/project/tamarak-house/) identifies the Raymond Letkeman Architects building at Thunderbird and East Mall as a four-storey block with a courtyard. [UBC Facilities](https://facilities.ubc.ca/resources/tamarack-house/) confirms the address and construction year of 2006. The GIS maximum floor count of five includes non-visible floors. [ThunderbirdHomes_Tamarack.py](../../Scripts/ThunderbirdHomes_Tamarack.py) models four exterior levels and no interiors.

## Limits of the evidence

- The [UBC Properties Trust oblique](https://ubcproperties.com/wp-content/uploads/2023/08/Tamarack-House-1-1024x768.jpg) shows both street sides, staggered low eaves, brick lower bays, tall upper windows, balcony railings and tree cover. The [Village Gate Homes photo](https://www.villagegatehomes.com/wp-content/uploads/2012/01/001-4.jpg) supports the three-light upper screen, raised masonry around the two stacked balconies, dark gray horizontal siding, inset entry, planted island and stone address marker. The [property banner](https://www.villagegatehomes.com/wp-content/uploads/2012/01/Tamarack-House-Banner-Photo-1024x320.png) uses the same perspective as UBC's oblique.
- The owner's [first-storey plan](https://www.villagegatehomes.com/wp-content/themes/villagegatehomes2022/images/buildingplans/tamarack-house-1.png) and [fourth-storey plan](https://www.villagegatehomes.com/wp-content/themes/villagegatehomes2022/images/buildingplans/tamarack-house-4.png) confirm the lobby between the two apartment wings and the projecting bays. These plans are diagrammatic. Dimensions come from the UBC footprint and estimates of façade proportions.
- Keep the building under review. The west and courtyard elevations, balcony count, surface wear, step dimensions, planting, and exact rooftop vent layout still need dedicated photographic checks. Neither external photo supplies a surveyed camera pose. No Google-derived geometry or textures are included.

## Geometry and pedestrian paths

VBL10159 is anchored in SEC_007_009. The [UBC building perimeter](../../References/Buildings/ubcv_buildings.geojson) provides 86 corners after Phase 1 sub-centimetre cleanup. Roof datum is 110.1308 m. The maximum 3D difference from the v014 shell at survey vertices was 0.000132 m. This tests the transform from EPSG 32610 through the 28° Garden frame. It does not establish absolute positional accuracy.

The [UBC entrance point](../../References/Buildings/ubcv_building_entraces.geojson) at Garden (62.69460, −993.48267) is 1.748 m inside the perimeter. Recessing the lobby beneath the overhang preserves the point on the doorway axis. The modeled glazing sits 0.078 m in front of that axis. The threshold reference is 95.4303 m, 24 mm above the local TIN. The [routes layer](../../References/GIS/ubcv_routes.geojson) distinguishes the western stair approach from the eastern ramp. Both paths follow the outline of [hard surface 469](../../References/GIS/ubcv_landscape_hard.geojson) around [lawn 1328](../../References/GIS/ubcv_landscape_soft.geojson). Three estimated 89.6 mm risers have a continuous sloping collider. The ramp follows the graded TIN.

## Reproduction

Use Blender 4.5 with `-b --factory-startup --python-exit-code 1 -P Scripts/ThunderbirdHomes_Check.py -- --tamarack` from UBC_Campus. The [isolated check](../../Scripts/ThunderbirdHomes_Check.py) links the original terrain and shell without saving changes. It evaluated 209,663 triangles and nine collision objects. All 504 vertical clearance casts along the two approaches and the entrance passed. It also checked the first 8 m of the two camera sightlines against these solids. The build report contains the eight individual route segments with local elevation references for separate Godot tests.

The collection is tagged `TamarackMall`. Archive both the original TAMK block and its campus envelope before rendering or enabling collision in the assembled scene. Use `TamarackEntry` and `TamarackCorner` to inspect the street and the northeast corner.
