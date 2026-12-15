"""Assemble Promenades v061 from v060."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v060.blend"
TARGET = BASE / "Blender/UBC_Phase2_v061.blend"
OUT = BASE / "Documentation/Previews/v061"
STORE = BASE / "Exports/Central/v061"
ARCHIVE = "529 | Survey · Promenades before v061"
STUDIES = (
    ("BuchananApproach","NorthArts_TowerReturn",("TowerPromenade","TowerSteps")),
    ("MemorialArrivalMall","RecreationStudies_MemorialArrival",("MemorialCanopy","MemorialEave")),
    ("GeographyWalkMall","WestStudies_GeographyWalk",("GeographySteps","GeographyWalk")),
    ("LifeDetailMall","UniversityStudies_LifeDetail",("LifeDetailEntry","LifeDetailCourt")),
    ("WesbrookDoorsMall","ThunderbirdHomes_WesbrookDoors",("SageArrival","WesbrookPorte","SageCourtDusk")),
    ("DesignCourt","EastEngineering_DesignCourt",("CourtLights","EngineeringGreen")),
    ("SmithWalkMall","ScienceStudies_SmithWalk",("SmithWalk","SmithTrees")),
    ("EastSpineWalk","StreetStudies_EastSpine",("EastSpineRoad","EastSpineCrossing")),
    ("TaylorGardens","LandscapeStudies_Promenades",("TaylorWalk","TaylorPark")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("BUTO","MGYM","GEOG","LIFE","WSB1","WSB2","SAG1","SAG2","CEME","EDC","MSL","FNH","OBCC",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v061",key="promenades_views",
             title="UBC Vancouver | Promenades",document="Documentation/Promenades.md")


if __name__ == "__main__":
    run()
