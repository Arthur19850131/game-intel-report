"""Turn raw chart snapshots into the analysis model the report renders.

All ranking math lives here so the renderer stays a pure presentation layer.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

COUNTRY_LABELS = {
    "us": "美国区",
    "cn": "中国区",
    "jp": "日本区",
    "kr": "韩国区",
    "gb": "英国区",
    "hk": "香港区",
    "tw": "台湾区",
    "sg": "新加坡区",
}

# Playstyle buckets, checked in order: first match wins.
# (label, regex, what-to-study)
PLAYSTYLES: list[tuple[str, str, str]] = [
    (
        "沙盒 / UGC",
        r"\b(roblox|minecraft|sandbox|world|creative|build)\b",
        "沙盒看 UGC 生态与创作工具门槛，榜单位置由内容供给而非关卡驱动。",
    ),
    (
        "射击 / 大逃杀",
        r"\b(fortnite|pubg|battle ?royale|shooter|sniper|gun|fps|commando|zombie|warzone)\b",
        "射击看操作手感、武器成长线与赛季更新，买量素材强调爽感。",
    ),
    (
        "跑酷 / 街机",
        r"\b(subway|surfers?|runner|parkour|hole it|slice|dash|rush)\b",
        "跑酷街机看单局 30 秒内的反馈密度、角色收集与复活广告。",
    ),
    (
        "桌游 / 棋盘",
        r"\b(chess|checkers|monopoly|board|ludo|backgammon|go!)\b",
        "桌游看经典规则的数字复刻、单局时长与社交/对战入口。",
    ),
    (
        "派对 / 休闲合集",
        r"\b(party|charades|imposter|2 player|mini ?games?|trivia)\b",
        "派对合集看同屏/联机门槛、话题性和短视频传播素材。",
    ),
    (
        "卡牌 / 收集",
        r"\b(tcg|card pack|deck|collect|packz|pullz|gacha)\b",
        "卡牌收集看开包反馈、稀有度展示与新手保底设计。",
    ),
    (
        "体育 / 竞技",
        r"\b(sports?|football|soccer|basketball|golf|baseball|tennis|draft)\b",
        "体育竞技看授权、操作简化程度与赛季活动。",
    ),
    (
        "Tile / 方块消除",
        r"\b(block|tiles?|woodoku|cube|1010|tetris|brick)\b",
        "方块类看关卡节奏、连击反馈与广告位插入点，核心是“低思考高反馈”。",
    ),
    (
        "Sort / 整理归位",
        r"\b(sort|tidy|organi[sz]e|jam|queue|thread|yarn|wool|goods|packing|stack)\b",
        "整理类看首局可解释性、临时格压力与“再来一局”的诱因。",
    ),
    (
        "Merge / 合并叙事",
        r"\b(merge|gossip|travel town|mansion|harbor)\b",
        "合并看订单链、剧情/装修目标与体力经济，长期留存靠叙事驱动。",
    ),
    (
        "Match-3 / 三消",
        r"\b(match|candy|crush|blast|jewel|garden|homescape|scapes?)\b",
        "三消看关卡产能、失败点设计与大活动排期，付费集中在道具与礼包。",
    ),
    (
        "Hidden / 找物逃脱",
        r"\b(hidden|find|spot|escape|clue|detective|mystery)\b",
        "找物看画面信息密度、提示广告的触发时机与关卡包售卖。",
    ),
    (
        "Word / 数独脑力",
        r"\b(word|sudoku|brain|trivia|quiz|doku|crossword|puzzle (?:3|games))\b",
        "脑力类看题材包装（猫/狗/悬疑）与日更关卡，广告变现权重高。",
    ),
    (
        "Mahjong / 牌类",
        r"\b(mahjong|solitaire|card|poker|bingo|casino|slots?|rummy|spider)\b",
        "牌类看经典规则复刻、触感反馈与每日任务，用户年龄偏大、留存稳。",
    ),
    (
        "Idle / 放置",
        r"\b(idle|tycoon|clicker|evo(?:lve)?|incremental|afk)\b",
        "放置看离线收益曲线、养成层级与首日到首周的节奏。",
    ),
    (
        "SLG / 4X 战争",
        r"\b(war|warfare|survival|empire|kingdom|clash|conquer|battle|defen[cs]e|td|strategy|siege|legion)\b",
        "SLG 看轻玩法前置、联盟/赛季节奏与买量素材的“钩子”是否成立。",
    ),
    (
        "RPG / 抽卡",
        r"\b(rpg|hero|quest|saga|legend|dungeon|raid|fantasy|gacha|anime)\b",
        "RPG 看角色池、版本活动与 IP/美术资产，付费集中在抽卡与成长礼包。",
    ),
    (
        "Simulation / 经营",
        r"\b(sim|simulator|life|city|farm|build|craft|hospital|restaurant|clean|repair|makeover)\b",
        "模拟经营看目标可视化、装修/收集外显与轻社交。",
    ),
    (
        "Racing / 竞速",
        r"\b(racing|race|drift|car|bike|stunt|traffic|sled|surfer)\b",
        "竞速看单局时长、碰撞反馈与车辆收集，广告变现为主。",
    ),
    (
        "Shooter / 射击",
        r"\b(shooter|sniper|gun|fps|commando|zombie)\b",
        "射击看操作手感、武器成长线与匹配体验，长线靠赛季。",
    ),
    (
        "Physics / io 休闲",
        r"\b(io|rope|physics|paper|ball|slice|knife)\b",
        "休闲物理看 3 秒理解成本、失败重开速度与病毒式传播点。",
    ),
    (
        "Puzzle / 综合解谜",
        r"\b(puzzle|logic|mind|iq|tricky|brain test)\b",
        "综合解谜看题材反差、关卡新鲜度与提示广告节奏。",
    ),
]

DEFAULT_PLAYSTYLE = (
    "综合休闲",
    r"^$",
    "未归入细分玩法，按休闲大类处理，需人工确认原型后再判断买量与留存结构。",
)

# Titles whose store name carries no usable keyword: mapped explicitly.
TITLE_STYLES = {
    "roblox": "沙盒 / UGC",
    "fortnite": "射击 / 大逃杀",
    "minecraft": "沙盒 / UGC",
    "chess.com": "桌游 / 棋盘",
    "monopoly go!": "桌游 / 棋盘",
    "township": "Simulation / 经营",
    "meowdoku!": "Word / 数独脑力",
    "petit planet": "Simulation / 经营",
    "pullz": "卡牌 / 收集",
    "packz": "卡牌 / 收集",
    "draft showdown": "体育 / 竞技",
    "hole it 3d": "跑酷 / 街机",
    "coin bounce!": "Physics / io 休闲",
    "amaze go!": "Puzzle / 综合解谜",
    "amaze go!™": "Puzzle / 综合解谜",
    "rotate rings": "Puzzle / 综合解谜",
    "sandy bus: masterpiece": "Racing / 竞速",
    "bus fever party!": "派对 / 休闲合集",
    "colony flow!": "Sort / 整理归位",
    "play any": "派对 / 休闲合集",
    "subway surfers": "跑酷 / 街机",
    "tidy room!": "Sort / 整理归位",
    "block blast!": "Tile / 方块消除",
    "whiteout survival": "SLG / 4X 战争",
    "kingshot": "SLG / 4X 战争",
}

# label -> study note, so explicit mappings can reuse bucket copy
STYLE_NOTES = {label: note for label, _, note in PLAYSTYLES}

# High-confidence Chinese display names only; anything unlisted stays blank
# rather than guessing a localized title.
ZH_NAMES = {
    "roblox": "罗布乐思",
    "clash royale": "皇室战争",
    "clash of clans": "部落冲突",
    "candy crush saga": "糖果传奇",
    "royal match": "皇家消除",
    "whiteout survival": "无尽冬日",
    "kingshot": "王国射击",
    "last war: survival game": "最后战争：生存",
    "township": "梦想小镇",
    "monopoly go!": "大富翁 GO",
    "pokemon go": "宝可梦 GO",
    "pokémon go": "宝可梦 GO",
    "fortnite": "堡垒之夜",
    "minecraft": "我的世界",
    "subway surfers": "地铁跑酷",
    "homescapes": "梦幻家园",
    "gardenscapes": "梦幻花园",
    "fishdom": "梦幻水族箱",
    "rise of kingdoms": "万国觉醒",
    "afk arena": "剑与远征",
    "genshin impact": "原神",
    "honkai: star rail": "崩坏：星穹铁道",
    "zenless zone zero": "绝区零",
    "brawl stars": "荒野乱斗",
    "squad busters": "爆裂小队",
    "8 ball pool": "8 球台球",
    "block blast!": "方块爆破",
    "coin master": "金币大师",
    "family island": "家庭岛",
    "idle heroes": "放置奇兵",
    "call of duty": "使命召唤",
    "candy crush": "糖果传奇",
    "magic tiles 3": "魔法钢琴 3",
    "cookie run: kingdom": "姜饼人王国",
    "evony": "王国纪元",
    "total battle: strategy games": "全面战争：策略",
    "tiles survive!": "瓷砖生存",
    "burst: a bubble shooter": "泡泡射击",
    "matchington mansion": "梦幻庄园",
    "wordscapes": "文字景观",
}


def classify(name: str, genres: list[str]) -> tuple[str, str, str]:
    """Return (playstyle label, regex hit, study note)."""
    key = name.lower().strip()
    for title, label in TITLE_STYLES.items():
        if key == title or key.startswith(title + " ") or key.startswith(title + "-"):
            return label, label, STYLE_NOTES.get(label, DEFAULT_PLAYSTYLE[2])
    haystack = " " + name.lower() + " "
    for label, pattern, note in PLAYSTYLES:
        if re.search(pattern, haystack, re.IGNORECASE):
            return label, label, note
    # fall back to the store genre when the title tells us nothing
    joined = " ".join(genres).lower()
    if "puzzle" in joined:
        return "Puzzle / 综合解谜", "", "综合解谜看题材反差、关卡新鲜度与提示广告节奏。"
    if "strategy" in joined:
        return "SLG / 4X 战争", "", "SLG 看轻玩法前置、联盟/赛季节奏与买量素材的“钩子”是否成立。"
    if "role playing" in joined:
        return "RPG / 抽卡", "", "RPG 看角色池、版本活动与 IP/美术资产。"
    if "casual" in joined:
        return "休闲 / 综合", "", "休闲大类看题材包装、首局节奏与广告承接。"
    if "simulation" in joined:
        return "Simulation / 经营", "", "模拟经营看目标可视化、装修/收集外显与轻社交。"
    return DEFAULT_PLAYSTYLE[0], "", DEFAULT_PLAYSTYLE[2]


def zh_name(name: str) -> str:
    key = name.lower().strip()
    if key in ZH_NAMES:
        return ZH_NAMES[key]
    for k, v in ZH_NAMES.items():
        if len(k) > 4 and key.startswith(k):
            return v
    return ""


def load_snapshot(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def list_snapshots(data_dir: Path) -> list[Path]:
    return sorted(data_dir.glob("*.json"))


def find_previous(data_dir: Path, current_date: str) -> Path | None:
    candidates = [p for p in list_snapshots(data_dir) if p.stem < current_date]
    return candidates[-1] if candidates else None


def _index(rows: list[dict]) -> dict[str, int]:
    return {r["id"]: r["rank"] for r in rows if r.get("id")}


def _enrich(rows: list[dict], prev_rows: list[dict] | None, day: date) -> list[dict]:
    prev = _index(prev_rows or [])
    out = []
    for row in rows:
        r = dict(row)
        prev_rank = prev.get(r["id"])
        r["prev_rank"] = prev_rank
        if not prev:
            r["status"] = "baseline"
            r["delta"] = None
        elif prev_rank is None:
            r["status"] = "new"
            r["delta"] = None
        elif prev_rank == r["rank"]:
            r["status"] = "flat"
            r["delta"] = 0
        elif r["rank"] < prev_rank:
            r["status"] = "up"
            r["delta"] = prev_rank - r["rank"]
        else:
            r["status"] = "down"
            r["delta"] = prev_rank - r["rank"]  # negative

        label, _, note = classify(r["name"], r.get("genres", []))
        r["playstyle"] = label
        r["study"] = note
        r["zh"] = zh_name(r["name"])
        r["release_days"] = None
        rd = r.get("release_date") or ""
        if rd:
            try:
                r["release_days"] = (day - date.fromisoformat(rd)).days
            except ValueError:
                r["release_days"] = None
        out.append(r)
    return out


def _moves(rows: list[dict], top_n: int = 30, min_gain: int = 6) -> tuple[list, list]:
    new_top = [
        r for r in rows
        if r["rank"] <= top_n and (r["prev_rank"] is None or r["prev_rank"] > top_n)
        and r["status"] != "baseline"
    ]
    risers = [
        r for r in rows
        if r["status"] == "up" and r["delta"] >= min_gain
    ]
    risers.sort(key=lambda r: -r["delta"])
    return new_top, risers


PLATFORM_LABELS = {
    "ios": "iOS App Store",
    "android": "Google Play",
}

PLATFORM_SOURCES = {
    "ios": "Apple App Store 官方 RSS（itunes.apple.com）",
    "android": "Google Play 官方榜单接口（batchexecute / rpcid=vyAe2）",
}


def platform_charts(snapshot: dict | None, platform: str) -> dict:
    """Charts for one platform. Older snapshots only carry iOS data."""
    if not snapshot:
        return {}
    if platform == "ios":
        return snapshot.get("charts") or {}
    return (snapshot.get("play") or {}).get("charts") or {}


def build_model(snapshot: dict, prev: dict | None, archive: list[str] | None = None,
                platform: str = "ios") -> dict:
    day = date.fromisoformat(snapshot["date"])
    charts = platform_charts(snapshot, platform)
    prev_charts = platform_charts(prev, platform)
    has_prev = bool(prev_charts)

    free = _enrich(charts.get("free_games", []), prev_charts.get("free_games"), day)
    grossing = _enrich(charts.get("grossing_games", []), prev_charts.get("grossing_games"), day)
    # Google Play only: Play's own New-releases chart (iOS has real release dates).
    new_releases = _enrich(charts.get("new_games", []), prev_charts.get("new_games"), day)

    new_top, risers = _moves(free)
    g_new_top, g_risers = _moves(grossing)

    # duel-chart: visible in both free and grossing top 50
    free_ids = {r["id"] for r in free[:50]}
    dual = [r for r in grossing[:50] if r["id"] in free_ids]
    for r in dual:
        fr = next(x for x in free if x["id"] == r["id"])
        r["free_rank"] = fr["rank"]

    fresh = [
        r for r in free[:100]
        if r["release_days"] is not None and 0 <= r["release_days"] <= 30
    ]
    fresh.sort(key=lambda r: r["rank"])

    boards = {}
    for key, rows in charts.items():
        boards[key] = rows

    # publisher footprint across free + grossing top 50
    footprint: dict[str, dict] = {}
    for r in free[:50]:
        p = r["publisher"] or "未知"
        footprint.setdefault(p, {"publisher": p, "count": 0, "best": 999, "titles": [], "grossing": 0})
        footprint[p]["count"] += 1
        footprint[p]["best"] = min(footprint[p]["best"], r["rank"])
        footprint[p]["titles"].append(r["name"])
    for r in grossing[:50]:
        p = r["publisher"] or "未知"
        footprint.setdefault(p, {"publisher": p, "count": 0, "best": 999, "titles": [], "grossing": 0})
        footprint[p]["count"] += 1
        footprint[p]["best"] = min(footprint[p]["best"], r["rank"])
        footprint[p]["grossing"] += 1
        if r["name"] not in footprint[p]["titles"]:
            footprint[p]["titles"].append(r["name"])

    publishers = sorted(
        footprint.values(), key=lambda x: (-x["count"], x["best"])
    )

    playstyle_counts: dict[str, int] = {}
    for r in free[:50]:
        playstyle_counts[r["playstyle"]] = playstyle_counts.get(r["playstyle"], 0) + 1
    playstyles = sorted(playstyle_counts.items(), key=lambda kv: -kv[1])

    play_meta = snapshot.get("play") or {}
    return {
        "date": snapshot["date"],
        "date_obj": day,
        "platform": platform,
        "platform_label": PLATFORM_LABELS.get(platform, platform),
        "supports_release": platform == "ios",
        "country": snapshot.get("country", "us"),
        "country_label": COUNTRY_LABELS.get(snapshot.get("country", "us"), snapshot.get("country", "").upper()),
        "source": PLATFORM_SOURCES.get(platform) or snapshot.get("source", ""),
        "fetched_at": (play_meta.get("fetched_at") if platform == "android" else None) or snapshot.get("fetched_at", ""),
        "fetched_at_local": snapshot.get("fetched_at_local", ""),
        "has_prev": has_prev,
        "prev_date": (prev or {}).get("date") if has_prev else None,
        "play": play_meta,
        "play_status": play_meta.get("status", "skipped"),
        "play_note": play_meta.get("note", ""),
        "free": free,
        "grossing": grossing,
        "new_releases": new_releases,
        "new_top": new_top,
        "risers": risers,
        "grossing_new_top": g_new_top,
        "grossing_risers": g_risers,
        "dual": dual,
        "fresh": fresh,
        "boards": boards,
        "publishers": publishers,
        "playstyles": playstyles,
        "archive": archive or [],
        "errors": snapshot.get("errors", []),
    }


def weekday_cn(day: date) -> str:
    return "周" + "一二三四五六日"[day.weekday()]


def human_time(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
        return dt.strftime("%Y/%m/%d %H:%M")
    except (TypeError, ValueError):
        return ""
