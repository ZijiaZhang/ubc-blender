"""Assemble Residences v035 from v034."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v034.blend"
TARGET = BASE / "Blender/UBC_Phase2_v035.blend"
OUT = BASE / "Documentation/Previews/v035"
STORE = BASE / "Exports/Central/v035"
ARCHIVE = "269 | Survey · Residences before v035"
STUDIES = (
    ("FraserMall","EastEngineering_Fraser",("FraserWest","FraserSouth")),
    ("AuditoriumMall","WestStudies_Auditorium",("AuditoriumWest","AuditoriumSouth","AuditoriumCourt")),
    ("AcademyMall","ThunderbirdHomes_Academy",("AcademyTower","AcademyLane","ConservatoryTower","ConservatoryLane")),
    ("NorthParkadeMall","UniversityStudies_Parkade",("NorthGarageWest","NorthGarageEast")),
    ("VanierWest","NorthArts_VanierWest",("KoreaFront","MonterreyFront")),
    ("ComparativeMall","ScienceStudies_Comparative",("ComparativeFront","PondShelter")),
    ("GageCourtMall","RecreationStudies_GageCourt",("GageCourt","GageApartments","GageCommons")),
    ("GageRoad","StreetStudies_Gage",("GageCrossing","GageDrive")),
    ("GageGardens","LandscapeStudies_Gage",("GageGarden","GageBoulders","GagePromenade")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("FRAS","VBL10117"),("AUDX","VBL10228"),("ACD1","VBL10183"),("ACD2","VBL10199"),
    ("CSY1","VBL10428"),("CSY2","VBL10427"),("PARN","VBL10234"),("VNR02","VBL10360"),
    ("VNR06","VBL10269"),("VNR12","VBL10367"),("VNRP","VBL10416"),("CCM","VBL10017"),
    ("RESP","VBL10222"),("WGR1","VBL10263"),("WGR2","VBL10301"),("WGR3","VBL10396"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("RESP",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v035",key="residences_views",
             title="UBC Vancouver | Residences",document="Documentation/Residences.md")


if __name__ == "__main__":
    run()
