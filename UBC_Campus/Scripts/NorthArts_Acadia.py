"""Acadia, Place Vanier, Botanical Garden and Theology. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Acadia.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


ACADIA = ((3,11),(5,7),(5,15),(6,7),(6,15),(9,9),(9,10),(9,11),(10,9),(10,10),(10,11))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish AcadiaTurf.bin and v029 ground assets")
    terrain.run(terrain.Batch(
        name="Acadia", source="v023", release="v029", tiles=ACADIA,
        prior=terrain.PRIOR+("v019","v022","v025","v026"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin",terrain.STREET/"CrescentTurf.bin"),
        coincident={}, bare=("VBL10463","VBL10449"), production=True,
    ))
