#!/usr/bin/env python3
"""Reproducible, deterministic CPU-only benchmarks for Conjecture Lab.

Outputs structured metrics to `benchmarks/results.json`.
Usage:
    python benchmarks/run_benchmarks.py
"""

from __future__ import annotations

import csv
import json
import math
import platform
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import numpy as np

# Ensure local src/ takes precedence when run directly
REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from conjecture_lab import __version__
from conjecture_lab.config import load_config
from conjecture_lab.db import LabDB
from conjecture_lab.discovery.resonance import build_resonance_graph
from conjecture_lab.mcp_server import call_tool
from conjecture_lab.tools.info_theory import analyze_dna_signal
from conjecture_lab.tools.sequence import read_fasta
from conjecture_lab.tools.struct_redteam import _extract_backbone_residues, generate_structural_decoy_pdb


def _mean_peptide_bond(residues: list[dict[str, Any]]) -> tuple[float, float]:
    dists = [
        float(np.linalg.norm(residues[i + 1]["N"] - residues[i]["C"]))
        for i in range(len(residues) - 1)
    ]
    if not dists:
        return 0.0, 0.0
    return round(float(np.mean(dists)), 4), round(float(np.max(dists)), 4)


def _write_synthetic_helix_pdb(path: Path, n_res: int = 64) -> Path:
    serial = 1
    with path.open("w", encoding="utf-8") as fh:
        for i in range(n_res):
            ang = i * math.radians(100.0)
            r = 2.3
            z = i * 1.5
            ca = np.array([r * math.cos(ang), r * math.sin(ang), z])
            n_pt = ca + np.array([-0.5, -0.5, -0.5])
            c_pt = ca + np.array([0.5, 0.5, 0.5])
            o_pt = c_pt + np.array([0.0, 0.0, 1.23])
            for name, xyz in (("N", n_pt), ("CA", ca), ("C", c_pt), ("O", o_pt)):
                fh.write(
                    f"ATOM  {serial:5d}  {name:<3s} ALA A{i+1:4d}    "
                    f"{xyz[0]:8.3f}{xyz[1]:8.3f}{xyz[2]:8.3f}{1.00:6.2f}{88.45:6.2f}           {name[0]}\n"
                )
                serial += 1
        fh.write("TER\nEND\n")
    return path


def bench_voss_fft(root: Path) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, fname in (
        ("alien_8bp", "sample_alien_8bp.fasta"),
        ("phage", "sample_phage.fasta"),
    ):
        fpath = root / "data" / "samples" / fname
        ent = read_fasta(fpath)[0]
        t0 = time.perf_counter()
        sig = analyze_dna_signal(ent.sequence)
        ms = round((time.perf_counter() - t0) * 1000.0, 2)
        fft = sig["fft"]
        psnr = fft.get("period_snr") or {}
        out[key] = {
            "file": f"data/samples/{fname}",
            "sequence_id": ent.id,
            "length_bp": sig["length_bp"],
            "dominant_period_bp": fft.get("dominant_period"),
            "dominant_snr": fft.get("dominant_snr"),
            "snr_3bp": fft.get("snr_3bp"),
            "snr_8bp": psnr.get(8, psnr.get("8", 0.0)),
            "period_snr": {str(k): v for k, v in psnr.items()},
            "best_non3_period_bp": fft.get("best_non3_period"),
            "best_non3_snr": fft.get("best_non3_snr"),
            "non3_to_3_ratio": fft.get("non3_to_3_ratio"),
            "lzma_ratio": sig["lzma_ratio"],
            "pr2_bias": sig["pr2"]["pr2_bias"],
            "cgr_occupancy": sig["cgr"]["cgr_occupancy"],
            "flags": sig["flags"],
            "runtime_ms": ms,
        }
    alien_8 = float(out["alien_8bp"]["snr_8bp"] or 0.0)
    alien_3 = float(out["alien_8bp"]["snr_3bp"] or 1e-9)
    phage_8 = float(out["phage"]["snr_8bp"] or 1e-9)
    out["contrast"] = {
        "alien_vs_phage_8bp_snr_ratio": round(alien_8 / max(phage_8, 1e-9), 2),
        "alien_8bp_vs_3bp_snr_ratio": round(alien_8 / max(alien_3, 1e-9), 2),
        "alien_triggers_non_triplet_flag": any("non_triplet_period_peak" in f for f in out["alien_8bp"]["flags"]),
        "phage_triggers_flag": len(out["phage"]["flags"]) > 0,
        "harmonic_note": (
            "An 8-bp periodic repeat produces strong FFT harmonics at divisors (2 bp, 4 bp, 8 bp); "
            "report period_snr[8] alongside dominant_period."
        ),
    }
    return out


