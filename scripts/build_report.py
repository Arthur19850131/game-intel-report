#!/usr/bin/env python3
"""Render the daily report to a self-contained HTML page.

    python scripts/build_report.py                 # latest snapshot -> index.html + archive
    python scripts/build_report.py --date 2026-12-08
    python scripts/build_report.py --all           # rebuild every snapshot

Output:
    index.html                      latest report
    archive/YYYY-MM-DD.html         one page per day
    archive/index.html              archive listing
"""

from __future__ import annotations

import argparse
import html
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import analysis  # noqa: E402
from theme import CSS, JS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

SITE_TITLE = "游戏产品动态与厂商学习日报"
SITE_SUB = "GAME INTELLIGENCE · DAILY CHART BRIEF"

NAV = [
    ("summary", "今日结论"),
    ("gallery", "图像速览"),
    ("free", "免费总榜"),
    ("moves", "榜单动态"),
    ("genres", "玩法拆分"),
    ("grossing", "收入榜"),
    ("publishers", "厂商视角"),
    ("method", "来源口径"),
]

BOARD_GROUPS = [
    ("puzzle", "益智解谜"),
    ("strategy", "策略 SLG"),
    ("rpg", "角色扮演"),
    ("casual", "休闲"),
    ("simulation", "模拟经营"),
    ("board", "棋牌"),
    ("card", "卡牌"),
]


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def short_label(playstyle: str) -> str:
    return playstyle.split("/")[-1].strip() if "/" in playstyle else playstyle


def short_study(note: str) -> str:
    if not note:
        return ""
    head = note.split("，")[0]
    return head if len(head) <= 22 else head[:21] + "…"


def chip(row: dict) -> str:
    status = row.get("status")
    if status == "baseline":
        return '<span class="d d--none">基线</span>'
    if status == "new":
        return '<span class="d d--new">新进</span>'
    if status == "up":
        return f'<span class="d d--up">↑{row["delta"]}</span>'
    if status == "down":
        return f'<span class="d d--down">↓{abs(row["delta"])}</span>'
    if status == "flat":
        return '<span class="d d--flat">持平</span>'
    return '<span class="d d--none">—</span>'


def tag(text: str, cls: str = "") -> str:
    return f'<span class="tag {cls}">{esc(text)}</span>'.replace("  ", " ")


def icon(row: dict, size: int = 42, cls: str = "prow__icon") -> str:
    src = row.get("icon") or ""
    if not src:
        return f'<span class="{cls}" style="display:block"></span>'
    return (
        f'<img class="{cls}" src="{esc(src)}" alt="{esc(row.get("name"))}" '
        f'width="{size}" height="{size}" loading="lazy" referrerpolicy="no-referrer" '
        f'onerror="this.style.visibility=\'hidden\'">'
    )


def name_block(row: dict, cls_n: str = "prow__name", cls_p: str = "prow__meta") -> str:
    name = esc(row.get("name"))
    zh = row.get("zh")
    label = f'{name}<span style="color:var(--faint);font-weight:500"> · {esc(zh)}</span>' if zh else name
    url = row.get("url") or ""
    inner = f'<a href="{esc(url)}" target="_blank" rel="noopener">{label}</a>' if url else label
    return f'<div class="{cls_n}">{inner}</div><div class="{cls_p}">{esc(row.get("publisher"))}</div>'


# ---------------------------------------------------------------- sections

def product_row(row: dict, show_note: bool = True) -> str:
    rank = row["rank"]
    top = " is-top" if rank <= 3 else ""
    note = ""
    if show_note and row.get("study"):
        note = f'<div class="note">读数：{esc(short_study(row["study"]))}</div>'
    return f"""
      <div class="prow">
        <div class="prow__rank{top}">{rank}</div>
        {icon(row)}
        <div class="prow__body">
          {name_block(row)}
          <div class="prow__tags">{tag(row.get("playstyle", ""), "tag--play")}{tag("iOS " + " / ".join(row.get("genres", [])[:1])) if row.get("genres") else ""}</div>
        </div>
        <div class="prow__side">{chip(row)}</div>
        {note}
      </div>"""


