# Modular campus

## Choosing an entry

| File | Purpose |
| --- | --- |
| [Architecture.blend](Architecture.blend) | Inspect all 434 buildings at their original campus coordinates with lightweight swatches. The only dependencies are the building files in this folder. |
| [Buildings.md](Buildings.md) | Find a single building by name, code or ID. |
| [Site.blend](Site.blend) | Inspect one example of each extracted site mesh. Repeated instances are represented once. |
| [UBC_Modular.blend](../UBC_Modular.blend) | Authoring assembly with original lighting, material assignments, modifiers, object placement and building bank. |
| [Campus.blend](Campus.blend) | Campus with the survey, transit and Main Mall layers. |
| [GardenLight_Modular.blend](../../CINEMATIC/GardenLight_Modular.blend) | Editable 24-second film using the modular campus. |

Use Blender 4.5 LTS and keep the directory layout intact. The geometry indexes work with ordinary Git. The complete campus and film use the shared libraries below and external images in [Textures](../../Textures/). They can open without any Phase2 scenes. All texture files are included in the checkout.

## Shared resources

| File | Contents used by the campus | Original source |
| --- | --- | --- |
| [CampusCore.blend](../CampusCore.blend) | 546 meshes, 454 materials, 12 node groups, 101 image references, paths, planting, cameras and shared objects | v014 |
| [Facade_A.blend](../Facade_A.blend) | 1,078 materials including Bookstore finishes | v026 |
| [Facade_B.blend](../Facade_B.blend) | 709 materials including the Jack Bell and Acadia finishes | v034 |
| [Facade_C.blend](../Facade_C.blend) | 776 materials including War Memorial Gym window profiles | v044 |
| [Facade_D.blend](../Facade_D.blend) | 711 materials including Hampton Homes finishes | v054 |

The material names can repeat across libraries. Preserve the owning library when changing a material. The new [road textures](../../Textures/Modular/Asphalt/) and [ground masks](../../Textures/Modular/Masks/) use ordinary Git. Keep image names and colour spaces intact when replacing files. Editing a shared texture affects every material that uses it.

## Local changes

For a quick edit, open the building from [the directory](Buildings.md) and press **Home** in the viewport. Blender 4.5 may report “Library file, loading empty scene” when opening a single library directly. Select the scene named `Edit` followed by the file stem if needed. Use [Campus.blend](Campus.blend) to see the result in context. The full campus loads hundreds of linked libraries even though the entry file itself is small.

Each building has a stable building ID. The campus objects carry their transforms and material overrides, while the linked meshes supply topology, UVs, vertex colours, normal data and material indices. Use Edit Mode for shape changes and preserve mesh names, origins and material slot order. To change a building material for the whole campus, edit its assigned shader in the owning library. The preview swatches in each geometry file are for identification.

The Site directory groups ground, planting, paving, trees and other details. The layout index places one sample per mesh. Edit the mesh in its owning library. A change to shared geometry affects every placement. Many raw site meshes are in their own local coordinate frames, so isolate the object you are editing. Meshes with animation or shape keys and small meshes under 500 face corners stay in the source assembly. The flight survey replaces the old terrace furniture in the final campus. The surveyed Bookstore shell is already included in its building file.

## Rebuilding the two entry files

With the modular libraries and survey layers in place, run the following in a clean copy from UBC_Campus. Move both output files aside first. The script refuses to overwrite them.

```text
blender -b --factory-startup --python-exit-code 1 -P Scripts/LinkMainMall.py -- --modular
```

## Original geometry migration

These historical commands require the original UBC_Buildings.blend authoring snapshot, which is omitted from the public distribution. They describe the initial migration before extracting shared resources and textures. Running them produces the earlier assembly with Phase2 dependencies. Never run them over the released libraries. Preserve the three survey libraries under Blender/Modules. Run from UBC_Campus in separate Blender processes.

```text
blender -b Blender/UBC_Buildings.blend --python-exit-code 1 -P Scripts/ModularCampus.py -- --buildings
blender -b Blender/UBC_Buildings.blend --python-exit-code 1 -P Scripts/ModularCampus.py -- --site
blender -b --factory-startup --python-exit-code 1 -P Scripts/ModularIndex.py -- --verify-original
blender -b --factory-startup --python-exit-code 1 -P Scripts/ModularIndex.py -- --site --verify-original
blender -b Blender/UBC_Buildings.blend --python-exit-code 1 -P Scripts/ModularCampus.py -- --assemble
blender -b --factory-startup --python-exit-code 1 -P Scripts/LinkMainMall.py -- --modular
```

The JSON inventories record the initial migration checksums. The verification option compares source and reloaded vertex coordinates, topology, polygon smoothing and material indices, UVs, vertex colours and custom normals when present. Reopen a linked entry after an intentional mesh edit without rebuilding it. The scripts leave previous campus projects and engine exports in place.

## Checking the linked files

Run these checks from UBC_Campus after the initial split. They open the files without rendering or saving. The counts refer to this survey revision.

```text
blender -b Blender/UBC_Modular.blend --python-exit-code 1 -P Scripts/CheckModularBase.py
blender -b Blender/Modular/Campus.blend --python-exit-code 1 -P Scripts/CheckMainMall.py
blender -b CINEMATIC/GardenLight_Modular.blend --python-exit-code 1 -P Scripts/CheckMainMall.py
```

Stage only the edited libraries after a change. The older Weather, Ultra and Base snapshots are archived separately. This project opens with the modular files alone.
