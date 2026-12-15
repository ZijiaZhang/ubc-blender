# Food, Nutrition and Health

2205 East Mall · FNH · VBL10082 · SEC_006_011 · exterior production pending user testing

[ScienceStudies_Food.py](../../Scripts/ScienceStudies_Food.py) adds the `FoodMall` collection with `FoodFront` at the entrance and `FoodAnnex` facing the south addition. Archive `BLD_FNH_FoodNutritionandHealthBuildin_Blockout` and `FNH | Campus envelope` in the parent assembly. Keep Beaty, which touches the west edge near Garden (38, −451).

## Geographic controls

The [campus outline](../../References/Buildings/ubcv_buildings.geojson) covers 1,828.55 m² in 35 vertices. The model follows that survey in the 28° Garden frame at EPSG 32610 origin (481536, 5457152). Two East Mall doors are set about 3.5 m back under the upper slab. [Entrances](../../References/Buildings/ubcv_building_entraces.geojson) and [routes](../../References/GIS/ubcv_routes.geojson) locate five exterior openings.

|Opening|Garden coordinates, m|Design level, m|
|---|---|---:|
|677, main|91.8786, −457.6048|91.071|
|948, east|91.8492, −452.6570|91.071|
|115, inner court|78.7684, −462.2140|91.067|
|193, north service|76.9425, −441.5747|88.876|
|194, northwest|39.9280, −450.0535|91.069|

The approach on route 6881 skirts the southern end of the four estimated risers. The northern portion of the landing has an inclined support underneath its steps. The courtyard path is route 4802. The enclosed 4803 connection is outside the scope of this exterior. Foliage follows [beds 2327, 2273 and 11958](../../References/GIS/ubcv_landscape_soft.geojson). Existing survey trees stay in place.

The [2 m DSM](../../References/Terrain/dsm.tif) shows medians of 102.890 m in the north wing, 102.807 m in the east bar, 103.280 m on the newer south addition and 105.768 m on its mechanical housing. Model roof levels are 102.943 m, 103.278 m and 105.847 m. The original 90.9149 m grade plus 16.29 m height fixes the highest flue at 107.2049 m. Individual stack diameters, rooftop edges and vent locations are approximate.

## Architecture and streetscape

- [UBC Facilities](https://facilities.ubc.ca/resources/food-nutrition-and-health-building/) dates the original concrete building to 1982. [UBC Properties Trust](https://ubcproperties.com/project/food-nutrition-and-health-building/) dates the Maples Argo extension to 2006. Its [south photograph](https://ubcproperties.com/wp-content/uploads/2023/08/FNH-exterior-for-UBCPT-2-1536x1024.jpg) shows continuous blue spandrel bands, two projecting silver blades above each upper window ribbon, the narrow stone apron and four flues.
- The [UBC Admissions view](https://you.ubc.ca/wp-content/uploads/2013/06/UBC-Food-Nutrition-and-Health-Food-Nutrition-Health.jpg) establishes the deep timber soffits, upper concrete frame, dark horizontal window groups, recessed entrance pair, round pier, hedge, small marker stone and stair-to-slope transition. [LFS wayfinding](https://reachout.landfood.ubc.ca/files/2013/10/03Freybe.jpg) provides the sign colour, post profiles and wording. [Beaty addition drawings, sheet DP G0.04](https://planning.ubc.ca/sites/default/files/2022-11/UBC%20Beaty%20Addition%20-%20Architectural%20-%20Issued%20for%20DP%20R2%20-%20220907.pdf#page=5) locate the adjoining court and shared edge.
- The calibration team identified the [north side](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2641673%2C-123.250379&heading=137.71&pitch=7.53&fov=75), [northwest return](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2641261%2C-123.2505111&heading=162.50&pitch=10.69&fov=75) and [eastern planting](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2639929%2C-123.2490344&heading=233.83&pitch=6.99&fov=75) in August 2024 imagery. The [southern view](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2636297%2C-123.2493098&heading=323.85&pitch=11.04&fov=75) shows X-shaped braces. [Google Maps 3D](https://www.google.com/maps/@49.2634561,-123.2500231,110a,35y,39.47t/data=!3m1!1e3) separates the neighboring stair tower from FNH. The model cameras use independent stations to leave room for the mapped trees. Google positions did not alter the GIS alignment.

The connector glazing, north service recess, clerestories, stair geometry and soffit depths are estimates. The undercroft and hillside are fitted to the existing campus grade. Final viewpoint placement, movement, rendering and collision await user testing.
