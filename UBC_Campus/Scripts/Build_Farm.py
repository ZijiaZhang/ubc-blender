"""Assemble Farm v041 from v040."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v040.blend"
TARGET = BASE / "Blender/UBC_Phase2_v041.blend"
OUT = BASE / "Documentation/Previews/v041"
STORE = BASE / "Exports/Central/v041"
ARCHIVE = "329 | Survey · Farm before v041"
STUDIES = (
    ("StratfordMall","EastEngineering_Stratford",("StratfordTower","BristolCourt")),
    ("KennyMall","WestStudies_Kenny",("KennyWest","KennyNorth","KennyEast")),
    ("GraniteMall","ThunderbirdHomes_Granite",("GraniteTerrace","GraniteCommercial","GraniteCourt")),
    ("FairviewMall","UniversityStudies_Fairview",("FairviewOne","FairviewPath")),
    ("MarineHouses","NorthArts_Houses",("BollertFront","NormanFront")),
    ("FarmMall","ScienceStudies_Farm",("FarmFront","FarmLane")),
    ("WesbrookCentreMall","RecreationStudies_WesbrookCentre",("WesbrookCentre","WesbrookPlaza")),
    ("FarmWalk","StreetStudies_Farm",("FarmDrive","FarmGate")),
    ("FarmGardens","LandscapeStudies_Farm",("FarmRows","FarmOrchard")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("STRA","VBL10206"),("BRIS","VBL10286"),("KENN","VBL10131"),("GRT1","VBL10164"),("GRT2","VBL10414"),
    ("FAR1","VBL10193"),("MBOL","VBL10201"),("MCKH","VBL10233"),("FRM1","VBL10014"),("FRM2","VBL10245"),("WCOM","VBL10168"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v041",key="farm_views",
             title="UBC Vancouver | Farm",document="Documentation/Farm.md")


if __name__ == "__main__":
    run()
