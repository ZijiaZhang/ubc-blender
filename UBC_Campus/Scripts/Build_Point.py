"""Assemble Point v032 from v031."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v031.blend"
TARGET = BASE / "Blender/UBC_Phase2_v032.blend"
OUT = BASE / "Documentation/Previews/v032"
STORE = BASE / "Exports/Central/v032"
ARCHIVE = "239 | Survey · Point before v032"
STUDIES = (
    ("ThunderbirdGarage","EastEngineering_Thunderbird",("GarageNorth","GarageSouth","GarageEast","SubstationWest")),
    ("GeographyMall","WestStudies_Geography",("GeographyRoad","GeographyWest","GeographyCourt")),
    ("TennisLaneMall","ThunderbirdHomes_Tennis",("TennisLane","FairviewPlace","YaltaEast","YaltaWest")),
    ("TransitMall","UniversityStudies_Exchange",("TransitBus","TransitPlaza")),
    ("VanierCommons","NorthArts_Vanier",("VanierFront","VanierDining")),
    ("FericMall","ScienceStudies_Feric",("FericFront","FericLane")),
    ("GreenCollegeMall","RecreationStudies_GreenCollege",("GreenNorth","GreenSouth")),
    ("WestEdge","StreetStudies_WestEdge",("WestEdgeWalk","WestEdgeCrossing")),
    ("CollegeGardens","LandscapeStudies_College",("GreenPerimeter","CecilGardens")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("PART","VBL10113"),("MSUB","VBL10192"),("GEOG","VBL10411"),("APR3","VBL10437"),
    ("APR5","VBL10436"),("APR6","VBL10438"),("TRAN","VBL10354"),("FERC","VBL10020"),
    ("GRN1","VBL10194"),("GRN2","VBL10434"),("GRN3","VBL10415"),("VNR03","VBL10108"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v032",key="point_views",
             title="UBC Vancouver | Point",document="Documentation/Point.md")


if __name__ == "__main__":
    run()
