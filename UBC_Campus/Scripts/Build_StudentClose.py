"""Student plaza landmarks and the corrected Library Garden approach, v069."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from Build_Commons import BASE, assemble, BARBER_TERRACE
from ScienceStudies_ClockReveal import VISUALS as CLOCK_TRIM


PREV = BASE / "Blender/UBC_Phase2_v068.blend"
TARGET = BASE / "Blender/UBC_Phase2_v069.blend"
OUT = BASE / "Documentation/Previews/v069"
STORE = BASE / "Exports/Central/v069"
ARCHIVE = "609 | Survey · Student Close before v069"
STUDIES = (
    ("NestEntryDetail","EastEngineering_NestEntry",("NestEntryClose","NestEntrySide")),
    ("NestCrown","ThunderbirdHomes_NestCrown",("NestCrownWest","NestCrownSouth")),
    ("BookstoreDetail","UniversityStudies_BookstoreDetail",("BookstoreStreet","BookstoreThreshold")),
    ("AlumniDetail","WestStudies_AlumniDetail",("AlumniStreet","AlumniArcade")),
    ("LifeDetail","RecreationStudies_LifeDetail",("LifeStreet","LifeDetailSide")),
    ("NestPlanting","LandscapeStudies_NestPlaza",("NestGarden","AlumniGarden")),
    ("ClockReveal","ScienceStudies_ClockReveal",("ClockRecess","ClockTowerWest")),
    ("UniversityWalk","NorthArts_UniversityWalk",("UniversityWalkEast","UniversityWalkWest")),
    ("BarberWrap","StreetStudies_BarberWrap",("BarberReturn","BarberGallery")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = ()
ENVELOPES = ()
VISUALS = CLOCK_TRIM + BARBER_TERRACE + (
    "Nest | Street lettering",
    "Bookstore | Street lettering",
    "Alumni | Raised lettering",
)
UPDATES = ("NEST","BOOK","ALUM","LIFE","CLCK","IBLC")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v069",key="studentclose_views",
             title="UBC Vancouver | Student Close",document="Documentation/StudentClose.md")


if __name__ == "__main__":
    run()
