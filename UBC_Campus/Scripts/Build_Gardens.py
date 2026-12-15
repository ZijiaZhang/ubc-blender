"""Assemble Gardens v064 from v063."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v063.blend"
TARGET = BASE / "Blender/UBC_Phase2_v064.blend"
OUT = BASE / "Documentation/Previews/v064"
STORE = BASE / "Exports/Central/v064"
ARCHIVE = "559 | Survey · Gardens before v064"
STUDIES = (
    ("NitobeEntrance","NorthArts_NitobeGate",("NitobeGateSouth","NitobeWalk")),
    ("CedarArrivalMall","RecreationStudies_CedarArrival",("CecilPergola","CecilEntryGarden")),
    ("HorticultureGardens","WestStudies_Horticulture",("HorticultureBeds","HorticultureRamp")),
    ("FocalDetailMall","UniversityStudies_FocalDetail",("FocalDetailEntry","FocalDetailCourt")),
    ("GardenWalkMall","ThunderbirdHomes_GardenWalk",("GardenBridge","GardenShopFront","BotanicRamp")),
    ("ApothecaryMall","EastEngineering_Apothecary",("PharmacyPlaza","PharmacyCourt")),
    ("LifeGardenMall","ScienceStudies_LifeGarden",("LifeGarden","LifeSteps")),
    ("SchoolGreenWalk","StreetStudies_SchoolGreen",("SchoolGreenRoad","SchoolGreenCrossing")),
    ("AllotmentGardens","LandscapeStudies_Gardens",("HawthornPlots","NobelGarden")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("NITO","CGPH","HORT","FOCL","BOT1","BOT3","BOT4","PHRM","LSC",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v064",key="gardens_views",
             title="UBC Vancouver | Gardens",document="Documentation/Gardens.md")


if __name__ == "__main__":
    run()
