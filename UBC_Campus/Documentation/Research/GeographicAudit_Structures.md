# Historical building divisions for exterior modelling

This is a source guide to the [derived structure index](GeographicAudit_Structures.json). The current [UBC building outlines](../../References/Buildings/ubcv_buildings.geojson) and [449-building inventory](../Building_Inventory.csv) govern site identity and plan placement. The earlier mapping helps identify distinct roof levels, outbuildings, old sites and below-ground structures. No building or progress status changes follow from inclusion in this index.

## Source and interpretation

UBC Campus and Community Planning published the [Timeslider building structures layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) with separate features for changes of building height or construction date. The description cites 2021 LiDAR and development permit information. The source has a July 2023 edit date. The index records the public query URL, response digest, object numbers and VBST identifiers. For a specific polygon use the layer's Query form with the listed OBJECTID. The newer [UBC geographic data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) supersede the older plan.

The layer contains 754 polygons. There are 704 regular structures on 430 current building IDs, ten on four historical IDs and 40 outbuildings. The `inventory` array includes all 449 current IDs. Among them 117 have multiple regular structure records and 19 have none. The `legacy_only` and `outbuildings` arrays keep the other two groups separate. No demolition year is populated and 753 construction status fields are empty. A missing feature cannot establish a demolition or a new construction date.

Horizontal measurements transform NAD83 UTM 10N (EPSG 26910) to the campus WGS84 UTM 10N (EPSG 32610), then subtract (481536, 5457152) m. The Garden frame uses the existing CLCK pivot and 28° rotation. The datum operation has nominal accuracy 4 m. Rounding to millimetres facilitates reconstruction within the files. Ground truth at this precision is unavailable. Each part includes area, plan centroid and Garden bounds as minimum x, minimum y, maximum x, maximum y. Bounds are approximate extents for locating a roof. Obtain the source polygon for angled or recessed shapes.

The overlap fields divide the intersection of the modern polygon and the historical union by each footprint's own area. For the unassigned records the index selects the current building with greatest overlap, or the nearest footprint if no intersection exists. A nearby building need not own a detached structure.

`roof_m` adds BASEELEV and BLDGHEIGHT where both are known. The vertical datum is unspecified. `inventory_top_m` adds the inventory grade and model height. This is a source-data comparison independent of any later detailed Blender geometry. The difference between the two values can reflect slope, basement inclusion, a proposed permit elevation or a change in the physical building. Review the campus terrain, sections and roof photographs before applying any historic elevation.

## Production priorities

| Location | Source finding | Modelling implication |
|---|---|---|
| ULOT VBL10355 | Historical top 87.707 m, only 0.159 m above current grade. The [oblique view](https://www.google.com/maps/@49.2654904,-123.249262,159a,35y,39.47t/data=!3m1!1e3) shows the open playing field by the Nest. | Model MacInnes Field above the parking deck. Keep the covered eastern walkway and west lights distinct. |
| PARR VBL10054 | Historical upper and lower decks at 85.672 and 81.672 m. The inventory top is 99.535 m. | Preserve the [north precinct correction](../../Scripts/Build_North.py) for the Rose Garden and extend the exposed slope details separately. |
| NITO VBL10230 | Objects 279 and 280 cover 15.24 and 100.25 m² with heights 3 and 4.491 m. The inventory lists 27.34 m. | Separate the garden structures from the tall tree canopy. The [UBC map](https://botanicalgarden.ubc.ca/wp-content/uploads/2026/04/nitobe_map-1.pdf) distinguishes the gate, viewing pavilion, tea house and waiting pavilion. Prioritize the [2026 restoration photographs](https://botanicalgarden.ubc.ca/news-events/living-by-omotenashi-restorations-with-care-at-nitobe-memorial-garden/) for materials. |
| LMPF VBL10139 | The former FIRE centroid lies 303.991 m from the present Lower Mall site. The footprints have zero overlap despite sharing an ID. | Keep the current Lower Mall outline and exclude the historical position. |
| IVYH VBL10265 | The older 67 m structure shares the modern outline. The modern inventory top is 11.749 m lower. | Prefer as-built tower and penthouse elevations. A permit profile could predate changes. |
| CEML VBL10330 | Objects 416 and 613–615 give a broad 99.95 m roof and smaller 100.95, 103.95 and 106.95 m tiers. | Separate the low dark red workshop wing from the taller silver East Mall volumes. |
| SWNG VBL10304 | Objects 387 and 657 give tops of 96.95 and 106.95 m. | Use the low southern wing and the taller north block with its glazed stair. |
| LIFE VBL10248 | Object 591 has a 6 m profile and objects 300 and 592 have 18 m profiles. | Distinguish the southern lower structure. The [northeast corner](https://www.google.com/maps/@49.2671014,-123.2504253,96a,35y,39.47t/data=!3m1!1e3) now adjoins a loading cut beside Recreation Centre North. |
| TENN VBL10090 | The two separate outlines carry different source heights. Object 92 is 14.328 m tall and object 93 is 12.950 m. | Build separate tennis hall and air-supported membrane profiles. |

## Changes in coverage

The 19 current entries without historical structures are BCR7A–C, EXH1–2, GATN, IVYM, LMP1–6, LMPP, ORCC, SBUS, SYMY, THRY and VERV. Five IDs changed code. The old and current pairs are BCR9 → ECHO, GATE → GWHB, FIRE → LMPF, SBME → SHRM and CRYC2 → TMHL. Link by UID and inspect position, especially for FIRE.

- Old POWR structures overlap parts of SBUS. STJC structures overlap LMP1, LMP3 and LMPP. Avoid adding both generations at once.
- The old 3800 footprint has no overlap with a modern building. Its nearest current outline is THRY at 58.477 m. Establish what occupies that land from recent photographs before modelling. The TEF4 record has zero height and lies 5.165 m from TEF3.
- All 40 detached structures have under 50% overlap with any current primary footprint. Six lack a parent ID. The unassigned objects are 720 near STAD, 729 near EXH1, 730–732 near THRY and 741 near REN2. Investigate current imagery and property boundaries before creating new campus records. Most report a generic 3 m height.
- Historical geometry covers just 51.0% of today's BOT4 polygon and 44.8% of BOT7. The opposite occurs at IVYT where the present polygon covers only 44.3% of the old union. Use the active building file for extents.
