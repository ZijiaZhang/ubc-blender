# IKB west stair returns

[BarberWrap](../../Scripts/StreetStudies_BarberWrap.py) follows the [v068 station study](StreetStudies_BarberApproach.md). It preserves the existing 86.40 m court, 88 m top, west door axis at y −17.08 and the 4.22 m centre rail spacing. The nine front faces start at x 26.00 through 30.00 m. They now return toward the building on both sides at x 34.893 m and meet a 6.806 m wide walk to the door. This retains more than 150 mm in plan before the south edge of the [UBC hardscape](../../References/GIS/ubcv_landscape_hard.geojson) at bed 11910. I drew the bottom south edge in by 106 mm near the rear to clear the earlier litter basket at (33.44, −25.638).

| Reference | Geometry decision |
|---|---|
| [UBC Studios, July 2019, S1](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.267343%2C-123.2532414&heading=61&pitch=-4&fov=90) | The top edge is about three times the horizontal span between the centre handrails. Retain the original 12.52 m top width. Two freestanding lanterns sit near the doorway. |
| [UBC Studios, July 2019, southwest pin CIHM0ogKEICAgIDa_enrGA](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2672435%2C-123.25323432&heading=62&pitch=4&fov=72) | The nosings change direction around the corner. The glazed rail lies behind the side stair and descends toward the bin. BarberReturn uses the returned Garden (24.635, −24.686) and a 1.64 m eye. |
| [Philipp Niemeyer, September 2022, pin B, south](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2673528%2C-123.2532006&heading=92&pitch=-12&fov=85) and [north](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2673528%2C-123.2532006&heading=284&pitch=-36&fov=71) | Exposed aggregate, slender guard cap, a lower grip supported by paired fittings and clear glass turning toward the entrance. BarberGallery uses (31.230, −17.507) at 89.64 m, about 2.8 m from the reported pin. |

The 250 mm lateral going, rear extent, 1.027 m rail cap, glass joints and paving seams are visual fits to the prior model. South and north handrail geometry is mirrored. The earlier plinth shoes, scrolls, accessibility plaque, front riser patina, recessed lights, iron discs, front tread grips and four middle post ends remain in place.

## Replacement boundary

The shared edition archives the original IBLC west terrace stair and metal batches, Arrival glass panels, laminated edges and standoffs, and the v068 channels and grip. Blender and Godot need the same six retirements, including their original collision bodies. New solid tread and walk geometry, guard glass, handrails and lanterns carry mesh collision. The two lantern shoes have box proxies. The rear lantern pair and pendant core still use the original light material. Terrain is unchanged. Testing, rendered review and controller contact remain pending.
