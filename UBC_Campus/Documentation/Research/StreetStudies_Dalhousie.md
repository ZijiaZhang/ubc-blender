# Dalhousie Road and Allison Road

[DalhousieWalk](../../Scripts/StreetStudies_Dalhousie.py) adds an asphalt section and pedestrian surfaces through the southwest end of the University Endowment Lands from Garden x 582.62 to 720.27 near y −534. This lies inside SEC_008_012. The [UBC survey](https://github.com/UBCGeodata/ubc-geospatial-opendata/tree/885732d332a20a59143f655c83fb15e1367ebe4d/ubcv) hardscape layer has **no road polygon here**. The geometry is inferred from [centre lines and sidewalk routes](../../References/GIS/ubcv_routes.geojson) 4637, 5000, 4586, 1370, 2069, 3722 and 3466. The existing terrain determines vertical position. The verges remain open. Vehicle lanes on Allison continue only a short way beyond the junction in this pass.

The approximately 10.5 m midblock width accommodates parking on both sides. I fitted it to about 7.1 m at the Allison curb extensions. Routes 1213, 1241, 1444, 1446–48, 1728 and 3780 set the crossing positions. These are file indices starting at zero. Each set of zebra bars faces along the roadway it crosses. Stop plates, white meter stalks and dark lanterns are visual estimates. Parked vehicles, frontage lots and unrelated construction are outside this study.

| Google Maps imagery | Returned Garden metres | Evidence |
|---|---|---|
| [September 2018 facing east](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26561552%2C-123.24306553&heading=65&pitch=-6&fov=92) | 584.622, −532.130 | Unmarked pavement, parking meter, curb return, opposite row of trees |
| [September 2018 west leg of Allison](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26599788%2C-123.24197513&heading=69&pitch=-9&fov=95) | 673.672, −533.117 | Corner extensions, broad white bars, stop at the right, black lantern and dark meter head |
| [November 2022 north leg](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.26622132%2C-123.24186179&heading=155&pitch=-8&fov=92) | 689.707, −515.159 | Four-way stop with light supplementary plate, square seam network and pair of corner lamps |

Returned points differ by approximately 3.9, 4.4 and 7.3 m respectively, including nearest-panorama selection. Exact bump-out dimensions and curb profiles remain uncertain. DalhousieRoad looks east along the shop side and DalhousieCrossing faces the four-way stop from the south pavement. Testing and render review are pending.
