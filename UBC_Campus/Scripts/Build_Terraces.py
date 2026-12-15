"""Assemble Terraces v062 from v061."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v061.blend"
TARGET = BASE / "Blender/UBC_Phase2_v062.blend"
OUT = BASE / "Documentation/Previews/v062"
STORE = BASE / "Exports/Central/v062"
ARCHIVE = "539 | Survey · Terraces before v062"
STUDIES = (
    ("BrockTerrace","NorthArts_BrockReturn",("BrockTerraceFront","BrockEastHall")),
    ("TennisArrivalMall","RecreationStudies_TennisArrival",("TennisPorch","TennisTerrace")),
    ("ChoiTerraceMall","WestStudies_ChoiTerrace",("ChoiTerrace","ChoiSteps")),
    ("WesbrookDetailMall","UniversityStudies_WesbrookDetail",("WesbrookDetailEntry","WesbrookDetailCourt")),
    ("ProdigyEdgesMall","ThunderbirdHomes_ProdigyEdges",("ProdigyFrame","ProdigyRill","SailTerrace")),
    ("HospitalWalk","EastEngineering_HospitalWalk",("PurdyReturn","DetwillerPath")),
    ("MedicalCourtMall","ScienceStudies_MedicalCourt",("MedicalCourt","MedicalSteps")),
    ("MuseumLaneWalk","StreetStudies_MuseumLane",("MuseumLaneRoad","MuseumLaneCrossing")),
    ("HawthornGardens","LandscapeStudies_Terraces",("HawthornPark","EaglesPlay")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("BRCK","TENN","CHOI","WESB","PRD1","PRD2","SAL1","SAL2","PPAV","DPAV","MEDC","WLIB",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v062",key="terraces_views",
             title="UBC Vancouver | Terraces",document="Documentation/Terraces.md")


if __name__ == "__main__":
    run()
