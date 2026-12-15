# Recreation and residences · Remaining work through v067

This is a production handoff. User testing remains pending. The observations below come from the authoring sources, prior GIS work and public photographs.

## Thunderbird Stadium stair connection

[RecreationStudies_StadiumLink.py](../../Scripts/RecreationStudies_StadiumLink.py) supplies StadiumLinkMall, collection 585, for STAD VBL10214. The [v066 field flights](RecreationStudies_StadiumArrival.md) arrived against the continuous low wall in the [v026 grandstand](RecreationStudies_Stadium.md). [UBC's field photograph](https://sportfacilities.ubc.ca/wp-content/uploads/2019/09/stad3.jpg) and the [frontal oblique](https://www.google.com/maps/@49.254996,-123.246812,84a,35y,108h,62t/data=!3m1!1e3) support two split flights. [AFTN's seating photographs](https://aftn.ca/the-grounds-of-league1-bc-thunderbird-stadium-ubc-vancouver-home-of-varsity-fc/) show the stepped aisles and front apron. The joins themselves are partly hidden. Their precise widths are inferred.

| Scope | Production change |
| --- | --- |
| Shared builder retirement | Only `STAD \| Raked landings`. This visual mesh has no collider. The shared builder preserves its archive. |
| Local replacement | `Stadium link \| Open raked landings` uses a private copy of the same mesh. Four wall runs and their four coping pieces have their end vertices moved to clear the two aisles. All other terraces, treads, materials, earlier stair contacts and sealed field portals remain. |
| Walking surface | The lower landing axes at ±0.092 radians differ from the upper aisle axes at ±1.5 bay widths by roughly 66 mm at the front edge. Each opening is about 1.65 m wide. A 1.493 m wide sill spans between the two axes at 11 mm above the 80.903 m deck. |
| Collision | The earlier wall contacts end 169 mm below the deck. The new study adds support beneath the 24 curved front apron segments, contacts for the remaining parapets and two sill contacts reaching the sloped aisle contacts. |
| Navigation poses | StadiumLinkNorth looks uphill from a landing. StadiumLinkSouth faces the field from the first few upper steps. |

The correction targets the two visible interruptions only. Ability to walk continuously uphill or downhill remains unverified. Curved seat bank contacts are approximated by tangent planes. Clearance at the first bench corners, rail ends, the first rise of each flight and gaps at the ends of the concourse still need user review. The stair connection does not imply an interior passage through the stadium or a route between the two sides of the building. The replacement depends on the original v026 terrace construction order and leaves the linked source mesh intact.

## Other open items

| Location | Material uncertainty or decision |
| --- | --- |
| [Tourmaline West Baseball Stadium](RecreationStudies_BaseballPark.md) | UBC publishes a combined capacity of 480. The division into 148 moulded seats and 332 nominal bench places is inferred. The surface raster appears older than the stand. The press room, rake, lean steel frame, mast positions and transitions from the walk to the lower steps are estimates. The archived polygons show the dugouts only. |
| [Wesbrook Community Centre](RecreationStudies_WesbrookArrival.md) | A straight line along route 4185 intersects the projecting café. The new walk turns east toward sidewalk 90 from the recessed entrance. The sill, crossfall and stair exposure need review. |
| [Cecil Green Park House](RecreationStudies_CedarArrival.md) | The relationship of the ornamental balustrade to the west conservatory remains unclear. The glazed roof was retained. The lawn stair, surface transition and actual porch-return door position still rely on the earlier [terrace and plan study](RecreationStudies_GreenPark.md). |
| [Osborne Centre](RecreationStudies_OsborneArrival.md) | The end portals follow sampled grade and the scored concourse follows terrain at the panel corners. The two thresholds and the bridge clearance under the covered walk are approximate. |
| [War Memorial Gym](RecreationStudies_Memorial.md) | The north door point is 0.31 m from surveyed tree 19042. The photographed tree stays west of the stairs. The modelled leaf centre is about 2.56 m from the point. The approach width remains a photo fit. |
| [Chan Gunn](RecreationStudies_Gunn.md) and [Thunderbird Arena](RecreationStudies_Arena.md) | The Gunn door sits 1.017 m north of the point on its short return. The east arena door groups have wall projections up to about 0.59 m. Both approaches use estimated finished levels. |
| [Marine Drive](RecreationStudies_MarineOne.md) | The MAR1 east door lies about 1.4 m west of its GIS pin. MAR2 has five visible levels against six in inventory. The [later western vestibule](RecreationStudies_MarineEntry.md) adds a wider canopy and glazing around the original opaque centre, which remains visible. |
| [Nine on the Park](RecreationStudies_NineInfill.md) and [Old Barn](RecreationStudies_OldBarnInfill.md) | The later fine details preserve the prior entry contacts and surveyed walls. Trellis members, planted edges, seating and terrace furnishing are visual estimates. |
| [Environmental facilities](RecreationStudies_EnvironmentalSouth.md) and [utility exteriors](RecreationStudies_UtilityGrounds.md) | The work uses public exterior references. Some roof and panel finishes lack close photographic evidence. No internal equipment or service layouts were modelled. |

The per-site studies describe additional estimates. No new renders, walk checks or validation passes were performed for this handoff.

