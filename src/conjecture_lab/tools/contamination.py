"""Gate 2 helper: sequencing contamination, chimera, GC shift, and vector/artifact checks."""

from __future__ import annotations

from collections import Counter
from typing import Any

import numpy as np

from .sequence import gc_content, shannon_kmer_entropy


COMMON_VECTOR_MOTIFS = {
    "M13_fwd": "GTAAAACGACGGCCAGT",
    "M13_rev": "CAGGAAACAGCTATGAC",
    "T7_promoter": "TAATACGACTCACTATAGGG",
    "Illumina_Nextera": "CTGTCTCTTATACACATCT",
    "Illumina_TruSeq": "AGATCGGAAGAGCACACGTCT",
    "polyA_20": "A" * 20,
    "polyT_20": "T" * 20,
}


def _tetra_vector(seq: str) -> np.ndarray:
    s = seq.upper()
    counts = Counter(
        s[i : i + 4] for i in range(max(0, len(s) - 3)) if set(s[i : i + 4]) <= set("ACGT")
    )
    bases = "ACGT"
    vec = np.array(
        [
            counts.get(a + b + c + d, 0)
            for a in bases
            for b in bases
            for c in bases
            for d in bases
        ],
        dtype=float,
    )
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def inspect_dna_contamination(
    seq: str,
    window_bp: int = 500,
    step_bp: int = 250,
    gc_z_warn: float = 2.5,
    gc_z_fail: float = 3.5,
) -> dict[str, Any]:
    s = seq.upper().replace("U", "T")
    n = len(s)
    if n == 0:
        return {"length_bp": 0, "status": "SKIP", "flags": ["empty_sequence"]}

    ambig_frac = sum(1 for c in s if c not in "ACGT") / n
    global_gc = gc_content(s)
    global_ent = shannon_kmer_entropy(s, k=3)
    vector_hits = [name for name, motif in COMMON_VECTOR_MOTIFS.items() if motif in s]

    win_gcs: list[float] = []
    win_coords: list[tuple[int, int]] = []
    eff_win = min(window_bp, max(100, n // 4)) if n >= 400 else n
    eff_step = min(step_bp, max(50, eff_win // 2))
    for start in range(0, max(1, n - eff_win + 1), eff_step):
        sub = s[start : start + eff_win]
        win_gcs.append(gc_content(sub))
        win_coords.append((start, start + eff_win))

    max_gc_z = 0.0
    max_gc_region = ""
    if len(win_gcs) >= 3:
        arr = np.array(win_gcs, dtype=float)
        med = float(np.median(arr))
        mad = float(np.median(np.abs(arr - med))) * 1.4826
        std = mad if mad > 1e-4 else float(np.std(arr))
        if std > 1e-4:
            zs = np.abs((arr - med) / std)
            idx = int(np.argmax(zs))
            max_gc_z = float(zs[idx])
            max_gc_region = f"{win_coords[idx][0]}..{win_coords[idx][1]}"

    # Split-half tetranucleotide cosine similarity (chimera heuristic)
    chimera_cos = 1.0
    if n >= 800:
        v1 = _tetra_vector(s[: n // 2])
        v2 = _tetra_vector(s[n // 2 :])
        if np.linalg.norm(v1) > 0 and np.linalg.norm(v2) > 0:
            chimera_cos = float(np.dot(v1, v2))

    flags: list[str] = []
    if ambig_frac > 0.05:
        flags.append(f"high_ambiguous_bases ({ambig_frac:.1%})")
    if vector_hits:
        flags.append(f"adapter_or_vector_motif: {', '.join(vector_hits)}")
    if global_ent < 3.5:
        flags.append(f"low_3mer_entropy ({global_ent:.2f} bits)")
    if max_gc_z >= gc_z_fail:
        flags.append(f"extreme_gc_shift (z={max_gc_z:.2f} at {max_gc_region})")
    elif max_gc_z >= gc_z_warn:
        flags.append(f"moderate_gc_shift (z={max_gc_z:.2f} at {max_gc_region})")
    if n >= 800 and chimera_cos < 0.72:
        flags.append(f"low_half_tetranuc_similarity ({chimera_cos:.2f}, possible chimera/HGT)")

    return {
        "length_bp": n,
        "global_gc": round(global_gc, 4),
        "ambiguous_frac": round(ambig_frac, 4),
        "entropy_3mer": round(global_ent, 3),
        "max_gc_zscore": round(max_gc_z, 3),
        "max_gc_region": max_gc_region,
        "half_tetranuc_cosine": round(chimera_cos, 4),
        "vector_hits": vector_hits,
        "flags": flags,
    }
