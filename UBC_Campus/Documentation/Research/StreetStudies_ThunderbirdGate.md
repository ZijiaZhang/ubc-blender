# Thunderbird Boulevard at the Totem Park turnaround

[ThunderbirdGateWalk](../../Scripts/StreetStudies_ThunderbirdGate.py) takes the western loop of road surface 769 from the [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv). [Crossing legs](../../References/GIS/ubcv_routes.geojson) 596, 3336, 1783 and 3509 link hardscape 803 on the court side to 449 on the island and 625 to the north. The centre shifts less than 25 cm in Garden x across both lanes, although the south lane crosses it at a slant. The model interrupts all four curb edges and skews the concrete bands to follow the south carriageway. The existing island path and basketball court remain in place.

| Google Maps imagery | Returned Garden metres | Evidence |
|---|---|---|
| [August 2024, west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25814406%2C-123.25165210&heading=241&pitch=-8&fov=91) | −356.705, −976.060 | Three yield triangles, pale concrete crossing, raised white dots, globe lamps and narrow island trail |
| [August 2024, east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.25805032%2C-123.25171567&heading=94&pitch=-8&fov=91) | −366.826, −978.771 | Pedestrian sign, red and yellow hydrant, low timber seats on dark supports beside the courts |

The returned points differed from requested positions by approximately 5.3 m and 2.9 m. Fixture offsets, bench lengths, panel joints, warning stud pitch, curb height and the degree of similarity between the two crossings are estimated. The crossing follows the underlying terrain without replacing its vertical profile. Both ThunderbirdGateRoad and ThunderbirdGateCrossing use 1.64 m eye height. Testing and render review remain pending.
