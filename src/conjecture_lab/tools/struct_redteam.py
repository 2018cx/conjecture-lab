"""VIA-align Reverse-Backbone & Chiral-Mirror Structural Red-Team Control.

Directly addresses the known artifact documented in `anthropics/via-align` README:
  "Of 67 backbones read backwards and searched against 2.27 million chains, 28 had a hit
   from score 4 on; among their first 100 hits, 33 had one from Z 8 on and 4 one from
   score + z 20 on. Helical chains reach higher..."

For any query structure (PDB / mmCIF / .gz), generates geometrically valid decoys that
preserve continuous peptide bonds for `mkdssp >= 4.3` and exact decimal B-factors (pLDDT):
1. `reversed` (retro-backbone): reverses residue order L..1 along the exact same C-alpha trace,
   swapping N <-> C and reconstructing planar carbonyl O (1.23 A) so C_k - N_{k+1} retains the
   native ~1.33 A peptide bond distance without creating fake chain breaks.
2. `mirror` (enantiomer / chiral inversion): flips x -> -x while keeping residue order and
   bond lengths intact (turns right-handed alpha-helices into left-handed helices).
"""

from __future__ import annotations

import csv
import gzip
from pathlib import Path
from typing import Any

import numpy as np
from Bio.PDB import MMCIFParser, PDBParser

from .structure import run_via_align, via_align_status

_BACKBONE_ATOMS = ("N", "CA", "C", "O")
_CO_BOND_LEN = 1.231


def _open_text_maybe_gz(path: Path):
    if path.suffix.lower() == ".gz":
        return gzip.open(path, "rt", encoding="utf-8", errors="ignore")
    return path.open("r", encoding="utf-8", errors="ignore")


