"""Assemble Village Shops v043 from v042."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v042.blend"
TARGET = BASE / "Blender/UBC_Phase2_v043.blend"
OUT = BASE / "Documentation/Previews/v043"
STORE = BASE / "Exports/Central/v043"
ARCHIVE = "349 | Survey · Village Shops before v043"
STUDIES = (
    ("ThamesMall","EastEngineering_Thames",("ThamesFront","ThamesLane")),
    ("PonderosaPairMall","WestStudies_PonderosaNorth",("PonderosaG","PonderosaF")),
    ("VillageShopsMall","ThunderbirdHomes_Village",("VillageSquare","VillageCorner","ProfessionalCentre")),
    ("GreyMall","UniversityStudies_Grey",("GreyRoad","GreyCourt")),
    ("FolioHall","NorthArts_Folio",("FolioFront","FolioMews")),
    ("BotanicsMall","ScienceStudies_Botanics",("BotanicsFront","BotanicsCourt")),
    ("MarineOneMall","RecreationStudies_MarineOne",("MarineLee","MarineTwo")),
    ("VillageWalk","StreetStudies_Village",("VillageApproach","VillageCrossing")),
    ("SmithGardens","LandscapeStudies_Smith",("SmithPark","SmithBoardwalk")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("THAC1","VBL10417"),("THAC2","VBL10253"),("PONG","VBL10153"),("PONF","VBL10152"),("VSQU","VBL10170"),("WPRO","VBL10166"),("PGRA","VBL10145"),
    ("FOL1","VBL10309"),("FOL2","VBL10316"),("FOL3","VBL10291"),("BON1","VBL10196"),("BON2","VBL10195"),("MAR1","VBL10319"),("MAR2","VBL10317"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v043",key="villageshops_views",
             title="UBC Vancouver | Village Shops",document="Documentation/VillageShops.md")


if __name__ == "__main__":
    run()
