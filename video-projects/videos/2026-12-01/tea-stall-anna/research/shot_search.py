"""Gate 4: search Pexels + Pixabay videos per shot slot; write footage/cands/cands.json + contact sheet HTML."""
import json, os, sys, urllib.parse, urllib.request, html
PEX = os.environ["PEXELS_API_KEY"]; PIX = os.environ["PIXABAY_API_KEY"]
SLOTS = json.loads(os.environ["SLOTS"]) if os.environ.get("SLOTS") else {}
def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
out = {}
for slot, qs in SLOTS.items():
    seen, cands = set(), []
    for q in qs:
        try:
            r = get("https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "per_page": 6, "orientation": "landscape"}), {"Authorization": PEX})
            for v in r.get("videos", []):
                k = ("pexels", v["id"])
                if k in seen: continue
                seen.add(k)
                files = sorted([f for f in v["video_files"] if f.get("width") and f["width"] <= 1920], key=lambda f: -f["width"])
                cands.append({"lib": "pexels", "id": v["id"], "author": v["user"]["name"], "page": v["url"], "dur": v["duration"],
                              "thumb": v["image"], "src": files[0]["link"] if files else None, "w": files[0]["width"] if files else 0, "q": q})
        except Exception as e: print("pexels fail", q, e, file=sys.stderr)
        try:
            r = get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": PIX, "q": q, "per_page": 4}))
            for v in r.get("hits", []):
                k = ("pixabay", v["id"])
                if k in seen: continue
                seen.add(k)
                f = v["videos"].get("large") or v["videos"].get("medium")
                cands.append({"lib": "pixabay", "id": v["id"], "author": v["user"], "page": v["pageURL"], "dur": v["duration"],
                              "thumb": f.get("thumbnail") or v["videos"]["medium"].get("thumbnail"), "src": f["url"], "w": f["width"], "q": q})
        except Exception as e: print("pixabay fail", q, e, file=sys.stderr)
    out[slot] = cands[:12]
    print(slot, len(cands))
json.dump(out, open(os.environ.get("OUT","footage/cands/cands.json"), "w"), indent=1)
