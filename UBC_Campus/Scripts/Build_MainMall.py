"""Assemble Main Mall v055 from v054."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v054.blend"
TARGET = BASE / "Blender/UBC_Phase2_v055.blend"
OUT = BASE / "Documentation/Previews/v055"
STORE = BASE / "Exports/Central/v055"
ARCHIVE = "469 | Survey · Main Mall before v055"
STUDIES = (
    ("WestFarmMall","WestStudies_Farm",("WestFarmCourt","WestFarmLane")),
    ("GatewayDetailMall","UniversityStudies_GatewayDetail",("GatewayDetailEntry","GatewayDetailCourt")),
    ("LibraryReturn","NorthArts_Library",("LibraryReturnNorth","LibraryReturnEast")),
    ("EarthLaneMall","ScienceStudies_EarthLane",("EarthWest","EarthSouth")),
    ("RoofDetail","EastEngineering_RoofDetail",("LaboratoryLane","PowerStreet")),
    ("BirneyEdgesMall","ThunderbirdHomes_Birney",("LaureatesSouth","LowRiseGarden","BirneyEdge")),
    ("OldBarnInfillMall","RecreationStudies_OldBarnInfill",("BarnApproach","BarnCourt")),
    ("MainMallWalk","StreetStudies_MainMall",("MainMallRoad","MainMallCrossing")),
    ("MainMallGardens","LandscapeStudies_MainMall",("MainMallCanopy","MainMallLawn")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = ()
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("CEML","CEC","LAR1","LAR2","OBCC","IBLC","ESB","GWHB","BARN",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v055",key="mainmall_views",
             title="UBC Vancouver | Main Mall",document="Documentation/MainMall.md")


if __name__ == "__main__":
    run()
