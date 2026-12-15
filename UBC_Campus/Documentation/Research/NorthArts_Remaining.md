# Remaining north campus registration questions

13 December 2026 · Research supplement to [BuchananCourt](NorthArts_Buchanan.md) and [BarberService](NorthArts_BarberService.md) · Pending user review

The published meshes remain unchanged. These measurements concern source coordinates, reference photographs and two elevation decisions. No renderer or controller checks were run.

## Irving K. Barber Learning Centre, VBL10080

**Use the lower landing for 890. Reserve a second elevated opening near 260 for a future revision.** This interpretation has moderate confidence. Two storeys have openings in nearly the same part of the southern wall. The maps do not link their door symbols to survey record numbers.

The [UBC Level 1 and 2 plan, page 1](https://wiki.ubc.ca/images/e/ee/IKBLC_Map_%28as_of_Sep_2013%29.pdf#page=1) has East Mall above the plan and the south wing on the right. At the right edge, Level 1 shows an outward opening where the long corridor meets the stair landing. Level 2 has another opening in line with the upper corridor and its exterior return. Each is distinct from the more westerly café terrace near 889. The [current UBC accessibility guide](https://ikblc.ubc.ca/accessibility-guide-2/) links a [campus-hosted two-level map](https://ikblc-16mar2016.sites.olt.ubc.ca/files/2025/09/Irving_K._Barber_Learning_Centre_Map_2013.pdf#page=1). Its host path dates to September 2025, but the map itself has an older edition title. It should not be presented as a 2025 survey.

The [UBC footprint](../../References/Buildings/ubcv_buildings.geojson) gives a short south segment from (82.4959, −71.8629) to (97.4674, −71.7065) in Garden metres. Orthogonal projections of the [entrance records](../../References/Buildings/ubcv_building_entraces.geojson) onto this segment give the following locations. Indices start at zero. Positive outward distance is on the public side of this southern wall.

| Record | UBC status and edit | Garden XY | Projected Garden XY | Outward distance | 1 m DTM at record |
|---|---|---|---|---|---|
| 260 | Current, November 2022 | 86.0767, −71.3649 | 86.0815, −71.8254 | −0.4605 m | 87.395 m |
| 890 | Current, July 2024 | 86.9959, −72.8000 | 86.9856, −71.8160 | +0.9841 m | 84.696 m |
| 891 | Current, July 2024 | 82.5194, −72.0181 | 82.5178, −71.8627 | +0.1555 m | 88.076 m |

The plan distance between 260 and 890 is 1.704 m before projection and just 0.904 m along the wall. Both are single tertiary records with rotation 118.2°. The source gives neither a floor number nor a surveyed sill height. The two samples differ by 2.699 m. Record 260 is inside the building polygon. The [bare-earth model](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif) interpolates under structures and across abrupt changes in grade. Directly outside this part of the wall at Garden x 87 m, sample heights at y −72, −73, −74 and −75 m are about 86.5, 84.7, 83.5 and 83.4 m. On a slope this steep, sampling a metre away can move the result to another level.

Use the Level 1 corridor and lower yard as the working association for 890. Level 2 near 260 is plausible from the plan and the higher adjoining terrace. The upper terrace near 889 and 891 is close to 88.05–88.08 m. Use that range as context only. The graphic is a wayfinding diagram and the exact centre lines and sill elevations require a dimensioned elevation or directly aligned current photograph. The plan contains more door symbols than can be assigned reliably to these records. Point 891 remains a separate exit at the western end of the segment.

The [2019 pedestrian view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3dLTTQ&heading=341&pitch=2&fov=72) looks towards the southwest terrace from (47.7914, −87.3245) m. It establishes the broad flight by 889. It cannot settle the eastern pair around x 86 m. The [available oblique](https://www.google.com/maps/@49.266458,-123.252425,93a,35y,39.47t/data=!3m1!1e3) and plan do not establish a separate elevated bridge. The existing model represents 890 and 891, leaving 260 unresolved. There is no basis here to add a skybridge.


On the [two-level plan](https://wiki.ubc.ca/images/e/ee/IKBLC_Map_%28as_of_Sep_2013%29.pdf#page=1), the stair-adjacent door centres fall roughly 23.2% and 23.6% of the way west from the eastern edge of the southern wing on Levels 1 and 2 respectively. The eastern and western footprint extremes near x 97.47 and 49.56 m put both axes near Garden x 86 m. The lower one appears slightly farther east, as does record 890. The diagram supports this general registration only. Its linework cannot resolve the 0.904 m offset precisely.

## Buchanan Block D, VSBL10028

**The broad roof surface of D registers at about 95.64 m.** The parent [inventory](../Building_Inventory.csv) assigns grade 85.5466 m and a height of 15.26 m to BUCH. The resulting 100.8066 m elevation is about 5.17 m above this roof. This difference applies to D only.

Use object 104 in the [UBC subbuilding survey](../../References/Buildings/ubcv_subbuildings.geojson), identifier VSBL10028 under VBL10323. Its six distinct vertices in Garden XY metres follow the source order.

| Vertex | X | Y |
|---|---:|---:|
| 1 | 97.6802 | 219.2648 |
| 2 | 18.2782 | 219.1289 |
| 3 | 18.2604 | 198.4085 |
| 4 | 85.3579 | 198.4628 |
| 5 | 91.3798 | 198.3200 |
| 6 | 97.7154 | 198.3309 |

The [UBC doors](../../References/Buildings/ubcv_building_entraces.geojson) give two anchors for the [bare-earth raster](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif). Record numbers are zero-based. Each sample is a local terrain estimate.

| Record | Garden XY, m | EPSG 32610 east, north, m | Grade | Roof above grade |
|---|---|---|---:|---:|
| 98, main paired west entrance | 18.2697, 209.3281 | 481464.2977, 5457400.9516 | 85.038 m | 10.60 m |
| 176, secondary south entrance | 56.6115, 197.9005 | 481503.5164, 5457408.8619 | 84.917 m | 10.72 m |

The southern wall at x 56.6115 m is at y 198.4395 m, about 0.54 m behind the secondary entrance point. Neither D entrance should move vertically with a future roof correction.

### Registration and confidence

I sampled the [NRCan campus surface mosaic](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) at integer Garden coordinates within the wall line, excluding the perimeter where the parapet affects readings. The transform follows [Geo.py](../../Scripts/Geo.py). Multiply the Garden row vector by the rotation with rows (0.8829, 0.4695) and (−0.4695, 0.8829), then add the tower offset (10.4401, 55.5487) and origin (481536, 5457152). Transform the resulting EPSG 32610 point to EPSG 3979 for nearest-cell sampling on the 1 m raster. Values below are in the source height system. Extra decimals allow the samples to be reproduced and do not imply survey-grade vertical precision.

| Inclusive Garden window, m | Samples | Median | Middle 50% | 5th–95th percentile |
|---|---:|---:|---:|---:|
| x 19–96, y 200–217 | 1,404 | 95.640 m | 95.626–95.666 m | 95.597–95.819 m |
| x 23–92, y 201–214 | 980 | 95.638 m | — | — |

The [UBC historical structure layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) independently places the top near this level. Its [local July 2023 record](GeographicAudit_Structures.json) for object 408, VBST10407, has centre (58.8367, 208.4355) and bounds (18.260, 190.912) to (97.715, 219.265). The southern extent includes part of a connector. The stored base of 81.767 m and height of 14.5 m give 96.267 m, 0.627 m above the sampled roof. That offset is compatible with a raised parapet, but the source lacks an explicit vertical datum and the historical horizontal transformation has nominal 4 m accuracy. Use the contemporary polygon for the outline. A cap at 96.27 m remains provisional.

### Current visual record

UBC's Centre for Accessibility [published illustrated directions on 14 May 2026](https://blogs.ubc.ca/access/2026/05/14/3-1-overview-accommodated-exam-procedures/). Its [main entrance photograph](https://blogs.ubc.ca/access/files/2026/05/Picture-7.jpg) shows pale columns, a raised glazed connector, a shaded undercroft and bicycle stands. The [secondary entrance photograph](https://blogs.ubc.ca/access/files/2026/05/Picture-8.jpg) shows the BUCHANAN D lettering, low entrance canopy and two upper rows of paired steel-framed windows with dark blue-grey spandrels and lower tilting transoms. This supports a ground storey and two upper rows facing the court. The publication date does not establish when the photographs were taken.

I found no dated reconstruction view specific to D that supersedes those photographs. The nearby Tower and the [renewal of Buchanan A and B](https://proscenium.ca/work/ubc-buchanan-buildings-a-b/) concern different buildings.

### Scope of a future geometry revision

Retain the original [BuchananCourt](NorthArts_Buchanan.md) source and the older façade it masks. Isolate the D shell and collider at the C and E connections before changing the roof. Bring the D relief in Street_Backdrop and the v051 window rows into agreement with the three visible storeys and 95.64 m roof surface. Preserve the west and north service conditions, entrance bases, lettering, other wings and landscape. The v051 glazed connector near x 27–29, y 192–197 m has a separate elevation of 92.1 m. Keep it independent of the roof adjustment. No global downward translation is warranted.
