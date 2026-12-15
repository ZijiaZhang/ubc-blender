"""Assemble Research v031 from v030. GATN is a construction study."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v030.blend"
TARGET = BASE / "Blender/UBC_Phase2_v031.blend"
OUT = BASE / "Documentation/Previews/v031"
STORE = BASE / "Exports/Central/v031"
ARCHIVE = "229 | Survey · Research before v031"
STUDIES = (
    ("BrainHealthMall","EastEngineering_Brain",("BrainHealthNorth","BrainHealthEast","BrainHealthWest")),
    ("JackBellMall","WestStudies_JackBell",("JackBellWest","JackBellGarden")),
    ("AcadiaHomeMall","ThunderbirdHomes_Acadia",("AcadiaTower","AcadiaCommons","AcadiaHouse","SopronCourt")),
    ("GatewayNorthMall","UniversityStudies_GatewayNorth",("GatewayNorthEast","GatewayNorthBus")),
    ("AnthropologyHall","NorthArts_Anthropology",("AnthropologyFront",)),
    ("WesbrookServices","ScienceStudies_Wesbrook",("AmbulanceStation","AyoHouse")),
    ("GrahamMall","RecreationStudies_Graham",("GrahamCourt","GrahamHall")),
    ("TorontoRoad","StreetStudies_Toronto",("AcadiaGate","TorontoCrossing")),
    ("CommunityGardens","LandscapeStudies_Community",("WesbrookSpray","WebberPath")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CBH","VBL10103"),("SOWK","VBL10081"),("APRH","VBL10260"),("ACOM","VBL10185"),
    ("ACAH","VBL10308"),("SOPR","VBL10075"),("GATN","VBL10462"),("ANSO","VBL10204"),
    ("AMBS","VBL10186"),("AYOH","VBL10294"),("GRN6","VBL10176"),("GRN7","VBL10189"),("GRN8","VBL10435"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("GATN",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v031",key="research_views",
             title="UBC Vancouver | Research",document="Documentation/Research.md")


if __name__ == "__main__":
    run()
