"""Core tests covering DB, tools, Direction 2 audit, and Direction 1 discovery (offline)."""

from __future__ import annotations

import json
import random
from pathlib import Path

from conjecture_lab.audit.pipeline import run_audit
from conjecture_lab.audit.reporter import write_audit_markdown
from conjecture_lab.catalog import parse_index_payload
from conjecture_lab.config import load_config, load_profile
from conjecture_lab.db import LabDB
from conjecture_lab.discovery.calibrate import run_calibration
from conjecture_lab.discovery.prescreen import run_prescreen
from conjecture_lab.discovery.runner import run_discovery
from conjecture_lab.llm import LLMRouter, extract_json
from conjecture_lab.models import AuditInput, AuditVerdict, GateStatus
from conjecture_lab.tools.conservation import estimate_ng86_dnds
from conjecture_lab.tools.contamination import inspect_dna_contamination
from conjecture_lab.tools.rna import scan_inverted_repeats
from conjecture_lab.tools.sequence import write_fasta


def _make_cfg(tmp_path: Path):
    cfg = load_config()
    cfg.paths.db = tmp_path / "test.duckdb"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.paths.catalog_dir = tmp_path / "catalog"
    cfg.paths.cache_dir = tmp_path / "cache"
    cfg.ensure_dirs()
    return cfg


def test_extract_json():
    assert extract_json('{"a": 1}') == {"a": 1}
    assert extract_json("here:\n```json\n{\"ok\": true}\n```") == {"ok": True}
    assert extract_json("prefix [1, 2, 3] suffix") == [1, 2, 3]


def test_contamination_and_dnds_and_rna():
    rng = random.Random(42)
    clean = "".join(rng.choice("ACGT") for _ in range(3000))
    res = inspect_dna_contamination(clean)
    assert res["vector_hits"] == []

    dirty = clean[:500] + "CTGTCTCTTATACACATCT" + clean[500:]
    res_dirty = inspect_dna_contamination(dirty)
    assert "Illumina_Nextera" in res_dirty["vector_hits"]

    # Purifying selection (synonymous changes only)
    c1 = "ATGAAAACTGCTTATATTGCTAAACAACGTCAAATTTCTTTTGTTAAATCTCATTTTTCT"
    c2 = "ATGAAGACGGCGTACATCGCGAAGCAGCGGCAGATCAGCTTCGTGAAGAGCCACTTCAGC"
    dnds = estimate_ng86_dnds(c1, c2)
    assert dnds["dN"] == 0.0
    assert dnds["dS"] > 0.0

    hairpin = "AAAACGCGTACGTAGGGGTTTTTACGTACGCGTTTTT"
    hits = scan_inverted_repeats(hairpin, min_stem=7, min_loop=3, max_loop=20)
    assert len(hits) >= 1


def test_catalog_parse_and_db(tmp_path: Path):
    cfg = _make_cfg(tmp_path)
    payload = {
        "collections": [{"id": "1", "body": {"address": "genome-gazing"}}],
        "conjectures": [
            {
                "id": "31",
                "current_version": 1,
                "status": "conjecture",
                "collection": "1",
                "section": "gene-editors",
                "title": "FRIDGE nuclease",
                "topics": ["Phage", "RNA"],
                "card": {"short": "FRIDGE", "text": "Summary"},
            }
        ],
    }
    recs = parse_index_payload(payload, "https://conjectures.claude.com")
    assert recs[0].url == "https://conjectures.claude.com/genome-gazing/31"
    with LabDB(cfg.paths.db) as db:
        assert db.upsert_conjectures(recs) == 1
        assert db.get_conjecture("31") is not None
        assert len(db.query_conjectures(keyword="fridge")) == 1


def test_direction2_audit_offline(tmp_path: Path):
    cfg = _make_cfg(tmp_path)
    router = LLMRouter(cfg, mode_override="heuristic")
    sample = cfg.root / "data" / "samples" / "sample_conjecture_fridge.json"
    inp = AuditInput.model_validate_json(sample.read_text(encoding="utf-8"))
    report = run_audit(inp, cfg, router, offline=True)
    md = write_audit_markdown(report)
    assert md.exists()
    assert len(report.cloud_jobs) == 1
    assert report.verdict == AuditVerdict.STRONG_SUPPORT
    g1 = next(g for g in report.gates if g.gate == 1)
    assert g1.status == GateStatus.SKIP


def test_direction1_discovery_and_calibration(tmp_path: Path):
    cfg = _make_cfg(tmp_path)
    router = LLMRouter(cfg, mode_override="heuristic")

    # Build a synthetic 12kb phage with a repeat+GC-rich island at 6000..7500
    rng = random.Random(7)
    bg = "".join(rng.choices("ACGT", weights=[30, 20, 20, 30], k=12000))
    repeat = "GCTAGCGATCGA"
    island = "".join(repeat + "".join(rng.choices("GCAT", weights=[40, 40, 10, 10], k=18)) for _ in range(40))
    genome = bg[:6000] + island + bg[6000 + len(island) :]
    fasta = write_fasta([("syn_phage_1", genome)], tmp_path / "phage.fasta")

    prof = load_profile("phage_gazing", root=cfg.root)
    prof["prescreen"]["window_bp"] = 2000
    prof["prescreen"]["step_bp"] = 1000
    cands = run_prescreen(fasta, prof)
    assert len(cands) > 0
    # Top candidate must overlap the planted island (6000..7200)
    assert any(tok in cands[0].candidate_id for tok in ("5000-", "6000-"))

    with LabDB(cfg.paths.db) as db:
        res = run_discovery(fasta, prof, cfg, db, router, offline=True, max_windows=5, max_investigate=5, max_critic=5)
        assert res["total_leads"] == 5
        assert Path(res["digest_md"]).exists()
        # Resuming same run_id does not duplicate leads
        res2 = run_discovery(
            fasta, prof, cfg, db, router, offline=True, run_id=res["run_id"], max_windows=5
        )
        assert res2["total_leads"] == 5

    # Cross-domain tabular prescreen
    mat_prof = load_profile("generic_anomaly", root=cfg.root)
    mat_cands = run_prescreen(cfg.root / "data" / "samples" / "sample_materials.jsonl", mat_prof)
    assert mat_cands[0].candidate_id == "mat_007_outlier"

    # Calibration set should achieve 100% accuracy on the 5 curated synthetic labels
    cal = run_calibration(cfg.root / "data" / "samples" / "calibration_set.json", router)
    assert cal["accuracy"] == 1.0
