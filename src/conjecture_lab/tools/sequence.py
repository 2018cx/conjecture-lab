"""Sequence parsing, basic genomics statistics, and NCBI/UniProt fetchers."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import httpx
from Bio import SeqIO


STOP_CODONS = {"TAA", "TAG", "TGA"}


@dataclass
class FastaEntry:
    id: str
    description: str
    sequence: str


def read_fasta(path: Path) -> list[FastaEntry]:
    entries: list[FastaEntry] = []
    with path.open("r", encoding="utf-8") as fh:
        for rec in SeqIO.parse(fh, "fasta"):
            entries.append(
                FastaEntry(
                    id=str(rec.id),
                    description=str(rec.description),
                    sequence=str(rec.seq).upper(),
                )
            )
    return entries


def write_fasta(entries: list[tuple[str, str]], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for header, seq in entries:
            fh.write(f">{header}\n")
            for i in range(0, len(seq), 80):
                fh.write(seq[i : i + 80] + "\n")
    return path


def gc_content(seq: str) -> float:
    s = [c for c in seq.upper() if c in "ACGT"]
    if not s:
        return 0.0
    gc = sum(1 for c in s if c in "GC")
    return gc / len(s)


def shannon_kmer_entropy(seq: str, k: int = 3) -> float:
    s = seq.upper().replace("U", "T")
    if len(s) < k:
        return 0.0
    kmers = [s[i : i + k] for i in range(len(s) - k + 1) if set(s[i : i + k]) <= set("ACGT")]
    if not kmers:
        return 0.0
    total = len(kmers)
    counts = Counter(kmers)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


def direct_repeat_density(seq: str, k: int = 12, min_occ: int = 3) -> tuple[float, int]:
    """Detect CRISPR/FRIDGE-like short direct repeat enrichment inside a window."""
    s = seq.upper()
    if len(s) < k:
        return 0.0, 0
    counts: Counter[str] = Counter()
    for i in range(len(s) - k + 1):
        km = s[i : i + k]
        if set(km) <= set("ACGT") and len(set(km)) >= 3:
            counts[km] += 1
    repeated_positions = sum(c for c in counts.values() if c >= min_occ)
    distinct_repeats = sum(1 for c in counts.values() if c >= min_occ)
    return repeated_positions / max(1, len(s) - k + 1), distinct_repeats


def stop_codon_and_orf_stats(seq: str) -> dict[str, float]:
    """Fast 3-frame stop codon density and longest ATG->STOP ORF summary."""
    s = seq.upper().replace("U", "T")
    stops = 0
    codons = 0
    longest_orf = 0
    short_orfs = 0
    for frame in range(3):
        in_orf = -1
        for i in range(frame, len(s) - 2, 3):
            cod = s[i : i + 3]
            if not set(cod) <= set("ACGT"):
                in_orf = -1
                continue
            codons += 1
            if cod == "ATG" and in_orf == -1:
                in_orf = i
            elif cod in STOP_CODONS:
                stops += 1
                if in_orf != -1:
                    orf_len = (i + 3) - in_orf
                    if orf_len > longest_orf:
                        longest_orf = orf_len
                    if 60 <= orf_len <= 300:
                        short_orfs += 1
                    in_orf = -1
    return {
        "stop_codon_rate": round(stops / max(1, codons), 4),
        "longest_orf_bp": float(longest_orf),
        "short_orf_count": float(short_orfs),
    }


def fetch_uniprot_fasta(accession: str, timeout: float = 20.0) -> str:
    url = f"https://rest.uniprot.org/uniprotkb/{accession}.fasta"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
        return resp.text


def fetch_ncbi_fasta(
    accession: str,
    db: str = "nuccore",
    email: str = "researcher@example.com",
    api_key: str = "",
    timeout: float = 25.0,
) -> str:
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    params = {
        "db": db,
        "id": accession,
        "rettype": "fasta",
        "retmode": "text",
        "email": email,
    }
    if api_key:
        params["api_key"] = api_key
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url, params=params)
        resp.raise_for_status()
        return resp.text
