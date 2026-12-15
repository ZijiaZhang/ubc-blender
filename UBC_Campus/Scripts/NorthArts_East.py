"""Six eastern sectors for v022. Production export, pending user testing.

blender -b Blender/UBC_Phase2_v021.blend -P Scripts/NorthArts_East.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


EAST = ((7,11), (7,12), (7,13), (8,9), (8,10), (8,11))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish EastTurf.bin and the v022 ground assets")
    terrain.run(terrain.Batch(
        name="East", source="v021", release="v022", tiles=EAST,
        prior=terrain.PRIOR + ("v019",), grasses=terrain.GRASSES + (terrain.TURF,),
        coincident={}, production=True,
    ))
