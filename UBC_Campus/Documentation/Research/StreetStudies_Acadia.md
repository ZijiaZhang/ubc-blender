# Acadia Road at Fairview Place

[AcadiaRoad](../../Scripts/StreetStudies_Acadia.py) covers the Acadia–Fairview Place crossing and the roundabout at Crooked Branch Road. The northern Toronto Road connection lies beyond this release. **Production status** — geometry and 1.64 m pedestrian cameras authored, testing and rendered review pending.

The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) provides the two sides of hardscape 197, the curved sidewalk 574 and the short sidewalk 577. [Route](../../References/GIS/ubcv_routes.geojson) positions 1900, 1910 and 1905 fix the Fairview Place walk. Routes 4995–4996 and 7601 define the two sides of the roundabout, with 7632 and 6717 extending east. Route positions are zero-based.

| Google Street View, May 2023 | Returned Garden metres | Observations |
| --- | --- | --- |
| [Fairview Place west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26342232%2C-123.23587471&heading=242&pitch=-10&fov=87) | 931.693, −997.216 | Slit bars, broad stop line, stop plate and shallow curb return |
| [Southbound](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26342232%2C-123.23587471&heading=157&pitch=-7&fov=84) | Same capture | Yellow approach, broken arc, roundabout yield plaque, maximum 30 and curved walk |
| [Island](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26323562%2C-123.23573748&heading=74&pitch=-9&fov=90) | 929.710, −1016.925 | Concrete collar, grey setts, raised planting lip, three shield signs, weeds, iron covers and eastern zebra |
| [Northbound](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26309049%2C-123.23559841&heading=334&pitch=-7&fov=84) | 932.542, −1038.218 | Seven bars, walk signs, yellow stripe and grass pockets |

The east connection has a route and visible crossing but lacks a complete road polygon at the edge of the release. The crossing stops near the photographed apron. The model uses a radial bond in place of an unresolved sett pattern. Heights, rail and plate dimensions, bar wear and planting density are estimates. Geotags have unknown registration error. The island and signs have box proxies. AcadiaCrossing looks north over Fairview Place. AcadiaDrive looks toward the island from the south.
