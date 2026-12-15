# Frederic Wood Theatre · FRWO

Exterior study for VBL10405 at 6354 Crescent Road. [Blender module](../../Scripts/NorthArts_Theatre.py) `WoodMall` has one inspection camera, `WoodFront`. The replacement includes the glazed entrance and covered promenade, the fly tower, workshop and return walls. Side and service elevations need further field review.

## Plan and roof

The [UBC footprint](../../References/Buildings/ubcv_buildings.geojson) has 24 corners. The rounded geometry follows the Garden axes, with the 27.17 m front eave on X −147.007. The glazing is recessed 2.54 m behind it. Replacing the old extrusion frees the portico for pedestrians. Retire both the FRWO mass and the preliminary CentralSkin envelope together, including old collision. The western end of the workshop extends beyond the central four-tile walking area.

Convert WGS 84 to EPSG 32610, subtract (481536, 5457152) m, then use the inverse Garden transform from [Geo.py](../../Scripts/Geo.py). Garden X points toward Barber and Garden Y up Main Mall. Coordinates below are in that frame. The building anchor is (−229.4936, 134.4703) in project east/north metres. The existing Blender shell top of 102.788 m comes from its 83.348 m grade plus the 19.44 m UBC building height. Local terrain drops over four metres from the entrance toward the shop.

The dated [NRCan surface raster](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) supports different roof levels. For each rectangular sample, transform integer Garden points back through project UTM to EPSG 3979 and take the median nearest pixel. Intervals include the first coordinate and exclude the last. Returns include parapets, vegetation and interpolation. These are estimates in metres above the project vertical datum.

| Roof | X | Y | Pixels sampled | Median Z | 5th–95th percentile |
|---|---|---|---:|---:|---|
| Front canopy | −156 to −149 | 171 to 194 | 161 | 92.618 | 92.599–92.756 |
| Auditorium | −171 to −164 | 171 to 194 | 161 | 93.463 | 92.868–93.658 |
| Fly tower | −186 to −175 | 176 to 192 | 176 | 99.914 | 99.842–100.199 |
| West shop | −205 to −191 | 180 to 194 | 196 | 91.789 | 91.727–92.302 |
| South shop | −184 to −175 | 159 to 172 | 117 | 91.672 | 91.637–92.671 |

The main tower deck is about 2.88 m below the former uniform top. Flashings and raised edges are separate. The [UBC stage section](https://faculty.arts.ubc.ca/rfedoruk/plans/FWTPlanSection1-50.pdf) confirms the high fly volume. The section gives the internal clearance, so it does not set an absolute roof elevation.

## Entrances and reference views

[UBC entrance points](../../References/Buildings/ubcv_building_entraces.geojson) use zero-based feature indices. The following table separates perpendicular wall offsets from door alignment. The 6 × 3.657 m structural rhythm, double-leaf layout, hardware and lantern dimensions were fitted visually.

| Row | Garden X, Y | Nearest modeled face | Normal offset |
|---|---|---|---:|
| 1265 main | −152.687, 194.565 | north return at Y 193.700 | 0.865 m |
| 1322 tertiary | −151.103, 172.032 | south return at Y 171.760 | 0.272 m |
| 1323 exit | −149.420, 172.583 | east glass at X −149.550 | 0.130 m |
| 1324 exit | −149.684, 190.574 | east glass at X −149.550 | 0.134 m |

The 1323 and 1324 points differ from the two centered bay openings by approximately 1.01 m and 1.30 m along the facade. The single-leaf counts in those records conflict with visible paired doors. The model uses pairs as photographed. Nine service doors follow nearby GIS locations with estimated sizes. Records 184, 1280, 1281 and 1325 are ambiguous or distant from the matching wall, and were omitted.

- [UBC Theatre and Film](https://theatrefilm.ubc.ca/about/plan-your-visit/) provides a [May 2024 oblique photograph](https://theatrefilm.ubc.ca/wp-content/uploads/sites/21/2024/05/PXL_20240514_185645866-1024x768.jpeg) of the entrance corner, timber doors, projecting canopy and lamps.
- [West Coast Modern League](https://westcoastmodern.org/places/ubc-frederic-wood-theatre/) photographs by S. Gairns show both end bays, the dark wooden lattice and raised maple beds. The UBC [University Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/fredwoodtheatre/) describe the concrete exterior and screen over glass. No photography is embedded in the geometry.
- [UBC Studios panorama R09](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDag-KXCA&heading=246.33&pitch=7.38&fov=84) uses the existing [campus observation](../Campus_Observations.csv) from July 2019. The recorded ray from Garden (−139.2995, 182.2490) reaches the survey eave at 7.73 m. The project [review route](../Facade_Routes.csv) east pose is 3.03 m away from the original panorama location. This measures viewpoint separation only. Live Street View and [3D satellite](https://www.google.com/maps/@49.2680534,-123.2569582,76a,35y,278h,50t/data=!3m1!1e3) were unavailable to the research tool. No Google offset was applied.
- [UBC planting beds](../../References/GIS/ubcv_landscape_soft.geojson) 2888 and 2893 and [tree records](../Tree_Inventory.csv) 1741 and 322 establish the two floating maple rims. The globe lights, bench, racks and concrete joints follow the photographs. Locations away from the two beds, weather stains and groundcover are estimates.

## Module checks

Blender 4.5.10 linked the original v014 frame, FRWO, materials and SEC_003_013 and SEC_004_013 terrain into a blank session. All twelve generated meshes passed Blender mesh validation. Godot stream conversion in memory produced 117,992 triangles, 25 valid box shapes and 9,137,760 payload bytes. The central camera ray hits the glazing at 13.09 m. The three proposed approach centerlines clear the nearest module box by 0.690 m, 1.075 m and 0.707 m at 101 samples each. Renderer inspection and whole-scene controller results belong to the integration batch. The service side and rear lack the photographic verification needed for full exterior approval.
