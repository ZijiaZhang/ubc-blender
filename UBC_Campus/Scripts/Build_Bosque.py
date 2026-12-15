"""Build v023 from v022 and publish its exterior modules with --production.

The THUN and NITO context masses reside in the East and North runtime
extensions. Retire their visual proxies through the edition manifest.
"""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS))
from Build_Commons import BASE, assemble


PREV = BASE / "Blender/UBC_Phase2_v022.blend"
TARGET = BASE / "Blender/UBC_Phase2_v023.blend"
OUT = BASE / "Documentation/Previews/v023"
STORE = BASE / "Exports/Central/v023"
ARCHIVE = "149 | Survey · Bosque before v023"
STUDIES = (
    ("ChemicalMall","EastEngineering_Chemical",("ChemicalWest","ChemicalNorth","ChemicalSouth")),
    ("ParkadeMall","WestStudies_Parkade",("ParkadeNorth","ParkadeWest")),
    ("LoganMall","ThunderbirdHomes_Logan",("ClementsEntry","ClementsPark","LoganCourt","LoganEast")),
    ("LifeMall","UniversityStudies_Life",("LifeWest","LifeEast","LifePassage")),
    ("NitobeGarden","NorthArts_Nitobe",("NitobeGate","NitobeTea")),
    ("BiomedicalMall","ScienceStudies_Biomedical",("BiomedicalFront","BiomedicalCourt")),
    ("ArenaMall","RecreationStudies_Arena",("ArenaNorth","ArenaGate")),
    ("BosqueWalk","StreetStudies_Bosque",("BosqueGate","BosqueLawn","BosquePath","PrideTerrace")),
    ("BosqueBeds","LandscapeStudies_Bosque",("OakGlade","LifePines","AthletesGarden")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = (
    ("CHBE","VBL10062"),("PARW","VBL10284"),("CLEM","VBL10143"),("LOGN","VBL10226"),
    ("LIFE","VBL10248"),("NITO","VBL10230"),("BRC","VBL10084"),("THUN","VBL10307"),
)
ENVELOPES = tuple(code for code,_ in MASSES if code!="NITO")
VISUALS = ()


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v023",key="bosque_views",
             title="UBC Vancouver | Main Mall · The Bosque",document="Documentation/Bosque.md")


if __name__ == "__main__":
    run()
