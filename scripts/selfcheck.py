#!/usr/bin/env python3
"""End-to-end check of the rank-delta pipeline.

The live snapshot has no predecessor on the first day, so this script builds a
synthetic "yesterday" from today's data (swap a few ranks), renders the report
into a temp directory, and asserts the movement UI actually fires.

    python scripts/selfcheck.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analysis  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TODAY = sorted(p.stem for p in (ROOT / "data").glob("*.json"))[-1]


def build_yesterday(snapshot: dict) -> tuple[dict, str, str]:
    """Derive a previous day from today's data.

    The apps that sit at #12 and #22 today were much lower yesterday (#40 and
    #45), so today they read as a +28 rise and a +23 rise / new Top-30 entry.
    """
    prev = json.loads(json.dumps(snapshot))
    prev["date"] = "2000-01-01"
    rows = sorted(prev["charts"]["free_games"], key=lambda r: r["rank"])

    app12 = rows[11]
    app22 = rows[21]
    rest = [r for r in rows if r is not app12 and r is not app22]
    rest.insert(43, app22)   # -> yesterday rank 45 after the next insert
    rest.insert(39, app12)   # -> yesterday rank 40
    for i, r in enumerate(rest, 1):
        r["rank"] = i
    prev["charts"]["free_games"] = rest
    return prev, app22["name"], app12["name"]


def main() -> int:
    snap_path = ROOT / "data" / f"{TODAY}.json"
    snapshot = json.loads(snap_path.read_text(encoding="utf-8"))
    prev, dropped_name, riser_name = build_yesterday(snapshot)

    tmp = ROOT / ".selfcheck-tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    if tmp.exists():
        print(f"cannot clear {tmp}")
        return 1
    tmp.mkdir(parents=True)
    try:
        data = tmp / "data"
        out = tmp / "out"
        data.mkdir()
        shutil.copy2(snap_path, data / f"{TODAY}.json")
        (data / "2000-01-01.json").write_text(
            json.dumps(prev, ensure_ascii=False), encoding="utf-8"
        )

        proc = subprocess.run(
            [sys.executable, str(HERE / "build_report.py"),
             "--data-dir", str(data), "--out-dir", str(out)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if proc.returncode != 0:
            print(proc.stdout, proc.stderr)
            return 1

        html = (out / "index.html").read_text(encoding="utf-8")

        model = analysis.build_model(snapshot, prev)
        riser_deltas = sorted((r["delta"] for r in model["risers"]), reverse=True)
        new_top_names = [r["name"] for r in model["new_top"]]

        android = analysis.build_model(snapshot, prev, platform="android")
        play_ok = bool(analysis.platform_charts(snapshot, "android"))

        checks = [
            ("渲染成功", len(html) > 50_000),
            ("模型：识别出 +28 与 +23", riser_deltas[:2] == [28, 23]),
            ("模型：#22 计入新进 Top30", dropped_name in new_top_names),
            ("HTML：出现 ↑28 筹码", "↑28" in html),
            ("HTML：出现 ↑23 筹码", "↑23" in html),
            ("HTML：写入对照日期", "2000-01-01" in html),
            ("HTML：不再是基线叙事", "基线快照" not in html),
            ("模型：无前日时状态为 baseline",
             analysis._enrich(snapshot["charts"]["free_games"][:3], None, date(2026, 12, 8))[0]["status"] == "baseline"),
            ("页面：默认平台为 Google Play",
             'data-plate="android"' in html and '<button role="tab" data-plat="android" aria-selected="true"' in html),
            ("页面：包含 iOS 视图", 'data-plate="ios"' in html and 'id="ios-free"' in html),
            ("页面：平台切换器存在", 'data-plat-switch' in html),
        ]
        if play_ok:
            checks += [
                ("Play 模型：有免费榜", len(android["free"]) > 0),
                ("Play 模型：有收入榜", len(android["grossing"]) > 0),
                ("Play 模型：平台标签正确", android["platform_label"] == "Google Play"),
                ("Play 模型：不提供发行日期", android["supports_release"] is False),
                ("HTML：出现 Play 应用链接", "play.google.com/store/apps/details" in html),
            ]
        ok = True
        for label, passed in checks:
            print(("  PASS  " if passed else "  FAIL  ") + label)
            ok = ok and passed
        print(f"\n  riser: {riser_name}   new-to-Top30: {dropped_name}")
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
