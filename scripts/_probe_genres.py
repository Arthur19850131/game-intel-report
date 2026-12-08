import sys, json, urllib.request

sys.stdout.reconfigure(encoding="utf-8")

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=25))

for gid in [6014, 7001, 7002, 7003, 7004, 7005, 7006, 7007, 7008, 7009,
            7010, 7011, 7012, 7013, 7014, 7015, 7016, 7017, 7018]:
    url = "https://itunes.apple.com/us/rss/topfreeapplications/limit=10/genre=%d/json" % gid
    try:
        feed = get(url)["feed"]
        title = feed["title"]["label"]
        names = [e["im:name"]["label"][:26] for e in feed.get("entry", [])[:4]]
        print("%s | %s" % (gid, title))
        print("      " + " / ".join(names))
    except Exception as exc:
        print("%s | ERR %s %s" % (gid, type(exc).__name__, str(exc)[:60]))
