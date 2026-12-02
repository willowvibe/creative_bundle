"""Telugu competitor check for the tea stall long (gate 1). Writes yt-scan-<date>.json next to this file."""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import date

KEY = os.environ["YOUTUBE_API_KEY"]
API = "https://www.googleapis.com/youtube/v3/"
AFTER = "2026-09-01T00:00:00Z"
QUERIES = [
    ("tea stall business profit telugu", "te"),
    ("tea stall income telugu", "te"),
    ("టీ స్టాల్ బిజినెస్", "te"),
    ("tea shop business telugu", "te"),
    ("chai business profit per day", "en"),
    ("tea stall daily income india", "en"),
    ("chai wala income", "hi"),
]

def get(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen(API + path + "?" + urllib.parse.urlencode(p), timeout=30) as r:
        return json.load(r)

def dur(s):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    h, mi, se = (int(x or 0) for x in m.groups()) if m else (0, 0, 0)
    return h * 3600 + mi * 60 + se

ids = {}
for q, lang in QUERIES:
    r = get("search", part="snippet", q=q, type="video", order="viewCount", publishedAfter=AFTER,
            relevanceLanguage=lang, regionCode="IN", maxResults=25)
    for it in r.get("items", []):
        ids.setdefault(it["id"]["videoId"], q)
vids = []
idl = list(ids)
for i in range(0, len(idl), 50):
    r = get("videos", part="snippet,statistics,contentDetails", id=",".join(idl[i:i+50]))
    vids += r["items"]
chans = {v["snippet"]["channelId"] for v in vids}
subs = {}
cl = list(chans)
for i in range(0, len(cl), 50):
    for c in get("channels", part="statistics", id=",".join(cl[i:i+50]))["items"]:
        subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
rows = []
for v in vids:
    s = v["snippet"]; st = v["statistics"]
    views = int(st.get("viewCount", 0)); sub = subs.get(s["channelId"], 0)
    rows.append({"id": v["id"], "title": s["title"], "channel": s["channelTitle"], "published": s["publishedAt"][:10],
                 "views": views, "subs": sub, "ratio": round(views / max(sub, 1), 2),
                 "seconds": dur(v["contentDetails"]["duration"]), "query": ids[v["id"]],
                 "lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage")})
rows.sort(key=lambda r: -r["views"])
out = os.path.join(os.path.dirname(__file__), f"yt-scan-{date.today()}.json")
json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
for r in rows[:40]:
    print(f'{r["views"]:>9} {r["ratio"]:>7} {r["seconds"]:>5}s {r["published"]} {r["lang"]} | {r["channel"][:22]} | {r["title"][:80]}')
