"""What's on TV: puts our own video clips together as one channel for the old set in Julian's.

    py tools/video.py                  makes the channel, and says when each clip starts
    py tools/video.py "H:/...folder"   also puts it in the Mod Tools. tools/art.py does this when sync.ps1 to-game runs it

The clips are in free-models/tv, which isn't on GitHub, and CLIPS below says in which order they play. The game can only play one video
at a time in the whole map, so they become one long one. Every surface with the texture dea_tv_screen shows it. It's the same kind
of video as the game's own: H.264 in an .mkv, 30 pictures a second, without sound. It isn't packed in the map. It goes beside it, in
zone/video, where the game looks for it by name. The sound of each clip is a sound of its own, which usermap/scripts/zm/dea_tv.gsc
starts at the right moment, so the two can't drift apart for longer than one clip. Needs ffmpeg.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
CLIPS, MAP, NAME = HERE / "free-models" / "tv", "zm_dead_end_acres", "dea_tv"
ORDER = ("hf_20261230_224451", "hf_20261231_012859", "hf_20261231_014845", "hf_20261231_024620", "result-6e7bfc85")  # how each file's name starts
STILL = CLIPS / f"{NAME}.png"  # one picture from it, for tools/preview
SCRIPT = HERE / "usermap" / "scripts" / "zm" / "dea_tv.gsc"
RATE, WIDE, TALL = 30, 960, 720
# The set is 4 by 3 and the clips are 16 by 9. This cuts a little off both sides and leaves a narrow black bar above and below
FIT = f"crop=trunc(ih*14/9/2)*2:ih,scale={WIDE}:{round(WIDE * 9 / 14 / 2) * 2},pad={WIDE}:{TALL}:0:(oh-ih)/2:black,setsar=1,fps={RATE},format=yuv420p"


def run(*words):
    done = subprocess.run([shutil.which("ffmpeg") or sys.exit("tools/video.py needs ffmpeg"), "-v", "error", "-y", *map(str, words)], capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"ffmpeg could not make the video:\n{done.stderr}")


def length(path):
    """How many pictures of ours fit in a clip."""
    said = subprocess.run([shutil.which("ffprobe"), "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout
    return int(float(said.strip().strip(",")) * RATE)


def number(data, at, whole=False):
    """One of the numbers an .mkv is made of: what it says, and where the next thing starts. whole keeps the mark that gives its length."""
    size = 9 - data[at].bit_length()
    value = int.from_bytes(data[at:at + size], "big")
    return value if whole else value & (1 << 7 * size) - 1, at + size


def pieces(data, at, end):
    """What's in a part of an .mkv, one after another: its kind, where it starts, where its contents start, and where it ends."""
    while at < end:
        kind, size_at = number(data, at, True)
        size, inside = number(data, size_at)
        yield kind, at, inside, inside + size
        at = inside + size


def plain(path):
    """Newer versions of ffmpeg write a few labels in an .mkv that none of the game's own videos have, and videos from newer tools are
    known to crash it. This takes them out, and fills the room with an empty piece, so everything after it stays where it was."""
    SEGMENT, TRACKS, TRACK, VIDEO = 0x18538067, 0x1654AE6B, 0xAE, 0xE0
    EXTRA = {0x55EE, 0x55B0, 0x88}  # how many extras each picture has, its colours (the video itself says those too), and whether it's the main one
    data = path.read_bytes()

    def without(at, end):
        out = b""
        for kind, start, inside, stop in pieces(data, at, end):
            if kind in (TRACK, VIDEO):
                body = without(inside, stop)
                out += kind.to_bytes(1, "big") + (1 << 56 | len(body)).to_bytes(8, "big") + body
            elif kind not in EXTRA:
                out += data[start:stop]
        return out
    segment = next(p for p in pieces(data, 0, len(data)) if p[0] == SEGMENT)
    _, start, inside, stop = next(p for p in pieces(data, segment[2], segment[3]) if p[0] == TRACKS)
    body = without(inside, stop)
    new = TRACKS.to_bytes(4, "big") + (1 << 56 | len(body)).to_bytes(8, "big") + body
    spare = stop - start - len(new)
    if spare < 9:
        sys.exit("The labels in the video could not be taken out")
    path.write_bytes(data[:start] + new + b"\xec" + (1 << 56 | spare - 9).to_bytes(8, "big") + bytes(spare - 9) + data[stop:])


def clips():
    found = [next(iter(sorted(CLIPS.glob(f"{start}*.mp4"))), None) for start in ORDER]
    if None in found:
        sys.exit(f"A clip for the TV is missing from {CLIPS}: {ORDER[found.index(None)]}")
    return found


def starts():
    """When each clip starts, in seconds, and when the last one ends."""
    at = [0]
    for path in clips():
        at.append(at[-1] + length(path))
    return [round(n / RATE, 2) for n in at]


def sounds():
    """The name of each clip's sound, in order."""
    return [f"{NAME}_{k + 1}" for k in range(len(ORDER))]


def make():
    """The channel, and a .wav for each clip. Only when something changed."""
    film, files = CLIPS / f"{NAME}.mkv", clips()
    made = [film, *(CLIPS / f"{name}.wav" for name in sounds()), STILL]
    newest = max(p.stat().st_mtime for p in (*files, Path(__file__)))
    if all(p.exists() and p.stat().st_mtime > newest for p in made):
        return film
    sizes = [length(p) for p in files]
    parts = [f"[{k}:v]{FIT},trim=end_frame={n},setpts=PTS-STARTPTS[v{k}]" for k, n in enumerate(sizes)]
    joined = "".join(f"[v{k}]" for k in range(len(files))) + f"concat=n={len(files)}:v=1:a=0[v]"
    for p, n, to in zip(files, sizes, made[1:-1]):
        end = n / RATE
        run("-i", p, "-vn", "-af", f"loudnorm=I=-16:TP=-1.5,afade=t=in:d=0.03,afade=t=out:st={end - .12:.3f}:d=0.12,atrim=end={end:.3f}", "-ac", 1, "-ar", 48000, "-c:a", "pcm_s16le", "-map_metadata", -1, "-fflags", "+bitexact", to)
    # Without the checksums newer versions of ffmpeg add, because the game's own videos have none
    run(*(w for p in files for w in ("-i", p)), "-filter_complex", ";".join([*parts, joined]), "-map", "[v]", "-an", "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-preset", "medium", "-b:v", "4M", "-maxrate", "8M",
        "-bufsize", "8M", "-bf", 3, "-refs", 3, "-g", 60, "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", 4, "-map_metadata", -1, "-write_crc32", 0, film)
    plain(film)
    run("-ss", sizes[0] / RATE + 7, "-i", film, "-frames:v", 1, STILL)
    print(f"{film.name}: {starts()[-1]:.1f} seconds, {film.stat().st_size / 1e6:.1f} MB. The clips start at {', '.join(f'{t:g}' for t in starts()[:-1])}")
    return film


def check():
    """The script has the same times written down."""
    said = [float(v) for v in re.findall(r"level\.tv_times\[ \d+ \] = ([\d.]+);", SCRIPT.read_text(encoding="utf-8"))]
    if said != starts():
        sys.exit(f"The times in {SCRIPT.name} should be: {', '.join(f'{t:g}' for t in starts())}")


def put(tools):
    """Into the Mod Tools, beside the built map. tools/sound.py takes care of the sound."""
    film = make()
    check()
    folder = Path(tools) / "usermaps" / MAP / "zone" / "video"
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(film, folder / film.name)


if __name__ == "__main__":
    put(sys.argv[1]) if len(sys.argv) > 1 else make()
