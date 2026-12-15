"""Assemble Rose Garden v047 from v046. Keep PARR and RSCU. LMP5 and LMP6 are planned."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v046.blend"
TARGET = BASE / "Blender/UBC_Phase2_v047.blend"
OUT = BASE / "Documentation/Previews/v047"
STORE = BASE / "Exports/Central/v047"
ARCHIVE = "389 | Survey · Rose Garden before v047"
STUDIES = (
    ("RevelstokeMall","EastEngineering_Revelstoke",("SalmoStreet","RevelstokeWest","RevelstokeNorth")),
    ("LowerNorthMall","WestStudies_LowerNorth",("LowerFive","LowerSix")),
    ("NobelParkMall","ThunderbirdHomes_NobelPark",("NobelTower","NobelHomes","NobelGate")),
    ("HamptonHomesMall","UniversityStudies_HamptonHomes",("HamptonHomesEntry","HamptonHomesCourt")),
    ("RosePark","NorthArts_Rose",("RoseParkFront","TimeMachineFront")),
    ("CampusAnnexMall","ScienceStudies_CampusAnnex",("CampusAnnexFront","CampusAnnexWest")),
    ("SouthWarehouseMall","RecreationStudies_SouthWarehouse",("WarehouseStreet","WarehouseSide")),
    ("FlagpoleWalk","StreetStudies_Flagpole",("FlagpoleRoad","FlagpoleCrossing")),
    ("RoseGardens","LandscapeStudies_Rose",("RoseArbour","RoseVista")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("MCC1","VBL10372"),("MCC2","VBL10373"),("MCC3","VBL10375"),("LMP5","VBL10463"),("LMP6","VBL10465"),("REN1","VBL10353"),("REN2","VBL10352"),
    ("CHAT","VBL10254"),("PEMB","VBL10205"),("TRF03","VBL10023"),("TRF04","VBL10026"),("SCWH","VBL10077"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("LMP5","LMP6"))
VISUALS = ()
UPDATES = ("PARR","RSCU",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v047",key="rosegarden_views",
             title="UBC Vancouver | Rose Garden",document="Documentation/RoseGarden.md")


if __name__ == "__main__":
    run()