def move_list(rows: list[dict], empty: str, with_days: bool = False) -> str:
    if not rows:
        return f'<div class="sig__empty">{esc(empty)}</div>'
    items = []
    for i, r in enumerate(rows, 1):
        sub = esc(r.get("publisher"))
        if with_days and r.get("release_days") is not None:
            sub += f' · {r["release_days"]} 天'
        items.append(
            f'<li><span class="sig__idx">{i:02d}</span>{icon(r, 34, "")}'
            f'<div style="min-width:0"><div class="sig__name">{esc(r["name"])}</div>'
            f'<div class="sig__pub">{sub}</div></div>{chip(r)}</li>'
        )
    return "<ul>" + "".join(items) + "</ul>"


def signal_card(card_id: str, count: int, title: str, desc: str, items: list[dict],
                kind: str, empty: str, extra_cls: str = "") -> str:
    rows = []
    for i, row in enumerate(items[:5], 1):
        rows.append(f"""
          <li>
            <span class="sig__idx">{i:02d}</span>
            {icon(row, 34, "")}
            <div style="min-width:0">
              <div class="sig__name">{esc(row.get("name"))}</div>
              <div class="sig__pub">{esc(row.get("publisher"))}</div>
            </div>
            {chip(row)}
          </li>""")
    if items:
        body = "<ul>" + "".join(rows) + "</ul>"
    else:
        body = f'<div class="sig__empty">{esc(empty)}</div>'
    return f"""
      <article class="sig {extra_cls}" id="{card_id}">
        <div class="sig__head">
          <div class="sig__n" style="color:var(--{kind})">{count}</div>
          <div>
            <div class="sig__t">{esc(title)}</div>
            <div class="sig__d">{esc(desc)}</div>
          </div>
        </div>
        {body}
      </article>"""


def chart_table(rows: list[dict], scope: str, limit: int = 50, show_moves: bool = True) -> str:
    body = []
    for row in rows[:limit]:
        moved = "1" if row.get("status") in ("up", "down") or row.get("delta") else "0"
        search = " ".join([row.get("name", ""), row.get("publisher", ""), row.get("zh", ""),
                           row.get("playstyle", "")]).lower()
        body.append(f"""
          <tr data-moved="{moved}" data-search="{esc(search)}">
            <td class="c-rank">{row["rank"]}</td>
            <td class="c-game"><div class="game-cell">{icon(row, 34, "")}<div style="min-width:0">{name_block(row, "game-cell__n", "game-cell__p")}</div></div></td>
            <td class="c-genre">{esc(row.get("playstyle", ""))}</td>
            <td class="c-chg">{chip(row)}</td>
            <td class="c-note" style="color:var(--muted);font-size:12px">{esc(short_study(row.get("study", "")))}</td>
          </tr>""")
    seg = """
        <div class="seg" data-only-moves>
          <button aria-pressed="true" data-moved="0">全部</button>
          <button aria-pressed="false" data-moved="1">仅看变化</button>
        </div>""" if show_moves else ""
    return f"""
      <div data-filter-scope>
        <div class="tools">
          <label class="search">
            <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"></circle><path d="M20 20l-3.5-3.5"></path></svg>
            <input type="search" data-filter placeholder="搜索游戏 / 厂商 / 玩法（按 / 聚焦）" aria-label="搜索榜单">
          </label>
          {seg}
          <span class="count" data-count>{min(limit, len(rows))} / {min(limit, len(rows))}</span>
        </div>
        <div class="tblwrap">
          <table class="tbl">
            <thead><tr><th>排名</th><th>游戏</th><th>玩法族群</th><th>变化</th><th class="c-note">读数</th></tr></thead>
            <tbody>{''.join(body)}</tbody>
          </table>
        </div>
      </div>"""


def gallery(model: dict) -> str:
    picks: list[dict] = []
    seen = set()

    def add(row, why):
        if row["id"] in seen:
            return
        seen.add(row["id"])
        picks.append({"row": row, "why": why})

    for row in model["free"][:4]:
        add(row, "免费榜")
    for row in model["grossing"][:3]:
        add(row, "收入榜")
    for row in model["risers"][:3]:
        add(row, f"↑{row['delta']} 位")
    for row in model["dual"][:2]:
        add(row, "双榜")

    cards = []
    for pick in picks[:8]:
        row, why = pick["row"], pick["why"]
        cards.append(f"""
          <a class="gcard" href="{esc(row.get('url', '#'))}" target="_blank" rel="noopener">
            {icon(row, 46, "")}
            <div class="gcard__b">
              <div class="gcard__n">{esc(row.get('name'))}</div>
              <div class="gcard__m">{esc(row.get('publisher'))}</div>
              <div class="gcard__r">#{row['rank']} · {esc(why)}</div>
            </div>
          </a>""")
    return '<div class="gallery">' + "".join(cards) + "</div>"


