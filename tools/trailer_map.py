"""Draw a map with a numbered address on every trailer, for talking about changes to them.

Run from the project folder:  py tools/trailer_map.py

Writes docs/trailer-map.svg, and docs/trailer-map.png if Microsoft Edge is installed.
Positions come from tools/layout.py and colours from tools/looks.py, so run it again after moving
or repainting a trailer. Numbers belong to names, not places: they stay put when a trailer moves.
Down the lane from the north, odd numbers are on the west side and even numbers on the lake side.
Give a new trailer the next free number and never reuse an old one.
These are only on this map. The small numbers by the doors in the game come from tools/clutter.py.
"""
import subprocess
import tempfile
from pathlib import Path

import layout as L
import looks as K

SVG_FILE = L.ROOT / "docs" / "trailer-map.svg"
PNG_FILE = SVG_FILE.with_suffix(".png")
EDGE = [Path(p) / "Microsoft/Edge/Application/msedge.exe" for p in ("C:/Program Files (x86)", "C:/Program Files")]

GROUPS = [  # the side each group's fronts are on, then number: trailer
    ("West side of the lane", "E", {"1": "Lahey and Randy's", "3": "Lucy and Sarah's", "5": "Julian's", "5A": "Julian's addition", "7": "Jacob's", "9": "J-Roc's", "11": "Donny's"}),
    ("Lake side of the lane", "W", {"2": "Barb's", "4": "Marguerite's", "6": "Cory and Trevor's", "8": "Ray's old trailer", "10": "Tyrone's", "12": "Phil Collins'", "14": "Mrs. Peterson's"}),
    ("Entrance road", "N", {"15": "Sam Losco's", "16": "For rent", "17": "For rent too"}),
    ("Low Rent Lane and the Dump", "E", {"18": "The Ice Box", "19": "Wattie's", "20": "Suds and Snacks", "21": "For rent, as is", "22": "High Rent"}),
]
ADDRESS = {name: (number, "S" if number == "5A" else front) for _, front, group in GROUPS for number, name in group.items()}
SHORT = {"Julian's addition": "Addition", "For rent too": "For rent", "For rent, as is": "For rent"}
PLAIN = {"Julian's addition": ("bare plywood", "#c29a68"), "For rent": ("bare metal", "#a3a9ad")}
WIDE, TALL = 8400, 6016
TOP, BOTTOM = 2880, 2880 - TALL


def colour(name):
    """What a trailer is painted, in a word and as a colour."""
    if name in PLAIN:
        return PLAIN[name]
    key = K.siding(name)[4:]  # drop our "dea_"
    return key.split("_")[1], "#" + "".join(f"{round(255 * v):02x}" for v in K.TINTS[key][1:])


def plate(s, x, y, number, wide=176, tall=150):
    s.rect(x - wide / 2, y - tall / 2, x + wide / 2, y + tall / 2, "#ffffff", L.INK, 12, rx=18)
    s.text(x, y - tall * .03, number, tall * .84, L.INK, weight=800)


