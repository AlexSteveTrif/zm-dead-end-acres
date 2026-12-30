"""Everything about light: the sun, the sky, how much the picture may brighten and darken, contrast, haze, sun rays, lamps and probes.

  py tools/light.py        puts the sun's settings in the main map file, map/zm_dead_end_acres.map. Only needed after a change to
                           MAIN_SUN below. Run sync.ps1 from-game first, and map-to-game after it, with Radiant closed

The recipe is Treyarch's own. Two of its sunny maps come with the Mod Tools, under map_source/_prefabs/mp, and its guides are in
docs_modtools. The sun and the sky are set up like Redwood's, another forest late in the afternoon. Lamps, the sun and the
sky all count in stops: one more is twice as bright. tools/looks.py puts all of this on the map, and tools/art.py writes
the sun and the sky for the Mod Tools. See it with:  py tools/preview/render.py
"""
import sys
from collections import deque
from math import ceil

import layout as L
import mapfile as M

MAIN = L.ROOT / "map" / "zm_dead_end_acres.map"

# --- The sun and the sky ------------------------------------------------------------------
# It shines from the south-west, so the fronts of the trailers and most of the signs are in the sun. 144 is 36 degrees up.
# The sky is Treyarch's default day, turned by the same amount, so the bright spot in the clouds is where the sun is.
YAW, STEP = 228, 6  # which way the sun is, and how much contrast: 0 is none, 15 is a lot
SKY = {"sky": ("mtl_skybox_default_day", dict(skyRotation=(75 - (YAW - 150)) % 360, skyStops=11.1))}
SKYBOX = {"skybox": ("skybox_default_day", dict(skinOverride=r"mtl_skybox_default dea_sky\r\n"))}
# How bright the picture may get, in stops. Treyarch keeps this narrow, a little round the sun's own number, so a room stays darker
# than the yard, the yard doesn't turn white from inside, and lamps, eyes and power-ups glow
EYES = dict(ev=11.5, evcmp=0, evmin=10, evmax=12, skyboxmodel="dea_skybox")
SUN = {
    "afternoon": ("default_day", dict(EYES, pitch=144, yaw=YAW, stops=12.75, colorSRGB="1 0.93 0.80 1")),  # what bounces round the park. A stop brighter, so the shade isn't black
    "afternoon_now": ("default_day", dict(EYES, pitch=144, yaw=YAW, stops=11.5, colorSRGB="1 0.905 0.735 1")),  # what you see
}
HAZE, RAYS = "mp_sector_atmospheric", "mp_sector_01_vol"  # far things go soft and pale, and the sun makes beams between the trees

# --- Lamps and probes: the same settings as in Treyarch's maps ----------------------------
LIGHT = {"classname": "light", "PRIMARY_NOSHADOWMAP": 0, "PRIMARY_TYPE": "PRIMARY_OMNI", "_color": "1 0.88 0.72", "animmode": "loop", "animscale": 1, "bulbRadius": 1, "def": "white_light",
         "dirSpan": "100 100 100", "falloffdistance": 24, "far_edge": .9, "fov_outer": 115, "stops": 11.9, "ENABLE_FALLOFF": 1, "client_server": "ClientSide", "def_tile": "1 1", "excludeDedicated": "Off",
         "name": "light", "penumbraRadius": 3, "radius": 320, "roundness": 1, "shadowUpdate": "Never", "shadowmapScale": 1, "superellipse": "0.75 1 0.75 1", "bake_intensity_scale": 1,
         **{f"lightingstate{n}": 1 for n in range(1, 5)}, "spawnflags": 66}
# A probe sees what is round it, and lights everything in its box with that: bounced light, shade in the corners and reflections
PROBE = {"classname": "reflection_probe", "ao_power": 1, "ao_range": 8, "exploderFade": 1, "grid_density": 0, "resolution": "4x", "adaptive_quality_boost": "Off", "ao_strength": 1,
         "ao_strength_double_sided": .5, "blend_maxs": "3 3 3", "blend_mins": "3 3 3", "box": 1, "client_server": "ClientSide", "debugColor": "1 1 1", "high_detail": 1, "in_play_space": 1,
         "inpaint_occluded_rays": 1, "name": "probe", "placement_offset": 72}
INDOORS = {"brightnessAdjust": 2}  # rooms get twice the light that comes in, Treyarch's starting point for them
WIDE, OVER, SOFT, HIGH = 720, 96, 72, 300  # outdoors: the widest a box gets, how far it reaches past its own ground, how gently it fades there, and how high above its eye it goes


def clearance(grid):
    """How far every open square of the park is from the nearest thing in the way."""
    far = [[0 if not open_ else None for open_ in row] for row in grid]
    line = deque((i, j) for j, row in enumerate(far) for i, v in enumerate(row) if v == 0)
    while line:
        i, j = line.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < L.GW and 0 <= b < L.GH and far[b][a] is None:
                far[b][a] = far[j][i] + 8
                line.append((a, b))
    return far


