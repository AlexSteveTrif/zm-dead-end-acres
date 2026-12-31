"""J-Roc's studio, in the trailer you can walk through on Trailer Row. A stage at one end, a desk with two turntables in the middle
and a place to sit at the other end. tools/looks.py puts it on the map.

The turntables, the microphone and the speakers are our own, made with Higgsfield. tools/paint.html has the mural and the posters.
"""
import random

import layout as L
from homes import Room
from looks import own
from places import lamp, string_lights, wire
from yards import Unseen

PURPLE, RED = "0.60 0.26 1", "1 0.16 0.10"


def stage(s, b):
    """Two speakers against the end wall, facing the room, and a microphone in front of them on two milk crates."""
    z = L.floor_at(b.x1 + 4, b.y1 + 4)
    for y, turn in ((b.y1 + 12, 6), (b.y2 - 12, -7)):
        s.prop("dea_party_speaker", b.x1 + 11.6, y, z, turn)
    for k in range(2):
        s.prop("crate_milk_plastic_grey", b.x2 - 7, (b.y1 + b.y2) / 2, z + 12.4 * k, 90 * k + 4, 1.1, False)
    s.prop("dea_microphone", b.x2 - 7, (b.y1 + b.y2) / 2, z + 25, 180)


def desk(s, b):
    """The turntables, a microphone, and what a long night in the studio leaves behind. He stands on the side of the room."""
    z, x, y = L.floor_at(b.x1 + 4, b.y1 + 4) + 33, (b.x1 + b.x2) / 2, (b.y1 + b.y2) / 2
    s.prop("dea_turntables", x - 5, y - 2, z, 270)
    s.prop("dea_microphone", b.x2 - 9, y - 6, z, 262)
    for kind, dx, dy, turn in (("dea_can_red", -43, -9, 0), ("dea_can_green", -40, 3, 40), ("debris_trash_food_box_02", 39, 10, 30)):
        s.prop(kind, x + dx, y + dy, z, turn, 1, False)


def walls(s):
    """The mural behind the stage, gold records over the desk, a brake light that says RECORDING, posters, and coloured lamps."""
    r = Room(s, "J-Roc's")
    q = Unseen(s, random.Random("the roc pile"))
    r.art("roc_mural", "W", 6, 112, 46, None)
    for a in (344, 372, 400):
        r.art("gold_record", "N", a, 21, 62)
    r.art("sign_record", "N", 358, 50, 94)
    r.art("poster_roc", "N", 74, 34, 44)
    r.art("poster_bass", "N", 132, 26, 48)
    r.art("poster_roc", "S", 404, 34, 44)
    r.art("gold_record", "N", 536, 24, 58)
    r.art("poster_bass", "S", 196, 26, 46)
    for a in range(2):  # more foam, either side of the desk, so the neighbours stop knocking
        for k in range(2):
            for up in (40, 67):
                r.hang("N", (262, 444)[a] + 27 * k, 26, up, up + 26, 1.6, own("paint_plum") if (k + (up > 50)) % 2 else own("rubber"))
    lamp(s, r.x1 + 92, r.y1 + 100, r.z + 98, 210, PURPLE, 11.6)
    lamp(s, r.x1 + 384, r.y2 - 26, r.z + 88, 96, RED, 10.6)
    lamp(s, r.x2 - 120, r.y1 + 70, r.z + 98, 190, PURPLE, 11)
    string_lights(q, (r.x2 - 236, r.y2 - 1, r.z + 104), (r.x2 - 4, r.y1 + 6, r.z + 104), 7)
    wire(q, (r.x1 + 34, r.y2 - 3, r.z + .8), (r.x1 + 238, r.y2 - 3, r.z + .8), 0, .5)  # one cable for everything
