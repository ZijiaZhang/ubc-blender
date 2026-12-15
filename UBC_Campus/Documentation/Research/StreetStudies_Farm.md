# Ross Drive and the farm market

[FarmWalk](../../Scripts/StreetStudies_Farm.py) covers the service lane between Ross Drive and the market entrance. FarmDrive looks across the footway at the UBC Farm marker. FarmGate looks from beside the parking spaces at the entrance kiosk. Both cameras use 1.64 m eye height. Geometry and camera settings have been authored. Testing and rendered review are pending.

The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies hardscape records 766, 742 and 750 and [routes](../../References/GIS/ubcv_routes.geojson) 7316, 1224/1225, 473/2696 and 2618/2689. Records use zero-based file order. Route 7316 begins at Garden 229.49, −2146.36. The module uses a rotated metric frame along that axis. The [UBC Farm market guide](https://ubcfarm.ubc.ca/files/2019/02/2019-UBC-Farm-Saturday-Farmers-Market-Vendor-Guide.pdf#page=8) supplies the Ross Drive address.

| Google Street View in August 2024 | Returned Garden metres | Evidence |
| --- | --- | --- |
| [Ross Drive](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25137316%2C-123.23697295&heading=277&pitch=-8&fov=91) and [farm turn](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25137316%2C-123.23697295&heading=216&pitch=-7&fov=83) | 235.725, −2140.328 | Navy plaque, sidewalk carried across drive, short hold line, inlay at Scholars Greenway, dark lights and four short posts |
| [Drive west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25109875%2C-123.23723164&heading=209&pitch=-9&fov=86) and [back toward Ross](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25109875%2C-123.23723164&heading=27&pitch=-8&fov=78) | 202.384, −2161.941 | Four broad crossing bars, three timber rails, galvanized footings, lane-edge leaf litter and stop sign |
| [Field entrance](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25090505%2C-123.23769666&heading=180&pitch=-9&fov=88) | 178.553, −2179.809 | Green gabled kiosk, timber frame and pale notices beside open passage |

The last view returned about 27 m from the requested point, on the accessible drive. Other offsets were roughly 5 m. Camera changes include selection of the nearest panorama. Survey geometry controls the road. Fence lengths, post spacing, kiosk position and sign sizes are estimated. The kiosk notices use coloured relief. Temporary construction signage and market vehicles were omitted.
