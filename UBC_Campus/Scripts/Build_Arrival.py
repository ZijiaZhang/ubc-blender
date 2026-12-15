"""Assemble Arrival v059 from v058."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v058.blend"
TARGET = BASE / "Blender/UBC_Phase2_v059.blend"
OUT = BASE / "Documentation/Previews/v059"
STORE = BASE / "Exports/Central/v059"
ARCHIVE = "509 | Survey · Arrival before v059"
STUDIES = (
    ("DeckDetail","EastEngineering_DeckDetail",("SolarCanopy","ThunderbirdEdge")),
    ("WestMallBedsMall","ThunderbirdHomes_WestBeds",("FieldGarden","FieldBeds","StudioYard")),
    ("AlumniDetailMall","UniversityStudies_AlumniDetail",("AlumniDetailEntry","AlumniDetailCourt")),
    ("ChanReturn","NorthArts_ChanReturn",("ChanTerrace","ChanLoading")),
    ("LibraryCourtMall","ScienceStudies_LibraryCourt",("WoodwardWalk","WoodwardCourt")),
    ("AquaticArrivalMall","RecreationStudies_AquaticArrival",("PoolTerrace","PoolLantern")),
    ("AgronomyWalk","StreetStudies_Agronomy",("AgronomyRoad","AgronomyCrossing")),
    ("PonderosaCourtMall","WestStudies_PonderosaCourt",("PonderosaStairs","PonderosaLane")),
    ("ArrivalGardens","LandscapeStudies_Arrival",("ArrivalGreen","ArrivalWalk")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ("PART | 1584 solar collectors","PART | Solar canopy frame")
UPDATES = ("PART","MSUB","TFS","PLS1","PLS2","ALUM","CHAN","WLIB","IRC","AQUA","PONB","PONC","KPAV",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v059",key="arrival_views",
             title="UBC Vancouver | Arrival",document="Documentation/Arrival.md")


if __name__ == "__main__":
    run()
