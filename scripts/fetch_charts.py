#!/usr/bin/env python3
"""Collect a daily App Store chart snapshot into data/YYYY-MM-DD.json.

Data source: Apple's public Marketing Tools RSS feeds (no key required).
  https://itunes.apple.com/<country>/rss/topfreeapplications/limit=100/genre=<id>/json
  https://itunes.apple.com/<country>/rss/topgrossingapplications/limit=100/genre=<id>/json

Google Play is optional. Google's chart pages are blocked in some networks
(notably mainland China). When the probe fails the snapshot records
google_play.status = "unavailable" and the report simply omits those boards.

Usage:
    python scripts/fetch_charts.py                 # US, all configured charts
    python scripts/fetch_charts.py --country jp --date 2026-12-08
    python scripts/fetch_charts.py --no-google-play
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

SHANGHAI = timezone(timedelta(hours=8), "Asia/Shanghai")

# Verified against the live RSS titles (see scripts/_probe_genres.py).
GENRES = {
    "games": 6014,
    "action": 7001,
    "adventure": 7002,
    "casual": 7003,
    "board": 7004,
    "card": 7005,
    "casino": 7006,
    "family": 7009,
    "music": 7011,
    "puzzle": 7012,
    "racing": 7013,
    "rpg": 7014,
    "simulation": 7015,
    "sports": 7016,
    "strategy": 7017,
    "trivia": 7018,
}

GENRE_LABELS_CN = {
    "games": "游戏总榜",
    "action": "动作",
    "adventure": "冒险",
    "casual": "休闲",
    "board": "棋牌",
    "card": "卡牌",
    "casino": "博彩",
    "family": "家庭",
    "music": "音乐",
    "puzzle": "益智解谜",
    "racing": "竞速",
    "rpg": "角色扮演",
    "simulation": "模拟",
    "sports": "体育",
    "strategy": "策略",
    "trivia": "问答",
}

# chart_key -> (feed_type, genre_key, limit)
CHARTS = {
    "free_games": ("topfreeapplications", "games", 100),
    "grossing_games": ("topgrossingapplications", "games", 100),
    "free_puzzle": ("topfreeapplications", "puzzle", 50),
    "grossing_puzzle": ("topgrossingapplications", "puzzle", 50),
    "free_strategy": ("topfreeapplications", "strategy", 50),
    "grossing_strategy": ("topgrossingapplications", "strategy", 50),
    "free_rpg": ("topfreeapplications", "rpg", 50),
    "grossing_rpg": ("topgrossingapplications", "rpg", 50),
    "free_casual": ("topfreeapplications", "casual", 50),
    "grossing_casual": ("topgrossingapplications", "casual", 50),
    "free_simulation": ("topfreeapplications", "simulation", 50),
    "grossing_simulation": ("topgrossingapplications", "simulation", 50),
    "free_board": ("topfreeapplications", "board", 50),
    "free_card": ("topfreeapplications", "card", 50),
}

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def log(msg: str) -> None:
    print(msg, flush=True)


def http_json(url: str, retries: int = 3, timeout: int = 25):
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as exc:  # noqa: BLE001 - network layer, retry then report
            last = exc
            if attempt < retries:
                time.sleep(1.2 * attempt)
    raise RuntimeError(f"{type(last).__name__}: {last}")


def icon_url(entry: dict, size: int = 100) -> str:
    images = entry.get("im:image") or []
    best = None
    for img in images:
        try:
            h = int(img.get("attributes", {}).get("height", 0))
        except (TypeError, ValueError):
            h = 0
        if best is None or h >= best[0]:
            best = (h, img.get("label", ""))
    url = best[1] if best else ""
    # Ask Apple's CDN for a crisp square at the size we actually render.
    for token in ("/53x53bb.", "/75x75bb.", "/100x100bb."):
        if token in url:
            url = url.replace(token, f"/{size}x{size}bb.")
            break
    return url


def normalize(entry: dict, rank: int) -> dict:
    ident = entry.get("id", {})
    link = ""
    for item in entry.get("link") or []:
        if item.get("attributes", {}).get("rel") == "alternate":
            link = item["attributes"].get("href", "")
            break
    cats = []
    cat = entry.get("category")
    if isinstance(cat, list):
        cats = [c.get("attributes", {}).get("label", "") for c in cat]
    elif isinstance(cat, dict):
        cats = [cat.get("attributes", {}).get("label", "")]

    release = (entry.get("im:releaseDate") or {}).get("label", "")
    release_date = release[:10] if release else ""

    price = ""
    p = entry.get("im:price") or {}
    if p.get("attributes", {}).get("amount") not in (None, "0.00", 0):
        price = p["attributes"].get("amount")

    return {
        "rank": rank,
        "id": ident.get("attributes", {}).get("im:id") or ident.get("label", ""),
        "name": entry.get("im:name", {}).get("label", "").strip(),
        "publisher": entry.get("im:artist", {}).get("label", "").strip(),
        "icon": icon_url(entry),
        "url": link or ident.get("label", ""),
        "genres": [c for c in cats if c],
        "release_date": release_date,
        "price": price,
    }


def fetch_chart(country: str, feed: str, genre_id: int, limit: int) -> list[dict]:
    url = (
        f"https://itunes.apple.com/{country}/rss/{feed}/limit={limit}"
        f"/genre={genre_id}/json"
    )
    payload = http_json(url)
    entries = (payload.get("feed") or {}).get("entry") or []
    return [normalize(e, i + 1) for i, e in enumerate(entries)]


def probe_google_play(country: str) -> dict:
    """Best-effort reachability probe for Google Play's public chart page."""
    url = f"https://play.google.com/store/apps/category/GAME?hl=en&gl={country.upper()}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=12) as resp:
            body = resp.read(4000).decode("utf-8", "replace")
        if "play.google.com" in body or "<html" in body.lower():
            return {"status": "reachable", "note": "Google Play 页面可访问"}
    except Exception as exc:  # noqa: BLE001
        return {"status": "unavailable", "note": f"{type(exc).__name__}: {str(exc)[:120]}"}
    return {"status": "unavailable", "note": "未取得有效内容"}


