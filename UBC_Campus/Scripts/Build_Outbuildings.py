"""Assemble Outbuildings v066 from v065."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v065.blend"
TARGET = BASE / "Blender/UBC_Phase2_v066.blend"
OUT = BASE / "Documentation/Previews/v066"
STORE = BASE / "Exports/Central/v066"
ARCHIVE = "579 | Survey · Outbuildings before v066"
STUDIES = (
    ("OutbuildingsMall","ScienceStudies_Outbuildings",("ResearchShed","LowerAnnex")),
    ("BaseballParkMall","RecreationStudies_BaseballPark",("BaseballPark","BaseballDiamond")),
    ("StadiumArrivalMall","RecreationStudies_StadiumArrival",("StadiumEntry","StadiumPress")),
    ("BarberService","NorthArts_BarberService",("BarberServiceSouth","BarberServiceCourt")),
    ("HealthDeck","EastEngineering_HealthDeck",("HealthGarageRoof","HealthGarageStreet")),
    ("LiuPassageMall","WestStudies_LiuPassage",("LiuPassage","InternationalWalk")),
    ("GardenNurseryMall","ThunderbirdHomes_GardenNursery",("GardenPropagation","GardenFrames","GardenWorkshop")),
    ("SouthGateWalk","StreetStudies_SouthGate",("SouthGateRoad","SouthGateCrossing")),
    ("GreyShedMall","UniversityStudies_GreyShed",("GreyShedEntry","GreyShedCourt")),
    ("BusReturnMall","UniversityStudies_BusReturn",("BusReturnEntry","BusReturnTurn")),
    ("MundellPlay","LandscapeStudies_Outbuildings",("MundellClimb","MundellPath")),
    ("BotanicalWetlands","LandscapeStudies_Wetlands",("LawnPond","AsianCove")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (

)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ("Scarfe stream | Timber footbridge",)
UPDATES = ("FPIN","LMHH","BTC","STAD","IBLC","PARH","LIU","INTL","BOT6","PGRA","TRAN","SCRF",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v066",key="outbuildings_views",
             title="UBC Vancouver | Outbuildings",document="Documentation/Outbuildings.md")


if __name__ == "__main__":
    run()
