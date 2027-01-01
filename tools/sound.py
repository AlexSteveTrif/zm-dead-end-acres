"""Our own sounds. Everything here is made from scratch with sums, so nobody else owns any of it.

    py tools/sound.py                  makes every sound and says what's in it
    py tools/sound.py "H:/...folder"   also puts them in the Mod Tools. tools/art.py does this when sync.ps1 to-game runs it

A sound that goes on for ever has to end exactly where it starts, or you hear a click each time round. So every tone in it fits a
whole number of times. On the map it's played by a looper: see looper() below. The game finds a sound by its name in dea_aliases.csv,
and usermap/sound/zoneconfig/zm_dead_end_acres.szc is what packs that list with the map.
"""
import cmath
import random
import struct
import sys
import wave
from math import pi, sin
from pathlib import Path

import video

RATE, HOME = 48000, Path(__file__).resolve().parents[1] / "free-models" / "sound"

# name: how loud (0 to 100), how close you hear it at full strength, and how far away it's gone. In inches
SOUNDS = {"dea_icebox_hum": (76, 130, 1000)}
FILMED = (84, 110, 620)  # the same for the clips on TV. tools/video.py takes those from our own videos, and they play once each time
# Every column has to be there, also the empty ones. With one missing the game turns the whole list away, and the build still says done
HEAD = "Name,Behavior,Storage,FileSpec,FileSpecSustain,FileSpecRelease,Template,Loadspec,Secondary,SustainAlias,ReleaseAlias,Bus,VolumeGroup,DuckGroup,Duck,ReverbSend,CenterSend,VolMin,VolMax,DistMin,DistMaxDry,DistMaxWet,DryMinCurve,DryMaxCurve,WetMinCurve,WetMaxCurve,LimitCount,LimitType,EntityLimitCount,EntityLimitType,PitchMin,PitchMax,PriorityMin,PriorityMax,PriorityThresholdMin,PriorityThresholdMax,AmplitudePriority,PanType,Pan,Futz,Looping,RandomizeType,Probability,StartDelay,EnvelopMin,EnvelopMax,EnvelopPercent,OcclusionLevel,IsBig,DistanceLpf,FluxType,FluxTime,Subtitle,Doppler,ContextType,ContextValue,Timescale,IsMusic,FadeIn,FadeOut,Pauseable,StopOnEntDeath,Compression"


def fourier(a):
    """The quick way to turn a list of how loud each tone is into the sound itself. Its length has to be a power of two."""
    n = len(a)
    if n == 1:
        return a
    even, odd = fourier(a[::2]), fourier(a[1::2])
    turns = [cmath.exp(2j * pi * k / n) * odd[k] for k in range(n // 2)]
    return [e + t for e, t in zip(even, turns)] + [e - t for e, t in zip(even, turns)]


def rush(n, seed, low, high):
    """The sound of moving air: every tone between low and high a little, each starting somewhere else. It loops without a seam."""
    rng, tones = random.Random(seed), [0j] * n
    for k in range(1, n // 2):
        hz = k * RATE / n
        if hz < high * 4:
            size = 1 / (1 + (low / max(hz, 1)) ** 4) / (1 + (hz / high) ** 3) / max(hz, 60) ** .5
            tones[k] = cmath.rect(size, rng.uniform(0, 2 * pi))
    out = [v.real for v in fourier(tones)]
    top = max(map(abs, out))
    return [v / top for v in out]


def dea_icebox_hum():
    """A tired rooftop air conditioner: the hum of the power, a compressor that throbs, a fan, and one loose panel."""
    n = 2 ** 18  # about five and a half seconds
    fits = lambda hz: round(hz * n / RATE) * RATE / n  # the nearest tone that fits a whole number of times
    hum = [(fits(hz), size, k * 1.3) for k, (hz, size) in enumerate(((60, .50), (120, .62), (180, .16), (240, .22), (360, .10), (480, .05), (29.4, .34), (58.8, .20)))]
    throb, blade, rattle = fits(1.1), fits(14.7), fits(117.6)
    air = rush(n, 8, 180, 1500)
    out = []
    for k in range(n):
        t = 2 * pi * k / RATE
        tone = sum(size * sin(hz * t + off) for hz, size, off in hum) * (1 + .13 * sin(throb * t))
        fan = air[k] * (1 + .22 * sin(blade * t)) * 1.5
        loose = .07 * sin(rattle * t) * max(0, sin(throb * 2 * t)) ** 6 * (1 + sin(fits(940) * t))
        out.append(tone + fan + loose)
    return out


def make():
    HOME.mkdir(parents=True, exist_ok=True)
    for name in SOUNDS:
        to = HOME / f"{name}.wav"
        if to.exists() and to.stat().st_mtime > Path(__file__).stat().st_mtime:
            continue
        wavy = globals()[name]()
        top = max(map(abs, wavy)) / .82
        with wave.open(str(to), "wb") as file:
            file.setnchannels(1), file.setsampwidth(2), file.setframerate(RATE)
            file.writeframes(struct.pack(f"<{len(wavy)}h", *(round(v / top * 32767) for v in wavy)))
        print(f"{name}: {len(wavy) / RATE:.1f} seconds, and it ends {abs(wavy[0] - wavy[-1]) / top:.1%} from where it starts")


def put(tools):
    """Into the Mod Tools: the sounds, and the list that says how each one is played."""
    make()
    folder = Path(tools) / "sound_assets" / "dea"
    folder.mkdir(parents=True, exist_ok=True)
    names, rows = HEAD.split(","), [HEAD]
    for name, (loud, near, far) in SOUNDS.items():
        (folder / f"{name}.wav").write_bytes((HOME / f"{name}.wav").read_bytes())
        row = dict(Name=name, Storage="loaded", FileSpec=f"dea\\{name}.wav", Template="AMB_AMBIENCE_3D_MOD", VolMin=loud, VolMax=loud, DistMin=near, DistMaxDry=far, DistMaxWet=far, LimitCount=4, LimitType="priority", PitchMin=0, PitchMax=0, Looping="looping", ReverbSend=15)
        rows.append(",".join(str(row.get(k, "")) for k in names))
    video.make()
    for name in video.sounds():
        (folder / f"{name}.wav").write_bytes((video.CLIPS / f"{name}.wav").read_bytes())
        loud, near, far = FILMED
        row = dict(Name=name, Storage="loaded", FileSpec=f"dea\\{name}.wav", Template="AMB_AMBIENCE_3D_MOD", VolMin=loud, VolMax=loud, DistMin=near, DistMaxDry=far, DistMaxWet=far, LimitCount=1, LimitType="priority", PitchMin=0, PitchMax=0, ReverbSend=15)
        rows.append(",".join(str(row.get(k, "")) for k in names))
    (Path(tools) / "share/raw/sound/aliases/dea_aliases.csv").write_text("\n".join(rows) + "\n", encoding="ascii", newline="\r\n")


def looper(s, name, x, y, z):
    """Play a sound on the map from the start, for ever. Treyarch's own script looks for these."""
    import mapfile as M
    assert name in SOUNDS, name
    s.things.append(M.entity(s.name("looper"), {"classname": "script_struct", "origin": f"{x:g} {y:g} {z:g}", "script_label": "looper", "script_looping": 1, "script_sound": name}))


if __name__ == "__main__":
    put(sys.argv[1]) if len(sys.argv) > 1 else make()
