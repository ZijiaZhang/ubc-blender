# Thunderbird Boulevard at Main Mall

The [street module](../../Scripts/StreetStudies_Thunderbird.py) adds the approaches to both crossings, the west lawn stairs and the Jim Taylor Park threshold in SEC_006_009. It builds on SouthernWalk and uses the same 1 m scale, EPSG 32610 origin (481536, 5457152) and rotated Garden frame. The earlier layers remain intact.

## Evidence and limits

* The primary geometry comes from [UBC Geographic Open Data, revision 885732d](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv). See the [local data credits](../Sources.md). The road edge follows [hardscape](../../References/GIS/ubcv_landscape_hard.geojson) polygon 197. Pedestrian polygons 458 and 502 determine the crossing gaps and corners. The [UBC route lines](../../References/GIS/ubcv_routes.geojson) for 199, 4410, 4527 and 5387 cross the street. Route 5435 records stairs on the west lawn path. Route 5913 on the east remains a continuous slope.
* [Green Network Planning at UBC, pp. 66–67](https://sustain.ubc.ca/sites/default/files/seedslibrary/Green%20Network%20Planning%20Final%20Report.pdf#page=66) describes the existing stair and ramp on opposite sides of the lawn. Only the existing circulation was used. The design proposals in the plan have no bearing on the current model.
* The August 2024 Google imagery review covered the [east crossing facing north](https://www.google.com/maps/@?api=1&map_action=pano&pano=htNfSRe80nCqjpDxcNbaDg&heading=332&pitch=-5&fov=84), [east crossing facing south](https://www.google.com/maps/@?api=1&map_action=pano&pano=htNfSRe80nCqjpDxcNbaDg&heading=158&pitch=-5&fov=84), [west crossing](https://www.google.com/maps/@?api=1&map_action=pano&pano=gqbXYF4YiHVAh0oa_13Tpw&heading=140&pitch=-5&fov=84), [west approach](https://www.google.com/maps/@?api=1&map_action=pano&pano=gqbXYF4YiHVAh0oa_13Tpw&heading=332&pitch=-5&fov=84) and [oblique campus view](https://www.google.com/maps/@49.2563533,-123.2464065,295a,35y,332h,52t/data=!3m1!1e3). The team identified brick bands, yellow sleeves, a blue phone behind the eastern bollard, a timber trellis between two stone piers, a dark stair handrail and worn paint. No images or Google meshes were imported.
* Tread count, crossfall, rail layout, stone coursing, wood sections, phone dimensions and fittings, paver counts, surface wear, exact post colours, kerb heights and markings are visual estimates. The existing north brick band retains the earlier running grid. The new south bands use basketweave. The survey and imagery do not establish a drainage layout, so no grates were added here.

## Calibration

The two street camera coordinates project to Garden (−69.988, −975.268) and (−90.185, −974.168) m. The custom Blender and Godot views use independent compositions. Their eye positions are 1.64 m above terrain. No geographic offsets were applied to align GIS to the panoramas.

| Check | Result |
| --- | --- |
| Kerb traces against GIS polygon 197, 4,008 samples at up to 25 mm spacing | 6.4 mm maximum horizontal residual |
| Curved border controls against polygon 502, 1,726 samples | 20.6 mm maximum horizontal residual |
| Nine stair centres against route 5435 | 0.250–0.296 m lateral offset to centre the treads on the concrete |
| Modelled stair rise across 3.168 m wide flight | 1.2265 m total, 0.1624 m maximum riser |
| BoulevardEdge at 49.25937060, −123.24807125 | Centre ray reaches the stone pier after 17.368 m |
| WestLawnSteps at 49.25930464, −123.24861192 | Centre ray reaches the stair after 10.419 m |

Residuals measure agreement with the local dataset, whose real-world survey error is unknown. Heights come from the existing campus terrain. The west steps follow the steepest portion of the mapped route. They cover a portion of the older path surface.

## Build checks

An in-memory Blender 4.5.10 run from v017 produced 19 meshes, 58,471 evaluated triangles, 37 materials and 10 colliders. The Godot stream writer accepted all attributes and 4,468,084 bytes of mesh data. No evaluated triangle had area below 10⁻¹⁰ m². A planar audit compared upward faces in the kerb, border, brick, infill, stripe and slab runs with earlier SouthernWalk and Old Barn paving in the crossing area. Trimming the return by the lawn and the corner at Old Barn removed all measured top-face overlap above 10⁻⁵ m² in those layers.

The module includes 98.85 m of kerb after joints, 194 sidewalk slabs, 224 basketweave bricks, 720 crosswalk infill units and 422 edge units. It adds four coloured bands to existing survey posts and links the existing Blender post with access reference 160 into the game export. The other two gateway posts are estimated from the panorama. Access reference 167 on the separate Old Barn approach is still Blender-only. Its GIS point falls about 0.19 m from the current walk-test line. Check the footway alignment before activating that post in Godot.

For controller checks, walk both directions along Garden x = −100 from y = −958.2 to −948.1, and along x = −67.66 from y = −983.8 to −991.2. The exported stair uses tread geometry for collision. The controller should also traverse the two existing v016 crosswalk routes unobstructed. These checks are separate from the Blender mesh audit.
