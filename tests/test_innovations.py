"""Tests for the upgraded v2 innovation modules: FFT/NCD, red-team, Bayesian EIG, tribunal, resonance, observatory."""

from __future__ import annotations

import random
from pathlib import Path

from conjecture_lab.audit.bayesian import binary_entropy, compute_bayesian_audit
from conjecture_lab.audit.pitch import render_grant_pitch
from conjecture_lab.audit.pipeline import run_audit
from conjecture_lab.config import load_config
from conjecture_lab.db import LabDB
from conjecture_lab.discovery.resonance import build_resonance_graph, write_resonance_outputs
from conjecture_lab.discovery.tribunal import convene_tribunal
from conjecture_lab.llm import LLMRouter
from conjecture_lab.models import AuditInput, ConjectureRecord, GateResult, GateStatus
from conjecture_lab.tools.info_theory import analyze_dna_signal, ncd, voss_fft_periodicity
from conjecture_lab.tools.redteam import redteam_dna_sequence
from conjecture_lab.viz.observatory import build_observatory_html


def test_voss_fft_distinguishes_3bp_vs_8bp():
    rng = random.Random(123)
    # Standard 3-bp codon bias (G/C enriched at position 0, A/T at position 2)
    seq3 = "".join(rng.choice("GC") + rng.choice("ACGT") + rng.choice("AT") for _ in range(400))
    f3 = voss_fft_periodicity(seq3)
    assert f3["dominant_period"] == 3
    assert f3["snr_3bp"] > 10.0

    # Synthetic 8-bp periodic "alien genetic code"
    seq8 = "".join("G" + rng.choice("AT") + rng.choice("ACGT") * 4 + "C" + rng.choice("ACGT") for _ in range(180))
    f8 = voss_fft_periodicity(seq8)
    assert f8["period_snr"][8] > f8["snr_3bp"]
    assert f8["best_non3_snr"] > 8.0

    # NCD should be much smaller for identical repeated text than unrelated random strings
    a = ("GCTAGCGATCGATGCA" * 40).encode()
    b = "".join(rng.choice("ACGT") for _ in range(640)).encode()
    assert ncd(a, a) < 0.2
    assert ncd(a, b) > 0.7


def test_redteam_passes_structured_fails_random():
    rng = random.Random(99)
    structured = "".join("GCTAGCGATCGA" + "".join(rng.choice("ACGT") for _ in range(18)) for _ in range(60))
    rt_real = redteam_dna_sequence(structured, n_markov=12, seed=1)
    assert rt_real["passed"] is True
    assert rt_real["z_margin"] > 3.0

    noise = "".join(rng.choice("ACGT") for _ in range(1800))
    rt_noise = redteam_dna_sequence(noise, n_markov=8, seed=1)
    assert rt_noise["passed"] is False


def test_bayesian_sagan_prior_and_eig():
    inp_wild = AuditInput(
        target_id="c4",
        title="Some soil bacteria may read GAA as a 23rd amino acid",
        claim="A 23rd amino acid",
        section="genetic-codes",
    )
    inp_mod = AuditInput(
        target_id="c31",
        title="Compact phage nuclease",
        claim="RNA-guided nuclease",
        section="gene-editors",
    )
    g_pass = [
        GateResult(gate=3, name="cons", status=GateStatus.PASS, score=90, summary="ok", metrics={"independent_project_count": 6, "dnds": {"dN_dS": 0.2}})
    ]
    g_fail = [
        GateResult(gate=2, name="contam", status=GateStatus.FAIL, score=20, summary="bad")
    ]
    b_wild = compute_bayesian_audit(inp_wild, g_pass)
    b_mod = compute_bayesian_audit(inp_mod, g_pass)
    b_bad = compute_bayesian_audit(inp_mod, g_fail)

    assert b_wild.prior < b_mod.prior
    assert b_wild.posterior > b_wild.prior
    assert b_bad.posterior < b_bad.prior
    assert all(s.eig_bits >= 0.0 for s in b_wild.falsification_plan)
    # Check sorted by bits_per_dollar descending
    effs = [s.bits_per_dollar for s in b_wild.falsification_plan]
    assert effs == sorted(effs, reverse=True)
    assert abs(binary_entropy(0.5) - 1.0) < 1e-3


def test_five_seat_tribunal_and_spinoffs():
    cfg = load_config()
    router = LLMRouter(cfg, mode_override="heuristic")
    v = convene_tribunal(
        title="Octuplet codon tRNA in deep-sea archaea",
        hypothesis="Dual anticodon tRNA reads 8-bp codons for a rare amino acid.",
        evidence={"independent_projects": 5, "dnds": 0.25, "negative_control_passed": True},
        router=router,
    )
    assert v.passed is True
    assert set(v.seat_scores.keys()) == {"advocate", "skeptic", "artifact_hunter", "evolutionist", "analogy_hunter"}
    assert len(v.engineering_spin_offs) >= 1


def test_resonance_and_observatory_and_pitch(tmp_path: Path):
    cfg = load_config()
    cfg.paths.db = tmp_path / "r.duckdb"
    cfg.paths.catalog_dir = tmp_path / "cat"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.ensure_dirs()
    recs = [
        ConjectureRecord(
            id="1",
            title="Polinton giant virus encodes dual-anticodon tRNA",
            section="genetic-codes",
            summary="In *Bdelloid* rotifers, Polinton carries an unusual tRNA reading octuplet codons.",
            topics=["Polinton", "tRNA", "Codon reassignment"],
            url="https://conjectures.claude.com/genome-gazing/1",
        ),
        ConjectureRecord(
            id="2",
            title="Polinton self-splicing intein paired with synthetase",
            section="splicing",
            summary="In *Bdelloid* rotifers, Polinton harbors an active intein beside a divergent synthetase.",
            topics=["Polinton", "Intein", "Splicing"],
            url="https://conjectures.claude.com/genome-gazing/2",
        ),
        ConjectureRecord(
            id="3",
            title="Polinton transposase shares *Bdelloid* host",
            section="mobile-dna",
            summary="A Polinton transposase integrates into *Bdelloid* genomes with ribosome factor.",
            topics=["Polinton", "Transposon"],
            url="https://conjectures.claude.com/genome-gazing/3",
        ),
    ]
    with LabDB(cfg.paths.db) as db:
        db.upsert_conjectures(recs)
        graph = build_resonance_graph(cfg, db, min_score=0.10)
        assert graph["stats"]["n_cross_section_edges"] >= 2
        md, js = write_resonance_outputs(graph, tmp_path / "res")
        assert md.exists() and js.exists()

    router = LLMRouter(cfg, mode_override="heuristic")
    inp = AuditInput(target_id="c1", title=recs[0].title, claim=recs[0].summary, section=recs[0].section)
    rep = run_audit(inp, cfg, router, offline=True)
    pitch_txt = render_grant_pitch(rep, sender_name="Alice")
    assert "Alice" in pitch_txt and "Anthropic" in pitch_txt

    sp = analyze_dna_signal("GCTAGCGATCGA" * 30)
    html = build_observatory_html(
        {"graph": graph, "audits": [rep.model_dump()], "leads": [], "runs": [], "signals": [{"name": "s1", "signal": sp}]},
        tmp_path / "obs" / "index.html",
    )
    txt = html.read_text(encoding="utf-8")
    assert "__OBSERVATORY_DATA__" not in txt
    assert "CONJECTURE LAB" in txt
