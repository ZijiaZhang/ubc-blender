# Main Mall and University Boulevard pollinator meadows

[MeadowMall](../../Scripts/LandscapeStudies_Meadow.py) adds summer growth above existing clipped turf in five polygons. It keeps the existing ground, path edges, tree inventory and all collisions. The two inspection eyes are 1.64 m above class 17 pedestrian surfaces. They are original cameras and have no Street View fit.

## Evidence and calibration

[UBC Campus Planning](https://planning.ubc.ca/musqueam) identifies the two pollinator meadows and credits Paul Joseph’s Main Mall photograph. The [plaza location record](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/martha-piper-plaza) confirms the conversion of the east lawn. [UBC’s January 2025 update](https://planning.ubc.ca/news/lawns-living-ecosystems-ubcs-campus-embraces-biodiversity) identifies farewell-to-spring by the Reconciliation Pole and documents new seedlings on University Boulevard. [E-Flora BC](https://linnet.geog.ubc.ca/Atlas/Atlas.aspx?noTransfer=1&sciname=Clarkia+amoena+ssp.+lindleyi) informs the four cupped petals, dark throat, narrow leaves and size range. Bloom timing, density and grass species are estimates. The pale and rose-coloured mixture near the fountain is illustrative. No species list was available for that plot.

The [UBCV landscape survey](../../References/GIS/ubcv_landscape_soft.geojson) marks each piece as `LSSOFT_TYPE = Lawn` and `LS_CLASS = Meadow`. Longitude and latitude are projected to EPSG 32610, translated by the project origin (481536, 5457152) and transformed into the existing Garden frame. The exterior rings were simplified at 5 mm and rounded to 0.1 mm. The resulting simplification change before rounding was below 0.00003 m² per footprint. This is a transcription check only. GIS accuracy and the real mowing line remain unmeasured.

Roots require class 5 on the evaluated terrain and at least 0.505 m to the polygon boundary. The longest blades reach 0.238 m sideways, leaving the existing edge band unobstructed. A separate 3.34 m exclusion around the gravel ring in 1409 preserves the older [Main Mall study](../../Scripts/Mall_SouthernWalk.py). The adjacent large lawn south of the pole is outside the five survey polygons.

## Temporary export from Blender 4.5 on v018

| UBC polygon | Area in m² | Tufts | Flower heads | Seed heads |
| --- | ---: | ---: | ---: | ---: |
| 2463 | 419.46 | 2,933 | 596 | 1,387 |
| 2480 | 105.94 | 499 | 100 | 234 |
| 1409 | 284.03 | 1,795 | 548 | 706 |
| 1432 | 105.31 | 617 | 192 | 262 |
| 1475 | 371.94 | 2,614 | 908 | 978 |

The 26 grouped meshes contain 329,671 triangles. All vertices were finite and all triangle areas positive. The temporary export retained both cameras, zero colliders and the existing Wells summer foliage material. PiperBloom faces the fountain from the south pavement and PoleBloom looks northwest in the Garden frame. Each meadow uses the existing static summer shader. Gusts, individual plants and seasonal dieback remain approximate.
