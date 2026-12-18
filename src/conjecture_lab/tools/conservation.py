"""Gate 3 helper: independent-project replication, pairwise dN/dS (NG86), and optional MMseqs2."""

from __future__ import annotations

import math
import shutil
from typing import Any

from Bio.Data import CodonTable


_STD_TABLE = CodonTable.unambiguous_dna_by_id[1].forward_table
_STOPS = set(CodonTable.unambiguous_dna_by_id[1].stop_codons)


def _syn_nonsyn_sites(codon: str) -> tuple[float, float]:
    aa = _STD_TABLE.get(codon)
    if aa is None:
        return 0.0, 0.0
    s = 0.0
    n = 0.0
    for pos in range(3):
        syn_mut = 0
        valid_mut = 0
        for base in "ACGT":
            if base == codon[pos]:
                continue
            cand = codon[:pos] + base + codon[pos + 1 :]
            if cand in _STOPS:
                continue
            valid_mut += 1
            if _STD_TABLE.get(cand) == aa:
                syn_mut += 1
        if valid_mut > 0:
            s += syn_mut / 3.0
            n += (valid_mut - syn_mut) / 3.0
    return s, n


def estimate_ng86_dnds(cds1: str, cds2: str) -> dict[str, Any]:
    """Nei-Gojobori (1986) approximate dN/dS for two in-frame aligned coding DNA sequences."""
    a = cds1.upper().replace("U", "T")
    b = cds2.upper().replace("U", "T")
    length = min(len(a), len(b)) - (min(len(a), len(b)) % 3)
    if length < 30:
        return {"error": "aligned_cds_too_short", "codons": length // 3}

    s_sites = n_sites = s_diffs = n_diffs = 0.0
    used = 0
    for i in range(0, length, 3):
        c1, c2 = a[i : i + 3], b[i : i + 3]
        if c1 not in _STD_TABLE or c2 not in _STD_TABLE:
            continue
        used += 1
        s1, n1 = _syn_nonsyn_sites(c1)
        s2, n2 = _syn_nonsyn_sites(c2)
        s_sites += 0.5 * (s1 + s2)
        n_sites += 0.5 * (n1 + n2)
        diffs = [p for p in range(3) if c1[p] != c2[p]]
        if not diffs:
            continue
        if len(diffs) == 1:
            if _STD_TABLE[c1] == _STD_TABLE[c2]:
                s_diffs += 1.0
            else:
                n_diffs += 1.0
        else:
            # Equal-weight pathway approximation for multi-nt codon differences
            if _STD_TABLE[c1] == _STD_TABLE[c2]:
                s_diffs += len(diffs)
            else:
                n_diffs += len(diffs) - 0.5
                s_diffs += 0.5

    if used < 10 or s_sites <= 0 or n_sites <= 0:
        return {"error": "insufficient_valid_codons", "codons": used}

    ps = min(0.74, s_diffs / s_sites)
    pn = min(0.74, n_diffs / n_sites)
    ds = -0.75 * math.log(1.0 - (4.0 / 3.0) * ps) if ps > 0 else 0.0
    dn = -0.75 * math.log(1.0 - (4.0 / 3.0) * pn) if pn > 0 else 0.0
    ratio = round(dn / ds, 4) if ds > 1e-6 else None
    return {
        "codons": used,
        "dN": round(dn, 4),
        "dS": round(ds, 4),
        "dN_dS": ratio,
        "syn_diffs": round(s_diffs, 2),
        "nonsyn_diffs": round(n_diffs, 2),
    }


def evaluate_conservation(
    homolog_projects: list[str],
    codon_pair: tuple[str, str] | None = None,
    min_projects: int = 2,
) -> dict[str, Any]:
    unique_projects = sorted({p.strip() for p in homolog_projects if p.strip()})
    dnds = estimate_ng86_dnds(codon_pair[0], codon_pair[1]) if codon_pair else None
    return {
        "independent_project_count": len(unique_projects),
        "independent_projects": unique_projects[:25],
        "meets_project_threshold": len(unique_projects) >= min_projects,
        "dnds": dnds,
        "mmseqs_available": shutil.which("mmseqs") is not None,
    }
