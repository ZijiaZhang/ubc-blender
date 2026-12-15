"""Assemble Carey v038 from v037. CRYC1 is a preconstruction mass without an envelope."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v037.blend"
TARGET = BASE / "Blender/UBC_Phase2_v038.blend"
OUT = BASE / "Documentation/Previews/v038"
STORE = BASE / "Exports/Central/v038"
ARCHIVE = "299 | Survey · Carey before v038"
STUDIES = (
    ("GreenwoodMall","EastEngineering_Greenwood",("GreenwoodNorth","GreenwoodWest")),
    ("InternationalHouseMall","WestStudies_International",("IHouseWest","IHouseEast","IHouseNorth")),
    ("EtonMall","ThunderbirdHomes_Eton",("EtonTower","EtonTownhouses","EtonApartments")),
    ("TallwoodMall","UniversityStudies_Tallwood",("TallwoodNorth","TallwoodEast")),
    ("CareyCentre","NorthArts_Carey",("CareyFront","CareyHallFront","TimothyFront")),
    ("IsacMall","ScienceStudies_Isac",("IsacFront","IsacNorth")),
    ("AxisMall","RecreationStudies_Axis",("AxisEntry","StirlingEntry")),
    ("IonaWalk","StreetStudies_Iona",("IonaDrive","IonaCrossing")),
    ("CareyGardens","LandscapeStudies_Carey",("CareyPath","CareyGrove")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("GRWC","VBL10010"),("INTL","VBL10371"),("ETN1","VBL10135"),("ETN2","VBL10136"),
    ("ETN3","VBL10244"),("BRCE","VBL10212"),("CRYC","VBL10257"),("CRYH","VBL10208"),
    ("CRYC1","VBL10449"),("TMHL","VBL10450"),("TRF09","VBL10031"),("TRF10","VBL10032"),
    ("AXIS","VBL10314"),("STIR","VBL10289"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("CRYC1",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v038",key="carey_views",
             title="UBC Vancouver | Carey",document="Documentation/Carey.md")


if __name__ == "__main__":
    run()
