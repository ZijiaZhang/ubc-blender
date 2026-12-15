"""Assemble Nobel v051 from v050."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v050.blend"
TARGET = BASE / "Blender/UBC_Phase2_v051.blend"
OUT = BASE / "Documentation/Previews/v051"
STORE = BASE / "Exports/Central/v051"
ARCHIVE = "429 | Survey · Nobel before v051"
STUDIES = (
    ("BuchananCourt","NorthArts_Buchanan",("BuchananCourtNorth","BuchananCourtEast")),
    ("AcadiaRoadside","EastEngineering_AcadiaRoadside",("AcadiaSouth","AcadiaNorth")),
    ("SauderMall","WestStudies_Sauder",("SauderWest","SauderCourt")),
    ("MundellMall","ThunderbirdHomes_Mundell",("MundellHouse","NobelHouse","MundellCorner")),
    ("VirtuosoMall","UniversityStudies_Virtuoso",("VirtuosoEntry","VirtuosoCourt")),
    ("CampusShedsMall","ScienceStudies_CampusSheds",("CampusShedsFront","CampusShedsWest")),
    ("EnvironmentalCourtMall","RecreationStudies_EnvironmentalCourt",("EnvironmentalCourt","EnvironmentalPlanting")),
    ("NobelWalk","StreetStudies_Nobel",("NobelRoad","NobelCrossing")),
    ("NobelGardens","LandscapeStudies_Nobel",("NobelField","NobelPath")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CCSA","VBL10306"),("KIDS","VBL10374"),("SBUS","VBL10456"),("NOBL","VBL10379"),("MUNH","VBL10213"),("VIRT","VBL10345"),
    ("TRF18","VBL10038"),("TRF20","VBL10063"),("TRF21","VBL10049"),("TRF22","VBL10050"),("ENV4","VBL10400"),("ENV5","VBL10406"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code not in ("SBUS",))
VISUALS = ("SBUS | Distant bay study",)
UPDATES = ("BUCH",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v051",key="nobel_views",
             title="UBC Vancouver | Nobel",document="Documentation/Nobel.md")


if __name__ == "__main__":
    run()