def boards_section(model: dict) -> str:
    tabs, panels = [], []
    available = []
    for key, label in BOARD_GROUPS:
        free_rows = model["boards"].get(f"free_{key}") or []
        gross_rows = model["boards"].get(f"grossing_{key}") or []
        if not free_rows and not gross_rows:
            continue
        available.append((key, label, free_rows, gross_rows))

    for idx, (key, label, free_rows, gross_rows) in enumerate(available):
        selected = "true" if idx == 0 else "false"
        tabs.append(
            f'<button class="tab" role="tab" data-tab="{key}" aria-selected="{selected}">'
            f'{esc(label)}<span>{len(free_rows)}</span></button>'
        )

        def board(rows, title):
            items = []
            for row in rows[:12]:
                items.append(
                    f'<li>{icon(row, 30, "")}<div style="min-width:0">'
                    f'<div class="board__n">{esc(row.get("name"))}</div>'
                    f'<div class="board__p">{esc(row.get("publisher"))}</div></div>{chip(row)}</li>'
                )
            if not items:
                items.append('<li style="display:block;color:var(--faint)">暂无数据</li>')
            return f"""
              <div class="board">
                <div class="board__head">{esc(title)}<em>Top 12</em></div>
                <ol>{''.join(items)}</ol>
              </div>"""

        panels.append(f"""
          <div class="panel" data-panel="{key}" {'' if idx == 0 else 'hidden'}>
            <div class="boardgrid">
              {board(free_rows, label + " · 免费榜")}
              {board(gross_rows, label + " · 收入榜")}
            </div>
          </div>""")

    return f"""
      <div data-tabs>
        <div class="tabs" role="tablist">{''.join(tabs)}</div>
        {''.join(panels)}
      </div>"""


def publishers_table(model: dict) -> str:
    rows = model["publishers"][:15]
    if not rows:
        return ""
    top = rows[0]["count"] or 1
    body = []
    for p in rows:
        width = max(2, round(p["count"] / top * 100))
        titles = "、".join(p["titles"][:3])
        body.append(f"""
          <tr>
            <td style="font-weight:600">{esc(p['publisher'])}</td>
            <td class="num">{p['count']}</td>
            <td class="num">#{p['best'] if p['best'] < 999 else '—'}</td>
            <td style="color:var(--muted);font-size:12px">{esc(titles)}</td>
            <td style="width:140px"><div class="bar" style="width:{width}%"></div></td>
          </tr>""")
    return f"""
      <table class="pub">
        <thead><tr><th>厂商</th><th class="num">在榜产品</th><th class="num">最佳排名</th><th>代表产品</th><th></th></tr></thead>
        <tbody>{''.join(body)}</tbody>
      </table>"""


def method_block(model: dict) -> str:
    platform = model["platform"]
    if platform == "android":
        play_note = {
            "ok": "本次 Play 榜单全部抓取成功。",
            "partial": f"{model.get('play_note') or '部分榜单抓取失败'}，缺失的榜单在页面中显示为「暂无数据」。",
            "unavailable": "本次 Play 接口不可达，Play 视图仅显示缺失提示，iOS 视图不受影响。",
            "skipped": "本次未采集 Google Play 数据。",
        }.get(model.get("play_status", "skipped"), "")
        extra = f"""
          <li><b>Google Play 口径：</b>榜单直接取自 Play 商店自身的榜单接口，排序与 Play Store 的 Top Charts 一致；接口单榜返回 100 名，页面展示前 50。</li>
          <li><b>发行日期：</b>该接口不返回发行日期，因此 Play 视图不提供「30 天内新游」，改用「收入榜 Top 10」卡片；排名变化、新进 Top30、上升幅度均照常计算。</li>
          <li><b>采集状态：</b>{esc(play_note)}</li>"""
    else:
        extra = """
          <li><b>新游：</b>商店发行日期距快照日期 30 天以内，且进入收录榜单。</li>
          <li><b>Google Play：</b>Play 数据在独立视图呈现，可点标题下方切换器查看。</li>"""

    return f"""
      <div class="method">
        <h3>口径与来源</h3>
        <ul>
          <li><b>数据来源：</b>{esc(model['source'])}，公开榜单接口，无需密钥。</li>
          <li><b>地区 / 平台：</b>{esc(model['country_label'])} · {esc(model['platform_label'])}。</li>
          <li><b>抓取时间：</b>{esc(model['fetched_at_local'])}（北京时间）。榜单由平台侧滚动更新，官方未公布刷新间隔。</li>
          <li><b>排名变化：</b>与最近一个历史快照（{esc(model['prev_date'] or '无')}）同榜对比；跨榜、跨平台均不做换算。</li>
          {extra}
          <li><b>玩法族群：</b>按产品名关键词归类，仅用于快速扫描，不等于商店官方分类。</li>
        </ul>
        <p style="margin-top:12px;color:var(--faint)">采集脚本 <code>scripts/fetch_charts.py</code> · Play 客户端 <code>scripts/play_api.py</code> · 渲染脚本 <code>scripts/build_report.py</code> · 每日快照存于 <code>data/</code>。</p>
      </div>"""


