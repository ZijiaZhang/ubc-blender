"""Build v025 from v024. Shore terrain, context and turf stream separately.

LowerTowerMall (LMP2) is a planned construction visualization only.
"""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v024.blend"
TARGET = BASE / "Blender/UBC_Phase2_v025.blend"
OUT = BASE / "Documentation/Previews/v025"
STORE = BASE / "Exports/Central/v025"
ARCHIVE = "169 | Survey · Shore before v025"
STUDIES = (
    ("McGavinMall","EastEngineering_McGavin",("McGavinWest","McGavinLane","RixFront","RixSouth")),
    ("LowerTowerMall","WestStudies_LowerTower",("LowerTowerEast","LowerTowerApproach")),
    ("SouthCourtMall","ThunderbirdHomes_SouthCourt",("DeneNootka","HaidaSteps","SalishEntry","SouthPavilion","SouthHouse")),
    ("CunninghamMall","UniversityStudies_Cunningham",("CunninghamEntry","CunninghamCourt","CunninghamEast")),
    ("InstructionMall","ScienceStudies_Instruction",("InstructionNorth","InstructionSouth")),
    ("SoccerMall","RecreationStudies_Soccer",("SoccerNorth","SoccerGate")),
    ("BaseballMall","RecreationStudies_Baseball",("BaseballNorth",)),
    ("AgriculturalWest","StreetStudies_AgriculturalWest",("AgriculturalWestGate","AgriculturalLane")),
    ("ShoreBeds","LandscapeStudies_Shore",("MapleCourt","MagnoliaPath","SalishGarden")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("GMCG","VBL10043"),("RIX","VBL10129"),("LMP2","VBL10466"),
    ("TPR2","VBL10126"),("TPR6","VBL10002"),("TPR7","VBL10105"),("CUNN","VBL10039"),
    ("IRC","VBL10102"),("NSDC","VBL10091"),("BTC","VBL10237"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code!="LMP2")
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v025",key="shore_views",
             title="UBC Vancouver | West Mall · Shore",document="Documentation/Shore.md")


if __name__ == "__main__":
    run()
