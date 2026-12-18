"""Information-theoretic & signal-processing 'alien syntax' detectors.

Includes:
1. Normalized Compression Distance (NCD) & conditional LZMA complexity surprise (domain-agnostic).
2. Voss-indicator FFT periodicity spectrum (3-bp coding SNR vs non-triplet 2/4/5/6/8/16-bp peaks).
3. Chargaff's Second Parity Rule (PR2) symmetry violation (AT/GC skew anomalies).
4. Chaos Game Representation (CGR) 4-mer quadrant entropy & sparsity (genomic signature fingerprint).
"""

from __future__ import annotations

import lzma
import math
import zlib
from typing import Any

import numpy as np


def compressed_len(data: bytes, codec: str = "zlib") -> int:
    if not data:
        return 0
    if codec == "lzma":
        # Raw LZMA1 avoids constant container header inflation on small windows.
        return len(lzma.compress(data, format=lzma.FORMAT_RAW, filters=[{"id": lzma.FILTER_LZMA2, "preset": 3}]))
    return len(zlib.compress(data, level=6))


def ncd(a: bytes, b: bytes, codec: str = "zlib") -> float:
    """Normalized Compression Distance in [0, ~1.1]; 0 = identical syntax, >=1 = unrelated."""
    if not a or not b:
        return 0.0
    ca = compressed_len(a, codec=codec)
    cb = compressed_len(b, codec=codec)
    cab = compressed_len(a + b, codec=codec)
    denom = max(ca, cb)
    if denom == 0:
        return 0.0
    return (cab - min(ca, cb)) / denom


