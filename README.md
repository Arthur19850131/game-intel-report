# 游戏产品动态与厂商学习日报

一个自托管的「游戏榜单情报日报」静态站：每天抓一次 App Store 榜单，自动生成带排名变化、玩法拆分和厂商视角的单页报告，并留存历史存档。

> 说明：这是按你分享的站点结构**重新实现**的同款工具（自己的抓取、分析、渲染与样式代码），不是原站文件或源码的拷贝。信息架构、日报节奏与交互（榜单表、变化筹码、玩法拆分、展开更多、存档）保持一致，视觉是自己的一套设计。

## 效果

- 首页 `index.html`：双平台日报，标题下方可切换 **Google Play** / **iOS App Store**（默认 Google Play）
- 每个平台各自包含：今日信号 / 图像速览 / 免费总榜 Top 50 / 榜单动态 / 玩法拆分 / 收入榜 / 厂商视角 / 来源口径
- 存档 `archive/YYYY-MM-DD.html`：每天一份，可回看任意历史日期
- 存档索引 `archive/index.html`

单页自包含（CSS/JS 内联），可以直接双击打开，也可以丢到任意静态托管。两个平台的视图都渲染在同一份 HTML 里，切换是纯前端行为，不额外请求资源。

## 快速开始

需要 Python 3.10+，无第三方依赖。

```bash
# 1. 抓取当天快照 -> data/YYYY-MM-DD.json（iOS + Google Play）
python scripts/fetch_charts.py

# 2. 渲染日报 -> index.html + archive/
python scripts/build_report.py

# 3. 本地预览
python scripts/serve.py          # http://127.0.0.1:8765
```

常用参数：

```bash
python scripts/fetch_charts.py --country jp          # 换区（us/jp/kr/gb/hk/tw/sg…）
python scripts/fetch_charts.py --no-google-play      # 只抓 iOS
python scripts/build_report.py --date 2026-12-08     # 指定某天
python scripts/build_report.py --all                 # 全量重建存档
python scripts/selfcheck.py                          # 端到端自检（变化计算 + 双平台渲染）
```

## 目录结构

```
game-intel-report/
├── index.html                 # 最新日报（生成物，双平台）
├── archive/                   # 每日存档 + 存档索引（生成物）
├── data/YYYY-MM-DD.json       # 每日原始快照（抓取物，含 charts=iOS / play=Google Play）
├── scripts/
│   ├── fetch_charts.py        # 抓取两平台榜单 -> data/
│   ├── play_api.py            # Google Play 榜单接口客户端
│   ├── analysis.py            # 排名对比、玩法归类、厂商聚合（按平台建模）
│   ├── build_report.py        # 渲染 HTML（单页内联，双平台视图 + 切换器）
│   ├── theme.py               # 样式与前端交互
│   ├── serve.py               # 本地预览服务器
│   └── selfcheck.py           # 端到端自检
└── .github/workflows/daily.yml  # 每天自动抓取 + 渲染 + 提交
```

## 数据源与口径

| 项目 | 说明 |
| --- | --- |
| iOS 数据源 | Apple App Store 官方 RSS（`itunes.apple.com/.../rss/topfreeapplications\|topgrossingapplications`），公开、免密钥 |
| Google Play 数据源 | Play 商店自身的榜单接口（`play.google.com/_/PlayStoreUi/data/batchexecute`，rpcid `vyAe2`），免密钥；Play 网页榜单是客户端渲染的，这个接口就是页面自己用的那一个，排序与 Play Store 的 Top Charts 一致 |
| 覆盖榜单 | iOS 14 张：游戏免费/收入总榜（各 100 名，页面展示前 50）+ 益智、策略、RPG、休闲、模拟、棋牌、卡牌各 50；Google Play 15 张：同上 14 张 + 官方**新上线榜** 50 |
| 排名变化 | 与 `data/` 中最近一个历史快照**同平台同榜**对比；首日无对照时标注「基线」 |
| 新游 | iOS：商店发行日期距快照 ≤30 天且已上榜。Google Play：榜单接口不返回发行日期，改用 Play 官方**新上线榜**（New releases，最近上架），语义相关但不完全等价 |
| 玩法族群 | 按产品名关键词 + 已知产品映射归类，仅用于快速扫描，不等同官方分类 |
| 降级策略 | 任一平台抓取失败都不会中断构建：iOS 失败则整份跳过，Play 失败则列出提示并在页面顶部标注，iOS 视图不受影响 |

首次运行只有一份快照，页面上变化列显示「基线」，属于正常现象——第二天再抓一次，新进 Top30、上升 ≥6 位、排名涨跌都会自动出现。想立刻验证这条链路，跑 `python scripts/selfcheck.py`。

