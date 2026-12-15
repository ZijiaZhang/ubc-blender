# Secondary roofs and short links under 75 m²

Source memo for exterior modelling, 13 December 2026. This complements [the larger roof candidates](GeographicAudit_ExteriorSources9.md). The two strongest detached additions in the smaller group are a narrow glasshouse east of the Botanical Garden workshop and a shed on Volkoff Lane. Four other polygons describe raised links where a ground-level block would close a walkway or road.

## Source hierarchy

1. Use the [current UBC building footprints](../../References/Buildings/ubcv_buildings.geojson) and [campus boundary](../../References/GIS/ubcv_legal_boundary.geojson) from [UBC Geographic Open Data](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) for the main campus plan. A station or centroid identifies the neighbourhood of a feature. It cannot place a door or a bearing wall on its own.
2. The [2023 UBC Campus and Community Planning layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) provides historical geometry for six possible matches. [Original polygon query](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0/query?objectIds=713%2C722%2C723%2C733%2C742%2C748&outFields=OBJECTID%2CBLDG_UID%2CBLDG_CODE%2CVBST_UID%2CSTRUC_TYPE%2CBLDGHEIGHT%2CBASEELEV&returnGeometry=true&outSR=26910&f=json) returns NAD83 UTM zone 10N. See [historical source notes](GeographicAudit_Structures.md) for the transformation and datum limitations. The identical 3 m height field on these six records offers little evidence for a specific eave or ridge.
3. All way numbers below refer to community mapping. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Derived positions use the [local extract](../../References/GIS/OSM/ubc.osm.pbf) dated 5 December 2026, [provenance and hashes](../../References/GIS/OSM/provenance.json). Live links may show later edits. These candidate outlines are independent of surveyed geometry. Nearest building codes indicate locations only.
4. Linked Google Maps views describe visible roof shape, colour and surroundings. Camera offsets and data age vary. All imagery remains with the source. No aerial capture date is assumed.

## Scope and alignment

Of the closed ways carrying a building tag, 25 valid polygons had plan area at least 25 and below 75 m², a centroid inside the legal boundary and at most 18% of their own area covered by the union of current UBC building outlines. The area filter uses 72,800 m per longitude degree and 111,200 m per latitude degree. Relations, open ways, smaller roofs and building parts without a building tag fall outside this selection. A match here does not establish a missing building or a new completion.

Centres are given as **Garden x, y in metres**. To place an OSM point use WGS84 longitude and latitude, project to EPSG 32610 and subtract the CLCK pivot east 481546.44009164, north 5457207.54872128. With the resulting east and north offsets E and N, compute x = E cos 28° + N sin 28° and y = N cos 28° − E sin 28°. For a footprint, transform every vertex of the linked way. Rounded centroids and extents below are for locating candidates. The historical datum operation has nominal horizontal accuracy of 4 m.

## UBC historical records

The centres and areas in this table come solely from the [UBC historical structure index](GeographicAudit_Structures.json).

| UBC site | Object | Structure | Historical centre (m) | Area (m²) |
|---|---:|---|---:|---:|
| THAC2 | 713 | VBST10712 | 557.29, −1619.44 | 35.69 |
| FPIN | 722 | VBST10721 | −37.23, −1319.11 | 76.16 |
| BOT6 | 723 | VBST10722 | −277.62, −1423.48 | 75.39 |
| TRF02 | 733 | VBST10732 | 509.18, −2862.66 | 65.13 |
| FRM2 | 742 | VBST10741 | 149.63, −2172.40 | 37.02 |
| FRM2 | 748 | VBST10747 | 74.78, −2142.74 | 48.87 |

## Community mapping near those six records

Offsets compare plan centroids. The area filter was applied to OSM, which is why two UBC areas above exceed 75 m². A small centre difference can still accompany a substantial footprint difference.

