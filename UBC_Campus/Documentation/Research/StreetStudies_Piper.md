# Martha Piper Plaza and the north approach to Scarfe

[PiperPlaza](../../Scripts/StreetStudies_Piper.py) adds the fountain and its seating at Main Mall and University Boulevard. The study also covers the paving on all four arms of University Boulevard at the plaza and the stair between the southwest walk and Scarfe. It occupies SEC_005_012 and SEC_005_011.

## Evidence

* [UBC Geographic Open Data, revision 885732d](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) is the plan reference. The [water feature](../../References/GIS/ubcv_municipal_waterfeatures.geojson) is VWF10057, Martha Piper Fountain, last edited 2025-06-18. Hardscape OBJECTID 692, softscape OBJECTID 11425 and route 4173 define the paths and the Scarfe approach. Route 4173 is the zero-based index in the local route dataset. This pedestrian path has STAIRS marked Y.
* UBC Planning provides the [location description](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/martha-piper-plaza), [marked site map](https://planning.ubc.ca/sites/default/files/2024-08/File_AnnotatedSiteMap_MPPL.pdf) and [ground-level photographs](https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_MPPL.pdf#page=4). The [PFS Studio description](https://landezine-award.com/ubc/) explains the break in the ring, elevated quiet eye and changing spray during class changes. An [Applied Science photograph](https://apsc.ubc.ca/sites/default/files/announcement-images/2022-03/ubcvancouver.jpg) shows the jets running.
* The [campus-aligned overhead view](https://www.google.com/maps/@49.2647952,-123.2527953,77a,35y,332h/data=!3m1!1e3) and [July 2026 panorama by ALDO K](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhAXy7XrDVCrCBu59ZEKUxdT&heading=35&pitch=-9&fov=88) helped place the interrupted stone ring, radial wood boards, inspection covers and two inscriptions. The camera's nominal tag projects to Garden (−79.889, −280.287), inside the pool, only 0.97 m from its centre. The photograph is clearly from the east rim. Position uncertainty exceeds 9 m. No GIS adjustment was made.
* The [south-facing approach](https://www.google.com/maps/@?api=1&map_action=pano&pano=9mzeCApKVU2rDIe_CNLOHA&heading=152&pitch=-4&fov=84) at Garden (−111.717, −286.259) shows a low flight, paired dark rails, a globe and a planted retaining wall. Its date and present-day finish remain unconfirmed. A [nearby August 2011 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=2r2hoyddnHBxdvWr6k0sjg&heading=332&pitch=-7&fov=87) shows the former traffic layout and was excluded from the plaza design.

## Calibration and assumptions

The campus origin remains EPSG 32610 (481536, 5457152) m. The water polygon has an area of 264.065 m², centred at Garden (−78.919611, −280.194929) or 49.26479405, −123.25279306. Radii to the source vertices span 9.16505–9.18114 m. The fitted 9.173 m waterline differs by at most 8.2 mm at those vertices. Each build checks the terrain class on both sides of that circle at 48 angles. These checks quantify agreement with the local data. The survey error in situ is unknown.

The overhead reference gives an approximate 188 px water radius, 216 px seat radius and 38 px eye radius. The eye's offset of about (+85, −31) px gives (+4.14, −1.53) m. Fountain heights, letter spacing, nozzle placement, spray envelope, paving pattern, light locations, wall height and plant massing are visual estimates. The directory has blank panels. No illegible text was supplied. The six stair centres are within 0.006–0.054 m of route 4173. The flight is 3.14 m wide and rises 0.7306 m. Estimated tread depths follow the current terrain, with a maximum centreline rise of 0.1564 m.

## Build and verification

An in-memory Blender 4.5.10 build against v017 produced 19 meshes, 11 colliders, 220,212 evaluated triangles, 25 material profiles and a Godot mesh stream of 18,554,736 bytes. All evaluated triangles exceeded 10⁻¹⁰ m². The module contains 12,491 paving units, 333 seat boards and 39 jets. The survey terrain supports the thin paving. The main stone rim and the stair use mesh collision. The centre rails, wall, directory and five lamps have separate box colliders.

| View | Eye latitude and longitude at 1.64 m above the TIN | Centre ray in the module |
| --- | --- | --- |
| PiperFront | 49.26465415, −123.25267848 | South coping at 7.255 m |
| PiperEast | 49.26486990, −123.25257261 | East spill edge at 8.844 m |
| ScarfeSteps | 49.26455573, −123.25311297 | Concrete tread at 9.842 m |

Blender captures an active pulse. [PiperWater](../../Godot/World/Street/PiperWater.gdshader) has modes 0–3 for the water, eye, spray and 2,262 droplets respectively. The export flips UV.y, which recovers the stored flight time in seconds. The shader reconstructs ballistic motion from each starting phase and horizontal travel vector, with flight durations chosen to divide Godot's default 3,600 s clock period. Analytic surface slopes fade at pixel scale. Class changes and winter shutdowns are outside the current animation. The shader passed an isolated Godot 4.8 headless compilation and uniform binding check in all four modes. GPU appearance is a separate check.

For controller verification, traverse the approaches at Garden x = −91 and −66, crossing University Boulevard from y = −292 to −267. For the Scarfe flight, use x = −111.9 and −110.3 between y = −293 and −305.64. The centre is intentionally occupied by the paired rails. These controller and final scene checks are separate from the Blender mesh tests.