## 线上地址（已部署）

| 用途 | 地址 |
| --- | --- |
| 日报首页 | https://arthur19850131.github.io/game-intel-report/ |
| 存档索引 | https://arthur19850131.github.io/game-intel-report/archive/ |
| 某天存档 | https://arthur19850131.github.io/game-intel-report/archive/2026-12-08.html |
| 源码仓库 | https://github.com/Arthur19850131/game-intel-report |

当前托管方式：**GitHub Pages（分支发布）**，源为 `main` 分支根目录，已开启 HTTPS 强制跳转。根目录的 `.nojekyll` 让 Pages 跳过 Jekyll 处理，原样发布静态文件。

每天 UTC 23:30（北京时间 07:30）由 `daily-report` 工作流自动执行：抓快照 → 重建页面 → 提交 → Pages 自动重新部署。无需人工干预。

### 首次上线记录（2026-12-08）

- 仓库由 API 创建（公开），`main` 分支推送完成
- Pages 通过 API 开启，Actions 默认工作流权限设为 Read and write
- 手动触发 `daily-report` 端到端验证：抓取 → 渲染 → 提交全部成功，机器人提交 `chore(report): 2026-12-08 snapshot`
- 线上校验：首页 / 存档索引 / 当天存档均返回 200，标题与榜单表格正常

### 换机器或重新部署

```powershell
# 已有仓库时，只需改 remote 后推
git remote set-url origin https://github.com/Arthur19850131/game-intel-report.git
git push origin main

# 全新仓库
.\push.ps1 -RepoUrl https://github.com/<你的用户名>/<仓库名>.git
```

推完之后还要确认两件事，否则自动更新会失效：

1. Settings → Pages → Source = `Deploy from a branch`，Branch = `main`，目录 `/ (root)`
2. Settings → Actions → General → Workflow permissions = **Read and write permissions**

第 2 步最容易漏：不设的话定时任务能抓取、能渲染，但**推不回去**，第二天算不了排名变化。

### 已知限制

- **仓库会慢慢变大**：每天新增约 0.8 MB 的 `data/*.json` 快照（双平台后约为原来的两倍），页面 HTML 约 0.45 MB（两个平台视图同一份文件）。一年约 300 MB。介意的话，定期删掉几年前的 `data/` 和 `archive/` 旧文件即可（删掉后那些日期的「排名变化」会变成基线）。
- **时区**：报告日期按北京时间（Asia/Shanghai）取，cron 按 UTC 写，改时间请同时换算。
- **免费额度**：公开仓库的 Actions 不计费；每天一次跑约 1–2 分钟（Play 14 张榜单串行抓取）。
- **仓库公开**：免费版 Pages 需要公开仓库，因此 `data/` 历史快照与页面源码均可被公开访问。只放榜单数据，不含隐私内容。
- **Play 无发行日期**：Play 榜单接口不返回 release date（应用详情页也改成二次加载），所以 Play 视图的「新游」用官方**新上线榜**替代「发行 30 天内」；其余指标（新进、上升、双榜、玩法、厂商）与 iOS 一致。
- **加/减 Play 榜单**：`PLAY_CHARTS` 里多一行即多一张榜；新上线榜的 collection 是 `topselling_new_free`。
- **接口非公开文档**：Play 用的是商店前端自己调用的接口，Google 若改协议，`play_api.py` 需要跟着更新；届时页面会自动降级为「Play 数据缺失 + 提示」，不会把整站搞挂。

## 定制

- **换地区/平台**：`fetch_charts.py` 的 `--country`；韩国、日本、台湾等区差异明显，适合做区域对比。
- **加/减榜单**：`CHARTS`（iOS，feed 类型 + genre id + 条数）与 `PLAY_CHARTS`（Play，collection + category + 条数）两张表，键名一致即会在同一板块并列展示。
- **genre id（iOS）**：已核对 Apple 真实返回值，见 `GENRES`（Puzzle=7012、Strategy=7017、RPG=7014…）。
- **Play 分类**：见 `play_api.py` 的 `CATEGORIES`（`GAME_PUZZLE`、`GAME_STRATEGY`…），与 Play 商店分类 id 一致。
- **玩法关键词**：`analysis.py` 的 `PLAYSTYLES`（顺序即优先级）与 `TITLE_STYLES`（按产品名精确映射）。
- **视觉**：`theme.py` 的 CSS 变量（`--brand` / `--accent` / 字体栈）；平台切换器样式见 `.seg--plat`。

## 许可

自用工具，代码可自由修改。抓取内容版权归 Apple 及各游戏厂商，报告仅用于内部研究。
