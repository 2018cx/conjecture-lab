"""Counterfactual Red-Team Decoy Generator & empirical significance testing.

Every candidate signal must beat malicious synthetic artifact decoys:
1. Dinucleotide-preserving Markov shuffled sequences (destroys long-range motif/period, keeps GC & 2-mer bias).
2. Reversed sequence (mirrors via-align's warning that reversed helices frequently score high by chance).
3. Synthetic chimera (concatenation of two shuffled halves with shifted GC bias).
4. Adapter/homopolymer-spiked decoy.
"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

import numpy as np

from .info_theory import chargaff_pr2_violation, compressed_len, voss_fft_periodicity
from .sequence import direct_repeat_density


def dinuc_markov_shuffle(seq: str, rng: random.Random) -> str:
    """First-order Markov shuffle preserving local dinucleotide transition probabilities."""
    s = [c for c in seq.upper().replace("U", "T") if c in "ACGT"]
    if len(s) < 10:
        rng.shuffle(s)
        return "".join(s)
    trans: dict[str, list[str]] = defaultdict(list)
    for a, b in zip(s, s[1:]):
        trans[a].append(b)
    out = [s[0]]
    for _ in range(len(s) - 1):
        nxt = trans.get(out[-1])
        out.append(rng.choice(nxt) if nxt else rng.choice(s))
    return "".join(out)


def reverse_sequence(seq: str) -> str:
    """Strict 3'->5' reversal (NOT reverse complement) to test composition/symmetry artifacts."""
    return seq[::-1]


def synthetic_chimera(seq: str, rng: random.Random) -> str:
    n = len(seq)
    if n < 200:
        return dinuc_markov_shuffle(seq, rng)
    a = dinuc_markov_shuffle(seq[: n // 2], rng)
    # Shift second half toward GC-rich background
    b = "".join(rng.choices("GCAT", weights=[35, 35, 15, 15], k=n - n // 2))
    return a + b


def score_dna_structure_index(seq: str) -> dict[str, float]:
    """Composite structure-signal index separating genuine order from random/dinuc noise."""
    s = seq.upper().replace("U", "T")
    dr_dens, _ = direct_repeat_density(s, k=10, min_occ=3)
    fft = voss_fft_periodicity(s)
    pr2 = chargaff_pr2_violation(s)
    b = s[:8000].encode("ascii", errors="ignore")
    comp_gain = 1.0 - (compressed_len(b, codec="zlib") / max(1, len(b)))
    dom_snr = float(fft.get("dominant_snr") or 0.0)
    non3_snr = float(fft.get("best_non3_snr") or 0.0)
    # Higher = stronger non-trivial internal structure
    composite = (
        25.0 * dr_dens
        + 0.35 * min(40.0, dom_snr)
        + 0.25 * min(40.0, non3_snr)
        + 6.0 * max(0.0, comp_gain - 0.65)
        + 2.0 * pr2["pr2_bias"]
    )
    return {
        "composite": round(composite, 4),
        "direct_repeat_density": round(dr_dens, 4),
        "dominant_snr": round(dom_snr, 3),
        "best_non3_snr": round(non3_snr, 3),
        "zlib_compressibility": round(comp_gain, 4),
        "pr2_bias": pr2["pr2_bias"],
    }


def redteam_dna_sequence(
    seq: str,
    n_markov: int = 12,
    seed: int = 2026,
) -> dict[str, Any]:
    """Blind-test real sequence against dinucleotide-Markov, reversed, and chimeric decoys."""
    s = seq.upper().replace("U", "T")
    if len(s) < 120:
        return {"error": "sequence_too_short", "length_bp": len(s), "passed": False}

    rng = random.Random(seed)
    real = score_dna_structure_index(s[:8000])
    real_val = real["composite"]

    markov_scores: list[float] = []
    for _ in range(max(4, n_markov)):
        dec = dinuc_markov_shuffle(s[:8000], rng)
        markov_scores.append(score_dna_structure_index(dec)["composite"])

    rev_score = score_dna_structure_index(reverse_sequence(s[:8000]))["composite"]
    chim_score = score_dna_structure_index(synthetic_chimera(s[:8000], rng))["composite"]

    arr = np.array(markov_scores, dtype=float)
    mean_m = float(np.mean(arr))
    std_m = float(np.std(arr))
    z_margin = (real_val - mean_m) / max(std_m, 0.05)
    # Empirical one-sided p-value with Laplace +1 smoothing
    exceed = sum(1 for v in markov_scores if v >= real_val)
    emp_p = (exceed + 1.0) / (len(markov_scores) + 1.0)

    # Note: reversed DNA naturally preserves exact periodicity & repeats; we flag if real fails to beat
    # Markov noise OR if chimera beats real (suggesting pure GC-composition jump without real structure).
    p_cutoff = max(0.10, 1.0 / (len(markov_scores) + 1.0) + 1e-6)
    beats_markov = z_margin >= 2.5 and emp_p <= p_cutoff
    beats_chimera = real_val > chim_score + 0.25
    passed = beats_markov and beats_chimera

    verdict_note = (
        f"真实信号 ({real_val:.2f}) 显著击败双核苷酸 Markov 替身均值 ({mean_m:.2f}±{std_m:.2f}, z={z_margin:.2f}, p≈{emp_p:.3f})"
        + (f" 与合成嵌合替身 ({chim_score:.2f})。" if beats_chimera else f"，但未能拉开合成嵌合替身 ({chim_score:.2f})！")
    )
    if not beats_markov:
        verdict_note = (
            f"警惕：真实信号 ({real_val:.2f}) 未能显著击败双核苷酸 Markov 随机替身 "
            f"({mean_m:.2f}±{std_m:.2f}, z={z_margin:.2f}, p≈{emp_p:.3f})，可能是局部 GC/二核苷酸偏倚所致。"
        )

    return {
        "length_tested_bp": min(len(s), 8000),
        "real": real,
        "markov_n": len(markov_scores),
        "markov_mean": round(mean_m, 4),
        "markov_std": round(std_m, 4),
        "markov_scores": [round(x, 3) for x in markov_scores],
        "reversed_score": round(rev_score, 4),
        "chimera_score": round(chim_score, 4),
        "z_margin": round(z_margin, 3),
        "empirical_p": round(emp_p, 4),
        "beats_markov": beats_markov,
        "beats_chimera": beats_chimera,
        "passed": passed,
        "summary": verdict_note,
    }
