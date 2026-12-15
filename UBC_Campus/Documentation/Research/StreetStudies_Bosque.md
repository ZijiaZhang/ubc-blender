# Bosque walk and Pride terrace

[BosqueWalk](../../Scripts/StreetStudies_Bosque.py) extends [the Knoll](StreetStudies_Knoll.md) past the northern end of University Commons, following East Mall to Agricultural Road. The western drive, oak grove, ramped lawn corner and Nest arrival occupy parts of SEC_005_012 and SEC_005_013. Coordinates are in Garden metres.

**Production status** — Blender geometry, Godot material identifiers, contact proxies and cameras are authored. Testing and image review remain pending.

## Site control

[UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies the footprints. [Driveway 170 and pedestrian surface 692](../../References/GIS/ubcv_landscape_hard.geojson) define the entries. [Landscape polygons](../../References/GIS/ubcv_landscape_soft.geojson) 2735, 2737, 2743, 2758, 2761, 2766, 2792, 2798, 2804 and 2815 define the islands, L-shaped wall and narrow diagonal paths. The survey bollards remain in the original access layer. [Routes](../../References/GIS/ubcv_routes.geojson) 970, 971, 980, 2183, 2249, 3897–3899, 3940, 5332–5333, 5688, 5694, 6400, 7029 and 7031 locate the main walking corridors. Route IDs are zero-based file positions.

The table gives the returned panorama geotag in the campus frame. The offset measures displacement from the requested Street View location. The imagery has additional unquantified registration uncertainty.

| Reference | Returned Garden position | Offset | Visible details |
| --- | --- | ---: | --- |
| [UBC Studios, July 2019, east from East Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26675507%2C-123.25128143&heading=48&pitch=-5&fov=94) | 119.615, −139.986 | 1.385 m | Trench, pale connection, triangular lawn, saucer lamp, low bench and access doors |
| [UBC Studios, July 2019, southwest from inside the grove](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26713657%2C-123.2508921&heading=224&pitch=-6&fov=90) | 167.674, −117.297 | 2.117 m | Plain grey path, inspection lid, older globe standards, mature trees and worn grass |
| [July 2019, west along the seat wall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26697008%2C-123.25075574&heading=240&pitch=-5&fov=87) | 171.023, −129.990 | 8.624 m | Concrete return with metal clips, waste station, painted wall, terrace glass and cafe seats |
| [Same panorama, facing the north stairs](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26699728%2C-123.25059088&heading=170&pitch=1&fov=82) | 171.023, −129.990 | Same capture | Handrails, dark tread inserts, 13 colour bands and elevated patio |
| [June 2022, west elevation](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26686105%2C-123.25077561&heading=59&pitch=-2&fov=76) | 158.388, −148.066 | 1.23 m | Mural return, glazed railing and two flights separated by a landing |
| [Autumn 2020, facing south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26718491%2C-123.25153991&heading=153&pitch=-7&fov=71) | 120.565, −89.273 | 6.441 m | Three main bollards, route blade, twin access signs, slow signs, pale brick bond, lighting, channel and exposed stones |
| [Facing north from the same point](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26718491%2C-123.25153991&heading=330&pitch=-7&fov=85) | 120.565, −89.273 | Same capture | Pavers give way to concrete and a narrow yellow stripe with raised curbs |

The [earlier Google drive-through](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2670073%2C-123.2515849&heading=138&pitch=-7&fov=89) depicts continuous asphalt south along East Mall. The 2019–2022 imagery shows the contemporary pedestrian plaza, consistent with the later GIS. The model preserves the north road and uses a buff and grey running bond for the pedestrian approach. The [official location library](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons) notes that picnic tables may occupy the northern end. Three temporary tables represent one possible layout.

## Nest interface

[UBC News](https://news.ubc.ca/2018/10/ubc-officially-unveils-pride-installation-at-heart-of-campus-today/) identifies the painted wall as UBC's 2018 Pride installation. The [campus-aligned aerial](https://www.google.com/maps/@49.2669364,-123.2506190,66a,35y,332h/data=!3m1!1e3) locates the small raised patio in the gap between LIFE and the northwest Nest entrance. Both exposed concrete faces carry the 13 horizontal bands, ordered from black and brown through rainbow colours to the light blue, pink and white sequence photographed on the lower face.

The raised terrace occupies x = 166.053–173.778 m, y = −149.511 to −145.339 m. Its top at 87.548 m matches the adjacent Nest forecourt. West stair landings at 86.081 and 86.848 m follow the adjacent Nest stair study. The north stair rises from 85.94 m with twelve treads. The east limit is x = 179.46 m. Glass panels, anchor shoes, cafe furniture, stair nosings, tubular rails and wall paint are separate from the connecting structural surfaces. The translucent guard uses the material name **Bosque | Patio guard glass** for the Godot packer. The exact patio extents, stair counts, rail details, finishes and furniture positions are estimated. The underlying terrain smooths the elevation break and may intrude along stair returns. Camera definitions include BosqueGate, BosqueLawn, BosquePath and PrideTerrace.