def plate(model: dict, prefix: str, *, is_archive: bool, prev_link: str | None,
          next_link: str | None) -> str:
    """One platform's full view: hero, KPIs and the eight sections."""
    def pid(name: str) -> str:
        return f"{prefix}-{name}"

    d: date = model["date_obj"]
    n_charts = len([k for k, v in model["boards"].items() if v])
    n_rows = sum(len(v) for v in model["boards"].values())
    styled = [(s, n) for s, n in model["playstyles"] if not s.startswith("综合休闲")]
    top_styles = [short_label(s) for s, _ in styled[:3]]
    while len(top_styles) < 3:
        top_styles.append("新游")
    headline = f"{d.month} 月 {d.day} 日更新：{top_styles[0]}、{top_styles[1]}与{top_styles[2]}观察"

    if model["has_prev"]:
        compare = (f"与 {model['prev_date']} 同榜对比：新进 Top30 <b>{len(model['new_top'])}</b> 款，"
                   f"上升≥6 位 <b>{len(model['risers'])}</b> 款。")
        count_line = f"覆盖 {n_charts} 张榜单 / {n_rows} 条排名 · {compare}"
    else:
        count_line = (f"覆盖 {n_charts} 张榜单 / {n_rows} 条排名 · 本次为基线快照，"
                      f"排名变化自下一个快照起自动生成。")
    if model["errors"]:
        count_line += f"（{len(model['errors'])} 张榜单抓取失败）"

    empty_prev = "首个基线快照，明日自动对比。" if not model["has_prev"] else "今日无新增。"

    archive_link = ('<a class="pill" href="archive/index.html">全部存档</a>' if not is_archive
                    else '<a class="pill" href="index.html">存档索引</a>')
    prev_btn = f'<a class="pill" href="{esc(prev_link)}">← 前一日</a>' if prev_link else ""
    next_btn = f'<a class="pill" href="{esc(next_link)}">后一日 →</a>' if next_link else ""

    top_free = model["free"][0] if model["free"] else None
    top_gross = model["grossing"][0] if model["grossing"] else None

    def top_gross_kpi() -> tuple[str, str, str, bool]:
        if top_gross:
            return ("kpi--down", "收入榜第 1", esc(top_gross["name"]), esc(top_gross["publisher"]), True)
        return ("kpi--down", "收入榜第 1", "—", "无数据", False)

    if model["has_prev"]:
        kpis = [
            ("kpi--accent", "免费榜第 1", esc(top_free["name"]) if top_free else "—",
             esc(top_free["publisher"]) if top_free else "无数据", True),
            ("kpi--up", "新进 Top30", str(len(model["new_top"])), "较上一快照跃入前 30", False),
            ("kpi--new", "上升 ≥6 位", str(len(model["risers"])), "同榜排名显著上行", False),
        ]
        if model["supports_release"]:
            kpis.append(("kpi--down", "30 天内新游", str(len(model["fresh"])), "发行 30 天内已上榜", False))
        else:
            kpis.append(top_gross_kpi())
    else:
        kpis = [
            ("kpi--accent", "免费榜第 1", esc(top_free["name"]) if top_free else "—",
             esc(top_free["publisher"]) if top_free else "无数据", True),
            ("kpi--up", "免费 + 收入双榜", str(len(model["dual"])), "同时进入两侧前 50", False),
            ("kpi--new", "覆盖榜单", str(n_charts), f"共 {n_rows} 条排名记录", False),
            top_gross_kpi(),
        ]
    kpi_html = "".join(
        f'<div class="kpi {cls}"><div class="kpi__label">{esc(lbl)}</div>'
        f'<div class="kpi__value" style="font-size:{"18px" if big else "27px"}">{val}</div>'
        f'<div class="kpi__hint">{hint}</div></div>'
        for cls, lbl, val, hint, big in kpis
    )

    if model["platform"] == "ios":
        third_card = signal_card(pid("sig-fresh"), len(model["fresh"]), "30 天内新游",
                                 "商店发行日期距今 30 天内且已上榜", model["fresh"], "accent",
                                 "暂无新游上榜。")
    else:
        top10 = model["grossing"][:10]
        third_card = signal_card(pid("sig-gross"), len(top10), "收入榜 Top 10",
                                 "Play 收入榜前 10，看长期承接", top10, "accent", "暂无收入榜数据。")

    signals = "".join([
        signal_card(pid("sig-new"), len(model["new_top"]), "新进 Top30",
                    "昨日在前 30 名之外，今日进入前 30", model["new_top"], "new", empty_prev),
        signal_card(pid("sig-rise"), len(model["risers"]), "上升 ≥6 位",
                    "同榜较上一快照上升至少 6 位", model["risers"], "up", empty_prev),
        third_card,
        signal_card(pid("sig-dual"), len(model["dual"]), "免费 + 收入双榜",
                    "同时进入免费榜与收入榜前 50", model["dual"], "down", "暂无同时登榜产品。"),
    ])

    moves_extra = ""
    if len(model["risers"]) > 5:
        extra = "".join(
            f'<li><span class="sig__idx">{i:02d}</span>{icon(r, 34, "")}<div style="min-width:0">'
            f'<div class="sig__name">{esc(r["name"])}</div>'
            f'<div class="sig__pub">{esc(r["publisher"])}</div></div>{chip(r)}</li>'
            for i, r in enumerate(model["risers"][5:15], 6)
        )
        more_id = pid("more-risers")
        moves_extra = (f'<div id="{more_id}" hidden><ul>{extra}</ul></div>'
                       f'<div style="padding:10px 16px;border-top:1px solid var(--line)">'
                       f'<button class="tab" data-expand="#{more_id}" '
                       f'data-more="展开其余 {len(model["risers"]) - 5} 款" '
                       f'data-less="收起">展开其余 {len(model["risers"]) - 5} 款</button></div>')

    fresh_extra = ""
    if len(model["fresh"]) > 5:
        extra = "".join(
            f'<li><span class="sig__idx">{i:02d}</span>{icon(r, 34, "")}<div style="min-width:0">'
            f'<div class="sig__name">{esc(r["name"])}</div>'
            f'<div class="sig__pub">{esc(r["publisher"])} · 发行 {esc(r["release_date"])} · {r["release_days"]} 天</div>'
            f'</div>{chip(r)}</li>'
            for i, r in enumerate(model["fresh"][5:12], 6)
        )
        more_id = pid("more-fresh")
        fresh_extra = (f'<div id="{more_id}" hidden><ul>{extra}</ul></div>'
                       f'<div style="padding:10px 16px;border-top:1px solid var(--line)">'
                       f'<button class="tab" data-expand="#{more_id}" '
                       f'data-more="展开其余 {len(model["fresh"]) - 5} 款" '
                       f'data-less="收起">展开其余 {len(model["fresh"]) - 5} 款</button></div>')

    playstyle_bars = "".join(
        f'<div style="display:flex;align-items:center;gap:10px;margin:6px 0">'
        f'<span style="width:150px;font-size:12.5px;color:var(--ink-2)">{esc(label)}</span>'
        f'<span style="flex:1;height:6px;background:var(--flat-soft);border-radius:4px;overflow:hidden">'
        f'<span style="display:block;height:100%;width:{round(n / max(1, model["playstyles"][0][1]) * 100)}%;'
        f'background:var(--accent)"></span></span>'
        f'<span style="font:600 11px/1 var(--mono);color:var(--muted);width:22px;text-align:right">{n}</span></div>'
        for label, n in model["playstyles"][:8]
    )

    notice = ""
    if model["platform"] == "android" and model.get("play_status") not in (None, "ok"):
        tone = "warn" if model.get("play_status") == "partial" else "bad"
        notice = (f'<div class="notice notice--{tone}"><b>Google Play 采集提示：</b>'
                  f'{esc(model.get("play_note") or "部分榜单缺失")}</div>')

    return f"""
  {notice}
  <section class="hero" id="{pid('top')}">
    <div class="hero__grid">
      <div>
        <div class="kicker">{esc(model['platform_label'])} · Daily Brief · {esc(model['date'])}</div>
        <h1 class="hero__title">{esc(headline)}</h1>
        <p class="hero__lede">{esc(model['country_label'])}游戏榜单快照 · 抓取时间 <b>{esc(model['fetched_at_local'])}</b>（北京时间）；官方未提供榜单刷新间隔。{count_line}</p>
      </div>
      <aside class="hero__side">
        <dl>
          <dt>日报日期</dt><dd>{esc(model['date'])}</dd>
          <dt>地区</dt><dd>{esc(model['country_label'])}</dd>
          <dt>平台</dt><dd>{esc(model['platform_label'])}</dd>
          <dt>榜单源</dt><dd>{esc(model['platform_label'])} 官方接口</dd>
          <dt>对照快照</dt><dd>{esc(model['prev_date'] or '基线')}</dd>
          <dt>覆盖榜单</dt><dd>{n_charts} 张 / {n_rows} 条</dd>
        </dl>
      </aside>
    </div>
    <div class="kpis">{kpi_html}</div>
  </section>

  <section id="{pid('summary')}">
    <div class="sec-head"><span class="sec-num">01</span><h2 class="sec-title">今日信号</h2></div>
    <p class="sec-note">每条信号都对应具体产品：先看图标、名称与排名，再下钻到完整榜单。</p>
    <div class="signals">
      {signals}
    </div>
  </section>

  <section id="{pid('gallery')}">
    <div class="sec-head"><span class="sec-num">02</span><h2 class="sec-title">图像速览</h2></div>
    <p class="sec-note">今天最值得先看的产品与位置，点开直达商店页。</p>
    {gallery(model)}
  </section>

  <section id="{pid('free')}">
    <div class="sec-head">
      <span class="sec-num">03</span><h2 class="sec-title">游戏免费总榜 Top 50</h2>
      <div class="sec-tools"><span class="pill">{esc(model['country_label'])} · {esc(model['platform_label'])}</span></div>
    </div>
    <p class="sec-note">不按品类过滤，先看整体免费榜的位置与移动方向；「读数」列是玩法层的快速提示。</p>
    {chart_table(model['free'], 'free')}
  </section>

  <section id="{pid('moves')}">
    <div class="sec-head"><span class="sec-num">04</span><h2 class="sec-title">榜单动态</h2></div>
    <p class="sec-note">只保留经过前后快照核验的变化，避免把未核验波动写成结论。</p>
    <div class="signals">
      <article class="sig">
        <div class="sig__head">
          <div class="sig__n" style="color:var(--up)">{len(model['risers'])}</div>
          <div><div class="sig__t">上升榜（≥6 位）</div><div class="sig__d">同榜对比，按上升幅度排序</div></div>
        </div>
        {move_list(model['risers'][:5], empty_prev)}
        {moves_extra}
      </article>
      <article class="sig">
        <div class="sig__head">
          <div class="sig__n" style="color:var(--accent)">{len(model['fresh']) if model['supports_release'] else len(model['grossing'][:10])}</div>
          <div><div class="sig__t">{'新游上榜（30 天内）' if model['supports_release'] else '收入榜前 10'}</div>
          <div class="sig__d">{'发行日期距快照 ≤30 天' if model['supports_release'] else 'Play 收入榜当前前 10 名'}</div></div>
        </div>
        {(move_list(model['fresh'][:5], '暂无新游上榜。', with_days=True) + fresh_extra) if model['supports_release'] else move_list(model['grossing'][:5], '暂无收入榜数据。')}
      </article>
    </div>
  </section>

  <section id="{pid('genres')}">
    <div class="sec-head"><span class="sec-num">05</span><h2 class="sec-title">玩法拆分</h2></div>
    <p class="sec-note">按品类拆开看免费与收入两侧，同一产品在不同榜的位置差异本身就是信息。</p>
    <div style="display:grid;grid-template-columns:1.15fr .85fr;gap:18px;align-items:start;margin-bottom:18px">
      <div class="method" style="padding:16px 18px">
        <h3 style="margin-bottom:10px">免费榜 Top 50 玩法分布</h3>
        {playstyle_bars}
      </div>
      <div class="method" style="padding:16px 18px">
        <h3 style="margin-bottom:6px">怎么读这张表</h3>
        <p>玩法标签由产品名关键词归类，用于快速扫面；判断产品力仍要回到首局体验、关卡产能与商业化设计。</p>
      </div>
    </div>
    {boards_section(model)}
  </section>

  <section id="{pid('grossing')}">
    <div class="sec-head">
      <span class="sec-num">06</span><h2 class="sec-title">游戏收入榜 Top 50</h2>
      <div class="sec-tools"><span class="pill">{esc(model['platform_label'])} · {esc(model['country_label'])}</span></div>
    </div>
    <p class="sec-note">收入榜看长期承接：题材包装、活动排期、礼包与赛季节奏。</p>
    {chart_table(model['grossing'], 'grossing')}
  </section>

  <section id="{pid('publishers')}">
    <div class="sec-head"><span class="sec-num">07</span><h2 class="sec-title">厂商视角</h2></div>
    <p class="sec-note">按免费榜与收入榜前 50 合并统计，看在榜产品数与最佳排名。</p>
    {publishers_table(model)}
  </section>

  <section id="{pid('method')}">
    <div class="sec-head"><span class="sec-num">08</span><h2 class="sec-title">来源口径</h2></div>
    {method_block(model)}
  </section>

  <div class="footer">
    <span>生成于 {esc(model['fetched_at_local'])} · {esc(model['platform_label'])} · {esc(SITE_TITLE)}</span>
    <a href="#{pid('top')}" class="toTop">回到顶部 ↑</a>
  </div>"""


