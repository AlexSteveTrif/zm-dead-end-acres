"""Read and write .map files, the text files Radiant saves.

A map is a list of entities. Entity 0 is the world itself, and every plain block belongs to it.
The rest are things like spawns, triggers and doors. Some of those have blocks of their own.
"""
import re
import uuid
from itertools import combinations

HEADER = 'iwmap 4\n"script_startingnumber" 0\n"000_Global" flags expanded  active\n"The Map" flags expanded \n'
IDS = uuid.UUID("5d0b6a5e-7c1f-4f0e-9b7e-2f6c3c1d8a41")
POINT = r"\(\s*(\S+)\s+(\S+)\s+(\S+)\s*\)"
FACE = re.compile(rf"^\s*{POINT}\s*{POINT}\s*{POINT}\s*(\S+)\s")
KEY = re.compile(r'(?m)^"([^"]+)"\s+"([^"]*)"')


def new_id(name):
    """Radiant gives everything an id. Making ours from a name keeps them the same every time."""
    return "{" + str(uuid.uuid5(IDS, name)).upper() + "}"


# --- Writing ------------------------------------------------------------------------------

def block(name, box, paint):
    """One box: (x1, y1, z1, x2, y2, z2). paint is one texture, or three: top, sides, bottom."""
    x1, y1, z1, x2, y2, z2 = box
    top, side, bottom = (paint,) * 3 if isinstance(paint, str) else paint
    faces = [  # three corners of each side, in the order Radiant writes them
        ((x2, y2, z1), (x1, y2, z1), (x1, y1, z1), bottom),
        ((x1, y1, z2), (x1, y2, z2), (x2, y2, z2), top),
        ((x1, y1, z2), (x2, y1, z2), (x2, y1, z1), side),
        ((x2, y1, z2), (x2, y2, z2), (x2, y2, z1), side),
        ((x2, y2, z2), (x1, y2, z2), (x1, y2, z1), side),
        ((x1, y2, z2), (x1, y1, z2), (x1, y1, z1), side),
    ]
    out = f'{{\n guid "{new_id(name)}"\n'
    for *corners, texture in faces:
        size = 128 if texture.startswith("script_") else 64
        points = " ".join("( {:g} {:g} {:g} )".format(*c) for c in corners)
        out += f" {points} {texture} {size} {size} 0 0 0 0 lightmap_gray 16384 16384 0 0 0 0\n"
    return out + "}\n"


def numbered(blocks):
    return "".join(f"// brush {n}\n{b}" for n, b in enumerate(blocks))


def entity(name, keys, blocks=()):
    """keys are the settings Radiant shows in its entity window."""
    settings = "".join(f'"{k}" "{v}"\n' for k, v in keys.items())
    return f'{{\nguid "{new_id(name)}"\n{settings}{numbered(blocks)}}}\n'


def document(entities, header=HEADER):
    return header + "".join(f"// entity {n}\n{e}" for n, e in enumerate(entities))


# --- Reading and changing -----------------------------------------------------------------

def split(text):
    """The header, then the text of each entity."""
    header, *entities = re.split(r"(?m)^// entity \d+ *\n", text)
    return header, entities


def settings(entity_text):
    """The part of an entity before its blocks."""
    return re.split(r"(?m)^// brush |^\}", entity_text)[0]


def keys_of(entity_text):
    return dict(KEY.findall(settings(entity_text)))


def with_keys(entity_text, changes):
    head = settings(entity_text)
    rest = entity_text[len(head):]
    for key, value in changes.items():
        line = f'"{key}" "{value}"'
        head, found = re.subn(rf'(?m)^"{re.escape(key)}"\s+"[^"]*"', lambda m: line, head)
        if not found:
            head += line + "\n"
    return head + rest


def with_blocks(entity_text, blocks):
    """The same entity, with these blocks in place of its own."""
    return settings(entity_text) + numbered(blocks) + "}\n"


def blocks_of(entity_text):
    """Each block as (corners, textures). The file only stores the sides, so find where they meet."""
    found = []
    for part in re.split(r"(?m)^// brush \d+ *\n", entity_text)[1:]:
        planes, textures = [], []
        for line in part.splitlines():
            m = FACE.match(line)
            if m:
                a, b, c = (tuple(float(m[i + k]) for k in range(3)) for i in (1, 4, 7))
                out = cross(minus(a, b), minus(c, b))  # points away from the block
                planes.append((out, dot(out, a)))
                textures.append(m[10])
        corners = set()
        for (n1, d1), (n2, d2), (n3, d3) in combinations(planes, 3):
            size = dot(n1, cross(n2, n3))
            if size:
                u, v, w = cross(n2, n3), cross(n3, n1), cross(n1, n2)
                p = tuple((d1 * u[k] + d2 * v[k] + d3 * w[k]) / size for k in range(3))
                if all(dot(n, p) <= d + 1e-3 * dot(n, n) ** 0.5 for n, d in planes):
                    corners.add(tuple(round(v, 3) + 0.0 for v in p))
        found.append((corners, textures))
    return found


def bounds(corners):
    """(x1, y1, z1, x2, y2, z2) around some corners."""
    return tuple(f(c[k] for c in corners) for f in (min, max) for k in range(3))


def minus(a, b):
    return tuple(p - q for p, q in zip(a, b))


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
