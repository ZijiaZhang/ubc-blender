# Indian Residential School History and Dialogue Centre

## Phase 2 exterior study

[Real_IRSC.py](../Scripts/Real_IRSC.py) creates the exterior of UBC building `VBL10109` (`IRSC`, 1985 Learners’ Walk) in the Library Garden scene. The Phase 1 blockout and inventory are unchanged. In Blender, call `Real_IRSC.build(collection)` once per new scene. The function returns the 12 objects it links to the collection and leaves lights, cameras and file handling to the caller.

## Registration and form

The seven corners of the UBC GIS outline set the **roof drip line**. Recessed curtain walls and the projecting garden bay sit inside it. The horizontal coordinates are in metres in the Clock Tower frame used by [Geo.py](../Scripts/Geo.py). Transform a point back to the project grid with `plaza(x, y)` and retain its absolute elevation. The roof edge falls within X −39.963 to −8.561 and Y −39.659 to −24.445, before the small flashing projection.

UBC’s [DP16001 drawings](https://planning.ubc.ca/sites/default/files/2020-02/DP16001%20Full%20Submission_0.pdf) give the plan, roof breaks, elevation profiles and stair arrangement on sheets A1.00, A1.02, A3.00 and A3.01. We used the following levels as local project elevations.

| Feature | Elevation |
| --- | ---: |
| Lower garden entrance | 80.60 m |
| Main floor and west terrace | 84.50 m |
| Copper valley outlet | 87.00 m |
| Highest roof points | 89.00 m |

The original 2 m terrain grid samples about 84.6 m on the west terrace and 80.6 m near the pool. It misses the lower entrance. Adding the inventory’s full 8.58 m height to its median ground value would put the roof about 4.2 m too high. The permit dimensions guide this study. No independent survey of the completed building or vertical datum conversion was available.

The garden stair connects X −31.0 to −16.3 at Y −27.4 to −25.0. Seven short runs of four steps rise a total of 3.9 m. The upper landing extends east to X −11.1. The lower glazing begins near Y −27.47 and the cantilever projects to Y −24.985. The pool, west terrace and adjoining landscape belong to the surrounding scene.

## Exterior details and limits

[Formline Architecture](https://www.formline.ca/projects/indian-residential-school-history-and-dialogue-centre/) describes the butterfly roof, copper rainwater collector, charred cedar and Douglas fir curtain wall. [UBC Sustainability’s exterior photograph by Andrew Latreille](https://livinglabs.ubc.ca/sites/default/files/2022-08/UBC%20Mass%20Timber%20Building%20Profiles%20C%20to%20O.pdf#page=11) informed the front mullions, vent frames, V-shaped posts and cantilever edge. The references were used for observation only.

The model uses folded copper surfaces, membrane seams, cross-laminated timber soffits, individual boards, dark metal profiles, door hardware and paired copper blades. Small profiles, joint spacing, the roof surface between break points, finish colours and slopes around the upper entrance remain estimates. The glazing simulates tinted reflective insulated units with no interior geometry. Artwork and signage are outside this pass.

The light weathering pass keeps a reddish-brown copper finish. Procedural masks follow both orientations of the 0.50 m roof seams. They vary colour and roughness near the folds, valleys, drip edges and collector. Vertical rain marks break up the fascia, and the timber shows slight fading and splash marks near its feet. The masks use module-relative coordinates. Preserve the existing module origins when editing, or bake the finishes before moving origins. These effects approximate ordinary exposure to the weather. They do not document the condition of the actual building.

The finishes use metric UVs, procedural Blender nodes and base PBR values. If the garden material library is loaded, the concrete and treads reuse [Concrete Wall 008](https://polyhaven.com/a/concrete_wall_008) and [Concrete Wall 007](https://polyhaven.com/a/concrete_wall_007) under Poly Haven’s [CC0 terms](https://polyhaven.com/license). Standalone builds fall back to procedural concrete. For a future Godot export, bake procedural finishes or supply engine materials, simplify the bevels for distance and check the glazing in the target lighting. No Godot asset was changed in this pass.

## Verification

Blender 4.5.10 LTS generated 12 mesh batches with one UV layer per mesh and 91,512 triangles after bevels. Mesh validation returned no corrections. No evaluated faces measured below 10⁻⁹ m². Two isolated Cycles views checked the garden elevation and roof folds, followed by a second pair with the graded terrain and shared concrete materials. Those tests exclude the surrounding terrace construction, vegetation and adjoining buildings. The combined scene is the reference for the landscape edge and reflections.

After the weathering pass, three further Cycles checks used the garden lighting rig. The roof overview and close detail showed restrained brown oxidation and visible seams. Mesh counts and validation results were unchanged.
