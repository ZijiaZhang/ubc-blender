"""Build v027 from v026. LowerBarsMall depicts the planned LMP1 and LMP3."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v026.blend"
TARGET = BASE / "Blender/UBC_Phase2_v027.blend"
OUT = BASE / "Documentation/Previews/v027"
STORE = BASE / "Exports/Central/v027"
ARCHIVE = "189 | Survey · Thunderbird fields before v027"
STUDIES = (
    ("EnergyMall","EastEngineering_Energy",("EnergyNorth","EnergyWest","EnergyEast")),
    ("LowerBarsMall","WestStudies_LowerBars",("LowerUniversity","LowerPatio","LowerSouth","LowerPortal")),
    ("PromontoryMall","ThunderbirdHomes_Promontory",("SommersetGate","SommersetDrive","PromontoryEntry","PromontoryTower")),
    ("CentralBlvd","UniversityStudies_Central",("CentralPlaza","CentralBoulevard","CentralLane")),
    ("AllardHall","NorthArts_Allard",("AllardFront","AllardCourt")),
    ("FriedmanMall","ScienceStudies_Friedman",("FriedmanNorth","FriedmanSouth")),
    ("FootballMall","RecreationStudies_Football",("FootballEntry","FootballField")),
    ("PavilionMall","RecreationStudies_Pavilion",("PavilionEast",)),
    ("StadiumDriveway","StreetStudies_Stadium",("StadiumGate","StadiumDrive")),
    ("FieldEdges","LandscapeStudies_Fields",("WoodsTouchline","WoodsStand","PavilionPath","FootballGarden")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CEC","VBL10339"),("LMP1","VBL10468"),("LMP3","VBL10467"),("PROM","VBL10149"),
    ("SOMS","VBL10147"),("CNTL","VBL10356"),("ALRD","VBL10104"),("FRDM","VBL10120"),
    ("FOOT","VBL10246"),("RUGB","VBL10055"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("LMP1","LMP3"))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v027",key="thunderbird_fields_views",
             title="UBC Vancouver | Thunderbird fields",document="Documentation/ThunderbirdFields.md")


if __name__ == "__main__":
    run()
