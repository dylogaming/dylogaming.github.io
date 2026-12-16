import datetime, json, pathlib, re, sys, urllib.request

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "counts.json"
counts = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
failed = []
today = datetime.date.today()


def get(url, **headers):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US", **headers})
    return urllib.request.urlopen(req, timeout=20).read().decode("utf-8")


try:
    m = re.search(r'"content":"([0-9.,]+[KM]?) subscribers"', get("https://www.youtube.com/@DYLOGaming"))
    if not m:
        raise ValueError("subscriber text not found")
    counts["yt"] = m.group(1)
    counts["yt_ok"] = today.isoformat()
except Exception as e:
    failed.append(("yt", f"youtube: {e}"))

try:
    n = json.loads(get("https://discord.com/api/v9/invites/AB65GBxFNT?with_counts=true"))["approximate_member_count"]
    counts["dc"] = f"{n:,}"
    counts["dc_ok"] = today.isoformat()
except Exception as e:
    failed.append(("dc", f"discord: {e}"))

# A missed fetch keeps the old number; only a source stale for over 3 days fails the run.
stale = [k for k, _ in failed if (today - datetime.date.fromisoformat(counts.setdefault(k + "_ok", today.isoformat()))).days > 3]
counts.pop("at", None)
OUT.write_text(json.dumps(counts, indent=1), encoding="utf-8")
print(counts, *(msg for _, msg in failed), sep="\n")
sys.exit(1 if stale else 0)
