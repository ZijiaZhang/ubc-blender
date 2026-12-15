"""Assemble Connections v060 from v059."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v059.blend"
TARGET = BASE / "Blender/UBC_Phase2_v060.blend"
OUT = BASE / "Documentation/Previews/v060"
STORE = BASE / "Exports/Central/v060"
ARCHIVE = "519 | Survey · Connections before v060"
STUDIES = (
    ("ResidentialDetail","EastEngineering_ResidentialDetail",("SitkaEdge","FraserCorner","TriumfPorch")),
    ("HospiceWalkMall","ThunderbirdHomes_HospiceWalk",("HospiceGarden","HospiceCourtWalk","HospiceArrival")),
    ("NestDetailMall","UniversityStudies_NestDetail",("NestDetailEntry","NestDetailCourt")),
    ("MuseumReturn","NorthArts_MuseumReturn",("MuseumCourt","MuseumCreek")),
    ("ResearchWalkMall","ScienceStudies_ResearchWalk",("ResearchWalk","ResearchLink")),
    ("ArenaArrivalMall","RecreationStudies_ArenaArrival",("ArenaPorch","ArenaRise")),
    ("EastCoreWalk","StreetStudies_EastCore",("EastCoreRoad","EastCoreCrossing")),
    ("WestLaneMall","WestStudies_WestLane",("WestLaneSteps","WestLaneGardens")),
    ("ConnectionGardens","LandscapeStudies_Connections",("ConnectionsGreen","ConnectionsWalk")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("SITK","FRAS","TRFH","STJN","NEST","MOA","BRC","SPPH","FBIC","THUN","WMAX","AUDX",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v060",key="connections_views",
             title="UBC Vancouver | Connections",document="Documentation/Connections.md")


if __name__ == "__main__":
    run()
