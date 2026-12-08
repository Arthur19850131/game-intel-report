# 游戏产品动态与厂商学习日报

一个自托管的「游戏榜单情报日报」静态站：每天抓一次 App Store 榜单，自动生成带排名变化、玩法拆分和厂商视角的单页报告，并留存历史存档。

> 说明：这是按你分享的站点结构**重新实现**的同款工具（自己的抓取、分析、渲染与样式代码），不是原站文件或源码的拷贝。信息架构、日报节奏与交互（榜单表、变化筹码、玩法拆分、展开更多、存档）保持一致，视觉是自己的一套设计。

## 效果

- 首页 `index.html`：当天日报（今日信号 / 图像速览 / 免费总榜 Top 50 / 榜单动态 / 玩法拆分 / 收入榜 / 厂商视角 / 来源口径）
- 存档 `archive/YYYY-MM-DD.html`：每天一份，可回看任意历史日期
- 存档索引 `archive/index.html`

单页自包含（CSS/JS 内联），可以直接双击打开，也可以丢到任意静态托管。

## 快速开始

需要 Python 3.10+，无第三方依赖。

```bash
# 1. 抓取当天快照 -> data/YYYY-MM-DD.json
python scripts/fetch_charts.py

# 2. 渲染日报 -> index.html + archive/
python scripts/build_report.py

# 3. 本地预览
python scripts/serve.py          # http://127.0.0.1:8765
```

常用参数：

```bash
python scripts/fetch_charts.py --country jp          # 换区（us/jp/kr/gb/hk/tw/sg…）
python scripts/build_report.py --date 2026-12-08     # 指定某天
python scripts/build_report.py --all                 # 全量重建存档
python scripts/selfcheck.py                          # 端到端自检（验证变化计算与渲染）
```

## 目录结构

```
game-intel-report/
├── index.html                 # 最新日报（生成物）
├── archive/                   # 每日存档 + 存档索引（生成物）
├── data/YYYY-MM-DD.json       # 每日原始快照（抓取物，用于算变化）
├── scripts/
│   ├── fetch_charts.py        # 抓取 App Store 榜单 -> data/
│   ├── analysis.py            # 排名对比、玩法归类、厂商聚合
│   ├── build_report.py        # 渲染 HTML（单页内联）
│   ├── theme.py               # 样式与前端交互
│   ├── serve.py               # 本地预览服务器
│   └── selfcheck.py           # 端到端自检
└── .github/workflows/daily.yml  # 每天自动抓取 + 渲染 + 提交
```

## 数据源与口径

| 项目 | 说明 |
| --- | --- |
| 主数据源 | Apple App Store 官方 RSS（`itunes.apple.com/.../rss/topfreeapplications\|topgrossingapplications`），公开、免密钥 |
| 覆盖榜单 | 14 张：游戏免费/收入总榜（Top 100）+ 益智、策略、RPG、休闲、模拟、棋牌、卡牌各 50 |
| 排名变化 | 与 `data/` 中最近一个历史快照同榜对比；首日无对照时标注「基线」 |
| 新游 | 商店发行日期距快照 ≤30 天且已上榜 |
| 玩法族群 | 按产品名关键词 + 已知产品映射归类，仅用于快速扫描，不等同官方分类 |
| Google Play | 可选。该域名在部分网络（尤其国内）不可达，抓取脚本会探测并降级；报告以 iOS 榜单为准 |

首次运行只有一份快照，页面上变化列显示「基线」，属于正常现象——第二天再抓一次，新进 Top30、上升 ≥6 位、排名涨跌都会自动出现。想立刻验证这条链路，跑 `python scripts/selfcheck.py`。

## 发布到 GitHub Pages（每天自动更新）

仓库已初始化并提交好，只差推到你的 GitHub。共 5 步，约 3 分钟。

**1. 在 GitHub 新建仓库**
打开 https://github.com/new ，仓库名建议 `game-intel-report`，可见性选 **Public**（免费版 Pages 只支持公开仓库），**不要**勾选 "Add a README / .gitignore / license"（避免和本地冲突）。建好后复制仓库地址。

**2. 推送本地代码**

```powershell
cd game-intel-report
.\push.ps1 -RepoUrl https://github.com/<你的用户名>/game-intel-report.git
```

**3. 打开 Pages**
仓库 → Settings → Pages → Source 选 `Deploy from a branch` → Branch 选 `main`、目录 `/ (root)` → Save。
一两分钟后地址生效：`https://<你的用户名>.github.io/game-intel-report/`

**4. 给 Actions 写权限（这一步最容易漏）**
仓库 → Settings → Actions → General → 页面底部 Workflow permissions → 选 **Read and write permissions** → Save。
不设的话，定时任务能抓取、能渲染，但**推不回去**，第二天算不了排名变化。

**5. 手动跑一次验证**
仓库 → Actions → 左侧 `daily-report` → Run workflow。
跑完看提交记录里有没有新 commit，再打开 Pages 地址确认是当天日期。

之后每天 UTC 23:30（北京时间 07:30）自动执行：抓快照 → 重建页面 → 提交 → Pages 自动重新部署。你只管打开链接。

### 已知限制

- **仓库会慢慢变大**：每天新增约 0.4 MB 的 `data/*.json` 快照。一年约 150 MB。介意的话，定期删掉几年前的 `data/` 和 `archive/` 旧文件即可（删掉后那些日期的「排名变化」会变成基线）。
- **时区**：报告日期按北京时间（Asia/Shanghai）取，cron 按 UTC 写，改时间请同时换算。
- **免费额度**：公开仓库的 Actions 不计费；每天一次跑约 1 分钟。

## 定制

- **换地区/平台**：`fetch_charts.py` 的 `--country`；韩国、日本、台湾等区差异明显，适合做区域对比。
- **加/减榜单**：`fetch_charts.py` 里 `CHARTS` 字典（feed 类型 + genre id + 条数）。
- **genre id**：已核对 Apple 真实返回值，见 `GENRES`（Puzzle=7012、Strategy=7017、RPG=7014…）。
- **玩法关键词**：`analysis.py` 的 `PLAYSTYLES`（顺序即优先级）与 `TITLE_STYLES`（按产品名精确映射）。
- **视觉**：`theme.py` 的 CSS 变量（`--brand` / `--accent` / 字体栈）。

## 许可

自用工具，代码可自由修改。抓取内容版权归 Apple 及各游戏厂商，报告仅用于内部研究。
