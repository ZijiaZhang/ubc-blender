"""Assemble Crossings v063 from v062."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v062.blend"
TARGET = BASE / "Blender/UBC_Phase2_v063.blend"
OUT = BASE / "Documentation/Previews/v063"
STORE = BASE / "Exports/Central/v063"
ARCHIVE = "549 | Survey · Crossings before v063"
STUDIES = (
    ("SingTaoCrossing","NorthArts_SingTaoReturn",("SingTaoWest","SingTaoRamp")),
    ("OsborneArrivalMall","RecreationStudies_OsborneArrival",("OsborneCourt","OsborneArch")),
    ("WestParkadeLinks","WestStudies_ParkadeLinks",("ParkadeWestLink","ParkadeNorthLink")),
    ("CunninghamDetailMall","UniversityStudies_CunninghamDetail",("CunninghamDetailEntry","CunninghamDetailCourt")),
    ("LaneArcadeMall","ThunderbirdHomes_Arcade",("TapestryBridge","TapestryStore","MbaCafe")),
    ("ClinicalLink","EastEngineering_ClinicalLink",("NeuronGallery","HospitalLoop")),
    ("DentalWalkMall","ScienceStudies_DentalWalk",("DentalWalk","DentalLink")),
    ("ParkwayWalk","StreetStudies_Parkway",("ParkwayRoad","ParkwayCrossing")),
    ("IonaGardens","LandscapeStudies_Crossings",("IonaGreen","AndrewsPark")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("STAO","OSB1","OSB2","PARW","CUNN","TAP1","TAP2","MBAH","CBH","MCDN","FRDM",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v063",key="crossings_views",
             title="UBC Vancouver | Crossings",document="Documentation/Crossings.md")


if __name__ == "__main__":
    run()