def address(s, b):
    """The number at the front end of a trailer, and whose it is along the rest."""
    number, front = ADDRESS[b.name]
    x, y = (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    word, paint = colour(b.name)
    ink = "#ffffff" if sum(int(paint[k:k + 2], 16) for k in (1, 3, 5)) < 400 else L.INK
    at, name = {"E": ((b.x2 - 108, y), (x - 90, y)), "W": ((b.x1 + 108, y), (x + 90, y)),
                "N": ((x, b.y2 - 96), (x, y - 80)), "S": ((x, b.y1 + 96), (x, y + 80))}[front]
    size = 38 if number == "5A" else 60 if len(b.name) > 14 else 72
    if front in "EW" and b.x2 - b.x1 < 500:  # half a trailer, so everything on it is smaller
        plate(s, b.x2 - 76, y, number, 124, 106)
        s.text((b.x1 + b.x2 - 138) / 2, y, SHORT.get(b.name, b.name), 42, ink, weight=700)
        return
    plate(s, *at, number)
    s.text(*name, SHORT.get(b.name, b.name), size, ink, weight=700, turn=-90 if front in "NS" else 0)


def picture():
    boxes = {b.name: b for b in L.TRAILERS}
    assert sorted(boxes) == sorted(ADDRESS), "Every trailer needs one number in GROUPS"
    s, x0 = L.Svg(), L.VX
    s.add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {L.VTOP - TOP} {WIDE} {TALL}" font-family="{L.FONT}" role="img" '
          'aria-label="Map of Sunnyvale with a numbered address on every trailer">')
    s.rect(x0, BOTTOM, x0 + WIDE, TOP, "#ffffff")
    L.land(s)
    for b in L.PROPS:
        if b.kind != "porch":
            s.rect(*b[1:5], "#75808a", more='opacity="0.35"')
    for b in L.RAISED + L.STEPS + [b for b in L.PROPS if b.kind == "porch"]:
        s.rect(*b[1:5], "#cda67c", "#7a5230", 8)
    for b in L.TRAILERS:
        s.rect(*b[1:5], colour(b.name)[1], L.INK, 16)
    for _, *r in L.DOORWAYS:
        s.rect(*r, "#ffffff", "#ffffff", 14)
    for r in L.WINDOWS.values():
        s.rect(*r, L.RED, L.RED, 18)
    for g in L.GUNS:
        s.dot(g.x, g.y, 34, "#343a40", "G", 40)
    for d in L.DOORS:
        s.rect(*d[4:8], L.ORANGE, more='opacity="0.75"')
    for b in L.TRAILERS:
        address(s, b)
    for z, x, y, turn in (("start_zone", 0, 330, -90), ("row_zone", 0, -1130, -90), ("gate_zone", -1856, 850, 0), ("field_zone", -1888, -1350, 0), ("office_zone", -800, 1960, 0),
                          ("docks_zone", 1380, 1500, 0), ("lane_zone", -1500, -2412, 0), ("dump_zone", 24, -2068, 0), ("still_zone", 1600, -2720, 0), ("camp_zone", -1856, 2330, 0)):
        zone = next(q for q in L.ZONES if q.key == z)
        s.text(x, y, zone.name, 80, "#52606d", weight=600, turn=turn, halo=zone.colour)

    # The key, down the right
    x, y = 2620, 2640
    s.text(x, y, "Sunnyvale addresses", 170, L.INK, "start", 800)
    y -= 170
    s.text(x, y, "North is up. Each number is at the front of its trailer.", 78, "#52606d", "start")
    y -= 90
    for title, _, group in GROUPS:
        y -= 110
        s.text(x, y, title, 88, L.INK, "start", 800)
        y -= 40
        for number, name in group.items():
            y -= 100
            word, paint = colour(name)
            b = boxes[name]
            plate(s, x + 65, y, number, 130, 96)
            s.rect(x + 160, y - 36, x + 290, y + 36, paint, L.INK, 6)
            s.text(x + 340, y, name, 78, L.INK, "start", 600)
            inside = {"open": "Walk-in", "burned": "Burned"}.get(b.kind, "Closed")
            s.text(x + 1290, y, word.capitalize(), 72, "#3e4c59", "start")
            s.text(x + 1860, y, inside, 72, "#3e4c59", "start")
            s.text(x + 2240, y, f"{(b.x2 - b.x1) / 12:.0f} x {(b.y2 - b.y1) / 12:.0f} ft", 72, "#3e4c59", "start")
            y -= 20
        y -= 40
    y -= 100
    marks = [("#ffffff", "Doorway you can use"), ("#cda67c", "Steps, porch or deck"), (L.RED, "Window zombies climb out of"), (L.ORANGE, "Door you buy")]
    for k, (paint, words) in enumerate(marks):
        cx, cy = x + k % 2 * 1400, y - k // 2 * 110
        s.rect(cx, cy - 32, cx + 110, cy + 32, paint, L.INK, 6)
        s.text(cx + 150, cy, words, 72, L.INK, "start")
    y -= 220
    s.dot(x + 55, y, 42, "#343a40", "G", 50)
    s.text(x + 150, y, "Gun on a wall", 72, L.INK, "start")
    s.add("</svg>")
    return "\n".join(s.out) + "\n"


def main():
    SVG_FILE.write_text(picture(), encoding="utf-8", newline="\n")
    print("Wrote", SVG_FILE.relative_to(L.ROOT))
    edge = next((e for e in EDGE if e.exists()), None)
    if not edge:
        print("Microsoft Edge is not installed, so there is no .png this time")
        return
    w, h = WIDE // 4, TALL // 4
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / "map.html"
        page.write_text(f'<style>body{{margin:0}}img{{display:block;width:{w}px;height:{h}px}}</style><img src="{SVG_FILE.as_uri()}">', encoding="utf-8")
        shot = Path(tmp) / "map.png"
        subprocess.run([edge, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={tmp}/edge", f"--window-size={w},{h}",
                        f"--screenshot={shot}", page.as_uri()], check=True, capture_output=True, timeout=90)
        PNG_FILE.write_bytes(shot.read_bytes())
    print("Wrote", PNG_FILE.relative_to(L.ROOT))


if __name__ == "__main__":
    main()
