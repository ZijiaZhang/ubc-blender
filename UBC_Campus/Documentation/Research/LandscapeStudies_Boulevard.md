# University Boulevard and East Mall planting

[BoulevardBeds](../../Scripts/LandscapeStudies_Boulevard.py) follows the north apron and East Mall side of the [UBC Bookstore study](UniversityStudies_Bookstore.md). PlaneWalk looks west along the terrace from the path between the two lawns. DogwoodEdge faces a small group of trees from the east pavement. Their eyes are 1.64 m above the evaluated class 17 ground. Both are inspection cameras.

## Reference and treatment

The [UBC development permit](https://planning.ubc.ca/ubc-bookstore) and [ground-floor drawing A101](https://planning.ubc.ca/sites/default/files/2020-02/Floor%20Plans%2C%20Elevations%20%2B%20Sections.pdf#page=1) identify the paired lawn panels and seating next to the café. [UBC Properties Trust](https://ubcproperties.com/project/ubc-bookstore/) supplies frontage photographs. The site follows the current [landscape survey](../../References/GIS/ubcv_landscape_soft.geojson) in the existing Garden coordinate system. Each new root must land on the matching terrain class. All work is outside the new café pavement, east ramp and [water terraces](StreetStudies_StepPool.md).

| UBC site | Surface | Low grass or sedge clumps | Blades |
| --- | --- | ---: | ---: |
| 2545 | West lawn | 365 | 6,870 |
| 2562 | East lawn | 366 | 6,950 |
| 2478 | East Mall planting bed | 329 | 6,237 |
| 2508 | Northwest planting bed | 306 | 5,827 |

The [tree register](../../References/GIS/ubcv_campus_trees.geojson) places *Platanus × hispanica* 1114 and 1115 on the lawns and *Cornus mas* 1105–1109, 12855 and 12856 at the two beds. The London planes have 23 cm registered diameters. Their irregular pale scales reflect [Royal Horticultural Society species notes](https://www.rhs.org.uk/plants/96764/platanus-%C3%97-hispanica/details). Existing shared tree geometry remains a proxy. The branches and crown shape, small plants, soil, litter, weathering and bark are visual estimates. The existing shrub placements in class 6 remain intact in both the original scatter and its [runtime transfer](LandscapeStudies_Transfer.md).

## Calibration and limits

The nine Blender tree poses matched the central and southern runtime transform tables with maximum absolute matrix difference below 0.0000005. Their horizontal coordinates agree with UBC to within 0.04 mm in local space. These are transform comparisons only. The original ground elevations of the planes differ from the evaluated TIN by −10.1 mm at 1114 and +36.7 mm at 1115. The new soil meets the higher of the two surfaces at the trunk then follows the lawn and sinks into it at the circumference. The two trunk meshes used by Blender and Godot differ by at most 2.58 mm at 178 accepted bark details.

A Blender 4.5 in-memory trial over v019 produced 12 meshes and 105,382 triangles. All 14,887 tree records remained in place. All vertices were finite and every triangle had positive area. The 32 fallen leaves and 4,065 bark and soil fragments use the existing short-range detail policy. The original collision remains continuous beneath the new work.
