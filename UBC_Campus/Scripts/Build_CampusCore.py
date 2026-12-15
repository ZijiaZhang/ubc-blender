"""Assemble Campus Core v057 from v056."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v056.blend"
TARGET = BASE / "Blender/UBC_Phase2_v057.blend"
OUT = BASE / "Documentation/Previews/v057"
STORE = BASE / "Exports/Central/v057"
ARCHIVE = "489 | Survey · Campus Core before v057"
STUDIES = (
    ("LabStreet","EastEngineering_LabStreet",("ChemicalYard","TechnologyWalk")),
    ("AcadiaStepsMall","ThunderbirdHomes_Steps",("AcadiaApproach","AcadiaLobby","AcadiaSteps")),
    ("PhysicsDetailMall","UniversityStudies_PhysicsDetail",("PhysicsDetailEntry","PhysicsDetailCourt")),
    ("GardenThreshold","NorthArts_Threshold",("DialogueApproach","ClockApproach")),
    ("StormGardenMall","ScienceStudies_StormGarden",("ScienceRain","ChemistryRain")),
    ("NorthArrivalMall","RecreationStudies_NorthArrival",("NorthPorch","NorthScreen")),
    ("LibraryWalkwayWalk","StreetStudies_LibraryWalkway",("LibraryWalkwayRoad","LibraryWalkwayCrossing")),
    ("CIRSGardenMall","WestStudies_CIRSGarden",("CIRSGarden","CIRSStorefront")),
    ("CoreGardens","LandscapeStudies_CampusCore",("CoreGreen","CoreCanopy")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("CHBE","TEF3","ACOM","APRH","CHPH","IRSC","CLCK","CHEM","RCN","CIRS",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v057",key="campuscore_views",
             title="UBC Vancouver | Campus Core",document="Documentation/CampusCore.md")


if __name__ == "__main__":
    run()
