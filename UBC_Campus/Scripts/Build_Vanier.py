"""Assemble Vanier v034 from v033."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v033.blend"
TARGET = BASE / "Blender/UBC_Phase2_v034.blend"
OUT = BASE / "Documentation/Previews/v034"
STORE = BASE / "Exports/Central/v034"
ARCHIVE = "259 | Survey · Vanier before v034"
STUDIES = (
    ("SitkaMall","EastEngineering_Sitka",("SitkaWest","SitkaNorth")),
    ("AuditoriumAnnexMall","WestStudies_Annex",("WMAXWest","WMAXSouth","WMAXCourt")),
    ("WesbrookHomeMall","ThunderbirdHomes_Wesbrook",("WesbrookTower","WesbrookRow","SageTower","SageLane")),
    ("BusIslandMall","UniversityStudies_BusIsland",("IslandWest","IslandEast")),
    ("VanierSouth","NorthArts_VanierSouth",("MawdsleyFront","KootenayFront")),
    ("FuelMall","ScienceStudies_Fuel",("FuelFront","FuelLane")),
    ("GageTowersMall","RecreationStudies_GageTowers",("GageEast","GageNorth","GageSouth")),
    ("VanierWalk","StreetStudies_Vanier",("VanierCrossing","VanierDrive")),
    ("VanierGardens","LandscapeStudies_Vanier",("VanierCourts","VanierLawn","VanierNet")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("SITK","VBL10112"),("WMAX","VBL10283"),("WSB1","VBL10184"),("WSB2","VBL10076"),
    ("SAG1","VBL10187"),("SAG2","VBL10188"),("VNR04","VBL10267"),("VNR05","VBL10268"),
    ("VNR08","VBL10270"),("VNR10","VBL10358"),("VNR11","VBL10365"),("VNR13","VBL10369"),
    ("NRC","VBL10243"),("WGR4","VBL10393"),("WGR5","VBL10394"),("WGR6","VBL10395"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v034",key="vanier_views",
             title="UBC Vancouver | Vanier",document="Documentation/Vanier.md")


if __name__ == "__main__":
    run()
