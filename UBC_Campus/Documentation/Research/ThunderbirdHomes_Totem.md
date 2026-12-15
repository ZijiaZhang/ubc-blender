# Totem Park from the Commonsblock to West Mall

Production source for v024, pending testing. All dimensions are metres in the
projected EPSG 32610 Garden frame. The building loops come from the cleaned
UBC GeoJSON footprints in Build/Phase1/buildings.json. Angled edges and the
small offsets of the projected window bays are retained. The roof levels were
estimated separately from the local 2 m HRDEM surface. Four envelopes in
SEC_005_009 are intended to supersede the respective mass and skin pairs.

| Building | UBC ID | Entrance x, y | Modelled roof plate elevations |
| --- | --- | --- | --- |
| TPR1 Commonsblock | VBL10231 | −440.921, −955.318 | 89.97, central lift to 92.43 |
| TPR3 Kwakiutl / Shuswap | VBL10127 | −323.866, −834.185 | 100.97 and 101.25, link at 90.18 |
| TPR4 q̓ələχən House | VBL10016 | −284.829, −889.635 | 103.49, 100.70 and 90.43 |
| TPR5 həm̓ləsəm̓ House | VBL10128 | −285.974, −907.779 | 102.60, 100.35 and 90.32 |

## Sources and interpretation

- The [UBC Housing gallery](https://vancouver.housing.ubc.ca/residence/totem-park/) supplies three views.
  The [entrance](https://vancouver.housing.ubc.ca/wp-content/uploads/2026/10/Totem_Entrance_20260911-1-768x512.webp)
  shows a glazed canopy, diagonally braced white members on concrete feet, narrow
  stone beds, two tapered planters and a pale lintel with raised lettering.
  The [side approach](https://vancouver.housing.ubc.ca/wp-content/uploads/2026/10/Totem_DiningEtranceOutside_20260911-768x512.webp)
  identifies the dining entrance on the left. The
  [West Mall corner](https://vancouver.housing.ubc.ca/wp-content/uploads/2026/10/Totem_BuildingWide_20260911-1-768x512.webp)
  informs the glazed return, pale brick piers, grey spandrels, thin projecting
  fins, globe lamps and planted low boundary wall. No reference image was applied
  to the mesh.
- [UBC's 2011 expansion description](https://sustain.ubc.ca/news/totem-park-residence-expansion-sets-new-standards-sustainability)
  supports seven exposed levels in the tall parts of TPR4 and TPR5. UBC GIS lists
  eight maximum floors. The model has six levels over the lower bars and a
  two-level projecting link. The eastern corner treatment of TPR4 is inferred
  from the related pair. [UBC Housing](https://vancouver.housing.ubc.ca/about/about-student-housing/indigeneity/indigenous-names-at-totem-park/)
  supplies name context.
- [Planning DP15032 existing photographs](https://planning.ubc.ca/sites/default/files/2019-12/DP15032%20Existing%20Photos.pdf)
  identify rear and covered network views and the earlier residence type.
  The [Commonsblock expansion submission](https://planning.ubc.ca/sites/default/files/2020-02/Final%20AUDP%20Submission%20-%20Nov%206%2C%202014.pdf#page=12)
  contextualizes the public dining addition. Project observations
  [W20, August 2024](https://www.google.com/maps/@?api=1&map_action=pano&pano=EocGpP_jgaLzjVpOaqh9IQ&heading=259.57&pitch=11.75&fov=84)
  and [W21, July 2022](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICu9t2sEg&heading=340.37&pitch=21.95&fov=84)
  also record the corner palette and the covered approach. Their descriptions
  in Campus_Observations.csv were used without recalibrating the panoramas.

## Survey controls and limits

The entrance layer places the Commonsblock south door about 0.33 m behind the
wall and the secondary door at (−442.592, −913.759), about 2.48 m inside the north
wall. The two West Mall door offsets are about 2.58 and 2.92 m. At TPR3 the
entrance survey point is on the wall. The recess there is an estimated 0.78 m.
The GIS routes to the two West Mall houses meet at (−285.00, −899.27).
The Commonsblock approach reaches (−442.11, −970.53) and the covered TPR3
approach reaches (−318.38, −839.81). The narrow paving strips follow the
existing terrain and preserve these axes. Surrounding plaza work on hardscape
446 and 472 is independent of this building module.

The paired TPR3 connector reads near 90 m at x −351 and −309, y −827 to −828.
The main bars are around 101 m, lower than the single 105.66 m maximum in the
original envelope. Rises to the stair enclosures, roof transitions, planting,
light positions, exact bay spacing and the number of visible TPR3 storeys
remain estimates. Trees, shadows and the 2 m cell spacing limit the elevation
interpretation. Rear service doors, secondary colours and the full covered walk
network still need closer street references. No measured panorama residual is
available. Building source work only, no interior modelling or verification.
