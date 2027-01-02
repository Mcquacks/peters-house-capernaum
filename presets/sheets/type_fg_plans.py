"""Floor plans of the large town houses (F) and the Greek homes (G), for approval before building.

python3 -I presets/sheets/type_fg_plans.py
Every door is checked: it must cross one wall between two rooms, and every room must be reachable
from the street. Sizes are in meters, origin south-west, street on the south.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = 46            # pixels per meter
WALL, FLOOR, YARD = (186, 187, 180), (245, 240, 226), (226, 217, 196)
PORCH, ROOF, DOOR = (236, 222, 184), (229, 217, 182), (226, 124, 96)
WIN, STAIR, INK = (88, 160, 232), (150, 150, 146), (52, 50, 46)
COL, POOL, CIST = (120, 112, 100), (120, 180, 214), (84, 110, 128)
BG = (253, 252, 249)


def font(n, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), n)


def R(label, x0, y0, x1, y1, kind="room", **k):
    return dict(label=label, x0=x0, y0=y0, x1=x1, y1=y1, kind=kind, **k)


# openings: (room a, room b or side S N E W, position along the wall, width, kind)
H = {}

H["F1"] = dict(
    title="F1. The salt merchant (Shealtiel, Magdala)", size=(19.4, 23.4), lot=(20, 24), wall=.6, off=True,
    note="13 rooms, a paved court and a service yard. Bath copied in size from one found in a house at Magdala.",
    rooms=dict(
        store=R("SALT STORE", .6, .6, 5.0, 4.9), porter=R("DOOR-\nKEEPER", 5.5, .6, 8.3, 4.9),
        entry=R("ENTRY", 8.8, .6, 10.8, 4.9), wc=R("LATRINE", 11.3, .6, 13.7, 4.9),
        office=R("OFFICE\nfor buyers", 14.2, .6, 18.8, 4.9),
        court=R("PAVED COURT", 5.5, 5.4, 13.7, 11.7, "court"),
        mother=R("TABITHA", .6, 5.4, 5.0, 9.6), couple=R("SHEALTIEL,\nMARIAMME", .6, 10.1, 5.0, 14.0),
        food=R("FOOD STORE", .6, 14.5, 5.0, 18.2), maids=R("HADASSAH,\nDORCAS", .6, 18.7, 5.0, 22.8),
        hall=R("GUEST HALL\npainted plaster", 5.5, 12.2, 11.7, 16.2), pas=R("", 12.2, 12.2, 13.7, 16.2),
        yard=R("SERVICE YARD", 5.5, 16.7, 13.7, 22.8, "court"),
        change=R("CHANGING\nROOM", 14.2, 5.4, 18.8, 8.2), bath=R("RITUAL BATH", 14.2, 8.7, 18.8, 12.2, ly=.16),
        family=R("FAMILY\nROOM", 14.2, 12.7, 18.8, 16.6), kitchen=R("KITCHEN", 14.2, 17.1, 18.8, 22.8)),
    doors=[("entry", "S", 9.8, 1.2), ("entry", "court", 9.8, 1.2), ("porter", "entry", 3.6, .9),
           ("store", "S", 2.8, 1.5), ("store", "mother", 1.4, .0), ("wc", "court", 12.9, .8),
           ("office", "S", 16.5, 1.0), ("office", "change", 15.2, 0), ("office", "wc", 2.7, 0),
           ("mother", "court", 7.5, .9), ("couple", "court", 10.9, .9), ("hall", "court", 8.6, 1.8),
           ("pas", "court", 12.95, 1.0), ("pas", "yard", 12.95, 1.0), ("family", "pas", 14.6, .9),
           ("change", "court", 6.8, .9), ("change", "bath", 17.9, .8), ("food", "yard", 17.4, .9),
           ("maids", "yard", 20.5, .9), ("kitchen", "yard", 20.5, 1.1), ("store", "porter", 2.7, .9)],
    windows=[("hall", "court", 6.5, .6), ("hall", "court", 10.7, .6), ("couple", "W", 12, .4), ("mother", "W", 7.5, .4),
             ("family", "E", 14.6, .4), ("kitchen", "E", 20, .4), ("maids", "W", 20.7, .4)],
    stairs=[(5.6, 21.8, 9.8, 22.7, "W>E")], pool=[(16.3, 9.0, 18.6, 11.2)], cist=[(7.0, 7.0)], oven=[(12.6, 21.9)])

H["F2"] = dict(
    title="F2. The woman of means (Mariam, Magdala)", size=(18.4, 19.4), lot=(19, 20), wall=.6, off=True,
    note="10 rooms round one paved court, with a shaded porch on two basalt pillars.",
    rooms=dict(
        store=R("STORE", .6, .6, 4.6, 4.4), entry=R("ENTRY", 5.1, .6, 7.1, 4.4),
        serv=R("DOORKEEPER,\nSERVANTS", 7.6, .6, 12.9, 4.4), wood=R("WOOD,\nLATRINE", 13.4, .6, 17.8, 4.4),
        court=R("PAVED COURT", 5.1, 4.9, 12.9, 11.5, "court"), porch=R("PORCH", 5.1, 11.5, 12.9, 14.3, "porch"),
        loom=R("LOOM ROOM", .6, 4.9, 4.6, 8.9), guest=R("GUEST ROOM", .6, 9.4, 4.6, 14.3),
        mariam=R("MARIAM", .6, 14.8, 4.6, 18.8), hall=R("HALL\npainted plaster", 5.1, 14.8, 12.9, 18.8),
        food=R("FOOD STORE", 13.4, 14.8, 17.8, 18.8), kitchen=R("KITCHEN", 13.4, 4.9, 17.8, 10.0),
        maids=R("WOMEN OF THE\nHOUSEHOLD", 13.4, 10.5, 17.8, 14.3)),
    doors=[("entry", "S", 6.1, 1.2), ("entry", "court", 6.1, 1.2), ("store", "entry", 2.6, .9), ("serv", "court", 9.5, .9),
           ("wood", "serv", 2.5, .9), ("loom", "court", 7, .9), ("guest", "porch", 12.8, .9), ("hall", "porch", 9, 1.8),
           ("mariam", "hall", 16.8, .9), ("food", "hall", 16.8, .9), ("kitchen", "court", 9.4, 1.0), ("maids", "porch", 12.8, .9)],
    windows=[("hall", "porch", 6.3, .6), ("hall", "porch", 11.7, .6), ("mariam", "W", 16.8, .4), ("loom", "court", 5.5, .5),
             ("kitchen", "E", 7.2, .4), ("maids", "E", 12, .4), ("serv", "court", 11.9, .4)],
    stairs=[(11.9, 4.95, 12.85, 8.1, "S>N")], cols=[(7.7, 11.5), (10.3, 11.5)], cist=[(6.4, 9.6)], oven=[(17.2, 5.5)])

H["G1"] = dict(
    title="G1. The councillor (Aristion, Hippos)", size=(16.4, 19.4), lot=(17, 20), wall=.5,
    note="A full ring of columns round the court, a dining room with couches, the great hall to the north.",
    rooms=dict(
        bath=R("BATH,\nLATRINE", .5, .5, 4.3, 4.2), kitchen=R("KITCHEN", 4.8, .5, 7.6, 4.2),
        entry=R("ENTRY", 8.1, .5, 10.1, 4.2), estate=R("FARM OFFICE\nand STORE", 10.6, .5, 15.9, 4.2),
        court=R("COURT", 4.8, 4.7, 15.9, 14.2, "peri", open=(6.9, 6.7, 13.8, 11.7)),
        kleon=R("KLEON", .5, 4.7, 4.3, 8.9), couple=R("ARISTION,\nNIKASO", .5, 9.4, 4.3, 14.2),
        women=R("LOOM ROOM", .5, 14.7, 4.3, 18.9), hall=R("GREAT HALL\npainted stucco", 4.8, 14.7, 11.2, 18.9),
        andron=R("DINING ROOM\nwith couches", 11.7, 14.7, 15.9, 18.9)),
    doors=[("entry", "S", 9.1, 1.2), ("entry", "court", 9.1, 1.2), ("estate", "S", 13.2, 1.3), ("estate", "court", 14.5, .9),
           ("kitchen", "court", 6.2, .9), ("kitchen", "bath", 3.2, .8), ("kleon", "court", 6.8, .9),
           ("couple", "court", 13.2, .9), ("women", "hall", 16.8, .9), ("hall", "court", 8, 1.8), ("andron", "court", 13.2, 1.1)],
    windows=[("hall", "court", 5.8, .7), ("hall", "court", 10.2, .7), ("couple", "W", 11.8, .5), ("bath", "W", 2.4, .4), ("kitchen", "S", 6.6, .5),
             ("kleon", "W", 6.8, .5), ("women", "W", 16.8, .5), ("andron", "E", 16.8, .5)],
    stairs=[(4.85, 8.3, 5.75, 12.0, "S>N")],
    cols=[(x, y) for x in (6.9, 9.2, 11.5, 13.8) for y in (6.7, 11.7)] + [(6.9, 9.2), (13.8, 9.2)], cist=[(8.2, 7.7)], oven=[(5.35, 1.1)])

H["G2"] = dict(
    title="G2. The oil merchant (Hegesias, Hippos)", size=(18.4, 19.4), lot=(19, 20), wall=.5,
    note="Follows the House on the Hill at Delos (18.6 x 18.9 m): same rooms to the north, small court, three columns a side.",
    rooms=dict(
        shop=R("OIL SHOP", .5, .5, 5.0, 4.4), bath=R("BATH,\nLATRINE", 5.5, .5, 7.8, 4.4),
        entry=R("ENTRY", 8.3, .5, 10.3, 4.4), kitchen=R("KITCHEN", 10.8, .5, 14.0, 4.4),
        load=R("LOADING", 14.5, .5, 17.9, 4.4),
        court=R("COURT", 4.6, 4.9, 13.8, 10.8, "peri", open=(6.8, 6.3, 11.6, 10.8)),
        porch=R("LONG PORCH", .5, 10.8, 17.9, 13.8, "porch", ly=.45),
        sons=R("GLAUKOS,\nPOLEMON", .5, 4.9, 4.1, 10.3), jars=R("OIL STORE\nbig jars", 14.3, 4.9, 17.9, 10.3),
        hall=R("GREAT HALL\npainted stucco", .5, 14.3, 8.7, 18.9), andron=R("DINING ROOM\nwith couches", 9.2, 14.3, 14.3, 18.9),
        couple=R("HEGESIAS,\nMYRRHINE", 14.8, 14.3, 17.9, 18.9)),
    doors=[("entry", "S", 9.3, 1.2), ("entry", "court", 9.3, 1.2), ("shop", "S", 1.5, 1.0), ("shop", "bath", 1, 0),
           ("bath", "court", 6.6, .8), ("kitchen", "court", 12.9, .9), ("load", "S", 16.2, 1.6),
           ("load", "jars", 16.1, 1.2), ("jars", "court", 7.6, 1.0), ("sons", "court", 8.4, .9), ("hall", "porch", 4.6, 1.8),
           ("andron", "porch", 11.7, 1.2), ("couple", "porch", 16.3, .9)],
    windows=[("shop", "S", 3.6, 1.5), ("hall", "porch", 2, .7), ("hall", "porch", 7.2, .7), ("sons", "W", 7.5, .5),
             ("couple", "E", 16.5, .5), ("kitchen", "S", 12.4, .5), ("hall", "N", 4.6, .5)],
    stairs=[(.6, 10.85, 4.3, 11.7, "W>E")],
    cols=[(x, y) for x in (6.8, 9.2, 11.6) for y in (6.3, 10.8)] + [(6.8, 8.55), (11.6, 8.55)], cist=[(8.0, 7.6)], oven=[(13.4, 1.1)])

H["G3"] = dict(
    title="G3. The grain merchant (Demetrios, Hippos)", size=(14.4, 16.4), lot=(15, 17), wall=.5,
    note="A porch across the court on three columns. Its mirror goes to Menandros in Tiberias, with wine in the stores.",
    rooms=dict(
        kitchen=R("KITCHEN", .5, .5, 3.5, 3.9), entry=R("ENTRY", 4.0, .5, 5.8, 3.9), office=R("OFFICE", 6.3, .5, 9.9, 3.9),
        st1=R("STORE", 10.4, .5, 13.9, 5.6), st2=R("STORE", 10.4, 6.1, 13.9, 11.2),
        court=R("COURT", .5, 4.4, 9.9, 8.7, "court"), porch=R("PORCH", .5, 8.7, 9.9, 11.2, "porch"),
        hall=R("MAIN HALL\npainted stucco", .5, 11.7, 6.2, 15.9), couple=R("PARENTS", 6.7, 11.7, 9.9, 15.9),
        girl=R("DAUGHTER", 10.4, 11.7, 13.9, 15.9)),
    doors=[("entry", "S", 4.9, 1.1), ("entry", "court", 4.9, 1.1), ("kitchen", "court", 2, .9), ("office", "court", 8.1, .9),
           ("st1", "S", 12.1, 1.5), ("st1", "st2", 12.1, 1.1), ("st2", "court", 8.1, 1.0), ("hall", "porch", 3.4, 1.5),
           ("couple", "porch", 8.3, .9), ("girl", "couple", 13.8, .9)],
    windows=[("hall", "porch", 1.4, .6), ("hall", "W", 13.8, .5), ("girl", "E", 13.8, .5), ("office", "S", 8.1, .5), ("kitchen", "W", 2.2, .5)],
    stairs=[(9.0, 4.45, 9.85, 6.85, "S>N")], cols=[(2.85, 8.7), (5.2, 8.7), (7.55, 8.7)], cist=[(2.4, 6.3)], oven=[(1.1, 1.1)])

H["G4"] = dict(
    title="G4. The sculptor (Pamphilos, Hippos)", size=(14.4, 16.4), lot=(15, 17), wall=.5,
    note="Workshop on the street with a gate wide enough for stone blocks; the family behind, round its own court.",
    rooms=dict(
        wyard=R("STONE YARD", .5, .5, 7.4, 3.6, "court"), shed=R("WORKSHOP\nopen front", .5, 3.6, 7.4, 6.5, "porch"),
        entry=R("ENTRY", 7.9, .5, 9.7, 6.5), show=R("FINISHED\nSTATUES", 10.2, .5, 13.9, 6.5),
        court=R("COURT", .5, 7.0, 9.7, 9.5, "court", lx=.62), porch=R("PORCH", .5, 9.5, 9.7, 11.5, "porch"),
        kitchen=R("KITCHEN", 10.2, 7.0, 13.9, 11.5), hall=R("MAIN HALL\npainted stucco", .5, 12.0, 5.9, 15.9),
        couple=R("PAMPHILOS,\nCHRYSIS", 6.4, 12.0, 10.3, 15.9), son=R("HERMON", 10.8, 12.0, 13.9, 15.9)),
    doors=[("entry", "S", 8.8, 1.1), ("entry", "court", 8.8, 1.1), ("wyard", "S", 3, 2.4), ("shed", "court", 6.3, 1.0),
           ("show", "S", 11.4, 1.1), ("show", "entry", 4.4, 1.2), ("kitchen", "court", 8.3, .9), ("hall", "porch", 3.2, 1.5),
           ("couple", "porch", 8.1, .9), ("son", "couple", 13.9, .9)],
    windows=[("show", "S", 13, 1.0), ("hall", "porch", 1.3, .6), ("hall", "W", 13.9, .5), ("son", "E", 13.9, .5), ("kitchen", "E", 9.2, .5)],
    stairs=[(.55, 7.05, 3.3, 7.9, "E>W")], cols=[(2.8, 9.5), (5.1, 9.5), (7.4, 9.5), (2.8, 3.6), (5.1, 3.6)], cist=[(4.5, 8.7)], oven=[(13.3, 7.6)])

s = dict(size=(7.2, 8.0), lot=(7.5, 8.4), wall=.45)
H["S1"] = dict(s, title="S1. Plain house", note="Priest, market magistrate, water carrier.", rooms=dict(
    court=R("COURT", .45, .45, 4.2, 4.1, "court"), kitchen=R("KITCHEN", 4.65, .45, 6.75, 4.1),
    hall=R("MAIN ROOM", .45, 4.55, 4.2, 7.55), bed=R("ROOM", 4.65, 4.55, 6.75, 7.55)),
    doors=[("court", "S", 2.9, 1.0), ("kitchen", "court", 2.9, .8), ("hall", "court", 2.9, 1.0), ("bed", "hall", 6.0, .8)],
    windows=[("hall", "W", 6, .4), ("bed", "E", 6, .4), ("kitchen", "E", 2, .4)],
    stairs=[(.5, 1.2, 1.2, 4.0, "S>N")], cist=[(3.5, 1.3)], oven=[(6.2, .95)])
H["S2"] = dict(s, title="S2. Shop on the street", note="Pork butcher, silversmith, wine seller.", rooms=dict(
    shop=R("SHOP", .45, .45, 3.55, 4.2), court=R("COURT", 4.0, .45, 6.75, 4.2, "court", lx=.37, ly=.36),
    hall=R("MAIN ROOM", .45, 4.65, 5.0, 7.55), kitchen=R("KIT-\nCHEN", 5.45, 4.65, 6.75, 7.55)),
    doors=[("court", "S", 5.0, 1.0), ("shop", "court", 3.3, .8), ("hall", "court", 4.5, .85), ("kitchen", "court", 6.1, .8)],
    windows=[("shop", "S", 1.9, 1.7), ("hall", "W", 6.1, .4), ("kitchen", "E", 6.1, .4)],
    stairs=[(6.05, .5, 6.7, 3.0, "S>N")], cist=[(4.5, 1.7)], oven=[(6.3, 7.1)])
H["S3"] = dict(s, title="S3. Porch with two columns", note="Schoolmaster, gymnasium master, scribe.", rooms=dict(
    court=R("COURT", .45, .45, 4.5, 2.95, "court", lx=.6), porch=R("PORCH", .45, 2.95, 4.5, 4.4, "porch", ly=.5),
    kitchen=R("KITCHEN", 4.95, .45, 6.75, 4.4), hall=R("MAIN ROOM", .45, 4.85, 4.5, 7.55), bed=R("ROOM", 4.95, 4.85, 6.75, 7.55)),
    doors=[("court", "S", 3.3, 1.0), ("kitchen", "court", 2.3, .8), ("hall", "porch", 2.5, 1.0), ("bed", "hall", 6.2, .8)],
    windows=[("hall", "W", 6.2, .4), ("bed", "E", 6.2, .4), ("kitchen", "E", 2.2, .4), ("hall", "porch", 1.0, .5)],
    stairs=[(.5, .5, 1.15, 2.7, "S>N")], cols=[(1.8, 2.95), (3.15, 2.95)], cist=[(1.7, 1.0)], oven=[(6.2, .95)])
H["S4"] = dict(s, title="S4. Workshop", note="Smith, potter, leather worker, rope-maker.", rooms=dict(
    work=R("WORKSHOP", .45, .45, 4.9, 3.35), pas=R("", 5.35, .45, 6.75, 3.35), court=R("COURT", 3.5, 3.8, 6.75, 7.55, "court", lx=.4),
    hall=R("MAIN\nROOM", .45, 3.8, 3.05, 7.55)),
    doors=[("work", "S", 2.6, 1.9), ("pas", "S", 6.05, 1.0), ("pas", "court", 6.05, 1.0), ("work", "court", 4.3, .8), ("hall", "court", 5.4, .9)],
    windows=[("hall", "W", 5.7, .4), ("work", "W", 1.9, .5)],
    stairs=[(6.05, 4.9, 6.7, 7.5, "S>N")], cist=[(4.3, 4.9)], oven=[(4.1, 7.0)])
H["S5"] = dict(s, title="S5. Wine shop with an upper room", note="Bacchios's gambling room; Pythion's wine shop.", rooms=dict(
    shop=R("WINE SHOP", .45, .45, 4.4, 3.2), back=R("BACK ROOM\n(the same size\nroom above it)", .45, 3.65, 4.4, 7.55),
    court=R("COURT", 4.85, .45, 6.75, 7.55, "court", lx=.33, ly=.28)),
    doors=[("court", "S", 5.5, 1.0), ("shop", "S", 3.6, .9), ("shop", "back", 1.2, .9), ("back", "court", 4.4, .9)],
    windows=[("shop", "S", 1.8, 1.5), ("back", "W", 5.6, .4)],
    stairs=[(6.05, 2.6, 6.7, 6.2, "S>N")], cist=[(5.4, 2.4)], oven=[(5.4, 7.0)])

H["T4"] = dict(
    title="T4. The rich buyer (Theron, Tiberias)", size=(18.4, 20.2), lot=(19, 21), wall=.5, up=4.7,
    note="Servants and stores at the street, a court with columns above.",
    rooms=dict(
        slaves=R("SERVANTS", .5, .5, 5.0, 4.5), porter=R("TYCHIKOS,\ndoorkeeper", 5.5, .5, 7.7, 4.5),
        entry=R("ENTRY", 8.2, .5, 10.2, 4.5), store=R("STORE", 10.7, .5, 14.0, 4.5), office=R("KALLIKLES,\nsteward", 14.5, .5, 17.9, 4.5)),
    doors=[("entry", "S", 9.2, 1.2), ("porter", "entry", 1.5, .9), ("slaves", "porter", 2.5, .9), ("store", "entry", 1.5, .9), ("office", "S", 16.2, 1.0), ("office", "store", 2.5, .9)],
    windows=[("slaves", "S", 2.7, .4), ("store", "S", 12.4, .4)],
    stairs=[(8.3, 3.0, 10.1, 7.2, "S>N")], cist=[], oven=[],
    rooms2=dict(
        court=R("COURT", 5.0, 5.0, 13.4, 15.0, "peri", open=(6.9, 8.5, 11.5, 12.7)),
        kitchen=R("KITCHEN,\nEuphrosyne", .5, 5.0, 4.5, 9.9), guest=R("GUEST\nROOM", .5, 10.4, 4.5, 15.0),
        bath=R("BATH,\nLATRINE", 13.9, 5.0, 17.9, 8.2), maid=R("MAIDS\n(Tamar)", 13.9, 8.7, 17.9, 15.0),
        andron=R("DINING ROOM\nwith couches", .5, 15.5, 5.0, 19.7), hall=R("GREAT HALL\npainted stucco", 5.5, 15.5, 12.9, 19.7),
        theron=R("THERON", 13.4, 15.5, 17.9, 19.7)),
    doors2=[("kitchen", "court", 8.9, .9), ("guest", "court", 13.6, .9), ("bath", "court", 7.3, .8), ("maid", "court", 13.6, .9),
            ("hall", "court", 9.2, 1.8), ("andron", "hall", 17.6, 1.1), ("theron", "hall", 17.6, .9)],
    windows2=[("hall", "court", 6.6, .7), ("hall", "court", 11.9, .7), ("kitchen", "W", 7.4, .5), ("guest", "W", 12.7, .5), ("maid", "E", 11.8, .4), ("theron", "N", 15.6, .5)],
    cols2=[(6.9, 8.5), (9.2, 8.5), (11.5, 8.5), (6.9, 10.6), (11.5, 10.6), (6.9, 12.7), (9.2, 12.7), (11.5, 12.7)], cist2=[(8.0, 11.2)], oven2=[(1.1, 5.7)],
    well=(8.2, 4.7, 10.2, 7.3))
H["T5"] = dict(
    title="T5. The physician (Asklepiades; mirrored for Herakleides, architect, Tiberias)", size=(13.8, 15.8), lot=(14, 16), wall=.5, up=4.5,
    note="A room for patients, or for building plans, at the street. The home above.",
    rooms=dict(
        cons=R("PATIENTS\nor PLANS", .5, .5, 4.9, 4.3), entry=R("ENTRY", 5.4, .5, 7.2, 4.3),
        med=R("STORE", 7.7, .5, 10.2, 4.3), slave=R("SERVANT", 10.7, .5, 13.3, 4.3)),
    doors=[("entry", "S", 6.3, 1.1), ("cons", "S", 2.0, 1.0), ("cons", "entry", 1.5, .9), ("med", "entry", 1.5, .9), ("slave", "med", 2.4, .9)],
    windows=[("cons", "S", 3.9, .6), ("slave", "S", 12, .4)],
    stairs=[(5.45, 2.9, 7.15, 7.0, "S>N")], cist=[], oven=[],
    rooms2=dict(
        court=R("COURT", .5, 4.8, 9.2, 8.6, "court", lx=.25, ly=.3), porch=R("PORCH", .5, 8.6, 9.2, 10.8, "porch"),
        kitchen=R("KITCHEN", 9.7, 4.8, 13.3, 10.8), dine=R("DINING\nROOM", .5, 11.3, 4.4, 15.3),
        hall=R("MAIN HALL\npainted stucco", 4.9, 11.3, 9.9, 15.3), bed=R("ROOM", 10.4, 11.3, 13.3, 15.3)),
    doors2=[("kitchen", "court", 7.6, .9), ("dine", "porch", 2.6, 1.1), ("hall", "porch", 7.0, 1.5), ("bed", "hall", 13.3, .9)],
    windows2=[("hall", "porch", 5.5, .6), ("dine", "W", 13.3, .5), ("bed", "E", 13.3, .5), ("kitchen", "E", 7.8, .5)],
    cols2=[(2.7, 8.6), (4.85, 8.6), (7.0, 8.6)], cist2=[(1.3, 5.6)], oven2=[(12.7, 5.5)], well=(5.4, 4.5, 7.2, 7.1))


def opening(h, rooms, o, lo=0):
    """The rectangle an opening cuts through the wall, after checking it crosses just one wall."""
    a, b, at, w = o[:4]
    A = rooms[a]
    W, D = h["size"]
    if b in "SNEW":
        B = dict(S=dict(x0=0, x1=W, y0=-9, y1=0), N=dict(x0=0, x1=W, y0=D, y1=D + 9),
                 W=dict(x0=-9, x1=0, y0=0, y1=D), E=dict(x0=W, x1=W + 9, y0=0, y1=D))[b]
    else:
        B = rooms[b]
    gx = max(A["x0"], B["x0"]) - min(A["x1"], B["x1"])
    gy = max(A["y0"], B["y0"]) - min(A["y1"], B["y1"])
    if gy > 0 and gx < 0:
        l, r = max(A["x0"], B["x0"]), min(A["x1"], B["x1"])
        box = (at - w / 2, min(A["y1"], B["y1"]), at + w / 2, max(A["y0"], B["y0"]))
        gap = gy
    elif gx > 0 and gy < 0:
        l, r = max(A["y0"], B["y0"]), min(A["y1"], B["y1"])
        box = (min(A["x1"], B["x1"]), at - w / 2, max(A["x0"], B["x0"]), at + w / 2)
        gap = gx
    else:
        raise SystemExit(f"{h['title']}: {a} and {b} are not side by side ({gx:.2f}, {gy:.2f})")
    if gap > h["wall"] + .11 or at - w / 2 < l - .001 or at + w / 2 > r + .001:
        raise SystemExit(f"{h['title']}: opening {a}-{b} at {at} does not fit: wall {gap:.2f}, free {l:.2f} to {r:.2f}")
    return box


def check(h):
    bad = []
    for rk, dk, wk, start in (("rooms", "doors", "windows", None), ("rooms2", "doors2", "windows2", "court")):
        if rk not in h:
            continue
        rooms, near = h[rk], {}
        names = list(rooms)
        for i, a in enumerate(names):
            A = rooms[a]
            if A["x0"] < h["wall"] - .01 or A["y0"] < h["wall"] - .01 or A["x1"] > h["size"][0] - h["wall"] + .01 or A["y1"] > h["size"][1] - h["wall"] + .01:
                bad.append(f"{a} runs into the outer wall")
            for b in names[i + 1:]:
                B = rooms[b]
                gx = max(A["x0"], B["x0"]) - min(A["x1"], B["x1"])
                gy = max(A["y0"], B["y0"]) - min(A["y1"], B["y1"])
                g = max(gx, gy)
                if g < -.001:
                    bad.append(f"{a} overlaps {b}")
                elif g < .001 and min(gx, gy) < -.5:
                    near.setdefault(a, set()).add(b); near.setdefault(b, set()).add(a)   # court and its porch
                elif g < .44 and min(gx, gy) < 0:
                    bad.append(f"thin wall between {a} and {b}: {g:.2f}")
        street = set()
        boxes = []
        h[dk] = [d for d in h[dk] if d[3]]
        for d in h[dk]:
            boxes.append(opening(h, rooms, d))
            if d[1] in "SNEW":
                street.add(d[0])
            else:
                near.setdefault(d[0], set()).add(d[1]); near.setdefault(d[1], set()).add(d[0])
        for w in h[wk]:
            opening(h, rooms, w)
        seen = {start} if start else set(list(street)[:1]) | street
        todo = list(seen)
        while todo:
            for n in near.get(todo.pop(), ()):
                if n not in seen:
                    seen.add(n); todo.append(n)
        bad += [f"no way into {n}" for n in names if n not in seen]
        for x0, y0, x1, y1, _ in h["stairs"]:
            if rk == "rooms2":
                continue
            for d, b in zip(h[dk], boxes):
                if x0 < b[2] + .25 and b[0] - .25 < x1 and y0 < b[3] + .7 and b[1] - .7 < y1 and "up" not in h:
                    bad.append(f"steps in front of the door {d[0]}-{d[1]}")
        for r in rooms.values():
            if r["kind"] == "room" and r["label"] and min(r["x1"] - r["x0"], r["y1"] - r["y0"]) > 4.65:
                bad.append(f"{r['label']}: roof beams over 4.65 m")
    W, D = h["size"]
    if h.get("off"):
        W, D = W + .035 * D / 2, D + .018 * W / 2   # the slant widens the back and lowers one corner
    if W > h["lot"][0] or D > h["lot"][1]:
        bad.append("larger than the lot")
    return bad


def plan(dr, ox, oy, h, upper=False, mirror=False, small=False):
    W, D = h["size"]
    sk = (lambda x, y: (x + .035 * (y - D / 2) * (x / W) - .01 * y, y + .018 * (x - W / 2) * (1 - y / D))) if h.get("off") else (lambda x, y: (x, y))

    def P(x, y):
        x, y = sk(x, y)
        if mirror:
            x = W - x
        return ox + x * S, oy + (D - y) * S

    def quad(b, c, line=None):
        x0, y0, x1, y1 = b
        dr.polygon([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], fill=c, outline=line)

    sfx = "2" if upper else ""
    rooms = h["rooms" + sfx]
    if "up" in h:
        u = h["up"]
        quad((0, u - .2, W, D) if upper else (0, 0, W, u + .3), WALL)
        if upper:
            quad((0, 0, W, u - .2), ROOF)
            for b in ((0, 0, W, .3), (0, 0, .3, u), (W - .3, 0, W, u)):
                quad(b, (203, 185, 142))
    else:
        quad((0, 0, W, D), WALL)
    for r in rooms.values():
        b = (r["x0"], r["y0"], r["x1"], r["y1"])
        quad(b, dict(room=FLOOR, court=YARD, porch=PORCH, peri=PORCH)[r["kind"]])
        if r["kind"] == "peri":
            quad(r["open"], YARD)
        if r["kind"] in ("court", "peri"):
            x0, y0, x1, y1 = r.get("open", b)
            n = 1
            while x0 + n * .8 < x1:
                dr.line([P(x0 + n * .8, y0), P(x0 + n * .8, y1)], fill=(214, 204, 181), width=1); n += 1
            n = 1
            while y0 + n * .8 < y1:
                dr.line([P(x0, y0 + n * .8), P(x1, y0 + n * .8)], fill=(214, 204, 181), width=1); n += 1
    for d in h["doors" + sfx]:
        quad(opening(h, rooms, d), DOOR)
    for w in h["windows" + sfx]:
        quad(opening(h, rooms, w), WIN)
    if upper:
        x0, y0, x1, y1 = h["well"]
        quad((x0 - .2, y0, x1 + .2, y1), (203, 185, 142)); quad(h["well"], (110, 104, 94))
    for x0, y0, x1, y1, way in h["stairs"]:
        if upper:
            y0 = max(y0, h["up"])
        quad((x0, y0, x1, y1), (196, 196, 190))
        ver = way in ("S>N", "N>S")
        a, b = (y0, y1) if ver else (x0, x1)
        n = max(3, round((b - a) / .3))
        for i in range(0, n, 2):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            quad((x0, p, x1, q) if ver else (p, y0, q, y1), STAIR)
        m, e = ((x0 + x1) / 2, a + .25), ((x0 + x1) / 2, b - .2)
        if not ver:
            m, e = (a + .25, (y0 + y1) / 2), (b - .2, (y0 + y1) / 2)
        if way in ("E>W", "N>S"):
            m, e = e, m
        dr.line([P(*m), P(*e)], fill=INK, width=3)
        (px, py), (mx, my) = P(*e), P(*m)
        L = ((px - mx) ** 2 + (py - my) ** 2) ** .5
        ux, uy = (px - mx) / L, (py - my) / L
        dr.polygon([(px + ux * 4, py + uy * 4), (px - ux * 9 - uy * 6, py - uy * 9 + ux * 6), (px - ux * 9 + uy * 6, py - uy * 9 - ux * 6)], fill=INK)
    for x0, y0, x1, y1 in (() if upper else h.get("pool", ())):
        quad((x0 - .15, y0 - .15, x1 + .15, y1 + .15), (168, 166, 158)); quad((x0, y0, x1, y1), POOL)
        for i in range(7):
            quad((x0, y0 + i * .2, x1, y0 + i * .2 + .1), (176, 206, 224))

    def dot(x, y, r, c, line=None):
        px, py = P(x, y)
        dr.ellipse([px - r * S, py - r * S, px + r * S, py + r * S], fill=c, outline=line)
    for x, y in h.get("cols" + sfx, ()):
        dot(x, y, .24, COL)
    for x, y in h.get("cist" + sfx, ()):
        dot(x, y, .33, (168, 166, 158)); dot(x, y, .2, CIST)
    for x, y in h.get("oven" + sfx, ()):
        dot(x, y, .38, (242, 196, 154), (214, 150, 100))
    for r in rooms.values():
        if not r["label"]:
            continue
        f1, f2 = font(17 if not small else 17), font(15)
        x0, y0, x1, y1 = r["x0"], r["y0"], r["x1"], r["y1"]
        lines = r["label"].split("\n")
        if r["kind"] != "porch":
            lines.append(f"{x1 - x0:.1f} x {y1 - y0:.1f} m")
        cy = y0 + (y1 - y0) * (1 - r.get("ly", .5))
        cx = x0 + (x1 - x0) * r.get("lx", .5)
        px, py = P(cx, cy)
        if r["kind"] in ("court", "peri") and "open" in r:
            px, py = P((r["open"][0] + r["open"][2]) / 2, (r["open"][1] + r["open"][3]) / 2)
        py -= len(lines) * 10
        for i, t in enumerate(lines):
            f = f2 if i and i == len(lines) - 1 and r["kind"] != "porch" else f1
            tw = dr.textlength(t, font=f)
            if tw > (x1 - x0) * S - 4:
                f = font(13); tw = dr.textlength(t, font=f)
            dr.text((px - tw / 2, py + i * 20), t, font=f, fill=INK)
    if "up" in h and upper:
        t = "roofs of the lower rooms, a terrace with a parapet"
        px, py = P(W / 2, 2.4)
        dr.text((px - dr.textlength(t, font=font(16)) / 2, py), t, font=font(16), fill=INK)


KEY = [(DOOR, "door"), (WIN, "window, or shop counter"), (YARD, "open to the sky"), (PORCH, "roofed porch"), (COL, "column"),
       (CIST, "cistern mouth"), (POOL, "pool, steps on the south"), ((242, 196, 154), "oven"), (STAIR, "steps to the roof, arrow goes up")]


def sheet(name, title, sub, rows, width, skip=()):
    """rows: list of rows; each row a list of house names. Two-level houses take two places."""
    pad, top = 60, 170
    heights = [max(H[n]["size"][1] for n in row) * S + 150 for row in rows]
    im = Image.new("RGB", (width, int(top + sum(heights) + 110)), BG)
    dr = ImageDraw.Draw(im)
    dr.text((pad, 34), title, font=font(46), fill=INK)
    dr.text((pad, 98), sub, font=font(24), fill=INK)
    y = top
    for row, hh in zip(rows, heights):
        x = pad
        for n in row:
            h = H[n]
            W, D = h["size"]
            small = W < 9
            dr.text((x, y), h["title"], font=font(21 if small else 27, True), fill=INK)
            sz = f"{W:.1f} x {D:.1f} m. "
            words, line, ly = (sz + h["note"]).split(), "", y + 36
            maxw = (W * (2 if "up" in h else 1) + 1) * S
            for w in words + [None]:
                if w is None or dr.textlength(line + " " + w, font=font(18)) > maxw:
                    dr.text((x, ly), line.strip(), font=font(18), fill=INK); ly += 22; line = ""
                line += " " + (w or "")
            base = y + 104 + (max(H[m]["size"][1] for m in row) - D) * S
            if "up" in h:
                plan(dr, x, base, h); plan(dr, x + (W + 1.6) * S, base, h, upper=True)
                t = "solid ground behind"
                dr.text((x + W * S / 2 - 80, base + D * S * .5), t, font=font(18), fill=(130, 124, 112))
                dr.text((x, base + D * S - h["up"] * S - 46), "AT THE STREET", font=font(19, True), fill=INK)
                dr.text((x + (W + 1.6) * S, base - 26), "UPPER LEVEL, 3 m higher", font=font(19, True), fill=INK)
                x += (2 * W + 3.6) * S
            else:
                plan(dr, x, base, h, small=small)
                x += (W + (1.6 if small else 2.0)) * S
        y += hh
    x = pad
    for c, t in KEY:
        if t in skip:
            continue
        if x + 34 + dr.textlength(t, font=font(18)) > width - pad:
            x, y = pad, y + 32
        dr.rectangle([x, y + 30, x + 26, y + 50], fill=c); dr.text((x + 34, y + 29), t, font=font(18), fill=INK)
        x += 34 + dr.textlength(t, font=font(18)) + 34
    out = ROOT / "renders" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    print(out, im.size)


fail = False
for n, h in H.items():
    b = check(h)
    fail |= bool(b)
    rr = [r for r in h["rooms"].values()] + [r for r in h.get("rooms2", {}).values()]
    print(n, "OK" if not b else b, "rooms", sum(r["kind"] == "room" and bool(r["label"]) for r in rr),
          "court", [round((r["x1"] - r["x0"]) * (r["y1"] - r["y0"]), 1) for r in rr if r["kind"] in ("court", "peri")])
if __name__ == "__main__":
    sub = "The street is at the bottom. Every house also gets a mirror image."
    sheet("type_f/plans.png", "Large town houses for Magdala", sub, [["F1", "F2"]], 1950, ("column", "pool")[:0])
    sheet("type_g/plans_large.png", "Greek homes for Hippos: the four larger houses", sub, [["G1", "G2"], ["G3", "G4"]], 1830, ("pool, steps on the south",))
    sheet("type_g/plans_small.png", "Greek homes: five small town houses of 7.2 x 8 m", sub, [["S1", "S2", "S3"], ["S4", "S5"]], 1340, ("pool, steps on the south",))
    sheet("type_g/plans_two_levels.png", "Greek homes on the Tiberias hillside, on two levels", sub + " Uphill is at the top.", [["T4"], ["T5"]], 1940, ("pool, steps on the south",))
    sys.exit(fail)
