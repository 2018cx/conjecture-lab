"""Zero-dependency single-file HTML5 Observatory (V2) for Conjecture Lab.

Renders an interactive, bilingual (EN / 中文), mobile-ready participatory science hub:
1. Overview & Live Receipts (5-sec hero, featured discoveries, receipt explorer, entry ramps)
2. Cross-Conjecture Resonance Star Map (Canvas with pan/zoom, tooltip, auto-scaled slider, inspector)
3. Hidden-Puzzle Meta-Conjectures board (linked to Star Map & Bounty Board)
4. Bayesian Evidence Waterfall + Interactive What-If Falsification Simulator (bits/$)
5. Alien Syntax Signal Oscilloscope (Voss FFT periodicity + compression novelty + red-team decoys)
6. Discovery Funnel & 5-Seat Scientific Tribunal
7. Opportunity Map (Unclaimed vs Claimed targets with sorting & quick jumps)
8. Bounty Board & Network (stratified T1..T6 tasks, filters, Task Drawer w/ CLI, Claim Issue, MCP, deep-link)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..config import AppConfig
from ..db import LabDB
from ..discovery.resonance import build_resonance_graph
from ..network.registry import load_registry
from ..network.schema import TASK_SPECS
from ..opportunity import build_opportunity_map

CANONICAL_PAGES_URL = "https://lbd-literature-based-discovery.github.io/conjecture-lab/"
ALL_TASK_TYPES: tuple[str, ...] = tuple(TASK_SPECS.keys())


def _safe_read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


_HOME_PATH_RE = re.compile(r"/home/[^/\s\"'\\]+(?:/[^\s\"'\\]*)?")


def _sanitize_local_paths(obj: Any, root: Path) -> Any:
    """Recursively relativize absolute paths under cfg.root and strip any stray /home/... paths."""
    root_prefix = str(root.resolve()).rstrip("/") + "/"
    raw_prefix = str(root).rstrip("/") + "/"
    if isinstance(obj, str):
        out = obj.replace(root_prefix, "").replace(raw_prefix, "")
        if "/home/" in out:
            out = _HOME_PATH_RE.sub(
                lambda m: ("data/" + m.group(0).split("/data/", 1)[1])
                if "/data/" in m.group(0)
                else Path(m.group(0)).name,
                out,
            )
        return out
    if isinstance(obj, list):
        return [_sanitize_local_paths(x, root) for x in obj]
    if isinstance(obj, dict):
        return {k: _sanitize_local_paths(v, root) for k, v in obj.items()}
    return obj


def _is_receipt_informative(rec: dict[str, Any]) -> bool:
    verdict = str(rec.get("verdict") or "").upper()
    if verdict in {"SUPPORT", "REFUTE"}:
        return True
    notes = str(rec.get("notes") or "")
    if "SKIP" in notes.upper():
        return False
    task_type = str(rec.get("task_type") or "")
    metrics = rec.get("metrics") or {}
    if task_type == "T3_dnds_phylo":
        ind_proj = metrics.get("independent_projects") or 0
        if not ind_proj and metrics.get("dN_dS") is None and not metrics.get("species_count"):
            return False
    return True


def _load_receipts(
    net_dir: Path,
    reg_by_id: dict[str, Any],
    opp_by_id: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    receipts_dir = net_dir / "receipts"
    if not receipts_dir.exists():
        return []
    out: list[dict[str, Any]] = []
    for p in sorted(receipts_dir.glob("*/*.json")):
        if p.name.startswith("."):
            continue
        data = _safe_read_json(p)
        if not data or not data.get("task_id"):
            continue
        tid = str(data["task_id"])
        cid = str(data.get("conjecture_id") or "")
        task = reg_by_id.get(tid)
        oe = opp_by_id.get(cid) or {}
        metrics = data.get("metrics") if isinstance(data.get("metrics"), dict) else {}
        artifacts = data.get("artifacts") if isinstance(data.get("artifacts"), list) else []
        out.append(
            {
                "task_id": tid,
                "conjecture_id": cid,
                "task_type": str(data.get("task_type") or (task.task_type if task else "")),
                "contributor": str(data.get("contributor") or p.stem),
                "display_name": str(data.get("display_name") or data.get("contributor") or p.stem),
                "orcid": str(data.get("orcid") or ""),
                "affiliation": str(data.get("affiliation") or ""),
                "kind": str(data.get("kind") or "initial"),
                "verdict": str(data.get("verdict") or "INCONCLUSIVE").upper(),
                "status": str(task.status if task else "SUBMITTED").upper(),
                "informative": _is_receipt_informative(data),
                "metrics": metrics,
                "notes": str(data.get("notes") or ""),
                "hardware_used": str(data.get("hardware_used") or ""),
                "license": str(data.get("license") or "CC-BY-4.0"),
                "credit_roles": list(data.get("credit_roles") or []),
                "artifacts_count": len(artifacts),
                "disputes_contributor": str(data.get("disputes_contributor") or ""),
                "created_at": str(data.get("created_at") or ""),
                "title": str((task.title if task else "") or oe.get("title") or tid),
                "section": str((task.section if task else "") or oe.get("section") or ""),
                "meta_cluster": str(task.meta_cluster if task else ""),
                "points": int(task.points if task else 0),
                "bioproject_count": int(oe.get("bioproject_count") or 0),
                "srr_count": int(oe.get("srr_count") or 0),
                "opportunity_score": float(oe.get("opportunity_score") or 0.0),
                "url": str(oe.get("url") or f"https://conjectures.claude.com/genome-gazing/{cid}"),
                "receipt_path": f"network/receipts/{p.parent.name}/{p.name}",
            }
        )
    out.sort(
        key=lambda r: (
            1 if r["verdict"] == "SUPPORT" else (0 if r["informative"] else -1),
            r["created_at"],
            r["task_id"],
        ),
        reverse=True,
    )
    return out


def _task_dict(
    task: Any,
    opp_by_id: dict[str, dict[str, Any]],
    receipts_by_task: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    raw = task.model_dump()
    cid = str(raw.get("conjecture_id") or "")
    oe = opp_by_id.get(cid) or {}
    bp_count = int(raw.get("bioproject_count") or oe.get("bioproject_count") or 0)
    srr_count = int(raw.get("srr_count") or oe.get("srr_count") or 0)
    tt = str(raw.get("task_type") or "")
    data_ready = True if tt in {"T1_lit_audit", "T5_via_decoy"} else (
        bp_count >= 2 if tt == "T3_dnds_phylo" else (srr_count >= 1 if tt == "T2_sra_contam" else bool(oe.get("cached")))
    )
    recs = receipts_by_task.get(raw["task_id"], [])
    raw.update(
        {
            "bioproject_count": bp_count,
            "srr_count": srr_count,
            "data_ready": data_ready,
            "opportunity_score": float(oe.get("opportunity_score") or 0.0),
            "url": str(oe.get("url") or f"https://conjectures.claude.com/genome-gazing/{cid}"),
            "has_receipt": bool(recs),
            "receipt_verdicts": [r["verdict"] for r in recs],
            "receipt_contributors": [r["contributor"] for r in recs],
        }
    )
    return raw


def _build_task_summary(
    reg_tasks: list[Any],
    opp_by_id: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    by_hw: dict[str, dict[str, int]] = {}
    by_type: dict[str, dict[str, int]] = {}
    by_status: dict[str, int] = {}
    by_track: dict[str, int] = {}
    ready_open_cpu = 0
    for t in reg_tasks:
        st = str(t.status)
        hw = str(t.hardware)
        tt = str(t.task_type)
        tr = str(t.meta_cluster or "")
        by_status[st] = by_status.get(st, 0) + 1
        by_hw.setdefault(hw, {"total": 0, "open": 0, "submitted": 0, "verified": 0, "disputed": 0})
        by_hw[hw]["total"] += 1
        if st.lower() in by_hw[hw]:
            by_hw[hw][st.lower()] += 1
        by_type.setdefault(tt, {"total": 0, "open": 0, "submitted": 0, "verified": 0, "disputed": 0})
        by_type[tt]["total"] += 1
        if st.lower() in by_type[tt]:
            by_type[tt][st.lower()] += 1
        if tr:
            by_track[tr] = by_track.get(tr, 0) + 1
        if st == "OPEN" and hw == "cpu":
            oe = opp_by_id.get(str(t.conjecture_id)) or {}
            bp = int(getattr(t, "bioproject_count", 0) or oe.get("bioproject_count") or 0)
            if tt in {"T1_lit_audit", "T5_via_decoy"} or bp >= 2:
                ready_open_cpu += 1
    return {
        "total": len(reg_tasks),
        "by_hardware": by_hw,
        "by_type": by_type,
        "by_status": by_status,
        "by_track": by_track,
        "ready_open_cpu": ready_open_cpu,
    }


def _build_board_tasks(
    reg_tasks: list[Any],
    opp_by_id: dict[str, dict[str, Any]],
    receipts_by_task: dict[str, list[dict[str, Any]]],
    per_type_limit: int = 20,
    max_total: int = 160,
) -> list[dict[str, Any]]:
    if not reg_tasks:
        return []

    def _priority_key(t: Any) -> tuple[int, int, float, int]:
        st_boost = 3 if t.status == "DISPUTED" else (2 if t.status == "SUBMITTED" else (1 if t.status == "VERIFIED" else 0))
        oe = opp_by_id.get(str(t.conjecture_id)) or {}
        bp = int(getattr(t, "bioproject_count", 0) or oe.get("bioproject_count") or 0)
        srr = int(getattr(t, "srr_count", 0) or oe.get("srr_count") or 0)
        ready_boost = 1 if (
            t.task_type in {"T1_lit_audit", "T5_via_decoy"}
            or (t.task_type == "T3_dnds_phylo" and bp >= 2)
            or (t.task_type == "T2_sra_contam" and srr >= 1)
            or bool(oe.get("cached"))
        ) else 0
        cid_int = -int(t.conjecture_id) if str(t.conjecture_id).isdigit() else 0
        return (st_boost, ready_boost, float(t.priority), cid_int)

    selected: dict[str, Any] = {}

    # 1. Always include active / completed tasks (DISPUTED, SUBMITTED, VERIFIED)
    for t in sorted(reg_tasks, key=_priority_key, reverse=True):
        if t.status in {"DISPUTED", "SUBMITTED", "VERIFIED"}:
            selected[t.task_id] = t

    # 2. Guarantee every META-* track has representation across CPU + GPU tasks
    tracks = sorted({str(t.meta_cluster) for t in reg_tasks if t.meta_cluster})
    for tr in tracks:
        tr_open = sorted(
            (t for t in reg_tasks if t.status == "OPEN" and t.meta_cluster == tr),
            key=_priority_key,
            reverse=True,
        )
        picked_hw: set[str] = set()
        for t in tr_open:
            if len(picked_hw) >= 3:
                break
            if t.hardware not in picked_hw:
                selected.setdefault(t.task_id, t)
                picked_hw.add(t.hardware)
        for t in tr_open[:2]:
            selected.setdefault(t.task_id, t)

    # 3. Stratify evenly across ALL 6 task types (T1..T6)
    for tt in ALL_TASK_TYPES:
        candidates = sorted(
            (t for t in reg_tasks if t.task_type == tt and t.status == "OPEN"),
            key=_priority_key,
            reverse=True,
        )
        count = sum(1 for t in selected.values() if t.task_type == tt)
        for t in candidates:
            if count >= per_type_limit:
                break
            if t.task_id not in selected:
                selected[t.task_id] = t
                count += 1

    # 4. Fill remaining slots with top global priority tasks
    if len(selected) < max_total:
        for t in sorted(reg_tasks, key=_priority_key, reverse=True):
            if len(selected) >= max_total:
                break
            selected.setdefault(t.task_id, t)

    ordered = sorted(selected.values(), key=_priority_key, reverse=True)[:max_total]
    return [_task_dict(t, opp_by_id, receipts_by_task) for t in ordered]


def _pick_featured_ids(
    receipts: list[dict[str, Any]],
    opportunity: dict[str, Any],
    limit: int = 8,
) -> list[str]:
    ids: list[str] = []
    for r in receipts:
        if r.get("verdict") == "SUPPORT" and r["conjecture_id"] not in ids:
            ids.append(r["conjecture_id"])
    for e in (opportunity.get("entries") or []):
        if len(ids) >= limit:
            break
        if e.get("outcome_status") == "UNCLAIMED" and e.get("id") not in ids:
            ids.append(str(e["id"]))
    return ids[:limit]


def _enrich_graph_nodes(graph: dict[str, Any], opportunity: dict[str, Any]) -> None:
    opp_by_id = {str(e["id"]): e for e in (opportunity.get("entries") or [])}
    for node in graph.get("nodes") or []:
        oe = opp_by_id.get(str(node["id"]))
        if oe:
            node["outcome_status"] = oe.get("outcome_status", "UNCACHED")
            node["outcome_org"] = oe.get("outcome_org", "")
            node["opportunity_score"] = oe.get("opportunity_score", 0.0)
            node["bioproject_count"] = oe.get("bioproject_count", 0)
            node["srr_count"] = oe.get("srr_count", 0)


def collect_observatory_payload(
    cfg: AppConfig,
    db: LabDB,
    resonance_graph: dict[str, Any] | None = None,
    extra_signals: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    snapshot = _safe_read_json(cfg.root / "docs" / "observatory_snapshot.json")
    data_source = "live"

    graph = resonance_graph or build_resonance_graph(cfg, db, top_edges=220, min_score=0.22)
    live_stats = graph.get("stats") or {}
    snap_graph = snapshot.get("graph") if isinstance(snapshot.get("graph"), dict) else {}
    snap_stats = snap_graph.get("stats") or {}
    if resonance_graph is None and snap_graph.get("nodes"):
        live_nodes = int(live_stats.get("n_nodes") or len(graph.get("nodes") or []))
        live_cached = int(live_stats.get("n_cached_details") or 0)
        snap_cached = int(snap_stats.get("n_cached_details") or 0)
        snap_nodes = int(snap_stats.get("n_nodes") or len(snap_graph.get("nodes") or []))
        if live_nodes == 0 or (snap_cached > live_cached) or (live_cached == 0 and snap_nodes >= live_nodes):
            graph = snap_graph
            data_source = "snapshot_fallback"

    meta_ids = {
        str(mid) for mc in (graph.get("meta_conjectures") or []) for mid in (mc.get("member_ids") or [])
    }
    opportunity = build_opportunity_map(cfg, db, meta_member_ids=meta_ids)
    snap_opp = snapshot.get("opportunity") if isinstance(snapshot.get("opportunity"), dict) else {}
    live_opp_cached = int((opportunity.get("stats") or {}).get("cached") or 0)
    snap_opp_cached = int((snap_opp.get("stats") or {}).get("cached") or 0)
    if snap_opp.get("entries") and (
        not opportunity.get("entries") or snap_opp_cached > live_opp_cached
    ):
        opportunity = snap_opp
        data_source = "snapshot_fallback"

    _enrich_graph_nodes(graph, opportunity)
    opp_by_id = {str(e["id"]): e for e in (opportunity.get("entries") or [])}

    audits = [a.model_dump() for a in db.load_recent_audit_reports(limit=25)]
    if not audits and isinstance(snapshot.get("audits"), list):
        audits = snapshot["audits"]
    leads = [l.model_dump() for l in db.get_leads(limit=80)]
    if not leads and isinstance(snapshot.get("leads"), list):
        leads = snapshot["leads"]
    runs = db.lead_summary_by_run()
    if not runs and isinstance(snapshot.get("runs"), list):
        runs = snapshot["runs"]

    # Load standalone signal scans under data/runs/signals/*.json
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
                    "name": f"Audit: {a['target_id']} — {str(a.get('title') or '')[:48]}",
                    "signal": a["signal_profile"],
                    "redteam": a.get("redteam") or {},
                }
            )
    if not signals and isinstance(snapshot.get("signals"), list):
        signals = snapshot["signals"]

    # ALWAYS load live GitHub-native network ledger, registry & receipts
    net_dir = cfg.root / "network"
    net_ledger = _safe_read_json(net_dir / "ledger.json")
    reg_tasks = load_registry(net_dir / "registry.jsonl")
    reg_by_id = {t.task_id: t for t in reg_tasks}
    receipts = _load_receipts(net_dir, reg_by_id, opp_by_id)
    receipts_by_task: dict[str, list[dict[str, Any]]] = {}
    for r in receipts:
        receipts_by_task.setdefault(r["task_id"], []).append(r)

    board_tasks = _build_board_tasks(reg_tasks, opp_by_id, receipts_by_task)
    task_summary = _build_task_summary(reg_tasks, opp_by_id)
    featured_ids = _pick_featured_ids(receipts, opportunity)

    return {
        "org": cfg.org.model_dump(),
        "data_source": data_source,
        "graph": graph,
        "opportunity": opportunity,
        "network": {
            "ledger": net_ledger,
            "board_tasks": board_tasks,
            "top_tasks": board_tasks[:60],  # backwards-compatible alias
            "receipts": receipts,
            "task_summary": task_summary,
        },
        "featured_ids": featured_ids,
        "audits": _sanitize_local_paths(audits, cfg.root),
        "leads": _sanitize_local_paths(leads, cfg.root),
        "runs": runs,
        "signals": _sanitize_local_paths(signals, cfg.root),
    }


def export_observatory_snapshot(
    cfg: AppConfig,
    db: LabDB,
    out_path: Path | None = None,
    resonance_graph: dict[str, Any] | None = None,
) -> Path:
    """Export a compact, path-sanitized JSON snapshot consumed by GitHub Pages CI fallback."""
    target = out_path or (cfg.root / "docs" / "observatory_snapshot.json")
    payload = collect_observatory_payload(cfg, db, resonance_graph=resonance_graph)
    snapshot = {
        "schema_version": 1,
        "graph": payload["graph"],
        "opportunity": payload["opportunity"],
        "audits": _sanitize_local_paths(payload["audits"][:15], cfg.root),
        "leads": _sanitize_local_paths(payload["leads"][:30], cfg.root),
        "runs": payload["runs"][:10],
        "signals": _sanitize_local_paths(payload["signals"][:6], cfg.root),
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return target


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
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>CONJECTURE LAB — Interactive AI4Science Observatory &amp; Bounty Board</title>
<meta name="description" content="Explore 270 unsolved biology conjectures, cross-section blind-spot resonances, Bayesian falsification waterfalls, and 1,620 verifiable micro-tasks you can run in 10 minutes for co-authorship credit." />
<meta name="theme-color" content="#070b14" />
<link rel="canonical" href="https://lbd-literature-based-discovery.github.io/conjecture-lab/" />
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none'%3E%3Crect width='64' height='64' rx='16' fill='%230B1220'/%3E%3Ccircle cx='32' cy='32' r='20' stroke='%2338BDF8' stroke-width='2.5' stroke-dasharray='4 4'/%3E%3Ccircle cx='20' cy='24' r='4.5' fill='%2334D399'/%3E%3Ccircle cx='44' cy='24' r='4.5' fill='%23A78BFA'/%3E%3Ccircle cx='32' cy='44' r='5' fill='%2338BDF8'/%3E%3Cpath d='M23 26L30 40M41 26L34 40M24 24H40' stroke='%23E2E8F0' stroke-width='1.8' stroke-opacity='0.8'/%3E%3C/svg%3E" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Conjecture Lab — LBD Research" />
<meta property="og:title" content="Conjecture Lab — 270 Unsolved Biology Conjectures &amp; Verifiable Bounty Board" />
<meta property="og:description" content="Crack an unsolved biology mystery in 10 minutes. Zero-CDN interactive star map, Bayesian What-If auditor, Voss FFT signal scope, and 1,620 GitHub-native micro-tasks." />
<meta property="og:url" content="https://lbd-literature-based-discovery.github.io/conjecture-lab/" />
<meta property="og:image" content="https://lbd-literature-based-discovery.github.io/conjecture-lab/social-preview.png" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="Conjecture Lab — Interactive AI4Science Observatory" />
<meta name="twitter:description" content="Explore 270 unsolved biology conjectures, cross-section blind spots, and 1,620 verifiable micro-tasks (CPU, 8 GB GPU, Cloud GPU, MCP)." />
<meta name="twitter:image" content="https://lbd-literature-based-discovery.github.io/conjecture-lab/social-preview.png" />
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "ResearchProject",
  "name": "Conjecture Lab",
  "alternateName": "LBD Conjecture Lab Observatory",
  "description": "Open, reproducible AI4Science workbench and GitHub-native micro-task network for auditing 270 unsolved biology conjectures with Bayesian evidence accounting and reverse-backbone red-team controls.",
  "url": "https://lbd-literature-based-discovery.github.io/conjecture-lab/",
  "sameAs": [
    "https://github.com/LBD-Literature-Based-Discovery/conjecture-lab"
  ],
  "license": "https://creativecommons.org/licenses/by/4.0/",
  "parentOrganization": {
    "@type": "Organization",
    "name": "LBD Research — Literature-Based & Biological Discovery",
    "url": "https://github.com/LBD-Literature-Based-Discovery"
  }
}
</script>
<style>
  :root {
    --bg: #060a13;
    --bg-2: #0a1222;
    --panel: #0d1526;
    --panel-2: #121d35;
    --panel-3: #172542;
    --line: rgba(148,163,184,.15);
    --line-strong: rgba(148,163,184,.32);
    --text: #e8eff9;
    --muted: #8ea3c1;
    --accent: #38bdf8;
    --accent-2: #a78bfa;
    --ok: #34d399;
    --warn: #fbbf24;
    --bad: #fb7185;
    --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    --sans: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    --radius: 12px;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0;
    background:
      radial-gradient(1100px 620px at 12% -12%, rgba(56,189,248,.13) 0%, transparent 55%),
      radial-gradient(900px 560px at 92% 4%, rgba(167,139,250,.11) 0%, transparent 52%),
      var(--bg);
    color: var(--text); font-family: var(--sans); min-height: 100vh;
    -webkit-font-smoothing: antialiased;
  }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  code { font-family: var(--mono); font-size: 0.92em; background: rgba(148,163,184,.10); padding: 1px 5px; border-radius: 5px; }
  header {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 20px; border-bottom: 1px solid var(--line);
    background: rgba(6,10,19,.86); backdrop-filter: blur(12px);
    position: sticky; top: 0; z-index: 30; flex-wrap: wrap;
  }
  .brand { display: flex; align-items: center; gap: 10px; min-width: 0; cursor: pointer; }
  .brand h1 { font-size: 15px; margin: 0; letter-spacing: .5px; font-weight: 700; white-space: nowrap; }
  .brand span { font-size: 11px; color: var(--muted); font-family: var(--mono); display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 520px; }
  .header-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .lang-toggle {
    display: inline-flex; border: 1px solid var(--line-strong); border-radius: 999px; overflow: hidden; background: var(--panel);
  }
  .lang-toggle button {
    border: 0; background: transparent; color: var(--muted); padding: 4px 10px;
    font-size: 11px; font-family: var(--mono); cursor: pointer; font-weight: 600; transition: .15s;
  }
  .lang-toggle button.active { background: rgba(56,189,248,.18); color: var(--accent); }
  nav { display: flex; gap: 5px; flex-wrap: wrap; padding: 10px 20px 0; max-width: 1560px; margin: 0 auto; }
  nav button {
    background: rgba(13,21,38,.75); border: 1px solid var(--line); color: var(--muted);
    padding: 7px 12px; border-radius: 9px; cursor: pointer; font-size: 12.5px; font-weight: 500; transition: .15s;
  }
  nav button:hover { color: var(--text); border-color: var(--line-strong); background: var(--panel-2); }
  nav button.active { background: rgba(56,189,248,.14); color: var(--accent); border-color: rgba(56,189,248,.52); font-weight: 600; }
  main { padding: 16px 20px 48px; max-width: 1560px; margin: 0 auto; }
  .tab { display: none; }
  .tab.active { display: block; animation: fadeIn .18s ease-out; }
  @keyframes fadeIn { from { opacity: 0; transform: translateY(3px); } to { opacity: 1; transform: translateY(0); } }

  /* Hero */
  .hero {
    background:
      radial-gradient(650px 260px at 88% 15%, rgba(167,139,250,.18), transparent 65%),
      radial-gradient(540px 240px at 10% 0%, rgba(56,189,248,.16), transparent 62%),
      linear-gradient(135deg, #0c1528 0%, #091020 100%);
    border: 1px solid rgba(56,189,248,.24);
    border-radius: 16px; padding: 24px 26px; margin-bottom: 16px;
  }
  .eyebrow {
    display: inline-flex; align-items: center; gap: 6px;
    font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: .8px;
    color: #6ee7b7; background: rgba(52,211,153,.10); border: 1px solid rgba(52,211,153,.35);
    padding: 3px 10px; border-radius: 999px; margin-bottom: 10px;
  }
  .hero h2 { font-size: clamp(22px, 3vw, 32px); line-height: 1.18; margin: 0 0 8px; letter-spacing: -.4px; font-weight: 800; }
  .hero .lead { font-size: 14.5px; color: #c4d3e8; max-width: 780px; line-height: 1.6; margin: 0 0 16px; }
  .cta-row { display: flex; gap: 9px; flex-wrap: wrap; align-items: center; }
  .btn {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 8px 14px; border-radius: 9px; font-size: 12.5px; font-weight: 600;
    cursor: pointer; border: 1px solid var(--line-strong); background: var(--panel-2); color: var(--text);
    transition: .15s; text-decoration: none !important;
  }
  .btn:hover { background: var(--panel-3); border-color: rgba(148,163,184,.5); transform: translateY(-1px); }
  .btn.primary { background: linear-gradient(135deg, #0ea5e9, #38bdf8); color: #04101f; border-color: transparent; }
  .btn.primary:hover { filter: brightness(1.08); }
  .btn.ok { background: rgba(52,211,153,.14); color: #6ee7b7; border-color: rgba(52,211,153,.45); }
  .btn.acc { background: rgba(56,189,248,.12); color: var(--accent); border-color: rgba(56,189,248,.42); }
  .btn.pur { background: rgba(167,139,250,.14); color: #d8b4fe; border-color: rgba(167,139,250,.45); }
  .btn.sm { padding: 4px 9px; font-size: 11px; border-radius: 7px; }

  .steps-strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-top: 18px; }
  @media (max-width: 820px) { .steps-strip { grid-template-columns: 1fr; } }
  .step-box { background: rgba(6,10,19,.55); border: 1px solid var(--line); border-radius: 10px; padding: 11px 13px; }
  .step-box .num { font-family: var(--mono); font-size: 11px; color: var(--accent); font-weight: 700; }
  .step-box .st { font-size: 13px; font-weight: 600; margin: 2px 0; }
  .step-box .sd { font-size: 11.5px; color: var(--muted); line-height: 1.45; }

  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; margin-bottom: 14px; }
  .kpi { background: var(--panel); border: 1px solid var(--line); border-radius: 11px; padding: 12px 14px; }
  .kpi .k { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .55px; }
  .kpi .v { font-size: 23px; font-family: var(--mono); margin-top: 4px; font-weight: 700; }
  .kpi .sub { font-size: 11px; color: var(--muted); margin-top: 2px; }

  .card { background: var(--panel); border: 1px solid var(--line); border-radius: var(--radius); padding: 15px; }
  .card.featured-card { display: flex; flex-direction: column; justify-content: space-between; gap: 10px; transition: .15s; }
  .card.featured-card:hover { border-color: rgba(56,189,248,.42); background: var(--panel-2); }
  .featured-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 310px), 1fr)); gap: 12px; }
  .meta-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 360px), 1fr)); gap: 14px; }
  .ramps-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin-bottom: 14px; }
  @media (max-width: 820px) { .ramps-grid { grid-template-columns: 1fr; } }
  .ramp-card {
    background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: 14px;
    cursor: pointer; transition: .15s; text-align: left; color: var(--text); width: 100%;
  }
  .ramp-card:hover { border-color: var(--accent); background: var(--panel-2); transform: translateY(-1px); }

  .grid-map { display: grid; grid-template-columns: minmax(0, 1fr) 390px; gap: 14px; }
  @media (max-width: 1050px) { .grid-map { grid-template-columns: 1fr; } }
  .controls { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 10px; font-size: 12px; color: var(--muted); }
  .controls input[type="text"], .controls select {
    background: var(--panel-2); border: 1px solid var(--line-strong); color: var(--text);
    padding: 6px 10px; border-radius: 8px; font-size: 12px; outline: none; max-width: 100%;
  }
  .controls input[type="text"]:focus, .controls select:focus { border-color: var(--accent); }
  .controls label { display: inline-flex; align-items: center; gap: 5px; cursor: pointer; }
  #mapWrap {
    position: relative; height: 590px;
    background: radial-gradient(circle at 50% 50%, #0e1830 0%, #050912 80%);
    border-radius: 10px; border: 1px solid var(--line); overflow: hidden; touch-action: none;
  }
  @media (max-width: 640px) { #mapWrap { height: 420px; } }
  canvas { display: block; width: 100%; height: 100%; }
  .map-tools { position: absolute; top: 10px; right: 10px; display: flex; gap: 5px; z-index: 4; }
  .map-tools button {
    background: rgba(13,21,38,.88); border: 1px solid var(--line-strong); color: var(--text);
    width: 28px; height: 28px; border-radius: 7px; cursor: pointer; font-family: var(--mono); font-size: 13px;
  }
  .map-tools button:hover { border-color: var(--accent); color: var(--accent); }
  .map-tooltip {
    position: absolute; pointer-events: none; z-index: 6; display: none;
    max-width: 270px; background: rgba(6,10,19,.95); border: 1px solid rgba(56,189,248,.45);
    border-radius: 9px; padding: 8px 10px; font-size: 11.5px; box-shadow: 0 10px 26px rgba(0,0,0,.55);
  }
  .legend { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 8px; font-size: 11px; color: var(--muted); }
  .legend span { display: inline-flex; align-items: center; gap: 5px; }
  .legend i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  .inspector { max-height: 660px; overflow: auto; }

  .pill {
    display: inline-flex; align-items: center; gap: 4px;
    font-family: var(--mono); font-size: 10.5px; padding: 2px 8px; border-radius: 999px;
    border: 1px solid var(--line); margin: 2px 4px 2px 0; color: var(--muted); white-space: nowrap;
  }
  .pill.ok { color: #6ee7b7; border-color: rgba(52,211,153,.42); background: rgba(52,211,153,.09); }
  .pill.warn { color: #fcd34d; border-color: rgba(251,191,36,.42); background: rgba(251,191,36,.09); }
  .pill.bad { color: #fda4af; border-color: rgba(251,113,133,.42); background: rgba(251,113,133,.09); }
  .pill.acc { color: #7dd3fc; border-color: rgba(56,189,248,.42); background: rgba(56,189,248,.09); }
  .pill.pur { color: #d8b4fe; border-color: rgba(167,139,250,.42); background: rgba(167,139,250,.10); }

  .edge-item { border-top: 1px solid var(--line); padding: 8px 4px; cursor: pointer; border-radius: 4px; }
  .edge-item:hover { background: rgba(255,255,255,.03); }
  .cmd {
    background: #04070f; border: 1px solid var(--line-strong); padding: 8px 10px; border-radius: 8px;
    font-family: var(--mono); font-size: 11px; color: #bae6fd;
    display: flex; justify-content: space-between; align-items: center; gap: 8px; margin: 8px 0;
  }
  .cmd code { background: transparent; padding: 0; overflow-wrap: anywhere; font-size: 11px; }
  .cmd button {
    background: var(--panel-2); color: var(--text); border: 1px solid var(--line-strong);
    border-radius: 6px; padding: 4px 9px; cursor: pointer; font-size: 11px; white-space: nowrap; flex-shrink: 0;
  }
  .cmd button:hover { border-color: var(--accent); color: var(--accent); }

  .table-wrap { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; min-width: 600px; }
  th, td { text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--line); vertical-align: top; }
  th { color: var(--muted); font-weight: 600; font-size: 10.5px; text-transform: uppercase; letter-spacing: .45px; white-space: nowrap; }
  tbody tr.clickable { cursor: pointer; transition: .12s; }
  tbody tr.clickable:hover { background: rgba(56,189,248,.06); }
  .mono { font-family: var(--mono); }
  .sim-btn {
    background: var(--panel-2); border: 1px solid var(--line-strong); color: var(--text);
    padding: 4px 8px; border-radius: 6px; cursor: pointer; font-size: 11px; margin-right: 3px; transition: .12s;
  }
  .sim-btn:hover { border-color: var(--accent); color: var(--accent); }
  .sim-btn.on-pos { background: rgba(52,211,153,.18); color: var(--ok); border-color: var(--ok); }
  .sim-btn.on-neg { background: rgba(251,113,133,.18); color: var(--bad); border-color: var(--bad); }
  .bar-track { height: 7px; background: rgba(148,163,184,.14); border-radius: 99px; overflow: hidden; }
  .bar-fill { height: 100%; background: linear-gradient(90deg, var(--accent), var(--accent-2)); }
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  @media (max-width: 980px) { .two-col { grid-template-columns: 1fr; } }
  .track-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 225px), 1fr)); gap: 10px; }
  .track-card {
    background: var(--panel-2); border: 1px solid var(--line); border-radius: 10px; padding: 11px 12px;
    cursor: pointer; transition: .15s;
  }
  .track-card:hover { border-color: rgba(56,189,248,.5); }
  .track-card.selected { border-color: var(--accent); background: rgba(56,189,248,.10); }
  .empty { padding: 30px; text-align: center; color: var(--muted); font-size: 13px; border: 1px dashed var(--line-strong); border-radius: 10px; }
  .section-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
  h2 { font-size: 16px; margin: 0 0 8px; font-weight: 700; }
  h3 { font-size: 13.5px; margin: 8px 0 5px; font-weight: 600; }
  p.desc { font-size: 12.5px; color: var(--muted); line-height: 1.55; margin: 5px 0; }
  .notice {
    display: flex; align-items: flex-start; gap: 9px;
    background: rgba(251,191,36,.07); border: 1px solid rgba(251,191,36,.30);
    border-radius: 10px; padding: 10px 13px; font-size: 12px; color: #fde68a; margin-bottom: 12px;
  }

  /* Drawer / Modal */
  .backdrop {
    position: fixed; inset: 0; background: rgba(2,6,14,.72); backdrop-filter: blur(4px);
    z-index: 60; display: none; justify-content: flex-end;
  }
  .backdrop.open { display: flex; }
  .drawer {
    width: min(560px, 100vw); height: 100%; overflow-y: auto;
    background: var(--panel); border-left: 1px solid var(--line-strong);
    padding: 20px 22px 36px; box-shadow: -12px 0 40px rgba(0,0,0,.55);
  }
  .drawer-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 12px; }
  .drawer-close {
    background: var(--panel-2); border: 1px solid var(--line-strong); color: var(--text);
    width: 32px; height: 32px; border-radius: 8px; cursor: pointer; font-size: 16px; flex-shrink: 0;
  }
  .drawer-close:hover { border-color: var(--bad); color: var(--bad); }
  .kv-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; margin: 12px 0; }
  .kv { background: var(--bg-2); border: 1px solid var(--line); border-radius: 9px; padding: 8px 10px; }
  .kv .k { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: .5px; }
  .kv .v { font-family: var(--mono); font-size: 13px; font-weight: 600; margin-top: 2px; }

  /* Toast */
  #toast {
    position: fixed; bottom: 22px; left: 50%; transform: translateX(-50%) translateY(16px);
    background: #0f1f36; border: 1px solid rgba(52,211,153,.55); color: #d1fae5;
    padding: 9px 16px; border-radius: 999px; font-size: 12.5px; font-weight: 600;
    box-shadow: 0 12px 30px rgba(0,0,0,.55); opacity: 0; pointer-events: none; transition: .2s; z-index: 90;
  }
  #toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

  footer {
    max-width: 1560px; margin: 0 auto; padding: 14px 20px 30px;
    border-top: 1px solid var(--line); font-size: 12px; color: var(--muted);
    display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px;
  }
  @media (max-width: 640px) {
    header { padding: 10px 14px; }
    nav { padding: 8px 14px 0; }
    main { padding: 12px 14px 36px; }
    .hero { padding: 18px 16px; }
    .brand h1 { font-size: 13px; white-space: normal; line-height: 1.2; }
    .brand span { max-width: 220px; }
    .drawer { padding: 16px; }
  }
</style>
</head>
<body>
<header>
  <div class="brand" id="brandHome" role="button" tabindex="0" aria-label="Go to overview">
    <svg width="34" height="34" viewBox="0 0 64 64" fill="none" aria-hidden="true">
      <rect width="64" height="64" rx="16" fill="#0B1220" stroke="rgba(56,189,248,.42)" stroke-width="2"/>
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
  <div class="header-right">
    <a class="btn sm" id="hdrGithub" href="#" target="_blank" rel="noopener">GitHub</a>
    <a class="btn sm ok" id="hdrJoin" href="#" target="_blank" rel="noopener">Join Lab</a>
    <div class="lang-toggle" role="group" aria-label="Language switcher">
      <button type="button" id="langEn" class="active">EN</button>
      <button type="button" id="langZh">中文</button>
    </div>
  </div>
</header>

<nav id="tabs" role="tablist" aria-label="Observatory views">
  <button role="tab" aria-selected="true" class="active" data-tab="overview" id="tabBtn-overview">Overview</button>
  <button role="tab" aria-selected="false" data-tab="map" id="tabBtn-map">Star Map</button>
  <button role="tab" aria-selected="false" data-tab="meta" id="tabBtn-meta">Meta-Clusters</button>
  <button role="tab" aria-selected="false" data-tab="bayes" id="tabBtn-bayes">Bayesian Lab</button>
  <button role="tab" aria-selected="false" data-tab="scope" id="tabBtn-scope">Signal Scope</button>
  <button role="tab" aria-selected="false" data-tab="tribunal" id="tabBtn-tribunal">Tribunal</button>
  <button role="tab" aria-selected="false" data-tab="opp" id="tabBtn-opp">Opportunities</button>
  <button role="tab" aria-selected="false" data-tab="net" id="tabBtn-net">Bounty Board</button>
</nav>

<main>
  <!-- TAB 1: OVERVIEW & RECEIPTS -->
  <section class="tab active" id="tab-overview" role="tabpanel">
    <div class="hero" id="heroBox"></div>
    <div class="kpis" id="kpis"></div>

    <div class="ramps-grid" id="entryRamps"></div>

    <div class="section-head" style="margin-top:18px">
      <div>
        <h2 id="featuredHeading" style="margin:0">Featured Science &amp; Unclaimed Discoveries</h2>
        <p class="desc" id="featuredDesc" style="margin:3px 0 0"></p>
      </div>
      <button class="btn sm acc" id="jumpOppFromOverview">Browse all 270 →</button>
    </div>
    <div class="featured-grid" id="featuredGrid" style="margin-bottom:18px"></div>

    <div class="card">
      <div class="section-head">
        <div>
          <h2 id="receiptsHeading" style="margin:0">Live Receipt Explorer</h2>
          <p class="desc" id="receiptsDesc" style="margin:3px 0 0"></p>
        </div>
        <button class="btn sm" id="jumpBoardFromReceipts">Open Bounty Board →</button>
      </div>
      <div id="receiptsTableOverview"></div>
    </div>
  </section>

  <!-- TAB 2: STAR MAP -->
  <section class="tab" id="tab-map" role="tabpanel">
    <div class="grid-map">
      <div class="card">
        <div class="controls">
          <input id="qSearch" type="text" placeholder="Search ID / title / species..." style="min-width:200px;flex:1" />
          <label><input type="checkbox" id="fCross" checked /> <span id="lblCross">Cross-section</span></label>
          <label><input type="checkbox" id="fBlind" /> <span id="lblBlind">Blind spots</span></label>
          <label><span id="lblMin">Min surprise</span> <input type="range" id="fMin" min="0.20" max="1.80" step="0.02" value="0.55" /> <span id="fMinVal" class="mono">0.55</span></label>
          <label><input type="checkbox" id="fConnectedOnly" /> <span id="lblHideIso">Hide isolated</span></label>
        </div>
        <div id="mapWrap">
          <canvas id="starCanvas"></canvas>
          <div class="map-tools">
            <button type="button" id="zoomIn" title="Zoom in">+</button>
            <button type="button" id="zoomOut" title="Zoom out">−</button>
            <button type="button" id="zoomReset" title="Reset view">↺</button>
          </div>
          <div class="map-tooltip" id="mapTooltip"></div>
        </div>
        <div class="legend" id="legend"></div>
      </div>
      <div class="card inspector" id="inspector"></div>
    </div>
  </section>

  <!-- TAB 3: META CONJECTURES -->
  <section class="tab" id="tab-meta" role="tabpanel">
    <div class="section-head">
      <div>
        <h2 id="metaHeading" style="margin:0">Hidden Puzzles: Cross-Section Meta-Conjectures</h2>
        <p class="desc" id="metaDesc" style="margin:3px 0 0"></p>
      </div>
      <input id="metaSearch" type="text" placeholder="Filter META-ID / anchor / title..." style="background:var(--panel-2);border:1px solid var(--line-strong);color:var(--text);padding:6px 10px;border-radius:8px;font-size:12px" />
    </div>
    <div class="meta-grid" id="metaGrid"></div>
  </section>

  <!-- TAB 4: BAYESIAN LAB -->
  <section class="tab" id="tab-bayes" role="tabpanel">
    <div class="controls">
      <label><span id="lblAuditSelect">Audit record:</span>
        <select id="auditSelect"></select>
      </label>
      <span id="auditMeta" class="mono"></span>
    </div>
    <div id="bayesBody"></div>
  </section>

  <!-- TAB 5: ALIEN SYNTAX SCOPE -->
  <section class="tab" id="tab-scope" role="tabpanel">
    <div class="controls">
      <label><span id="lblSigSelect">Signal sample:</span>
        <select id="sigSelect"></select>
      </label>
    </div>
    <div id="scopeBody"></div>
  </section>

  <!-- TAB 6: TRIBUNAL -->
  <section class="tab" id="tab-tribunal" role="tabpanel">
    <div class="card" style="margin-bottom:14px">
      <h2 id="runsHeading">Discovery Funnel Runs</h2>
      <div id="runsTable"></div>
    </div>
    <div class="controls">
      <label><span id="lblLeadStatus">Status:</span>
        <select id="leadStatus">
          <option value="">ALL</option>
          <option value="CRITIC_PASSED">CRITIC_PASSED</option>
          <option value="REJECTED">REJECTED</option>
          <option value="ENRICHED">ENRICHED</option>
          <option value="RAW">RAW</option>
        </select>
      </label>
    </div>
    <div class="meta-grid" id="leadsGrid"></div>
  </section>

  <!-- TAB 7: OPPORTUNITY MAP -->
  <section class="tab" id="tab-opp" role="tabpanel">
    <div id="oppStaleNotice"></div>
    <div class="two-col" style="margin-bottom:14px">
      <div class="card">
        <h2 id="oppDistHeading">Lab Claim Status Distribution</h2>
        <div id="oppStats"></div>
      </div>
      <div class="card">
        <h2 id="oppOrgsHeading">Top Claiming Institutions</h2>
        <div id="oppOrgs"></div>
      </div>
    </div>
    <div class="card">
      <div class="controls">
        <h2 id="oppTableHeading" style="margin:0;margin-right:auto">Grant &amp; Discovery Opportunity Board</h2>
        <select id="oppFilter">
          <option value="">ALL</option>
          <option value="UNCLAIMED">UNCLAIMED</option>
          <option value="CLAIMED">CLAIMED</option>
          <option value="CONFIRMED">CONFIRMED</option>
          <option value="UNCACHED">UNCACHED</option>
        </select>
        <select id="oppSort">
          <option value="score">Sort: Opportunity Score</option>
          <option value="bioprojects">Sort: BioProjects</option>
          <option value="srr">Sort: SRR Runs</option>
          <option value="id">Sort: Conjecture ID</option>
        </select>
        <input id="oppSearch" type="text" placeholder="Search title / section / org..." />
      </div>
      <div id="oppTable"></div>
    </div>
  </section>

  <!-- TAB 8: BOUNTY BOARD & NETWORK -->
  <section class="tab" id="tab-net" role="tabpanel">
    <div class="two-col" style="margin-bottom:14px">
      <div class="card">
        <h2 id="netProgHeading">Network Progress (GitHub-Native Micro-Tasks)</h2>
        <p class="desc" id="netProgDesc"></p>
        <div id="netStats"></div>
      </div>
      <div class="card">
        <h2 id="netBoardHeading">Contributor Leaderboard (4-Tier Ladder)</h2>
        <div id="netBoard"></div>
      </div>
    </div>
    <div class="card" style="margin-bottom:14px">
      <div class="section-head">
        <div>
          <h2 id="netTracksHeading" style="margin:0">Team Tracks (META-01..12)</h2>
          <p class="desc" id="netTracksDesc" style="margin:3px 0 0"></p>
        </div>
        <button class="btn sm" id="clearTrackBtn" style="display:none">Clear Track Filter</button>
      </div>
      <div id="netTracks"></div>
    </div>
    <div class="card" id="bountyCard">
      <div class="controls">
        <h2 id="bountyHeading" style="margin:0;margin-right:auto">Interactive Micro-Task Bounty Board</h2>
        <input id="netSearch" type="text" placeholder="Search task / #id / title..." style="min-width:170px" />
        <select id="netHw">
          <option value="">All Hardware</option>
          <option value="cpu">cpu (0 GPU)</option>
          <option value="gpu_8gb">gpu_8gb</option>
          <option value="gpu_24gb">gpu_24gb</option>
        </select>
        <select id="netType">
          <option value="">All Types (T1–T6)</option>
          <option value="T1_lit_audit">T1_lit_audit</option>
          <option value="T2_sra_contam">T2_sra_contam</option>
          <option value="T3_dnds_phylo">T3_dnds_phylo</option>
          <option value="T4_boltz2_fold">T4_boltz2_fold</option>
          <option value="T5_via_decoy">T5_via_decoy</option>
          <option value="T6_ala_md">T6_ala_md</option>
        </select>
        <select id="netTrack">
          <option value="">All Tracks</option>
        </select>
        <select id="netStatus">
          <option value="">All Statuses</option>
          <option value="OPEN">OPEN</option>
          <option value="SUBMITTED">SUBMITTED</option>
          <option value="VERIFIED">VERIFIED</option>
          <option value="DISPUTED">DISPUTED</option>
        </select>
        <label><input type="checkbox" id="netReadyOnly" /> <span id="lblReadyOnly">Data-ready</span></label>
      </div>
      <p class="desc" id="bountyMeta" style="margin-top:-4px;margin-bottom:8px"></p>
      <div id="netTasks"></div>
    </div>
  </section>
</main>

<!-- TASK / MCP DRAWER -->
<div class="backdrop" id="drawerBackdrop" role="dialog" aria-modal="true" aria-labelledby="drawerTitle">
  <div class="drawer" id="drawerContent"></div>
</div>

<div id="toast" role="status" aria-live="polite"></div>

<footer>
  <span id="footerLeft">CONJECTURE LAB · Apache-2.0 Code · CC-BY-4.0 Data &amp; Receipts</span>
  <span id="footerRight">Zero-CDN single-file HTML5</span>
</footer>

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
const pct = p => (Number(p || 0) * 100).toFixed(1) + "%";
const ORG = DATA.org || {name: "LBD", display_name: "LBD Research", tagline: "Literature-Based & Biological Discovery", repo_slug: "LBD-Literature-Based-Discovery/conjecture-lab"};
const REPO_SLUG = ORG.repo_slug || "LBD-Literature-Based-Discovery/conjecture-lab";
const REPO_URL = "https://github.com/" + REPO_SLUG;
const CODESPACES_URL = "https://codespaces.new/" + REPO_SLUG;
const COLAB_URL = `https://colab.research.google.com/github/${REPO_SLUG}/blob/main/notebooks/conjecture_lab_quickstart.ipynb`;
const JOIN_URL = `${REPO_URL}/issues/new?template=join_org.md`;
const PAGES_BASE = `https://lbd-literature-based-discovery.github.io/conjecture-lab/`;

const I18N = {
  en: {
    tabs: {
      overview: "Overview", map: "Star Map", meta: "Meta-Clusters", bayes: "Bayesian Lab",
      scope: "Signal Scope", tribunal: "Tribunal", opp: "Opportunities", net: "Bounty Board"
    },
    joinLab: "Join Lab",
    heroEyebrow: "OPEN AI4SCIENCE · ZERO-INSTALL FRIENDLY · MCP READY",
    heroTitle: "270 Unsolved Biology Mysteries. Crack One in 10 Minutes.",
    heroLead: "Conjecture Lab turns static genome-gazing hypotheses into a verifiable, crowdsourced dry-lab workbench. Pick a CPU or 8 GB GPU micro-task, audit it with Bayesian evidence + red-team controls, and submit a SHA-256 receipt PR for co-authorship credit.",
    ctaBoard: "Explore Bounty Board",
    ctaCodespaces: "Open in Codespaces",
    ctaColab: "Run in Colab",
    ctaMcp: "Connect MCP Agent",
    ctaJoin: "Join LBD Research",
    s1n: "STEP 01", s1t: "Pick a 10-min task", s1d: "Filter 1,620 tasks by CPU, 8 GB GPU, or META-* cluster.",
    s2n: "STEP 02", s2t: "Run locally or in browser", s2d: "Offline CLI, Codespaces, Colab, or AI coding agent via MCP.",
    s3n: "STEP 03", s3t: "Open receipt PR → Credit", s3d: "CI checks SHA-256 & updates the 4-tier CRediT/ORCID ledger.",
    kConjs: "Conjectures", kUnclaimed: "Unclaimed Targets", kBlind: "Verified Blind Spots",
    kMeta: "Meta-Clusters", kReceipts: "Active Receipts", kOpenTasks: "Open Micro-Tasks",
    rampCpuTitle: "CPU-Only (0 GPU)", rampCpuDesc: "T1 Literature Audit, T3 BioProject/dN-dS & T5 VIA-align decoy check. 10–20 min on any laptop.",
    ramp8Title: "8 GB Local GPU", ramp8Desc: "T2 SRA read mapping & contamination/chimera check optimized for consumer GPUs.",
    ramp24Title: "24 GB+ Cloud GPU", ramp24Desc: "T4 Boltz-2/Chai-1 complex folding & T6 alanine-scan / 50 ns MD validation.",
    featuredTitle: "Featured Science & Unclaimed Discoveries",
    featuredDesc: "Verified & submitted SUPPORT receipts shown honestly alongside top unclaimed targets ranked by BioProjects and cross-section resonance.",
    browseAll: "Browse all 270 →",
    receiptsTitle: "Live Receipt Explorer",
    receiptsDesc: "All receipts currently in network/receipts/ — clearly distinguishing SUBMITTED (needs independent replication for 0.8× points) from doubly VERIFIED.",
    openBoard: "Open Bounty Board →",
    copied: "Copied to clipboard!",
    copyFail: "Copy failed — please select manually.",
    searchMap: "Search ID / title / species...",
    crossOnly: "Cross-section", blindOnly: "Blind spots", minSurprise: "Min surprise", hideIso: "Hide isolated",
    inspectorEmpty: "Click any node on the star map to inspect its claim summary, lab claim status, linked receipts, cross-section neighbors, and 1-click CLI/share actions.",
    metaTitle: "Hidden Puzzles: Cross-Section Meta-Conjectures",
    metaDesc: "Automatically stitched candidate super-systems spanning multiple sections via shared rare organisms, BioProjects, or complementary molecular bridges.",
    auditLabel: "Audit record:", sigLabel: "Signal sample:", runsTitle: "Discovery Funnel Runs", leadStatus: "Status:",
    oppDistTitle: "Lab Claim Status Distribution", oppOrgsTitle: "Top Claiming Institutions", oppTableTitle: "Grant & Discovery Opportunity Board",
    oppStaleHint: "Run <code>conjecture-lab catalog sync-details</code> to cache all 270 page.json records for exact claim statuses and BioProject counts.",
    netProgTitle: "Network Progress (GitHub-Native Micro-Tasks)",
    netProgDesc: "Every merged SHA-256 receipt PR triggers CI verification and updates the attribution ledger, CONTRIBUTORS.md, and CITATION.cff. Initial <b>1.0×</b> · Independent replication <b>0.8×</b> · Valid dispute <b>2.0×</b>.",
    netBoardTitle: "Contributor Leaderboard (4-Tier Ladder)",
    netTracksTitle: "Team Tracks (META-01..12)",
    netTracksDesc: "Click any track card to filter the Bounty Board below, or apply as a Tier 3 Track Lead on GitHub.",
    bountyTitle: "Interactive Micro-Task Bounty Board",
    readyOnly: "Data-ready",
    clearTrack: "Clear Track Filter",
    openSrc: "Official Source →",
    inspectMap: "Star Map",
    viewTasks: "Micro-Tasks",
    replicate: "Replicate (0.8×)",
    claimTask: "Claim / Open Task",
    shareLink: "Share Deep-Link",
    copyCli: "Copy CLI",
    copyMcp: "Copy MCP Prompt",
    claimIssue: "Open Claim Issue",
    noReceipts: "No receipts submitted yet. Run a CPU task in 10 minutes to appear first on the ledger!",
    submittedNote: "SUBMITTED · awaiting replication",
    verifiedNote: "VERIFIED (doubly confirmed)",
    nonInformative: "SKIP / Needs input",
    snapshotBadge: "Snapshot fallback active (cached 270/270)"
  },
  zh: {
    tabs: {
      overview: "总览与回执", map: "共振星图", meta: "隐藏拼图", bayes: "贝叶斯证伪舱",
      scope: "信号示波器", tribunal: "发现漏斗", opp: "机会地图", net: "赏金板与网络"
    },
    joinLab: "加入实验室",
    heroEyebrow: "开放 AI4Science · 零安装入口 · 原生支持 MCP",
    heroTitle: "270 个未解生命科学猜想，10 分钟即可攻克一个。",
    heroLead: "Conjecture Lab 把静态猜想列表升级为可验证、众包协作的干实验研究舱。挑一个 CPU 或 8 GB 显卡微任务，用贝叶斯证据账本 + 红队阴性对照核验，提交带 SHA-256 的回执 PR 即可写入共同署名账本。",
    ctaBoard: "浏览赏金任务板",
    ctaCodespaces: "Codespaces 一键打开",
    ctaColab: "Colab 在线运行",
    ctaMcp: "接入 MCP 智能体",
    ctaJoin: "加入 LBD Research",
    s1n: "第 1 步", s1t: "挑选 10 分钟微任务", s1d: "按 CPU / 8 GB GPU / META-* 专题筛选 1,620 个任务。",
    s2n: "第 2 步", s2t: "本地或云端运行", s2d: "支持离线 CLI、Codespaces、Colab 或 MCP 编程智能体。",
    s3n: "第 3 步", s3t: "提交回执 PR → 获署名", s3d: "CI 自动校验 SHA-256 并更新 4 级 CRediT/ORCID 账本。",
    kConjs: "官方猜想节点", kUnclaimed: "无人区靶子", kBlind: "铁证盲区边",
    kMeta: "隐藏拼图簇", kReceipts: "已提交回执", kOpenTasks: "待认领微任务",
    rampCpuTitle: "纯 CPU（无需显卡）", rampCpuDesc: "T1 文献核查、T3 跨 BioProject/dN-dS、T5 VIA-align 反向骨架对照。普通笔记本 10–20 分钟。",
    ramp8Title: "8 GB 本地显卡", ramp8Desc: "T2 原始 SRA reads 回帖与污染/嵌合核验，针对消费级显卡优化。",
    ramp24Title: "24 GB+ 云端 GPU", ramp24Desc: "T4 Boltz-2/Chai-1 复合物折叠与 T6 丙氨酸突变 / 50 ns MD 验证。",
    featuredTitle: "精选科学发现与无人区高价值靶子",
    featuredDesc: "如实区分已提交（SUBMITTED）与已双重验证（VERIFIED）回执，并列展示按 BioProject 与跨分区共振排序的无人区优先靶子。",
    browseAll: "查看全部 270 条 →",
    receiptsTitle: "实时回执浏览器",
    receiptsDesc: "来自 network/receipts/ 的全部回执——严格区分待复现（SUBMITTED，独立复现得 0.8× 分）与双重验证（VERIFIED）。",
    openBoard: "打开赏金板 →",
    copied: "已复制到剪贴板！",
    copyFail: "复制失败，请手动选中复制。",
    searchMap: "搜索 ID / 标题 / 物种...",
    crossOnly: "仅跨分区", blindOnly: "仅盲区边", minSurprise: "最小惊喜分", hideIso: "隐藏孤立点",
    inspectorEmpty: "点击左侧任意节点查看猜想摘要、官方认领状态、关联回执、跨分区共振邻居，并可一键复制 CLI 或分享直链。",
    metaTitle: "隐藏拼图：跨分区 Meta-Conjectures",
    metaDesc: "将跨不同分区、但共享稀有物种/BioProject 或互补分子机制桥的高惊喜盲区边自动聚合成候选超级系统。",
    auditLabel: "选择审计记录：", sigLabel: "选择信号样本：", runsTitle: "发现轮次漏斗", leadStatus: "状态筛选：",
    oppDistTitle: "认领状态分布", oppOrgsTitle: "已认领机构排行", oppTableTitle: "Grant 与发现机会榜",
    oppStaleHint: "运行 <code>conjecture-lab catalog sync-details</code> 缓存全量 270 条详情，精确区分无人区与已认领猜想。",
    netProgTitle: "全网进度（GitHub-Native 微任务）",
    netProgDesc: "每合并 1 个带 SHA-256 的回执 PR，CI 自动验票并更新积分账本与 <code>CONTRIBUTORS.md</code> / <code>CITATION.cff</code>。首发 <b>1.0×</b> · 独立复现 <b>0.8×</b> · 有效打假 <b>2.0×</b>。",
    netBoardTitle: "贡献者排行榜（4 级署名阶梯）",
    netTracksTitle: "META 拼图抱团赛道（Track）",
    netTracksDesc: "点击任意赛道卡片筛选下方赏金板，或在 GitHub 申请成为 Tier 3 Track Lead。",
    bountyTitle: "交互式微任务赏金板",
    readyOnly: "仅数据就绪",
    clearTrack: "清除赛道筛选",
    openSrc: "官方原文 →",
    inspectMap: "星图查看",
    viewTasks: "相关微任务",
    replicate: "独立复现 (0.8×)",
    claimTask: "查看 / 认领",
    shareLink: "复制直链",
    copyCli: "复制 CLI",
    copyMcp: "复制 MCP 提示",
    claimIssue: "GitHub 认领 Issue",
    noReceipts: "暂无已提交回执——完成 1 个 10 分钟 CPU 任务即可成为首位上榜贡献者！",
    submittedNote: "SUBMITTED · 待独立复现",
    verifiedNote: "VERIFIED · 已双重验证",
    nonInformative: "SKIP · 需补充数据",
    snapshotBadge: "已启用快照回退（270/270 缓存）"
  }
};

let LANG = "en";
try {
  const saved = localStorage.getItem("conjecture_lab_lang");
  if (saved === "zh" || saved === "en") LANG = saved;
} catch (_) {}
const t = key => (I18N[LANG] && I18N[LANG][key]) || I18N.en[key] || key;

// Toast + clipboard helper with execCommand fallback
let toastTimer = null;
function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), 2200);
}
function copyText(text, customMsg) {
  const done = () => showToast(customMsg || t("copied"));
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
  } else {
    fallbackCopy(text, done);
  }
}
function fallbackCopy(text, onOk) {
  try {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed"; ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    if (ok) onOk(); else showToast(t("copyFail"));
  } catch (_) {
    showToast(t("copyFail"));
  }
}

// Data aliases
const graph = DATA.graph || {nodes:[], edges:[], meta_conjectures:[], stats:{}};
const st = graph.stats || {};
const opp = DATA.opportunity || {stats:{}, entries:[]};
const ost = opp.stats || {};
const net = DATA.network || {ledger:{}, board_tasks:[], top_tasks:[], receipts:[], task_summary:{}};
const nl = net.ledger || {};
const nst = nl.stats || {};
const receipts = net.receipts || [];
const boardTasks = (net.board_tasks && net.board_tasks.length) ? net.board_tasks : (net.top_tasks || []);
const taskSummary = net.task_summary || {};
const taskById = Object.fromEntries(boardTasks.map(tk => [tk.task_id, tk]));
const receiptsByConj = {};
const receiptsByTask = {};
receipts.forEach(r => {
  (receiptsByConj[String(r.conjecture_id)] ||= []).push(r);
  (receiptsByTask[r.task_id] ||= []).push(r);
});
const oppById = Object.fromEntries((opp.entries || []).map(e => [String(e.id), e]));
const auditsByConj = {};
(DATA.audits || []).forEach(a => {
  const cid = String(a.target_id || "").replace(/^conj_/, "");
  if (cid && !auditsByConj[cid]) auditsByConj[cid] = a;
});

const nodes = (graph.nodes || []).map(n => ({...n}));
const edges = graph.edges || [];
const nodeById = Object.fromEntries(nodes.map(n => [String(n.id), n]));
const sections = [...new Set(nodes.map(n => n.section))].sort();
let hovered = null, selected = null, activeTaskId = null;

// Header static links
document.getElementById("brandTitle").textContent = `${ORG.name || "LBD"} · CONJECTURE LAB OBSERVATORY`;
document.getElementById("hdrGithub").href = REPO_URL;
document.getElementById("hdrJoin").href = JOIN_URL;
document.getElementById("brandHome").onclick = () => activateTab("overview", true);
document.getElementById("brandHome").onkeydown = e => { if (e.key === "Enter" || e.key === " ") activateTab("overview", true); };

function updateSubtitle() {
  const srcNote = DATA.data_source === "snapshot_fallback" ? ` · ${t("snapshotBadge")}` : "";
  document.getElementById("subtitle").innerHTML =
    `${esc(ORG.tagline || "Literature-Based & Biological Discovery")} · ${st.n_nodes || nodes.length} CONJECTURES${esc(srcNote)}`;
}

// Hash routing (#tab=map&conj=284, #tab=map&id=284, #tab=net&task=..., #tab=meta&meta=META-06)
function activateTab(tabName, updateHash, extraParams) {
  const target = document.getElementById("tab-" + tabName);
  if (!target) return;
  document.querySelectorAll("#tabs button").forEach(b => {
    const on = b.dataset.tab === tabName;
    b.classList.toggle("active", on);
    b.setAttribute("aria-selected", on ? "true" : "false");
  });
  document.querySelectorAll(".tab").forEach(el => el.classList.toggle("active", el.id === "tab-" + tabName));
  if (tabName === "map") {
    requestAnimationFrame(() => { resizeCanvas(); drawMap(); });
  }
  if (updateHash) {
    const params = new URLSearchParams();
    params.set("tab", tabName);
    if (tabName === "map" && selected) params.set("conj", selected.id);
    if (tabName === "net" && activeTaskId) params.set("task", activeTaskId);
    if (extraParams) Object.entries(extraParams).forEach(([k,v]) => v ? params.set(k, v) : params.delete(k));
    history.replaceState(null, "", "#" + params.toString());
  }
}
document.querySelectorAll("#tabs button").forEach(btn => {
  btn.onclick = () => { activeTaskId = null; activateTab(btn.dataset.tab, true); };
});

// ================= OVERVIEW & RECEIPTS =================
function renderOverview() {
  document.getElementById("heroBox").innerHTML = `
    <div class="eyebrow">${esc(t("heroEyebrow"))}</div>
    <h2>${esc(t("heroTitle"))}</h2>
    <p class="lead">${esc(t("heroLead"))}</p>
    <div class="cta-row">
      <button type="button" class="btn primary" id="ctaBoardBtn">${esc(t("ctaBoard"))}</button>
      <a class="btn ok" href="${esc(CODESPACES_URL)}" target="_blank" rel="noopener">${esc(t("ctaCodespaces"))}</a>
      <a class="btn acc" href="${esc(COLAB_URL)}" target="_blank" rel="noopener">${esc(t("ctaColab"))}</a>
      <button type="button" class="btn pur" id="ctaMcpBtn">${esc(t("ctaMcp"))}</button>
      <a class="btn" href="${esc(JOIN_URL)}" target="_blank" rel="noopener">${esc(t("ctaJoin"))}</a>
    </div>
    <div class="steps-strip">
      <div class="step-box"><div class="num">${esc(t("s1n"))}</div><div class="st">${esc(t("s1t"))}</div><div class="sd">${esc(t("s1d"))}</div></div>
      <div class="step-box"><div class="num">${esc(t("s2n"))}</div><div class="st">${esc(t("s2t"))}</div><div class="sd">${esc(t("s2d"))}</div></div>
      <div class="step-box"><div class="num">${esc(t("s3n"))}</div><div class="st">${esc(t("s3t"))}</div><div class="sd">${esc(t("s3d"))}</div></div>
    </div>`;
  document.getElementById("ctaBoardBtn").onclick = () => activateTab("net", true);
  document.getElementById("ctaMcpBtn").onclick = openMcpDrawer;

  const totalOpen = nst.open ?? taskSummary.by_status?.OPEN ?? 0;
  const kpiItems = [
    [t("kConjs"), st.n_nodes || nodes.length, `${st.n_cached_details || ost.cached || 0} cached`],
    [t("kUnclaimed"), ost.unclaimed ?? nodes.filter(n => n.outcome_status === "UNCLAIMED").length, `${ost.claimed || 0} claimed · ${ost.confirmed || 0} confirmed`],
    [t("kBlind"), st.n_verified_blind_spot_edges ?? st.n_blind_spot_edges ?? 0, `${st.n_cross_section_edges || 0} cross-section`],
    [t("kMeta"), (graph.meta_conjectures || []).length, "META clusters"],
    [t("kReceipts"), receipts.length, `${receipts.filter(r => r.verdict === "SUPPORT").length} SUPPORT · ${nst.verified || 0} verified`],
    [t("kOpenTasks"), totalOpen, `${taskSummary.ready_open_cpu || 0} CPU ready`],
  ];
  document.getElementById("kpis").innerHTML = kpiItems.map(([k,v,sub]) =>
    `<div class="kpi"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div><div class="sub">${esc(sub)}</div></div>`
  ).join("");

  // Hardware entry ramps
  const bh = taskSummary.by_hardware || {};
  const ramps = [
    {hw:"cpu", cls:"ok", icon:"💻", title:t("rampCpuTitle"), desc:t("rampCpuDesc"), open:bh.cpu?.open ?? boardTasks.filter(x => x.hardware==="cpu" && x.status==="OPEN").length},
    {hw:"gpu_8gb", cls:"acc", icon:"⚡", title:t("ramp8Title"), desc:t("ramp8Desc"), open:bh.gpu_8gb?.open ?? boardTasks.filter(x => x.hardware==="gpu_8gb" && x.status==="OPEN").length},
    {hw:"gpu_24gb", cls:"pur", icon:"🚀", title:t("ramp24Title"), desc:t("ramp24Desc"), open:bh.gpu_24gb?.open ?? boardTasks.filter(x => x.hardware==="gpu_24gb" && x.status==="OPEN").length},
  ];
  document.getElementById("entryRamps").innerHTML = ramps.map(r => `
    <button type="button" class="ramp-card" data-jump-hw="${esc(r.hw)}">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px">
        <span style="font-weight:700;font-size:13.5px">${r.icon} ${esc(r.title)}</span>
        <span class="pill ${r.cls}">${r.open} OPEN</span>
      </div>
      <div class="desc" style="margin:0;font-size:11.5px">${esc(r.desc)}</div>
    </button>
  `).join("");
  document.querySelectorAll("[data-jump-hw]").forEach(btn => {
    btn.onclick = () => {
      document.getElementById("netHw").value = btn.dataset.jumpHw;
      document.getElementById("netTrack").value = "";
      document.getElementById("netStatus").value = "OPEN";
      renderNetTasks();
      activateTab("net", true);
    };
  });

  // Featured Science Showcase
  document.getElementById("featuredHeading").textContent = t("featuredTitle");
  document.getElementById("featuredDesc").textContent = t("featuredDesc");
  document.getElementById("jumpOppFromOverview").textContent = t("browseAll");
  document.getElementById("jumpOppFromOverview").onclick = () => activateTab("opp", true);
  document.getElementById("receiptsHeading").textContent = t("receiptsTitle");
  document.getElementById("receiptsDesc").textContent = t("receiptsDesc");
  document.getElementById("jumpBoardFromReceipts").textContent = t("openBoard");
  document.getElementById("jumpBoardFromReceipts").onclick = () => activateTab("net", true);

  const featuredIds = (DATA.featured_ids && DATA.featured_ids.length)
    ? DATA.featured_ids
    : [
        ...receipts.filter(r => r.verdict === "SUPPORT").map(r => String(r.conjecture_id)),
        ...(opp.entries || []).filter(e => e.outcome_status === "UNCLAIMED").slice(0, 6).map(e => String(e.id)),
      ].filter((v, i, a) => a.indexOf(v) === i).slice(0, 8);

  const fCards = featuredIds.map(id => {
    const n = nodeById[String(id)];
    const oe = oppById[String(id)] || {};
    const recs = receiptsByConj[String(id)] || [];
    const sup = recs.find(r => r.verdict === "SUPPORT");
    const aud = auditsByConj[String(id)];
    const title = n?.title || oe.title || sup?.title || `Conjecture #${id}`;
    const section = n?.section || oe.section || sup?.section || "";
    const bp = oe.bioproject_count || sup?.metrics?.independent_projects || 0;
    const srr = oe.srr_count || 0;
    const oppScore = oe.opportunity_score || sup?.opportunity_score || 0;
    const status = oe.outcome_status || n?.outcome_status || "UNCLAIMED";
    const postTxt = aud?.bayesian ? `Bayes ${pct(aud.bayesian.prior)} → ${pct(aud.bayesian.posterior)}` : "";
    const recBadge = sup
      ? `<span class="pill ${sup.status === "VERIFIED" ? "ok" : "warn"}">${esc(sup.status)} · ${esc(sup.verdict)}</span>`
      : `<span class="pill ${status === "UNCLAIMED" ? "ok" : "acc"}">${esc(status)}</span>`;
    const primaryTask = sup ? taskById[sup.task_id] : boardTasks.find(x => String(x.conjecture_id) === String(id));
    return `<div class="card featured-card">
      <div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px">
          <span>
            <span class="pill acc">#${esc(id)}</span>
            ${section ? `<span class="pill" style="color:${secColor(section)};border-color:${secColor(section)}">${esc(section)}</span>` : ""}
          </span>
          ${recBadge}
        </div>
        <h3 style="margin:4px 0 6px;line-height:1.38;font-size:13.5px">${esc(title)}</h3>
        <div style="display:flex;flex-wrap:wrap;gap:2px;margin-top:4px">
          ${oppScore ? `<span class="pill pur">Score ${Number(oppScore).toFixed(1)}</span>` : ""}
          ${bp ? `<span class="pill ok">${bp} BioProjects</span>` : ""}
          ${srr ? `<span class="pill">${srr} SRR</span>` : ""}
          ${postTxt ? `<span class="pill acc">${esc(postTxt)}</span>` : ""}
        </div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px">
        <button type="button" class="btn sm" data-goto-map="${esc(id)}">${esc(t("inspectMap"))}</button>
        ${primaryTask
          ? `<button type="button" class="btn sm ${sup ? "ok" : "acc"}" data-open-task="${esc(primaryTask.task_id)}">${esc(sup ? t("replicate") : t("claimTask"))}</button>`
          : `<button type="button" class="btn sm acc" data-filter-conj="${esc(id)}">${esc(t("viewTasks"))}</button>`}
      </div>
    </div>`;
  }).join("");
  document.getElementById("featuredGrid").innerHTML = fCards || `<div class="empty">${esc(t("noReceipts"))}</div>`;

  // Live Receipt Explorer table
  document.getElementById("receiptsTableOverview").innerHTML = receipts.length ? `
    <div class="table-wrap"><table>
      <thead><tr><th>Task</th><th>Status / Verdict</th><th>Evidence</th><th>Contributor</th><th>Track</th><th>Action</th></tr></thead>
      <tbody>${receipts.map(r => {
        const vCls = r.verdict === "SUPPORT" && r.informative ? "ok" : (r.verdict === "REFUTE" ? "bad" : "warn");
        const stCls = r.status === "VERIFIED" ? "ok" : (r.status === "DISPUTED" ? "bad" : "acc");
        const mParts = [];
        if (r.metrics?.independent_projects !== undefined) mParts.push(`PRJ=${r.metrics.independent_projects}`);
        if (r.metrics?.dN_dS !== undefined && r.metrics?.dN_dS !== null) mParts.push(`dN/dS=${r.metrics.dN_dS}`);
        if (r.metrics?.strict_hits !== undefined) mParts.push(`hits=${r.metrics.strict_hits}`);
        if (r.metrics?.iptm !== undefined) mParts.push(`ipTM=${r.metrics.iptm}`);
        const badgeExtra = !r.informative ? `<span class="pill bad">${esc(t("nonInformative"))}</span>` : "";
        return `<tr class="clickable" data-open-task="${esc(r.task_id)}">
          <td>
            <div class="mono" style="font-size:11px;font-weight:600">${esc(r.task_id)}</div>
            <div class="desc" style="margin:2px 0 0;font-size:11.5px">${esc((r.title || "").slice(0, 68))}</div>
          </td>
          <td>
            <span class="pill ${stCls}">${esc(r.status)}</span>
            <span class="pill ${vCls}">${esc(r.verdict)}</span>
            ${badgeExtra}
          </td>
          <td class="mono" style="font-size:11px">
            ${mParts.length ? esc(mParts.join(" · ")) : "—"}
            ${r.notes ? `<div class="desc" style="margin:2px 0 0;font-size:10.5px;max-width:260px">${esc(r.notes.slice(0, 90))}</div>` : ""}
          </td>
          <td class="mono" style="font-size:11px">
            <a href="https://github.com/${esc(r.contributor)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">@${esc(r.contributor)}</a>
            <div style="font-size:10px;color:var(--muted)">${esc((r.created_at || "").slice(0, 10))}</div>
          </td>
          <td class="mono" style="font-size:11px">${esc(r.meta_cluster || "—")}</td>
          <td><button type="button" class="btn sm ok" data-open-task="${esc(r.task_id)}" onclick="event.stopPropagation();openTaskDrawer('${esc(r.task_id)}')">${esc(t("replicate"))}</button></td>
        </tr>`;
      }).join("")}</tbody>
    </table></div>` : `<div class="empty">${esc(t("noReceipts"))}</div>`;

  bindDynamicActions(document.getElementById("tab-overview"));
}

// ================= TAB 2: STAR MAP =================
document.getElementById("legend").innerHTML = sections.map(s =>
  `<span><i style="background:${secColor(s)}"></i>${esc(s)}</span>`
).join("");

// Auto-scale min surprise slider from actual edges!
const edgeScores = edges.map(e => Number(e.surprise_score || 0)).filter(v => !Number.isNaN(v));
const minSliderEl = document.getElementById("fMin");
if (edgeScores.length) {
  const eMin = Math.floor(Math.min(...edgeScores) * 50) / 50;
  const eMax = Math.ceil(Math.max(...edgeScores) * 50) / 50;
  minSliderEl.min = String(eMin);
  minSliderEl.max = String(Math.max(eMin + 0.1, eMax));
  minSliderEl.step = "0.02";
  minSliderEl.value = String(eMin);
  document.getElementById("fMinVal").textContent = eMin.toFixed(2);
}

function layoutNodes(w, h) {
  const cx = w / 2, cy = h / 2, R = Math.min(w, h) * 0.34;
  const groups = {};
  nodes.forEach(n => (groups[n.section] ||= []).push(n));
  sections.forEach((sec, si) => {
    const ang = (si / Math.max(1, sections.length)) * Math.PI * 2 - Math.PI / 2;
    const gx = cx + Math.cos(ang) * R;
    const gy = cy + Math.sin(ang) * R;
    const arr = groups[sec] || [];
    arr.sort((a,b) => (b.degree || 0) - (a.degree || 0));
    arr.forEach((n, i) => {
      const rr = 14 + Math.sqrt(i) * 14.2;
      const a2 = i * 2.399963 + si * 0.7;
      n.x = gx + Math.cos(a2) * rr;
      n.y = gy + Math.sin(a2) * rr;
      n.r = 3.2 + Math.min(6.8, Math.sqrt(n.degree || 0) * 1.9);
    });
  });
}

const canvas = document.getElementById("starCanvas");
const ctx = canvas.getContext("2d");
const tooltipEl = document.getElementById("mapTooltip");
let viewZoom = 1, viewPanX = 0, viewPanY = 0, isDragging = false, dragMoved = false, dragStartX = 0, dragStartY = 0, panStartX = 0, panStartY = 0;

function toWorld(sx, sy) {
  const w = canvas.clientWidth, h = canvas.clientHeight;
  return {
    x: (sx - w / 2 - viewPanX) / viewZoom + w / 2,
    y: (sy - h / 2 - viewPanY) / viewZoom + h / 2
  };
}
function resizeCanvas() {
  const wrap = canvas.parentElement;
  const rect = wrap.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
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
  if (!w || !h) return;
  ctx.clearRect(0, 0, w, h);
  ctx.save();
  ctx.translate(w / 2 + viewPanX, h / 2 + viewPanY);
  ctx.scale(viewZoom, viewZoom);
  ctx.translate(-w / 2, -h / 2);

  const q = document.getElementById("qSearch").value.trim().toLowerCase();
  const hideIso = document.getElementById("fConnectedOnly").checked;
  const ae = activeEdges();
  const conn = new Set();
  ae.forEach(e => { conn.add(String(e.source)); conn.add(String(e.target)); });
  const focus = selected || hovered;

  // Draw edges
  ae.forEach(e => {
    const a = nodeById[String(e.source)], b = nodeById[String(e.target)];
    if (!a || !b) return;
    const isHit = focus && (String(e.source) === String(focus.id) || String(e.target) === String(focus.id));
    ctx.beginPath();
    const mx = (a.x + b.x) / 2 + (w/2 - (a.x+b.x)/2) * 0.16;
    const my = (a.y + b.y) / 2 + (h/2 - (a.y+b.y)/2) * 0.16;
    ctx.moveTo(a.x, a.y);
    ctx.quadraticCurveTo(mx, my, b.x, b.y);
    if (isHit) {
      ctx.strokeStyle = e.cross_section ? "rgba(56,189,248,0.9)" : "rgba(167,139,250,0.85)";
      ctx.lineWidth = (1.8 + Math.min(2, e.surprise_score)) / Math.sqrt(viewZoom);
    } else if (focus) {
      ctx.strokeStyle = "rgba(148,163,184,0.05)";
      ctx.lineWidth = 0.7 / Math.sqrt(viewZoom);
    } else {
      ctx.strokeStyle = e.cross_section ? "rgba(56,189,248,0.20)" : "rgba(148,163,184,0.10)";
      ctx.lineWidth = 0.9 / Math.sqrt(viewZoom);
    }
    ctx.stroke();
  });

  // Draw nodes
  nodes.forEach(n => {
    const nid = String(n.id);
    if (hideIso && !conn.has(nid) && (!focus || String(focus.id) !== nid)) return;
    const match = !q || nid === q || (n.title + " " + (n.summary || "") + " " + n.section).toLowerCase().includes(q);
    const isFocus = focus && String(focus.id) === nid;
    const isNbr = focus && ae.some(e => (String(e.source) === String(focus.id) && String(e.target) === nid) || (String(e.target) === String(focus.id) && String(e.source) === nid));
    const hasRec = Boolean(receiptsByConj[nid]?.length);
    ctx.beginPath();
    ctx.arc(n.x, n.y, (isFocus ? n.r + 3 : n.r) / Math.pow(viewZoom, 0.25), 0, Math.PI * 2);
    ctx.fillStyle = secColor(n.section);
    ctx.globalAlpha = !match ? 0.11 : (focus && !isFocus && !isNbr ? 0.24 : 0.94);
    ctx.fill();
    if (hasRec || isFocus || isNbr || (q && match)) {
      ctx.strokeStyle = hasRec ? "#34d399" : "#ffffff";
      ctx.lineWidth = (isFocus ? 2.2 : (hasRec ? 1.8 : 1)) / Math.sqrt(viewZoom);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    if (isFocus) {
      ctx.font = `600 ${Math.max(10, 11 / Math.sqrt(viewZoom))}px monospace`;
      ctx.fillStyle = "#fff";
      ctx.fillText("#" + n.id, n.x + n.r + 6, n.y + 4);
    }
  });
  ctx.restore();
}

function findNode(ev) {
  const rect = canvas.getBoundingClientRect();
  const pt = toWorld(ev.clientX - rect.left, ev.clientY - rect.top);
  let best = null, bd = 14 / viewZoom;
  for (const n of nodes) {
    const d = Math.hypot(n.x - pt.x, n.y - pt.y);
    if (d < Math.max(n.r + 4, 9 / viewZoom) && d < bd) { bd = d; best = n; }
  }
  return best;
}

function renderInspector(n) {
  const box = document.getElementById("inspector");
  if (!n) {
    box.innerHTML = `<h2>${esc(t("tabs").map)}</h2><p class="desc">${esc(t("inspectorEmpty"))}</p>`;
    return;
  }
  const nid = String(n.id);
  const oe = oppById[nid] || {};
  const status = n.outcome_status || oe.outcome_status || "";
  const orgName = n.outcome_org || oe.outcome_org || "";
  const recs = receiptsByConj[nid] || [];
  const nbrs = edges.filter(e => String(e.source) === nid || String(e.target) === nid)
    .sort((a,b) => b.surprise_score - a.surprise_score).slice(0, 12);
  const cmd = `conjecture-lab audit run --id ${n.id}`;
  const shareUrl = `${PAGES_BASE}#tab=map&conj=${encodeURIComponent(nid)}`;
  const stCls = status === "UNCLAIMED" ? "ok" : (status === "CLAIMED" ? "warn" : (status === "CONFIRMED" ? "acc" : ""));

  box.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
      <span class="pill acc">#${esc(n.id)}</span>
      <span class="pill" style="color:${secColor(n.section)};border-color:${secColor(n.section)}">${esc(n.section)}</span>
      ${status ? `<span class="pill ${stCls}">${esc(status)}${orgName ? " · " + esc(orgName) : ""}</span>` : ""}
    </div>
    <h2 style="margin-top:8px;line-height:1.35">${esc(n.title)}</h2>
    ${n.outcome && !status ? `<div class="pill ok">${esc(n.outcome)}</div>` : ""}
    ${(oe.bioproject_count || oe.srr_count || oe.opportunity_score) ? `
      <div style="margin:6px 0">
        ${oe.opportunity_score ? `<span class="pill pur">Score ${Number(oe.opportunity_score).toFixed(1)}</span>` : ""}
        ${oe.bioproject_count ? `<span class="pill ok">${oe.bioproject_count} BioProjects</span>` : ""}
        ${oe.srr_count ? `<span class="pill">${oe.srr_count} SRR</span>` : ""}
      </div>` : ""}
    ${recs.length ? `<div style="margin:6px 0">${recs.map(r => `<span class="pill ${r.verdict === "SUPPORT" && r.informative ? "ok" : "warn"}">Receipt: ${esc(r.status)} · ${esc(r.verdict)}</span>`).join("")}</div>` : ""}
    <p class="desc">${esc(n.summary)}</p>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0">
      <a class="btn sm" href="${esc(n.url)}" target="_blank" rel="noopener">${esc(t("openSrc"))}</a>
      <button type="button" class="btn sm acc" data-filter-conj="${esc(nid)}">${esc(t("viewTasks"))}</button>
      <button type="button" class="btn sm" id="inspShareBtn">${esc(t("shareLink"))}</button>
    </div>
    <div class="cmd"><code>${esc(cmd)}</code><button type="button" id="inspCopyCmd">${esc(t("copyCli"))}</button></div>
    <h3>Resonance Neighbors (${nbrs.length})</h3>
    ${nbrs.length === 0 ? '<p class="desc">No edges above the current threshold — lower the Min surprise slider.</p>' : nbrs.map(e => {
      const oid = String(e.source) === nid ? String(e.target) : String(e.source);
      const o = nodeById[oid];
      if (!o) return "";
      const tags = [
        e.cross_section ? `<span class="pill acc">Cross</span>` : "",
        e.relation_status === "official_known"
          ? `<span class="pill">Known</span>`
          : (e.blind_spot_verified ? `<span class="pill ok">Verified Blind Spot</span>` : `<span class="pill">Blind Spot</span>`),
        ...(e.shared_accessions || []).slice(0, 2).map(x => `<span class="pill ok">${esc(x)}</span>`),
        ...(e.shared_entities || []).slice(0, 3).map(x => `<span class="pill">${esc(x)}</span>`),
        ...(e.bridges || []).map(x => `<span class="pill warn">Bridge:${esc(x)}</span>`),
      ].join("");
      return `<div class="edge-item" data-select-node="${esc(oid)}">
        <div style="display:flex;justify-content:space-between;font-size:12px;gap:8px">
          <b>#${esc(oid)} ${esc(o.short_title || o.title.slice(0, 38))}</b>
          <span class="mono" style="color:var(--accent)">${Number(e.surprise_score).toFixed(3)}</span>
        </div>
        <div style="margin-top:3px">${tags}</div>
      </div>`;
    }).join("")}
  `;
  document.getElementById("inspCopyCmd").onclick = () => copyText(cmd);
  document.getElementById("inspShareBtn").onclick = () => copyText(shareUrl);
  bindDynamicActions(box);
}

window.selectById = id => {
  const target = nodeById[String(id)] || null;
  selected = target;
  renderInspector(selected);
  drawMap();
  if (selected) {
    history.replaceState(null, "", `#tab=map&conj=${encodeURIComponent(selected.id)}`);
  }
};

// Pan & Zoom interactions
canvas.addEventListener("mousedown", ev => {
  isDragging = true; dragMoved = false;
  dragStartX = ev.clientX; dragStartY = ev.clientY;
  panStartX = viewPanX; panStartY = viewPanY;
});
window.addEventListener("mousemove", ev => {
  if (!isDragging) return;
  const dx = ev.clientX - dragStartX, dy = ev.clientY - dragStartY;
  if (Math.abs(dx) + Math.abs(dy) > 4) dragMoved = true;
  if (dragMoved) {
    viewPanX = panStartX + dx;
    viewPanY = panStartY + dy;
    drawMap();
  }
});
window.addEventListener("mouseup", () => { isDragging = false; });
canvas.addEventListener("mousemove", ev => {
  if (isDragging) { tooltipEl.style.display = "none"; return; }
  hovered = findNode(ev);
  canvas.style.cursor = hovered ? "pointer" : "grab";
  if (hovered) {
    const rect = canvas.parentElement.getBoundingClientRect();
    const x = Math.min(rect.width - 280, Math.max(8, ev.clientX - rect.left + 14));
    const y = Math.min(rect.height - 96, Math.max(8, ev.clientY - rect.top + 14));
    tooltipEl.style.left = x + "px";
    tooltipEl.style.top = y + "px";
    tooltipEl.style.display = "block";
    tooltipEl.innerHTML = `<div style="font-weight:700;color:#fff">#${esc(hovered.id)} · ${esc(hovered.section)}</div>
      <div style="color:#cbd5e1;margin-top:2px">${esc(hovered.short_title || hovered.title.slice(0, 72))}</div>
      <div class="mono" style="color:var(--accent);font-size:10px;margin-top:3px">deg ${hovered.degree || 0}${hovered.outcome_status ? " · " + esc(hovered.outcome_status) : ""}</div>`;
  } else {
    tooltipEl.style.display = "none";
  }
  drawMap();
});
canvas.addEventListener("mouseleave", () => { hovered = null; tooltipEl.style.display = "none"; drawMap(); });
canvas.addEventListener("click", ev => {
  if (dragMoved) return;
  const hit = findNode(ev);
  if (hit) selectById(hit.id);
});
canvas.addEventListener("wheel", ev => {
  ev.preventDefault();
  const factor = ev.deltaY < 0 ? 1.16 : 0.86;
  viewZoom = Math.min(5, Math.max(0.55, viewZoom * factor));
  drawMap();
}, {passive: false});
document.getElementById("zoomIn").onclick = () => { viewZoom = Math.min(5, viewZoom * 1.25); drawMap(); };
document.getElementById("zoomOut").onclick = () => { viewZoom = Math.max(0.55, viewZoom * 0.8); drawMap(); };
document.getElementById("zoomReset").onclick = () => { viewZoom = 1; viewPanX = 0; viewPanY = 0; drawMap(); };
["qSearch","fCross","fBlind","fConnectedOnly"].forEach(id => document.getElementById(id).oninput = drawMap);
minSliderEl.oninput = e => { document.getElementById("fMinVal").textContent = parseFloat(e.target.value).toFixed(2); drawMap(); };

// ================= TAB 3: META CONJECTURES =================
const metas = graph.meta_conjectures || [];
function renderMetas(highlightMeta) {
  document.getElementById("metaHeading").textContent = t("metaTitle");
  document.getElementById("metaDesc").textContent = t("metaDesc");
  const q = (document.getElementById("metaSearch").value || "").trim().toLowerCase();
  const rows = metas.filter(m => !q || JSON.stringify(m).toLowerCase().includes(q));
  document.getElementById("metaGrid").innerHTML = rows.length ? rows.map(m => {
    const issueUrl = `${REPO_URL}/issues/new?template=track_lead.md&title=${encodeURIComponent("[Track Lead] " + m.meta_id)}`;
    const hi = highlightMeta && highlightMeta.toUpperCase() === String(m.meta_id).toUpperCase();
    return `<div class="card" style="${hi ? "border-color:var(--accent);box-shadow:0 0 0 1px rgba(56,189,248,.4)" : ""}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
        <span class="pill acc">${esc(m.meta_id)}</span>
        <span class="mono" style="font-size:11.5px;color:var(--muted)">seed ${Number(m.seed_score || 0).toFixed(3)}</span>
      </div>
      <p class="desc" style="margin-top:8px">${esc(m.prompt_idea)}</p>
      <div style="margin:6px 0">${(m.sections || []).map(s => `<span class="pill" style="color:${secColor(s)};border-color:${secColor(s)}">${esc(s)}</span>`).join("")}</div>
      <ul style="padding-left:18px;margin:8px 0;font-size:12.5px;line-height:1.6">
        ${(m.members || []).map(mb => `<li><a href="#tab=map&conj=${encodeURIComponent(mb.id)}" data-goto-map="${esc(mb.id)}"><b>#${esc(mb.id)}</b></a> <span class="mono" style="font-size:10.5px;color:var(--muted)">[${esc(mb.section)}]</span> <a href="${esc(mb.url)}" target="_blank" rel="noopener">${esc(mb.title)}</a></li>`).join("")}
      </ul>
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px">
        <button type="button" class="btn sm acc" data-filter-track="${esc(m.meta_id)}">Filter Bounty Board →</button>
        <a class="btn sm" href="${esc(issueUrl)}" target="_blank" rel="noopener">Apply Track Lead →</a>
      </div>
    </div>`;
  }).join("") : '<div class="empty">No Meta-Conjectures match this filter.</div>';
  bindDynamicActions(document.getElementById("metaGrid"));
}
document.getElementById("metaSearch").oninput = () => renderMetas();

// ================= TAB 4: BAYESIAN LAB =================
const auditSel = document.getElementById("auditSelect");
let simState = {};
function bayesStep(p, lr) {
  const c = Math.max(1e-4, Math.min(1 - 1e-4, p));
  const o = (c / (1 - c)) * lr;
  return Math.max(1e-4, Math.min(1 - 1e-4, o / (1 + o)));
}
function renderAudit(a) {
  if (!a) return;
  const b = a.bayesian;
  document.getElementById("auditMeta").textContent = a.outcome_note ? `Status: ${a.outcome_note}` : "";
  if (!b) {
    document.getElementById("bayesBody").innerHTML = '<div class="empty">This legacy audit record lacks Bayesian metrics. Re-run the audit to inspect the waterfall.</div>';
    return;
  }
  const wf = b.waterfall || [];
  const W = 720, H = 220, pad = 38;
  const bw = Math.max(24, (W - pad * 2) / Math.max(1, wf.length) - 10);
  const svgBars = wf.map((w, i) => {
    const x = pad + i * ((W - pad * 2) / Math.max(1, wf.length)) + 5;
    const bh = Math.max(2, w.prob * (H - pad * 2));
    const y = H - pad - bh;
    const col = w.lr > 1.05 ? "#34d399" : (w.lr < 0.95 ? "#fb7185" : "#38bdf8");
    return `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="4" fill="${col}" fill-opacity="0.86"/>
      <text x="${x + bw/2}" y="${y - 5}" text-anchor="middle" fill="#e6edf7" font-size="10" font-family="monospace">${pct(w.prob)}</text>
      <text x="${x + bw/2}" y="${H - pad + 14}" text-anchor="middle" fill="#8fa3bf" font-size="10" font-family="monospace">${esc(w.step)}</text>`;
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
          <span class="pill">Entropy ${b.entropy_bits} bits</span>
        </div>
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#050912;border:1px solid var(--line);border-radius:8px">
          <line x1="${pad}" y1="${H - pad}" x2="${W - pad}" y2="${H - pad}" stroke="rgba(148,163,184,.3)"/>
          ${svgBars}
        </svg>
        <p class="desc" style="margin-top:8px">${esc(a.synthesis)}</p>
      </div>
      <div class="card">
        <h2>What-If Falsification Simulator (bits/$)</h2>
        <p class="desc">Toggle hypothetical outcomes (+ / −) to see how posterior probability and budget shift in real time:</p>
        <div class="kpis" style="grid-template-columns:1fr 1fr;margin:8px 0">
          <div class="kpi"><div class="k">Simulated Posterior</div><div class="v" style="color:${simP >= 0.7 ? "var(--ok)" : (simP <= 0.15 ? "var(--bad)" : "var(--accent)")}">${pct(simP)}</div></div>
          <div class="kpi"><div class="k">Cumulative Cost</div><div class="v">$${simCost.toFixed(0)}</div></div>
        </div>
        <div class="table-wrap"><table style="min-width:440px">
          <thead><tr><th>Action</th><th>Cost</th><th>EIG</th><th>Outcome</th></tr></thead>
          <tbody>
            ${(b.falsification_plan || []).map(s => {
              const cur = simState[s.action_id] || "";
              return `<tr>
                <td><b>${esc(s.name)}</b><div class="desc" style="margin:2px 0 0;font-size:11px">${esc(s.rationale)}</div></td>
                <td class="mono">$${Number(s.cost_usd).toFixed(0)}</td>
                <td class="mono">${Number(s.eig_bits).toFixed(3)}b</td>
                <td style="white-space:nowrap">
                  <button type="button" class="sim-btn ${cur === "pos" ? "on-pos" : ""}" data-sim-id="${esc(s.action_id)}" data-sim-val="pos">+</button>
                  <button type="button" class="sim-btn ${cur === "neg" ? "on-neg" : ""}" data-sim-id="${esc(s.action_id)}" data-sim-val="neg">−</button>
                </td>
              </tr>`;
            }).join("")}
          </tbody>
        </table></div>
      </div>
    </div>`;
  document.querySelectorAll("[data-sim-id]").forEach(btn => {
    btn.onclick = () => {
      const id = btn.dataset.simId, val = btn.dataset.simVal;
      simState[id] = simState[id] === val ? "" : val;
      renderAudit(DATA.audits[+auditSel.value]);
    };
  });
}
if (!(DATA.audits || []).length) {
  document.getElementById("bayesBody").innerHTML = '<div class="empty">No audit records available. Run <code>conjecture-lab audit run --id 22</code> and rebuild.</div>';
} else {
  auditSel.innerHTML = DATA.audits.map((a,i) => `<option value="${i}">${esc(a.run_id)} · ${esc(a.target_id)} (${esc(a.verdict)})</option>`).join("");
  auditSel.onchange = () => { simState = {}; renderAudit(DATA.audits[+auditSel.value]); };
  renderAudit(DATA.audits[0]);
}

// ================= TAB 5: SIGNAL SCOPE =================
const sigSel = document.getElementById("sigSelect");
function renderSignal(item) {
  if (!item) return;
  const sp = item.signal || {};
  const fft = sp.fft || {};
  const psnr = fft.period_snr || {};
  const keys = Object.keys(psnr);
  const maxS = Math.max(10, ...Object.values(psnr));
  const W = 620, H = 220, pad = 36;
  const bw = Math.max(18, (W - pad * 2) / Math.max(1, keys.length) - 8);
  const fftBars = keys.map((k, i) => {
    const v = psnr[k];
    const x = pad + i * ((W - pad * 2) / Math.max(1, keys.length)) + 4;
    const bh = (v / maxS) * (H - pad * 2);
    const y = H - pad - bh;
    const col = k === "3" ? "#34d399" : (v >= 6 ? "#fb7185" : "#38bdf8");
    return `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="3" fill="${col}"/>
      <text x="${x + bw/2}" y="${y - 4}" text-anchor="middle" fill="#e6edf7" font-size="9.5" font-family="monospace">${v}</text>
      <text x="${x + bw/2}" y="${H - pad + 14}" text-anchor="middle" fill="#8fa3bf" font-size="10" font-family="monospace">${k}bp</text>`;
  }).join("");

  const pts = (sp.compression_curve || {}).points || [];
  let curveSvg = '<p class="desc">Sequence too short for sliding-window compression curve.</p>';
  if (pts.length >= 2) {
    const ys = pts.map(p => p.self_ratio);
    const ymin = Math.min(...ys) * 0.95, ymax = Math.max(...ys) * 1.05 + 1e-4;
    const poly = pts.map((p,i) => {
      const x = pad + (i / (pts.length - 1)) * (W - pad * 2);
      const y = H - pad - ((p.self_ratio - ymin) / (ymax - ymin)) * (H - pad * 2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    }).join(" ");
    curveSvg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#050912;border:1px solid var(--line);border-radius:8px">
      <polyline fill="none" stroke="#a78bfa" stroke-width="2.2" points="${poly}"/>
      <text x="${pad}" y="18" fill="#8fa3bf" font-size="10" font-family="monospace">zlib self_ratio (lower = stronger repeat/structure) | ${ymin.toFixed(3)}..${ymax.toFixed(3)}</text>
    </svg>`;
  }
  const rt = item.redteam || {}, hrt = item.hotspot_redteam || {};
  const renderRt = (label, r) => r && r.real ? `
    <div style="margin-top:10px">
      <span class="pill ${r.passed ? "ok" : "bad"}">${esc(label)} ${r.passed ? "PASS" : "FAIL"}</span>
      <span class="pill">real ${r.real.composite}</span>
      <span class="pill">Markov ${r.markov_mean}±${r.markov_std}</span>
      <span class="pill">chimera ${r.chimera_score}</span>
      <span class="pill">z=${r.z_margin} / p≈${r.empirical_p}</span>
      <p class="desc">${esc(r.summary)}</p>
    </div>` : "";

  document.getElementById("scopeBody").innerHTML = `
    <div class="two-col">
      <div class="card">
        <h2>Voss FFT Periodicity Power Spectrum (SNR)</h2>
        <p class="desc">Green = canonical 3-bp coding period; red = significant non-triplet spike (candidate 5/8/16-bp codon, repeat array, or overlapping frame).</p>
        <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;background:#050912;border:1px solid var(--line);border-radius:8px">${fftBars}</svg>
        <div style="margin-top:8px">
          <span class="pill acc">dominant ${fft.dominant_period}bp</span>
          <span class="pill">non3/3 = ${fft.non3_to_3_ratio}</span>
          <span class="pill">LZMA ${sp.lzma_ratio}</span>
          <span class="pill">PR2 ${sp.pr2?.pr2_bias}</span>
        </div>
      </div>
      <div class="card">
        <h2>Compression Complexity Curve &amp; Red-Team Controls</h2>
        ${curveSvg}
        ${renderRt("Red-team", rt)}${renderRt(`Hotspot ${item.hotspot_coords || ""}`, hrt)}
        ${(sp.flags || []).map(f => `<div class="pill warn">${esc(f)}</div>`).join("")}
      </div>
    </div>`;
}
if (!(DATA.signals || []).length) {
  document.getElementById("scopeBody").innerHTML = '<div class="empty">No signal scans available. Run <code>conjecture-lab signal --input data/samples/sample_alien_8bp.fasta</code> and rebuild.</div>';
} else {
  sigSel.innerHTML = DATA.signals.map((s,i) => `<option value="${i}">${esc(s.name)}</option>`).join("");
  sigSel.onchange = () => renderSignal(DATA.signals[+sigSel.value]);
  renderSignal(DATA.signals[0]);
}

// ================= TAB 6: TRIBUNAL =================
document.getElementById("runsTable").innerHTML = (DATA.runs || []).length ? `
  <div class="table-wrap"><table>
    <thead><tr><th>Run ID</th><th>Profile</th><th>Total</th><th>Passed</th><th>Rejected</th><th>Updated</th></tr></thead>
    <tbody>${DATA.runs.map(r => `<tr><td class="mono">${esc(r.run_id)}</td><td>${esc(r.profile)}</td><td>${r.total}</td>
      <td style="color:var(--ok)">${r.passed}</td><td style="color:var(--bad)">${r.rejected}</td><td class="mono">${esc(r.last_updated)}</td></tr>`).join("")}</tbody>
  </table></div>` : '<div class="empty">No discovery runs recorded yet.</div>';

function renderLeads() {
  const f = document.getElementById("leadStatus").value;
  const arr = (DATA.leads || []).filter(l => !f || l.status === f);
  document.getElementById("leadsGrid").innerHTML = arr.length ? arr.map(l => {
    const c = l.critic || {};
    const seats = c.seat_scores || {};
    const stCls = l.status === "CRITIC_PASSED" ? "ok" : (l.status === "REJECTED" ? "bad" : "acc");
    return `<div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
        <span class="pill ${stCls}">${esc(l.status)} · ${Math.round(l.final_score || 0)}/100</span>
        <span class="pill">${esc(l.anomaly_type)}</span>
      </div>
      <h3>${esc(l.title)}</h3>
      <p class="desc">${esc(l.hypothesis)}</p>
      ${Object.keys(seats).length ? `<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:8px 0;font-size:11px">
        ${Object.entries(seats).map(([k,v]) => `<div><div style="display:flex;justify-content:space-between"><span>${esc(k)}</span><span class="mono">${v}</span></div><div class="bar-track"><div class="bar-fill" style="width:${v}%"></div></div></div>`).join("")}
      </div>` : ""}
      ${c.analogy_hunter_brief ? `<p class="desc" style="color:#c4b5fd">${esc(c.analogy_hunter_brief)}</p>` : ""}
      ${(c.veto_reasons || []).length ? `<div>${c.veto_reasons.map(v => `<span class="pill bad">VETO: ${esc(v)}</span>`).join("")}</div>` : ""}
    </div>`;
  }).join("") : '<div class="empty">No matching leads.</div>';
}
document.getElementById("leadStatus").onchange = renderLeads;
renderLeads();

// ================= TAB 7: OPPORTUNITY MAP =================
function renderOppChrome() {
  document.getElementById("oppDistHeading").textContent = t("oppDistTitle");
  document.getElementById("oppOrgsHeading").textContent = t("oppOrgsTitle");
  document.getElementById("oppTableHeading").textContent = t("oppTableTitle");
  // Only show stale sync-details notice when uncached > 0!
  document.getElementById("oppStaleNotice").innerHTML = (ost.uncached > 0 || !ost.cached)
    ? `<div class="notice"><span>ℹ</span><span>${t("oppStaleHint")}</span></div>` : "";
  document.getElementById("oppStats").innerHTML = `
    <div class="kpis" style="grid-template-columns:repeat(auto-fit,minmax(108px,1fr));margin:6px 0 0">
      <div class="kpi"><div class="k">Cached</div><div class="v">${ost.cached || 0}/${ost.total || 0}</div></div>
      <div class="kpi"><div class="k">Unclaimed</div><div class="v" style="color:var(--ok)">${ost.unclaimed || 0}</div></div>
      <div class="kpi"><div class="k">Claimed</div><div class="v" style="color:var(--warn)">${ost.claimed || 0}</div></div>
      <div class="kpi"><div class="k">Confirmed</div><div class="v" style="color:var(--accent)">${ost.confirmed || 0}</div></div>
    </div>`;
  document.getElementById("oppOrgs").innerHTML = (ost.top_orgs || []).length
    ? `<div class="table-wrap"><table style="min-width:300px"><thead><tr><th>Institution</th><th>Count</th></tr></thead><tbody>${ost.top_orgs.slice(0, 12).map(o => `<tr><td>${esc(o.org)}</td><td class="mono">${o.count}</td></tr>`).join("")}</tbody></table></div>`
    : '<p class="desc">No claiming organizations cached yet.</p>';
}
function renderOpp() {
  const sf = document.getElementById("oppFilter").value;
  const sortKey = document.getElementById("oppSort").value;
  const q = document.getElementById("oppSearch").value.trim().toLowerCase();
  const rows = (opp.entries || [])
    .filter(e => (!sf || e.outcome_status === sf) && (!q || (e.id + " " + e.title + " " + e.section + " " + (e.outcome_org || "")).toLowerCase().includes(q)))
    .sort((a,b) => {
      if (sortKey === "bioprojects") return (b.bioproject_count || 0) - (a.bioproject_count || 0);
      if (sortKey === "srr") return (b.srr_count || 0) - (a.srr_count || 0);
      if (sortKey === "id") return (parseInt(a.id, 10) || 0) - (parseInt(b.id, 10) || 0);
      return (b.opportunity_score || 0) - (a.opportunity_score || 0);
    })
    .slice(0, 120);
  document.getElementById("oppTable").innerHTML = rows.length ? `
    <div class="table-wrap"><table>
      <thead><tr><th>Score</th><th>ID</th><th>Status</th><th>Section</th><th>PRJ/SRR</th><th>Meta</th><th>Title</th><th>Actions</th></tr></thead>
      <tbody>${rows.map(e => {
        const cls = e.outcome_status === "UNCLAIMED" ? "ok" : (e.outcome_status === "CLAIMED" ? "warn" : (e.outcome_status === "CONFIRMED" ? "acc" : ""));
        return `<tr>
          <td class="mono"><b>${e.opportunity_score}</b></td>
          <td class="mono">#${esc(e.id)}</td>
          <td><span class="pill ${cls}">${esc(e.outcome_status)}</span>${e.outcome_org ? `<div style="font-size:10.5px;color:var(--muted)">${esc(e.outcome_org)}</div>` : ""}</td>
          <td><span class="pill" style="color:${secColor(e.section)};border-color:${secColor(e.section)}">${esc(e.section)}</span></td>
          <td class="mono">${e.bioproject_count || 0}/${e.srr_count || 0}</td>
          <td class="mono">${e.in_meta_cluster ? "★" : "-"}</td>
          <td><a href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.title)}</a></td>
          <td style="white-space:nowrap">
            <button type="button" class="btn sm" data-goto-map="${esc(e.id)}">Map</button>
            <button type="button" class="btn sm acc" data-filter-conj="${esc(e.id)}">Tasks</button>
          </td>
        </tr>`;
      }).join("")}</tbody>
    </table></div>` : '<div class="empty">No matching conjectures.</div>';
  bindDynamicActions(document.getElementById("oppTable"));
}
document.getElementById("oppFilter").onchange = renderOpp;
document.getElementById("oppSort").onchange = renderOpp;
document.getElementById("oppSearch").oninput = renderOpp;

// ================= TAB 8: BOUNTY BOARD & NETWORK =================
const trackSelect = document.getElementById("netTrack");
const allTrackIds = [...new Set([
  ...Object.keys(nst.by_track || {}),
  ...boardTasks.map(tk => tk.meta_cluster).filter(Boolean)
])].sort();
trackSelect.innerHTML = `<option value="">All Tracks</option>` +
  allTrackIds.map(tk => `<option value="${esc(tk)}">${esc(tk)}</option>`).join("") +
  `<option value="__NONE__">Untracked</option>`;

function renderNetChrome() {
  document.getElementById("netProgHeading").textContent = t("netProgTitle");
  document.getElementById("netProgDesc").innerHTML = t("netProgDesc");
  document.getElementById("netBoardHeading").textContent = t("netBoardTitle");
  document.getElementById("netTracksHeading").textContent = t("netTracksTitle");
  document.getElementById("netTracksDesc").textContent = t("netTracksDesc");
  document.getElementById("bountyHeading").textContent = t("bountyTitle");
  document.getElementById("lblReadyOnly").textContent = t("readyOnly");
  document.getElementById("clearTrackBtn").textContent = t("clearTrack");

  document.getElementById("netStats").innerHTML = (nst.total_tasks || taskSummary.total) ? `
    <div class="kpis" style="grid-template-columns:repeat(auto-fit,minmax(100px,1fr));margin:6px 0 10px">
      <div class="kpi"><div class="k">Total</div><div class="v">${nst.total_tasks || taskSummary.total}</div></div>
      <div class="kpi"><div class="k">Verified</div><div class="v" style="color:var(--ok)">${nst.verified || 0}</div></div>
      <div class="kpi"><div class="k">Submitted</div><div class="v" style="color:var(--accent)">${nst.submitted || 0}</div></div>
      <div class="kpi"><div class="k">Disputed</div><div class="v" style="color:var(--bad)">${nst.disputed || 0}</div></div>
    </div>
    <div class="bar-track" style="height:10px"><div class="bar-fill" style="width:${Math.max(1, nst.completion_pct || 0)}%"></div></div>
    <p class="desc" style="margin-top:6px">Double-verified rate: <b class="mono">${nst.completion_pct || 0}%</b> · Contributors: <b>${nst.total_contributors || 0}</b> (Tier 2+ Co-Authors: <b>${nst.coauthors_count || 0}</b>)</p>`
    : '<p class="desc">Run <code>conjecture-lab net init</code> to initialize the 1,620 micro-task registry.</p>';

  const lb = nl.leaderboard || [];
  document.getElementById("netBoard").innerHTML = lb.length ? `
    <div class="table-wrap"><table style="min-width:440px">
      <thead><tr><th>#</th><th>Handle</th><th>Tier</th><th>Pts</th><th>Init / Repl / Disp</th></tr></thead>
      <tbody>${lb.slice(0, 15).map((c, i) => `<tr>
        <td class="mono">${i + 1}</td>
        <td><a href="https://github.com/${esc(c.handle)}" target="_blank" rel="noopener">@${esc(c.handle)}</a>${c.orcid ? ` <span class="pill" style="font-size:9.5px">ORCID</span>` : ""}</td>
        <td><span class="pill ${c.tier_rank >= 2 ? "ok" : "acc"}">${esc(c.tier)}</span></td>
        <td class="mono"><b>${c.points}</b></td>
        <td class="mono">${c.initial_count}/${c.replication_count}/${c.dispute_won_count}</td>
      </tr>`).join("")}</tbody>
    </table></div>` : '<p class="desc">Be the first contributor to merge a verified SHA-256 receipt PR!</p>';

  renderTrackCards();
}

function renderTrackCards() {
  const byTrack = nst.by_track || {};
  const activeTrack = trackSelect.value;
  document.getElementById("clearTrackBtn").style.display = activeTrack ? "inline-flex" : "none";
  const keys = Object.keys(byTrack).sort();
  document.getElementById("netTracks").innerHTML = keys.length ? `<div class="track-grid">
    ${keys.map(tk => {
      const v = byTrack[tk];
      const issueUrl = `${REPO_URL}/issues/new?template=track_lead.md&title=${encodeURIComponent("[Track Lead] " + tk)}`;
      return `<div class="track-card ${activeTrack === tk ? "selected" : ""}" data-select-track="${esc(tk)}">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
          <span class="pill acc">${esc(tk)}</span>
          <a href="${esc(issueUrl)}" target="_blank" rel="noopener" style="font-size:10.5px" onclick="event.stopPropagation()">Lead →</a>
        </div>
        <div class="bar-track" style="margin:8px 0 5px"><div class="bar-fill" style="width:${Math.max(2, v.completion_pct || 0)}%"></div></div>
        <div class="mono" style="font-size:10.5px;color:var(--muted)">${v.verified}/${v.total} verified · ${v.submitted} submitted</div>
      </div>`;
    }).join("")}
  </div>` : '<p class="desc">No META tracks loaded yet.</p>';
  document.querySelectorAll("[data-select-track]").forEach(card => {
    card.onclick = () => {
      const tk = card.dataset.selectTrack;
      trackSelect.value = (trackSelect.value === tk) ? "" : tk;
      renderTrackCards();
      renderNetTasks();
      document.getElementById("bountyCard").scrollIntoView({behavior: "smooth", block: "nearest"});
    };
  });
}
document.getElementById("clearTrackBtn").onclick = () => { trackSelect.value = ""; renderTrackCards(); renderNetTasks(); };

function renderNetTasks() {
  const hw = document.getElementById("netHw").value;
  const tp = document.getElementById("netType").value;
  const tr = trackSelect.value;
  const stf = document.getElementById("netStatus").value;
  const readyOnly = document.getElementById("netReadyOnly").checked;
  const q = document.getElementById("netSearch").value.trim().toLowerCase();

  const rows = boardTasks.filter(tk => {
    if (hw && tk.hardware !== hw) return false;
    if (tp && tk.task_type !== tp) return false;
    if (tr === "__NONE__" && tk.meta_cluster) return false;
    if (tr && tr !== "__NONE__" && tk.meta_cluster !== tr) return false;
    if (stf && tk.status !== stf) return false;
    if (readyOnly && !tk.data_ready) return false;
    if (q && !(tk.task_id + " " + tk.conjecture_id + " " + tk.title + " " + tk.section + " " + (tk.meta_cluster || "")).toLowerCase().includes(q)) return false;
    return true;
  });
  const totalPool = taskSummary.total || boardTasks.length;
  document.getElementById("bountyMeta").textContent =
    `Showing ${rows.length} of ${boardTasks.length} stratified tasks (sampled across all T1–T6 types & META tracks from ${totalPool} total tasks). Click any row for CLI, Claim Issue, MCP prompt & deep-link.`;

  document.getElementById("netTasks").innerHTML = rows.length ? `
    <div class="table-wrap"><table>
      <thead><tr><th>Task ID</th><th>Type</th><th>Track</th><th>Status</th><th>HW</th><th>Pts</th><th>PRJ/SRR</th><th>Title</th></tr></thead>
      <tbody>${rows.map(tk => {
        const stCls = tk.status === "DISPUTED" ? "bad" : (tk.status === "SUBMITTED" ? "warn" : (tk.status === "VERIFIED" ? "ok" : "acc"));
        const readyPill = tk.data_ready ? `<span class="pill ok" style="font-size:9.5px">READY</span>` : "";
        return `<tr class="clickable" data-open-task="${esc(tk.task_id)}">
          <td class="mono" style="font-size:11px;font-weight:600">${esc(tk.task_id)}</td>
          <td class="mono" style="font-size:10.5px">${esc(tk.task_type)}</td>
          <td class="mono" style="font-size:10.5px">${esc(tk.meta_cluster || "—")}</td>
          <td><span class="pill ${stCls}">${esc(tk.status)}</span>${readyPill}</td>
          <td class="mono" style="font-size:11px">${esc(tk.hardware)}</td>
          <td class="mono"><b>${tk.points}</b></td>
          <td class="mono" style="font-size:11px">${tk.bioproject_count || 0}/${tk.srr_count || 0}</td>
          <td>${esc((tk.title || "").slice(0, 56))}</td>
        </tr>`;
      }).join("")}</tbody>
    </table></div>` : '<div class="empty">No matching micro-tasks. Try relaxing one of the filters above.</div>';
  bindDynamicActions(document.getElementById("netTasks"));
}
["netHw","netType","netStatus","netReadyOnly"].forEach(id => document.getElementById(id).onchange = renderNetTasks);
trackSelect.onchange = () => { renderTrackCards(); renderNetTasks(); };
document.getElementById("netSearch").oninput = renderNetTasks;

// ================= DRAWER (TASK & MCP) =================
const backdrop = document.getElementById("drawerBackdrop");
const drawerEl = document.getElementById("drawerContent");
function closeDrawer() {
  backdrop.classList.remove("open");
  activeTaskId = null;
}
backdrop.addEventListener("click", ev => { if (ev.target === backdrop) closeDrawer(); });
window.addEventListener("keydown", ev => { if (ev.key === "Escape") closeDrawer(); });

window.openTaskDrawer = function(taskId) {
  const tk = taskById[taskId] || {
    task_id: taskId,
    conjecture_id: (String(taskId).match(/^conj_(\d+)__/) || ["",""])[1],
    task_type: (String(taskId).split("__")[1] || ""),
    title: taskId, section: "", hardware: "cpu", est_minutes: 15, points: 10, status: "OPEN",
    bioproject_count: 0, srr_count: 0, url: REPO_URL
  };
  activeTaskId = tk.task_id;
  const recs = receiptsByTask[tk.task_id] || [];
  const isRepl = tk.status === "SUBMITTED" || recs.length > 0;
  const runCmd = `conjecture-lab net run --task ${tk.task_id} --user <your_github_handle>`;
  const submitCmd = `conjecture-lab net submit --task ${tk.task_id}`;
  const fullCmd = `${runCmd} && ${submitCmd}`;
  const mcpPrompt = `Use the conjecture-lab MCP server to inspect ${tk.task_id} (conjecture #${tk.conjecture_id}), check its BioProjects and resonance neighbors, and guide me through producing a verified receipt PR.`;
  const claimBody = [
    `### Micro-Task Claim`,
    `- **Task ID**: \`${tk.task_id}\``,
    `- **Conjecture**: #${tk.conjecture_id} — ${tk.title}`,
    `- **Track**: \`${tk.meta_cluster || "untracked"}\``,
    `- **Hardware**: \`${tk.hardware}\` (~${tk.est_minutes || 15} min)`,
    `- **Mode**: ${isRepl ? "Independent Replication (0.8x)" : "Initial Run (1.0x)"}`,
    `- **ORCID (optional)**: `,
    `- **Plan**: `,
  ].join("\n");
  const claimUrl = `${REPO_URL}/issues/new?template=claim_task.md&title=${encodeURIComponent(`[Claim] ${tk.task_id}`)}&body=${encodeURIComponent(claimBody)}`;
  const shareUrl = `${PAGES_BASE}#tab=net&task=${encodeURIComponent(tk.task_id)}`;
  const stCls = tk.status === "DISPUTED" ? "bad" : (tk.status === "SUBMITTED" ? "warn" : (tk.status === "VERIFIED" ? "ok" : "acc"));

  drawerEl.innerHTML = `
    <div class="drawer-head">
      <div>
        <div style="display:flex;gap:5px;flex-wrap:wrap;margin-bottom:6px">
          <span class="pill ${stCls}">${esc(tk.status)}</span>
          <span class="pill acc">${esc(tk.task_type)}</span>
          ${tk.meta_cluster ? `<span class="pill pur">${esc(tk.meta_cluster)}</span>` : ""}
          ${tk.data_ready ? `<span class="pill ok">DATA READY</span>` : ""}
        </div>
        <h2 id="drawerTitle" style="margin:0;line-height:1.35">${esc(tk.title)}</h2>
        <div class="mono" style="font-size:11px;color:var(--muted);margin-top:4px">${esc(tk.task_id)}</div>
      </div>
      <button type="button" class="drawer-close" id="closeDrawerBtn" aria-label="Close">×</button>
    </div>

    <div class="kv-grid">
      <div class="kv"><div class="k">Hardware</div><div class="v">${esc(tk.hardware)}</div></div>
      <div class="kv"><div class="k">Points / Est.</div><div class="v">${tk.points} pts · ~${tk.est_minutes || 15}m</div></div>
      <div class="kv"><div class="k">BioProjects / SRR</div><div class="v">${tk.bioproject_count || 0} / ${tk.srr_count || 0}</div></div>
      <div class="kv"><div class="k">Lab Status</div><div class="v">${esc(tk.lab_status || "UNCLAIMED")}</div></div>
    </div>

    <h3>1-Click CLI (${isRepl ? "Replication · 0.8×" : "Initial · 1.0×"})</h3>
    <div class="cmd"><code>${esc(fullCmd)}</code><button type="button" id="drCopyCli">${esc(t("copyCli"))}</button></div>

    <h3>AI Coding Agent (MCP Prompt)</h3>
    <div class="cmd"><code>${esc(mcpPrompt)}</code><button type="button" id="drCopyMcp">${esc(t("copyMcp"))}</button></div>

    <div style="display:flex;gap:8px;flex-wrap:wrap;margin:14px 0">
      <a class="btn primary sm" href="${esc(claimUrl)}" target="_blank" rel="noopener">${esc(t("claimIssue"))}</a>
      <button type="button" class="btn sm acc" id="drCopyShare">${esc(t("shareLink"))}</button>
      ${tk.conjecture_id ? `<button type="button" class="btn sm" id="drGotoMap">${esc(t("inspectMap"))}</button>` : ""}
      <a class="btn sm" href="${esc(tk.url || REPO_URL)}" target="_blank" rel="noopener">${esc(t("openSrc"))}</a>
    </div>

    ${recs.length ? `
      <h3>Submitted Receipts (${recs.length})</h3>
      ${recs.map(r => `<div class="card" style="padding:10px 12px;margin-bottom:8px;background:var(--bg-2)">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
          <span class="mono" style="font-size:11.5px;font-weight:600">@${esc(r.contributor)}</span>
          <span>
            <span class="pill ${r.verdict === "SUPPORT" && r.informative ? "ok" : "warn"}">${esc(r.verdict)}</span>
            <span class="pill acc">${esc(r.status)}</span>
          </span>
        </div>
        ${r.notes ? `<p class="desc" style="font-size:11.5px;margin:5px 0">${esc(r.notes)}</p>` : ""}
        <pre class="mono" style="font-size:10.5px;color:#cbd5e1;background:#04070f;border:1px solid var(--line);border-radius:7px;padding:8px;overflow:auto;margin:6px 0 0">${esc(JSON.stringify(r.metrics || {}, null, 2))}</pre>
      </div>`).join("")}
    ` : `<div class="empty" style="padding:16px;font-size:12px">No receipts yet — claim this task for <b>1.0× (${tk.points} pts)</b> first-run credit!</div>`}
  `;
  backdrop.classList.add("open");
  history.replaceState(null, "", `#tab=net&task=${encodeURIComponent(tk.task_id)}`);
  document.getElementById("closeDrawerBtn").onclick = closeDrawer;
  document.getElementById("drCopyCli").onclick = () => copyText(fullCmd);
  document.getElementById("drCopyMcp").onclick = () => copyText(mcpPrompt);
  document.getElementById("drCopyShare").onclick = () => copyText(shareUrl);
  const gm = document.getElementById("drGotoMap");
  if (gm) gm.onclick = () => { closeDrawer(); activateTab("map", true); selectById(tk.conjecture_id); };
};

function openMcpDrawer() {
  const cfgJson = JSON.stringify({
    mcpServers: {
      "conjecture-lab": {
        command: "conjecture-lab",
        args: ["mcp"]
      }
    }
  }, null, 2);
  const prompt = "Use the conjecture-lab MCP server to run get_network_status, list 3 data-ready CPU open tasks, and inspect the highest-scoring unclaimed biology conjecture.";
  drawerEl.innerHTML = `
    <div class="drawer-head">
      <div>
        <span class="pill pur">MCP · STDIO JSON-RPC 2.0</span>
        <h2 id="drawerTitle" style="margin:6px 0 0">Connect Your AI Coding Agent</h2>
        <p class="desc">Works natively with Claude Code, Cursor, Antigravity, Codex, and OpenClaw — zero external API keys needed.</p>
      </div>
      <button type="button" class="drawer-close" id="closeDrawerBtn" aria-label="Close">×</button>
    </div>
    <h3>1. Add MCP server config</h3>
    <pre class="mono" style="font-size:11px;background:#04070f;border:1px solid var(--line-strong);border-radius:9px;padding:12px;overflow:auto;color:#bae6fd">${esc(cfgJson)}</pre>
    <button type="button" class="btn sm acc" id="mcpCopyCfg">Copy MCP Config</button>
    <h3 style="margin-top:16px">2. Paste this starter prompt</h3>
    <div class="cmd"><code>${esc(prompt)}</code><button type="button" id="mcpCopyPrompt">Copy Prompt</button></div>
    <h3 style="margin-top:14px">3. Available offline tools (7)</h3>
    <ul style="font-size:12px;color:var(--muted);line-height:1.7;padding-left:18px">
      <li><code>get_network_status</code> — ledger &amp; hardware-ready task counts</li>
      <li><code>list_open_tasks</code> — filter by CPU / 8 GB GPU / track / type</li>
      <li><code>get_conjecture</code> — details, BioProjects, neighbors &amp; tasks</li>
      <li><code>get_opportunity_map</code> — unclaimed high-score targets</li>
      <li><code>search_resonance</code> — blind-spot &amp; Meta-cluster search</li>
      <li><code>run_offline_audit</code> — deterministic Bayesian + gate audit</li>
      <li><code>analyze_signal</code> — Voss FFT periodicity + NCD + PR2</li>
    </ul>
  `;
  backdrop.classList.add("open");
  document.getElementById("closeDrawerBtn").onclick = closeDrawer;
  document.getElementById("mcpCopyCfg").onclick = () => copyText(cfgJson);
  document.getElementById("mcpCopyPrompt").onclick = () => copyText(prompt);
}

function bindDynamicActions(root) {
  root.querySelectorAll("[data-goto-map]").forEach(el => {
    el.onclick = ev => {
      ev.preventDefault();
      const id = el.dataset.gotoMap;
      activateTab("map", true);
      if (nodeById[String(id)]) selectById(id);
    };
  });
  root.querySelectorAll("[data-open-task]").forEach(el => {
    el.onclick = ev => {
      ev.preventDefault();
      openTaskDrawer(el.dataset.openTask);
    };
  });
  root.querySelectorAll("[data-filter-conj]").forEach(el => {
    el.onclick = () => {
      const id = el.dataset.filterConj;
      document.getElementById("netSearch").value = `conj_${id}__`;
      document.getElementById("netHw").value = "";
      document.getElementById("netType").value = "";
      document.getElementById("netStatus").value = "";
      trackSelect.value = "";
      renderTrackCards();
      renderNetTasks();
      activateTab("net", true);
    };
  });
  root.querySelectorAll("[data-filter-track]").forEach(el => {
    el.onclick = () => {
      trackSelect.value = el.dataset.filterTrack;
      renderTrackCards();
      renderNetTasks();
      activateTab("net", true);
    };
  });
  root.querySelectorAll("[data-select-node]").forEach(el => {
    el.onclick = () => selectById(el.dataset.selectNode);
  });
}

// Language switcher
function applyLang(lang) {
  LANG = (lang === "zh") ? "zh" : "en";
  try { localStorage.setItem("conjecture_lab_lang", LANG); } catch (_) {}
  document.documentElement.lang = LANG === "zh" ? "zh-CN" : "en";
  document.getElementById("langEn").classList.toggle("active", LANG === "en");
  document.getElementById("langZh").classList.toggle("active", LANG === "zh");
  document.getElementById("hdrJoin").textContent = t("joinLab");
  Object.entries(t("tabs")).forEach(([k, v]) => {
    const btn = document.getElementById("tabBtn-" + k);
    if (btn) btn.textContent = v;
  });
  document.getElementById("qSearch").placeholder = t("searchMap");
  document.getElementById("lblCross").textContent = t("crossOnly");
  document.getElementById("lblBlind").textContent = t("blindOnly");
  document.getElementById("lblMin").textContent = t("minSurprise");
  document.getElementById("lblHideIso").textContent = t("hideIso");
  document.getElementById("lblAuditSelect").textContent = t("auditLabel");
  document.getElementById("lblSigSelect").textContent = t("sigLabel");
  document.getElementById("runsHeading").textContent = t("runsTitle");
  document.getElementById("lblLeadStatus").textContent = t("leadStatus");
  updateSubtitle();
  renderOverview();
  renderInspector(selected);
  renderMetas();
  renderOppChrome();
  renderOpp();
  renderNetChrome();
  renderNetTasks();
}
document.getElementById("langEn").onclick = () => applyLang("en");
document.getElementById("langZh").onclick = () => applyLang("zh");

window.addEventListener("resize", resizeCanvas);
applyLang(LANG);

// Apply initial URL hash (#tab=overview | #tab=map&conj=284 | #tab=map&id=284 | #tab=net&task=... | #tab=meta&meta=META-06)
(function applyHash() {
  const h = (location.hash || "").replace(/^#/, "");
  if (!h) return;
  const params = new URLSearchParams(h);
  const tab = params.get("tab");
  const conj = params.get("conj") || params.get("id");
  const task = params.get("task");
  const meta = params.get("meta");
  if (tab) activateTab(tab, false);
  if (conj && nodeById[String(conj)]) {
    selected = nodeById[String(conj)];
    if (!tab) activateTab("map", false);
    renderInspector(selected);
    requestAnimationFrame(() => { resizeCanvas(); drawMap(); });
  }
  if (meta) {
    if (!tab) activateTab("meta", false);
    renderMetas(meta);
  }
  if (task) {
    if (!tab) activateTab("net", false);
    openTaskDrawer(task);
  }
})();
</script>
</body>
</html>
"""
