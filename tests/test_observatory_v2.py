"""Tests for Observatory V2 (SEO, receipts, stratified bounty board, snapshot fallback, JS syntax)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from conjecture_lab.config import load_config
from conjecture_lab.db import LabDB
from conjecture_lab.viz.observatory import (
    ALL_TASK_TYPES,
    build_observatory_html,
    collect_observatory_payload,
)


def _extract_payload(html: str) -> dict:
    m = re.search(r"const DATA = (\{.*?\});\nconst SEC_COLORS", html, re.S)
    assert m, "Could not locate embedded DATA JSON in observatory HTML"
    return json.loads(m.group(1))


def _check_js_syntax(html: str, tmp_path: Path) -> None:
    node = shutil.which("node")
    if not node:
        return
    m = re.search(r"<script>\n(.*)\n</script>", html, re.S)
    assert m, "Missing inline <script> block"
    js_path = tmp_path / "obs_check.js"
    js_path.write_text(m.group(1), encoding="utf-8")
    proc = subprocess.run([node, "--check", str(js_path)], capture_output=True, text=True)
    assert proc.returncode == 0, f"Inline JS syntax error:\n{proc.stderr}"


def test_observatory_v2_full_repo_build(tmp_path: Path):
    cfg = load_config()
    with LabDB(cfg.paths.db) as db:
        payload = collect_observatory_payload(cfg, db)
    out = build_observatory_html(payload, tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")

    # Core invariants & zero external CDN dependencies
    assert "__OBSERVATORY_DATA__" not in html
    assert "CONJECTURE LAB" in html
    assert not re.search(r'<script[^>]+src="https?://', html, re.I)
    assert not re.search(r'<link[^>]+rel="stylesheet"[^>]+href="https?://', html, re.I)
    assert not re.search(r"@import\s+url\(['\"]?https?://", html, re.I)

    # SEO / OpenGraph / Twitter / canonical / favicon / JSON-LD
    assert 'name="description"' in html
    assert 'rel="canonical"' in html
    assert 'rel="icon" type="image/svg+xml"' in html
    assert 'property="og:title"' in html
    assert 'property="og:image"' in html
    assert 'name="twitter:card" content="summary_large_image"' in html
    assert 'type="application/ld+json"' in html

    # Mobile & accessibility markers
    assert "overflow-x: auto" in html
    assert 'class="table-wrap"' in html
    assert "minmax(min(100%, 360px), 1fr)" in html
    assert 'role="tablist"' in html
    assert 'role="dialog"' in html
    assert "applyLang" in html
    assert "openTaskDrawer" in html

    # Stratified bounty board covers ALL 6 task types & ALL 3 hardware tiers
    data = _extract_payload(html)
    board = data["network"]["board_tasks"]
    assert len(board) >= 60
    assert set(ALL_TASK_TYPES).issubset({t["task_type"] for t in board})
    assert {"cpu", "gpu_8gb", "gpu_24gb"}.issubset({t["hardware"] for t in board})
    tracks_in_board = {t["meta_cluster"] for t in board if t["meta_cluster"]}
    assert len(tracks_in_board) >= 12 or len(data["graph"]["meta_conjectures"]) < 12

    # Honest live receipts loaded (at least the 6 baseline SUPPORT receipts from Phase 2 backfill)
    receipts = data["network"]["receipts"]
    baseline_ids = {"138", "258", "68", "257", "300", "284"}
    assert len(receipts) >= len(baseline_ids)
    baseline = [
        r for r in receipts
        if r.get("contributor") == "liubendou"
        and r.get("task_type") == "T3_dnds_phylo"
        and r["conjecture_id"] in baseline_ids
    ]
    assert {r["conjecture_id"] for r in baseline} == baseline_ids
    assert all(r["verdict"] == "SUPPORT" for r in baseline)
    assert all(r["informative"] is True for r in baseline)
    assert all(r["status"] in {"SUBMITTED", "VERIFIED"} for r in baseline)

    # Zero leaked local host paths
    assert "/home/lbd" not in html

    # Inline JS parses cleanly with node --check
    _check_js_syntax(html, tmp_path)


def test_observatory_v2_minimal_payload(tmp_path: Path):
    minimal = {
        "graph": {"nodes": [], "edges": [], "meta_conjectures": [], "stats": {}},
        "audits": [],
        "leads": [],
        "runs": [],
        "signals": [],
    }
    out = build_observatory_html(minimal, tmp_path / "min.html")
    html = out.read_text(encoding="utf-8")
    assert "__OBSERVATORY_DATA__" not in html
    assert "CONJECTURE LAB" in html
    _check_js_syntax(html, tmp_path)


def test_observatory_v2_snapshot_fallback_and_skip_flag(tmp_path: Path):
    cfg = load_config()
    cfg.root = tmp_path
    cfg.paths.db = tmp_path / "empty.duckdb"
    cfg.paths.catalog_dir = tmp_path / "catalog"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.ensure_dirs()

    # Create fake snapshot (like GitHub Pages CI has on a fresh checkout)
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    snap = {
        "graph": {
            "nodes": [
                {
                    "id": "999",
                    "title": "Snapshot Test Conjecture",
                    "short_title": "Snap Test",
                    "section": "splicing",
                    "url": "https://conjectures.claude.com/genome-gazing/999",
                    "summary": "Cached from snapshot",
                    "outcome": "",
                    "cached_detail": True,
                    "degree": 1,
                }
            ],
            "edges": [],
            "meta_conjectures": [],
            "stats": {"n_nodes": 1, "n_cached_details": 1, "n_cross_section_edges": 0},
        },
        "opportunity": {
            "stats": {"total": 1, "cached": 1, "unclaimed": 1, "claimed": 0, "confirmed": 0, "uncached": 0},
            "entries": [
                {
                    "id": "999",
                    "title": "Snapshot Test Conjecture",
                    "section": "splicing",
                    "url": "https://conjectures.claude.com/genome-gazing/999",
                    "cached": True,
                    "outcome_status": "UNCLAIMED",
                    "outcome_org": "",
                    "bioproject_count": 4,
                    "srr_count": 9,
                    "opportunity_score": 88.5,
                    "in_meta_cluster": False,
                }
            ],
        },
        "audits": [],
        "leads": [],
        "runs": [],
        "signals": [],
    }
    (docs_dir / "observatory_snapshot.json").write_text(json.dumps(snap), encoding="utf-8")

    # Create a fake live SKIP receipt to verify non-informative detection
    rec_dir = tmp_path / "network" / "receipts" / "conj_999__T3_dnds_phylo"
    rec_dir.mkdir(parents=True, exist_ok=True)
    (rec_dir / "tester.json").write_text(
        json.dumps(
            {
                "task_id": "conj_999__T3_dnds_phylo",
                "conjecture_id": "999",
                "task_type": "T3_dnds_phylo",
                "contributor": "tester",
                "verdict": "INCONCLUSIVE",
                "metrics": {"independent_projects": 0},
                "notes": "Auto-run gate G3 (SKIP): missing BioProjects",
            }
        ),
        encoding="utf-8",
    )

    with LabDB(cfg.paths.db) as db:
        payload = collect_observatory_payload(cfg, db)

    assert payload["data_source"] == "snapshot_fallback"
    assert payload["graph"]["stats"]["n_cached_details"] == 1
    assert payload["opportunity"]["stats"]["unclaimed"] == 1
    recs = payload["network"]["receipts"]
    assert len(recs) == 1
    assert recs[0]["verdict"] == "INCONCLUSIVE"
    assert recs[0]["informative"] is False


def test_observatory_snapshot_has_no_local_home_paths(tmp_path: Path):
    from conjecture_lab.viz.observatory import _sanitize_local_paths

    fake_root = tmp_path / "repo"
    sample = {
        "report_dir": f"{fake_root}/data/runs/audits/a1",
        "artifacts": ["/home/otheruser/work/data/runs/audits/x/out.tsv"],
        "note": "saved at /home/alice/secret/file.txt",
    }
    cleaned = _sanitize_local_paths(sample, fake_root)
    serialized = json.dumps(cleaned)
    assert "/home/" not in serialized
    assert cleaned["report_dir"] == "data/runs/audits/a1"
    assert cleaned["artifacts"][0] == "data/runs/audits/x/out.tsv"

    snap_path = Path("docs/observatory_snapshot.json")
    if snap_path.exists():
        snap_text = snap_path.read_text(encoding="utf-8")
        assert "/home/" not in snap_text, "docs/observatory_snapshot.json leaked /home/ path!"
