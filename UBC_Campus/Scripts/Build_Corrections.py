"""Assemble Corrections v067 from v066. Replace the Buchanan backing and selected v051 and v026 meshes after their source-dependent studies."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v066.blend"
TARGET = BASE / "Blender/UBC_Phase2_v067.blend"
OUT = BASE / "Documentation/Previews/v067"
STORE = BASE / "Exports/Central/v067"
ARCHIVE = "589 | Survey · Corrections before v067"
STUDIES = (
    ("BuchananRoof","NorthArts_BuchananRoof",("BuchananDSouth","BuchananDNorth")),
    ("StadiumLinkMall","RecreationStudies_StadiumLink",("StadiumLinkNorth","StadiumLinkSouth")),
    ("BuchananLinkWalk","StreetStudies_BuchananLink",("BuchananLinkCourt","BuchananLinkPath")),
    ("PavilionDoorMall","ThunderbirdHomes_PavilionDoor",("PavilionArrival","PavilionSidelight")),
    ("EnergyEntry","EastEngineering_EnergyEntry",("EnergyApproach",)),
    ("LifePlazaMall","UniversityStudies_LifePlaza",("LifePlazaEntry","LifePlazaField")),
    ("HarvestMall","ScienceStudies_Harvest",("HarvestGable","HarvestShed")),
    ("GreenwayPlots","LandscapeStudies_GreenwayPlots",("OakwoodPlots","RossPlots")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("BUCH","VBL10323"),
)
# BUCH was represented by a backdrop study, with no Campus envelope object.
ENVELOPES = ()
VISUALS = (
    "BUCH | Distant bay study",
    "BUCHC | Returns",
    "BUCHC | Casements",
    "BUCHC | Glass",
    "STAD | Raked landings",
)
UPDATES = ("BUCH","STAD","TPR7","CEC","FRM2","LIFE",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v067",key="corrections_views",
             title="UBC Vancouver | Corrections",document="Documentation/Corrections.md")


if __name__ == "__main__":
    run()
