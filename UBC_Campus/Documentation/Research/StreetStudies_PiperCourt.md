# Martha Piper Plaza at pedestrian height

[PiperCourt](../../Scripts/StreetStudies_PiperCourt.py) refines the corners of [PiperPlaza](StreetStudies_Piper.md). The 2022 panoramas show lamps offset over the walking paths on arms from grass, with perpendicular bilingual signs at two opposite corners. The original four lamps stood in the paving with the lenses centred over the masts. The four moves are approximately 3.18, 3.16, 2.78 and 2.13 m, clockwise from the southwest.

## Street View readings

The coordinates in the last column are the returned camera tags projected to Garden metres. Google sometimes selected a different point from the requested pin. These measurements associate a view with a particular corner. Surveyed lawn edges give better horizontal control than apparent camera range.

| UBC Studios view | Returned pin and panorama | Garden x, y |
| --- | --- | --- |
| [June 2022 looking east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26489495%2C-123.25262744&heading=62&pitch=-8&fov=90) and [northeast](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26489495%2C-123.25262744&heading=23&pitch=0&fov=71) | 49.2648951, −123.2526277 • CIHM0ogKEICAgICOh9-FIw | −63.009, −275.977 |
| [July 2019 southeast](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26475961%2C-123.25254778&heading=87&pitch=-5&fov=82) | 49.2647579, −123.2525677 • CIHM0ogKEICAgIDa_efeywE | −66.367, −291.482 |
| [June 2022 west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26475586%2C-123.25296577&heading=242&pitch=-4&fov=87) and [northwest](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26475586%2C-123.25296577&heading=294&pitch=5&fov=58) | 49.2647489, −123.2529756 • CIHM0ogKEICAgICOh5_0oQE | −92.996, −278.344 |
| [July 2019 southwest](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26465648%2C-123.25289996&heading=175&pitch=-7&fov=88) | 49.2646599, −123.2529015 • CIHM0ogKEICAgIDa_cjNWg | −92.919, −289.612 |
| [July 2019 north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26488671%2C-123.25285461&heading=345&pitch=-6&fov=108) | 49.2648892, −123.2528465 • CIHM0ogKEICAgIDavejlwQE | −77.349, −269.035 |

The east views resolve the round access cover near the meadow, the blue call post and the green, silver and charcoal openings of a slatted waste station. The west views show the circular grass cover beside smaller covers, a second station near Sauder, the two street blades under a blue banner and the dark banner opposite it. The north view shows a tall dark blue directory by the Chemistry lawn. The southwest directory is already in PiperPlaza. The old work truck, barriers, dumpster, changeable notices, banner artwork and distant timber installation were excluded. [UBC location photos](https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_MPPL.pdf) provide additional context for the lawn and utility cover layout.

## Survey placement

The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies [lawn plan polygons](../../References/GIS/ubcv_landscape_soft.geojson). The selected coordinates keep the shafts inside those lawns and throw the 1.25 m lamp arms out over the walks. Mast height about 5.95 m, lens centre height 5.08 m, 1.41 m banner height, 2.57 m sign centre and local setbacks are image estimates. Submetre placement is uncertain, particularly at the northeast mast partly hidden by trees. Existing survey terrain supplies each foot elevation.

| Corner | Lawn OBJECTID | Corner x, y | New mast x, y |
| --- | --- | --- | --- |
| Southwest | 2378 | −99.835, −292.884 | −100.630, −293.429 |
| Northwest | 2430 | −99.939, −267.587 | −100.604, −266.972 |
| Northeast | 2470 | −59.327, −267.440 | −57.712, −267.016 |
| Southeast | 2429 | −58.981, −293.216 | −58.272, −293.712 |

The Main Mall name **šxʷʔey̓eʔ** follows [UBC Campus and Community Planning](https://planning.ubc.ca/musqueam). The University Boulevard name **šxʷyəθəstəm** follows [UBC’s announcement with Musqueam](https://news.ubc.ca/advisory/ubc-and-musqueam-to-reveal-bilingual-street-signs/). The orange plates use custom strokes including the glottal stop, raised w, schwa, theta and combining mark. This prevents missing letters in the default 3D font. The typeface, poster layers and banner colours are approximate. The directory has diagrammatic blocks only. Call station digits and street numbers remain omitted.

## Integration

Collection 629 adds PiperCourtEast and PiperCourtWest at the southeast and west camera tags with 1.64 m walking eyes. Assembly retires the previous combined plaza luminaire mesh and its four plaza post boxes. The replacement includes the original Scarfe globe at (−111.08, −305.015), preserves its original blocker and uses the same opal lens material on all five lights. The plaza surface, Scarfe stairs, fountain, water shader, seats and walking terrain are unchanged. The new blockers cover four masts, two stations, one directory and one call post. Remaining uncertainties include exact fixture heights, cover diameters and any changes since the 2019 and 2022 imagery. Testing is pending.
