"""Assemble Wesbrook East v036 from v035."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v035.blend"
TARGET = BASE / "Blender/UBC_Phase2_v036.blend"
OUT = BASE / "Documentation/Previews/v036"
STORE = BASE / "Exports/Central/v036"
ARCHIVE = "279 | Survey · Wesbrook East before v036"
STUDIES = (
    ("HydrogenPlaza","EastEngineering_Hub",("HubCanopy","HubWest")),
    ("ChoiMall","WestStudies_Choi",("ChoiWest","ChoiSouth","ChoiCourt")),
    ("BinningMall","ThunderbirdHomes_Binning",("BinningTower","BinningRow","IvyTower","IvyCourt")),
    ("HillelMall","UniversityStudies_Hillel",("HillelEntry","HillelLane")),
    ("IonaHall","NorthArts_Iona",("IonaFront","IonaSouth")),
    ("ArchiveMall","ScienceStudies_Archive",("ArchiveWest","ArchiveSouth")),
    ("SaltwaterSouthMall","RecreationStudies_SaltwaterSouth",("SaltwaterOrca","SaltwaterSturgeon")),
    ("RossDrive","StreetStudies_Ross",("RossCrossing","RossApproach")),
    ("WesbrookGardens","LandscapeStudies_Wesbrook",("WesbrookSlide","WetlandWalk","WesbrookClimb")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CHOI","VBL10338"),("BINH","VBL10210"),("BINT","VBL10299"),("IVYH","VBL10265"),
    ("IVYT","VBL10264"),("IVYM","VBL10457"),("HILL","VBL10361"),("IONA","VBL10292"),
    ("PARC","VBL10351"),("QLCN","VBL10381"),("QTYN","VBL10378"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v036",key="wesbrookeast_views",
             title="UBC Vancouver | Wesbrook East",document="Documentation/WesbrookEast.md")


if __name__ == "__main__":
    run()
