# Science and research exteriors · remaining work through v067

The biggest uncertainties are the **Macdonald south ramp**, **Woodward and IRC split entrances**, **Biology courtyard link** and **Chemistry west return**. The first two combine centimetre-scale thresholds with terrain interpolated across much larger changes of level. The other two join new stepped shells to earlier detailed façades.

These are modelling limits and source gaps. User testing is pending. The early results in the [Ladha](ScienceStudies_Ladha.md), [Earth and Ocean Sciences](ScienceStudies_Ocean.md) and [Michael Smith](ScienceStudies_Smith.md) notes apply only to the routes and editions described there. They do not establish the condition of the assembled campus.

## Ground and entrance levels

The UBC building polygons, route lines and entrances supply plan controls. The inherited triangulated terrain generally supports pedestrians below thin paving. Some raised landings and ramps use separate solid surfaces. A registered doorway can sit inside the roof line, behind a group of columns or above a slope. The model keeps most exterior doors closed. Height values below are metres above the project datum.

| Location and view | Remaining issue |
|---|---|
| [Macdonald](ScienceStudies_MacDonald.md) · DentistryLane | Route 3834 wraps around bed 2458. The source terrain interpolates across as much as 2.28 m of relief on the short western leg. A raised ramp bridges the depression. The lower return, guard ends and transition into route 3835 near door 628 are estimates. The covered walk on 1545 and 3511 remains open. |
| [Woodward](ScienceStudies_Library.md) and [IRC](ScienceStudies_Instruction.md) · LibraryCourt and InstructionNorth | The lower WLIB 933 entrance and the raised IRC 718 entrance share the north approach. Their centres shift about 0.63 m and 0.49 m west respectively to fit the walls. The ten treads and upper landing at 91.387 m are interpreted from photographs. The [MEDC approach](ScienceStudies_MedicalCourt.md) meets these surfaces via routes 645 and 3836. |
| [IRC south](ScienceStudies_LibraryCourt.md) · WoodwardCourt | The May 2023 image shows a red raised door and a separate low door. The later stair assembly uses the axis of 191 for the visible upper closure. The original low doorway survives behind it. Exact setback, the break between flights and the relationship to the adjoining WLIB entrance are uncertain. |
| [Food, Nutrition and Health](ScienceStudies_Food.md) · [SmithTrees](ScienceStudies_SmithWalk.md) | North door 193 is recessed at 88.876 m. Terrain falls about a metre from the sidewalk before rising again toward the porch. The new lower rails and walk meet the earlier sloping deck there. On the east side route 6881 continues past four estimated treads. |
| [SPPH](ScienceStudies_Health.md) and [BRC](ScienceStudies_Biomedical.md) · PublicHealth and BiomedicalFront | SPPH has an estimated 93.041 m landing with three steps plus return ramp 2346. BRC uses eight treads over an incline to 95.221 m above a much lower service court. The depth and slope of the entrances and the side edges are inferred. |
| [Friedman](ScienceStudies_Friedman.md) and [Macdonald garden](ScienceStudies_DentalWalk.md) · DentalLink | The southern diagonal uses the slope of route 3859 with paired handrails. A 2019 image shows an adjacent short flight of steps. Its precise footprint is unclear, so it has not been added across the sloping walk. The positions of the seat and boulders are estimates. |
| [Life Sciences](ScienceStudies_Life.md) · [LifeSteps](ScienceStudies_LifeGarden.md) | The ramp around bed 2085 uses the horizontal path of 5363 and sampled ground. Its actual construction grades and landing elevations remain unknown. The low north stairs and ramp 1435 are separate from that garden. |
| [Koerner Pavilion](ScienceStudies_Pavilion.md) · [PavilionWay](ScienceStudies_PavilionWay.md) and PavilionGate | The canopy heights come from broad surface returns. The widened end, three curved panels, supports, south connection at 1626 and edge of the eastern drive are estimates. Heights under the raised wing and the transition to the Biomedical Research Centre link need better dimensional evidence. |

### Ground evidence at Macdonald and Woodward

