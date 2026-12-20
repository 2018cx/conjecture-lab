---
name: conjecture-lab
description: >-
  Install, query, and run LBD Research's Conjecture Lab via CLI or zero-dependency stdio MCP server
  to audit Anthropic's 270 Claude Conjectures, run VIA-align reverse-backbone structural red-team
  controls, scan DNA sequences with Voss FFT and LZMA compression novelty, inspect cross-section
  resonance blind spots, or claim, execute, verify, and submit a SHA-256 micro-task receipt PR for
  permanent CRediT / ORCID authorship.
---

# Conjecture Lab Agent Skill

Use this skill when the user wants to explore, audit, red-team, or contribute to Anthropic's 270 *Claude Conjectures* via [LBD-Literature-Based-Discovery/conjecture-lab](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab).

## 1. Zero-Install MCP Server (Claude Code / Cursor / Antigravity / Codex / OpenClaw)

Add to your host MCP config:
```json
{
  "mcpServers": {
    "conjecture-lab": {
      "command": "conjecture-lab",
      "args": ["mcp"]
    }
  }
}
```

Inspect available tools anytime with `conjecture-lab mcp --list-tools`. All 7 tools run safely offline on CPU:
- `get_network_status` — Ledger progress, track counts, open tasks by hardware & task type.
- `list_open_tasks` — Filter open tasks (`hardware`, `track`, `task_type`, `ready_only`, `limit`) with exact CLI commands.
- `get_conjecture` — Cached details, outcome status/org, BioProjects/SRRs, top resonance neighbors, linked tasks.
- `get_opportunity_map` — Unclaimed high-signal targets & lab claim counts.
- `search_resonance` — Search cross-section edges, verified blind spots, and `META-*` clusters.
- `run_offline_audit` — Deterministic Bayesian + gate audit returning posterior, Bayes factor, and `bits/$` next step.
- `analyze_signal` — Voss FFT periodicity spectrum + LZMA/zlib NCD + Chargaff PR2 scan.

## 2. Install CLI (once)
```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"
# Optional on Linux (no root): compiles anthropics/via-align & installs mkdssp >= 4.3
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"
conjecture-lab quickstart
```

## 3. Common Workflows

### A. Claim & complete a data-ready micro-task (earns CRediT + ORCID credit)
```bash
conjecture-lab catalog sync
conjecture-lab net status --json
conjecture-lab net next --gpu cpu --track META-06 --ready-only --json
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

### D. Scan DNA/RNA for non-triplet FFT periodicity & compression novelty
```bash
conjecture-lab signal --input sequence.fasta
```

### E. Query Opportunity Map & Resonance Graph as JSON
```bash
conjecture-lab catalog opportunities --json
conjecture-lab resonance --min-score 0.22 --json
```

## 4. Guardrails
- Always use `--ready-only` on `net next` when picking `T3_dnds_phylo` tasks so conjectures have cached BioProjects (`>= 2`).
- Never submit empty `SKIP` receipts, fabricate metrics, copy another contributor's SHA-256 hash, or set `dispute_accepted: true`.
- Never run heavy structure folding on `<= 8 GB` VRAM GPUs; export `*.boltz2.yaml` for `scripts/run_boltz2_cloud.sh` on a 24 GB+ GPU.
- Run `via-align` on untrusted third-party `.cif`/`.pdb` files only inside a sandbox.
- Receipt data committed to `network/receipts/` is public under `CC-BY-4.0`; code is `Apache-2.0`.
