"""Assemble Binning v054 from v053."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v053.blend"
TARGET = BASE / "Blender/UBC_Phase2_v054.blend"
OUT = BASE / "Documentation/Previews/v054"
STORE = BASE / "Exports/Central/v054"
ARCHIVE = "459 | Survey · Binning before v054"
STUDIES = (
    ("MathsCourtMall","WestStudies_Maths",("MathsCourt","MathsLane")),
    ("WoodGarden","NorthArts_WoodGarden",("WoodGardenFront","WoodGardenWest")),
    ("ChemistryLaneMall","ScienceStudies_ChemistryLane",("ChemistryLane","ChemistrySouth","HenningsLane")),
    ("FoundryDetail","EastEngineering_Foundry",("ForwardLane","DesignWest")),
    ("EvolveMall","ThunderbirdHomes_Evolve",("EvolveHouse","UltimaHouse","EvolveLane")),
    ("EchoMall","UniversityStudies_Echo",("EchoEntry","EchoCourt")),
    ("NineInfillMall","RecreationStudies_NineInfill",("NineParkInfill",)),
    ("BinningWalk","StreetStudies_Binning",("BinningRoad","BinningCrossing")),
    ("BinningGardens","LandscapeStudies_Binning",("BinningPark","BinningTrees")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CHEM","VBL10328"),
    ("EVLV","VBL10422"),("ULTM","VBL10340"),("ECHO","VBL10443"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code != "CHEM")
VISUALS = ("CHEM | Distant bay study",)
UPDATES = ("FORW","EDC","NINE","FRWO","CHEM","HENN","MATH","MATX",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v054",key="binning_views",
             title="UBC Vancouver | Binning",document="Documentation/Binning.md")


if __name__ == "__main__":
    run()
