"""Cut the hero carousel clips listed in trailers.json. Run on this PC, then build.py.

uid    first 8 characters of the Fab listing id (see assets/fab/items.json)
src    a video under D:/Claude Code, or yt:<YouTube id>
start, len   seconds of the source; speed is optional
crop   optional [x, y, width] as fractions of the frame, kept 16:9
sound  optional [from, to] seconds of the source's audio, so narration starts and ends on a full phrase;
       default is the clip's own start. Never stretched by speed, silence after it ends
audio  optional other file to take the sound from
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).parent
OUT, CACHE = ROOT / "assets" / "trailers", ROOT / ".trailers"
OUT.mkdir(exist_ok=True)
CACHE.mkdir(exist_ok=True)
DONE = CACHE / "done.json"
done = json.loads(DONE.read_text()) if DONE.exists() else {}
clips = json.loads((ROOT / "trailers.json").read_text(encoding="utf-8"))


def source(src, ext="mp4", pick="bv*[height<=1080][ext=mp4]"):
    if not src.startswith("yt:"):
        return ROOT.parent / src
    f = CACHE / f"{src[3:]}.{ext}"
    if not f.exists():
        subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", pick, "-o", str(f),
                        f"https://www.youtube.com/watch?v={src[3:]}"], check=True)
    return f


for c in clips:
    mp4, webp = OUT / f'{c["uid"]}.mp4', OUT / f'{c["uid"]}.webp'
    if done.get(c["uid"]) == c and mp4.exists() and webp.exists():
        continue
    speed = c.get("speed", 1)
    plays = c["len"] / speed
    a, b = c.get("sound", [c["start"], c["start"] + plays])
    fit = max(1, (b - a) / plays)
    heard = (b - a) / fit
    af = f"atempo={fit},loudnorm=I=-18:TP=-2:LRA=11,aresample=48000,afade=t=in:d=0.15,afade=t=out:st={heard - .25}:d=0.25,apad"
    x, y, w = c.get("crop", [0, 0, 1])
    vf = f"crop=iw*{w}:ih*{w}:iw*{x}:ih*{y},setpts=(PTS-STARTPTS)/{speed},scale=1280:720:flags=lanczos,setsar=1,fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["start"]), "-t", str(c["len"]), "-i", str(source(c["src"])),
                    "-ss", str(a), "-t", str(b - a), "-i", str(source(c.get("audio", c["src"]), "m4a", "ba[ext=m4a]/ba")),
                    "-map", "0:v:0", "-map", "1:a:0", "-vf", vf, "-af", af, "-c:a", "aac", "-b:a", "96k", "-ac", "2", "-t", str(plays), "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
                    "-map_metadata", "-1", "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-frames:v", "1", "-quality", "80", str(webp)], check=True)
    done[c["uid"]] = c
    DONE.write_text(json.dumps(done))
    print(c["uid"], mp4.stat().st_size // 1024, "KB")
for f in OUT.iterdir():
    if f.stem not in {c["uid"] for c in clips}:
        print("not in trailers.json:", f.name, file=sys.stderr)
