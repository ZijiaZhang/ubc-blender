"""Build v024 from v023. Publish active navigation views with --production."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v023.blend"
TARGET = BASE / "Blender/UBC_Phase2_v024.blend"
OUT = BASE / "Documentation/Previews/v024"
STORE = BASE / "Exports/Central/v024"
ARCHIVE = "159 | Survey · Totem Park before v024"
STUDIES = (
    ("HealthParkade","EastEngineering_Parkade",("HealthEast","HealthNorth","HealthSouth")),
    ("ContinuingMall","WestStudies_Continuing",("ContinuingFront","ContinuingCourt")),
    ("TotemMall","ThunderbirdHomes_Totem",("TotemCommons","TotemCourt","WestMallInfill","TotemCorner")),
    ("WesbrookMall","UniversityStudies_Wesbrook",("WesbrookFront","WesbrookMallView","WesbrookRamp")),
    ("SingTao","NorthArts_SingTao",("SingFront",)),
    ("WoodwardLibrary","ScienceStudies_Library",("LibraryCorner","LibraryCourt")),
    ("RugbyMall","RecreationStudies_Rugby",("RugbyCentre",)),
    ("GunnMall","RecreationStudies_Gunn",("GunnPavilion","GunnWalk")),
    ("AgriculturalWalk","StreetStudies_Agricultural",("AgriculturalGate","GardenCrossing")),
    ("TotemBeds","LandscapeStudies_Totem",("OakSquare","BeechWalk","CedarGrove")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("PARH","VBL10357"),("CSB","VBL10083"),("TPR1","VBL10231"),("TPR3","VBL10127"),
    ("TPR4","VBL10016"),("TPR5","VBL10128"),("WESB","VBL10266"),("STAO","VBL10348"),
    ("WLIB","VBL10262"),("RUGC","VBL10412"),("GUNN","VBL10092"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v024",key="totem_views",
             title="UBC Vancouver | West Mall · Totem Park",document="Documentation/Totem.md")


if __name__ == "__main__":
    run()
