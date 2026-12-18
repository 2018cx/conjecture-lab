"""Structure tools: VIA-align wrapper, ESMFold/AlphaFold DB helpers, and Boltz-2/AF3 job exporter."""

from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import httpx
import yaml


def resolve_via_align(configured: Path | None = None) -> Path | None:
    candidates = []
    if configured:
        candidates.append(configured)
    which = shutil.which("via-align")
    if which:
        candidates.append(Path(which))
    for c in candidates:
        if c.exists() and os.access(c, os.X_OK):
            return c
    return None


def resolve_mkdssp(via_align_bin: Path | None = None) -> Path | None:
    if via_align_bin:
        beside = via_align_bin.parent / "mkdssp"
        if beside.exists() and os.access(beside, os.X_OK):
            return beside
    which = shutil.which("mkdssp")
    return Path(which) if which else None


def via_align_status(configured: Path | None = None) -> dict[str, Any]:
    va = resolve_via_align(configured)
    dssp = resolve_mkdssp(va)
    info: dict[str, Any] = {
        "via_align": str(va) if va else None,
        "mkdssp": str(dssp) if dssp else None,
        "ready": bool(va and dssp),
        "version_output": "",
    }
    if va:
        env = os.environ.copy()
        env["PATH"] = f"{va.parent}:{env.get('PATH', '')}"
        proc = subprocess.run([str(va), "version"], capture_output=True, text=True, env=env)
        info["version_output"] = (proc.stdout + proc.stderr).strip()
    return info


def parse_via_align_tsv(tsv_path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with tsv_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for r in reader:
            def _f(key: str, default: float | None = None) -> float | None:
                val = (r.get(key) or "").strip().rstrip("%")
                if not val or val == "-":
                    return default
                try:
                    return float(val)
                except ValueError:
                    return default

            score = _f("score")
            z = _f("z")
            spz = _f("score_plus_z")
            if spz is None:
                spz = _f("score+z")
            rows.append(
                {
                    "query": (r.get("query") or "").strip(),
                    "target": (r.get("target") or "").strip(),
                    "score": score,
                    "z": z,
                    "score_plus_z": spz,
                    "aligned": int(_f("aligned", 0) or 0),
                    "cover": _f("cover", 0.0) or 0.0,
                    "rmsd": _f("rmsd"),
                    "identity": _f("identity"),
                    "query_length": int(_f("query_length") or _f("q_len") or 0),
                    "target_length": int(_f("target_length") or _f("t_len") or 0),
                }
            )
    return rows


def run_via_align(
    query_path: Path,
    target_path: Path,
    out_tsv: Path,
    via_align_bin: Path | None = None,
    min_z: float | None = None,
    max_hits: int | None = None,
    threads: int = 8,
) -> list[dict[str, Any]]:
    va = resolve_via_align(via_align_bin)
    if not va:
        raise FileNotFoundError("via-align binary not found. Run scripts/setup_tools.sh.")
    dssp = resolve_mkdssp(va)
    if not dssp:
        raise FileNotFoundError("mkdssp >= 4.3 not found. Install dssp or run scripts/setup_tools.sh.")

    out_tsv.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(va), str(query_path), str(target_path), "-o", str(out_tsv), "--threads", str(threads)]
    if min_z is not None:
        cmd.extend(["--min-z", str(min_z)])
    if max_hits is not None:
        cmd.extend(["--max-hits", str(max_hits)])
    env = os.environ.copy()
    env["PATH"] = f"{va.parent}:{env.get('PATH', '')}"
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"via-align failed (rc={proc.returncode}): {proc.stderr or proc.stdout}")
    return parse_via_align_tsv(out_tsv) if out_tsv.exists() else []


def run_via_align_allvsall(
    folder: Path,
    out_tsv: Path,
    via_align_bin: Path | None = None,
    min_z: float = 4.0,
    threads: int = 8,
) -> list[dict[str, Any]]:
    va = resolve_via_align(via_align_bin)
    if not va:
        raise FileNotFoundError("via-align binary not found.")
    out_tsv.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(va), str(folder), "-o", str(out_tsv), "--min-z", str(min_z), "--threads", str(threads)]
    env = os.environ.copy()
    env["PATH"] = f"{va.parent}:{env.get('PATH', '')}"
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"via-align allvsall failed: {proc.stderr or proc.stdout}")
    return parse_via_align_tsv(out_tsv) if out_tsv.exists() else []


def export_boltz2_job(
    out_dir: Path,
    job_name: str,
    protein_seq: str,
    rna_seq: str | None = None,
    dna_seq: str | None = None,
    ligand_smiles: list[str] | None = None,
) -> Path:
    """Export a Boltz-2 YAML config suitable for 24GB+ cloud GPUs (and AlphaFold Server JSON)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    sequences: list[dict[str, Any]] = [{"protein": {"id": "A", "sequence": protein_seq.strip().upper()}}]
    next_id = ord("B")
    if rna_seq:
        sequences.append({"rna": {"id": chr(next_id), "sequence": rna_seq.strip().upper().replace("T", "U")}})
        next_id += 1
    if dna_seq:
        sequences.append({"dna": {"id": chr(next_id), "sequence": dna_seq.strip().upper().replace("U", "T")}})
        next_id += 1
    properties: list[dict[str, Any]] = []
    for smi in ligand_smiles or []:
        cid = chr(next_id)
        sequences.append({"ligand": {"id": cid, "smiles": smi.strip()}})
        properties.append({"affinity": {"binder": cid}})
        next_id += 1

    payload: dict[str, Any] = {"version": 1, "sequences": sequences}
    if properties:
        payload["properties"] = properties
    yaml_path = out_dir / f"{job_name}.boltz2.yaml"
    yaml_path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")

    # Also write AlphaFold Server compatible JSON skeleton
    af_seqs: list[dict[str, Any]] = [
        {"proteinChain": {"sequence": protein_seq.strip().upper(), "count": 1}}
    ]
    if rna_seq:
        af_seqs.append({"rnaSequence": {"sequence": rna_seq.strip().upper().replace("T", "U"), "count": 1}})
    if dna_seq:
        af_seqs.append({"dnaSequence": {"sequence": dna_seq.strip().upper().replace("U", "T"), "count": 1}})
    af_json = [{"name": job_name, "modelSeeds": [], "sequences": af_seqs}]
    (out_dir / f"{job_name}.afserver.json").write_text(
        json.dumps(af_json, indent=2), encoding="utf-8"
    )
    return yaml_path


def predict_esmfold_api(protein_seq: str, out_pdb: Path, timeout: float = 60.0) -> Path:
    """Call public ESMFold Atlas endpoint for short monomers (<= 400 aa)."""
    seq = protein_seq.strip().upper()
    if len(seq) > 400:
        raise ValueError("ESMFold public API only accepts sequences <= 400 aa.")
    url = "https://api.esmatlas.com/foldSequence/v1/pdb/"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.post(url, content=seq.encode("ascii"))
        resp.raise_for_status()
    out_pdb.parent.mkdir(parents=True, exist_ok=True)
    out_pdb.write_text(resp.text, encoding="utf-8")
    return out_pdb


def fetch_alphafold_cif(uniprot_acc: str, out_dir: Path, timeout: float = 30.0) -> Path:
    url = f"https://alphafold.ebi.ac.uk/files/AF-{uniprot_acc}-F1-model_v4.cif"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"AF-{uniprot_acc}-F1.cif"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
    out_path.write_bytes(resp.content)
    return out_path