def bench_structural_decoy(root: Path) -> dict[str, Any]:
    results: dict[str, Any] = {}
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        helix = _write_synthetic_helix_pdb(td / "helix_64.pdb", n_res=64)
        src_path = root / "vendor" / "via-align" / "example" / "1mbo.cif"
        if not src_path.exists():
            src_path = helix

        _, orig = _extract_backbone_residues(src_path)
        orig_mean, orig_max = _mean_peptide_bond(orig)

        t0 = time.perf_counter()
        rev_p, n_rev = generate_structural_decoy_pdb(src_path, td / "rev.pdb", mode="reversed")
        rev_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        _, rev = _extract_backbone_residues(rev_p)
        rev_mean, rev_max = _mean_peptide_bond(rev)

        t1 = time.perf_counter()
        mir_p, n_mir = generate_structural_decoy_pdb(src_path, td / "mir.pdb", mode="mirror")
        mir_ms = round((time.perf_counter() - t1) * 1000.0, 2)
        _, mir = _extract_backbone_residues(mir_p)
        mir_mean, mir_max = _mean_peptide_bond(mir)

        ca_rev_err = max(float(np.linalg.norm(rev[i]["CA"] - orig[-(i + 1)]["CA"])) for i in range(len(orig)))
        nc_swap_err = max(
            max(
                float(np.linalg.norm(rev[i]["N"] - orig[-(i + 1)]["C"])),
                float(np.linalg.norm(rev[i]["C"] - orig[-(i + 1)]["N"])),
            )
            for i in range(len(orig))
        )
        bfac_err = max(abs(float(rev[i]["bfac"]) - float(orig[-(i + 1)]["bfac"])) for i in range(len(orig)))
        mir_x_err = max(abs(float(mir[i]["CA"][0]) + float(orig[i]["CA"][0])) for i in range(len(orig)))

        results["decoy_generator"] = {
            "source_structure": str(src_path.relative_to(root)) if root in src_path.parents else "synthetic_helix_64.pdb",
            "n_residues": len(orig),
            "reversed_count": n_rev,
            "mirror_count": n_mir,
            "original_peptide_bond_mean_A": orig_mean,
            "original_peptide_bond_max_A": orig_max,
            "reversed_peptide_bond_mean_A": rev_mean,
            "reversed_peptide_bond_max_A": rev_max,
            "mirror_peptide_bond_mean_A": mir_mean,
            "mirror_peptide_bond_max_A": mir_max,
            "max_ca_trace_error_A": round(ca_rev_err, 5),
            "max_nc_swap_error_A": round(nc_swap_err, 5),
            "max_bfactor_delta": round(bfac_err, 4),
            "max_mirror_x_error_A": round(mir_x_err, 5),
            "reversed_runtime_ms": rev_ms,
            "mirror_runtime_ms": mir_ms,
        }

    # Include verified cached VIA-align red-team control output if present
    summary_files = sorted((root / "data" / "runs" / "struct_redteam").glob("*/redteam_summary.tsv"))
    if summary_files:
        with summary_files[-1].open("r", encoding="utf-8", errors="ignore") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        if rows:
            r0 = rows[0]
            results["cached_via_align_control"] = {
                "file": str(summary_files[-1].relative_to(root)),
                "query": r0.get("query"),
                "target": r0.get("target"),
                "z_fwd": float(r0.get("z_fwd") or 0.0),
                "z_rev_pair": float(r0.get("z_rev_pair") or 0.0),
                "z_mir_pair": float(r0.get("z_mir_pair") or 0.0),
                "delta_z_pair": float(r0.get("delta_z_pair") or 0.0),
                "identity_pct": float(r0.get("identity") or 0.0),
                "rmsd_A": float(r0.get("rmsd") or 0.0),
                "aligned_residues": int(float(r0.get("aligned") or 0)),
                "coverage_pct": float(r0.get("cover") or 0.0),
                "verdict": r0.get("verdict"),
            }
    return results


