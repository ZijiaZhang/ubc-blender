# Coast apartments

**v044 production · pending user testing**

The [CoastApartments module](../../Scripts/NorthArts_Coast.py) replaces COSE VBL10300 and COSW VBL10297. The two blocks use separate [UBC survey footprints](../../References/Buildings/ubcv_buildings.geojson) and [entrance points](../../References/Buildings/ubcv_building_entraces.geojson). Garden dimensions are in metres. The [1 m DSM](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) and [grade surface](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif) show roofs falling north in several steps.

| View | Anchor | Survey interpretation |
|---|---|---|
| CoastEast | 777 at 260.251, 301.149. Ground 82.93 | X 238.20–282.28. Central Iona rooftop reaches 101 m. East wing returns to Y 357.1 and drops to a 90 m roof. |
| CoastWest | 334 at 209.607, 301.085. Ground 82.65 | X 188.53–231.50. Taller rooftop near X 204–215. West return ends at Y 342.3 and drops to 89.6 m. |

[Bastion's Coast project](https://bastion.ca/residential-leasing/coast/) includes the [Iona elevation](https://bastion.ca/wp-content/uploads/2017/12/Coast-01-1200x750.jpg), [entrance shelter](https://bastion.ca/wp-content/uploads/2017/12/Coast-05-1200x750.jpg), [corner glazing](https://bastion.ca/wp-content/uploads/2017/12/Coast-06-1200x750.jpg), [court](https://bastion.ca/wp-content/uploads/2017/12/Coast-03-1200x750.jpg) and [roof garden perspective](https://bastion.ca/wp-content/uploads/2017/12/Coast-04-1200x750.jpg). These supply the grey stone panels, slender projecting slabs, timber soffits, tall glazed lobby bays, glass parapets and dark rails. The [shared facade helpers](../../Scripts/NorthArts_Architecture.py) publish the residential glass, collision surfaces and cameras.

The street doors land on the lower wall planes, 0.4 and 0.6 m south of the corresponding door points. The model uses measured roof steps with estimated patio depths and mullion divisions. The west inventory maximum at representative grade would reach 105.1 m. The sampled surface supports the lower 101 m central core. The landscape module owns the central courtyard, and the following edition covers the attached townhouses and separate duplexes.
