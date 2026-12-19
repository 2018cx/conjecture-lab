"""Tests for Opportunity Map, verified blind-spot resonance, and reverse-backbone structural decoys."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from conjecture_lab.audit.bayesian import compute_bayesian_audit
from conjecture_lab.config import load_config
from conjecture_lab.db import LabDB
from conjecture_lab.discovery.resonance import build_resonance_graph
from conjecture_lab.models import AuditInput, ConjectureRecord, GateResult, GateStatus
from conjecture_lab.opportunity import build_opportunity_map, classify_outcome, write_opportunity_outputs
from conjecture_lab.tools.struct_redteam import (
    _extract_backbone_residues,
    generate_structural_decoy_pdb,
    run_via_align_reverse_decoy,
)
from conjecture_lab.tools.structure import via_align_status


def _write_synthetic_helix_pdb(path: Path, n_res: int = 24) -> Path:
    """Write a minimal right-handed helix PDB with exact N, CA, C, O geometry."""
    serial = 1
    with path.open("w", encoding="utf-8") as fh:
        for i in range(n_res):
            ang = i * math.radians(100.0)
            r = 2.3
            z = i * 1.5
            ca = np.array([r * math.cos(ang), r * math.sin(ang), z])
            n = ca + np.array([-0.5, -0.5, -0.5])
            c = ca + np.array([0.5, 0.5, 0.5])
            o = c + np.array([0.0, 0.0, 1.23])
            for name, xyz in (("N", n), ("CA", ca), ("C", c), ("O", o)):
                fh.write(
                    f"ATOM  {serial:5d}  {name:<3s} ALA A{i+1:4d}    "
                    f"{xyz[0]:8.3f}{xyz[1]:8.3f}{xyz[2]:8.3f}{1.00:6.2f}{88.45:6.2f}           {name[0]}\n"
                )
                serial += 1
        fh.write("TER\nEND\n")
    return path


def test_decoy_generation_reverses_and_swaps_nc(tmp_path: Path):
    src = _write_synthetic_helix_pdb(tmp_path / "helix.pdb", n_res=16)
    _, orig = _extract_backbone_residues(src)

    rev_p, n_rev = generate_structural_decoy_pdb(src, tmp_path / "rev.pdb", mode="reversed")
    assert n_rev == 16 and rev_p.exists()
    _, rev = _extract_backbone_residues(rev_p)
    # First reversed residue shares CA with last original residue, with N <-> C swapped
    assert np.allclose(rev[0]["CA"], orig[-1]["CA"], atol=1e-2)
    assert np.allclose(rev[0]["N"], orig[-1]["C"], atol=1e-2)
    assert np.allclose(rev[0]["C"], orig[-1]["N"], atol=1e-2)
    assert abs(rev[0]["bfac"] - 88.45) < 1e-2
    assert rev[0]["O"] is not None

    mir_p, n_mir = generate_structural_decoy_pdb(src, tmp_path / "mir.pdb", mode="mirror")
    assert n_mir == 16
    _, mir = _extract_backbone_residues(mir_p)
    assert np.allclose(mir[0]["CA"][0], -orig[0]["CA"][0], atol=1e-2)
    assert np.allclose(mir[0]["CA"][1:], orig[0]["CA"][1:], atol=1e-2)


def test_opportunity_map_and_verified_blind_spot(tmp_path: Path):
    assert classify_outcome("**Being tested** *by* the University of Chicago", True) == (
        "CLAIMED",
        "University of Chicago",
    )
    assert classify_outcome(
        "**Experimentally supported** Tested by Anthropic, October–November 2026 Four homologs cut their predicted sites.",
        True,
    ) == ("CONFIRMED", "Anthropic")
    assert classify_outcome(
        "**Being tested** *by* Anthropic Test under way: whether the sponge and coral enzymes are active.",
        True,
    ) == ("CLAIMED", "Anthropic")
    assert classify_outcome(
        "**Being tested** *by* the Institute of Evolutionary Biology (IBE), Spain",
        True,
    ) == ("CLAIMED", "Institute of Evolutionary Biology (IBE), Spain")
    assert classify_outcome("**Being tested**", True) == ("CLAIMED", "")
    assert classify_outcome("", True) == ("UNCLAIMED", "")
    assert classify_outcome("", False) == ("UNCACHED", "")

    cfg = load_config()
    cfg.paths.db = tmp_path / "o.duckdb"
    cfg.paths.catalog_dir = tmp_path / "cat"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.ensure_dirs()

    recs = [
        ConjectureRecord(id="10", title="Polinton dual tRNA", section="genetic-codes", current_version=1, summary="*Rotaria* Polinton tRNA", topics=["Polinton"], url="https://example.org/10"),
        ConjectureRecord(id="11", title="Polinton intein synthetase", section="splicing", current_version=1, summary="*Rotaria* Polinton intein", topics=["Polinton"], url="https://example.org/11"),
        ConjectureRecord(id="12", title="Polinton transposase", section="mobile-dna", current_version=1, summary="*Rotaria* Polinton", topics=["Polinton"], url="https://example.org/12"),
    ]
    # Cache details for 10 & 11 (sharing PRJNA999999, NOT officially related -> verified_blind_spot)
    (cfg.paths.catalog_dir / "c_10_v1.json").write_text(
        json.dumps({"id": "10", "version": 1, "files": [], "body": {"related": ["12"], "blocks": [{"id": "ev", "markdown": "Found in PRJNA999999 and PRJNA888888."}]}}),
        encoding="utf-8",
    )
    (cfg.paths.catalog_dir / "c_11_v1.json").write_text(
        json.dumps({"id": "11", "version": 1, "files": [], "body": {"related": [], "blocks": [{"id": "outcome", "markdown": "**Being tested** *by* MIT"}, {"id": "ev", "markdown": "PRJNA999999"}]}}),
        encoding="utf-8",
    )
    with LabDB(cfg.paths.db) as db:
        db.upsert_conjectures(recs)
        graph = build_resonance_graph(cfg, db, min_score=0.10)
        by_pair = {tuple(sorted((e["source"], e["target"]))): e for e in graph["edges"]}
        assert by_pair[("10", "11")]["relation_status"] == "verified_blind_spot"
        assert "PRJNA999999" in by_pair[("10", "11")]["shared_accessions"]
        assert by_pair[("10", "12")]["relation_status"] == "official_known"
        assert by_pair[("11", "12")]["relation_status"] == "unverified_blind_spot"

        opp = build_opportunity_map(cfg, db, meta_member_ids={"10"})
        assert opp["stats"]["cached"] == 2
        assert opp["stats"]["unclaimed"] == 1
        assert opp["stats"]["claimed"] == 1
        assert opp["stats"]["uncached"] == 1
        assert opp["entries"][0]["id"] == "10"  # unclaimed + 2 PRJNA + meta wins
        md, js = write_opportunity_outputs(opp, tmp_path / "opp")
        assert md.exists() and js.exists()


def test_extract_detail_metadata_ignores_bold_headings_and_outcome():
    from conjecture_lab.catalog import extract_detail_metadata

    det = {
        "body": {
            "blocks": [
                {"id": "outcome", "markdown": "**Being tested** *by* Anthropic; **Experimentally supported**"},
                {"id": "m", "markdown": "**Data** **Inputs** **Method** **Outputs** found in *Escherichia coli* and *Euplotes*."},
            ],
            "related": [],
        },
        "files": [],
    }
    meta = extract_detail_metadata(det)
    assert meta["taxa"] == ["Escherichia coli", "Euplotes"]


def test_bayesian_penalizes_reverse_decoy_artifact():
    inp = AuditInput(target_id="x", title="Helical enzyme", claim="c", section="gene-editors")
    g_art = [GateResult(gate=5, name="g5", status=GateStatus.FAIL, score=28, summary="s", metrics={"reverse_decoy": {"overall_verdict": "LIKELY_ARTIFACT"}})]
    g_gen = [GateResult(gate=5, name="g5", status=GateStatus.PASS, score=94, summary="s", metrics={"reverse_decoy": {"overall_verdict": "GENUINE_FOLD_PREFERENCE"}})]
    b_art = compute_bayesian_audit(inp, g_art)
    b_gen = compute_bayesian_audit(inp, g_gen)
    assert b_art.posterior < b_art.prior
    assert b_gen.posterior > b_gen.prior


def test_via_align_reverse_decoy_integration(tmp_path: Path):
    cfg = load_config()
    st = via_align_status(cfg.paths.via_align_bin)
    ex = cfg.root / "vendor" / "via-align" / "example"
    if not st["ready"] or not (ex / "1mbo.cif").exists():
        pytest.skip("via-align/mkdssp or example structures unavailable")
    res = run_via_align_reverse_decoy(
        query_path=ex / "1mbo.cif",
        target_path=ex / "1ash.cif",
        work_dir=tmp_path / "rd",
        via_align_bin=cfg.paths.via_align_bin,
        threads=2,
    )
    assert res["n_evaluated"] == 1
    assert res["best_hit"]["z_fwd"] > 10.0
    assert res["best_hit"]["delta_z_pair"] > 2.0
    assert Path(res["summary_tsv"]).exists()
