"""Assemble Courtyards v058 from v057."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v057.blend"
TARGET = BASE / "Blender/UBC_Phase2_v058.blend"
OUT = BASE / "Documentation/Previews/v058"
STORE = BASE / "Exports/Central/v058"
ARCHIVE = "499 | Survey · Courtyards before v058"
STUDIES = (
    ("CampusCourt","EastEngineering_CampusCourt",("RixReturn","McGavinCourt")),
    ("TotemEntriesMall","ThunderbirdHomes_TotemEntries",("TotemApproach","TotemLane","TotemWalk")),
    ("BookDetailMall","UniversityStudies_BookDetail",("BookDetailEntry","BookDetailCourt")),
    ("AllardReturn","NorthArts_LawReturn",("LawReturnEast","LawReturnWest")),
    ("VolkoffMall","ScienceStudies_Volkoff",("VolkoffWalk","VolkoffWest")),
    ("SrcArrivalMall","RecreationStudies_SrcArrival",("SrcCourt","SrcTerrace")),
    ("StoresWalk","StreetStudies_Stores",("StoresRoad","StoresCrossing")),
    ("ServicesYardMall","WestStudies_ServicesYard",("ServicesYard","ServicesLane")),
    ("CourtyardGardens","LandscapeStudies_Courtyards",("CourtGreen","CourtWalk")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("RIX","GMCG","TPR1","TPR2","TPR6","BOOK","ALRD","HEBB","HENN","SRC","USB","BOSS","FNLH",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v058",key="courtyards_views",
             title="UBC Vancouver | Courtyards",document="Documentation/Courtyards.md")


if __name__ == "__main__":
    run()
