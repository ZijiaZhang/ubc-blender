"""Build v029 from v028 with the Acadia Park court and Botanical Garden."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v028.blend"
TARGET = BASE / "Blender/UBC_Phase2_v029.blend"
OUT = BASE / "Documentation/Previews/v029"
STORE = BASE / "Exports/Central/v029"
ARCHIVE = "209 | Survey · Acadia before v029"
STUDIES = (
    ("PharmacyMall","EastEngineering_Pharmacy",("PharmacyNorth","PharmacyEast","PharmacySouth","PharmacyWest")),
    ("ArbutusMall","WestStudies_Arbutus",("ArbutusWestMall","ArbutusCourt","ArbutusLower")),
    ("HospiceMall","ThunderbirdHomes_Hospice",("HospiceCourt","HospiceRoad","ScholarsRetreat","GardenPavilion","AlpineHouse")),
    ("GatewayMall","UniversityStudies_Gateway",("GatewayPlaza","GatewayEast","GatewayWest")),
    ("LifeSciencesMall","ScienceStudies_Life",("LifeAtrium","SciencesEast")),
    ("SquashMall","RecreationStudies_Squash",("SquashGate","CoachGate")),
    ("AcadiaRoad","StreetStudies_Acadia",("AcadiaCrossing","AcadiaDrive")),
    ("AcadiaGreen","LandscapeStudies_Acadia",("AcadiaPlay","AcadiaWalk","AcadiaMaples")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("PHRM","VBL10110"),("PCW","VBL10310"),("STJN","VBL10156"),("BOT4","VBL10003"),
    ("BOT5","VBL10004"),("BOT6","VBL10005"),("BOT8","VBL10431"),("GWHB","VBL10442"),
    ("LSC","VBL10111"),("CGSQ","VBL10418"),("CGPC","VBL10341"),
)
# The alpine house is a solid in the survey, with no earlier CampusSkin.
ENVELOPES = tuple(code for code,_ in MASSES if code!="BOT8")
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v029",key="acadia_views",
             title="UBC Vancouver | Acadia Park",document="Documentation/Acadia.md")


if __name__ == "__main__":
    run()
