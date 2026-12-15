"""Rose Garden, Chan Centre, Allard and Iona. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Crescent.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


CRESCENT = ((3,14),(4,14),(5,14),(6,14))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish CrescentTurf.bin and v026 ground assets")
    terrain.run(terrain.Batch(
        name="Crescent", source="v023", release="v026", tiles=CRESCENT,
        prior=terrain.PRIOR+("v019","v022","v025"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin"),
        coincident={}, bare=(), production=True,
    ))
