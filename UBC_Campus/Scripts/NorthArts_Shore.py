"""Totem, southern residences and athletics. Pending user testing.

blender -b Blender/UBC_Phase2_v022.blend -P Scripts/NorthArts_Shore.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


SHORE = ((4,9),(5,8),(6,8),(7,7),(7,8),(8,8),(9,8))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish ShoreTurf.bin and the v025 ground assets")
    terrain.run(terrain.Batch(
        name="Shore", source="v022", release="v025", tiles=SHORE,
        prior=terrain.PRIOR+("v019","v022"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin"),
        coincident={}, bare=("VBL10431","VBL10214"), production=True,
    ))
