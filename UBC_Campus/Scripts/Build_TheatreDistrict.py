"""Assemble Theatre District v048 from v047. LMPF is a planned addition."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v047.blend"
TARGET = BASE / "Blender/UBC_Phase2_v048.blend"
OUT = BASE / "Documentation/Previews/v048"
STORE = BASE / "Exports/Central/v048"
ARCHIVE = "399 | Survey · Theatre District before v048"
STUDIES = (
    ("AcadiaStreet","EastEngineering_AcadiaStreet",("AcadiaRoadNorth","SalalCorner")),
    ("FireHallMall","WestStudies_FireHall",("FireHallSouth","FireHallNorth")),
    ("SailMall","ThunderbirdHomes_Sail",("SailEast","SailWest","SailGarden")),
    ("WesbrookServiceMall","UniversityStudies_WesbrookService",("WesbrookServiceEntry","WesbrookServiceCourt")),
    ("SomersetStudio","NorthArts_Somerset",("SomersetFront","BinningFront")),
    ("CampusOfficesMall","ScienceStudies_CampusOffices",("CampusOfficesFront","CampusOfficesWest")),
    ("StagingCentreMall","RecreationStudies_StagingCentre",("StagingNorth","StagingEast")),
    ("TheatreWalk","StreetStudies_Theatre",("TheatreRoad","TheatreCrossing")),
    ("TheatreGardens","LandscapeStudies_Theatre",("StudioCourt","StudioGreen")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CCS1","VBL10272"),("CCS2","VBL10273"),("LMPF","VBL10139"),("SAL1","VBL10172"),("SAL2","VBL10390"),("TELS","VBL10179"),("PSAB","VBL10046"),
    ("DSOM","VBL10130"),("BINN","VBL10134"),("TRF05","VBL10027"),("TRF06","VBL10028"),("TRF08","VBL10030"),("SERC","VBL10123"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("LMPF",))
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v048",key="theatredistrict_views",
             title="UBC Vancouver | Theatre District",document="Documentation/TheatreDistrict.md")


if __name__ == "__main__":
    run()
