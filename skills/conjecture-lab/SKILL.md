---
name: conjecture-lab
description: >-
  Install and run LBD Research's Conjecture Lab to audit Anthropic's 270 Claude Conjectures,
  run VIA-align reverse-backbone structural red-team controls, scan DNA sequences with Voss FFT
  and LZMA compression novelty, or claim, run, verify, and submit a SHA-256 micro-task receipt PR
  for permanent CRediT / ORCID authorship.
---

# Conjecture Lab Agent Skill

Use this skill when the user wants to explore, audit, red-team, or contribute to **Claude Conjectures** via [LBD-Literature-Based-Discovery/conjecture-lab](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab).

## 1. Install (once)
```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
# Optional on Linux (no root): compiles anthropics/via-align & installs mkdssp >= 4.3
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"
conjecture-lab doctor
```

## 2. Common Workflows

### A. Claim & complete a micro-task in 30 seconds (earns CRediT + ORCID credit)
```bash
conjecture-lab catalog sync
conjecture-lab net next --gpu cpu --track META-02   # or --gpu 8gb / --gpu 24gb
conjecture-lab net run --task <task_id> --orcid <0000-0000-0000-000X>
conjecture-lab net verify --all
conjecture-lab net submit --task <task_id> --dry-run
```
Remove `--dry-run` only after confirming the user wants to open a Pull Request.

### B. Audit a single Claude Conjecture with Bayesian `bits/$` planning
```bash
conjecture-lab audit run --id 4
conjecture-lab pitch --id 4 --sender "<Name>"
```

### C. Run `VIA-align` reverse-backbone & chiral-mirror red-team control
```bash
conjecture-lab struct-redteam --query query.cif --target target_or_dir/
```

### D. Scan DNA/RNA for non-triplet FFT periodicity & alien compression syntax
```bash
conjecture-lab signal --input sequence.fasta
```

## 3. Guardrails
- Never fabricate metrics, copy another contributor's SHA-256 hash, or set `dispute_accepted: true` in a receipt.
- For heavy complexes on <= 8 GB VRAM GPUs, use the exported `*.boltz2.yaml` with `scripts/run_boltz2_cloud.sh` on a 24 GB+ GPU.
- Run `via-align` on untrusted third-party `.cif`/`.pdb` files only inside a sandbox.
- Receipt data committed to `network/receipts/` is public under `CC-BY-4.0`.
