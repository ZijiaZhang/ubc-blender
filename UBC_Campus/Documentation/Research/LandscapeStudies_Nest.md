# The Knoll and Roots on the Roof

v022 · KnollGarden · **Pending user testing**

[LandscapeStudies_Nest.py](../../Scripts/LandscapeStudies_Nest.py) adds the edible garden above the southwest wing of the AMS Student Nest, plus a short stretch of the Knoll where the lawn descends toward the glass wall. [UniversityStudies_Nest.py](../../Scripts/UniversityStudies_Nest.py) supplies the 103.000 m deck, rooflight, parapets and occupied building below. [StreetStudies_Knoll.py](../../Scripts/StreetStudies_Knoll.py) handles the adjacent pedestrian space.

## Evidence

- The [UBCV soft landscape inventory](../../References/GIS/ubcv_landscape_soft.geojson) identifies a 1,180.73 m² lawn in row 4420, object 2729, and a roughly 401 m² planting bed in row 4861, object 3582. The latter is a generalized outline of the rooftop growing area. Its oval does not define the shape of the wooden beds.
- [UBC Planning's aerial view of University Commons](https://planning.ubc.ca/sites/default/files/2024-06/UCOM08.jpg) locates the open roof plots around the long central skylight. [The permit drawings](https://planning.ubc.ca/sites/default/files/2020-02/sub%20Revised%20Architectural%20Plans%20-%20January%202012.pdf#page=14) show a future greenhouse. I left that structure out pending evidence of its construction.
- [Roots on the Roof](https://rootsontheroof.ca/garden/) describes vegetable, herb and pollinator planting. [UBC Farm](https://ubcfarm.ubc.ca/teach/case-studies/urban-ag/) documents the garden’s use. The [AMS site photographs](https://www.ams.ubc.ca/wp-content/uploads/2023/07/097-24-Admin-Office-Goals-Presentation.pdf#page=7) inform the scale and construction of raised planters. No image content is redistributed.
- [University Commons photographs](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/university-commons) and [site-plan contours](https://planning.ubc.ca/sites/default/files/2020-02/sub%20Revised%20Architectural%20Plans%20-%20January%202012.pdf#page=2) inform the lower lawn and retaining arcs.

## Modeling choices

The summer estimate uses 23 timber plots in four groups and five cane trellises. Plank joints, galvanized straps, bolt heads, drip lines, markers and crops are original geometry. The plan leaves aisles around the skylight, between rows, and along the outside edge. The plot count, spacing, irrigation and planting schedule are estimates. A single box per bed provides contact. Four additional boxes match the rooflight and three parapets visible in NestMall.

On the Knoll, the original terrain and tree transforms remain in place. The three concrete arcs follow the south slope east of Garden x 166 m. Tapered caps and risers follow terrain height at each sampled station. Arc counts, cross sections and unit joints are inferred. The turf authoring pass places short dry grass and clover only on lawn material. It uses existing summer foliage shading and a 30 m runtime draw distance for the fine lawn detail.

**RoofPlots** looks northwest from the deck through the western crop rows. **KnollTerrace** looks northeast from the pedestrian side of the slope. These are authored viewpoints. No preview images or test results accompany this increment.
