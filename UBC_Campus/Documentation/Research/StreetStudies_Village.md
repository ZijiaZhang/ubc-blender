# Webber Lane and Shrum Lane

[VillageWalk](../../Scripts/StreetStudies_Village.py) brings both ends of the retail street up to the existing [Village Lane crossing](StreetStudies_Wesbrook.md). VillageApproach faces east along Webber. VillageCrossing faces north from Birney Avenue. Both cameras sit 1.64 m above terrain. Geometry and camera settings are authored. Testing and rendered review remain pending.

The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies the street and bay outlines in hardscape object 197, paths 586, 644, 754 and driveway 30. [Routes](../../References/GIS/ubcv_routes.geojson) 2478, 2489–2491, 2624 and 2625 give the centre lines. Crossing references 2980/2981, 1392/1741 and 5147/5148 locate the three western and southern interfaces. Survey references use zero-based file positions unless an object number is given.

| Google Street View in August 2024 | Returned Garden metres | Evidence |
| --- | --- | --- |
| [Webber east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25422961%2C-123.23636433&heading=63&pitch=-10&fov=89) and [west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2543528%2C-123.23601305&heading=247&pitch=-11&fov=88) | 418.193, −1879.172 and 447.543, −1882.158 | Concrete edge bands, pedestrian figures on short graphite bollards, dark herringbone, tan crossing insets and a stop plate |
| [Shrum north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25420328%2C-123.23582832&heading=331&pitch=-10&fov=89) and [south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25386233%2C-123.23554929&heading=151&pitch=-9&fov=89) | 450.850, −1903.213 and 450.953, −1944.181 | Repeated charcoal breaks, pale bands, yellow-brown western and dark eastern bay paving |
| [Birney Avenue](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25355678%2C-123.23531481&heading=328&pitch=-9&fov=91) | 454.910, −1985.662 | Two rose tactile panels, short white stop bar, hanging flowers, low-arm light and purple banner |

The returned panoramas were within about 5 m of the requested locations. The difference includes panorama selection. Surveyed edges take precedence. Paint, block scale, banner pole spacing and tactile studs are inferred. This pass leaves movable waste containers, parked vehicles and storefront signage out of the street geometry.
