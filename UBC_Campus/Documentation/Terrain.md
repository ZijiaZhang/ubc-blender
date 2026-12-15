# Point Grey elevation grids

## Attribution and scope

Terrain and surface elevations are derived from Natural Resources Canada’s [High Resolution Digital Elevation Model Mosaic, CanElevation Series](https://open.canada.ca/data/en/dataset/0fe65119-e96e-4a57-8bfe-9d9245fba06b), retrieved 12 December 2026. **Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada/).** Retain this credit and link with derived releases. The licence allows adaptation, distribution and commercial reuse with attribution. It excludes unauthorized third-party rights and official marks. Do not imply government endorsement.

The source is the [NRCan STAC tile 2_3-mosaic-1m](https://datacube.services.geo.ca/stac/api/search?bbox=-123.284,49.222,-123.20,49.29&collections=hrdem-mosaic-1m&limit=100) with separate LiDAR ground and surface products. The tile’s catalogue date covers a large area. At all seven test points below, native ground and surface values each matched the corresponding cell in [BC-Lower_Mainland_2016-1m](https://datacube.services.geo.ca/stac/api/search?bbox=-123.284,49.222,-123.20,49.29&collections=hrdem-lidar&limit=100) exactly. The latter record is dated 12 September 2016. **Treat the local survey as 2016 vintage** pending verification of individual areas. Recent construction, demolition, excavation and canopy changes may differ substantially. [City of Vancouver 2022 classified LiDAR](https://opendata.vancouver.ca/explore/dataset/lidar-2022/information/) is a candidate for later checks. Sample ZIP requests returned HTTP 403, so no City points were incorporated.

## Grid contract

Both files are single-band Float32 GeoTIFFs under `References/Terrain/`. The native 1 m Canada Atlas Lambert grid (EPSG:3979) was cropped and bilinearly resampled into WGS 84 / UTM zone 10N (EPSG:32610). No vertical offset was applied. The elevations are orthometric metres relative to CGVD2013. The 2 m sample pitch describes spacing only. Vertical and horizontal accuracy have not been independently surveyed.

| Grid | Meaning | Valid cells | NoData | Height range (m) |
| --- | --- | ---: | ---: | ---: |
| `dem.tif` | Bare-earth terrain | 7,560,605 | 3,678,819 | −2.128 to 102.192 |
| `dsm.tif` | Upper surface including vegetation and buildings | 7,767,453 | 3,471,971 | −2.304 to 157.793 |

The 3,136 columns run east and the 3,584 rows run south. Outer bounds are 479360–485632 m E and 5452288–5459456 m N. The centre of zero-based cell `[row, col]` is `(479361 + 2 × col, 5459455 − 2 × row)`. The requested WGS 84 area (−123.277 to −123.206, 49.228 to 49.282) fits with at least 472 m of padding. Subtract the project origin only when placing assets in Blender.

Mask **−32767** before sampling or differencing. A four-neighbour connected-component check found one large edge-connected DTM void and two small enclosed coastal voids of 148 and 1 cells. Adjacent valid elevations reach at most 1.12 m. The TIFFs preserve these gaps explicitly. Negative elevations can be valid. Water returns and interpolated water surfaces do not establish bathymetry, tide level or a precise shoreline. Any flat ocean or submerged skirt in the scene is a visual convention.

Use `dsm − dem` on mutually valid cells only. An inset footprint and robust quantiles reduce edge mixing. Check large outliers, newer buildings, tree crowns, rooftop plant and steep sites against independent measurements. Differences can be negative near mixed surfaces. Neither a roof survey nor a floor count can be inferred from a single cell.

## Reproduction and checks

From the workspace root, run `.\\.venv\\Scripts\\python.exe UBC_Campus\\Scripts\\Generate_Terrain.py` with Python 3.12, NumPy, Rasterio, Requests and certifi. Cached native crops and the STAC record support offline rebuilds. Use `--refresh` to fetch current source blocks. Archive existing crops first if exact historical replication matters. Each generated raster is reopened and compared to the computed array before replacing its previous version. `terrain_info.json` records the download URLs, SHA-256 file hashes and coverage statistics.

These spot checks report the **containing 2 m pixel** after reprojection. The year comparison above used the 1 m native grids before reprojection. This tests data lineage and sample placement only.

| Longitude | Latitude | Terrain (m) | Surface (m) |
| ---: | ---: | ---: | ---: |
| −123.2500 | 49.267 | 87.75 | 109.54 |
| −123.2472 | 49.263 | 96.41 | 105.36 |
| −123.2490 | 49.257 | 80.09 | 91.29 |
| −123.2350 | 49.246 | 56.42 | 72.05 |
| −123.2200 | 49.240 | 33.36 | 50.24 |
| −123.2320 | 49.275 | 44.53 | 58.63 |
| −123.2580 | 49.267 | 79.12 | 108.72 |
