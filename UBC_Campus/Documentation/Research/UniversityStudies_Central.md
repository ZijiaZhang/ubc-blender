# Central · 6015 University Boulevard

**Production stage, pending testing.** CNTL / VBL10356 in SEC_006_012.
[CentralBlvd](../../Scripts/UniversityStudies_Central.py) uses the
[Boulevard facade components](../../Scripts/UniversityStudies_Focal.py)
and provides `CentralPlaza`, `CentralBoulevard` and `CentralLane`.
The driver retires the original blockout and campus envelope only.

## Footprint and architecture

The [campus polygon](../../References/Buildings/ubcv_buildings.geojson)
has 19 corners covering 1,531.29 m². The building axis follows the
74.981 m University Boulevard edge. Its origin is Garden
(318.050, −320.528), unit vector (0.962529, −0.271178), relative to
the 28° Garden basis at CLCK in project EPSG 32610. The main entry
corresponds to [door row 13](../../References/Buildings/ubcv_building_entraces.geojson)
at local (54.069, 1.763). The remaining 15 points define secondary
and tenant entrances. Several north and east doors are set back or
offset relative to the overall polygon. Those reveals are inferred.

The [historical VBST10440](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0)
has an 88.40 m base and 21.51 m height. The old boundary differs from
the campus outline edited in April 2026. The newer outline guides
plan features, while the older 109.91 m top guides the mechanical
screen. The eave at 108.921 m, upper floor spacing of 3.079 m and
plant room dimensions are estimates. The local surface model contains
large height changes within the building, making it unsuitable for
reconstructing a finished roof. The [architect](https://www.rwa.ca/portfolio_page/central-at-ubc/)
and [UBC Properties Trust](https://ubcproperties.com/project/central/)
describe six storeys above grade and the 2017 completion. The campus
inventory counts seven levels including basement.

Sama Jim Canzian's [west view](https://www.rwa.ca/wp-content/uploads/2025/09/UBC-Central_SJC1739i_web3k-copy-768x1084.jpg)
shows paired columns, a double-height cafe and a projecting upper
balcony below a deep roof. The [east view](https://www.rwa.ca/wp-content/uploads/2025/09/UBC-Central_SJC1767i_web3k-768x960.jpg)
shows a tall vertical screen, coffee sign and ice cream shop return.
The [aerial photograph](https://www.rwa.ca/wp-content/uploads/2025/09/UBC-CentralSJC_air_0330_web3k-copy2-768x960.jpg)
resolves nine four-storey bays and three shorter bays flanking the
recessed residential entrance, with two mechanical areas behind.
[Wesbrook Properties](https://www.wesbrookproperties.com/wp-content/uploads/2017/11/central-hero-1.jpg)
shows the glazed stair wall and north side. Diagonals visible behind
the stair curtain are suggested in the facade only.

## Shopfronts and public path

The [June 2022 east panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh--MowE&heading=286.96&pitch=7)
shows a blue JJ Bean sign and tall glazing. The [western view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4_O_gE&heading=61.92&pitch=10)
shows the larger top balcony. The [August 2024 view](https://www.google.com/maps/@?api=1&map_action=pano&pano=yACRe_qr6zs0gkpwAxIIcQ&heading=337&pitch=7)
supports blue cafe chairs, visible also in the [architect's detail](https://www.rwa.ca/wp-content/uploads/2024/12/Central-copy-1-768x1085.jpg).
The [roof oblique](https://www.google.com/maps/@49.2654313,-123.2472147,111a,35y,39.47t/data=!3m1!1e3)
and [retail locations](https://www.google.com/maps/@49.2658723,-123.2476724,53a,35y,39.51t/data=!3m1!1e3)
guided the remaining tenant labels. West-side service and tenant
details have changed since the [2015 design](https://planning.ubc.ca/central-university-boulevard-site-b).
[DP14027-19](https://planning.ubc.ca/CentralAmenityRoom)
describes a proposed conversion. No unconfirmed patio construction
has been assumed there. Tenant lettering, transoms, stair door recesses,
bench and bicycle stand positions remain approximate. No reference
image is included as a texture.