def bench_resonance_graph(cfg: Any) -> dict[str, Any]:
    source = "live_duckdb"
    t0 = time.perf_counter()
    if cfg.paths.db.exists():
        with LabDB(cfg.paths.db) as db:
            graph = build_resonance_graph(cfg, db, top_edges=220, min_score=0.22)
    else:
        source = "cached_json"
        cache_p = cfg.paths.runs_dir / "resonance" / "resonance.json"
        graph = json.loads(cache_p.read_text(encoding="utf-8"))
    ms = round((time.perf_counter() - t0) * 1000.0, 2)

    st = graph["stats"]
    kept = max(1, int(st.get("n_edges_kept", 0)))
    cross = int(st.get("n_cross_section_edges", 0))
    blind = int(st.get("n_blind_spot_edges", 0))
    verified_blind = int(st.get("n_verified_blind_spot_edges", 0))

    meta_summary = {
        mc["meta_id"]: {
            "member_ids": mc["member_ids"],
            "sections": mc["sections"],
            "anchors": mc["anchors"],
        }
        for mc in graph["meta_conjectures"]
        if mc["meta_id"] in ("META-01", "META-02", "META-03", "META-06")
    }
    return {
        "source": source,
        "runtime_ms": ms,
        "n_nodes": st.get("n_nodes"),
        "n_cached_details": st.get("n_cached_details"),
        "n_total_candidate_edges": st.get("n_total_candidate_edges"),
        "n_edges_kept": st.get("n_edges_kept"),
        "n_cross_section_edges": cross,
        "cross_section_pct": round(100.0 * cross / kept, 1),
        "n_blind_spot_edges": blind,
        "n_verified_blind_spot_edges": verified_blind,
        "blind_spot_pct": round(100.0 * blind / kept, 1),
        "n_shared_accession_edges": st.get("n_shared_accession_edges"),
        "n_meta_conjectures": st.get("n_meta_conjectures"),
        "highlighted_meta_clusters": meta_summary,
    }


def bench_mcp_latency(cfg: Any, repeats: int = 5) -> dict[str, Any]:
    calls: list[tuple[str, dict[str, Any]]] = [
        ("get_network_status", {}),
        ("list_open_tasks", {"hardware": "cpu", "limit": 10, "ready_only": True}),
        ("get_conjecture", {"conjecture_id": 138}),
        ("get_opportunity_map", {"status": "unclaimed", "limit": 15}),
        ("search_resonance", {"blind_spots_only": True, "cross_section_only": True, "limit": 15}),
        ("run_offline_audit", {"sample": "fridge"}),
        ("analyze_signal", {"sample": "alien_8bp"}),
    ]
    per_tool: dict[str, Any] = {}
    for name, args in calls:
        # Warmup once
        warm = call_tool(name, args, cfg=cfg)
        payload_bytes = len(json.dumps(warm, ensure_ascii=False).encode("utf-8"))
        times: list[float] = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            call_tool(name, args, cfg=cfg)
            times.append((time.perf_counter() - t0) * 1000.0)
        per_tool[name] = {
            "runs": repeats,
            "mean_ms": round(sum(times) / len(times), 2),
            "min_ms": round(min(times), 2),
            "max_ms": round(max(times), 2),
            "payload_bytes": payload_bytes,
        }
    return per_tool


def main() -> None:
    cfg = load_config()
    out_path = REPO_ROOT / "benchmarks" / "results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "schema_version": 1,
        "conjecture_lab_version": __version__,
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "cpu_only": True,
        },
        "voss_fft_signal": bench_voss_fft(REPO_ROOT),
        "retro_backbone_decoy": bench_structural_decoy(REPO_ROOT),
        "resonance_graph": bench_resonance_graph(cfg),
        "mcp_tool_latency": bench_mcp_latency(cfg, repeats=5),
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    fft = payload["voss_fft_signal"]
    res = payload["resonance_graph"]
    dec = payload["retro_backbone_decoy"]["decoy_generator"]
    print(f"Saved benchmarks to {out_path}")
    print(
        f"  FFT alien_8bp: period={fft['alien_8bp']['dominant_period_bp']}bp "
        f"(SNR={fft['alien_8bp']['dominant_snr']} vs 3bp={fft['alien_8bp']['snr_3bp']}), "
        f"phage: period={fft['phage']['dominant_period_bp']}bp (SNR={fft['phage']['dominant_snr']})"
    )
    print(
        f"  Decoy ({dec['n_residues']} res): rev_bond_mean={dec['reversed_peptide_bond_mean_A']}A "
        f"(max={dec['reversed_peptide_bond_max_A']}A), ca_err={dec['max_ca_trace_error_A']}A, "
        f"rev={dec['reversed_runtime_ms']}ms, mir={dec['mirror_runtime_ms']}ms"
    )
    print(
        f"  Resonance: {res['n_nodes']} nodes, {res['n_edges_kept']} edges "
        f"({res['n_cross_section_edges']} cross-section = {res['cross_section_pct']}%, "
        f"{res['n_verified_blind_spot_edges']} verified blind spots), "
        f"{res['n_meta_conjectures']} META clusters in {res['runtime_ms']}ms"
    )
    print("  MCP tool latency (mean ms):")
    for tname, st in payload["mcp_tool_latency"].items():
        print(f"    - {tname}: {st['mean_ms']} ms ({st['payload_bytes']} B)")


if __name__ == "__main__":
    main()
