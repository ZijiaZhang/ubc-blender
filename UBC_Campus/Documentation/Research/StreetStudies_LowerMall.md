# Lower Mall at West Parkade

[LowerMallWalk](../../Scripts/StreetStudies_LowerMall.py) continues the street south of University Boulevard. LowerMallRoad faces the entrance from the north and LowerMallCrossing looks across it from the west. Both cameras use 1.64 m eye height. Geometry is authored. Testing and rendered review are pending.

The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies driveway record 131, a small island near Garden −371, −353.5 and the opposite planted corner 2590. Pedestrian records 854, 542 and 428 define the walkway breaks. [Routes](../../References/GIS/ubcv_routes.geojson) 2827, 3461, 3231, 1198 and 1954 locate driveway crossings. Record numbers use zero-based file order. The north–south clearance frame is distinct from the east–west frame in the [garage study](../../Scripts/WestStudies_Parkade.py). Both are retained.

| Google Maps imagery | Returned Garden metres | Evidence |
| --- | --- | --- |
| [August 2024 south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26317944%2C-123.25615029&heading=150&pitch=-9&fov=87) | −381.301, −321.053 | Centreline, covers, acorn lighting, blue steel across entry |
| [July 2019 north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26283061%2C-123.25586456&heading=335&pitch=-8&fov=88) and [east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26283061%2C-123.25586456&heading=60&pitch=-8&fov=82) | −380.571, −367.585 | Dashed yellow paint, three overhead height bars showing 2.03 m, three white arrows, two yellow separations, curb and island |
| [August 2024 west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26248971%2C-123.25558534&heading=251&pitch=-9&fov=88) | −381.770, −411.632 | Grey herringbone access and rounded concrete kerbs |

Returned locations are approximately 2–3 m from the requested points. Differences include panorama selection. The street and island outlines are the geographic controls. The truss height, end piers, paint and light placements are inferred. The height bars reproduce the historical appearance only. The 2024 views predate redevelopment of the Lower Mall Precinct. I omitted features tied to the old buildings and retained the mapped public street.
