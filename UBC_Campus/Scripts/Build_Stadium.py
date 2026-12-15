"""Build v026 from v025. Crescent terrain and turf stream separately.

LowerPodiumMall (LMPP) is a planned construction visualization only.
"""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v025.blend"
TARGET = BASE / "Blender/UBC_Phase2_v026.blend"
OUT = BASE / "Documentation/Previews/v026"
STORE = BASE / "Exports/Central/v026"
ARCHIVE = "179 | Survey · Stadium before v026"
STUDIES = (
    ("TechnologyMall","EastEngineering_Technology",("TechnologyWest","TechnologyNorth","TechnologySouth")),
    ("LowerPodiumMall","WestStudies_LowerPodium",("LowerPodiumNorth","LowerPodiumLane")),
    ("LegacyMall","ThunderbirdHomes_Legacy",("JourneyDrive","JourneyPark","LegacyPorch","WestchesterMall","WestchesterNorth")),
    ("FocalMall","UniversityStudies_Focal",("FocalBoulevard","FocalWest","FocalField")),
    ("ChanCentre","NorthArts_Chan",("ChanFront","ChanWest")),
    ("MedicalMall","ScienceStudies_Medical",("MedicalFront","MedicalEast")),
    ("StadiumMall","RecreationStudies_Stadium",("StadiumWest","StadiumField")),
    ("LowerAgricultural","StreetStudies_Lower",("LowerCrossing","PonderosaWalk")),
    ("StadiumGround","LandscapeStudies_Stadium",("UpperPlaza","RoundLawn","StadiumIsland")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("TEF3","VBL10346"),("LMPP","VBL10469"),("LGCY","VBL10160"),("JOUR","VBL10225"),
    ("WSTR","VBL10220"),("FOCL","VBL10232"),("CHAN","VBL10282"),("MEDC","VBL10094"),
    ("STAD","VBL10214"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("LMPP","STAD"))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v026",key="stadium_views",
             title="UBC Vancouver | Thunderbird Stadium and Crescent Road",document="Documentation/Stadium.md")


if __name__ == "__main__":
    run()
