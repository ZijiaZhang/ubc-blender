# Clement’s Green and Logan Lane · production notes

**Pending testing.** [ThunderbirdHomes_Logan.py](../../Scripts/ThunderbirdHomes_Logan.py) defines `LoganMall` with the Clement’s Green exterior, five distinct Logan Lane wings and features of the shared park. It reuses the Larkin and Greenway material libraries. The integration retires the two building masses and both campus envelope skins. The four proposed cameras are `ClementsEntry`, `ClementsPark`, `LoganCourt` and `LoganEast`.

## Building references

[VanMar Constructors](https://bc.vanmarconstructors.com/projects/clements-green/) identifies UBC Properties Trust as the owner at construction and Raymond Letkeman Architects as the designer. The [Clement’s Green gallery](https://livinginubc.com/clements-green.html) gives four useful exterior angles. The corner photographs show brown brick rising to the third level, stepped low-pitched roofs, light upper siding, a brick garden wall, dark metal fence and young street trees. The closer bay photograph shows pale frames, stacked projecting window groups and dark guards with glass infill. The park view shows the inner elbow and planted margins. The [UBC Green Building Directory](https://sustain.ubc.ca/sites/sustain.ubc.ca/files/Green%20Building%20Directory%20Website%202018-13-04%20REAP.pdf) records the address at 6268 Eagles Drive. The four visible levels follow the gallery and the [55-home property record](https://www.rew.ca/buildings/8108/clements-green-vancouver-bc).

[Logan Lane Strata](https://loganlane.ca/) reports 61 townhouses in five buildings. [UBC Facilities](https://facilities.ubc.ca/resources/logan-lane-townhouses/) lists Logan Lane and East Mall addresses. The [Logan Lane gallery](https://livinginubc.com/logan-lane-townhouses.html) shows compact cross-gabled bays, dark green fascia and timber posts, brick and gray shingle cladding, light chimney stacks, pairs of upper windows and a covered entrance. The garden views show a low masonry edge, white flowering shrubs and a timber trellis on light piers. The [builder’s feature](https://vanmarhomes.com/pdfs/BCBApr08_VanMar.pdf#page=6) places the two developments side by side.

## Placement and estimates

[UBC footprints](../../References/Buildings/ubcv_buildings.geojson) in the shared 28° Garden frame govern wall geometry. [Entrance points](../../References/Buildings/ubcv_building_entraces.geojson) anchor the public approaches. The [routes layer](../../References/GIS/ubcv_routes.geojson) sets the envelope of the East Mall and Eagles Drive sidewalks and the paths around the park. [Hardscape 70](../../References/GIS/ubcv_landscape_hard.geojson) leads to the Clement’s Green garage. Hardscape 73 and 78 locate the Logan drives and 452 and 457 mark pedestrian areas. The garden layout follows [lawns 1088 and 1121 and beds 1131 and 1135](../../References/GIS/ubcv_landscape_soft.geojson).

| Property and wing | Cleaned perimeter points | Estimated ridge Z, m | Basis |
| --- | ---: | ---: | --- |
| CLEM VBL10143 | 76 | 108.517 / 108.736 | Two perpendicular roof arms |
| LOGN VBL10226, East Mall south | 50 | 106.089 | Southern return above the diagonal path |
| LOGN, East Mall north | 40 | 106.654 | Parallel to the sidewalk |
| LOGN, Logan Lane west | 40 | 104.532 | Lower roof beside the open lawn |
| LOGN, Logan Lane east | 46 | 106.719 | North corner and surveyed approach |
| LOGN, park row | 63 | 106.113 | Inner row facing the garden |

Ridges are estimates from the [2 m HRDEM surface](../Terrain.md) and photographs. The original uniform top elevations are 112.129 m for CLEM and 107.7128 m for LOGN. The proposed highest ridges are 3.393 m and 0.9938 m lower respectively. The project retains the original heights in its source survey. These differences do not express absolute geographic error.

The 6268 entrance at (−2.83458, −1172.01049) lies about 0.845 m outside the nominal footprint. It is treated as a covered landing with the entrance glazing recessed behind it. The 6226 entrance at (95.84204, −1063.72090) is about 0.27 m inside the north wall. This is the sole entrance control for all five Logan Lane wings. The number of entrances assigned to each wing, individual unit axes, gable spacing and private access paths are approximate. The addresses on unsurveyed units are omitted.

## Outstanding work

Both building anchors fall in SEC_007_009. The Logan Lane west wing also touches SEC_006_009. The script contains proposed walkway contacts and camera poses. No build, image inspection, collision test or Godot synchronization has been performed for this module. Additional photographs would help refine the garage threshold, the park-facing decks, rear service access, benches, shrubs, tree positions, retaining walls and dormer heights.
