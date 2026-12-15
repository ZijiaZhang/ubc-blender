"""Bundle the linked Blender master and its dependencies without raw GIS, test fixtures or executables."""
import hashlib
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def package():
    master=ROOT/'Blender/UBC_Master.blend'
    snapshot=ROOT/'Blender/UBC_Phase1_v002.blend'
    assert master.read_bytes()==snapshot.read_bytes(), "Master changed. Reassess its linked libraries."
    files=[master,*sorted((ROOT/'Blender/Sectors/v001').glob('SEC_*.blend')),
           ROOT/'Blender/Buildings/LibraryPlaza_v002.blend',ROOT/'Blender/Materials/UBC_Maquette_v001.blend']
    assert len(files)==269
    files.extend([ROOT/'Documentation' / name for name in ['Building_Inventory.csv','Sector_Inventory.csv',
            'Route_Inventory.csv','Tree_Inventory.csv','Georeference.json','Review_Map.html','Official_References.md',
            'Terrain.md','Sources.md']])
    files.extend(f for f in (ROOT/'Documentation/Previews/v001').glob('*') if not f.name.startswith('Godot'))
    files.extend(f for f in (ROOT/'References/Source_Licenses').glob('*') if f.is_file())
    files.extend(ROOT/f for f in ['References/Buildings/README.md','References/Buildings/official.csv',
        'References/Buildings/manifest.json','References/Buildings/ubcv_buildings_fields.csv',
        'References/Maps/References.md','References/GIS/UBC_manifest.json'])
    dest=ROOT.parent/'UBC_Blender_Phase1_v002.zip'
    with zipfile.ZipFile(dest,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for path in files:
            z.write(path,'UBC_Campus/'+path.relative_to(ROOT).as_posix())
        z.writestr('UBC_Campus/START_HERE.txt',"""UBC Vancouver | Point Grey | Geographic blockout v002
Extract the entire archive. Keep all paths below Blender together.
Open Blender/UBC_Master.blend in Blender 4.5 LTS.
Open Documentation/Review_Map.html in a browser to locate a building by name or code.
The GIS guides collection is initially hidden. The library study collection can be toggled.
All 449 building records are preliminary blockouts, including planned buildings.
No interior, collision or production facade is included.

This is the Blender review bundle. The full local project also contains the Godot review,
source GIS, OSM comparisons and build scripts. References to those files in the source notes
are for the full project. This independent review package contains no map artwork or photos.

UBC Geographic Open Data (PDDL 1.0) https://github.com/UBCGeodata/ubc-geospatial-opendata
Natural Resources Canada, High Resolution Digital Elevation Model Mosaic.
Contains information licensed under the Open Government Licence – Canada.
https://open.canada.ca/en/open-government-licence-canada/
""")
    with zipfile.ZipFile(dest,'r') as z:
        assert z.testzip() is None
        print(dest,len(z.namelist()),'files',dest.stat().st_size,'bytes')
        print('SHA-256',hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':
    package()
