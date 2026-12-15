"""Assemble Coast v044 from v043."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v043.blend"
TARGET = BASE / "Blender/UBC_Phase2_v044.blend"
OUT = BASE / "Documentation/Previews/v044"
STORE = BASE / "Exports/Central/v044"
ARCHIVE = "359 | Survey · Coast before v044"
STUDIES = (
    ("RegencyMall","EastEngineering_Regency",("RegencyFront","WyndhamHall")),
    ("PonderosaGroupMall","WestStudies_PonderosaEast",("PonderosaA","PonderosaB","PonderosaC","PonderosaE")),
    ("TapestryMall","ThunderbirdHomes_Tapestry",("TapestryNorth","TapestrySouth","TapestryCourt")),
    ("JamesMall","UniversityStudies_James",("JamesCourt","JamesEntry")),
    ("CoastApartments","NorthArts_Coast",("CoastEast","CoastWest")),
    ("BioenergyMall","ScienceStudies_Bioenergy",("BioenergyFront","BioenergyWest")),
    ("MarineCommonsMall","RecreationStudies_MarineCommons",("MarineCommons","MarineFour")),
    ("CoastWalk","StreetStudies_Coast",("CoastDrive","CoastGate")),
    ("CoastGardens","LandscapeStudies_Coast",("CoastCourtyard","CoastGreen")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("REGE","VBL10287"),("WYND","VBL10293"),("PONA","VBL10146"),("PONB","VBL10343"),("PONC","VBL10344"),("PONE","VBL10151"),("TAP1","VBL10137"),
    ("TAP2","VBL10182"),("STJA","VBL10115"),("COSE","VBL10300"),("COSW","VBL10297"),("BRDF","VBL10069"),("MAR3","VBL10088"),("MAR4","VBL10217"),
)
ENVELOPES = tuple(code for code,_ in MASSES)
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v044",key="coast_views",
             title="UBC Vancouver | Coast",document="Documentation/Coast.md")


if __name__ == "__main__":
    run()
