# University Commons, the Knoll and court

[CommonsNorth](../../Scripts/StreetStudies_Knoll.py) continues the [south plaza](StreetStudies_Commons.md) toward the bosque, between Hebb, the Knoll and AMS Student Nest. The source covers Garden x = 101.5 to 166.0 m, y = −251.5 to −142.8 m. The model uses metres in the campus frame, with elevations sampled from the triangulated ground surfaces.

**Production status** — Geometry and camera definitions are authored. Assembly, renders and movement testing are pending.

## Site evidence

* [UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supplies the primary control. [Hardscape](../../References/GIS/ubcv_landscape_hard.geojson) 692 defines the plaza. The previous basketball court at 850 stays exposed, including its surface and standards. [Landscape polygons](../../References/GIS/ubcv_landscape_soft.geojson) 2657, 2659, 2679, 2726, 2729 and 2735 control the western lawns, south planting, Knoll and upper walk. The two seating arcs follow vertices on the hardscape side of 2729. The lawn surface and Nest stairs have separate authorship.
* [UBC Planning's University Commons gallery](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons) shows the central axis facing north and southwest, with the basketball court at the west. Its [aerial photograph](https://planning.ubc.ca/sites/default/files/2024-06/UCOM08.jpg) shows the transition to grey paving, three longitudinal drains, lawn edges, tall lighting, segmented seating and movable yellow furniture. The [annotated plan](https://planning.ubc.ca/sites/default/files/2024-08/File_AnnotatedSiteMap_UCOM.pdf) distinguishes event spaces 5–8 from basketball area 9.
* The [July 2019 panorama facing north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2655963%2C-123.2506553&heading=360&pitch=-1&fov=75) shows the western band and the return at the foot of the lawns. Its tag corresponds to Garden (100.294, −275.061) m, south of this pass. The [campus-aligned aerial](https://www.google.com/maps/@49.265718,-123.2501568,115a,35y,332h/data=!3m1!1e3) supplies context at the junction. Neither Google source determines the site origin.
* The [artist's account](https://www.shalev-gerz.net/portfolio/the-shadow/) dates *The Shadow* by Esther Shalev-Gerz to 2018. The installation spans 100 × 25 m and incorporates 24,000 grey concrete units of three shades. The [June 2017 grading plan L03.00](https://www.shalev-gerz.net/wp-content/uploads/2017/10/2017_06_13-UBC-The-Shadow_DP-Submittal-copy-4-WEB.jpg) informs the orientation, bare lower trunk, wide midsection and tapered northern tip. The sheet is a design submission. UBC's gallery specifically describes viewing the artwork from above.

## Model interpretation

The paving grid changes from 493 × 163 mm nominal concrete units at the edge of the plaza to 329 × 132 mm in the centre. Narrow gaps reveal the existing ground. Its terrain mesh provides pedestrian contact. The longitudinal drains use Garden x = 121.583, 139.91 and 157.88 m, with the eastern run interrupted by the Knoll. The middle and eastern positions are approximate. The stepped interface to the Nest starts east of x = 166 m.

The code generates a branching Douglas fir in plan, selecting concrete shades for individual pavers. The central axis runs approximately from (132.62, −249) to (135.87, −149) m. The result is an interpretation of the public artwork within the campus. No photographic image was placed on the ground. Branch boundaries and the installed count of 24,000 units are unresolved in the model. Allow metre-scale uncertainty fitting the design drawing to the current lawns.

The curved seating profiles, timber boards, mounting clips and lamp heads are estimated from the gallery. Two masts are placed at the east edges of the lawns beside the court. Seven movable tables and nineteen folding chairs form one plausible arrangement along the western Nest terrace. Exact heights, furniture counts and current positions are uncertain. Separate box colliders are authored for seat sections, chairs, tables and masts.

| View | Garden camera location in metres | Intended subject |
| --- | --- | --- |
| KnollWalk | 149.17, −178.11, ground + 1.64 | Curved precast seating and rising turf |
| CommonsCourt | 125.276, −203.443, ground + 1.64 | Western court, mast and Hebb side |
| CommonsAbove | 70.92, −207.53, 155.7 | Elevated view east over the full fir and the Nest edge |
