# Exchange Residence elevated podium

UniversityStudies_Residence calls the rooftop function in LandscapeStudies_Exchange. Its new planting stays in ExchangeMall. Pending user testing.

[DIALOG’s design account](https://dialogdesign.ca/projects/exchange-residence-and-ubc-bus-exchange/) identifies a shade-tree deck over the bus exchange. [UBC Housing’s case study](https://vancouver.housing.ubc.ca/wp-content/uploads/2020/07/200616-UBC_Exchange_Sustainabiliy_CaseStudy.pdf#page=2) provides the context for the interconnected garden and transit levels.

The Exchange podium model supplies 96.841 m for paving and 97.004 m for bed soil. Two on-structure planting beds from UBCV landscape_soft 3319 and 3320 define the limits for shrubs, seed heads and sedges. The arrangement and species mix are estimates.

ExchangePodium.json records 29 tree coordinates from the original terrain-based Phase1 placement in SEC_006_013. Each entry is keyed by campus tree OBJECTID. Values are XYZ in metres relative to the project's UTM origin, with absolute elevations. The original survey XY is preserved. Twenty dogwood, maple and apple points at the western and southern bed edges rise to the modelled soil level. Nine further points in hardscape 849 rise to the podium paving level. Tree labels 8224–8243 are distinct from the numeric OBJECTIDs. The Blender helper copies the linked collection memberships and only the affected objects. Geometry and materials remain shared. The same coordinates are provided for Godot.
