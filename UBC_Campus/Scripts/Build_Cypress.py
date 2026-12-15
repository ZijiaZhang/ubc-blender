"""Assemble Cypress v053 from v052."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v052.blend"
TARGET = BASE / "Blender/UBC_Phase2_v053.blend"
OUT = BASE / "Documentation/Previews/v053"
STORE = BASE / "Exports/Central/v053"
ARCHIVE = "449 | Survey · Cypress before v053"
STUDIES = (
    ("LamCourtMall","WestStudies_Lam",("LamCourt","LamLane")),
    ("AuditoriumReturn","NorthArts_Auditorium",("AuditoriumRear","OldAdminRear")),
    ("PaperMall","EastEngineering_Paper",("PaperEast","PaperSouth")),
    ("CypressMall","ThunderbirdHomes_Cypress",("CypressHouse","DahliaHouse","CypressLane")),
    ("ResidencesEastMall","UniversityStudies_ResidencesEast",("ResidencesEastEntry","ResidencesEastCourt")),
    ("BiologyCourtMall","ScienceStudies_BiologyCourt",("BiologyEast","BiologyCourt","AquaticEast")),
    ("UtilityGroundsMall","RecreationStudies_UtilityGrounds",("ResearchExterior","WaterExterior")),
    ("DalhousieWalk","StreetStudies_Dalhousie",("DalhousieRoad","DalhousieCrossing")),
    ("CypressGardens","LandscapeStudies_Cypress",("CypressWalk","CypressEntry")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("BIOL","VBL10409"),
    ("PAPC","VBL10045"),("CYPR","VBL10322"),("DAHL","VBL10096"),("VERV","VBL10453"),("SYMY","VBL10454"),("THRY","VBL10455"),
    ("GASG","VBL10410"),("PUMP","VBL10420"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()
UPDATES = ("BIOL","AERL","AUDI","OAB","DLAM",)


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v053",key="cypress_views",
             title="UBC Vancouver | Cypress",document="Documentation/Cypress.md")


if __name__ == "__main__":
    run()
