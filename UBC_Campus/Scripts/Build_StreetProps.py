"""Street View prop clusters. Additive to the existing v070 exterior."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from Build_Commons import BASE, assemble

PREV = BASE / "Blender/UBC_Phase2_v070.blend"
TARGET = BASE / "Blender/UBC_Phase2_v071.blend"
OUT = BASE / "Documentation/Previews/v071"
STORE = BASE / "Exports/Central/v071"
ARCHIVE = "630 | Survey · Public furniture before v071"
STUDIES = (
    ("CommonsTables","LandscapeStudies_CommonsTables",("CommonsPicnic","CommonsBenches")),
    ("CentralPatio","UniversityStudies_CentralPatio",("CentralPatioEast","CentralPatioSouth")),
    ("MercantePatio","WestStudies_MercantePatio",("MercanteTables","MercanteApproach")),
    ("FlagBoard","NorthArts_FlagBoard",("FlagDirectory","FlagCanopy")),
    ("HospitalLaneProps","ScienceStudies_HospitalLane",("HospitalService","HospitalApron")),
    ("CivilBikes","EastEngineering_CivilBikes",("CivilCycles","CivilHedge")),
    ("EastSigns","StreetStudies_EastSigns",("EastLaneBlade","DesignLoading")),
    ("OrchardBikes","ThunderbirdHomes_OrchardBikes",("OrchardDocks","OrchardBikesSide")),
    ("StadiumRacks","RecreationStudies_StadiumRacks",("StadiumCycles","StadiumApron")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = ()
ENVELOPES = ()
VISUALS = ()
UPDATES = ("NEST","CNTL","PCW","PARR","IRC","KPAV","CEME","EDC","ORCH","STAD")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v071",key="streetprops_views",
             title="UBC Vancouver | Street Props",document="Documentation/StreetProps.md")


if __name__ == "__main__":
    run()