The [UBC route lines](../../References/GIS/ubcv_routes.geojson) give no endpoint elevations or slope for records 3834, 3835, 6785, 1054 or 6796. The following figures use their plan positions and the [UBC entrance points](../../References/Buildings/ubcv_building_entraces.geojson). Columns show bilinear samples of the [NRCan 1 m mosaic in EPSG 3979](../../References/Terrain/2_3-mosaic-1m.json) and the [project's 2 m resampling in EPSG 32610](../../References/Terrain/terrain_info.json). Both derive from the same source. Values are in metres relative to CGVD2013. Two decimals show interpolation differences. The physical thresholds have much greater uncertainty.

| Location in route order | 1 m bare earth | 2 m bare earth | 1 m surface |
|---|---:|---:|---:|
| 3834 south roadside tip | 93.48 | 93.44 | 95.94 |
| Southwest bend | 93.89 | 93.81 | 96.69 |
| Northwest bend | 91.22 | 91.54 | 97.58 |
| 3834 north tip at 3835 | 93.05 | 92.96 | 97.13 |
| 3835 to Macdonald door 628 | 92.88 | 92.82 | 97.41 |
| Woodward and IRC north approach junction | 90.12 | 90.09 | 91.78 |
| 1054 to WLIB 933 | 89.35 | 89.35 | 95.05 |
| 6796 to IRC 718 | 89.37 | 89.37 | 95.08 |
| Indoor connection 4361 at WLIB 357 | 88.45 | 88.45 | 96.61 |

**Macdonald.** The roadside ground is about 0.43–0.48 m above the door-side ground across the two tips. The larger 2.28 m change in the project terrain lies between the western bends, 5.78 m apart in plan. The native grid gives 2.67 m there. Route 6785 marks stairs between the same ends. Confidence is moderate in the local ground trend and low in either finished ramp height. The surface model is several metres above ground in places and cannot isolate the deck.

**Woodward and IRC.** The [UBC entrance photograph](https://woodward-branch-050713.sites.olt.ubc.ca/files/2016/12/wd_ne_entrance.jpg), [Learning Spaces photographs](https://learningspaces.ubc.ca/buildings/p-a-woodward-instructional-resources-centre-irc/) and the stair flag on 6796 support a split approach with high confidence. The bare-earth grid differs by just 0.02 m across the two door points and cannot resolve the stair. The [library access guide](https://woodward.library.ubc.ca/spaces/access-guide/) places the library entrance inside IRC and describes a split foyer with a lift and a separate ramp. This supports treating 357 as an interior connection. Confidence is low in the absolute elevations of both landings and the indoor floor. In particular, 88.45 m represents interpolated ground beneath the building.

## Façades and source coverage

| Area | Interpretation retained in the model |
|---|---|
| [Biology and AERL](ScienceStudies_BiologyCourt.md) · BiologyCourt | The earlier BiologyMall northern and western finishes remain on three replacement shells. The south wing and pink workshop step to 105.864 and 97.117 m. The short glazed link near the southeast courtyard opening, lower steel stairs and sheltered glazing rely on partially obscured pictures. Clearance under the link and its exact alignment with the south block are uncertain. |
| [Chemistry](ScienceStudies_ChemistryLane.md) · ChemistryLane, ChemistrySouth and HenningsLane | The original ChemMall stone front stays on wing D. Roof shoulders, stone arch positions and the joints between B, C, D and E are interpreted. The B south canopy and staggered screen follow a 2019 panorama. The active mapped entrances 298 and 299 sit on the north face. The nearby [Volkoff lane](ScienceStudies_Volkoff.md) retains the Hennings mesh guards, bridge and north entrance. |
| [Earth Sciences](ScienceStudies_EarthLane.md) · EarthWest | The numbered sequence of 21 outdoor specimens follows the Pacific Museum of Earth guide. The colours and mineral structure are original approximations. The north pieces share bays with the previous glulam posts. Exact stone thicknesses, base heights and shade geometry are uncertain. |
| [Michael Smith](ScienceStudies_SmithWalk.md) and [FBIC](ScienceStudies_Health.md) · SmithWalk and FoodInnovation | The west service panel appears dark green. A close view does not resolve glass versus louvres. FBIC's recent construction postdates parts of the terrain dataset, so the roof crossfall relies on elevations and the building height field. |
| [Friedman](ScienceStudies_Friedman.md), [Life Sciences](ScienceStudies_Life.md) and [Dentistry](ScienceStudies_MacDonald.md) | The Friedman hall exits 817–820, LSC service recess 1005 and paired 1006/1007 vestibule have limited rear photographs. Macdonald points 110, 821 and 822 lie inside the throughway or behind the exterior line and remain unresolved. |
| [Bioenergy facility](ScienceStudies_Bioenergy.md), [FPInnovations](ScienceStudies_Innovations.md) and [Lower Mall](ScienceStudies_LowerResearch.md) | The BRDF height grid predates the most recent extension. FPIN's western apron and northern depressed edge, raised entrance at 477 and the Lower Mall station's short stair and side ramp lack full dimensional coverage. |
| [Research outbuildings](ScienceStudies_Outbuildings.md) · ResearchShed and LowerAnnex | UBC Timeslider 721 and 718 have nominal 3 m heights. Their current visual shells use separate NRCan roof profiles, including an offset ridge at FPIN. Doors, wall finishes and the lean-to remain uncertain. The orange storage row is movable. The farm candidate is the existing rounded greenhouse in LandscapeStudies_Farm. |
| [South campus research blocks](ScienceStudies_CampusStores.md) | The minor buildings of the public TRIUMF exterior studies have stronger plan evidence than façade evidence. Roof lines, broad cladding and colour are represented. Exact bay divisions and small return elevations remain approximate. |

The individual research notes link to the public photographs and plans that informed each decision. Newer photographs can resolve the disputed details. Seasonal plant forms, sign lettering and small street-furniture offsets are illustrative throughout.

## Small structures after v066

The [UBC Timeslider footprints for 742, 748 and 722](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0/query?objectIds=742%2C748%2C722&outSR=32610&outFields=%2A&f=json) identify three smaller structures. Coordinates below use the local Garden frame. Their nominal 3 m height fields do not establish eave or ridge heights. Imagery dates are uncertain.

- [HarvestMall](ScienceStudies_Harvest.md) adds FRM2 742 at (148.94, −2171.31) and 748 at (74.09, −2141.66) in v067. The 742 gable appears in aerial views, but the surface grid resolves only the lower adjoining roof. The open sides and ridge height are estimates. Trees hide the back of 748.
- [FPIN 722](https://www.google.com/maps/@49.2567653,-123.2455511,99a,35y,332h/data=!3m1!1e3) lies north of the long shed represented in v066. The pale roof appears smaller than the historical L-shaped plan. The nearby [OSM outline](https://www.openstreetmap.org/way/98969450) also differs. Confidence in the current outline is low.