def compression_novelty_curve(
    seq: str,
    window: int = 1000,
    step: int = 500,
    codec: str = "zlib",
    bg_sample_len: int = 8000,
) -> dict[str, Any]:
    """Domain-agnostic sliding-window conditional complexity surprise against background sample."""
    raw = seq.encode("utf-8", errors="ignore")
    n = len(raw)
    if n < 120:
        return {"points": [], "max_ncd": 0.0, "max_self_ratio": 0.0, "mean_ncd": 0.0}

    eff_win = min(window, max(120, n // 4)) if n >= 480 else n
    eff_step = min(step, max(60, eff_win // 2))

    # Build a deterministic strided background representative across the whole sequence
    if n <= bg_sample_len:
        bg = raw
    else:
        chunks = 8
        clen = bg_sample_len // chunks
        stride = max(1, (n - clen) // max(1, chunks - 1))
        bg = b"".join(raw[i * stride : i * stride + clen] for i in range(chunks))
    c_bg = compressed_len(bg, codec=codec)

    points: list[dict[str, Any]] = []
    ncds: list[float] = []
    ratios: list[float] = []
    for start in range(0, max(1, n - eff_win + 1), eff_step):
        w = raw[start : start + eff_win]
        cw = compressed_len(w, codec=codec)
        self_ratio = cw / max(1, len(w))
        # Conditional cost to add window w given background bg, normalized by window's own compressed size
        c_both = compressed_len(bg + w, codec=codec)
        cond_novelty = (c_both - c_bg) / max(1, cw)
        d = (c_both - min(c_bg, cw)) / max(1, max(c_bg, cw))
        points.append(
            {
                "start": start,
                "end": start + eff_win,
                "self_ratio": round(self_ratio, 4),
                "cond_novelty": round(cond_novelty, 4),
                "ncd": round(d, 4),
            }
        )
        ncds.append(cond_novelty)
        ratios.append(self_ratio)

    return {
        "codec": codec,
        "points": points,
        "max_cond_novelty": round(max(ncds), 4) if ncds else 0.0,
        "min_self_ratio": round(min(ratios), 4) if ratios else 0.0,
        "mean_cond_novelty": round(float(np.mean(ncds)), 4) if ncds else 0.0,
        "std_cond_novelty": round(float(np.std(ncds)), 4) if ncds else 0.0,
    }


def voss_fft_periodicity(seq: str, periods: tuple[int, ...] = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16)) -> dict[str, Any]:
    """Compute Voss 4-channel indicator FFT power spectrum to detect triplet vs non-triplet codon periods."""
    s = seq.upper().replace("U", "T")
    n = len(s)
    if n < 64:
        return {"error": "sequence_too_short", "length": n, "period_snr": {}}

    arr = np.frombuffer(s.encode("ascii", errors="ignore"), dtype=np.uint8)
    n = len(arr)
    if n < 64:
        return {"error": "sequence_too_short", "length": n, "period_snr": {}}

    power = np.zeros(n // 2 + 1, dtype=np.float64)
    for base in (ord("A"), ord("C"), ord("G"), ord("T")):
        x = (arr == base).astype(np.float64)
        x -= np.mean(x)
        spec = np.fft.rfft(x)
        power += np.abs(spec) ** 2

    # Ignore DC component (index 0) and ultra-low drift bins
    valid = power[max(2, n // 100) :]
    if len(valid) == 0:
        return {"error": "insufficient_bins", "length": n, "period_snr": {}}
    bg_median = float(np.median(valid))
    bg_mean = float(np.mean(valid))
    scale = max(bg_median * 1.4427, bg_mean * 0.5, 1e-9)

    freqs = np.fft.rfftfreq(n, d=1.0)
    period_snr: dict[int, float] = {}
    for p in periods:
        target_f = 1.0 / float(p)
        idx = int(np.argmin(np.abs(freqs - target_f)))
        # Take max within ±1 FFT bin to accommodate non-integer multiples of p in window length
        lo = max(1, idx - 1)
        hi = min(len(power), idx + 2)
        peak = float(np.max(power[lo:hi]))
        period_snr[p] = round(peak / scale, 3)

    snr_3 = period_snr.get(3, 0.0)
    non3 = {p: v for p, v in period_snr.items() if p != 3}
    best_non3_p = max(non3, key=lambda k: non3[k]) if non3 else 0
    best_non3_snr = non3.get(best_non3_p, 0.0)
    best_overall_p = max(period_snr, key=lambda k: period_snr[k])
    non3_ratio = round(best_non3_snr / max(1.0, snr_3), 3)

    # Compact downsampled spectrum (for observatory plotting)
    bins = 64
    edges = np.linspace(1, len(power) - 1, bins + 1, dtype=int)
    spectrum_preview = [
        {
            "freq": round(float(freqs[edges[i]]), 4),
            "snr": round(float(np.max(power[edges[i] : max(edges[i] + 1, edges[i + 1])])) / scale, 2),
        }
        for i in range(bins)
    ]

    return {
        "length": n,
        "period_snr": period_snr,
        "snr_3bp": snr_3,
        "dominant_period": best_overall_p,
        "dominant_snr": period_snr[best_overall_p],
        "best_non3_period": best_non3_p,
        "best_non3_snr": best_non3_snr,
        "non3_to_3_ratio": non3_ratio,
        "spectrum_preview": spectrum_preview,
    }


def chargaff_pr2_violation(seq: str) -> dict[str, float]:
    """Measure violation of Chargaff's second parity rule (A≈T and G≈C) on single strand."""
    s = seq.upper().replace("U", "T")
    a = s.count("A")
    t = s.count("T")
    g = s.count("G")
    c = s.count("C")
    at_skew = (a - t) / max(1, a + t)
    gc_skew = (g - c) / max(1, g + c)
    pr2_bias = math.sqrt(at_skew * at_skew + gc_skew * gc_skew)
    return {
        "at_skew": round(at_skew, 4),
        "gc_skew": round(gc_skew, 4),
        "pr2_bias": round(pr2_bias, 4),
    }


def cgr_signature_stats(seq: str, k: int = 4) -> dict[str, float]:
    """Chaos Game Representation (equivalently 2^k x 2^k k-mer frequency matrix) sparsity & entropy."""
    s = seq.upper().replace("U", "T")
    n_cells = 4**k
    if len(s) < k:
        return {"cgr_occupancy": 0.0, "cgr_gini": 0.0}
    code = {"A": 0, "C": 1, "G": 2, "T": 3}
    counts = np.zeros(n_cells, dtype=np.float64)
    val = 0
    valid = 0
    mask = n_cells - 1
    for ch in s:
        if ch in code:
            val = ((val << 2) | code[ch]) & mask
            valid += 1
            if valid >= k:
                counts[val] += 1.0
        else:
            valid = 0
            val = 0
    total = float(np.sum(counts))
    if total <= 0:
        return {"cgr_occupancy": 0.0, "cgr_gini": 0.0}
    occ = float(np.count_nonzero(counts)) / n_cells
    p = np.sort(counts / total)
    idx = np.arange(1, n_cells + 1)
    gini = float((2.0 * np.sum(idx * p)) / n_cells - (n_cells + 1.0) / n_cells)
    return {"cgr_occupancy": round(occ, 4), "cgr_gini": round(gini, 4)}


def analyze_dna_signal(seq: str, window: int = 1000, step: int = 500) -> dict[str, Any]:
    """Full signal-processing fingerprint for a DNA/RNA sequence."""
    fft = voss_fft_periodicity(seq)
    pr2 = chargaff_pr2_violation(seq)
    cgr = cgr_signature_stats(seq, k=4)
    comp = compression_novelty_curve(seq, window=window, step=step, codec="zlib")
    # Also compute a compact LZMA ratio on up to 16kb to detect long-range hidden structure
    sample_b = seq[:16000].upper().encode("ascii", errors="ignore")
    lzma_ratio = round(compressed_len(sample_b, codec="lzma") / max(1, len(sample_b)), 4)

    flags: list[str] = []
    if fft.get("best_non3_snr", 0) >= 6.0 and fft.get("non3_to_3_ratio", 0) >= 1.5:
        flags.append(
            f"non_triplet_period_peak (period={fft['best_non3_period']}bp, "
            f"SNR={fft['best_non3_snr']}, vs 3bp SNR={fft['snr_3bp']})"
        )
    if pr2["pr2_bias"] >= 0.25:
        flags.append(f"strong_chargaff_pr2_violation (bias={pr2['pr2_bias']})")
    if lzma_ratio < 0.20 and len(sample_b) >= 500:
        flags.append(f"hyper_compressible_structure (lzma_ratio={lzma_ratio})")
    if comp["max_cond_novelty"] >= 1.08:
        flags.append(f"alien_syntax_window (max_cond_novelty={comp['max_cond_novelty']})")

    return {
        "length_bp": len(seq),
        "lzma_ratio": lzma_ratio,
        "pr2": pr2,
        "cgr": cgr,
        "fft": fft,
        "compression_curve": comp,
        "flags": flags,
    }
