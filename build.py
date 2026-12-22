import hashlib, html, json, pathlib

ROOT = pathlib.Path(__file__).parent
items = json.loads((ROOT / "assets" / "fab" / "items.json").read_text(encoding="utf-8"))

cards = "\n".join(
    f'''      <a class="card" href="https://www.fab.com/listings/{i["uid"]}">
        <img src="{i["img"]}" alt="" width="{i["w"]}" height="{i["h"]}" loading="lazy">
        <span class="name">{html.escape(i["title"])}</span>
      </a>'''
    for i in items
)

APPS = {"tts": "icon.png", "video": "assets/dylo-video.png"}
SLOTS = [(("tts", 2),), (), (("video", 5),)]


def row(n):
    tiles = [f'<img class="tile" src="{i["img"]}" alt="" draggable="false">' for i in items[n::3]]
    for app, at in SLOTS[n]:
        tiles.insert(at, f'<img class="tile icon" src="{APPS[app]}" alt="" draggable="false">')
    return '              <div class="track">' + "".join(tiles * 2) + "</div>"


wall = "\n".join(row(n) for n in range(3))
first, first_url = "Unreal Assets", "https://www.fab.com/sellers/DYLO%20Gaming"

OUT = ROOT / "assets" / "trailers"
trailers = json.loads((ROOT / "trailers.json").read_text(encoding="utf-8"))


def asset(name):
    return f"assets/trailers/{name}?v={hashlib.sha1((OUT / name).read_bytes()).hexdigest()[:8]}"


reel, dots = [], [f'          <button type="button" aria-label="{first}"><i></i></button>']
for n, t in enumerate(trailers, 1):
    item = next(i for i in items if i["uid"].startswith(t["uid"]))
    name, url = html.escape(item["title"]), f'https://www.fab.com/listings/{item["uid"]}'
    reel.append(f'''          <div class="slide" data-href="{url}" data-name="{name}" style="--d:{n};--s:.88;--o:0;--z:{9 - min(n, 8)}"><video muted playsinline preload="none" data-poster="{asset(t["uid"] + ".webp")}" data-src="{asset(t["uid"] + ".mp4")}"></video></div>''')
    dots.append(f'          <button type="button" aria-label="{name}"><i></i></button>')

page = (ROOT / "template.html").read_text(encoding="utf-8")
counts = json.loads((ROOT / "counts.json").read_text(encoding="utf-8"))
page = page.replace("{{CARDS}}", cards).replace("{{WALL}}", wall).replace("{{REEL}}", "\n".join(reel)).replace("{{DOTS}}", "\n".join(dots)).replace("{{FIRST}}", first).replace("{{FIRST_URL}}", first_url).replace("{{YT}}", counts["yt"]).replace("{{DC}}", counts["dc"])
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html", len(page), "bytes,", len(items), "cards")
