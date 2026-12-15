"""Main Mall landmark heights, relief, glazing and approaches, v070."""
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from Build_Commons import BASE, assemble, PIPER_POSTS
import WestStudies_SauderCrown as angus
import NorthArts_ChemGable as chemistry
import ScienceStudies_ChemDoor as portico


PREV = BASE / "Blender/UBC_Phase2_v069.blend"
TARGET = BASE / "Blender/UBC_Phase2_v070.blend"
OUT = BASE / "Documentation/Previews/v070"
STORE = BASE / "Exports/Central/v070"
ARCHIVE = "620 | Survey · Main Mall before v070"
STUDIES = (
    ("ChemDoorDetail","ScienceStudies_ChemDoor",("ChemThreshold","ChemPortico")),
    ("ChemGable","NorthArts_ChemGable",("ChemHigh","ChemWall")),
    ("SauderEntryDetail","UniversityStudies_SauderEntry",("SauderThreshold","SauderLettering")),
    ("SauderCrown","WestStudies_SauderCrown",("SauderGlass","SauderProfile")),
    ("EarthEntryDetail","EastEngineering_EarthEntry",("EarthTimber","EarthPortal")),
    ("BeatyEntryDetail","RecreationStudies_BeatyEntry",("BeatyThreshold","BeatyScreen")),
    ("BiologyDetail","ThunderbirdHomes_BiologyDetail",("BiologyStreet","BiologyScreen")),
    ("MainBeds","LandscapeStudies_MainBeds",("ChemBeds","SauderBeds")),
    ("PiperCourt","StreetStudies_PiperCourt",("PiperCourtEast","PiperCourtWest")),
)
MODULES = {tag: script for tag,script,_ in STUDIES}
MASSES = angus.MASSES
ENVELOPES = ()
VISUALS = tuple(portico.VISUALS) + tuple(chemistry.VISUALS) + tuple(angus.VISUALS) + (
    "Business | Entries and Angus arcade",
    "BETY | Lantern · roof lip and drip groove",
    "BETY | Beaty Biodiversity Museum",
    "Piper | Plaza luminaires and Scarfe globe",
) + PIPER_POSTS
UPDATES = ("ANGU","CHEM","ESB","BETY","BIOL")


def run():
    assemble(prev=PREV,target=TARGET,out=OUT,store=STORE,archive=ARCHIVE,studies=STUDIES,updates=UPDATES,
             masses=MASSES,envelopes=ENVELOPES,visuals=VISUALS,version="v070",key="mallclose_views",
             title="UBC Vancouver | Main Mall Close",document="Documentation/MallClose.md")


if __name__ == "__main__":
    run()
