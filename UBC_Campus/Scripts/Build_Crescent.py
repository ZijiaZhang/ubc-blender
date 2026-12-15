"""Build the v028 Crescent Road and northern academic increment from v027."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v027.blend"
TARGET = BASE / "Blender/UBC_Phase2_v028.blend"
OUT = BASE / "Documentation/Previews/v028"
STORE = BASE / "Exports/Central/v028"
ARCHIVE = "199 | Survey · Crescent before v028"
STUDIES = (
    ("PurdyMall","EastEngineering_Purdy",("PurdyWest","PurdySouth","PurdyNorth")),
    ("AudainMall","WestStudies_Audain",("AudainUniversity","AudainWest","AudainSouth")),
    ("FieldStudiosMall","ThunderbirdHomes_Field",("FieldStudios","FieldGarage","FieldStation")),
    ("StrangwayMall","UniversityStudies_Strangway",("StrangwayWest","StrangwayBoulevard","StrangwayEast")),
    ("ArtsCentre","NorthArts_ArtsCentre",("ArtsCentreFront",)),
    ("DentistryMall","ScienceStudies_MacDonald",("DentistryFront","DentistryLane")),
    ("OsborneMall","RecreationStudies_Osborne",("OsborneOne","OsborneTwo")),
    ("CrescentRoad","StreetStudies_Crescent",("CrescentCurve","CrescentCrossing")),
    ("SomersetGrove","LandscapeStudies_Crescent",("SomersetGlass","FirTrail","ChanService","CrescentPines")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("PPAV","VBL10388"),("PCE","VBL10311"),("TFS","VBL10223"),("PLS1","VBL10433"),
    ("PLS2","VBL10432"),("STRG","VBL10070"),("ARTC","VBL10426"),("MCDN","VBL10366"),
    ("OSB1","VBL10251"),("OSB2","VBL10296"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v028",key="crescent_views",
             title="UBC Vancouver | Crescent Road",document="Documentation/Crescent.md")


if __name__ == "__main__":
    run()