| OSM way | OSM area (m²) | Nearby UBC object | Offset (m) | Exterior evidence |
|---|---:|---:|---:|---|
| [741500705](https://www.openstreetmap.org/way/741500705) | 35.3 | 713 | 0.28 | [Thames Court](https://www.google.com/maps/@49.256879,-123.2363884,84a,35y,332h/data=!3m1!1e3) has a compact, almost square hipped roof in the planted court at 5880 Hampton Place. |
| [98969450](https://www.openstreetmap.org/way/98969450) | 61.7 | 722 | 3.48 | A [light rectangular roof](https://www.google.com/maps/@49.2567653,-123.2455511,99a,35y,332h/data=!3m1!1e3) sits north of the long FPIN outbuilding 721. Shadow obscures the western portion. The two plan extents differ substantially. Retain the UBC shape as the starting point. |
| [666222634](https://www.openstreetmap.org/way/666222634) | 66.6 | 723 | 0.14 | Southern of the [two pale greenhouse vaults](https://www.google.com/maps/@49.2548428,-123.2475376,90a,35y,332h/data=!3m1!1e3). The north one is 725, discussed in [volume 9](GeographicAudit_ExteriorSources9.md). |
| [571468962](https://www.openstreetmap.org/way/571468962) | 65.3 | 733 | 0.81 | South Campus service structure. Historical association only. No independent evidence for its present form. |
| [1066266565](https://www.openstreetmap.org/way/1066266565) | 50.3 | 742 | 2.24 | [Farm outbuildings](https://www.google.com/maps/@49.2507574,-123.2377716,86a,35y,332h/data=!3m1!1e3). A white and grey pitched roof adjoins a shorter flat roof. The OSM outline may include an additional covered area. |
| [715585650](https://www.openstreetmap.org/way/715585650) | 67.1 | 748 | 0.97 | [Farm tool shed](https://www.google.com/maps/@49.2506846,-123.2388296,95a,35y,332h/data=!3m1!1e3). A ribbed silver roof is partly visible beneath a tree. Historical parent FRM2 differs from nearest current footprint FRM5. The latter does not establish ownership. |

## Additional OSM candidates and visibility limits

The coordinates below derive solely from the OSM extract. Use them to find the relevant part of the plan, then match the path edges and adjacent UBC buildings. There is no separate UBC outbuilding centroid within 3.5 m of these candidates in the historical source.

| Location | OSM way | Centre (m) | Area (m²) | Reference and interpretation |
|---|---|---:|---:|---|
| Botanical Garden workshop | [98830554](https://www.openstreetmap.org/way/98830554) | −264.48, −1435.91 | 27.8 | The [narrow mint-coloured glasshouse](https://www.google.com/maps/@49.2548428,-123.2475376,90a,35y,332h/data=!3m1!1e3) stands between the workshop and the east hedge. It has a central north–south ridge with pale end bays. The OSM rectangle spans x −266.01 to −262.95, y −1440.47 to −1431.34. Preserve its separation from the two larger tunnels. |
| Volkoff Lane | [1434713583](https://www.openstreetmap.org/way/1434713583) | 11.71, −178.15 | 72.2 | [Grey gable](https://www.google.com/maps/@49.2659882,-123.2523578,83a,35y,332h/data=!3m1!1e3) between two trees on the south edge of the lane, near CHEM and HENN. The ridge runs along Garden y. The plan spans x 8.73 to 14.68, y −184.48 to −171.81. |
| BRIM and MCLD | [89174693](https://www.openstreetmap.org/way/89174693) | 21.29, −713.12 | 68.7 | [Raised glazed corridor](https://www.google.com/maps/@49.261012,-123.2487682,106a,35y,39.47t/data=!3m1!1e3) with a dark roof and light frame beside Engineering Road. The ends step into the existing façades. |
| CEML and CEME | [1184523438](https://www.openstreetmap.org/way/1184523438) | 35.06, −596.98 | 67.2 | [Narrow bridge](https://www.google.com/maps/@49.2620701,-123.2493554,96a,35y,39.47t/data=!3m1!1e3) spanning Applied Science Lane. Its long dark roof runs from the laboratory toward the main block. |
| HENN and HEBB | [89147571](https://www.openstreetmap.org/way/89147571) | 55.53, −168.35 | 49.5 | [Volkoff Lane crossing](https://www.google.com/maps/@49.2662521,-123.2518906,80a,35y,332h/data=!3m1!1e3). A narrow rectangular roof spans the route with bright edges and a flat upper surface. |
| MCLD and ICCS | [89385502](https://www.openstreetmap.org/way/89385502) | −22.93, −733.19 | 31.0 | [Curved passage](https://www.google.com/maps/@49.2614405,-123.2491736,86a,35y,332h/data=!3m1!1e3) above the planted walk. Use the bend in the 27-node way. A rectangle between its extreme corners would consume much of the garden. |
| BALM | [1116106003](https://www.openstreetmap.org/way/1116106003) | 857.92, −1572.27 | 61.5 | [Balmoral entrance](https://www.google.com/maps/@49.2585298,-123.2330564,85a,35y,332h/data=!3m1!1e3). A pale rectangular parapet encloses a gravel roof over the vehicle loop. A darker glazed grid links it to the main façade. |
| ORCH | [800010195](https://www.openstreetmap.org/way/800010195) | −213.74, −715.69 | 62.3 | [Orchard Commons](https://www.google.com/maps/@49.2607684,-123.2515986,79a,35y,332h/data=!3m1!1e3). The small flat connector abuts Open Kitchen. Preserve broad stepped seating to its west and planting to its east. |
| TPR5 and TPR4 | [691140428](https://www.openstreetmap.org/way/691140428) | −284.25, −899.23 | 58.2 | [West Mall frontage](https://www.google.com/maps/@49.2590137,-123.2512611,85a,35y,332h/data=!3m1!1e3). Rectangular planted roof on the short segment between two blocks, facing Thunderbird Crescent. The photo leaves the height below unclear. |
| LOGN | [457369539](https://www.openstreetmap.org/way/457369539) | 69.25, −1150.34 | 36.7 | [Logan Lane](https://www.google.com/maps/@49.257946,-123.245349,93a,35y,39.47t/data=!3m1!1e3). A short brown pitched roof under trees between the townhouses and path. The roof colour matches the dwellings. |
| FNLH | [99436422](https://www.openstreetmap.org/way/99436422) | −321.10, −22.39 | 60.6 | [Partial roof](https://www.google.com/maps/@49.2658087,-123.257401,79a,35y,332h/data=!3m1!1e3) under trees between the Longhouse and parkade. OSM labels an eight-sided feature Spirit House. The roof is partly obscured and that name has no independent confirmation here. |
| Binning Road | [808140914](https://www.openstreetmap.org/way/808140914) | 778.36, −2255.47 | 64.2 | [Long turquoise feature](https://www.google.com/maps/@49.2527746,-123.2295871,82a,35y,332h/data=!3m1!1e3) on the wooded side of the road. Its section and use are uncertain. Leave the space open until an exterior photograph establishes walls. |
| NITO and VNR07 | [56055489](https://www.openstreetmap.org/way/56055489) | −448.80, 50.69 | 28.3 | [Tree canopy](https://www.google.com/maps/@49.2658454,-123.2594226,91a,35y,332h/data=!3m1!1e3) hides the mapped shed. Keep it as an unresolved location. |

The remaining six ways are small service or yard features. Two carry service tags, three carry shed tags and one carries a general building tag. They lack independent evidence for their present form. They remain outside the main campus building count. Source way links are [1382739264](https://www.openstreetmap.org/way/1382739264), [1382739254](https://www.openstreetmap.org/way/1382739254), [1066488326](https://www.openstreetmap.org/way/1066488326), [1066488327](https://www.openstreetmap.org/way/1066488327), [1066489598](https://www.openstreetmap.org/way/1066489598) and [98675533](https://www.openstreetmap.org/way/98675533).

## Totem Park doorway reference

This separate observation concerns TPR7, outside the 25-way selection. The [south view](https://www.google.com/maps/@49.25622,-123.25139,97a,35y,39.47t/data=!3m1!1e3) and [north view](https://www.google.com/maps/@49.257596,-123.251423,68a,35y,180h,41t/data=!3m1!1e3) show the amenity pavilion's folded roof, a side walk under the projecting edge and a level path from the parking loop. The [August 2024 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=8GvxI2i7tAG0abOy0jiA6A&heading=230&pitch=0&fov=50) puts the glazed pair within roughly 2° of heading 230° from 49.2571763, −123.2512228. A red-orange panel stands on its left and low benches on its right. The line to the interior GIS main point lies about 28° farther south. Use the threshold by the paved approach for the exterior entrance and retain the source point in the inventory.

## Supplement for smaller footprints

Applying the same OSM selection with a lower threshold of 12 m² and an upper limit below 25 m² yielded two additional ways. These lie outside the 25-way group above. Coordinates and areas in this section are derived from OpenStreetMap. The campus map should govern the adjacent façades and passage width.

| Site | OSM way and approximate Garden vertices | Evidence | Limits |
|---|---|---|---|
| Green College north garden | [682135261](https://www.openstreetmap.org/way/682135261), 23.6 m². (79.85, 481.22), (85.25, 480.60), (84.76, 476.30), (79.37, 476.92) | The [plan view](https://www.google.com/maps/@49.2714962,-123.2557684,74a,35y,332h/data=!3m1!1e3) and [oblique](https://www.google.com/maps/@49.2710122,-123.2557684,72a,35y,39.47t/data=!3m1!1e3) show a shallow mauve-grey rectangular roof with a pale edge beyond a curved garden path. The [Green College grounds photographs](https://greencollege.ubc.ca/residence-rooms-and-grounds) provide planting context. | No clear evidence of wall material, door positions, occupancy or construction date. |
| Koerner Pavilion and Centre for Brain Health | [451632469](https://www.openstreetmap.org/way/451632469), 19.0 m². (380.29, −599.92), (386.23, −599.87), (386.20, −603.09), (380.32, −603.14) | [UBC Properties Trust](https://ubcproperties.com/project/djavad-mowafaghian-centre-for-brain-health/) confirms a sky bridge. A [roof view](https://www.google.com/maps/@49.2642105,-123.2451078,91a,35y,332h/data=!3m1!1e3) and [south oblique](https://www.google.com/maps/@49.263684,-123.2451078,74a,35y,39.47t/data=!3m1!1e3) show a short high link, a light gravel surface with pale edge trim and an apparently plain south face. | Only the high link is directly visible. The exact sill elevation and panel divisions remain uncertain. Preserve the exterior space beneath it. |

## Farm shed photograph dates

- Near object 748, the [July 2011 southeast approach](https://www.google.com/maps/@?api=1&map_action=pano&pano=oNfaFni5PTW_en5fsRT-mA&heading=312&pitch=0&fov=85) shows a low shed with beige vertical planks, a ribbed silvery roof, pale gutter, flowering vines and a large tree behind. The long wall is blank where visible. The [overhead view](https://www.google.com/maps/@49.2506846,-123.2388296,95a,35y,332h/data=!3m1!1e3) confirms a similar roof in the same planted corner. Leaves hide part of the footprint.
- Near object 742, the [July 2011 approach](https://www.google.com/maps/@?api=1&map_action=pano&pano=ogyyJvt5w0qe2F8zTUR66Q&heading=346&pitch=2&fov=65) shows the older flat-roofed block to the southwest with ribbed grey walls, a yellow door and low bicycle racks. Trees and the block obscure the area beyond it. The [overhead view](https://www.google.com/maps/@49.2507574,-123.2377716,72a,35y,332h/data=!3m1!1e3) and [oblique](https://www.google.com/maps/@49.250067,-123.2377716,81a,35y,43t/data=!3m1!1e3) distinguish that block from a white and light grey pitched roof to the northeast. A short mottled section sits beside the latter roof. The 2011 image alone cannot establish when the pitched roof appeared or whether it has enclosed sides. Do not transfer the yellow door to the pitched roof without another photograph.
