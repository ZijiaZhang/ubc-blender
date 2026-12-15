"""South campus research precinct and Acadia edge. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Research.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


RESEARCH = ((8,6),(8,12),(9,5),(9,12),(10,4),(10,5),(10,12),
            (11,3),(11,4),(11,5),(12,2),(12,3),(12,4))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish ResearchTurf.bin and v031 ground assets")
    terrain.run(terrain.Batch(
        name="Research", source="v023", release="v031", tiles=RESEARCH,
        prior=terrain.PRIOR+("v019","v022","v025","v026","v029","v030"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin",terrain.STREET/"CrescentTurf.bin",
                                 terrain.STREET/"AcadiaTurf.bin",terrain.STREET/"WesbrookTurf.bin"),
        coincident={}, bare=("VBL10391","VBL10408","VBL10222"), production=True,
    ))
