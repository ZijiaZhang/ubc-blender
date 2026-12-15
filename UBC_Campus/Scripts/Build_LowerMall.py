"""Assemble Lower Mall v046 from v045. LMP4 is a development study."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v045.blend"
TARGET = BASE / "Blender/UBC_Phase2_v046.blend"
OUT = BASE / "Documentation/Previews/v046"
STORE = BASE / "Exports/Central/v046"
ARCHIVE = "379 | Survey · Lower Mall before v046"
STUDIES = (
    ("BerwickMall","EastEngineering_Berwick",("BerwickWest","BerwickCorner")),
    ("LowerFourMall","WestStudies_LowerFour",("LowerFourWest","LowerFourCourt")),
    ("ProdigyMall","ThunderbirdHomes_Prodigy",("ProdigyGray","ProdigyRoss","ProdigyCourt")),
    ("SpiritParkMall","UniversityStudies_SpiritPark",("SpiritParkEntry","SpiritParkCourt")),
    ("UniversityCentre","NorthArts_University",("UniversityCentreFront","UniversityCentreWest")),
    ("AerialWingMall","ScienceStudies_AerialWing",("AerialWingFront","AerialWingWest")),
    ("OperationsNurseryMall","RecreationStudies_OperationsNursery",("NurserySouth","NurseryEast")),
    ("LowerMallWalk","StreetStudies_LowerMall",("LowerMallRoad","LowerMallCrossing")),
    ("LowerGardens","LandscapeStudies_Lower",("LowerGrove","LowerLinearPark")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("BERW","VBL10155"),("LMP4","VBL10464"),("PRD1","VBL10349"),("PRD2","VBL10336"),("SPPA","VBL10074"),
    ("UCEN","VBL10093"),("TRF01","VBL10025"),("BONR","VBL10337"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("LMP4",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v046",key="lowermall_views",
             title="UBC Vancouver | Lower Mall",document="Documentation/LowerMall.md")


if __name__ == "__main__":
    run()
