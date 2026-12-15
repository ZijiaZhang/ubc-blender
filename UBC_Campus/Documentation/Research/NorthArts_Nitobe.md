# Nitobe Memorial Garden

**Production handoff · pending user testing**

The [NitobeGarden module](../../Scripts/NorthArts_Nitobe.py) replaces `BLD_NITO_NitobeMemorialGarden_Blockout` in NorthTerrain. This UID has no separate CampusSkin envelope. The three old prisms share a 27.3399 m reported building height. Their common top is 104.8374 m above datum, far above the documented one-storey structures.

## Plan and height sources

The [UBC NITO footprint](../../References/Buildings/ubcv_buildings.geojson) supplies the three separate plans. [UBC entrance points](../../References/Buildings/ubcv_building_entraces.geojson) 304, 942 and 1130 identify the garden gate, tea house entrance and kiosk. Garden coordinates use the clock tower frame from [Geo.py](../../Scripts/Geo.py) following conversion from WGS 84 to EPSG 32610 and subtraction of (481536,5457152). The placements are in metres.

| Feature | Garden position | Elevation basis |
|---|---|---|
| Garden gate | −403.2645, 109.3587 | Terrain below point 304 with an estimated timber ridge |
| Kiosk | −401.128, 113.589 | Local terrain plus a 2.94 m roof |
| Ichibō-an | Main ridge at −413.155, 72.841 | July 2023 UBC object 280, base 77.379, top 81.87 |
| Western outbuilding | −453.981, 60.094 | July 2023 UBC object 279, base 76.7, top 79.7 |

The [UBC historical building layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) and the [project survey notes](GeographicAudit_Structures.json) separate the lower roof heights from the more recent inventory value. The old tea house top is 22.97 m above object 280. The model uses the earlier roof height with the current stepped footprint. Roof pitches, shoji spacing and beam profiles are estimates. The smaller western outbuilding has an uncertain use.

## Garden context

The [UBC garden guide](https://botanicalgarden.ubc.ca/wp-content/uploads/2026/04/nitobe_map-1.pdf) places the family viewing shelter at stop 15 and identifies the 77-log bridge at stop 7. The [tea house and roji guide](https://botanicalgarden.ubc.ca/news-events/the-tea-house-and-roji/) informs the wooden sliding screens and winding stepping-stone approach. The [2026 restoration account](https://botanicalgarden.ubc.ca/news-events/living-by-omotenashi-restorations-with-care-at-nitobe-memorial-garden/) describes the newer Douglas fir shelter, white plaster, restored foundation stones and dark basalt. It takes precedence over the older guide's species description for the viewing shelter. The [restoration event](https://botanicalgarden.ubc.ca/news-events/celebrating-nitobe-memorial-gardens-revitalization/) documents two interpretive signs at the main gate.

The [UBC photograph of the renovated bridge](https://botanicalgarden.ubc.ca/wp-content/uploads/2026/06/IMG_0573-768x576.jpg) shows a shallow timber arc and two pairs of supports. [Additional pond and pavilion views](https://vancouversbestplaces.com/city-of-vancouver/university-british-columbia-ubc/botanical-garden/nitobe-memorial-garden/) inform the open sightlines and low walls. The bridge follows [hardscape polygon 4161](../../References/GIS/ubcv_landscape_hard.geojson) across [ornamental pond VWF10003](../../References/GIS/ubcv_municipal_waterfeatures.geojson). Its deck extends beyond both edges of the approximately 7.83 m water crossing. The deck has continuous collision and separate exposed timber ends. The existing pond terrain stays in place.

Pavilion offsets, bridge spring points, low perimeter wall lengths and gate design remain estimates. Nine maples and local shrubs are artistic placements for areas with sparse tree records. Existing survey trees remain intact. The complete garden boundary, lanterns, other crossings, western waiting shelter and stone basin require further work. `NitobeGate` and `NitobeTea` are authored camera positions. This release has no preview render, walk test or completed-exterior designation.
