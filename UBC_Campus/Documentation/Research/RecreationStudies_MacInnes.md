# MacInnes Field and University Boulevard Lot · ULOT · VBL10355

[FieldMall](../../Scripts/RecreationStudies_MacInnes.py) replaces a solid above-ground car park proxy with MacInnes Field, field lighting, netting, gates, a sheltered east walk, seating, a drain and the exterior access heads. The 6131 University Boulevard lot remains underground. Only `BLD_ULOT_UniversityBoulevardLot_Blockout` needs retirement. The envelope inventory already classifies ULOT separately as parking.

## Why the old mass must be retired

The [UBC naming submission](https://bog3.sites.olt.ubc.ca/files/2019/09/6_2019.09_Naming-of-Campus-Facilities.pdf) identifies University Boulevard Lot as the underground facility beneath MacInnes Field. [DP17025](https://planning.ubc.ca/macinnes-field-parkade) describes a single underground level. The current UBC building record supplies its height of 3.83731 m and a footprint of about 5,620 m². Extruding this height above ground produced a top elevation of 91.3853 m. The resulting wall obstructed even the approach to the aquatic centre.

The calibration pass found [UBC's 2021 building layer](https://services2.arcgis.com/NlsizNmbMFiinWw4/ArcGIS/rest/services/Timeslider_UBC_Buildings_WFL1/FeatureServer/0), object 440, structure VBST10439, with base 83.8700 m. Adding its height gives 87.7073 m at the deck, 3.6780 m below that proxy top. The current terrain varies near both field edges. Retain its existing walkable surface. Omit the proxy from the Blender view, Godot objects and collisions. The inventory entry still identifies the underlying parking use.

## Above-ground evidence

- [UBC landscape plans](https://planning.ubc.ca/sites/default/files/2019-12/Landscape%20-%20Field.pdf) show the west cutback, and [GBL architectural sheets](https://planning.ubc.ca/sites/default/files/2019-12/Architectural%20-%20Field.pdf) A-5.05, A-6.01 to A-6.04 and A-7.01 inform the roof brackets, fence, exterior ramp walls and entrance heads.
- The UBC landscape_soft feature 3656 gives 4,831.58 m² of field in the local projection. The rounded six-point Garden perimeter gives 4,831.56 m². This excludes surrounding paving included in the wider proposal. The turf surface is sampled on the terrain and offset about 29 mm for display. UBC routes 7631, 7672 and 7673 pass along or through the east arcade.
- [UBC Campus Planning location photographs](https://planning.ubc.ca/about-us/film-outdoor-events-outdoor-signage/location-library/macinnes-field) MFLD01 to MFLD03 show light marker dots and mostly uninterrupted green playing space. The booking graphic divides the field into three areas. No permanent soccer stripes or booking outlines are assumed.
- [Google Maps oblique](https://www.google.com/maps/@49.2654904,-123.249262,159a,35y,39.47t/data=!3m1!1e3) shows the segmented shelter and northern gate. [UBC Studios’ July 2020 panorama](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDqjfek1gE&heading=84.17&pitch=15.57&fov=84) informs the steel bars, screen and drain. The viewing direction may be offset. The UBC coordinates remain primary.

The panel locations represent the bronze mountings for [Brent Sparrow's installation](https://planning.ubc.ca/macinnes-field-and-public-realm-upgrades). Their carved motifs are omitted. Screen spacing, the six light heads and their heights, the extent of western netting, paving seams, the estimate of 26 shelter bays, gate widths and ramp mouth details remain approximate. The southwest descent terminates at an exterior shutter. No underground geometry is included. User review is pending.
