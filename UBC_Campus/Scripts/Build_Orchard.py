"""Assemble Orchard v049 from v048. EXH1 and EXH2 were surveyed as construction."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v048.blend"
TARGET = BASE / "Blender/UBC_Phase2_v049.blend"
OUT = BASE / "Documentation/Previews/v049"
STORE = BASE / "Exports/Central/v049"
ARCHIVE = "409 | Survey · Orchard before v049"
STUDIES = (
    ("OsoyoosEast","EastEngineering_OsoyoosEast",("OsoyoosCurve","OsoyoosEastCorner","SandpiperStreet")),
    ("OrchardWestMall","WestStudies_Orchard",("OrchardWest","OrchardSouth","OrchardNorth")),
    ("ExeterMall","ThunderbirdHomes_Exeter",("ExeterTower","ExeterLane","ExeterCourt")),
    ("WebberMall","UniversityStudies_Webber",("WebberEntry","WebberCourt")),
    ("KlinckHall","NorthArts_Klinck",("KlinckFront","KlinckCourt")),
    ("NorthLabsMall","ScienceStudies_NorthLabs",("NorthLabsFront","NorthLabsWest")),
    ("RecoveryYardMall","RecreationStudies_RecoveryYard",("CompostExterior","RecoveryExterior")),
    ("OrchardWalk","StreetStudies_Orchard",("OrchardRoad","OrchardCrossing")),
    ("OrchardGardens","LandscapeStudies_Orchard",("OrchardStairs","OrchardGreen")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CCS3","VBL10274"),("CCS4","VBL10275"),("CCS5","VBL10276"),("ORCH","VBL10013"),("EXH1","VBL10451"),("EXH2","VBL10452"),("WEBH","VBL10171"),
    ("LSK","VBL10252"),("TRF11","VBL10033"),("TRF12","VBL10061"),("COMP","VBL10364"),("MARF","VBL10203"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("EXH1","EXH2"))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v049",key="orchard_views",
             title="UBC Vancouver | Orchard",document="Documentation/Orchard.md")


if __name__ == "__main__":
    run()
