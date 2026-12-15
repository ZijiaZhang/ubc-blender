# University Commons, south crossing

[CommonsSouth](../../Scripts/StreetStudies_Commons.py) extends [the terraces](StreetStudies_StepPool.md) across East Mall and toward the west apron of the Robert H. Lee Alumni Centre. The model occupies SEC_005_012 and SEC_006_012. Its eastern limit is Garden x = 132.744 m beside the separate Alumni Centre paving. It meets the east end of the terraces at x = 101.5 m. The northern edge of this pass is y = −251.5 m. The main field of the fir paving artwork is farther north.

## Plan and references

* The primary control is [UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv). The plaza follows [hardscape 692](../../References/GIS/ubcv_landscape_hard.geojson) between [landscape polygons 2578 and 2657](../../References/GIS/ubcv_landscape_soft.geojson). [Routes 6217, 6406, 6409, 6410, 6411, 6412 and 6520](../../References/GIS/ubcv_routes.geojson) establish the walking corridors. Landscape numbers are OBJECTIDs. Route numbers are the zero-based source order. All coordinates use the campus Garden frame. The survey bollards remain in their original layer.
* The [University Commons gallery](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons), [aerial photograph](https://planning.ubc.ca/sites/default/files/2024-06/UCOM08.jpg), [site map](https://planning.ubc.ca/sites/default/files/2024-08/File_AnnotatedSiteMap_UCOM.pdf) and [grading plan L03.00](https://www.shalev-gerz.net/wp-content/uploads/2017/10/2017_06_13-UBC-The-Shadow_DP-Submittal-copy-4-WEB.jpg) inform the long drainage strips and the change from grey to buff paving. The plan is a design submission. Equipment positions and the current exact drain alignment are estimates.
* The [campus-aligned aerial](https://www.google.com/maps/@49.265718,-123.2501568,115a,35y,332h/data=!3m1!1e3) shows the end wall of the pool, pale stage, two high masts, low street lights and inspection covers. The [July 2019 panorama looking west](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26568788%2C-123.25045418&heading=240&pitch=-12&fov=89), ID CIHM0ogKEICAgIDag8T9Cg, shows the stage and tonal change more clearly. Its tag resolves to Garden (118.448, −269.958), 3.08 m from the requested (118, −273). The camera did not set the model origin.
* The [closer view of the stage](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2655963%2C-123.2506553&heading=240&pitch=-12&fov=75), ID CIHM0ogKEICAgIDa_fSiLA, is tagged (100.294, −275.061). The boards, three fascia strips, low folded plaque and anti-skate clips are visible. At headings 320° and 360° the same view shows street-name blades for University Boulevard and East Mall and a blue directory. Lettering below the street names, the printed map, plaque text and logo details remain unresolved.

## Calibration and verification

The east timber stage follows the short end of VWF10004. The cap added under it in StepPool crosses the survey depression. The deck covers x = 91.909–97.054 m and y = −286.184 to −274.046 m at z = 87.198 m. Its west edge leaves 20–40 mm between the boards and the low end wall. The step height varies along the perimeter. The plaque, small fasteners, luminaire details, board count, cover locations and paver pattern are reference-based estimates. The projected covers convey surface appearance only.

An isolated Blender 4.5.10 run against v019, with v020 interfaces checked by footprint, produced 11 meshes, seven colliders, 26 material profiles and 214,662 evaluated triangles. All triangles exceeded 10⁻¹⁰ m². The mesh stream measured 16,352,264 bytes. There are 94 stage boards, nine utility covers and 17,346 paved units over 1,444.39 m² including joints. The trench drain extends 46.544 m. Pavers use the existing collision mesh. The stage, plaque, light masts and directory have dedicated box collision.

| Check | Result |
| --- | --- |
| CommonsStage at 49.26559601, −123.25057733 | Centre ray meets the plaque after 9.406 m |
| MallCrossing at 49.26562789, −123.25053820 | Centre ray meets the north street lamp at 13.591 m |
| Northward route at x = 102.45 between y = −297.81 and −253.30 | Terrain falls 0.228 m across 44.51 m |
| Eastward route at y = −279.07 between x = 98.6 and 131.8 | Crosses the apron, two paving fields and the trench drain |

For later controller passes, cross the east approach at x = 98.6 m or farther east. The x = 93.8 m transect in StepPool now crosses the raised stage. These geometry checks are separate from the final Blender and Godot image and controller review.
