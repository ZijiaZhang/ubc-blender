# George Cunningham Building · 2146 East Mall

**Production stage, pending testing.** VBL10039 / CUNN in SEC_006_012.
[UniversityStudies_Cunningham](../../Scripts/UniversityStudies_Cunningham.py)
provides `CunninghamMall` and the exterior views `CunninghamEntry`,
`CunninghamCourt` and `CunninghamEast`. The integration replaces the
CUNN blockout and campus envelope. The model has two wings and two
elevated links, including one adjoining Wesbrook.

## Plan and level interpretation

[The campus plan](../../References/Buildings/ubcv_buildings.geojson)
gives 1,138.02 m². The 24 vertices use the Garden frame at CLCK,
rotated 28° relative to the EPSG 32610 project origin at E 481536
N 5457152. [The historical UBC structure layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
splits the west block VBST10042 and research wing VBST10609, both with
an 87.022 m base and 17.648 m height. The model puts the principal
rooftop plant at 104.670 m. [Campus surface cells](../../References/Terrain/terrain_info.json)
place the west eave near 102.4 m and the east eave near 102.6 m. Both
have a higher central strip. The western plant runs east to west and
the addition's plant runs north to south. Stack profiles and locations
remain approximate.

The [UBC pedestrian hardscape](../../References/GIS/ubcv_landscape_hard.geojson)
at row 859 defines a span 4.16 m wide between Garden y −399.82 and
−409.24. The main plan omits that span. Surface heights across its
centre reach 100.4 to 101 m and connect the two roofs. The team's
[west oblique](https://www.google.com/maps/@49.2643123,-123.2501345,87a,35y,62h,43t/data=!3m1!1e3)
shows white edges around a glazed link over the entrance stair.
Its modeled soffit and top are 93.464 and 100.691 m. The eastern
connection belongs to the research wing polygon. Its modeled soffit
at 91.819 m leaves the pedestrian corridor to the east entry open
below. Exact underside levels and divisions remain uncertain.

## Facades

[UBC Archives](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/georgecunningham/)
credits Thompson, Berwick & Pratt with a reinforced concrete frame
and coloured panels. It lists 1961 and a 1971 research addition.
[Facilities](https://facilities.ubc.ca/resources/george-cunningham-building-2/)
records construction in 1960. The [Faculty of Pharmaceutical Sciences](https://pharmsci.ubc.ca/news/people-and-place-beating-heart-ubc-pharmaceutical-sciences)
records the opening in 1961. Its [historical photograph](https://pharmsci.ubc.ca/sites/default/files/styles/wide_1600/public/51707693830_3517e54f22_w.jpg?itok=xBmibubS)
shows a largely blind west end above a low double strip of glass, a
pale frame, deep panels and about twelve bays on the south face.

The [southern oblique](https://www.google.com/maps/@49.2642493,-123.2488202,86a,35y,39.47t/data=!3m1!1e3)
supports a warm aggregate finish, narrow strips and white piers.
The [northern oblique](https://www.google.com/maps/@49.2656841,-123.248768,88a,35y,180h,39.47t/data=!3m1!1e3)
shows three rows of three punched openings on the northeast return
and a similar grid along the eastern wing. Panel widths and finish,
glazing on the inner faces, vents and hardware are inferred. Photos
were used only as visual references.

## Entrances and circulation

The [August 2024 East Mall view](https://www.google.com/maps/@?api=1&map_action=pano&pano=sPT2HP-Hfg0g5yHUkEBFUw&heading=61&pitch=-2&fov=32)
shows a five-riser lower flight, landing and roughly nine upper risers,
slim metal handrails, a blue freestanding sign and a dark cycle loop.
The modeled stair leads up to 90.758 m. The [entrance layer](../../References/Buildings/ubcv_building_entraces.geojson)
locates west door 512 and east door 545. Point 366 is assigned to
Wesbrook, although it falls near the opposite face of the eastern
passage, over 20 m from the WESB footprint. The model includes a
provisional service leaf there. No central street panorama confirmed
that attribution.

[UBC routes](../../References/GIS/ubcv_routes.geojson) 6795, 2283 and
5950 define the western approach. The eastern paths follow 5832, 400,
396, 6791, 450, 2764, 5276, 5951 and 2384. The terrain model smooths
the eastern grade changes. Their stair counts, landing heights,
low-point drainage and conditions under the links remain estimates.
The western landing uses one level across the last short segment of
2283. That segment and 5951 are marked as stairs in the route file,
but no independent elevation record resolved their smaller changes.
