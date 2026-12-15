# Henry Angus · Main Mall entrances

[UniversityStudies_SauderEntry](../../Scripts/UniversityStudies_SauderEntry.py)
builds `SauderEntryDetail` in collection 623. The v070 assembler retires
the noncolliding visual `Business | Entries and Angus arcade` and keeps
its source object available to copy. The new mesh inherits the full
arcade, DLAM door geometry, paint and UV coordinates. Only canopy faces
receive different material assignments. The existing 2053 address
plate, railings, steps, doors and clipped hedges remain. The upper
wall and roof belong to the separate West study. No new DLAM labels
are substituted for the existing high sign.

## Evidence and coordinates

* [June 2022 UBC Studios](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgICOh4eBDA&heading=242&pitch=6&fov=77)
  at 49.2651724, −123.2532361 maps to (−87.458, −227.895).
  This places the southern silver doors to the left of the five-post
  canopy. The north pair is separated by the long clipped planter.
* [Closer July 2019 view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZuFRQ&heading=231&pitch=1&fov=59)
  at 49.2651118, −123.2534386 confirms the left bay's black address
  plate, dark sidelights, silver right pair, circular decals, pulls,
  stair handrails and small rectangular pier lights. The southern
  oblique and [northward canopy](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDavZuFRQ&heading=303&pitch=5&fov=81)
  provide supporting evidence. Both Google viewpoints show green.
* [July 2019 northern view](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3b20fQ&heading=226.66&pitch=14&fov=76)
  at 49.265554, −123.2535885 maps to (−90.013, −178.393). The
  low white Sauder and Robert H. Lee monument occupies the hedge
  beyond the stair seats. It is separate from the high white
  lettering at the curved junction with David Lam.
* UBC Planning's [Henry Angus sidewalk gallery](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/henry-angus-building-sidewalk)
  gives the address and plaza context. Its [northeast image](https://planning.ubc.ca/sites/default/files/2024-06/SAUD01_0.jpg)
  shows a divided white face, green emblem, two unequal lettering
  groups, grey backing and a pair of stepped seat bands. The
  [southeast image](https://planning.ubc.ca/sites/default/files/2024-06/SAUD02.jpg)
  clearly shows white posts, closely spaced pale supports and
  translucent panels. The [wide view](https://planning.ubc.ca/sites/default/files/2024-06/SAUD04.jpg)
  resolves the blue Henry Angus blade, a row of cycle racks,
  a high black plaque and grey pier sconces. The paths indicate
  publication in June 2024. Capture dates are unknown. White is
  the selected finish, with the older green appearance retained
  in the archived original.
* [UBC Properties Trust](https://ubcproperties.com/project/henry-angus-building/)
  lists Acton Ostry Architects and completion in phases in 2010 and
  2011. [Canadian Architect](https://canadianarchitect.com/acton-ostry-architects-inc-complete-first-phase-of-sauder-school-of-business-renewal-and-expansion-a/)
  discusses the outdoor seating, glazed elevations and café canopy
  created in the renewal.

## Model constraints

The [UBC entrance inventory](../../References/Buildings/ubcv_building_entraces.geojson)
puts 611 at (−112.231, −227.792) and 205 at (−113.204, −194.409).
The older [BusinessMall](../../Scripts/Mall_Business.py) places both
pairs at x −108.735. The model therefore compresses their recesses
by 3.496 and 4.469 m. The new fittings use those existing door planes
and ground levels. The added southern right leaf shares the existing
bay at y −223.904, offset from single-leaf point 845 (−115.557,
−222.350). That correspondence and the raised right sill are uncertain.
This pass leaves the existing left stair interpretation and collisions
intact. It adds a right landing, without changing grade or claiming a
continuous accessible route.

The new monument at (−106.693, −176.640) uses the central axis of
the existing northern bed. The timber-clad tiers fill the interval
−191.727 to −180.936 alongside the north landing. The smaller blue
marker stands north of planting bed 2445. Sign widths, lettering,
typefaces, seat brackets, gaskets, omitted bicycle occupancy and
the ten-hoop spacing are visual interpretations. `SauderThreshold`
and `SauderLettering` approach the two sign groups on foot. Testing
and render review remain pending.
