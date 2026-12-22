"""Cut the hero carousel clips listed in trailers.json. Run on this PC, then build.py.

uid    first 8 characters of the Fab listing id (see assets/fab/items.json)
src    a video under D:/Claude Code, or yt:<YouTube id>
start, len   seconds of the source; speed is optional
crop   optional [x, y, width] as fractions of the frame, kept 16:9
"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).parent
OUT, CACHE = ROOT / "assets" / "trailers", ROOT / ".trailers"
OUT.mkdir(exist_ok=True)
CACHE.mkdir(exist_ok=True)
DONE = CACHE / "done.json"
done = json.loads(DONE.read_text()) if DONE.exists() else {}
clips = json.loads((ROOT / "trailers.json").read_text(encoding="utf-8"))


def source(src):
    if not src.startswith("yt:"):
        return ROOT.parent / src
    f = CACHE / f"{src[3:]}.mp4"
    if not f.exists():
        subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*[height<=1080][ext=mp4]", "-o", str(f),
                        f"https://www.youtube.com/watch?v={src[3:]}"], check=True)
    return f


for c in clips:
    mp4, webp = OUT / f'{c["uid"]}.mp4', OUT / f'{c["uid"]}.webp'
    if done.get(c["uid"]) == c and mp4.exists() and webp.exists():
        continue
    x, y, w = c.get("crop", [0, 0, 1])
    vf = f"crop=iw*{w}:ih*{w}:iw*{x}:ih*{y},setpts=(PTS-STARTPTS)/{c.get('speed', 1)},scale=1280:720:flags=lanczos,setsar=1,fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["start"]), "-t", str(c["len"]), "-i", str(source(c["src"])),
                    "-an", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
                    "-map_metadata", "-1", "-movflags", "+faststart", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-frames:v", "1", "-quality", "80", str(webp)], check=True)
    done[c["uid"]] = c
    DONE.write_text(json.dumps(done))
    print(c["uid"], mp4.stat().st_size // 1024, "KB")
for f in OUT.iterdir():
    if f.stem not in {c["uid"] for c in clips}:
        print("not in trailers.json:", f.name, file=sys.stderr)
