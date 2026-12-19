# CLAUDE.md — Conjecture Lab (LBD Research)

This repository is part of **LBD Research** (`LBD-Literature-Based-Discovery`). See [AGENTS.md](AGENTS.md) for local workspace rules and [CHARTER.md](CHARTER.md) for consortium governance.

## Quick Commands
- Setup venv: `uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -e ".[dev]"`
- Build `via-align` + `mkdssp` (no root, Linux): `bash scripts/setup_tools.sh`
- Doctor: `.venv/bin/conjecture-lab doctor`
- Tests: `.venv/bin/pytest -v`
- Sync catalog & details: `.venv/bin/conjecture-lab catalog sync && .venv/bin/conjecture-lab catalog sync-details --concurrency 6`
- Pick a micro-task: `.venv/bin/conjecture-lab net next --gpu cpu --track META-02`
- 30-second run & pack: `.venv/bin/conjecture-lab net run --task <task_id> --orcid <orcid>`
- Verify receipts: `.venv/bin/conjecture-lab net verify --all`
- Rebuild Observatory: `.venv/bin/conjecture-lab observatory build`

## Hard Constraints
1. Do not run heavy structure-folding models locally on <= 8 GB VRAM GPUs; export `*.boltz2.yaml` / `*.afserver.json` via `audit run` and execute on cloud GPUs with `scripts/run_boltz2_cloud.sh`.
2. Never run upstream `via-align` on untrusted third-party `.cif`/`.pdb` files outside a sandbox.
3. Never commit `.env`, secrets, raw `.cif`/`.pdb`/`.fastq` binaries, or `dispute_accepted: true` inside receipt files.
4. Keep `network/receipts/<task_id>/<github_handle>.json` strictly matched to the PR author's handle (enforced by CI).
