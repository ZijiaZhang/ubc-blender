"""Wesbrook Village and farm edge. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Wesbrook.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


WESBROOK = ((8,7),(9,6),(9,7),(10,6),(10,7),(10,8),(11,6),(11,7),(11,8))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish WesbrookTurf.bin and v030 ground assets")
    terrain.run(terrain.Batch(
        name="Wesbrook", source="v023", release="v030", tiles=WESBROOK,
        prior=terrain.PRIOR+("v019","v022","v025","v026","v029"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin",terrain.STREET/"CrescentTurf.bin",
                                 terrain.STREET/"AcadiaTurf.bin"),
        coincident={}, bare=("VBL10451","VBL10452","VBL10459","VBL10460","VBL10461"), production=True,
    ))
