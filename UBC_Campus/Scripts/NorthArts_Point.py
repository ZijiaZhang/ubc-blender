"""Point Grey forest and north shoreline. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Point.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


POINT = ((1,11),(1,12),(1,13),(2,9),(2,10),(2,11),(2,12),(2,13),(2,14),(2,15),
         (3,8),(3,9),(3,10),(3,15),(3,16),(4,7),(4,8),(4,15),(4,16),
         (5,16),(6,16),(11,9))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish PointTurf.bin and v032 ground assets")
    terrain.run(terrain.Batch(
        name="Point", source="v023", release="v032", tiles=POINT,
        prior=terrain.PRIOR+("v019","v022","v025","v026","v029","v030","v031"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin",terrain.STREET/"CrescentTurf.bin",
                                 terrain.STREET/"AcadiaTurf.bin",terrain.STREET/"WesbrookTurf.bin",
                                 terrain.STREET/"ResearchTurf.bin"),
        coincident={}, bare=(), production=True,
    ))
