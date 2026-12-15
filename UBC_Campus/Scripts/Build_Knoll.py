"""Build v022 from v021. --production saves and exports in one Blender session.

EastTerrain has its own source in v021. This group contains the new playable
exteriors only, and leaves every earlier terrain resource intact.
"""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v021.blend"
TARGET = BASE / "Blender/UBC_Phase2_v022.blend"
OUT = BASE / "Documentation/Previews/v022"
STORE = BASE / "Exports/Central/v022"
ARCHIVE = "139 | Survey · Knoll before v022"
STUDIES = (
    ("LaboratoryMall","EastEngineering_Laboratories",("LaboratoryNorth","LaboratoryEast","LaboratorySouth")),
    ("SwingMall","WestStudies_Swing",("SwingEntrance","SwingSouth")),
    ("GreenwayMall","ThunderbirdHomes_Greenway",("HawthornGreen","GreenTerraces","EaglesBridge","ReflectionsMall")),
    ("NestMall","UniversityStudies_Nest",("NestCommons","NestArrival","NestRoof")),
    ("HealthMall","ScienceStudies_Health",("PublicHealth","FoodInnovation")),
    ("TennisMall","RecreationStudies_Tennis",("TennisWest","TennisCourt")),
    ("CommonsNorth","StreetStudies_Knoll",("KnollWalk","CommonsCourt","CommonsAbove")),
    ("KnollGarden","LandscapeStudies_Nest",("RoofPlots","KnollTerrace")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CEML","VBL10330"),("SWNG","VBL10304"),("HAWT","VBL10144"),("REFL","VBL10148"),
    ("NEST","VBL10407"),("SPPH","VBL10107"),("FBIC","VBL10448"),("TENN","VBL10090"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v022",key="knoll_views",
             title="UBC Vancouver | Main Mall · The Knoll",document="Documentation/Knoll.md")


if __name__ == "__main__":
    run()
