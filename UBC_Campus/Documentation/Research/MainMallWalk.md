# Main Mall walk

Open [Campus.blend](../../Blender/Modular/Campus.blend) for the campus or [GardenLight_Modular.blend](../../CINEMATIC/GardenLight_Modular.blend) for the editable 576-frame flight at 24 fps. Use Blender 4.5. Keep both entries in their original directories. The [modular libraries](../../Blender/Modular/) use ordinary Git. Fetch the external texture collection with Git LFS. Repeated saves of binary files still increase Git history size.

## What to edit

| File under Blender/Modules | Contents |
| --- | --- |
| BookstoreSurvey.blend | Bookstore replacement meshes and additions for the Bookstore, Orchard and Library Garden |
| Replacements.json | Original object names, replacement mesh names, bounds and material slot mapping |
| TransitWalk.blend | Props along the walk to the bus facilities |
| MainMallWalk.blend | 84 placements sharing eight mesh data blocks |

The modules are data libraries. To inspect a layer on its own, append its collection to an empty Blender file. For shared changes, edit the layer source and regenerate that library with its original collection and mesh names. The entries use linked collections and inherit updates when reopened. The entry objects for the two replacement meshes reuse the campus building materials, including driven glazing. Keep their material slot order. Camera and sun animation are local to the film entry.

`Scripts/LinkMainMall.py` with the `--modular` option builds both entries from the modular base and the three libraries. The surveyed Bookstore shell is already in its individual building library. Run the script with factory startup in a scratch checkout with the two output files moved aside. It refuses to overwrite them. `Scripts/CheckMainMall.py` checks either open entry without rendering. The flight uses a separate frame directory and the edit option `--modular`.

## Street observations

Approximate placements use the existing campus grid and terrain heights. References below are links for visual review only. No panorama pixels were copied. The views span multiple years. The light spacing, sign graphics and counts are estimates. The landscaped centre strip is deliberately open.

| Area | Observations and treatment |
| --- | --- |
| [Flagpole Plaza](https://www.google.com/maps/@?api=1&map_action=pano&pano=sFzdr050hncebWy_460mUw&heading=153) and [north walk](https://www.google.com/maps/@?api=1&map_action=pano&pano=CIHM0ogKEICAgIDa3a6ZgAE&heading=166) | Infill the wide gaps between mapped posts. Clamp blue fabric panels to existing lights. Add the east directory. |
| [Chemistry](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2658208,-123.2534326&heading=153) and [Sauder](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2651724,-123.2532361&heading=172) | Two short banks of galvanized cycle stands, red hydrants and yellow caps. |
| [Piper Plaza](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2648892,-123.2528465&heading=153), [Biology](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2642603,-123.252325&heading=153) and [Beaty](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2631003,-123.251232&heading=140) | West map panel and paired rows of pedestrian lights. Keep the cross paths open. |
| [Engineering](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2619516,-123.2503508&heading=153) and [Forestry](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2607847,-123.2495783&heading=154) | Add a hydrant at the eastern verge. Retain the existing grouped furniture, bollards and seating at Agronomy. |
| [Greenway](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=49.2572139,-123.2464339&heading=153) and [Stadium Road](https://www.google.com/maps/@?api=1&map_action=pano&pano=tsKTsoGkiqlnwtP9dnUQoQ&heading=332) | Continue the single eastern line of globe lights with infrequent seats. Keep the stone gateway. The Old Barn view landed on a cafe porch, so no new placement was inferred there. |

The generated `Build/Post/MainMallWalk/MainMallWalk.json` and matching binary are an engine handoff only. Re-export both together after geometry edits.