def page(models: dict[str, dict], *, is_archive: bool, prev_link: str | None,
         next_link: str | None) -> str:
    """Document shell: header with the platform switch, then one plate per platform."""
    order = [p for p in ("android", "ios") if models.get(p)]
    if not order:
        raise ValueError("no platform model to render")
    default = order[0]
    primary = models[default]
    d: date = primary["date_obj"]

    switch = "".join(
        f'<button role="tab" data-plat="{p}" aria-selected="{"true" if p == default else "false"}">'
        f'{esc(models[p]["platform_label"])}</button>'
        for p in order
    )

    navs = []
    for p in order:
        links = "".join(f'<a href="#{p}-{i}">{esc(t)}</a>' for i, t in NAV)
        if is_archive:
            links = '<a href="../index.html">← 最新日报</a>' + links
        hidden = "" if p == default else " hidden"
        navs.append(f'<nav class="nav" data-nav="{p}"{hidden}>{links}</nav>')

    archive_link = ('<a class="pill" href="archive/index.html">全部存档</a>' if not is_archive
                    else '<a class="pill" href="index.html">存档索引</a>')
    prev_btn = f'<a class="pill" href="{esc(prev_link)}">← 前一日</a>' if prev_link else ""
    next_btn = f'<a class="pill" href="{esc(next_link)}">后一日 →</a>' if next_link else ""

    plates = "".join(
        f'<div class="plate" data-plate="{p}"{"" if p == default else " hidden"}>'
        + plate(models[p], p, is_archive=is_archive, prev_link=prev_link, next_link=next_link)
        + "</div>"
        for p in order
    )

    desc = (f"{primary['country_label']} iOS 与 Google Play 游戏榜单日报，{primary['date']}。"
            f"免费榜、收入榜、玩法拆分与厂商视角，可切换平台查看。")

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(SITE_TITLE)} · {esc(primary['date'])}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(SITE_TITLE)} · {esc(primary['date'])}">
<meta property="og:description" content="{esc(desc)}">
<meta name="theme-color" content="#16233c">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%2316233c'/%3E%3Ctext x='32' y='42' font-family='monospace' font-size='24' font-weight='700' fill='%23fff' text-anchor='middle'%3EGI%3C/text%3E%3C/svg%3E">
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="wrap">
    <div class="topbar__main">
      <div class="brand">
        <div class="brand__mark">GI</div>
        <div class="brand__text">
          <div class="brand__title">{esc(SITE_TITLE)}</div>
          <div class="brand__sub">{esc(SITE_SUB)}</div>
        </div>
      </div>
      <div class="topbar__meta">
        <span class="pill pill--ink">{esc(primary['date'])} {esc(analysis.weekday_cn(d))}</span>
        <span class="pill">{esc(primary['country_label'])}</span>
        {prev_btn}{next_btn}{archive_link}
      </div>
    </div>
    <div class="platbar">
      <div class="seg seg--plat" data-plat-switch role="tablist" aria-label="选择平台">{switch}</div>
      <span class="platbar__hint">切换平台查看同一天的 iOS 与 Google Play 榜单</span>
    </div>
    {''.join(navs)}
  </div>
