"""Assemble Marine v033 from v032."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v032.blend"
TARGET = BASE / "Blender/UBC_Phase2_v033.blend"
OUT = BASE / "Documentation/Previews/v033"
STORE = BASE / "Exports/Central/v033"
ARCHIVE = "249 | Survey · Marine before v033"
STUDIES = (
    ("TriumfHouse","EastEngineering_Triumf",("TriumfFront","TriumfNorth")),
    ("LonghouseMall","WestStudies_Longhouse",("LonghouseArrival","LonghouseGable","LonghouseCourt")),
    ("MelfaMall","ThunderbirdHomes_Melfa",("MelfaLane","MontgomeryPlace","PearkesLane","PresidentsRow")),
    ("ExchangeMall","UniversityStudies_Residence",("ExchangeWest","ExchangeEast","ExchangeNorth")),
    ("VanierNorth","NorthArts_VanierNorth",("HamberFront","MackenzieFront")),
    ("InnovationMall","ScienceStudies_Innovations",("InnovationFront","InnovationSouth")),
    ("GreenEastMall","RecreationStudies_GreenEast",("GreenEast","GreenGuest","GreenPrincipal")),
    ("MarineDrive","StreetStudies_Marine",("MarineCurb","MarineCrossing")),
    ("MuseumGardens","LandscapeStudies_Museum",("MuseumApproach","MuseumOverlook")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("TRFH","VBL10320"),("FNLH","VBL10386"),("APR1","VBL10258"),("APR2","VBL10439"),
    ("APR4","VBL10440"),("APRP","VBL10295"),("EXCH","VBL10370"),("VNR01","VBL10325"),
    ("VNR07","VBL10326"),("VNR09","VBL10368"),("FPIN","VBL10021"),("GRN4","VBL10200"),
    ("GRN5","VBL10174"),("GRN9","VBL10180"),("GRN10","VBL10190"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v033",key="marine_views",
             title="UBC Vancouver | Marine",document="Documentation/Marine.md")


if __name__ == "__main__":
    run()