def outdoors():
    """Where the probes outdoors go: (where it looks from, the low corner of its box, the high corner). Together they cover every
    place you can walk, and each one looks from the most open spot near its middle, never from inside something."""
    far, found = clearance(L.walk_grid([d.n for d in L.DOORS])), []
    for zone in L.ZONES:
        for x1, y1, x2, y2 in zone.ground:
            if min(x2 - x1, y2 - y1) < 100:
                continue  # a narrow strip, which the box beside it reaches over
            n, m = ceil((x2 - x1) / WIDE), ceil((y2 - y1) / WIDE)
            for i in range(n):
                for j in range(m):
                    a1, a2, b1, b2 = x1 + (x2 - x1) * i / n, x1 + (x2 - x1) * (i + 1) / n, y1 + (y2 - y1) * j / m, y1 + (y2 - y1) * (j + 1) / m
                    best = None
                    for x in range(int(a1) + 16, int(a2) - 8, 16):
                        for y in range(int(b1) + 16, int(b2) - 8, 16):
                            c, r = L.cell(x, y)
                            free = far[r][c] if 0 <= c < L.GW and 0 <= r < L.GH else 0
                            if free and free >= 24:
                                score = min(free, 140) - .35 * (abs(x - (a1 + a2) / 2) + abs(y - (b1 + b2) / 2))
                                best = max(best or (score, x, y), (score, x, y))
                    if best:
                        eye = best[1], best[2], round(L.floor_at(best[1], best[2])) + 84
                        found.append((eye, (a1 - OVER, b1 - OVER, -40), (a2 + OVER, b2 + OVER, eye[2] + HIGH)))
    return found


def probe(name, eye, low, high, fade, **more):
    """One probe. fade is how gently it blends with its neighbours: along, across, down and up."""
    side = lambda v: " ".join(f"{c:g}" for c in v)
    return M.entity(name, {**PROBE, **more, "origin": side(eye), "size_min": side(e - c for e, c in zip(eye, low)), "size_max": side(c - e for e, c in zip(eye, high)),
                           "blend_mins": side((fade[0], fade[1], fade[2])), "blend_maxs": side((fade[0], fade[1], fade[3]))})


def extras(s, world):
    """The light that belongs to the whole park. world is as far as anything goes."""
    x1, y1, x2, y2 = world
    states = {"LIGHTSTATE_1": 1, "LIGHTSTATE_2": 0, "LIGHTSTATE_3": 0, "LIGHTSTATE_4": 0}
    everywhere = lambda name, paint, top: [M.block(name, (x1 + 8, y1 + 8, -120, x2 - 8, y2 - 8, top), paint)]
    s.things.append(M.entity("looks haze", {"classname": "volume_worldfog", "BANK_1": 1, "BANK_2": 1, "BANK_3": 1, "DISABLE_FOG": 0, "ENABLE_SUN_FOG": 1, "AUTO_PRIORITY": 1, **states,
                                            "fsi": HAZE, "fsi_1": HAZE, "fsi_2": HAZE, "fsi_3": HAZE, "fsi_4": "default", "fogtime": 1, "spawnflags": 6663}, everywhere("looks haze", "fog", 1528)))
    s.things.append(M.entity("looks rays", {"classname": "volume_litfog", "BANK_1": 1, "ENABLE_SUN": 1, "ENABLE_LIGHTS": 0, "AUTO_PRIORITY": 1, **states, "ambientColor": "0 0 0", "ambientIntensity": 1,
                                            "fsi": RAYS, "fsi_1": RAYS, "fsi_2": "", "fsi_3": "default", "fsi_4": "default", "fogtime": 1, "spawnflags": 6177}, everywhere("looks rays", "litfog_volume", 1520)))
    s.things.append(M.entity("looks contrast", {"classname": "lut_volume", "BANK_1": 1, "index": STEP, "spawnflags": 1}, everywhere("looks contrast", "lut_volume", 1512)))
    for k, (eye, low, high) in enumerate(outdoors()):
        fade = [min(SOFT, (b - a) * .2) for a, b in zip(low[:2], high[:2])]
        s.things.append(probe(f"probe outdoors {k}", eye, low, high, (*fade, 4, 120), grid_dimensions="32 32 16"))
        s.count["probe"] += 1


# --- The main map file --------------------------------------------------------------------
# The sun volume has to be in the main map. The spot it targets is where the light for everything outside the probes is taken from
MAIN_SUN = {"ssi": "dea_afternoon", "ssi1": "dea_afternoon", "ssi1_runtime_override": "dea_afternoon_now", "grid_density": 64, "shadowSplitCount": 3, "shadowSplitDistance": 1200, "target": "dea_sun_spot"}
SPOT = {"classname": "info_null", "targetname": "dea_sun_spot", "origin": "40 300 230"}


def main_problems(text):
    """What the main map file still has to get from here, in words."""
    found = [M.keys_of(e) for e in M.split(text)[1]]
    sun = next((k for k in found if k.get("classname") == "volume_sun"), {})
    late = [k for k, v in MAIN_SUN.items() if sun.get(k) != str(v)]
    if late or not any(k.get("targetname") == SPOT["targetname"] for k in found):
        return ["The sun in the main map file is out of date. Run  py tools/light.py  and then sync.ps1 map-to-game, with Radiant closed"]
    return []


def main():
    header, entities = M.split(MAIN.read_text(encoding="utf-8"))
    out = []
    for e in entities:
        k = M.keys_of(e)
        if k.get("classname") == "reflection_probe" or k.get("targetname") == SPOT["targetname"]:
            continue  # the template's own probe, which lit one small box in the middle of the lane
        out.append(M.with_keys(e, {a: str(b) for a, b in MAIN_SUN.items()}) if k.get("classname") == "volume_sun" else e)
    out.append(M.entity("sun spot", SPOT))
    MAIN.write_text(M.document(out, header), encoding="utf-8", newline="\r\n")
    print(f"Changed the sun in {MAIN.relative_to(L.ROOT)}. Next: sync.ps1 map-to-game, with Radiant closed.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(__doc__)
    main()