def main() -> int:
    ap = argparse.ArgumentParser(description="Collect an App Store chart snapshot.")
    ap.add_argument("--country", default="us", help="storefront country code (default: us)")
    ap.add_argument("--date", default=None, help="snapshot date YYYY-MM-DD (default: today, Asia/Shanghai)")
    ap.add_argument("--out-dir", default=str(DATA_DIR))
    ap.add_argument("--no-google-play", action="store_true", help="skip the Google Play probe")
    args = ap.parse_args()

    now = datetime.now(SHANGHAI)
    day = args.date or now.strftime("%Y-%m-%d")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    charts: dict[str, list[dict]] = {}
    errors: list[str] = []
    for key, (feed, gkey, limit) in CHARTS.items():
        try:
            rows = fetch_chart(args.country, feed, GENRES[gkey], limit)
            charts[key] = rows
            log(f"  ok   {key:<20} {len(rows):>3} rows")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{key}: {exc}")
            log(f"  fail {key:<20} {exc}")

    if not charts:
        log("No chart data collected - aborting.")
        return 1

    gp = {"status": "skipped", "note": "已跳过"}
    if not args.no_google_play:
        gp = probe_google_play(args.country)
        log(f"  google-play: {gp['status']} ({gp['note']})")

    snapshot = {
        "date": day,
        "country": args.country,
        "platform": "ios",
        "source": "Apple App Store RSS (itunes.apple.com)",
        "fetched_at": now.isoformat(timespec="seconds"),
        "fetched_at_local": now.strftime("%Y/%m/%d %H:%M"),
        "genre_labels": GENRE_LABELS_CN,
        "charts": charts,
        "google_play": gp,
        "errors": errors,
    }

    target = out_dir / f"{day}.json"
    tmp = target.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, target)

    log(f"\nSaved {target.relative_to(ROOT) if target.is_relative_to(ROOT) else target}")
    log(f"Charts: {len(charts)}  rows: {sum(len(v) for v in charts.values())}")
    if errors:
        log(f"Warnings: {len(errors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
