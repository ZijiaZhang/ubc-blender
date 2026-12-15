"""Assemble Gateways v056 from v055."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v055.blend"
TARGET = BASE / "Blender/UBC_Phase2_v056.blend"
OUT = BASE / "Documentation/Previews/v056"
STORE = BASE / "Exports/Central/v056"
ARCHIVE = "479 | Survey · Gateways before v056"
STUDIES = (
    ("CampusLink","EastEngineering_CampusLink",("CivilCorner","BridgeLane")),
    ("ThunderbirdEntriesMall","ThunderbirdHomes_Entries",("SelkirkCourt","ThunderbirdCourt","MonasheeLane")),
    ("ScarfeDetailMall","UniversityStudies_ScarfeDetail",("ScarfeDetailEntry","ScarfeDetailCourt")),
    ("KoernerReturn","NorthArts_Koerner",("KoernerReturnSouth","KoernerReturnNorth")),
    ("BeatyGardenMall","ScienceStudies_BeatyGarden",("BeatyRoof","BeatyCourt")),
    ("MarineEntryMall","RecreationStudies_MarineEntry",("MarineEntry","MarineArrival")),
    ("UniversityWestWalk","StreetStudies_UniversityWest",("UniversityWestRoad","UniversityWestCrossing")),
    ("MacMillanCourtMall","WestStudies_MacMillanCourt",("MacMillanSouthCourt","MacMillanGarden")),
    ("GatewaysGardens","LandscapeStudies_Gateways",("GatewaysWalk","GatewaysGreen")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("CEME","BRIM","EDC","THR1","THR2","THR3","THR4","THR5","SCRF","KLIB","BETY","AERL","MAR1","MCML",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v056",key="gateways_views",
             title="UBC Vancouver | Gateways",document="Documentation/Gateways.md")


if __name__ == "__main__":
    run()
