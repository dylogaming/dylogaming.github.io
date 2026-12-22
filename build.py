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

OUT = ROOT / "assets" / "trailers"
trailers = json.loads((ROOT / "trailers.json").read_text(encoding="utf-8"))


def asset(name):
    return f"assets/trailers/{name}?v={hashlib.sha1((OUT / name).read_bytes()).hexdigest()[:8]}"


reel, dots = [], []
for n, t in enumerate(trailers):
    item = next(i for i in items if i["uid"].startswith(t["uid"]))
    name, url = html.escape(item["title"]), f'https://www.fab.com/listings/{item["uid"]}'
    if n == 0:
        first, first_url = name, url
    poster = "poster" if n == 0 else "data-poster"
    reel.append(f'''          <a class="slide" href="{url}" data-name="{name}" aria-label="{name}" draggable="false" style="--d:{n};--s:{1 if n == 0 else .88};--o:{0 if n > 1 else 1 - n * .55};--z:{9 - min(n, 8)}"><video muted playsinline preload="none" {poster}="{asset(t["uid"] + ".webp")}" data-src="{asset(t["uid"] + ".mp4")}"></video></a>''')
    dots.append(f'          <button type="button" aria-label="{name}"><i></i></button>')

page = (ROOT / "template.html").read_text(encoding="utf-8")
counts = json.loads((ROOT / "counts.json").read_text(encoding="utf-8"))
page = page.replace("{{CARDS}}", cards).replace("{{REEL}}", "\n".join(reel)).replace("{{DOTS}}", "\n".join(dots)).replace("{{FIRST}}", first).replace("{{FIRST_URL}}", first_url).replace("{{YT}}", counts["yt"]).replace("{{DC}}", counts["dc"])
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html", len(page), "bytes,", len(items), "cards")
