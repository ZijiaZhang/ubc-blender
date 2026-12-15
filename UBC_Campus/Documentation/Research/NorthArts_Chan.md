# Chan Centre for the Performing Arts

**Production handoff · v026 · pending user testing**

[NorthArts_Chan.py](../../Scripts/NorthArts_Chan.py) builds collection 174, ChanCentre, with two exterior cameras, ChanFront and ChanWest. It supersedes both CHAN inventory representations in the Crescent extension.

## Survey and roof levels

The [UBC building outline](../../References/Buildings/ubcv_buildings.geojson) identifies 6265 Crescent Road as CHAN, VBL10282. Its 100 distinct perimeter points enclose 3,385.46 m². The UBC height of 29.76 m spans a sloped site with lower facilities. Applying it directly above the inventory grade of 82.575 m would put the entire roof at 112.335 m. The model instead separates the roof levels according to the [one-metre surface mosaic](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif).

The roof observations use the Garden coordinate frame. The concert hall roof returns in the band 104.26–105.92 m have a median elevation near 104.78 m. Principal axes of these samples give a centre at (30.722, 282.041), semi-axes 25.555 and 17.068 m, and a major axis about 19.7° north of Garden X. The hall carries individually folded diamond panels, a light shelf and discrete brackets. The west box office uses a circular fit to the survey points, centre (−8.875, 266.253), radius 8.741 m. Its roof is near 92.2 m. The lobby, stage wing and rear theatre roofs step to approximately 88.8, 91.2 and 94.1 m.

The [current entrance file](../../References/Buildings/ubcv_building_entraces.geojson) gives three doors for main point 793 and three for 852. Other mapped access points are 82, 161, 839, 849, 850, 851 and 853. The western door bank sits on the chord inside the surveyed outer drum, under a suspended canopy. The lower lobby follows the tree side of the [level-one plan](https://chancentre.com/wp-content/uploads/2022/05/chan-centre-level-1-map.pdf). The [Chan Centre architectural description](https://chancentre.com/visionary-architecture/) supplies the 10° lobby glass inclination. The model interprets this as an inward offset at the base.

## Photographic basis and limits

The [official media kit](https://chancentre.com/media/) includes Nic Lehoux's exterior and lobby views, Don Erhardt's autumn and dusk entrance views, Martin Dee's aerial and Tim Matheson's night entrance. They informed the concert hall scales and crown, the ivy-covered drum, canopy, door bank and the two stair flights adjoining the western approach. The [UBC hardscape polygon 696](../../References/GIS/ubcv_landscape_hard.geojson) and terrain elevations guide paving placement.

The crest profile, hardware, stairs, door offsets, panel count, glass tint, ivy coverage and secondary service walls are interpretations. The representation covers exterior surfaces only. The hall, lower building and service volumes provide mesh collision. The existing terrain supports the entry apron. Alignment, player contact, performance and appearance remain pending user testing.
