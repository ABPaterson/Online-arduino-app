"""Print colour for every piece: visible pieces keep their colour, hidden ones use any spare filament.

Checked against LEGO's building instructions for 75371 (booklet 6477874).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
KEEP = {"Dark Brown", "Reddish Brown", "Black", "Dark Orange", "Dark Red", "Trans-Red"}
VISIBLE = {                                   # the only pieces of these colours that show
    "White": {"93094", "41677"},              # teeth
    "Light Bluish Gray": {"99563", "3070b", "35787"},   # bandolier, base corners
}
AS_BLACK = {"Dark Bluish Gray"}               # joints and links that peek out; not worth their own spool
SKIP = {"80130"}                              # ribbon: real fabric


def plan():
    for r in json.load(open(os.path.join(HERE, "parts_75371.json"))):
        if r["spare"] or r["part"] in SKIP:
            continue
        c = r["color"]
        if c in AS_BLACK:
            out = "Black"
        elif c in KEEP or r["part"] in VISIBLE.get(c, ()):
            out = c
        else:
            out = "Spare"
        yield {**r, "print": out}
