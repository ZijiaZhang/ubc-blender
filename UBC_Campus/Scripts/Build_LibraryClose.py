"""West and east Barber, Koerner, the clock and dialogue centre, v068."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v067.blend"
TARGET = BASE / "Blender/UBC_Phase2_v068.blend"
OUT = BASE / "Documentation/Previews/v068"
STORE = BASE / "Exports/Central/v068"
ARCHIVE = "599 | Survey · Library Close before v068"
STUDIES = (
    ("BarberStone","NorthArts_BarberStone",("BarberStoneWest","BarberTracery")),
    ("BarberEntryDetail","EastEngineering_BarberEntry",("BarberEntryClose","BarberHandle")),
    ("BarberApproach","StreetStudies_BarberApproach",("BarberLanding","BarberStepsSide")),
    ("BarberEastDetail","UniversityStudies_BarberEast",("BarberEastGlass","BarberEastDoors")),
    ("LibraryPlanting","LandscapeStudies_LibraryClose",("LibraryBed","LibraryShade")),
    ("KoernerEntryDetail","WestStudies_KoernerEntry",("KoernerEntryClose","KoernerSoffit")),
    ("KoernerCrown","ThunderbirdHomes_KoernerCrown",("KoernerCrownEast","KoernerProfile")),
    ("ClockDetail","ScienceStudies_ClockDetail",("ClockBaseClose","ClockElevation")),
    ("DialogueDetail","RecreationStudies_DialogueDetail",("DialogueGlass","DialogueCladding")),
    ("BarberGable","Library_Gable",("BarberHighWest","BarberHighAngle")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = ()
ENVELOPES = ()
VISUALS = ()
UPDATES = ("IBLC","KLIB","CLCK","IRSC")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v068",key="libraryclose_views",
             title="UBC Vancouver | Library Close",document="Documentation/LibraryClose.md")


if __name__ == "__main__":
    run()