def _extract_backbone_residues(
    input_path: Path,
    chain_id: str | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    name = input_path.name.lower()
    is_cif = name.endswith(".cif") or name.endswith(".cif.gz") or name.endswith(".mmcif") or name.endswith(".mmcif.gz")
    parser = MMCIFParser(QUIET=True) if is_cif else PDBParser(QUIET=True)
    with _open_text_maybe_gz(input_path) as fh:
        struct = parser.get_structure(input_path.stem, fh)

    models = list(struct.get_models())
    if not models:
        raise ValueError(f"No models found in structure: {input_path}")
    model = models[0]

    chosen_chain = None
    for ch in model.get_chains():
        if chain_id and ch.id != chain_id:
            continue
        std_res = [r for r in ch.get_residues() if r.id[0] == " " and "N" in r and "CA" in r and "C" in r]
        if len(std_res) >= 10:
            chosen_chain = ch
            break
    if chosen_chain is None:
        raise ValueError(f"No usable protein chain (>=10 residues with N/CA/C) in {input_path}")

    residues: list[dict[str, Any]] = []
    for r in chosen_chain.get_residues():
        if r.id[0] != " ":
            continue
        if not ("N" in r and "CA" in r and "C" in r):
            continue
        residues.append(
            {
                "resname": str(r.get_resname()).strip()[:3].rjust(3),
                "N": np.array(r["N"].get_coord(), dtype=np.float64),
                "CA": np.array(r["CA"].get_coord(), dtype=np.float64),
                "C": np.array(r["C"].get_coord(), dtype=np.float64),
                "O": np.array(r["O"].get_coord(), dtype=np.float64) if "O" in r else None,
                "bfac": float(r["CA"].get_bfactor()),
            }
        )
    return str(chosen_chain.id), residues


def _reconstruct_o(ca: np.ndarray, c: np.ndarray, n_next: np.ndarray | None) -> np.ndarray:
    v1 = c - ca
    n1 = np.linalg.norm(v1)
    if n1 > 1e-6:
        v1 = v1 / n1
    if n_next is not None:
        v2 = c - n_next
        n2 = np.linalg.norm(v2)
        if n2 > 1e-6:
            v2 = v2 / n2
            bis = v1 + v2
            nb = np.linalg.norm(bis)
            if nb > 1e-6:
                return c + (bis / nb) * _CO_BOND_LEN
    return c + v1 * _CO_BOND_LEN


def _format_pdb_atom(
    serial: int,
    atom_name: str,
    resname: str,
    chain: str,
    resseq: int,
    xyz: np.ndarray,
    bfac: float,
) -> str:
    elem = atom_name.strip()[0].upper()
    aname = f" {atom_name.strip():<3s}"
    ch = (chain.strip() or "A")[0]
    bf = max(0.0, min(999.99, bfac))
    return (
        f"ATOM  {serial:5d} {aname} {resname:>3s} {ch}{resseq:4d}    "
        f"{xyz[0]:8.3f}{xyz[1]:8.3f}{xyz[2]:8.3f}{1.00:6.2f}{bf:6.2f}          {elem:>2s}\n"
    )


def generate_structural_decoy_pdb(
    input_path: Path,
    out_pdb: Path,
    mode: str = "reversed",
    chain_id: str | None = None,
) -> tuple[Path, int]:
    """Write a geometrically continuous `reversed` or `mirror` decoy PDB preserving decimal B-factors."""
    if mode not in ("reversed", "mirror"):
        raise ValueError(f"Unsupported decoy mode: {mode}")

    ch, residues = _extract_backbone_residues(input_path, chain_id=chain_id)
    out_pdb.parent.mkdir(parents=True, exist_ok=True)
    built: list[dict[str, Any]] = []

    if mode == "reversed":
        rev = list(reversed(residues))
        # Swap N <-> C so peptide bonds remain continuous along the reversed trace
        for r in rev:
            built.append(
                {
                    "resname": r["resname"],
                    "N": r["C"].copy(),
                    "CA": r["CA"].copy(),
                    "C": r["N"].copy(),
                    "O": None,
                    "bfac": r["bfac"],
                }
            )
        for i, r in enumerate(built):
            n_next = built[i + 1]["N"] if i + 1 < len(built) else None
            # Only use n_next for bisector if no native chain break exists
            if n_next is not None and np.linalg.norm(n_next - r["C"]) > 2.2:
                n_next = None
            r["O"] = _reconstruct_o(r["CA"], r["C"], n_next)
    else:
        for r in residues:
            o = r["O"] if r["O"] is not None else _reconstruct_o(r["CA"], r["C"], None)
            built.append(
                {
                    "resname": r["resname"],
                    "N": np.array([-r["N"][0], r["N"][1], r["N"][2]]),
                    "CA": np.array([-r["CA"][0], r["CA"][1], r["CA"][2]]),
                    "C": np.array([-r["C"][0], r["C"][1], r["C"][2]]),
                    "O": np.array([-o[0], o[1], o[2]]),
                    "bfac": r["bfac"],
                }
            )

    serial = 1
    with out_pdb.open("w", encoding="utf-8") as fh:
        fh.write(f"HEADER    DECOY ({mode.upper()}) OF {input_path.name[:40]}\n")
        fh.write(f"TITLE     CONJECTURE-LAB {mode.upper()} BACKBONE DECOY OF {input_path.stem}\n")
        for idx, r in enumerate(built, 1):
            for an in _BACKBONE_ATOMS:
                fh.write(_format_pdb_atom(serial, an, r["resname"], ch, idx, r[an], r["bfac"]))
                serial += 1
        fh.write("TER\nEND\n")
    return out_pdb, len(built)


def run_via_align_reverse_decoy(
    query_path: Path,
    target_path: Path,
    work_dir: Path,
    via_align_bin: Path | None = None,
    chain_id: str | None = None,
    include_mirror: bool = True,
    min_z_margin: float = 2.5,
    top_k: int = 15,
    threads: int = 4,
) -> dict[str, Any]:
    """Compare forward via-align hits against retro-backbone (and optional chiral-mirror) decoys."""
    st = via_align_status(via_align_bin)
    if not st["ready"]:
        raise RuntimeError(f"via-align/mkdssp not ready: {st}")

    work_dir.mkdir(parents=True, exist_ok=True)
    stem = query_path.name.replace(".gz", "").rsplit(".", 1)[0]
    rev_pdb, n_res = generate_structural_decoy_pdb(
        query_path, work_dir / f"{stem}_reversed.pdb", mode="reversed", chain_id=chain_id
    )
    mir_pdb: Path | None = None
    if include_mirror:
        mir_pdb, _ = generate_structural_decoy_pdb(
            query_path, work_dir / f"{stem}_mirror.pdb", mode="mirror", chain_id=chain_id
        )

    fwd_rows = run_via_align(query_path, target_path, work_dir / "fwd.tsv", via_align_bin=via_align_bin, threads=threads)
    rev_rows = run_via_align(rev_pdb, target_path, work_dir / "rev.tsv", via_align_bin=via_align_bin, threads=threads)
    mir_rows: list[dict[str, Any]] = []
    if mir_pdb:
        try:
            mir_rows = run_via_align(mir_pdb, target_path, work_dir / "mir.tsv", via_align_bin=via_align_bin, threads=threads)
        except Exception:
            mir_rows = []

    non_self_fwd = [r for r in fwd_rows if r["query"] != r["target"]]
    rev_by_target = {r["target"]: float(r["z"]) for r in rev_rows if r.get("z") is not None and r["query"] != r["target"]}
    mir_by_target = {r["target"]: float(r["z"]) for r in mir_rows if r.get("z") is not None and r["query"] != r["target"]}

    max_z_rev = max(rev_by_target.values(), default=0.0)
    max_z_mir = max(mir_by_target.values(), default=0.0)

    evaluated: list[dict[str, Any]] = []
    for r in non_self_fwd[:top_k]:
        tgt = r["target"]
        z_fwd = float(r["z"]) if r.get("z") is not None else 0.0
        z_rev_pair = rev_by_target.get(tgt, 0.0)
        z_mir_pair = mir_by_target.get(tgt, 0.0)
        dz_pair = z_fwd - z_rev_pair
        dz_global = z_fwd - max_z_rev
        ratio_rev = z_rev_pair / max(z_fwd, 1e-6)

        if z_fwd >= 6.0 and (dz_pair < min_z_margin or ratio_rev >= 0.72):
            verdict = "LIKELY_ARTIFACT"
        elif z_fwd < 4.0:
            verdict = "WEAK_OR_NOISE"
        elif dz_pair >= min_z_margin + 1.5 and (not include_mirror or z_fwd >= z_mir_pair + 1.5):
            verdict = "GENUINE_FOLD_PREFERENCE"
        else:
            verdict = "BORDERLINE"

        evaluated.append(
            {
                "query": r["query"],
                "target": tgt,
                "z_fwd": round(z_fwd, 2),
                "z_rev_pair": round(z_rev_pair, 2),
                "z_mir_pair": round(z_mir_pair, 2) if include_mirror else None,
                "delta_z_pair": round(dz_pair, 2),
                "delta_z_global": round(dz_global, 2),
                "score_plus_z": r.get("score_plus_z"),
                "identity": r.get("identity"),
                "rmsd": r.get("rmsd"),
                "aligned": r.get("aligned"),
                "cover": r.get("cover"),
                "verdict": verdict,
            }
        )

    out_tsv = work_dir / "redteam_summary.tsv"
    if evaluated:
        with out_tsv.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(evaluated[0].keys()), delimiter="\t")
            writer.writeheader()
            writer.writerows(evaluated)

    best = evaluated[0] if evaluated else None
    n_art = sum(1 for e in evaluated if e["verdict"] == "LIKELY_ARTIFACT")
    n_gen = sum(1 for e in evaluated if e["verdict"] == "GENUINE_FOLD_PREFERENCE")
    overall = best["verdict"] if best else "NO_HITS"
    summary = (
        f"最优命中 `{best['target']}`: z_fwd={best['z_fwd']} vs z_rev={best['z_rev_pair']} "
        f"(ΔZ={best['delta_z_pair']:+.2f})"
        + (f", z_mirror={best['z_mir_pair']}" if include_mirror else "")
        + f" → {overall}（库内最高倒序噪音 Z={max_z_rev:.2f}）。"
        if best
        else "未检出非自身 VIA-align 命中。"
    )

    return {
        "query": str(query_path),
        "target": str(target_path),
        "residues": n_res,
        "reversed_pdb": str(rev_pdb),
        "mirror_pdb": str(mir_pdb) if mir_pdb else None,
        "summary_tsv": str(out_tsv) if evaluated else None,
        "max_z_rev_library": round(max_z_rev, 2),
        "max_z_mirror_library": round(max_z_mir, 2) if include_mirror else None,
        "n_evaluated": len(evaluated),
        "n_genuine": n_gen,
        "n_likely_artifact": n_art,
        "overall_verdict": overall,
        "best_hit": best,
        "hits": evaluated,
        "summary": summary,
    }
