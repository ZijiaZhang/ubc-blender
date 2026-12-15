# Registered planting in Godot

[The Blender export](../../Scripts/LandscapeStudies_Transfer.py) carries the class 6 shrub and herb instances from the current v019 scene into [Understory.bin](../../Godot/World/Street/Understory.bin). [Understory.gd](../../Godot/Scripts/Understory.gd) uses the existing Godot tree library for every mesh, material and distant shrub image. The package contains transforms and index data only. The original garden contains individually modelled plant placements and is outside the source scatter.

## Reproduction

Run from the project root in PowerShell. The exporter uses a temporary scene in memory. It copies the emitter and the Geometry Nodes group, preserving terrain face order, seeds, clearance adjustments, random rotation and scale and the v019 engineering exclusions. Its face selection uses only the 18 sectors present in the v006, v014, v016 and v019 ground manifests.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' -b --factory-startup -t 3 'UBC_Campus\Blender\UBC_Phase2_v019.blend' --python-exit-code 1 --python 'UBC_Campus\Scripts\LandscapeStudies_Transfer.py'
```

The camera-dependent distribution uses its original near density on all selected faces. Every shrub is retained. The smaller plants use full density within 9 m of the 168 active inspection cameras and a seeded 18.3% sample elsewhere. The original Cycles scene varies density continuously with camera motion, so a moving view will not reproduce identical foliage. All stems retain their Blender placement and altitude. The plants remain walkable.

The file starts with `UBP1` followed by four uint32 values giving the cell width, number of models, transform count and number of groups. Each model label has a uint16 byte count and UTF-8 bytes. Each group contains four little-endian 16-bit values giving signed cell x and z, model index and number of instances. The grouped payload uses twelve little-endian float32 values for each 3×4 Godot transform.

## Distance and streaming

Call `preload("res://Scripts/Understory.gd").install(self, $Canopy, lod_distance_scale)` in the street application after preparing the original canopy. The node handles camera moves of at least one metre. Its 8 m cells share 22 near meshes and seven matching distant crown images in 29 reusable MultiMeshes. Cell-centre distances control each switch. A shrub occupies one tier at a time. The herb, close shrub and distant shrub cutoffs are 12, 20 and 83 m respectively at scale 1. The street scale of 1.25 gives 15, 25 and 103.75 m. Use `--understory-scale=0` to disable or call `$Understory.set_range(1.25)` to restore the extended range. The added detail uses the central canopy's existing lighting and climate materials.

## Verification

The v019 export selected 117,479 source faces. It retained 140,243 shrubs and 181,157 herbs in a 16,242,943 byte package. The two low planting groups are generated assets. These counts do not represent individually surveyed plants.

All 321,400 unique origins were checked against the corresponding Godot ground GLBs. The largest absolute elevation difference on class 6 was 0.049 mm. One point in SEC_007_010 lies 0.004 mm across a shared edge with class 0 at float32 precision. No root coincided with any of the 4,628 explicitly placed shrubs or 8,568 herbs in the original v005 source bank. Nearby foliage can still overlap naturally.

A standalone Godot 4.8 headless test loaded TreesOak.scn, verified all 29 shared resources, exercised six camera locations and checked duplicate origins, range disabling and restoration. The three test views correspond to bare beds in the v018 Godot capture. The counts below include the full nearby area, including plants outside the camera frustum.

| v018 eye | Close shrubs | Herbs | Distant shrubs |
| --- | ---: | ---: | ---: |
| ScarfeFront | 156 | 462 | 3,506 |
| MacMillanNorth | 196 | 170 | 5,548 |
| WestLawnSteps | 392 | 429 | 5,842 |

This isolated test took 31 ms to load the layer after the canopy. A walk of 80 updates averaged 0.56 ms per refresh. Rendering, shadows, frame rate and main scene loading are outside this timing. The full scene captures are the visual comparison.
