# Agricultural Road at Lower Mall

[LowerAgricultural](../../Scripts/StreetStudies_Lower.py) continues the [West Mall stair](StreetStudies_AgriculturalWest.md) through the Ponderosa lawns to the Lower Mall crosswalk. It occupies SEC_003_012 and SEC_004_012. **Production status** — geometry and cameras authored, testing and rendered review pending.

## Location and surface evidence

[UBC's corridor history](https://planning.ubc.ca/agricultural-road) describes the route connecting Lower Mall and East Mall. The [UBC survey release](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) controls alignment. [Hardscape](../../References/GIS/ubcv_landscape_hard.geojson) polygons 197 and 607 define the road and west sidewalk between driveways 146 and 149. Pedestrian polygon 649 defines the long shaded path. [Routes](../../References/GIS/ubcv_routes.geojson) 1884 and 6305 divide the marked crossing at road centre. Routes 6344–6347 cover Agricultural Road, with 2559, 2589, 2591 and 6826 at the intermediate fork. Route references are zero-based file positions.

The panorama offsets measure the distance from requested viewpoint to returned geotag. All locations are Garden metres. The camera registration adds unknown error.

| July 2019 panorama | Returned position | Offset | Visible evidence |
| --- | --- | ---: | --- |
| [North on Lower Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26494634%2C-123.25756641&heading=335&pitch=-12&fov=89) | −374.624, −101.773 | 2.445 m | White bar and teeth, yellow centre line, asphalt patch, tower 5, paired street blades, low fluorescent marker and lawn boulder |
| [South on Lower Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26494634%2C-123.25756641&heading=155&pitch=-10&fov=89) | Same capture | Same | Southern approach stripe and two teeth, curb drains, western driveway, red hydrant and lamps |
| [East toward Ponderosa](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26494634%2C-123.25756641&heading=63&pitch=-4&fov=85) | Same capture | Same | Rounded blue help tower, plain asphalt path and rounded granite at lawn edges |
| [West from the fork](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26513334%2C-123.25703339&heading=243&pitch=-5&fov=87) | −332.942, −101.275 | 0.095 m | Opposing boulders at the fork, dark cast lamp standards and worn path shoulders |
| [East from the fork](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26513334%2C-123.25703339&heading=58&pitch=-7&fov=89) | Same capture | Same | Unjointed surface, narrowing toward the west-facing stair |
| [Toward the lower stair](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26522871%2C-123.25675282&heading=64&pitch=-4&fov=85) | −310.743, −102.504 | 1.248 m | Return rail, dark stones along the bed and soil wear on the south side |

## Model interpretation

The asphalt follows the actual triangulated hardscape, clipped at Garden x = −374.967 to −293.255 m. The end leaves 5 mm at the earlier stair landing. The coarse stone, surface wear, utility and sign fittings, exact lamp spacing and patches are interpreted from the photographs. Existing terrain supplies walking contact. New boulders, lamps, markers, tower and hydrant have separate box proxies.

LowerCrossing faces tower 5 from the west sidewalk. PonderosaWalk looks west from the intermediate fork. Both use an eye height of 1.64 m. The signs reproduce legible street names. Small secondary inscriptions remain unresolved.
