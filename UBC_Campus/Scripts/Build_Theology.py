"""Assemble Theology v037 from v036."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v036.blend"
TARGET = BASE / "Blender/UBC_Phase2_v037.blend"
OUT = BASE / "Documentation/Previews/v037"
STORE = BASE / "Exports/Central/v037"
ARCHIVE = "289 | Survey · Theology before v037"
STUDIES = (
    ("VistaMall","EastEngineering_Vista",("VistaWest","VistaSouth")),
    ("AsianCentreMall","WestStudies_Asian",("AsianCentreEast","AsianCentreBridge","AsianCentrePond")),
    ("LaureatesMall","ThunderbirdHomes_Laureates",("LaureateTower","LaureateApartments","LaureateCourt")),
    ("CounsellingMall","UniversityStudies_Counselling",("CounsellingNorth","CounsellingSouth")),
    ("TheologyHall","NorthArts_Theology",("TheologyFront","EpiphanyFront","AndrewsFront")),
    ("ImagingMall","ScienceStudies_Imaging",("ImagingFront","ImagingWest")),
    ("SaltwaterEastMall","RecreationStudies_SaltwaterEast",("SaltwaterHerring","SaltwaterOctopus","SaltwaterOtter")),
    ("TheologyWalk","StreetStudies_Theology",("TheologyCrossing","TheologyWest")),
    ("TheologyGardens","LandscapeStudies_Theology",("IonaGarden","ChapelWalk")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("VIST","VBL10011"),("ACEN","VBL10227"),("LAR1","VBL10241"),("LAR2","VBL10261"),
    ("CNSL","VBL10421"),("VST","VBL10302"),("CHPL","VBL10392"),("STH","VBL10114"),
    ("TRF29","VBL10425"),("SLWT","VBL10383"),("SQMK","VBL10382"),("TMES","VBL10384"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v037",key="theology_views",
             title="UBC Vancouver | Theology",document="Documentation/Theology.md")


if __name__ == "__main__":
    run()
