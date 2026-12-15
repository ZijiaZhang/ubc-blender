"""Southwest Marine Drive and Fraser shoreline. Pending user testing.

blender -b Blender/UBC_Phase2_v023.blend -P Scripts/NorthArts_Marine.py -- --export
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import NorthArts_Terrain as terrain


MARINE = ((5,5),(5,6),(6,4),(6,5),(6,6),(7,4),(7,5),(7,6),(8,3),(8,4),
          (8,5),(9,3),(9,4),(10,2),(10,3),(11,1),(11,2),(12,1),(12,5),(12,6))


if __name__ == "__main__":
    if "--export" not in sys.argv:
        raise ValueError("Pass --export to publish MarineTurf.bin and v033 ground assets")
    terrain.run(terrain.Batch(
        name="Marine", source="v023", release="v033", tiles=MARINE,
        prior=terrain.PRIOR+("v019","v022","v025","v026","v029","v030","v031","v032"),
        grasses=terrain.GRASSES+(terrain.TURF,terrain.STREET/"EastTurf.bin",
                                 terrain.STREET/"ShoreTurf.bin",terrain.STREET/"CrescentTurf.bin",
                                 terrain.STREET/"AcadiaTurf.bin",terrain.STREET/"WesbrookTurf.bin",
                                 terrain.STREET/"ResearchTurf.bin",terrain.STREET/"PointTurf.bin"),
        coincident={}, bare=(), production=True,
    ))
