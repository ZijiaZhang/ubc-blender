"""Assemble Fairview v040 from v039."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v039.blend"
TARGET = BASE / "Blender/UBC_Phase2_v040.blend"
OUT = BASE / "Documentation/Previews/v040"
STORE = BASE / "Exports/Central/v040"
ARCHIVE = "319 | Survey · Fairview before v040"
STUDIES = (
    ("FraternityMall","EastEngineering_Fraternity",("FraternityWest","FraternitySouth")),
    ("FraserParkadeMall","WestStudies_Fraser",("FraserParkWest","FraserParkEast","FraserParkNorth")),
    ("WestCrescentMall","ThunderbirdHomes_Crescent",("SpiritLane","CrescentWest","LarkspurWalk")),
    ("BrockSouthMall","UniversityStudies_BrockSouth",("BrockSouthEntry","BrockSouthGreen")),
    ("ChancellorHall","NorthArts_Chancellor",("ChancellorFront","ChancellorHouseFront")),
    ("CampusLabMall","ScienceStudies_CampusLab",("CampusLabFront","CampusLabWest")),
    ("CorusMall","RecreationStudies_Corus",("CorusEntry","EsseEntry")),
    ("FairviewWalk","StreetStudies_Fairview",("FairviewDrive","FairviewCrossing")),
    ("FairviewGardens","LandscapeStudies_Fairview",("FairviewGarden","FairviewTrees")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("FRAT","VBL10404"),("PARF","VBL10397"),("SPRT","VBL10238"),("CRSW","VBL10219"),
    ("LARK","VBL10018"),("BRCS","VBL10424"),("CHHA","VBL10290"),("CHHT","VBL10271"),
    ("CHOA","VBL10387"),("CHOD","VBL10385"),("TRF02","VBL10022"),("CORS","VBL10303"),("ESSE","VBL10280"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v040",key="fairview_views",
             title="UBC Vancouver | Fairview",document="Documentation/Fairview.md")


if __name__ == "__main__":
    run()
