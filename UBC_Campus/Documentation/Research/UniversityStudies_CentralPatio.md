# Central · east café patio

[CentralPatio](../../Scripts/UniversityStudies_CentralPatio.py) adds three
white pedestal tables, six turquoise chairs and a two-sided café board
to CNTL, VBL10356. Collection 631 has four simple box colliders, one
per furniture group and one at the board. The existing [Central
exterior](UniversityStudies_Central.md), [frontage details](UniversityStudies_CentralDetail.md),
planting and collision remain. No meshes are retired. Production is
pending testing.

## Street evidence

* [UBC Studios, June 2022](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh--MowE&heading=286.96&pitch=7&fov=84)
  establishes the double-height JJ Bean corner, blue lettering,
  slender projecting slab and pale round column. [Google, August
  2024](https://www.google.com/maps/@?api=1&map_action=pano&pano=yACRe_qr6zs0gkpwAxIIcQ&heading=337&pitch=7&fov=84)
  supports the turquoise seating on the boulevard.
* The [Visit UBC corner photograph](https://visit.ubc.ca/wp-content/uploads/2019/05/jjbean_1-1940x1216_2x.jpg)
  shows two separate lines of café furniture around the column and
  an A-frame on the southern approach. The [patio close view](https://visit.ubc.ca/wp-content/uploads/2019/05/blvdcentral_1-1940x1216_2x.jpg)
  shows bright chairs, pale square tables and the low planted edge.
  Both photo URLs date to May 2019. The capture dates are unknown.
* [RWA's café detail](https://www.rwa.ca/wp-content/uploads/2024/12/Central-copy-1-768x1085.jpg)
  supports the thin white edges and round pedestal feet. The
  [architect's east view](https://www.rwa.ca/wp-content/uploads/2025/09/UBC-Central_SJC1767i_web3k-768x960.jpg)
  places the crossing and public path beyond the corner. The
  new upper shells curve into the backrests. The original
  `Central | Cafe seating` material is shared with the four
  previously modelled south sets. The board uses new mesh type and
  a simple blue band. Photographs are reference only.

## Fit and limits

Coordinates use the existing Central frame with Garden origin
(318.050, −320.528) and x direction (0.96252935, −0.27117753).
The three new table centres are (74.613, 1.093), (74.578, 3.327)
and (74.542, 5.611). This location between the wall near x 73.74
and the eastern paving at x 75.019 leaves the outer walking strip
available. The easternmost original south table is at
(72.218, −1.209). The small board stands at (74.129, −1.332)
on that apron.

[Door 14](../../References/Buildings/ubcv_building_entraces.geojson)
at (73.686, 8.685) remains clear of the new northern chair.
[Sidewalk 618 and service route 406](../../References/GIS/ubcv_routes.geojson)
run south and east respectively. [Hard landscape 834](../../References/GIS/ubcv_landscape_hard.geojson)
marks the angled edge of the driveway. The study avoids all three.
[Planting beds 4309 and 4310](../../References/GIS/ubcv_landscape_soft.geojson)
and [tree 8371](../../References/GIS/ubcv_campus_trees.geojson)
remain outside the new furniture. No additional trees, planters,
bollards or public seating are assumed.

The number of movable chairs and tables, individual angles, pedestal
profiles and present-day deployment of the board are estimates.
`CentralPatioEast` looks along the short return and
`CentralPatioSouth` looks past the board toward the café corner.
