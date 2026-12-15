# Agricultural Road from Main Mall to East Mall

[AgriculturalWalk](../../Scripts/StreetStudies_Agricultural.py) links the Main Mall walking bands to [the East Mall approach](StreetStudies_Bosque.md) across the south edge of Library Garden, in SEC_004_012, SEC_005_012 and SEC_005_013. Two separate paving runs join the [existing Hennings intervention](../../Scripts/Walk_Hennings.py). The geometry definitions are authored. Assembly, image review and controller tests are pending.

## Geographic basis

[UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) sets the limits through [hardscape 692](../../References/GIS/ubcv_landscape_hard.geojson). [Garden lawns and planting beds](../../References/GIS/ubcv_landscape_soft.geojson) 2696, 2712, 2720, 2725, 2738, 2746, 2769, 2780, 11929, 11941 and 11942 define the changing margins. [Routes](../../References/GIS/ubcv_routes.geojson) 3792, 3794, 4044, 4066–4068, 4072, 4101, 4104–4105 and 4206 locate the east–west axis. Routes 977, 2499, 4100 and 4102–4103 locate the cross paths. Route numbers are zero-based source positions. The three bollards near Garden x = 71 m remain in the access layer.

[UBC's Agricultural Road history](https://planning.ubc.ca/agricultural-road) places the renovation start in 2010. The [walking network overview](https://planning.ubc.ca/transportation/walking) identifies this section as a pedestrian corridor. The August 2011 view shows work in progress. Later photographs guide permanent street features.

## Street and aerial references

The offset is the distance between requested viewpoint and returned tag, in metres in the Garden frame. Additional photo registration error is unknown.

| Ground reference | Returned position | Offset | Evidence |
| --- | --- | ---: | --- |
| [August 2011 facing Hennings](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26686817%2C-123.25216943&heading=242&pitch=-4&fov=87) | 70.167, −99.078 | 0.698 | Short rectangular units, pale Hennings apron, timber strip on concrete seat and parking hoops. Temporary landscape supplies excluded. |
| [May 2017, East Mall facing west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26700732%2C-123.25178434&heading=243&pitch=-6&fov=86) | 101.145, −99.386 | 1.628 | Narrow light edge, directory, blue tower 7, red hydrant, black globe lights and grey paving. The parked food truck is temporary. |
| [East Mall facing south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26700732%2C-123.25178434&heading=153&pitch=-13&fov=98) | Same capture | Same | Two street blades on the cast standard, curved tower fitting, two pairs of grated metal hatches and transition to buff paving |
| [July 2019, Library Garden facing west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2665622%2C-123.2530417&heading=242&pitch=-3&fov=86) | −2.163, −97.733 | 0.687 | Muted running bond between shaded planting and Chemistry, globe lanterns on the garden side |
| [Library Garden facing east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2665622%2C-123.2530417&heading=60&pitch=-1&fov=88) | Same capture | Same | Lawn grate, lamp, hydrant and short bench near Learners' Walk |
| [July 2019 looking east from Main Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26629210%2C-123.25380297&heading=61&pitch=-5&fov=84) | −65.661, −97.450 | 1.414 | Hydrant on the southern triangle, sorting station and transition to the garden path |
| [West toward Main Mall](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26629210%2C-123.25380297&heading=242&pitch=-8&fov=86) | Same capture | Same | Broad uninterrupted field, grass island corners and Main Mall junction |

The [aligned East Mall aerial](https://www.google.com/maps/@49.26700732,-123.25178434,55a,35y,332h/data=!3m1!1e3) shows the edge of the planting island and a clear main walking line. Shade and tree canopies hide several fixtures. Their positions and dimensions are visual estimates.

## Construction notes

Garden x = 26.258–58.601 m remains open for the Hennings work. The Main Mall bands end at y = −106.70 m. The new field reaches −106.685 m. The eastern edge ends at x = 105.348 m. Each new unit checks the local pedestrian material and fits a small chamfer above the surveyed surface. The existing mesh carries foot traffic. The wall seats, eight lamps, three hydrants, bins, tower and directory have separate collision boxes.

The camera AgriculturalGate stands at (103.615, −98.912) facing the blue tower. GardenCrossing stands at (−2.137, −98.733) facing the lamp and onward to Learners' Walk. Both use a 1.64 m eye height. The directory is an illustrative panel with UBC building footprints simplified to a 4.75 m tolerance, rounded to metres and plotted at 1.746 mm per metre. Its red marker uses the model position of the directory. Small legend text, exact paver colouring, casting dimensions, wear and the precise lamp intervals remain unresolved.
