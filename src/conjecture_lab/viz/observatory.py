"""Zero-dependency single-file HTML5 Observatory for Conjecture Lab.

Renders:
1. 270-node Cross-Conjecture Resonance Star Map (interactive Canvas + Inspector)
2. Hidden-Puzzle Meta-Conjectures board
3. Bayesian Evidence Waterfall + Interactive What-If Falsification Simulator (bits/$)
4. Alien Syntax Signal Oscilloscope (Voss FFT periodicity + compression novelty + red-team decoys)
5. Discovery Funnel & 5-Seat Scientific Tribunal (including engineering spin-offs)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..config import AppConfig
from ..db import LabDB
from ..discovery.resonance import build_resonance_graph
from ..network.registry import load_registry, pick_next_tasks
from ..opportunity import build_opportunity_map


def collect_observatory_payload(
    cfg: AppConfig,
    db: LabDB,
    resonance_graph: dict[str, Any] | None = None,
    extra_signals: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    graph = resonance_graph or build_resonance_graph(cfg, db, top_edges=180, min_score=0.20)
    meta_ids = {
        mid for mc in (graph.get("meta_conjectures") or []) for mid in (mc.get("member_ids") or [])
    }
    opportunity = build_opportunity_map(cfg, db, meta_member_ids=meta_ids)
    opp_by_id = {e["id"]: e for e in opportunity["entries"]}
    for node in graph.get("nodes") or []:
        oe = opp_by_id.get(node["id"])
        if oe:
            node["outcome_status"] = oe["outcome_status"]
            node["outcome_org"] = oe["outcome_org"]
            node["opportunity_score"] = oe["opportunity_score"]
    audits = [a.model_dump() for a in db.load_recent_audit_reports(limit=25)]
    leads = [l.model_dump() for l in db.get_leads(limit=80)]
    runs = db.lead_summary_by_run()

    # Load any saved standalone signal scans under data/runs/signals/*.json
    signals: list[dict[str, Any]] = list(extra_signals or [])
    sig_dir = cfg.paths.runs_dir / "signals"
    if sig_dir.exists():
        for p in sorted(sig_dir.glob("*.json"), reverse=True)[:10]:
            try:
                signals.append(json.loads(p.read_text(encoding="utf-8")))
            except Exception:
                pass
    for a in audits:
        if a.get("signal_profile") and not (a["signal_profile"].get("fft") or {}).get("error"):
            signals.append(
                {
                    "name": f"Audit: {a['target_id']} — {a['title'][:48]}",
                    "signal": a["signal_profile"],
                    "redteam": a.get("redteam") or {},
                }
            )
    # Load GitHub-native network ledger & top open micro-tasks if initialized
    net_dir = cfg.root / "network"
    ledger_path = net_dir / "ledger.json"
    net_ledger: dict[str, Any] = {}
    if ledger_path.exists():
        try:
            net_ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        except Exception:
            net_ledger = {}
    reg_tasks = load_registry(net_dir / "registry.jsonl")
    top_tasks = [
        t.model_dump()
        for t in pick_next_tasks(reg_tasks, hardware="gpu_24gb", limit=60)
    ]

    return {
        "org": cfg.org.model_dump(),
        "graph": graph,
        "opportunity": opportunity,
        "network": {"ledger": net_ledger, "top_tasks": top_tasks},
        "audits": audits,
        "leads": leads,
        "runs": runs,
        "signals": signals,
    }


def _safe_json_for_script(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build_observatory_html(payload: dict[str, Any], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data_js = _safe_json_for_script(payload)
    html = _TEMPLATE.replace("__OBSERVATORY_DATA__", data_js)
    out_path.write_text(html, encoding="utf-8")
    return out_path


def generate_observatory(
    cfg: AppConfig,
    db: LabDB,
    out_dir: Path | None = None,
    resonance_graph: dict[str, Any] | None = None,
) -> Path:
    target_dir = out_dir or (cfg.paths.runs_dir / "observatory")
    payload = collect_observatory_payload(cfg, db, resonance_graph=resonance_graph)
    return build_observatory_html(payload, target_dir / "index.html")


_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Conjecture Lab — Interactive Science Observatory</title>
<style>
  :root {
    --bg: #070b14;
    --panel: #0d1424;
    --panel-2: #111b30;
    --line: rgba(148,163,184,.16);
    --line-strong: rgba(148,163,184,.32);
    --text: #e6edf7;
    --muted: #8fa3bf;
    --accent: #38bdf8;
    --accent-2: #a78bfa;
    --ok: #34d399;
    --warn: #fbbf24;
    --bad: #fb7185;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }
  * { box-sizing: border-box; }
  html, body { margin:0; padding:0; background: radial-gradient(1200px 700px at 15% -10%, #112040 0%, var(--bg) 55%); color: var(--text); font-family: var(--sans); min-height: 100vh; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  header {
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    padding: 14px 22px; border-bottom: 1px solid var(--line);
    background: rgba(7,11,20,.82); backdrop-filter: blur(10px); position: sticky; top: 0; z-index: 20;
    flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 10px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 14px var(--accent); }
  .brand h1 { font-size: 16px; margin: 0; letter-spacing: .4px; font-weight: 600; }
  .brand span { font-size: 12px; color: var(--muted); font-family: var(--mono); }
  nav { display: flex; gap: 6px; flex-wrap: wrap; }
  nav button {
    background: transparent; border: 1px solid var(--line); color: var(--muted);
    padding: 7px 12px; border-radius: 8px; cursor: pointer; font-size: 13px; transition: .15s;
  }
  nav button:hover { color: var(--text); border-color: var(--line-strong); }
  nav button.active { background: rgba(56,189,248,.14); color: var(--accent); border-color: rgba(56,189,248,.5); }
  main { padding: 18px 22px 40px; max-width: 1540px; margin: 0 auto; }
  .tab { display: none; }
  .tab.active { display: block; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px,1fr)); gap: 10px; margin-bottom: 14px; }
  .kpi { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; }
  .kpi .k { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .6px; }
  .kpi .v { font-size: 22px; font-family: var(--mono); margin-top: 4px; font-weight: 600; }
  .grid-map { display: grid; grid-template-columns: minmax(0, 1fr) 390px; gap: 14px; }
  @media (max-width: 1050px) { .grid-map { grid-template-columns: 1fr; } }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px; }
  .controls { display: flex; gap: 12px; align-items: center; flex-wrap: wrap; margin-bottom: 10px; font-size: 12px; color: var(--muted); }
  .controls input[type="text"], .controls select {
    background: var(--panel-2); border: 1px solid var(--line); color: var(--text);
    padding: 6px 10px; border-radius: 7px; font-size: 12px; outline: none;
  }
  .controls label { display: inline-flex; align-items: center; gap: 5px; cursor: pointer; }
  #mapWrap { position: relative; height: 610px; background: radial-gradient(circle at 50% 50%, #0e1830 0%, #060a13 78%); border-radius: 10px; border: 1px solid var(--line); overflow: hidden; }
  canvas { display: block; width: 100%; height: 100%; }
  .legend { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 8px; font-size: 11px; color: var(--muted); }
  .legend span { display: inline-flex; align-items: center; gap: 5px; }
  .legend i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  .inspector { max-height: 675px; overflow: auto; }
  .pill { display: inline-block; font-family: var(--mono); font-size: 11px; padding: 2px 7px; border-radius: 999px; border: 1px solid var(--line); margin: 2px 4px 2px 0; color: var(--muted); }
  .pill.ok { color: var(--ok); border-color: rgba(52,211,153,.4); background: rgba(52,211,153,.08); }
  .pill.warn { color: var(--warn); border-color: rgba(251,191,36,.4); background: rgba(251,191,36,.08); }
  .pill.bad { color: var(--bad); border-color: rgba(251,113,133,.4); background: rgba(251,113,133,.08); }
  .pill.acc { color: var(--accent); border-color: rgba(56,189,248,.4); background: rgba(56,189,248,.08); }
  .edge-item { border-top: 1px solid var(--line); padding: 8px 0; cursor: pointer; }
  .edge-item:hover { background: rgba(255,255,255,.02); }
  .cmd { background: #050811; border: 1px solid var(--line); padding: 8px 10px; border-radius: 8px; font-family: var(--mono); font-size: 11px; color: #bae6fd; display: flex; justify-content: space-between; align-items: center; gap: 8px; margin: 10px 0; }
  .cmd button { background: var(--panel-2); color: var(--text); border: 1px solid var(--line); border-radius: 6px; padding: 3px 8px; cursor: pointer; font-size: 11px; }
  .meta-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(420px,1fr)); gap: 14px; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { text-align: left; padding: 8px 9px; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { color: var(--muted); font-weight: 500; font-size: 11px; text-transform: uppercase; letter-spacing: .4px; }
  .mono { font-family: var(--mono); }
  .sim-btn { background: var(--panel-2); border: 1px solid var(--line); color: var(--muted); padding: 3px 7px; border-radius: 6px; cursor: pointer; font-size: 11px; margin-right: 3px; }
  .sim-btn.on-pos { background: rgba(52,211,153,.18); color: var(--ok); border-color: var(--ok); }
  .sim-btn.on-neg { background: rgba(251,113,133,.18); color: var(--bad); border-color: var(--bad); }
  .bar-track { height: 7px; background: rgba(148,163,184,.14); border-radius: 99px; overflow: hidden; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  @media (max-width: 980px) { .two-col { grid-template-columns: 1fr; } }
  .empty { padding: 36px; text-align: center; color: var(--muted); font-size: 13px; border: 1px dashed var(--line); border-radius: 10px; }
  h2 { font-size: 16px; margin: 0 0 10px; font-weight: 600; }
  h3 { font-size: 14px; margin: 10px 0 6px; font-weight: 600; }
  p.desc { font-size: 12.5px; color: var(--muted); line-height: 1.55; margin: 6px 0; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <svg width="34" height="34" viewBox="0 0 64 64" fill="none" aria-hidden="true">
      <rect width="64" height="64" rx="16" fill="#0B1220" stroke="rgba(56,189,248,.35)" stroke-width="2"/>
      <circle cx="32" cy="32" r="20" stroke="#38BDF8" stroke-width="2" stroke-dasharray="4 4"/>
      <circle cx="20" cy="24" r="4" fill="#34D399"/>
      <circle cx="44" cy="24" r="4" fill="#A78BFA"/>
      <circle cx="32" cy="44" r="4.5" fill="#38BDF8"/>
      <path d="M23 26L30 40M41 26L34 40M24 24H40" stroke="#E2E8F0" stroke-width="1.6" stroke-opacity="0.75"/>
    </svg>
    <div>
      <h1 id="brandTitle">LBD · CONJECTURE LAB OBSERVATORY</h1>
      <span id="subtitle">loading...</span>
    </div>
  </div>
  <nav id="tabs">
    <button class="active" data-tab="map">① 共振星图</button>
    <button data-tab="meta">② 隐藏拼图 (Meta)</button>
    <button data-tab="bayes">③ 贝叶斯证伪舱</button>
    <button data-tab="scope">④ 外星语法示波器</button>
    <button data-tab="tribunal">⑤ 发现漏斗与陪审团</button>
    <button data-tab="opp">⑥ 机会地图 (无人区)</button>
    <button data-tab="net">⑦ 协作网络 (排行榜)</button>
  </nav>
</header>

<main>
  <div class="kpis" id="kpis"></div>

  <!-- TAB 1: STAR MAP -->
  <section class="tab active" id="tab-map">
    <div class="grid-map">
      <div class="card">
        <div class="controls">
          <input id="qSearch" type="text" placeholder="搜索 ID / 标题 / 物种..." style="min-width:210px" />
          <label><input type="checkbox" id="fCross" checked /> 仅高亮跨分区</label>
          <label><input type="checkbox" id="fBlind" /> 仅看官方盲区</label>
          <label>最小惊喜分 <input type="range" id="fMin" min="0.20" max="0.90" step="0.02" value="0.28" /> <span id="fMinVal" class="mono">0.28</span></label>
          <label><input type="checkbox" id="fConnectedOnly" /> 隐藏孤立点</label>
        </div>
        <div id="mapWrap"><canvas id="starCanvas"></canvas></div>
        <div class="legend" id="legend"></div>
      </div>
      <div class="card inspector" id="inspector">
        <h2>星图检视器</h2>
        <p class="desc">点击左侧任意节点查看猜想摘要、官方认领状态、共享物种/机制的跨分区共振邻居，并可一键复制本地审计命令。</p>
      </div>
    </div>
  </section>

  <!-- TAB 2: META CONJECTURES -->
  <section class="tab" id="tab-meta">
    <h2>隐藏拼图：自动聚合的跨分区 Meta-Conjectures</h2>
    <p class="desc">将孤立卡片中跨不同分区、但共享稀有物种/测序项目或互补分子机制桥（如 tRNA ↔ 合成酶、重复阵列 ↔ 核酸酶）的高惊喜度盲区边自动拼装成候选“超级系统”。</p>
    <div class="meta-grid" id="metaGrid"></div>
  </section>

  <!-- TAB 3: BAYESIAN LAB -->
  <section class="tab" id="tab-bayes">
    <div class="controls">
      <label>选择审计记录：
        <select id="auditSelect"></select>
      </label>
      <span id="auditMeta" class="mono"></span>
    </div>
    <div id="bayesBody"></div>
  </section>

  <!-- TAB 4: ALIEN SYNTAX SCOPE -->
  <section class="tab" id="tab-scope">
    <div class="controls">
      <label>选择信号样本：
        <select id="sigSelect"></select>
      </label>
    </div>
    <div id="scopeBody"></div>
  </section>

  <!-- TAB 5: TRIBUNAL -->
  <section class="tab" id="tab-tribunal">
    <div class="card" style="margin-bottom:14px">
      <h2>方向 1 发现轮次漏斗</h2>
      <div id="runsTable"></div>
    </div>
    <div class="controls">
      <label>状态筛选：
        <select id="leadStatus">
          <option value="">全部</option>
          <option value="CRITIC_PASSED">CRITIC_PASSED</option>
          <option value="REJECTED">REJECTED</option>
          <option value="ENRICHED">ENRICHED</option>
          <option value="RAW">RAW</option>
        </select>
      </label>
    </div>
    <div class="meta-grid" id="leadsGrid"></div>
  </section>

  <!-- TAB 6: OPPORTUNITY MAP -->
  <section class="tab" id="tab-opp">
    <div class="two-col" style="margin-bottom:14px">
      <div class="card">
        <h2>认领状态分布</h2>
        <p class="desc">运行 <code>conjecture-lab catalog sync-details</code> 缓存全量 270 条详情后，此处将精确区分无人区与已被大学认领的猜想。</p>
        <div id="oppStats"></div>
      </div>
      <div class="card">
        <h2>已认领机构排行</h2>
        <div id="oppOrgs"></div>
      </div>
    </div>
    <div class="card">
      <div class="controls">
        <h2 style="margin:0;margin-right:auto">Grant 机会榜</h2>
        <label>状态：
          <select id="oppFilter">
            <option value="">全部</option>
            <option value="UNCLAIMED">UNCLAIMED（无人区）</option>
            <option value="CLAIMED">CLAIMED（已被认领）</option>
            <option value="UNCACHED">UNCACHED（待缓存详情）</option>
          </select>
        </label>
        <input id="oppSearch" type="text" placeholder="搜索标题 / 分区 / 机构..." />
      </div>
      <div id="oppTable"></div>
    </div>
  </section>

  <!-- TAB 7: NETWORK -->
  <section class="tab" id="tab-net">
    <div class="two-col" style="margin-bottom:14px">
      <div class="card">
        <h2>全网进度（GitHub-Native 微任务）</h2>
        <p class="desc">每合并 1 个带 SHA-256 的回执 PR，CI 自动验票、更新积分账本与 <code>CONTRIBUTORS.md</code> / <code>CITATION.cff</code>。首发 <b>1.0×</b> · 独立复现 <b>0.8×</b> · 有效打假 <b>2.0×</b>。</p>
        <div id="netStats"></div>
      </div>
      <div class="card">
        <h2>贡献者排行榜（4 级署名阶梯）</h2>
        <div id="netBoard"></div>
      </div>
    </div>
    <div class="card" style="margin-bottom:14px">
      <h2>按 META 拼图抱团进度（Track Leaderboard）</h2>
      <p class="desc">围绕同一篇专题论文抱团攻关：运行 <code>conjecture-lab net next --track META-02</code> 或点击按钮在 GitHub 申请成为 Track Lead。</p>
      <div id="netTracks"></div>
    </div>
    <div class="card">
      <div class="controls">
        <h2 style="margin:0;margin-right:auto">高优先级待认领微任务（按 bits/$ 排序）</h2>
        <label>硬件：
          <select id="netHw">
            <option value="">全部</option>
            <option value="cpu">cpu</option>
            <option value="gpu_8gb">gpu_8gb</option>
            <option value="gpu_24gb">gpu_24gb</option>
          </select>
        </label>
        <label>类型：
          <select id="netType">
            <option value="">全部</option>
            <option value="T1_lit_audit">T1_lit_audit</option>
            <option value="T2_sra_contam">T2_sra_contam</option>
            <option value="T3_dnds_phylo">T3_dnds_phylo</option>
            <option value="T4_boltz2_fold">T4_boltz2_fold</option>
            <option value="T5_via_decoy">T5_via_decoy</option>
            <option value="T6_ala_md">T6_ala_md</option>
          </select>
        </label>
      </div>
      <div id="netTasks"></div>
    </div>
  </section>
</main>

<script>
const DATA = __OBSERVATORY_DATA__;
const SEC_COLORS = {
  "genetic-codes": "#38bdf8",
  "gene-editors": "#34d399",
  "splicing": "#a78bfa",
  "central-dogma": "#f472b6",
  "genome-rearrangement": "#fbbf24",
  "mobile-dna": "#fb923c",
  "cellular-complexity": "#2dd4bf",
  "animals-and-humans": "#fb7185"
};
const secColor = s => SEC_COLORS[s] || "#94a3b8";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const pct = p => (p * 100).toFixed(1) + "%";

// Header & KPIs
const ORG = DATA.org || {display_name: "LBD Research", repo_slug: "LBD-Literature-Based-Discovery/conjecture-lab"};
const REPO_URL = "https://github.com/" + (ORG.repo_slug || "LBD-Literature-Based-Discovery/conjecture-lab");
document.getElementById("brandTitle").textContent = `${ORG.name || "LBD"} · CONJECTURE LAB OBSERVATORY`;
const st = DATA.graph.stats || {};
document.getElementById("subtitle").innerHTML =
  `${esc(ORG.tagline || "LITERATURE-BASED & BIOLOGICAL DISCOVERY")} · ${st.n_nodes || 0} CONJECTURES · ` +
  `<a href="${esc(REPO_URL)}" target="_blank">GitHub</a> · ` +
  `<a href="${esc(REPO_URL)}/blob/main/CHARTER.md" target="_blank">Charter</a>`;

const kpiItems = [
  ["官方猜想节点", st.n_nodes || 0, ""],
  ["跨分区强共振边", st.n_cross_section_edges || 0, ""],
  ["隐藏拼图 (Meta)", (DATA.graph.meta_conjectures || []).length, ""],
  ["已完成审计", DATA.audits.length, ""],
  ["方向 1 候选线索", DATA.leads.length, ""],
  ["陪审团通过数", DATA.leads.filter(l => l.status === "CRITIC_PASSED").length, ""],
];
document.getElementById("kpis").innerHTML = kpiItems.map(([k,v]) =>
  `<div class="kpi"><div class="k">${k}</div><div class="v">${v}</div></div>`
).join("");

// Tabs with URL hash deep-linking (#tab=map&id=22)
function activateTab(tabName, updateHash) {
  const target = document.getElementById("tab-" + tabName);
  if (!target) return;
  document.querySelectorAll("#tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
  document.querySelectorAll(".tab").forEach(t => t.classList.toggle("active", t.id === "tab-" + tabName));
  if (tabName === "map") drawMap();
  if (updateHash) {
    const idPart = (tabName === "map" && selected) ? `&id=${encodeURIComponent(selected.id)}` : "";
    history.replaceState(null, "", `#tab=${encodeURIComponent(tabName)}${idPart}`);
  }
}
document.querySelectorAll("#tabs button").forEach(btn => {
  btn.onclick = () => activateTab(btn.dataset.tab, true);
});

// ================= TAB 1: STAR MAP =================
const nodes = (DATA.graph.nodes || []).map(n => ({...n}));
const edges = DATA.graph.edges || [];
const nodeById = Object.fromEntries(nodes.map(n => [n.id, n]));
const sections = [...new Set(nodes.map(n => n.section))].sort();
document.getElementById("legend").innerHTML = sections.map(s =>
  `<span><i style="background:${secColor(s)}"></i>${esc(s)}</span>`
).join("");

// Deterministic clustered radial layout (fast & zero jitter)
function layoutNodes(w, h) {
  const cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.34;
  const groups = {};
  nodes.forEach(n => (groups[n.section] ||= []).push(n));
  sections.forEach((sec, si) => {
    const ang = (si / Math.max(1, sections.length)) * Math.PI * 2 - Math.PI / 2;
    const gx = cx + Math.cos(ang) * R;
    const gy = cy + Math.sin(ang) * R;
    const arr = groups[sec] || [];
    arr.sort((a,b) => (b.degree||0) - (a.degree||0));
    arr.forEach((n, i) => {
      const rr = 14 + Math.sqrt(i) * 14.5;
      const a2 = i * 2.399963 + si * 0.7; // golden angle spiral
      n.x = gx + Math.cos(a2) * rr;
      n.y = gy + Math.sin(a2) * rr;
      n.r = 3.2 + Math.min(6.5, Math.sqrt(n.degree || 0) * 1.9);
    });
  });
}

const canvas = document.getElementById("starCanvas");
const ctx = canvas.getContext("2d");
let hovered = null, selected = null;
function resizeCanvas() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  layoutNodes(rect.width, rect.height);
  drawMap();
}
function activeEdges() {
  const cross = document.getElementById("fCross").checked;
  const blind = document.getElementById("fBlind").checked;
  const minS = parseFloat(document.getElementById("fMin").value);
  return edges.filter(e => e.surprise_score >= minS && (!cross || e.cross_section) && (!blind || e.blind_spot));
}
function drawMap() {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  ctx.clearRect(0, 0, w, h);
  const q = document.getElementById("qSearch").value.trim().toLowerCase();
  const hideIso = document.getElementById("fConnectedOnly").checked;
  const ae = activeEdges();
  const conn = new Set();
  ae.forEach(e => { conn.add(e.source); conn.add(e.target); });
  const focus = selected || hovered;

  // Draw edges
  ae.forEach(e => {
    const a = nodeById[e.source], b = nodeById[e.target];
    if (!a || !b) return;
    const isHit = focus && (e.source === focus.id || e.target === focus.id);
    ctx.beginPath();
    const mx = (a.x + b.x) / 2 + (w/2 - (a.x+b.x)/2) * 0.16;
    const my = (a.y + b.y) / 2 + (h/2 - (a.y+b.y)/2) * 0.16;
    ctx.moveTo(a.x, a.y);
    ctx.quadraticCurveTo(mx, my, b.x, b.y);
    if (isHit) {
      ctx.strokeStyle = e.cross_section ? "rgba(56,189,248,0.88)" : "rgba(167,139,250,0.8)";
      ctx.lineWidth = 1.8 + Math.min(2, e.surprise_score);
    } else if (focus) {
      ctx.strokeStyle = "rgba(148,163,184,0.05)";
      ctx.lineWidth = 0.7;
    } else {
      ctx.strokeStyle = e.cross_section ? "rgba(56,189,248,0.20)" : "rgba(148,163,184,0.10)";
      ctx.lineWidth = 0.9;
    }
    ctx.stroke();
  });

  // Draw nodes
  nodes.forEach(n => {
    if (hideIso && !conn.has(n.id) && (!focus || focus.id !== n.id)) return;
    const match = !q || n.id === q || (n.title + " " + n.summary + " " + n.section).toLowerCase().includes(q);
    const isFocus = focus && focus.id === n.id;
    const isNbr = focus && ae.some(e => (e.source===focus.id && e.target===n.id) || (e.target===focus.id && e.source===n.id));
    ctx.beginPath();
    ctx.arc(n.x, n.y, isFocus ? n.r + 3 : n.r, 0, Math.PI * 2);
    ctx.fillStyle = secColor(n.section);
    ctx.globalAlpha = !match ? 0.12 : (focus && !isFocus && !isNbr ? 0.25 : 0.92);
    ctx.fill();
    if (isFocus || isNbr || (q && match)) {
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = isFocus ? 2 : 1;
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    if (isFocus) {
      ctx.font = "11px " + getComputedStyle(document.body).getPropertyValue("--mono");
      ctx.fillStyle = "#fff";
      ctx.fillText("#" + n.id, n.x + n.r + 6, n.y + 4);
    }
  });
}

function findNode(ev) {
  const rect = canvas.getBoundingClientRect();
  const x = ev.clientX - rect.left, y = ev.clientY - rect.top;
  let best = null, bd = 14;
  for (const n of nodes) {
    const d = Math.hypot(n.x - x, n.y - y);
    if (d < Math.max(n.r + 4, 8) && d < bd) { bd = d; best = n; }
  }
  return best;
}
function renderInspector(n) {
  if (!n) return;
  const nbrs = edges.filter(e => e.source === n.id || e.target === n.id)
    .sort((a,b) => b.surprise_score - a.surprise_score).slice(0, 12);
  const cmd = `conjecture-lab audit run --id ${n.id}`;
  document.getElementById("inspector").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
      <span class="pill acc">#${esc(n.id)}</span>
      <span class="pill" style="color:${secColor(n.section)};border-color:${secColor(n.section)}">${esc(n.section)}</span>
    </div>
    <h2 style="margin-top:8px">${esc(n.title)}</h2>
    ${n.outcome ? `<div class="pill ok">动态：${esc(n.outcome)}</div>` : ""}
    <p class="desc">${esc(n.summary)}</p>
    <p class="desc"><a href="${esc(n.url)}" target="_blank">打开官方原文 →</a></p>
    <div class="cmd"><span>${esc(cmd)}</span><button onclick="navigator.clipboard?.writeText('${esc(cmd)}')">复制</button></div>
    <h3>共振邻居 (${nbrs.length})</h3>
    ${nbrs.length === 0 ? '<p class="desc">暂无超过阈值的强共振边，可调低左侧最小惊喜分。</p>' : nbrs.map(e => {
      const oid = e.source === n.id ? e.target : e.source;
      const o = nodeById[oid];
      if (!o) return "";
      const tags = [
        e.cross_section ? `<span class="pill acc">跨分区</span>` : "",
        e.relation_status === "official_known"
          ? `<span class="pill">官方已知</span>`
          : (e.blind_spot_verified ? `<span class="pill ok">铁证盲区</span>` : `<span class="pill">待核盲区</span>`),
        ...(e.shared_accessions||[]).slice(0,2).map(x => `<span class="pill ok">${esc(x)}</span>`),
        ...e.shared_entities.slice(0,3).map(x => `<span class="pill">${esc(x)}</span>`),
        ...e.bridges.map(x => `<span class="pill warn">桥:${esc(x)}</span>`),
      ].join("");
      return `<div class="edge-item" onclick="selectById('${esc(oid)}')">
        <div style="display:flex;justify-content:space-between;font-size:12px">
          <b>#${esc(oid)} ${esc(o.short_title || o.title.slice(0,36))}</b>
          <span class="mono" style="color:var(--accent)">${e.surprise_score.toFixed(3)}</span>
        </div>
        <div style="margin-top:3px">${tags}</div>
      </div>`;
    }).join("")}
  `;
}
window.selectById = id => {
  selected = nodeById[id] || null;
  renderInspector(selected);
  drawMap();
  if (selected) history.replaceState(null, "", `#tab=map&id=${encodeURIComponent(selected.id)}`);
};
canvas.onmousemove = ev => { hovered = findNode(ev); canvas.style.cursor = hovered ? "pointer" : "default"; drawMap(); };
canvas.onclick = ev => { selected = findNode(ev); if (selected) renderInspector(selected); drawMap(); };
["qSearch","fCross","fBlind","fConnectedOnly"].forEach(id => document.getElementById(id).oninput = drawMap);
document.getElementById("fMin").oninput = e => { document.getElementById("fMinVal").textContent = parseFloat(e.target.value).toFixed(2); drawMap(); };

// ================= TAB 2: META CONJECTURES =================
const metas = DATA.graph.meta_conjectures || [];
document.getElementById("metaGrid").innerHTML = metas.length ? metas.map(m => `
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center">
      <span class="pill acc">${esc(m.meta_id)}</span>
      <span class="mono" style="font-size:12px;color:var(--muted)">seed ${m.seed_score.toFixed(3)}</span>
    </div>
    <p class="desc" style="margin-top:8px">${esc(m.prompt_idea)}</p>
    <div style="margin:6px 0">${m.sections.map(s => `<span class="pill" style="color:${secColor(s)};border-color:${secColor(s)}">${esc(s)}</span>`).join("")}</div>
    <ul style="padding-left:18px;margin:8px 0 0;font-size:12.5px;line-height:1.6">
      ${m.members.map(mb => `<li><b>#${esc(mb.id)}</b> [${esc(mb.section)}] <a href="${esc(mb.url)}" target="_blank">${esc(mb.title)}</a></li>`).join("")}
    </ul>
  </div>
`).join("") : '<div class="empty">暂无聚合出的 Meta-Conjecture（请先执行 catalog sync）。</div>';

// ================= TAB 3: BAYESIAN LAB =================
const auditSel = document.getElementById("auditSelect");
let simState = {};
if (!DATA.audits.length) {
  document.getElementById("bayesBody").innerHTML = '<div class="empty">尚无审计记录。运行 <code>conjecture-lab audit run --id 22</code> 后重建研究舱。</div>';
} else {
  auditSel.innerHTML = DATA.audits.map((a,i) =>
    `<option value="${i}">${esc(a.run_id)} · ${esc(a.target_id)} (${esc(a.verdict)})</option>`
  ).join("");
  auditSel.onchange = () => { simState = {}; renderAudit(DATA.audits[+auditSel.value]); };
  renderAudit(DATA.audits[0]);
}

function bayesStep(p, lr) {
  const c = Math.max(1e-4, Math.min(1-1e-4, p));
  const o = (c/(1-c)) * lr;
  return Math.max(1e-4, Math.min(1-1e-4, o/(1+o)));
}
function renderAudit(a) {
  const b = a.bayesian;
  document.getElementById("auditMeta").textContent = a.outcome_note ? `官方动态：${a.outcome_note}` : "";
  if (!b) {
    document.getElementById("bayesBody").innerHTML = '<div class="empty">该旧版审计不含贝叶斯数据，请重新运行审计。</div>';
    return;
  }
  const wf = b.waterfall || [];
  const W = 720, H = 220, pad = 38;
  const bw = Math.max(24, (W - pad*2) / Math.max(1, wf.length) - 10);
  const svgBars = wf.map((w, i) => {
    const x = pad + i * ((W - pad*2) / Math.max(1, wf.length)) + 5;
    const bh = Math.max(2, w.prob * (H - pad*2));
    const y = H - pad - bh;
    const col = w.lr > 1.05 ? "#34d399" : (w.lr < 0.95 ? "#fb7185" : "#38bdf8");
    return `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="4" fill="${col}" fill-opacity="0.82"/>
      <text x="${x+bw/2}" y="${y-5}" text-anchor="middle" fill="#e6edf7" font-size="10" font-family="monospace">${pct(w.prob)}</text>
      <text x="${x+bw/2}" y="${H-pad+14}" text-anchor="middle" fill="#8fa3bf" font-size="10" font-family="monospace">${esc(w.step)}</text>`;
  }).join("");

  let simP = b.posterior, simCost = 0;
  (b.falsification_plan || []).forEach(s => {
    const stv = simState[s.action_id];
    if (stv === "pos") { simP = bayesStep(simP, s.lr_positive); simCost += s.cost_usd; }
    if (stv === "neg") { simP = bayesStep(simP, s.lr_negative); simCost += s.cost_usd; }
  });

  document.getElementById("bayesBody").innerHTML = `
    <div class="two-col">
      <div class="card">
        <h2>${esc(a.title)}</h2>
        <p class="desc">${esc(a.claim)}</p>
        <div style="margin:10px 0">
          <span class="pill acc">Prior ${pct(b.prior)}</span>
          <span class="pill ok">Posterior ${pct(b.posterior)}</span>
          <span class="pill">log10 BF ${b.total_log10_bf >= 0 ? "+" : ""}${b.total_log10_bf}</span>
          <span class="pill">熵 ${b.entropy_bits} bits</span>
        </div>
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#060a13;border:1px solid var(--line);border-radius:8px">
          <line x1="${pad}" y1="${H-pad}" x2="${W-pad}" y2="${H-pad}" stroke="rgba(148,163,184,.3)"/>
          ${svgBars}
        </svg>
        <p class="desc" style="margin-top:8px">${esc(a.synthesis)}</p>
      </div>
      <div class="card">
        <h2>反事实 What-If 证伪模拟器（按 bits/$ 排序）</h2>
        <p class="desc">点击右侧「若+ / 若-」假设未来某项实验结果，实时观察后验概率变化与累计花费：</p>
        <div class="kpis" style="grid-template-columns:1fr 1fr;margin:8px 0">
          <div class="kpi"><div class="k">模拟未来后验</div><div class="v" style="color:${simP>=0.7?'var(--ok)':(simP<=0.15?'var(--bad)':'var(--accent)')}">${pct(simP)}</div></div>
          <div class="kpi"><div class="k">累计模拟预算</div><div class="v">$${simCost.toFixed(0)}</div></div>
        </div>
        <table>
          <thead><tr><th>动作</th><th>预算</th><th>EIG</th><th>假设结果</th></tr></thead>
          <tbody>
            ${(b.falsification_plan || []).map(s => {
              const cur = simState[s.action_id] || "";
              return `<tr>
                <td><b>${esc(s.name)}</b><div class="desc" style="margin:2px 0 0;font-size:11px">${esc(s.rationale)}</div></td>
                <td class="mono">$${s.cost_usd.toFixed(0)}</td>
                <td class="mono">${s.eig_bits.toFixed(3)}b</td>
                <td style="white-space:nowrap">
                  <button class="sim-btn ${cur==='pos'?'on-pos':''}" onclick="toggleSim('${esc(s.action_id)}','pos')">若+</button>
                  <button class="sim-btn ${cur==='neg'?'on-neg':''}" onclick="toggleSim('${esc(s.action_id)}','neg')">若-</button>
                </td>
              </tr>`;
            }).join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}
window.toggleSim = (id, val) => {
  simState[id] = simState[id] === val ? "" : val;
  renderAudit(DATA.audits[+auditSel.value]);
};

// ================= TAB 4: SIGNAL SCOPE =================
const sigSel = document.getElementById("sigSelect");
if (!DATA.signals.length) {
  document.getElementById("scopeBody").innerHTML = '<div class="empty">暂无 DNA/序列信号数据。运行 <code>conjecture-lab signal --input data/samples/sample_phage.fasta</code> 后重建研究舱。</div>';
} else {
  sigSel.innerHTML = DATA.signals.map((s,i) => `<option value="${i}">${esc(s.name)}</option>`).join("");
  sigSel.onchange = () => renderSignal(DATA.signals[+sigSel.value]);
  renderSignal(DATA.signals[0]);
}
function renderSignal(item) {
  const sp = item.signal || {};
  const fft = sp.fft || {};
  const psnr = fft.period_snr || {};
  const keys = Object.keys(psnr);
  const maxS = Math.max(10, ...Object.values(psnr));
  const W = 620, H = 220, pad = 36;
  const bw = Math.max(18, (W - pad*2) / Math.max(1, keys.length) - 8);
  const fftBars = keys.map((k, i) => {
    const v = psnr[k];
    const x = pad + i * ((W - pad*2) / Math.max(1, keys.length)) + 4;
    const bh = (v / maxS) * (H - pad*2);
    const y = H - pad - bh;
    const col = k === "3" ? "#34d399" : (v >= 6 ? "#fb7185" : "#38bdf8");
    return `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="3" fill="${col}"/>
      <text x="${x+bw/2}" y="${y-4}" text-anchor="middle" fill="#e6edf7" font-size="9.5" font-family="monospace">${v}</text>
      <text x="${x+bw/2}" y="${H-pad+14}" text-anchor="middle" fill="#8fa3bf" font-size="10" font-family="monospace">${k}bp</text>`;
  }).join("");

  const pts = (sp.compression_curve || {}).points || [];
  let curveSvg = '<p class="desc">序列较短，无滑窗曲线。</p>';
  if (pts.length >= 2) {
    const ys = pts.map(p => p.self_ratio);
    const ymin = Math.min(...ys) * 0.95, ymax = Math.max(...ys) * 1.05 + 1e-4;
    const poly = pts.map((p,i) => {
      const x = pad + (i / (pts.length - 1)) * (W - pad*2);
      const y = H - pad - ((p.self_ratio - ymin) / (ymax - ymin)) * (H - pad*2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
    curveSvg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#060a13;border:1px solid var(--line);border-radius:8px">
      <polyline fill="none" stroke="#a78bfa" stroke-width="2.2" points="${poly}"/>
      <text x="${pad}" y="18" fill="#8fa3bf" font-size="10" font-family="monospace">zlib self_ratio (越低 = 隐藏重复/结构越强) | range ${ymin.toFixed(3)}..${ymax.toFixed(3)}</text>
    </svg>`;
  }

  const rt = item.redteam || {};
  const hrt = item.hotspot_redteam || {};
  const renderRtBlock = (label, r) => r && r.real ? `
    <div style="margin-top:10px">
      <span class="pill ${r.passed?'ok':'bad'}">${esc(label)} ${r.passed?'PASS':'FAIL'}</span>
      <span class="pill">真实 ${r.real.composite}</span>
      <span class="pill">Markov ${r.markov_mean}±${r.markov_std}</span>
      <span class="pill">嵌合替身 ${r.chimera_score}</span>
      <span class="pill">z=${r.z_margin} / p≈${r.empirical_p}</span>
      <p class="desc">${esc(r.summary)}</p>
    </div>` : "";
  const rtHtml = renderRtBlock("红队盲测", rt) + renderRtBlock(`热点窗口 ${item.hotspot_coords || ""}`, hrt);

  document.getElementById("scopeBody").innerHTML = `
    <div class="two-col">
      <div class="card">
        <h2>Voss FFT 碱基周期功率谱（SNR）</h2>
        <p class="desc">绿=标准 3-bp 编码周期；红=显著非三联体异常尖峰（潜在 5/8/16-bp 密码子、重复阵列或双编码框）。</p>
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#060a13;border:1px solid var(--line);border-radius:8px">${fftBars}</svg>
        <div style="margin-top:8px">
          <span class="pill acc">主导周期 ${fft.dominant_period}bp</span>
          <span class="pill">non3/3 = ${fft.non3_to_3_ratio}</span>
          <span class="pill">LZMA ${sp.lzma_ratio}</span>
          <span class="pill">PR2 ${sp.pr2?.pr2_bias}</span>
        </div>
      </div>
      <div class="card">
        <h2>压缩复杂度滑窗曲线 & 红队盲测</h2>
        ${curveSvg}
        ${rtHtml}
        ${(sp.flags||[]).map(f => `<div class="pill warn">${esc(f)}</div>`).join("")}
      </div>
    </div>
  `;
}

// ================= TAB 5: TRIBUNAL =================
document.getElementById("runsTable").innerHTML = DATA.runs.length ? `
  <table><thead><tr><th>Run ID</th><th>Profile</th><th>Total</th><th>Passed</th><th>Rejected</th><th>Updated</th></tr></thead>
  <tbody>${DATA.runs.map(r => `<tr><td class="mono">${esc(r.run_id)}</td><td>${esc(r.profile)}</td><td>${r.total}</td>
    <td style="color:var(--ok)">${r.passed}</td><td style="color:var(--bad)">${r.rejected}</td><td class="mono">${esc(r.last_updated)}</td></tr>`).join("")}</tbody></table>
` : '<div class="empty">暂无发现轮次。</div>';

function renderLeads() {
  const f = document.getElementById("leadStatus").value;
  const arr = DATA.leads.filter(l => !f || l.status === f);
  document.getElementById("leadsGrid").innerHTML = arr.length ? arr.map(l => {
    const c = l.critic || {};
    const seats = c.seat_scores || {};
    const stCls = l.status === "CRITIC_PASSED" ? "ok" : (l.status === "REJECTED" ? "bad" : "acc");
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="pill ${stCls}">${esc(l.status)} · ${Math.round(l.final_score)}/100</span>
        <span class="pill">${esc(l.anomaly_type)}</span>
      </div>
      <h3>${esc(l.title)}</h3>
      <p class="desc">${esc(l.hypothesis)}</p>
      ${Object.keys(seats).length ? `<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0;font-size:11px">
        ${Object.entries(seats).map(([k,v]) => `<div><div style="display:flex;justify-content:space-between"><span>${esc(k)}</span><span class="mono">${v}</span></div><div class="bar-track"><div class="bar-fill" style="width:${v}%"></div></div></div>`).join("")}
      </div>` : ""}
      ${c.analogy_hunter_brief ? `<p class="desc" style="color:#c4b5fd">💡 ${esc(c.analogy_hunter_brief)}</p>` : ""}
      ${(c.veto_reasons||[]).length ? `<div>${c.veto_reasons.map(v => `<span class="pill bad">VETO: ${esc(v)}</span>`).join("")}</div>` : ""}
    </div>`;
  }).join("") : '<div class="empty">当前筛选条件下无匹配线索。</div>';
}
document.getElementById("leadStatus").onchange = renderLeads;
renderLeads();

// ================= TAB 6: OPPORTUNITY MAP =================
const opp = DATA.opportunity || {stats:{}, entries:[]};
const ost = opp.stats || {};
document.getElementById("oppStats").innerHTML = `
  <div class="kpis" style="grid-template-columns:repeat(auto-fit,minmax(110px,1fr));margin:6px 0 0">
    <div class="kpi"><div class="k">已缓存详情</div><div class="v">${ost.cached||0}/${ost.total||0}</div></div>
    <div class="kpi"><div class="k">无人区</div><div class="v" style="color:var(--ok)">${ost.unclaimed||0}</div></div>
    <div class="kpi"><div class="k">已认领</div><div class="v" style="color:var(--warn)">${ost.claimed||0}</div></div>
    <div class="kpi"><div class="k">待缓存</div><div class="v" style="color:var(--muted)">${ost.uncached||0}</div></div>
  </div>`;
document.getElementById("oppOrgs").innerHTML = (ost.top_orgs||[]).length
  ? `<table><thead><tr><th>机构 / 实验室</th><th>认领数</th></tr></thead><tbody>${ost.top_orgs.slice(0,12).map(o => `<tr><td>${esc(o.org)}</td><td class="mono">${o.count}</td></tr>`).join("")}</tbody></table>`
  : '<p class="desc">暂无已缓存的机构认领记录。</p>';
function renderOpp() {
  const sf = document.getElementById("oppFilter").value;
  const q = document.getElementById("oppSearch").value.trim().toLowerCase();
  const rows = (opp.entries||[]).filter(e => (!sf || e.outcome_status === sf) && (!q || (e.title+" "+e.section+" "+e.outcome_org).toLowerCase().includes(q))).slice(0, 80);
  document.getElementById("oppTable").innerHTML = rows.length ? `
    <table><thead><tr><th>机会分</th><th>ID</th><th>状态 / 机构</th><th>分区</th><th>PRJ/SRR</th><th>Meta</th><th>标题</th></tr></thead>
    <tbody>${rows.map(e => {
      const cls = e.outcome_status==="UNCLAIMED"?"ok":(e.outcome_status==="CLAIMED"?"warn":"");
      return `<tr><td class="mono"><b>${e.opportunity_score}</b></td><td class="mono">#${esc(e.id)}</td>
        <td><span class="pill ${cls}">${esc(e.outcome_status)}</span>${e.outcome_org?`<div style="font-size:11px;color:var(--muted)">${esc(e.outcome_org)}</div>`:""}</td>
        <td><span class="pill" style="color:${secColor(e.section)};border-color:${secColor(e.section)}">${esc(e.section)}</span></td>
        <td class="mono">${e.bioproject_count}/${e.srr_count}</td>
        <td class="mono">${e.in_meta_cluster?"★":"-"}</td>
        <td><a href="${esc(e.url)}" target="_blank">${esc(e.title)}</a></td></tr>`;
    }).join("")}</tbody></table>` : '<div class="empty">无匹配项。</div>';
}
document.getElementById("oppFilter").onchange = renderOpp;
document.getElementById("oppSearch").oninput = renderOpp;
renderOpp();

// ================= TAB 7: NETWORK =================
const net = DATA.network || {ledger:{}, top_tasks:[]};
const nl = net.ledger || {};
const nst = nl.stats || {};
document.getElementById("netStats").innerHTML = nst.total_tasks ? `
  <div class="kpis" style="grid-template-columns:repeat(auto-fit,minmax(100px,1fr));margin:6px 0 10px">
    <div class="kpi"><div class="k">总任务</div><div class="v">${nst.total_tasks}</div></div>
    <div class="kpi"><div class="k">已双重验证</div><div class="v" style="color:var(--ok)">${nst.verified||0}</div></div>
    <div class="kpi"><div class="k">待复现</div><div class="v" style="color:var(--accent)">${nst.submitted||0}</div></div>
    <div class="kpi"><div class="k">争议仲裁</div><div class="v" style="color:var(--bad)">${nst.disputed||0}</div></div>
  </div>
  <div class="bar-track" style="height:10px"><div class="bar-fill" style="width:${Math.max(1, nst.completion_pct||0)}%"></div></div>
  <p class="desc" style="margin-top:6px">总体独立验证率：<b class="mono">${nst.completion_pct||0}%</b> · 贡献者 <b>${nst.total_contributors||0}</b> 人（Tier 2+ Co-Author <b>${nst.coauthors_count||0}</b> 人）</p>
` : '<p class="desc">尚未初始化网络。运行 <code>conjecture-lab net init</code> 生成 1,620 个微任务。</p>';

const lb = nl.leaderboard || [];
document.getElementById("netBoard").innerHTML = lb.length ? `
  <table><thead><tr><th>#</th><th>Handle</th><th>阶梯</th><th>积分</th><th>首发/复现/打假</th></tr></thead>
  <tbody>${lb.slice(0,15).map((c,i) => `<tr><td class="mono">${i+1}</td>
    <td><a href="https://github.com/${esc(c.handle)}" target="_blank">@${esc(c.handle)}</a>${c.orcid?` <span class="pill" style="font-size:10px">ORCID</span>`:""}</td>
    <td><span class="pill ${c.tier_rank>=2?'ok':'acc'}">${esc(c.tier)}</span></td>
    <td class="mono"><b>${c.points}</b></td>
    <td class="mono">${c.initial_count}/${c.replication_count}/${c.dispute_won_count}</td></tr>`).join("")}</tbody></table>
` : '<p class="desc">虚位以待——成为首位提交回执 PR 的贡献者！</p>';

const byTrack = nst.by_track || {};
const trackKeys = Object.keys(byTrack);
document.getElementById("netTracks").innerHTML = trackKeys.length ? `
  <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px">
    ${trackKeys.map(tk => {
      const v = byTrack[tk];
      const issueUrl = `${REPO_URL}/issues/new?template=track_lead.md&title=${encodeURIComponent("[Track Lead] " + tk)}`;
      return `<div class="kpi">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span class="pill acc">${esc(tk)}</span>
          <a href="${esc(issueUrl)}" target="_blank" style="font-size:11px">申请 Lead →</a>
        </div>
        <div class="bar-track" style="margin:8px 0 6px"><div class="bar-fill" style="width:${Math.max(2, v.completion_pct||0)}%"></div></div>
        <div class="mono" style="font-size:11px;color:var(--muted)">${v.verified}/${v.total} verified (${v.submitted} pending)</div>
      </div>`;
    }).join("")}
  </div>
` : '<p class="desc">运行 <code>conjecture-lab net init</code> 后将自动生成 META-01..12 抱团进度。</p>';

function renderNetTasks() {
  const hw = document.getElementById("netHw").value;
  const tp = document.getElementById("netType").value;
  const rows = (net.top_tasks || []).filter(t => (!hw || t.hardware === hw) && (!tp || t.task_type === tp));
  document.getElementById("netTasks").innerHTML = rows.length ? `
    <table><thead><tr><th>Task ID</th><th>Track</th><th>状态</th><th>硬件</th><th>分值</th><th>标题</th><th>30秒运行</th></tr></thead>
    <tbody>${rows.map(t => {
      const cmd = `conjecture-lab net run --task ${t.task_id}`;
      return `<tr><td class="mono" style="font-size:11px">${esc(t.task_id)}</td>
        <td class="mono" style="font-size:11px">${esc(t.meta_cluster||"-")}</td>
        <td><span class="pill ${t.status==='DISPUTED'?'bad':(t.status==='SUBMITTED'?'warn':'ok')}">${esc(t.status)}</span></td>
        <td class="mono">${esc(t.hardware)}</td><td class="mono"><b>${t.points}</b></td>
        <td>${esc(t.title.slice(0,48))}</td>
        <td><button class="sim-btn" onclick="navigator.clipboard?.writeText('${esc(cmd)}')">复制命令</button></td></tr>`;
    }).join("")}</tbody></table>` : '<div class="empty">无匹配微任务。</div>';
}
document.getElementById("netHw").onchange = renderNetTasks;
document.getElementById("netType").onchange = renderNetTasks;
renderNetTasks();

window.addEventListener("resize", resizeCanvas);
resizeCanvas();

// Apply initial URL hash (#tab=meta or #tab=map&id=22)
(function applyHash() {
  const h = (location.hash || "").replace(/^#/, "");
  if (!h) return;
  const params = new URLSearchParams(h);
  const tab = params.get("tab");
  const id = params.get("id");
  if (tab) activateTab(tab, false);
  if (id && nodeById[id]) { selected = nodeById[id]; renderInspector(selected); drawMap(); }
})();
</script>
</body>
</html>
"""
