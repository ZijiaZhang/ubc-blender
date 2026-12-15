# St Mark’s College and the Chancellor Boulevard duplexes

**v039 production · pending user testing**

[SaintMarks](../../Scripts/NorthArts_Marks.py) uses the two STMK VBL10118 polygons and four STMD VBL10279 polygons. [Building inventory geometry](../../References/Buildings/ubcv_buildings.geojson) and [entrance points](../../References/Buildings/ubcv_building_entraces.geojson) are transformed into the established Garden frame. Heights come from the [1 m DSM](../../References/Terrain/2_3-mosaic-1m-dsm-crop.tif) with ground anchors from the [DTM](../../References/Terrain/2_3-mosaic-1m-dtm-crop.tif). Coordinates are in metres.

| Control | Position | Architectural interpretation |
|---|---|---|
| STMK 203 | 544.156, 299.224 at 84.80 | Southern opening beneath a lower wing, recessed side glazing and central raised transverse roof |
| STMK 536 | 558.097, 349.209 at 81.65 | Entrance in a diagonal, two-storey college wall. North and south facades have separate directions from the survey edges. |
| STMD 802 | 594.372, 382.637 at 80.48 | End return on easternmost duplex. The remaining entrances follow the individual house frontages and have no matching survey point. |

The [UBC Archives building record](https://archives.library.ubc.ca/explore-ubc-archives-online/campus-history/campus-buildings/st-markcollege/) describes the exposed frame, glass, cedar and masonry base. [UBC Facilities](https://facilities.ubc.ca/resources/st-marks-college-chapel/) identifies the chapel at 5935 Iona. The [college campus cover photograph](https://ca.linkedin.com/school/corpus-christi-college-and-st-mark-s-college/) shows the Micallef library curtain wall, dark round posts, narrow openings, glazed raised roof and white vertical piers under a curved cap. The library tower is absent from the simplified footprint. A localized surface peak near X 537–538 and Y 327–337, reaching 98–99 m, gives the location for this feature. The cap curve, thickness and shaft depth are visual estimates. MarksFront faces west from the shared court.

The team's [August 2024 entrance observation](https://www.google.com/maps/@?api=1&map_action=pano&pano=OhjzdX3-3EEekcmZHF7aBQ&heading=334&pitch=2&fov=84) shows a blue board, ramp to the left of an aggregate walk and a glazed block panel beside the narrow opening. The college's white roof and the russet colour of the neighbouring duplex roofs follow the team's oblique observations. Camera positions serve as visual references only.

MarksMews faces the duplexes from the north. Each pair has its own street orientation and rear apron. North surface readings near 90–91 m drop to about 84–86 m at the south edge. The stepped volumes reflect that drop. The street windows, rear doors, low roof pitches and wall finishes remain inferred.

The [shared helpers](../../Scripts/NorthArts_Architecture.py) produce the collision shell, glazing, doors, timber trim and roof seams. The module is an exterior interpretation. No walkthrough, render inspection or additional engine checks are claimed.
