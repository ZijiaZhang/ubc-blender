"""Assemble Wordsworth v050 from v049. ORCC and BCR7 are development studies."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v049.blend"
TARGET = BASE / "Blender/UBC_Phase2_v050.blend"
OUT = BASE / "Documentation/Previews/v050"
STORE = BASE / "Exports/Central/v050"
ARCHIVE = "419 | Survey · Wordsworth before v050"
STUDIES = (
    ("OsoyoosSouth","EastEngineering_OsoyoosSouth",("DiscoveryStreet","LilliputStreet","TillicumStreet")),
    ("ChildcareWestMall","WestStudies_Childcare",("ChildcareWest","ChildcareEast")),
    ("BcrHomesMall","ThunderbirdHomes_Bcr",("BcrTower","BcrCourt","BcrLane")),
    ("WordsworthMall","UniversityStudies_Wordsworth",("WordsworthEntry","WordsworthCourt")),
    ("ThirdSpace","NorthArts_ThirdSpace",("ThirdSpaceFront","ThirdSpaceNorth")),
    ("SouthWorkshopsMall","ScienceStudies_SouthWorkshops",("SouthWorkshopsFront","SouthWorkshopsWest")),
    ("EnvironmentalSouthMall","RecreationStudies_EnvironmentalSouth",("EnvironmentalSlope","EnvironmentalRoad")),
    ("WordsworthWalk","StreetStudies_Wordsworth",("WordsworthRoad","WordsworthCrossing")),
    ("WordsworthGardens","LandscapeStudies_Wordsworth",("WordsworthGreen","WordsworthLane")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CCS6","VBL10140"),("CCS7","VBL10141"),("CCS8","VBL10142"),("ORCC","VBL10458"),("BCR7A","VBL10459"),("BCR7B","VBL10460"),("BCR7C","VBL10461"),
    ("WSW1","VBL10445"),("WSW2","VBL10446"),("THSP","VBL10447"),("TRF13","VBL10034"),("TRF15","VBL10035"),("TRF17","VBL10037"),
    ("ENV1","VBL10401"),("ENV2","VBL10402"),("ENV3","VBL10408"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("ORCC","BCR7A","BCR7B","BCR7C","ENV3"))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v050",key="wordsworth_views",
             title="UBC Vancouver | Wordsworth",document="Documentation/Wordsworth.md")


if __name__ == "__main__":
    run()
