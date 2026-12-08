"""Visual theme and client behaviour for the generated report.

Everything is inlined into the final HTML so a single file can be opened
from disk, emailed, or dropped on any static host.
"""

CSS = r"""
:root{
  --bg:#f5f6f8; --surface:#ffffff; --surface-2:#fafbfc;
  --line:#e6e9ef; --line-strong:#d3d8e2;
  --ink:#0e1726; --ink-2:#2b3648; --muted:#5f6b80; --faint:#8a94a8;
  --brand:#16233c; --accent:#d9480f; --accent-soft:#fff1e8;
  --up:#c92a2a; --up-soft:#fdecec;
  --down:#0b7285; --down-soft:#e7f5f8;
  --new:#5f3dc4; --new-soft:#f0ecfd;
  --flat:#8a94a8; --flat-soft:#f1f3f7;
  --radius:14px; --radius-sm:9px;
  --shadow:0 1px 2px rgba(16,24,40,.05),0 8px 24px -12px rgba(16,24,40,.14);
  --font:"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC","Source Han Sans SC",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;
  --mono:"SF Mono","Cascadia Mono",Consolas,"Liberation Mono",monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--font);
  font-size:15px;line-height:1.62;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
h1,h2,h3,h4{margin:0;line-height:1.28;letter-spacing:-.01em;font-weight:700}
p{margin:0}
.wrap{max-width:1180px;margin:0 auto;padding:0 24px}

/* ---------- top bar ---------- */
.topbar{position:sticky;top:0;z-index:60;background:rgba(255,255,255,.86);
  backdrop-filter:saturate(180%) blur(14px);border-bottom:1px solid var(--line)}
.topbar__main{display:flex;align-items:center;gap:16px;height:62px}
.brand{display:flex;align-items:center;gap:11px;min-width:0}
.brand__mark{width:34px;height:34px;border-radius:10px;background:var(--brand);color:#fff;
  display:grid;place-items:center;font:700 13px/1 var(--mono);letter-spacing:.04em;flex:none}
.brand__text{min-width:0}
.brand__title{font-size:14.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.brand__sub{font-size:11.5px;color:var(--faint);letter-spacing:.02em}
.topbar__meta{margin-left:auto;display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end}
.pill{display:inline-flex;align-items:center;gap:5px;height:25px;padding:0 9px;border-radius:99px;
  background:var(--surface);border:1px solid var(--line);font-size:11.5px;color:var(--muted);white-space:nowrap}
.pill--ink{background:var(--brand);border-color:var(--brand);color:#fff}
.pill--accent{background:var(--accent-soft);border-color:#ffd9c4;color:#a8380a}
.nav{display:flex;gap:4px;overflow-x:auto;padding:0 0 9px;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav a{padding:5px 10px;border-radius:8px;font-size:12.5px;color:var(--muted);white-space:nowrap;
  border:1px solid transparent;transition:.15s}
.nav a:hover{background:var(--surface-2);color:var(--ink);border-color:var(--line)}
.nav[hidden]{display:none}

/* ---------- platform switch ---------- */
.platbar{display:flex;align-items:center;gap:14px;flex-wrap:wrap;padding:0 0 8px}
.seg--plat{padding:3px;border-radius:11px;gap:3px}
.seg--plat button{padding:6px 15px;font-size:13px;font-weight:650;border-radius:8px;
  display:inline-flex;align-items:center;gap:6px}
.seg--plat button[aria-selected="true"]{background:var(--brand);color:#fff}
.seg--plat button[aria-selected="true"]::before{content:"";width:6px;height:6px;border-radius:50%;
  background:#8fd6a8;box-shadow:0 0 0 2px rgba(143,214,168,.28)}
.seg--plat button[aria-selected="false"]{color:var(--muted)}
.platbar__hint{font-size:11.5px;color:var(--faint)}
.plate[hidden]{display:none}

/* ---------- notices ---------- */
.notice{border:1px solid;border-radius:10px;padding:10px 14px;font-size:12.5px;margin:18px 0 0}
.notice--warn{background:#fffaeb;border-color:#f0dfa8;color:#7a5b00}
.notice--bad{background:var(--up-soft);border-color:#f2c4c4;color:#8a1f1f}

/* ---------- hero ---------- */
.hero{padding:34px 0 8px}
.hero__grid{display:grid;grid-template-columns:1.35fr .95fr;gap:34px;align-items:start}
.kicker{display:flex;align-items:center;gap:9px;font-size:12px;color:var(--accent);
  font-weight:700;letter-spacing:.14em;text-transform:uppercase;margin-bottom:12px}
.kicker::before{content:"";width:22px;height:2px;background:var(--accent);border-radius:2px}
h1.hero__title{font-size:clamp(26px,3.1vw,38px);letter-spacing:-.022em;margin-bottom:14px}
.hero__lede{color:var(--muted);font-size:15px;max-width:56ch}
.hero__lede b{color:var(--ink-2);font-weight:600}
.hero__side{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);padding:16px 18px}
.hero__side dl{display:grid;grid-template-columns:auto 1fr;gap:7px 14px;margin:0;font-size:12.5px}
.hero__side dt{color:var(--faint)}
.hero__side dd{margin:0;color:var(--ink-2);text-align:right;font-family:var(--mono);font-size:12px}

/* ---------- KPI ---------- */
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:26px 0 6px}
.kpi{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:15px 16px;box-shadow:var(--shadow);position:relative;overflow:hidden}
.kpi::after{content:"";position:absolute;inset:0 0 auto 0;height:3px;background:var(--line)}
.kpi--up::after{background:var(--up)} .kpi--new::after{background:var(--new)}
.kpi--accent::after{background:var(--accent)} .kpi--down::after{background:var(--down)}
.kpi__label{font-size:11.5px;color:var(--faint);letter-spacing:.04em}
.kpi__value{font-size:27px;font-weight:750;letter-spacing:-.02em;margin:3px 0 1px}
.kpi__hint{font-size:11.5px;color:var(--muted)}

/* ---------- sections ---------- */
section{padding:34px 0 6px;scroll-margin-top:132px}
.sec-head{display:flex;align-items:baseline;gap:12px;margin-bottom:6px}
.sec-num{font:700 11px/1 var(--mono);color:var(--accent);letter-spacing:.1em;padding-top:5px}
.sec-title{font-size:20px;letter-spacing:-.015em}
.sec-note{color:var(--muted);font-size:13px;margin:2px 0 18px;padding-left:34px}
.sec-tools{margin-left:auto;display:flex;gap:8px;align-items:center}

/* ---------- toolstrip ---------- */
.tools{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.search{position:relative;flex:1;min-width:200px;max-width:320px}
.search input{width:100%;height:34px;padding:0 12px 0 32px;border-radius:9px;border:1px solid var(--line);
  background:var(--surface);font:inherit;font-size:13px;color:var(--ink);outline:none;transition:.15s}
.search input:focus{border-color:var(--line-strong);box-shadow:0 0 0 3px rgba(22,35,60,.06)}
.search svg{position:absolute;left:10px;top:9px;width:15px;height:15px;stroke:var(--faint);fill:none;stroke-width:2}
.seg{display:inline-flex;background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:2px;gap:2px}
.seg button{border:0;background:transparent;font:inherit;font-size:12.5px;color:var(--muted);
  padding:5px 11px;border-radius:7px;cursor:pointer;transition:.15s}
.seg button[aria-pressed="true"]{background:var(--brand);color:#fff}
.count{font-size:12px;color:var(--faint);margin-left:auto;font-family:var(--mono)}

/* ---------- product list ---------- */
.plist{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);overflow:hidden}
.prow{display:grid;grid-template-columns:44px 42px minmax(0,1fr) auto;gap:13px;align-items:center;
  padding:13px 16px;border-top:1px solid var(--line);transition:background .12s}
.prow:first-child{border-top:0}
.prow:hover{background:var(--surface-2)}
.prow__rank{font:700 15px/1 var(--mono);color:var(--ink);text-align:center}
.prow__rank small{display:block;font-size:9.5px;color:var(--faint);font-weight:500;margin-top:3px;letter-spacing:.06em}
.prow__rank.is-top{color:var(--accent)}
.prow__icon{width:42px;height:42px;border-radius:11px;object-fit:cover;background:var(--flat-soft);
  border:1px solid var(--line);display:block}
.prow__body{min-width:0}
.prow__name{font-weight:600;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.prow__name a:hover{color:var(--accent);text-decoration:underline;text-underline-offset:2px}
.prow__meta{font-size:12px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}
.prow__tags{display:flex;gap:6px;flex-wrap:wrap;margin-top:5px}
.tag{font-size:11px;padding:1px 7px;border-radius:6px;background:var(--flat-soft);color:var(--muted);white-space:nowrap}
.tag--play{background:#eef4ff;color:#2f4b7c}
.prow__side{display:flex;flex-direction:column;align-items:flex-end;gap:5px}
.note{grid-column:2/-1;font-size:12px;color:var(--muted);margin-top:-7px;padding:2px 0 0 0}

/* delta chips */
.d{display:inline-flex;align-items:center;gap:3px;height:21px;padding:0 7px;border-radius:6px;
  font:600 11.5px/1 var(--mono);white-space:nowrap}
.d--up{background:var(--up-soft);color:var(--up)}
.d--down{background:var(--down-soft);color:var(--down)}
.d--new{background:var(--new-soft);color:var(--new)}
.d--flat{background:var(--flat-soft);color:var(--flat)}
.d--none{background:transparent;color:var(--faint);border:1px dashed var(--line-strong)}

/* ---------- gallery ---------- */
.gallery{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.gcard{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:13px;
  display:flex;gap:11px;align-items:center;box-shadow:var(--shadow);transition:.16s;min-width:0}
.gcard:hover{transform:translateY(-2px);border-color:var(--line-strong)}
.gcard img{width:46px;height:46px;border-radius:12px;object-fit:cover;border:1px solid var(--line);flex:none}
.gcard__b{min-width:0}
.gcard__n{font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gcard__m{font-size:11px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.gcard__r{font:700 12px/1 var(--mono);color:var(--accent);margin-top:3px}

/* ---------- signal cards ---------- */
.signals{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.sig{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);overflow:hidden}
.sig__head{display:flex;align-items:center;gap:10px;padding:13px 16px;border-bottom:1px solid var(--line);
  background:linear-gradient(180deg,#fff,var(--surface-2))}
.sig__n{font:750 22px/1 var(--mono);letter-spacing:-.03em}
.sig__t{font-size:13.5px;font-weight:700}
.sig__d{font-size:11.5px;color:var(--faint)}
.sig__head .d{margin-left:auto}
.sig ul{list-style:none;margin:0;padding:4px 0}
.sig li{display:grid;grid-template-columns:26px 34px minmax(0,1fr) auto;gap:10px;align-items:center;
  padding:9px 16px}
.sig li+li{border-top:1px solid var(--line)}
.sig__idx{font:600 11px/1 var(--mono);color:var(--faint)}
.sig img{width:34px;height:34px;border-radius:9px;object-fit:cover;border:1px solid var(--line)}
.sig__name{font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sig__pub{font-size:11px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sig__empty{padding:22px 16px;color:var(--muted);font-size:13px;text-align:center}

/* ---------- table ---------- */
.tblwrap{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);overflow:hidden}
.tbl{width:100%;border-collapse:collapse;font-size:13px}
.tbl thead th{position:sticky;top:0;background:var(--surface-2);text-align:left;font-size:11px;
  letter-spacing:.07em;color:var(--faint);font-weight:600;padding:9px 12px;border-bottom:1px solid var(--line);
  white-space:nowrap;z-index:2}
.tbl td{padding:8px 12px;border-bottom:1px solid var(--line);vertical-align:middle}
.tbl tbody tr:hover{background:var(--surface-2)}
.tbl tbody tr:last-child td{border-bottom:0}
.tbl .c-rank{font:700 13px/1 var(--mono);width:52px}
.tbl .c-game{min-width:230px}
.tbl .c-genre{color:var(--muted);font-size:12px;white-space:nowrap}
.tbl .c-chg{width:86px}
.game-cell{display:flex;align-items:center;gap:10px;min-width:0}
.game-cell img{width:34px;height:34px;border-radius:9px;object-fit:cover;border:1px solid var(--line);flex:none}
.game-cell__n{font-weight:600;font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.game-cell__p{font-size:11.5px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tbl tbody tr.hide{display:none}

/* ---------- boards / tabs ---------- */
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}
.tab{border:1px solid var(--line);background:var(--surface);color:var(--muted);font:inherit;font-size:12.5px;
  padding:6px 13px;border-radius:99px;cursor:pointer;transition:.15s;display:inline-flex;gap:7px;align-items:center}
.tab:hover{border-color:var(--line-strong);color:var(--ink)}
.tab[aria-selected="true"]{background:var(--brand);border-color:var(--brand);color:#fff}
.tab span{font:600 10.5px/1 var(--mono);opacity:.75}
.panel[hidden]{display:none}
.boardgrid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.board{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);overflow:hidden}
.board__head{padding:11px 15px;border-bottom:1px solid var(--line);background:var(--surface-2);
  display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700}
.board__head em{font-style:normal;font-size:11px;color:var(--faint);font-weight:500;margin-left:auto;font-family:var(--mono)}
.board ol{list-style:none;margin:0;padding:2px 0;counter-reset:r}
.board li{display:grid;grid-template-columns:22px 30px minmax(0,1fr) auto;gap:9px;align-items:center;padding:7px 14px}
.board li+li{border-top:1px solid var(--line)}
.board li::before{counter-increment:r;content:counter(r);font:600 11px/1 var(--mono);color:var(--faint)}
.board li img{width:30px;height:30px;border-radius:8px;object-fit:cover;border:1px solid var(--line)}
.board__n{font-size:12.5px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.board__p{font-size:10.5px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* ---------- two-column split (玩法分布 + 说明) ---------- */
.split2{display:grid;grid-template-columns:1.15fr .85fr;gap:18px;align-items:start;margin-bottom:18px}
.psbar{display:flex;align-items:center;gap:10px;margin:6px 0}
.psbar__label{width:150px;flex:none;font-size:12.5px;color:var(--ink-2)}
.psbar__track{flex:1;min-width:0;height:6px;background:var(--flat-soft);border-radius:4px;overflow:hidden}
.psbar__fill{display:block;height:100%;background:var(--accent)}
.psbar__val{flex:none;width:22px;text-align:right;font:600 11px/1 var(--mono);color:var(--muted)}

/* ---------- publisher table ---------- */
.pub{width:100%;border-collapse:collapse;font-size:13px;background:var(--surface);
  border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);overflow:hidden}
.pub th{text-align:left;font-size:11px;letter-spacing:.07em;color:var(--faint);font-weight:600;
  padding:10px 14px;background:var(--surface-2);border-bottom:1px solid var(--line)}
.pub td{padding:9px 14px;border-bottom:1px solid var(--line)}
.pub tr:last-child td{border-bottom:0}
.pub .num{font-family:var(--mono);text-align:right;width:90px}
.bar{height:5px;border-radius:3px;background:var(--accent);opacity:.85;min-width:2px}

/* ---------- method / footer ---------- */
.method{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);padding:20px 22px;color:var(--muted);font-size:13px}
.method h3{color:var(--ink);font-size:14px;margin-bottom:8px}
.method ul{margin:8px 0 0;padding-left:18px}
.method li{margin:4px 0}
.method code{font-family:var(--mono);font-size:11.5px;background:var(--flat-soft);padding:1px 5px;border-radius:5px;color:var(--ink-2)}
.footer{padding:34px 0 46px;color:var(--faint);font-size:12px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.footer a{border-bottom:1px solid var(--line-strong);padding-bottom:1px}
.footer a:hover{color:var(--ink)}
.toTop{margin-left:auto}

/* ---------- responsive ---------- */
@media (max-width:960px){
  .hero__grid{grid-template-columns:1fr;gap:20px}
  .kpis{grid-template-columns:repeat(2,1fr)}
  .gallery{grid-template-columns:repeat(2,1fr)}
  .signals{grid-template-columns:1fr}
  .boardgrid{grid-template-columns:1fr}
  .split2{grid-template-columns:1fr}
  .topbar__meta{display:none}
}
@media (max-width:640px){
  .wrap{padding:0 16px}
  .prow{grid-template-columns:34px 38px minmax(0,1fr);gap:10px}
  .prow__side{grid-column:2/-1;flex-direction:row;align-items:center;margin-top:2px}
  .tbl .c-genre,.tbl .c-note{display:none}
  .gallery{grid-template-columns:1fr}
  .psbar{gap:8px}
  .psbar__label{width:104px;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
}
@media print{
  .topbar,.nav,.tools,.toTop{display:none}
  body{background:#fff}
  .prow,.tblwrap,.sig,.board,.gcard{box-shadow:none}
}
"""