</header>

<main class="wrap">
{plates}
</main>
<script>{JS}</script>
</body>
</html>
"""


def archive_index(out_dir: Path) -> None:
    arch = out_dir / "archive"
    arch.mkdir(parents=True, exist_ok=True)
    items = sorted([p.stem for p in arch.glob("*.html") if p.stem != "index"], reverse=True)
    rows = "".join(
        f'<li><a href="{d}.html">{d}</a><span>{analysis.weekday_cn(date.fromisoformat(d))}</span></li>'
        for d in items
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>存档 · {esc(SITE_TITLE)}</title>
<style>{CSS}
.archive-list{{list-style:none;padding:0;margin:16px 0;background:var(--surface);border:1px solid var(--line);
border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow)}}
.archive-list li{{display:flex;justify-content:space-between;padding:12px 18px;border-top:1px solid var(--line)}}
.archive-list li:first-child{{border-top:0}}
.archive-list a{{font-weight:600;font-family:var(--mono);font-size:13px}}
.archive-list a:hover{{color:var(--accent)}}
.archive-list span{{color:var(--faint);font-size:12px}}
</style></head>
<body><header class="topbar"><div class="wrap"><div class="topbar__main">
<div class="brand"><div class="brand__mark">GI</div><div class="brand__text">
<div class="brand__title">{esc(SITE_TITLE)}</div><div class="brand__sub">ARCHIVE</div></div></div>
<div class="topbar__meta"><a class="pill pill--ink" href="../index.html">最新日报 →</a></div>
</div></div></header>
<main class="wrap" style="padding-top:34px">
<h1 style="font-size:26px">全部存档</h1>
<p style="color:var(--muted);margin-top:8px">共 {len(items)} 期 · 每日一份，按日期倒序。</p>
<ul class="archive-list">{rows or '<li style="color:var(--faint)">暂无存档</li>'}</ul>
<div class="footer"><a href="../index.html">← 返回最新日报</a></div>
</main></body></html>"""
    (arch / "index.html").write_text(html_doc, encoding="utf-8")


