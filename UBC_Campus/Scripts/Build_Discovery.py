"""Assemble Discovery v039 from v038."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v038.blend"
TARGET = BASE / "Blender/UBC_Phase2_v039.blend"
OUT = BASE / "Documentation/Previews/v039"
STORE = BASE / "Exports/Central/v039"
ARCHIVE = "309 | Survey · Discovery before v039"
STUDIES = (
    ("PanhellenicMall","EastEngineering_Panhellenic",("PanhellenicWest","PanhellenicNorth")),
    ("LiuMall","WestStudies_Liu",("LiuWest","LiuEast","LiuRoad")),
    ("XwiApproach","WestStudies_Xwi7xwa",("XwiLanding","XwiStairs","XwiRamp")),
    ("PathwaysMall","ThunderbirdHomes_Pathways",("PathwaysEast","PathwaysWest","KeenleysideLane")),
    ("BrockNorthMall","UniversityStudies_BrockNorth",("BrockNorthRoad","BrockNorthGreen")),
    ("SaintMarks","NorthArts_Marks",("MarksFront","MarksMews")),
    ("ResearchMall","ScienceStudies_Research",("ResearchFront","ResearchCourt")),
    ("ArgyllMall","RecreationStudies_Argyll",("ArgyllWest","ArgyllEast")),
    ("PathwaysWalk","StreetStudies_Pathways",("PathwaysCrossing","PathwaysDrive")),
    ("PathwaysGardens","LandscapeStudies_Pathways",("PathwaysStream","PathwaysTerrace")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("PANH","VBL10313"),("LIU","VBL10177"),("PTHE","VBL10239"),("PTHW","VBL10240"),
    ("KEEN","VBL10040"),("BRCN","VBL10423"),("STMK","VBL10118"),("STMD","VBL10279"),
    ("TRF14","VBL10132"),("ARGW","VBL10298"),("ARGE","VBL10288"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ("Longhouse | Solid walls", "Longhouse | Xwi7xwa plaza",
           "Longhouse | Plaza rails", "Longhouse | Library timbers")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v039",key="discovery_views",
             title="UBC Vancouver | Discovery",document="Documentation/Discovery.md")


if __name__ == "__main__":
    run()
