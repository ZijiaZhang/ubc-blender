"""Assemble McCrae v052 from v051."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v051.blend"
TARGET = BASE / "Blender/UBC_Phase2_v052.blend"
OUT = BASE / "Documentation/Previews/v052"
STORE = BASE / "Exports/Central/v052"
ARCHIVE = "439 | Survey · McCrae before v052"
STUDIES = (
    ("AngusCourtMall","WestStudies_Angus",("AngusCourt","AngusLane")),
    ("BelkinReturn","NorthArts_Belkin",("BelkinRear","LasserreRear")),
    ("DempsterMall","EastEngineering_Dempster",("DempsterWest","DempsterLink")),
    ("MagnoliaMall","ThunderbirdHomes_Magnolia",("PineHouse","MagnoliaHouse","MagnoliaLane")),
    ("GeorgiaOakMall","UniversityStudies_GeorgiaOak",("GeorgiaOakEntry","GeorgiaOakCourt")),
    ("CampusStoresMall","ScienceStudies_CampusStores",("CampusStoresFront","CampusStoresWest")),
    ("EnvironmentalNorthMall","RecreationStudies_EnvironmentalNorth",("EnvironmentalNorth","EnvironmentalEdge")),
    ("McCraeWalk","StreetStudies_McCrae",("McCraeRoad","McCraeCrossing")),
    ("McCraeGardens","LandscapeStudies_McCrae",("McCraePath","McCraePond")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("DMP","VBL10363"),("PINE","VBL10321"),("MAGN","VBL10191"),("GEOP","VBL10247"),("OAKR","VBL10255"),
    ("TRF24","VBL10053"),("TRF25","VBL10056"),("TRF26","VBL10057"),("TRF28","VBL10059"),("ENV6","VBL10413"),("ENV7","VBL10019"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("BART","LASR","ANGU",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v052",key="mccrae_views",
             title="UBC Vancouver | McCrae",document="Documentation/McCrae.md")


if __name__ == "__main__":
    run()
