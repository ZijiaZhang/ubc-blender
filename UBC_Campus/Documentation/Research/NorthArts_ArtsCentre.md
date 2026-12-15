# Arts Student Centre on East Mall

**Production handoff · v028 · pending user testing**

[NorthArts_ArtsCentre.py](../../Scripts/NorthArts_ArtsCentre.py) supersedes the ARTC blockout and campus envelope in CrescentTerrain. Blender collection 194 contains the module ArtsCentre and camera ArtsCentreFront.

The [UBC survey](../../References/Buildings/ubcv_buildings.geojson) identifies VBL10426 at 1860 East Mall. The 72 survey vertices define a circular outline centred on Garden (140.7392, 169.3838), enclosing 344.76 m². [Entrance 699](../../References/Buildings/ubcv_building_entraces.geojson) is near (130.6383, 166.5817) on the southwest quadrant. This entrance locates the door set on the outer curve. [Pedestrian polygon 697](../../References/GIS/ubcv_landscape_hard.geojson) supplies the service walk and outer apron. The local terrain raster predates the completed building.

## Design sources

- [UBC development permit amendment DP19030-1](https://planning.ubc.ca/sites/default/files/2020-06/200603_amendplans_DP19030-1.pdf#page=7) gives the ground-floor recesses, upper floor layout and central monitor. [West elevation A201](https://planning.ubc.ca/sites/default/files/2020-06/200603_amendplans_DP19030-1.pdf#page=11) sets level 1 at 83.60 m, level 2 at 87.30 m and level 3 at 91 m. The horizontal facade breaks start at 86.45 and 90.20 m. The roof is 94.50 m, the parapet 95.20 m and the monitor datum 96.70 m with a top return just under 97 m.
- [UBC Properties Trust](https://ubcproperties.com/project/arts-student-centre-at-brock-commons/) and its [south terrace photograph](https://ubcproperties.com/wp-content/uploads/2023/08/LeckieStudio_UBCArts-_0884-1024x674.jpg) informed the recessed balcony, wood lining, metal rail caps and staggered narrow windows. The [Faculty of Arts](https://www.arts.ubc.ca/news/arts-student-centre-now-an-award-winning-building/) documents the completed centre.
- [September 2026 UBC Studios street reference](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIABIhBE8HNZZqUUNxp2KLb8KP5N&heading=287&pitch=10&fov=84) supports the dark angled fins, highlights and black supports. [Aerial roof view](https://www.google.com/maps/@49.268565,-123.2530513,97a,35y,39.47t/data=!3m1!1e3) shows the central raised monitor and low rectangular rooflights.

The model uses the dimensioned permit levels with a ground-following door threshold. It approximates the louvre positions, window spacing, column count, terrace extent, glazed guard, metal finish and roof equipment. The exterior has mesh collision on the recessed room volumes and separate post collision. Contact, clearances and appearance remain pending user testing.
