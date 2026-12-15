"""Assemble Wesbrook Village v030 from Acadia v029."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v029.blend"
TARGET = BASE / "Blender/UBC_Phase2_v030.blend"
OUT = BASE / "Documentation/Previews/v030"
STORE = BASE / "Exports/Central/v030"
ARCHIVE = "219 | Survey · Wesbrook Village before v030"
STUDIES = (
    ("DetwillerMall","EastEngineering_Detwiller",("DetwillerNorth","DetwillerWest","DetwillerEast")),
    ("CedarMall","WestStudies_Cedar",("CedarUniversity","CedarCourt","CedarPedestrian")),
    ("GardenGateMall","ThunderbirdHomes_GardenGate",("GardenShop","CampbellHouse","GardenReception","TingLookout")),
    ("ShrumMall","UniversityStudies_Shrum",("ShrumBoulevard","ShrumLane","ShrumWest")),
    ("MuseumHall","NorthArts_Museum",("MuseumFront","MuseumPond")),
    ("KoernerPavilion","ScienceStudies_Pavilion",("PavilionSouth","PavilionWest")),
    ("GreenParkMall","RecreationStudies_GreenPark",("GreenParkEntry","GreenParkTerrace")),
    ("WesbrookWalk","StreetStudies_Wesbrook",("WesbrookCrossing","WesbrookSquare")),
    ("VillageGardens","LandscapeStudies_Village",("VillagePromenade","VillageMews","GranitePool")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("DPAV","VBL10334"),("PCN","VBL10312"),("BOT1","VBL10419"),("BOT2","VBL10006"),
    ("BOT3","VBL10008"),("BOT7","VBL10007"),("SHRM","VBL10444"),("MOA","VBL10235"),
    ("KPAV","VBL10318"),("CGPH","VBL10342"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v030",key="wesbrook_village_views",
             title="UBC Vancouver | Wesbrook Village",document="Documentation/WesbrookVillage.md")


if __name__ == "__main__":
    run()