def build_one(data_dir: Path, out_dir: Path, day: str) -> dict:
    snap_path = data_dir / f"{day}.json"
    snapshot = analysis.load_snapshot(snap_path)
    prev_path = analysis.find_previous(data_dir, day)
    prev = analysis.load_snapshot(prev_path) if prev_path else None

    models: dict[str, dict] = {}
    for platform in ("android", "ios"):
        if not analysis.platform_charts(snapshot, platform):
            continue
        models[platform] = analysis.build_model(snapshot, prev, platform=platform)
    if not models:  # snapshot without any chart data: still render the shell
        models["ios"] = analysis.build_model(snapshot, prev, platform="ios")

    arch_dir = out_dir / "archive"
    days = sorted([p.stem for p in data_dir.glob("*.json")])
    prev_link = next_link = None
    if day in days:
        i = days.index(day)
        if i > 0:
            prev_link = f"{days[i-1]}.html"
        if i < len(days) - 1:
            next_link = f"{days[i+1]}.html"

    doc = page(models, is_archive=True, prev_link=prev_link, next_link=next_link)
    arch_dir.mkdir(parents=True, exist_ok=True)
    (arch_dir / f"{day}.html").write_text(doc, encoding="utf-8")

    latest = days[-1]
    if day == latest:
        (out_dir / "index.html").write_text(
            page(models, is_archive=False, prev_link=prev_link, next_link=None), encoding="utf-8"
        )
    return {"day": day, "rows": len(models["ios"]["free"]), "latest": day == latest}


def main() -> int:
    ap = argparse.ArgumentParser(description="Render the daily chart report.")
    ap.add_argument("--date", default=None, help="YYYY-MM-DD (default: latest snapshot)")
    ap.add_argument("--all", action="store_true", help="rebuild every snapshot")
    ap.add_argument("--data-dir", default=str(ROOT / "data"))
    ap.add_argument("--out-dir", default=str(ROOT))
    args = ap.parse_args()

    data_dir = Path(args.data_dir)
    out_dir = Path(args.out_dir)
    days = sorted([p.stem for p in data_dir.glob("*.json")])
    if not days:
        print(f"No snapshots in {data_dir}. Run scripts/fetch_charts.py first.")
        return 1

    targets = days if args.all else [args.date or days[-1]]
    for day in targets:
        if day not in days:
            print(f"Snapshot {day} not found.")
            return 1
        info = build_one(data_dir, out_dir, day)
        flag = " (index)" if info["latest"] else ""
        print(f"  built archive/{day}.html{flag}")

    archive_index(out_dir)
    print(f"Done. Latest: {days[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
