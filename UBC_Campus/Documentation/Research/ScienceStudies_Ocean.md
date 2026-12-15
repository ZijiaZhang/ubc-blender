# Earth and Ocean Sciences and the Fairview approach

6339 Stores Road · EOS · VBL10001 · SEC_005_011 · exterior study

[ScienceStudies_Ocean.py](../../Scripts/ScienceStudies_Ocean.py) creates the `OceanMall` module, with `OceanFront` at the Fairview approach and `OceanSouth` on Stores Road. The parent assembly archives the original EOS extrusion and its inferred envelope. The adjacent ESB survey shell and the v014 Main Mall and north-side study stay active.

## Geographic controls

The [UBC buildings layer](../../References/Buildings/ubcv_buildings.geojson) has one 2,994.67 m² outline with 31 vertices. The [subbuilding layer](../../References/Buildings/ubcv_subbuildings.geojson) distinguishes EOS Main VSBL10186, the south office and link VSBL10188 and the Pacific Museum of Earth main gallery VSBL10275. The [department directory](https://www.eoas.ubc.ca/about/visit-contact) likewise distinguishes EOS, EOS South and the adjacent Earth Sciences Building. UBC Facilities dates the [south wing](https://facilities.ubc.ca/resources/earth-and-ocean-sciences-south/) to 1974.

Coordinates use the project EPSG 32610 origin (481536, 5457152) and 28° Garden frame. The maximum 0.00093 m difference between the rounded control points and the Blender survey confirms the transform within one millimetre. This does not measure real-world survey precision.

|Surface|Modeled height, CGVD2013 metres|Evidence and interpretation|
|---|---:|---|
|Main laboratory|106.66|[NRCan DSM](../../References/Terrain/dsm.tif) samples about 106.6–107.5 m on the main roof and 110–111 m over equipment.|
|South office|103.162|Approximately 103–104 m at the middle of the 1974 block.|
|Link|101.132|About 101 m along the narrow connecting roof. The switch in level is estimated.|
|Museum colonnade|99.412|DSM plateau around 99.3 m over the tiled approach. The eastern joint matches the old ESB soffit profile.|
|Highest riser|113.8944|Maximum of the original GIS extrusion, using the recorded 22.63 m building height. Placement on one riser is an estimate. The coarse DSM does not resolve each individual cylinder.|

There are 14 [entrance records](../../References/Buildings/ubcv_building_entraces.geojson) keyed directly to EOS and one keyed to the south wing. The main doorway 492 at Garden (−164.0837, −517.7832) sets the recess 1.16 m behind the original extruded surface. The modeled threshold is 93.787 m. The [museum accessibility page](https://pme.ubc.ca/visit/accessibility-at-the-pacific-museum-of-earth/) confirms the automatic assist. South entrance 377 sits 0.185 m from its recorded position. Door 300 projects 0.952 m to the buildable face. The two records 1059 and 1060 share one service pair. Point 1058 lies inside the narrow link, with insufficient evidence for another exterior opening. This leaves 13 door groups representing 14 of 15 entrance records. No interiors were built.

## Photographic checks

- [UBC Planning FCOM14](https://planning.ubc.ca/sites/default/files/2024-06/FCOM14.jpg) shows the pale precast plates, alternating full-height window groups, orange risers, lawn-facing trees and timber eave. [FCOM06](https://planning.ubc.ca/sites/default/files/2024-06/FCOM06.jpg) shows the adjacent ESB south wall, silver solar blades, glass door zones and adjoining canopy. [FCOM05](https://planning.ubc.ca/sites/default/files/2024-06/FCOM05.jpg) shows the timber seating ledges and path lights. The [2023 Fairview Commons photo sheet](https://planning.ubc.ca/sites/default/files/2023-11/Site%20Pictures%20-%20Fairview%20Commons%20%28draft%20v1.2%29.pdf) ties the viewpoints to the mapped plaza. Use views 5–7 to distinguish the two buildings.
- The calibration review found the [north view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2630118%2C-123.2530274&heading=150.22&pitch=8&fov=84) 0.43 m from the proposed camera. Seven visible cylindrical stacks, one red and six pale blue, stand against large uninterrupted wall plates. The [south view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2619577%2C-123.2520679&heading=320.67&pitch=12&fov=84) is 4.77 m from the initial route point. Three green-glazed strips and paired ochre risers are visible. The [west view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2620138%2C-123.2526015&heading=57.36&pitch=22&fov=84) is 3.75 m from the proposed station. The lower-level windows emerge on the downhill side.
- `OceanSouth` uses the resolved south camera location. Its true bearing of 316.74° differs by −3.93° to include the office door. `OceanFront` is a model camera and makes no claim to match a panorama. The archived F21 observation in [Survey_Engineering.csv](../Survey_Engineering.csv) remains uncertain at the boundary between EOS and ESB.

## Validation and remaining work

An in-memory Blender 4.5.10 evaluation over v017 gave 34 meshes, 55 colliders and 118,908 exported triangles. No triangle fell below 10⁻¹⁰ m². Camera rays intersected new glazing at 27.03 m and 14.93 m. Separate rays reached both entrances. Existing trees partially obscure the east end of the office block.

Both GIS paths 5657 and 5438 are marked as stairs. Each has three estimated concrete risers over a continuous inclined collider. Maximum support height changes were 0.0138 m and 0.0142 m at 0.05 m intervals along the centre lines. The accessible approach uses paths 6690 and 6692. The [v019 Godot test](../Previews/v019/Walks.json) covered 95.56 m in eight legs along the museum approach, both flights and the south office walk. All stayed grounded. The largest single-tick change was 13.55 mm.

The [Cycles museum image](../Previews/v019/OceanFront.png) and [Godot museum image](../Previews/v019/GodotAfter/OceanFront.png) agree on the step alignment, handrails and canopy. A post hides part of the museum sign from this angle. [Cycles south](../Previews/v019/OceanSouth.png) and [Godot south](../Previews/v019/GodotAfter/OceanSouth.png) show the paired risers, window bands and recessed door, with noticeably sparser planting in Godot under the risers.

The service dock, connector glazing, stack offsets and diameters, equipment screening and portions of the west and east returns still require close-up references. The ceiling and ramp heights use the current campus terrain. Step counts, panel widths, paint colours, landscaping and seat positions are estimates. No archival building elevations were available for a dimensional comparison.
