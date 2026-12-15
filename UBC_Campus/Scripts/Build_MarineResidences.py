"""Assemble Marine Residences v045 from v044."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v044.blend"
TARGET = BASE / "Blender/UBC_Phase2_v045.blend"
OUT = BASE / "Documentation/Previews/v045"
STORE = BASE / "Exports/Central/v045"
ARCHIVE = "369 | Survey · Marine Residences before v045"
STUDIES = (
    ("BalmoralMall","EastEngineering_Balmoral",("BalmoralFront","SandringhamCourt")),
    ("ServicesWestMall","WestStudies_Services",("ServicesWest","ServicesSouth","ServicesShed")),
    ("PacificHomeMall","ThunderbirdHomes_Pacific",("YuHouse","YuLane","PacificHome")),
    ("RitsMall","UniversityStudies_Rits",("RitsCourt","RitsEntry")),
    ("Westpoint","NorthArts_Westpoint",("CoastTown","WestpointFront")),
    ("LowerResearchMall","ScienceStudies_LowerResearch",("LowerResearchFront","LowerResearchGrove")),
    ("MarineWestMall","RecreationStudies_MarineWest",("MarineFive","MarineSix")),
    ("MarineWalk","StreetStudies_MarineResidence",("MarineApproach","MarineIntersection")),
    ("MarineGardens","LandscapeStudies_Marine",("MarineGreen","MarineTerrace")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("BALM","VBL10175"),("SAND","VBL10106"),("USB","VBL10150"),("BOSS","VBL10207"),("YU","VBL10167"),("PACC","VBL10169"),("RITS","VBL10250"),
    ("COSD","VBL10399"),("COST","VBL10277"),("WSPT","VBL10305"),("LMRS","VBL10100"),("LMHH","VBL10097"),("MAR5","VBL10089"),("MAR6","VBL10218"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v045",key="marineresidences_views",
             title="UBC Vancouver | Marine Residences",document="Documentation/MarineResidences.md")


if __name__ == "__main__":
    run()
