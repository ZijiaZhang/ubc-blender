# Engineering Design Centre · 2345 East Mall

[Blender builder](../../Scripts/EastEngineering_Design.py) · VBL10064 · SEC_006_011 · DesignMall

## Sources and registration

The eight vertices of [UBCV EDC](../../References/Buildings/ubcv_buildings.geojson) from snapshot 885732d describe an overhanging roof and projecting atrium. The model uses the campus EPSG 32610 origin (481536, 5457152) and the existing 28° Garden frame. Both the old EDC block and inferred envelope must be archived. Keeping either visible would close the west stair court and cover two recessed doors.

[Campus Planning](https://planning.ubc.ca/wayne-and-william-white-engineering-design-centre-edc) links the 2010 permit. McFarland Marceau's [four elevations](https://planning.ubc.ca/sites/default/files/2020-02/%20EDC%20Elevations.pdf) inform the silver courses, projecting east curtain wall, north ribbon lights, shaded south atrium and west stair geometry. [Sheets A111, A113, A114 and A105](https://planning.ubc.ca/sites/default/files/2020-02/EDC%20Plans.pdf) establish the offset podium, open deck and roof equipment locations. The 14.335 m permit section differs from the GIS height of 14.340 m by 5 mm. The permit roof datum is 109.185 m. Keeping the project roof at 109.7026 m shifts the section upward 0.5176 m. This is a registration decision, independent of actual survey precision.

[Derek Lepper's photographs](https://dereklepper.com/wayne-william-white-engineering-design-centre-at-ubc) show the entrance lettering, sheltered concrete benches, glazed east return, wood screen, three stair runs and hanging downlights. The screen is modeled with 15 horizontal rows. The [F08 July 2019 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=bv3zK1bXWrOreJEFT_gucg&heading=333.71&pitch=14.64&fov=84) projects to Garden (92.840, −697.412), facing the screen. It does not give an accurate door centre. The separate map check also found open treads and a vertical vine trellis in the [west view](https://www.google.com/maps/@?api=1&map_action=pano&pano=2S_p44MEgpaWY6iEdQ539g&heading=358). [Oblique imagery](https://www.google.com/maps/@49.2607655,-123.248417,111a,35y,332h,52.11t/data=!3m1!1e3) shows a long pale roof screen. The two simplified mechanical boxes follow the permit and need a later roof survey.

## Geometry checks

Distances below compare the model's insertion points to [UBCV exterior door points](../../References/Buildings/ubcv_building_entraces.geojson), indexed from zero. They exclude the thickness of frames, hardware and thresholds. The elevation of each ground entrance follows the terrain beside the sill.

| Entrance | GIS index | Garden X, Y in m | Plan offset |
|---|---:|---|---:|
| East, two leaves | 442 | 100.17176, −688.44085 | <1 mm |
| West, accessible | 626 | 78.72621, −688.57758 | <1 mm |
| Workshop | 1144 | 68.838, −680.39144 | 15 mm |
| North | 1148 | 94.661, −669.814 | 120 mm |
| North service | 1149 | 97.389, −669.814 | 124 mm |
| West deck | 1146 | 73.750, −675.12735 | 72 mm |

The two other tertiary points 1145 and 1147 lie inside the GIS roof outline. No confident match to an exposed doorway was found. The landing opening at (78.746, −685.820) follows the permit and is an estimate. The vents, stair counts, cladding pitch, glazing colour, weathering, plant density and clearances are visual studies. The four elevations have detail, with remaining uncertainty about the north service approach and mechanical screen.

An isolated Blender 4.5.10 build linked the original EDC block, Garden frame, two ground tiles and packed materials from v014. The largest XY residual of the eight reference corners against the saved block was 0.5 mm. This only measures agreement between the GIS-derived coordinates and block. Both camera centre rays hit module geometry, at 15.77 m and 21.84 m. The 18 evaluated meshes contained no zero-area triangles. There were 36 colliders, 408 glazing panels, 73 vent lights, 267 paving slabs and 60 exterior treads. Continuous inclined collision surfaces share their endpoints with the west stair landings.

For the controller, use a straight approach from (112.30, −688.44) to (101.06, −688.44). The west flights run south along X 67.930 and X 72.472. The two upper landing heights are 101.643 m and 105.318 m. The west entry landing and main threshold differ in height, and the entire accessible itinerary still needs field verification.
