"""Roof finishes on existing horizontal caps south of Library Garden.

Garden coordinates in metres. Low trim and external glazing are illustrative,
based on UBC's orthophoto. No massing, elevation, atrium or footprint edits.
Each building keeps its own detachable details and original collision.
"""
from pathlib import Path

CAPS = {
    "AERL": ("BLD_AERL_AERLAquaticEcosystemsResearch_Blockout", "Ash", 6, 111.787),
    "ESB": ("BLD_ESB_EarthSciencesBuilding_Blockout", "Pearl", 4, 117.364),
    "FORW": ("BLD_FORW_FrankForwardBuilding_Blockout", "Ash", 24, 120.171),
    "KAIS": ("BLD_KAIS_FredKaiserBuilding_Blockout", "Gravel", 8, 114.769),
    "MCLD": ("BLD_MCLD_HectorJMacLeodBuilding_Blockout", "Pearl", 26, 111.407),
    "MCML": ("BLD_MCML_HRMacMillanBuilding_Blockout", "Mineral", 52, 113.340),
    "FSC": ("FSC | East laboratory", "Ash", 77, 119.773),
}
ZINC = "South roofs | Zinc flashing"
CAP = "South roofs | Light cap"
GRILLE = "South roofs | Recessed grille"
PANE = "South roofs | Blue rooflight"
TRIM = {
    ZINC: ((.31, .327, .338), .43, .53),
    CAP: ((.456, .453, .432), .63, .12),
    GRILLE: ((.045, .050, .051), .74, .09),
    PANE: ((.075, .122, .153), .19, .44),
}


def fittings(code, form, deck):
    """Build against the measured deck. The reference plan runs parallel to Main Mall."""
    def panel(x, y, w, h, z0, z1, material):
        form.box((x, y, deck + (z0+z1)/2), (w, h, z1-z0), material)

    def curb(x, y, w, h, top=.19, material=CAP):
        panel(x, y, w, h, -.006, top-.046, ZINC)
        panel(x, y, w+.075, h+.075, top-.046, top, material)

    def bank(x, y, w, h, n, top=.33, material=PANE):
        curb(x, y, w, h, top, ZINC)
        panel(x, y, w-.24, h-.24, top, top+.021, material)
        for i in range(1, n):
            f = i/n-.5
            if h > w:
                panel(x, y+h*f, w-.14, .068, top+.014, top+.057, CAP)
            else:
                panel(x+w*f, y, .068, h-.14, top+.014, top+.057, CAP)

    def cowl(x, y, size=1.2):
        curb(x, y, size, size, .23, GRILLE)
        form.stem((x, y, deck+.23), (x, y, deck+.49), size*.32, size*.32, ZINC, 12)
        form.stem((x, y, deck+.49), (x, y, deck+.57), size*.43, size*.43, CAP, 12)

    if code == "AERL":
        # Long narrow bands on the southern side, grey mineral field to the north.
        for j in range(3):
            y = -452.5 + j*2.65
            curb(-16.8, y, 64.5, 2.28, .16+j*.035)
            bank(-17.2, y+1.19, 59., .57, 32, .30)
        for x in (-41., -32., -19., -8., -4., 7.):
            cowl(x, -438.6, 1.44)
    elif code == "ESB":
        curb(-130.5, -478., 4.45, 63., .37)
        curb(-161.7, -445.1, 2.58, 15., .25)
        for j in range(3):
            bank(-118.7, -510.5+j*3.9, 10.4, 2.75, 15, .34, GRILLE)
        for x in (-121., -118., -115.):
            cowl(x, -447.8)
    elif code == "FORW":
        panel(-155.3, -608.4, 16.3, 11.2, -.008, .039, GRILLE)
        curb(-165.1, -608.5, 1.88, 11.3)
        for x in (-174.6, -169.2):
            bank(x, -634.6, 3.45, 20., 12, .27)
        curb(-178., -615.3, 21., 1.44)
    elif code == "KAIS":
        curb(-44.5, -608.8, 5.8, 79.6, .27)
        curb(-33.7, -576.3, 15., 5.7, .26)
        curb(-33.3, -598.4, 4.1, 37.9, .28, ZINC)
        bank(-28.9, -625., 21.9, 5.6, 16)
        curb(-28.9, -639.7, 21.9, 20., .13)
        for x in (-26., -22., -18.):
            cowl(x, -618.1, 1.65)
    elif code == "MCLD":
        # Preserve the existing concrete fascia. Limit the detail to the inset east strip.
        for i in range(4):
            x = -6.8 + i*3.03
            curb(x, -712., 1.09, 8.9, .34, ZINC)
            bank(x, -708.5, 1.24, 2.49, 6, .48, GRILLE)
        curb(-13.9, -712.3, 1.2, 11., .31, ZINC)
        curb(-8.5, -717.86, 11.8, .68, .28)
        cowl(-29.2, -683.8, .94)
    elif code == "MCML":
        # Keep the open courtyard and perimeter coping.
        curb(-137.6, -689.65, 66., 2.05, .24)
        curb(-108.5, -707.1, 2., 31.9, .24)
        curb(-140., -751.9, 51., 2.9, .18, ZINC)
        for i in range(8):
            bank(-168.8, -696.-i*5.5, 1.75, 2.3, 5, .27, GRILLE)
    elif code == "FSC":
        # The curved hall and any changes of level await the massing review.
        # Only apply low surface divisions on the western rectangle and east bars.
        curb(-5.4, -851., 43., 30., .105)
        bank(-5.4, -850.4, 29.6, 5.34, 12, .19, GRILLE)
        bank(-30.8, -858.7, 7.14, 37., 21, .23)
        bank(-6.75, -872., 40.6, 9.2, 26, .23)
        for y in (-841., -884.6):
            curb(80., y, 34., 1.13, .21)
    else:
        raise ValueError(code)


def install(scene, frame):
    import bpy
    import Garden_Materials as gm
    for code, (label, _, expected, height) in CAPS.items():
        name = code + " | Rooftop finishes"
        existing = scene.objects.get(name)
        if existing:
            if existing.get("roof_code") != code:
                raise ValueError(name)
            continue
        host = scene.objects[label]
        transform = frame.matrix_world.inverted() @ host.matrix_world
        z = [(transform @ p.center).z for p in host.data.polygons
             if host.material_slots[p.material_index].name.startswith("Academic roofs | ")]
        if len(z) != expected or any(abs(v-height) > .006 for v in z):
            raise ValueError("Review roof deck at " + code)
        for key, spec in TRIM.items():
            if key not in gm.materials:
                if bpy.data.materials.get(key):
                    raise ValueError("Unexpected existing material " + key)
                gm.basic(key, *spec, title=key)
        form = gm.Form()
        fittings(code, form, z[0])
        origin = (transform @ host.data.polygons[0].center).to_2d()
        obj = gm.asset(host.users_collection[0], name, form, .004, (*origin, z[0]))
        obj.parent = frame
        obj["roof_code"] = code
        obj["building_code"] = code
    print("Verified roof details", len(CAPS), flush=True)


def export(scene, folder: Path):
    import Passage_Export
    for code in CAPS:
        obj = scene.objects[code + " | Rooftop finishes"]
        path = folder / ("RoofTrim" + code + ".json")
        names = {slot.name for slot in obj.material_slots}
        Passage_Export.export([obj], {k: v for k, v in TRIM.items() if k in names}, path)
