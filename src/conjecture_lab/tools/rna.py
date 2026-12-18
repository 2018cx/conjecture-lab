"""RNA secondary structure helpers: optional RNAfold plus pure-Python inverted-repeat scan."""

from __future__ import annotations

import shutil
import subprocess
from typing import Any


_COMP = str.maketrans("ACGTUacgtu", "TGCAAtgcaa")


def revcomp(seq: str) -> str:
    return seq.translate(_COMP)[::-1]


def scan_inverted_repeats(
    seq: str,
    min_stem: int = 8,
    min_loop: int = 3,
    max_loop: int = 40,
    max_hits: int = 50,
) -> list[dict[str, Any]]:
    """Lightweight exact stem-loop / inverted-repeat finder (zero external binaries)."""
    s = seq.upper().replace("U", "T")
    n = len(s)
    hits: list[dict[str, Any]] = []
    # Index k-mers of length min_stem
    idx: dict[str, list[int]] = {}
    for i in range(0, max(0, n - min_stem + 1)):
        km = s[i : i + min_stem]
        if set(km) <= set("ACGT"):
            idx.setdefault(km, []).append(i)
    for km, positions in idx.items():
        rc = revcomp(km)
        if rc not in idx:
            continue
        partners = idx[rc]
        for p in positions:
            for q in partners:
                loop = q - (p + min_stem)
                if min_loop <= loop <= max_loop:
                    lp = p
                    stem = min_stem
                    while (
                        lp - 1 >= 0
                        and q + stem < n
                        and s[lp - 1] == revcomp(s[q + stem])
                        and stem < 60
                    ):
                        lp -= 1
                        stem += 1
                    hits.append(
                        {
                            "start": lp,
                            "end": q + stem,
                            "stem_len": stem,
                            "loop_len": q - (lp + stem),
                            "stem_seq": s[lp : lp + stem],
                        }
                    )
                    if len(hits) >= max_hits:
                        return sorted(hits, key=lambda h: -h["stem_len"])
    # Deduplicate overlapping by (start, end)
    uniq = {(h["start"], h["end"]): h for h in hits}
    return sorted(uniq.values(), key=lambda h: -h["stem_len"])[:max_hits]


def run_rnafold(rna_seq: str) -> dict[str, Any]:
    seq = rna_seq.strip().upper().replace("T", "U")
    bin_path = shutil.which("RNAfold")
    if not bin_path:
        ir = scan_inverted_repeats(seq, min_stem=6, max_loop=30, max_hits=10)
        return {
            "engine": "pure_python_ir",
            "mfe_kcal_mol": None,
            "structure": None,
            "hairpin_count": len(ir),
            "top_hairpins": ir[:5],
        }
    proc = subprocess.run(
        [bin_path, "--noPS"],
        input=seq + "\n",
        capture_output=True,
        text=True,
        timeout=30,
    )
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip()]
    struct = ""
    mfe = None
    if len(lines) >= 2:
        parts = lines[1].rsplit(" (", 1)
        struct = parts[0].strip()
        if len(parts) == 2:
            try:
                mfe = float(parts[1].rstrip(")").strip())
            except ValueError:
                pass
    return {
        "engine": "RNAfold",
        "mfe_kcal_mol": mfe,
        "structure": struct,
    }