JS = r"""
(function () {
  "use strict";

  // ---- platform switch --------------------------------------------------
  var platButtons = Array.prototype.slice.call(
    document.querySelectorAll("[data-plat-switch] button"));
  var plates = Array.prototype.slice.call(document.querySelectorAll("[data-plate]"));
  var navs = Array.prototype.slice.call(document.querySelectorAll("[data-nav]"));
  var STORE_KEY = "gi-platform";

  function activatePlatform(name, scroll) {
    if (!name) return;
    var known = plates.some(function (p) { return p.getAttribute("data-plate") === name; });
    if (!known) return;
    plates.forEach(function (p) {
      p.hidden = p.getAttribute("data-plate") !== name;
    });
    navs.forEach(function (n) {
      n.hidden = n.getAttribute("data-nav") !== name;
    });
    platButtons.forEach(function (b) {
      b.setAttribute("aria-selected",
        b.getAttribute("data-plat") === name ? "true" : "false");
    });
    try { localStorage.setItem(STORE_KEY, name); } catch (err) {}
    if (scroll) window.scrollTo({ top: 0, behavior: "auto" });
  }

  platButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      activatePlatform(btn.getAttribute("data-plat"), true);
    });
  });

  (function initialPlatform() {
    var hash = location.hash.replace(/^#/, "");
    var fromHash = /^(android|ios)-/.test(hash) ? hash.split("-")[0] : "";
    var stored = "";
    try { stored = localStorage.getItem(STORE_KEY) || ""; } catch (err) {}
    // Precedence: deep link > last choice > server default (Google Play).
    var wanted = fromHash || stored;
    if (wanted) activatePlatform(wanted, false);
  })();

  // ---- board tabs -------------------------------------------------------
  document.querySelectorAll("[data-tabs]").forEach(function (group) {
    var tabs = group.querySelectorAll(".tab[role=tab]");
    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        tabs.forEach(function (t) { t.setAttribute("aria-selected", "false"); });
        tab.setAttribute("aria-selected", "true");
        group.querySelectorAll(".panel").forEach(function (p) {
          p.hidden = p.getAttribute("data-panel") !== tab.getAttribute("data-tab");
        });
      });
    });
  });

  // ---- table filter -----------------------------------------------------
  document.querySelectorAll("[data-filter-scope]").forEach(function (scope) {
    var input = scope.querySelector("input[data-filter]");
    var table = scope.querySelector("table");
    if (!input || !table) return;
    var rows = Array.prototype.slice.call(table.querySelectorAll("tbody tr"));
    var counter = scope.querySelector("[data-count]");
    var onlyMoves = false;
    var seg = scope.querySelector("[data-only-moves]");

    function apply() {
      var q = input.value.trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (row) {
        var text = row.getAttribute("data-search") || row.innerText.toLowerCase();
        var okText = !q || text.indexOf(q) !== -1;
        var okMove = !onlyMoves || row.getAttribute("data-moved") === "1";
        var ok = okText && okMove;
        row.classList.toggle("hide", !ok);
        if (ok) shown++;
      });
      if (counter) counter.textContent = shown + " / " + rows.length;
    }

    input.addEventListener("input", apply);
    if (seg) {
      seg.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        onlyMoves = b.getAttribute("data-moved") === "1";
        seg.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
        b.setAttribute("aria-pressed", "true");
        apply();
      });
    }
    apply();
  });

  // ---- expand / collapse lists -----------------------------------------
  document.querySelectorAll("[data-expand]").forEach(function (btn) {
    var target = document.querySelector(btn.getAttribute("data-expand"));
    if (!target) return;
    btn.addEventListener("click", function () {
      var open = target.hasAttribute("hidden") === false;
      if (open) { target.setAttribute("hidden", ""); btn.textContent = btn.getAttribute("data-more"); }
      else { target.removeAttribute("hidden"); btn.textContent = btn.getAttribute("data-less"); }
    });
  });

  // ---- keyboard: "/" focuses the visible search ------------------------
  document.addEventListener("keydown", function (e) {
    if (e.key === "/" && document.activeElement.tagName !== "INPUT") {
      var i = document.querySelector(".plate:not([hidden]) input[data-filter]")
        || document.querySelector("input[data-filter]");
      if (i) { e.preventDefault(); i.focus(); }
    }
  });
})();
"""
