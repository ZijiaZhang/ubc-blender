"""Assemble Portals v065 from v064."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v064.blend"
TARGET = BASE / "Blender/UBC_Phase2_v065.blend"
OUT = BASE / "Documentation/Previews/v065"
STORE = BASE / "Exports/Central/v065"
ARCHIVE = "569 | Survey · Portals before v065"
STUDIES = (
    ("MusicSteps","NorthArts_MusicReturn",("MusicStepsSouth","MusicSidePortal")),
    ("WesbrookArrivalMall","RecreationStudies_WesbrookArrival",("WesbrookCanopy","WesbrookCourt")),
    ("KennyPortals","WestStudies_KennyPortals",("KennyGate","KennyDeck")),
    ("CentralDetailMall","UniversityStudies_CentralDetail",("CentralDetailEntry","CentralDetailCourt")),
    ("ThresholdsMall","ThunderbirdHomes_Thresholds",("EvolveThreshold","PineThreshold","CypressThreshold")),
    ("ScienceEdge","EastEngineering_ScienceEdge",("DempsterNorth","PaperApproach")),
    ("PavilionWayMall","ScienceStudies_PavilionWay",("PavilionWay","PavilionGate")),
    ("ThunderbirdGateWalk","StreetStudies_ThunderbirdGate",("ThunderbirdGateRoad","ThunderbirdGateCrossing")),
    ("AlpineGardens","LandscapeStudies_Portals",("AlpinePool","GardenPool")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("MUSC","WCOM","KENN","CNTL","EVLV","PINE","CYPR","DMP","PAPC","KPAV",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v065",key="portals_views",
             title="UBC Vancouver | Portals",document="Documentation/Portals.md")


if __name__ == "__main__":
    run()
