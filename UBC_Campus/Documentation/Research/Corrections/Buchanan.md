# Buchanan A–E · VBL10323

The correction in [Buchanan.py](../../../Scripts/Corrections/Buchanan.py) works on the assembled v071 scene. It uses Garden XY and geodetic elevations in metres. It does not change the regional terrain, the court pool, the neighbouring tower or the approach landscaping.

## Evidence and levels

The [UBC subbuilding outlines](../../../References/Buildings/ubcv_subbuildings.geojson) identify five wings under a single inventory record. The 1 m NRCan surface mosaic in `References/Terrain/2_3-mosaic-1m-dsm-crop.tif` gives different field heights inside those outlines. Samples in the principal roof fields, set in from edges to reduce mixed pixels, guided the following model levels. Decimal places record the model settings. The underlying raster does not establish centimetre accuracy.

| Wing | UBC outline | Main roof | Visible differences |
| --- | --- | ---: | --- |
| A | VSBL10027 | 94.33 | Lower A/B foyer at 92.78, raised central rooflight |
| B | VSBL10026 | 96.29 | East headhouse at 99.46, short return at 100.08 |
| C | VSBL10030 | 96.37 | South headhouse at 99.51, existing glazed link to D at 92.13 |
| D | VSBL10028 | 95.64 | Retains v067 roof level, metal edge and principal side elevations |
| E | VSBL10029 | 95.90 | Short connecting bay to D on survey outline |

The original v071 `BUCHD | Masonry` had A, B, C and E all at the inventory cap of 100.807 m. Block D had already been lowered by [NorthArts_BuchananRoof](../../../Scripts/NorthArts_BuchananRoof.py). Lowering all five wings together would have removed the smaller stair and plant volumes and put D below its observed roof. The [UBC roof overview, page 3](https://planning.ubc.ca/sites/default/files/2021-03/210322_BelkinDigitalScreen_DP21007_.pdf#page=3) and [overhead campus base plan](https://blogs.ubc.ca/des430x2022w1/files/2022/10/A4_Base-Plan-01-1-1024x663.png) informed the high returns and division of A's raised light. A's broad upper wall and low glazed approach also appear in the [UBC heritage photographs](https://planning.ubc.ca/sites/default/files/2019-12/HERITAGE_UBC_BuchananSOS.pdf#page=5) and [campus facilities view](https://vpfo-facilities.sites.olt.ubc.ca/files/2023/11/buchanan-block-a-3.jpg). The historical views inform the form of the structure. They do not date today's door hardware.

## Circulation and façade changes

The [UBC site photographs](https://planning.ubc.ca/sites/default/files/2024-08/File_SitePictures_BUCH.pdf#page=6) and [Block B southern entrance](https://storage.googleapis.com/ubyssey/media/renditions/20220210_c_sharatkumar_buchanan_b-.2e16d0ba.fill-800x600.jpg) distinguish the through-passage from the bank of four doors. The previous [approach study](../../../Scripts/Walk_Buchanan.py) ended both walks at a sealed building face. On route 1088 at x 10.43 the model contained a dark panel near y 100.65, its independent box collider and a continuous ground floor from about y 100.92 to 121.75. The replacement leaves a 5.66 m structural gap at x 7.90–13.56 through B below the 88.54 soffit. It keeps the original portal pillars and removes the backing and three thin bars. The separate eastern door set moves back 1.68 m. The leaves and pulls keep their widths, the sidelights narrow and the open east return stays clear of the replacement recessed door collider. The four doors are still exterior doors with a closed interior behind them.

The Centre for Accessibility [main entry](https://blogs.ubc.ca/access/files/2026/05/Picture-7.jpg) and [secondary entrance](https://blogs.ubc.ca/access/files/2026/05/Picture-8.jpg) show pale piers below the upper floors, the raised glazed link, the dark entrance and the two upper rows of blue-grey window bays. The [court view from UBC Graduate Studies](https://www.grad.ubc.ca/sites/default/files/image/pane/19468894193_53de0702c1_k.jpg) shows the blind brick end above the colonnade. The assembled scene previously closed the entire western face of D at x 18.27 and put upper windows across it. The replacement recesses the entrance and lower wall by 7.70 m to x 25.97 at y 209.33, preserves the original entrance parts and moves their small hood with them. The existing threshold at the outer line remains a paving stone. A new step sits at the relocated doors. The overhang now rests on two rows of piers, with a clear longitudinal walk below it. The C–D bridge, original north and east flights, and secondary D entrance are retained.

The main B and D openings and different roof fields have strong support. The precise west pier spacing and recess depth, eastern bypass width, window subdivisions and tint, individual louvres, masonry courses, paving slope and light fittings are fitted interpretations. The narrow raised volumes have greater positional uncertainty than the broad roofs because of 1 m sampling. The model does not claim safe headroom or measured accessible grades.

## Replacement scope

The old mesh collider `BUCHD | Masonry` and two box colliders `BuchWalk | Passage backstop` and `BuchWalk | Closed door line` retire. `BUCH | Stepped wings and pilotis` carries the replacement collision faces, including the pitched passage surfaces. `BUCHD | Other wings` retires visually. The v067 court meshes keep their portal components and bridge while the former four-storey ribbons give way to three levels. `BUCH | Court masonry and leadwork` contains non-colliding trim. The original scene has not been saved by this module. Walking and visual review await the combined build.
