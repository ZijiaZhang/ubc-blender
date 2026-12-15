# Pin oaks and the Life Building

v023 · BosqueBeds · **Pending user testing**

[LandscapeStudies_Bosque.py](../../Scripts/LandscapeStudies_Bosque.py) continues the oak grove to the Life Building and the planted pedestrian corridor at the Aquatic Centre. [StreetStudies_Bosque.py](../../Scripts/StreetStudies_Bosque.py) owns the paved paths and fixtures. [UniversityStudies_Life.py](../../Scripts/UniversityStudies_Life.py) owns the stairs, walls and cycle racks.

## Field anchors

The [campus tree inventory](../../References/GIS/ubcv_campus_trees.geojson) identifies 28 pin oaks in the four-column grove. Their object IDs are 2122–2131, 2139–2152 and 2164–2167. Diameter at breast height ranges from 37 to 72 cm. The six London planes beside Athletes’ Way have IDs 5281–5286. Two pines and a redbud at the western Life entrance use 5278, 5279 and 16739. Existing transforms anchor all close work. No new full trees are planted.

The [soft landscape survey](../../References/GIS/ubcv_landscape_soft.geojson) places the grove on three lawns, 2761, 2766 and 2804. IDs 2764, 2771 and 2818 are the rectangular beds by the western façade. The two diagonal members of 12057 flank a pedestrian cut-through on the eastern side. The planes occupy the two lawn panels of 2862.

## Reference decisions

- The [2019 U Boulevard survey](https://planning.ubc.ca/sites/default/files/2019-11/APPENDIX_UBC_UblvdPhase2Survey.pdf#page=4) documents the 1968 grid and damp, heavily shaded ground. It calls the trees red oaks. I followed the species-level pin oak records in the GIS. [UBC Planning](https://planning.ubc.ca/arts-student-centre-brock-commons) records the relocation of the Arts Student Centre project. The grove stays open.
- The [University Commons aerial and north-facing photographs](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons) and [UBC Studios panorama near the Bosque](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26713657%2C-123.2508921&heading=224&pitch=-6&fov=90) inform the graded margins. The panorama provides directional context only.
- The [Life Building site photos on sheets DP-02-00 and DP-02-01](https://planning.ubc.ca/sites/default/files/2020-02/lb%20Project%20Statistics%20%2B%20Area%20Schedules%20%2B%20Site%20Plan%20%2B%20Existing%20Site%20Photos.pdf#page=5) show dense shrubs under the west overhang. [UBC records the withdrawal of that permit](https://planning.ubc.ca/life-building), so its proposed planting was excluded. The [public realm plan](https://planning.ubc.ca/sites/default/files/2019-12/Landscape%20-%20Public%20Realm.pdf#page=9) helps identify the eastern path and its mixed landscape.

## Surface detail and limitations

Soil collars use diameter to estimate their radius. Radial samples shorten or omit sectors at the edges of the mapped lawns. Low root shoulders, dry leaves, chips and bark flecks share a vertex-colour material. Bark only follows the portions shared by the detailed and reduced tree models. The 30 m detail limit applies to the small surface geometry.

The shrub layer adds low sprays, sedges and recurved fern fronds to terrain classified as planting beds. Individual plant species, canopy density, disturbed soil, bark texture and summer growth are estimates. No turf or tree collision is replaced. **OakGlade**, **LifePines** and **AthletesGarden** are pedestrian navigation stations. This increment has no new camera renders or test results.
