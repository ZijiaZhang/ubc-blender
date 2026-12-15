"""Assemble Hampton v042 from v041."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v041.blend"
TARGET = BASE / "Blender/UBC_Phase2_v042.blend"
OUT = BASE / "Documentation/Previews/v042"
STORE = BASE / "Exports/Central/v042"
ARCHIVE = "339 | Survey · Hampton before v042"
STUDIES = (
    ("HampsteadMall","EastEngineering_Hampstead",("HampsteadTower","HampsteadLane")),
    ("TheatreFilmMall","WestStudies_Theatre",("TheatreFilmWest","TheatreFilmNorth","TheatreFilmEast")),
    ("MewsMall","ThunderbirdHomes_Mews",("MewsLane","MewsCorner","MbaHouse")),
    ("FairviewTwoMall","UniversityStudies_FairviewTwo",("FairviewTwo","FairviewCourt")),
    ("KoernerHouse","NorthArts_Thea",("TheaFront","TheaCourt")),
    ("FieldHouseMall","ScienceStudies_FieldHouse",("FieldHouseFront","FieldHouseGrove")),
    ("HillSchoolMall","RecreationStudies_HillSchool",("HillSchool","HillCourtyard")),
    ("HamptonWalk","StreetStudies_Hampton",("HamptonCrossing","HamptonDrive")),
    ("HamptonGardens","LandscapeStudies_Hampton",("HamptonPool","HamptonTerrace")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("WHM1","VBL10281"),("WHM2","VBL10398"),("TFPB","VBL10209"),("MEWS","VBL10165"),("MBAH","VBL10403"),("FAR2","VBL10198"),
    ("THEA","VBL10249"),("FRM3","VBL10015"),("FRM4","VBL10009"),("FRM5","VBL10012"),("YURT","VBL10391"),("UHIL","VBL10242"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("YURT",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v042",key="hampton_views",
             title="UBC Vancouver | Hampton",document="Documentation/Hampton.md")


if __name__ == "__main__":
    run()
