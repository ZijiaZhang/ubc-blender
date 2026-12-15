# Chemical and Biological Engineering · v023

`EastEngineering_Chemical.py` uses `EastEngineering_Facades.py` to publish `ChemicalMall` at 2360 East Mall. Supersede the VBL10062 mass and inferred CHBE skin together. The collection includes the Clean Energy Research Centre (CERC), the service court and the Digital Design Studio. The old service building is a separate polygon within the parent record. The eastern frontage lies on SEC_007_011 and SEC_007_010.

## Geometry and dates

- Both rings in UBCV `ubcv_buildings.geojson` were projected to EPSG 32610 in metres, offset by (481536, 5457152) and transformed to the Garden frame. The narrow passage between the stair cores and the south wing ends at GIS 438 on the west, 403 on the east. Use 173 for the south exit, 235 for the west lab and 944–945 for the two north doors. Routes 6037, 3124 and 4324 locate the approaches. `ubcv_subbuildings.geojson` identifies CERC as VSBL10288, a 24.7 m segment of the low west wing.
- The UBC parent height is 27.00832 m. [UBC historical geometry](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0) records 63–64 and 688–689 give elevations 102.4, 122.4, 105.392 and 104.392 m. The EPSG 3979 HRDEM 1 m surface shows the east wing near 105 m, the main roof around 122 m, the two stair towers near 125 m and stacks around 127 m. Use the local TIN for each approach. The primary facade shows six visible levels and an unusually high ground storey. GIS gives seven floors. No extra storey was placed above the measured roof.
- [UBC DP23010](https://planning.ubc.ca/DigitalDesign) and the [SHAPE drawing set](https://planning.ubc.ca/sites/default/files/2023-04/DP23010%20-%20Architectural%20Drawings%20230331.pdf) supply A011 for loading, approaches and bike racks, A015 for site sections and A300 for the north-facing addition. The opening is documented by [UBC Applied Science on April 7, 2026](https://apsc.ubc.ca/news/2026/new-space-for-creativity-and-collaboration). The 2024 parent ring predates the completed addition. The north extension occupies the southern end of the old driveway polygon and respects the detached store. It uses the plan proportions relative to the existing court walls and the local grade, with an estimated north edge near Garden Y −697.42.

## Photographic cues

[UBC Properties Trust](https://ubcproperties.com/project/chemical-biological-engineering-building-clean-energy-research-centre/) documents the west entrance, silver stair tower, low two-storey laboratories, masonry and rooftop pipes. [Formosis](https://www.formosis.ca/work/ubc-chem-bio) shows the open upper screen at the rear and the metal sunshade section in detail. The east screen is modeled with visible upper openings and braces. [Google oblique view](https://www.google.com/maps/@49.2625712,-123.2464966,121a,35y,39.47t/data=!3m1!1e3) informs the roof monitors and plant.

Google Street View, August 2024, was used for exterior design cues. The observations are directional, independent of GIS control.

- West `rzlhvZOHUYnu1Ng-pD-1Jw` facing 62° shows both levels of the pale lab, loading frontage, canopy and racks.
- East `7rf7xgtmfxxXMYBmyhx3AQ` facing 242° shows narrow glazing on the flank of the silver service tower, a dark canopy and white doors.
- South `3FOiaYl00qjOSizoERH9aA` facing 332° shows the undercroft and round supports, operable windows with slim side panes and horizontal sunshades above.
- North `CIfsPZlq4naFY_fG9VganQ` facing 152° shows the partially constructed studio, glazed stair towers, stacks and rear ribbon windows. Construction-period objects were excluded.

Brick colour distribution, cavity depth, blade and column spacing, roof pipe routing, central utility enclosure, screen details and the placement of entrance hardware are interpretations. The north gate, recycling enclosure, shutters and local planting remain simplified. The addition is based on permit drawings and the completion announcement. No new preview, QA or controller runs were performed. Pending user testing.
