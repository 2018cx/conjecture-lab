<p align="center">
  <img src="docs/banner.svg" alt="Conjecture Lab — LBD Research" width="100%" />
</p>

<h1 align="center">Conjecture Lab</h1>

<p align="center">
  <strong>Open-source AI4Science workbench, zero-dependency MCP server, and GitHub-native 1,620 micro-task network for auditing Anthropic's 270 <em>Claude Conjectures</em>.</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License: Apache-2.0" /></a>
  <a href="CHARTER.md"><img src="https://img.shields.io/badge/Data-CC--BY--4.0-green.svg" alt="Data: CC-BY-4.0" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3776ab.svg" alt="Python 3.11+" /></a>
  <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml"><img src="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://lbd-literature-based-discovery.github.io/conjecture-lab/"><img src="https://img.shields.io/badge/Live_Observatory-8_Tabs-38BDF8.svg" alt="Live Observatory" /></a>
  <a href="https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab"><img src="https://img.shields.io/badge/Codespaces-Open-24292F.svg?logo=github" alt="Open in Codespaces" /></a>
  <a href="https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb"><img src="https://img.shields.io/badge/Colab-Quickstart-F9AB00.svg?logo=googlecolab&logoColor=white" alt="Open in Colab" /></a>
  <a href="#let-your-ai-agent-participate-mcp--agent-skill"><img src="https://img.shields.io/badge/MCP-7_Offline_Tools-A78BFA.svg" alt="MCP Server" /></a>
</p>

<p align="center">
  <a href="README_ZH.md">简体中文</a> ·
  <a href="https://lbd-literature-based-discovery.github.io/conjecture-lab/">Live Observatory</a> ·
  <a href="docs/OPPORTUNITY_MAP.md">Opportunity Map (248 Unclaimed)</a> ·
  <a href="docs/RESONANCE.md">Resonance Graph (120 Blind Spots)</a> ·
  <a href="CONTRIBUTING.md">Contribute</a> ·
  <a href="CHARTER.md">Charter</a>
</p>

**Conjecture Lab** is an open-source Python 3.11+ AI4Science workbench, zero-dependency stdio MCP server, and GitHub-native distributed verification network built for Anthropic's 270 *Claude Conjectures* and `anthropics/via-align`. It runs completely offline with zero API keys on CPU or 8 GB VRAM laptops, surfaces **220 cross-conjecture resonance edges (120 outside official `related` links)** across all 270 cached `page.json` records, and splits every conjecture into deterministic **10–20 minute PR-verified micro-tasks** (`1,620` total) with automated CRediT and ORCID attribution. Compatible with **Claude Code**, **Cursor**, **Codex**, **Antigravity**, and **OpenClaw**.

---

## Before vs After (Static Catalog vs Conjecture Lab)

| Before: Browsing `conjectures.claude.com` + raw `via-align` | After: Conjecture Lab (offline CLI + MCP + 8-tab Observatory) |
| :--- | :--- |
| 270 mostly isolated conjecture cards; cross-section links easy to miss | **220 strong edges** (**157** cross-section, **120** verified blind spots absent from `body.related`) & **12 `META-*` clusters** ([`docs/RESONANCE.md`](docs/RESONANCE.md)) |
| Reversed helical backbones hit `Z ≥ 8` in `via-align`; naive reversal breaks `mkdssp` peptide bonds | Continuous `N ↔ C` retro-backbone + planar `O` (`1.23 Å`) + `x → -x` mirror decoy (`1mbo` vs `1ash`: `z_fwd=17.45`, `z_rev=-0.32`, `ΔZ=+17.77`) |
| Unclear which conjectures labs already claimed vs still open | Daily-synced **Opportunity Map**: **248 unclaimed (91.9%)**, **18 being tested**, **4 supported** ([`docs/OPPORTUNITY_MAP.md`](docs/OPPORTUNITY_MAP.md)) |
| Subjective triage & no cost-aware test ordering | Sagan-calibrated **Bayesian `bits / USD`** planner + interactive What-If simulator |
| No structured agent interface or contributor credit ledger | **7-tool zero-dep stdio MCP server**, `SKILL.md`, **1,620 micro-tasks**, SHA-256 PR verification, `CONTRIBUTORS.md` & `CITATION.cff` auto-updated on merge |

> **Honest boundary:** Conjecture Lab complements — and does not replace — wet-lab validation or `anthropics/via-align` itself. When you only need raw pairwise structural search against large databases, use **`anthropics/via-align`** directly; when you need artifact red-teaming, cross-conjecture blind-spot discovery, Bayesian `bits/$` triage, or collaborative micro-task verification, use **Conjecture Lab**.

---

## Let Your AI Agent Participate (MCP + Agent Skill)

Copy this one-line prompt into **Claude Code**, **Cursor**, **Codex**, **Antigravity**, or **OpenClaw**:

```text
Clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab, install it with uv, run `conjecture-lab quickstart` and `conjecture-lab net next --gpu cpu --track META-06 --ready-only --json`, execute one data-ready micro-task with `net run`, verify the SHA-256 receipt, and show me the PR command before submitting.
```

Or connect the **zero-dependency stdio MCP server** (`conjecture-lab mcp`, MCP `2024-11-05` — **7 offline read-only tools**, median latency **0.8–39.8 ms**):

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

Tools exposed (`conjecture-lab mcp --list-tools`): `get_network_status`, `list_open_tasks`, `get_conjecture`, `get_opportunity_map`, `search_resonance`, `run_offline_audit`, and `analyze_signal`.

Also ships an installable Agent Skill at [`skills/conjecture-lab/SKILL.md`](skills/conjecture-lab/SKILL.md) (`npx skills add LBD-Literature-Based-Discovery/conjecture-lab`), plus [`llms.txt`](llms.txt), [`context7.json`](context7.json), and [`CLAUDE.md`](CLAUDE.md).

---

## Live Findings & High-Signal Unclaimed Targets

### 6 Substantive Starter `T3_dnds_phylo` Receipts (`SUBMITTED`, awaiting independent `0.8×` replication)
All 6 receipts live under [`network/receipts/`](network/receipts/), pass `conjecture-lab net verify --all` (`6/6 PASS`, `0` empty `SKIP` placeholders), and are backed by cached independent BioProjects:

| Task ID | Conjecture Section | Opp Score | Cached PRJ / SRR | Verdict | Independent Projects | Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`conj_138__T3_dnds_phylo`](network/receipts/conj_138__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `41 / 16` | `SUPPORT` | `20` | `SUBMITTED` |
| [`conj_258__T3_dnds_phylo`](network/receipts/conj_258__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `27 / 21` | `SUPPORT` | `20` | `SUBMITTED` |
| [`conj_68__T3_dnds_phylo`](network/receipts/conj_68__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `12 / 10` | `SUPPORT` | `12` | `SUBMITTED` |
| [`conj_257__T3_dnds_phylo`](network/receipts/conj_257__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `8 / 161` | `SUPPORT` | `8` | `SUBMITTED` |
| [`conj_300__T3_dnds_phylo`](network/receipts/conj_300__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `6 / 17` | `SUPPORT` | `6` | `SUBMITTED` |
| [`conj_284__T3_dnds_phylo`](network/receipts/conj_284__T3_dnds_phylo/liubendou.json) | `gene-editors` | **80.6** | `3 / 27` | `SUPPORT` | `3` | `SUBMITTED` |

> **Full 270/270 lab claim scan** ([`docs/OPPORTUNITY_MAP.md`](docs/OPPORTUNITY_MAP.md)): **4** experimentally supported (`#31–#34`, Anthropic), **18** being tested (Anthropic `9`, Johns Hopkins `3`, IBE Spain `2`, UChicago `1`, Indiana U. Bloomington `1`, plus `2` unlisted), and **248 (91.9%) still unclaimed**.  
> **Active Cross-Section Tracks** ([`docs/RESONANCE.md`](docs/RESONANCE.md)): `META-06` (`gene-editors × splicing`: `#230, #288, #284, #58, #150`, anchors `crispr, trna, pyrobaculum, fanzor`), `META-01` (`#90, #98, #255, #216, #78`, anchor `crispr`), `META-03` (`#122, #257, #271, #296, #33`, anchors `coral, nematostella`), `META-02` (`#220, #304, #300, #25, #18`).

---

## Reproducible Offline Benchmarks

All numbers below are generated deterministically on CPU by [`benchmarks/run_benchmarks.py`](benchmarks/run_benchmarks.py) (full raw output in [`benchmarks/results.json`](benchmarks/results.json) & [`benchmarks/README.md`](benchmarks/README.md)):

| Benchmark | Key Measured Result | Runtime |
| :--- | :--- | :---: |
| **Voss FFT 8-bp alien syntax** (`sample_alien_8bp.fasta`, 2,400 bp) | `8-bp SNR = 98.89` vs `3-bp SNR = 1.08` (**91.99×**); vs `sample_phage.fasta` `8-bp SNR = 2.37` (**41.74×**) | `9.45 ms` |
| **Retro-backbone & mirror decoy** (`1mbo.cif`, 153 residues) | Peptide bond `C_k-N_{k+1}` mean `1.3281 Å` / max `1.3835 Å` preserved identically; `0.0` Cα / B-factor / mirror error | `34.68 ms` / `36.10 ms` |
| **`VIA-align` cached decoy control** (`1mbo_A` vs `1ash_A`) | `z_fwd = 17.45`, `z_rev = -0.32` (**`ΔZ = +17.77`**), `z_mirror = 0.27` → `GENUINE_FOLD_PREFERENCE` | cached TSV |
| **Resonance graph** (`270/270` cached, `top_edges=220`) | `4,475` candidate edges → **220 kept** (**157** cross-section = `71.4%`, **120** blind spots = `54.5%`, **12** `META` clusters) | `420.96 ms` |
| **MCP server offline tool calls** (`7` tools) | Mean latency `0.80 ms` (`get_opportunity_map`) to `39.77 ms` (`get_conjecture`) | stdio JSON-RPC |

---

## 4 Ways to Start in Under 60 Seconds

### 1. Browser (Zero Install)
- **Explore**: [Live 8-Tab Observatory](https://lbd-literature-based-discovery.github.io/conjecture-lab/) (bilingual EN/ZH, single-file offline HTML5, zero external CDN)
- **Code in browser**: [Open in GitHub Codespaces](https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab) (`.devcontainer/devcontainer.json` pre-installs Python 3.12 + `uv` + `conjecture-lab`)
- **Notebook**: [Open in Google Colab](https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb)

### 2. Local 30-Second Quickstart
```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Optional on Linux (no root): compile anthropics/via-align & mkdssp >= 4.3
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"

conjecture-lab quickstart   # 30s offline demo (supports --json)
conjecture-lab net status   # live ledger & 152 data-ready CPU T3 tasks
```

### 3. Pick & Submit a Verifiable Micro-Task (`CHARTER.md` Credit)
```bash
conjecture-lab catalog sync
conjecture-lab net next --gpu cpu --track META-06 --ready-only --json
conjecture-lab net run --task <task_id> --orcid 0000-0000-0000-000X
conjecture-lab net verify --all
conjecture-lab net submit --task <task_id> --dry-run   # drop --dry-run to open PR
```

### 4. Core Analysis Commands
```bash
conjecture-lab catalog sync-details --concurrency 6
conjecture-lab catalog opportunities --json
conjecture-lab resonance --min-score 0.22 --json
conjecture-lab audit run --id 4 && conjecture-lab pitch --id 4 --sender "Your Name"
conjecture-lab struct-redteam --query query.cif --target target_or_dir/
conjecture-lab signal --input data/samples/sample_alien_8bp.fasta
conjecture-lab discover run --input data/samples/sample_phage.fasta --profile phage_gazing --max-windows 6 --offline
conjecture-lab observatory build
```

For heavy protein/nucleic-acid complexes on **8 GB VRAM laptops**, `audit run` automatically exports `*.boltz2.yaml` and `*.afserver.json` bundles ready for `bash scripts/run_boltz2_cloud.sh` on any 24 GB+ cloud GPU.

---

## 3-Rung Contributor Ladder & Governance

| Rung | Effort & Hardware | Recommended Tasks | Credit |
| :---: | :--- | :--- | :--- |
| **1. First PR** | `5–10 min · Browser / CPU` | `T1_lit_audit` or `T5_via_decoy` | `1.0×` initial · `0.8×` replication · auto-invite to org |
| **2. Core Analyst** | `10–20 min · CPU / 8 GB GPU` | Data-ready `T3_dnds_phylo` (`152` ready!), `T2_sra_contam`, code/profile PRs | `12–15 pts` · **Tier 2 Co-Author** at `≥ 50 pts` or 1 full conjecture |
| **3. Heavy Compute / Lead** | `30+ min · 24 GB+ Cloud GPU` | `T4_boltz2_fold`, `T6_ala_md`, or claim a `META-*` Track Lead | `18–25 pts` · **Tier 3 Track Lead** |

**Anti-farming & integrity rules** (enforced by CI): `1.0×` initial · `0.8×` first independent replication · `0.1×` extra duplicates · `0.2×` conflicting replication (`DISPUTED`) · **`2.0×` steward-accepted falsification**. Empty `SKIP` runs are blocked from scoring; PR author must match receipt filename. Full rules, licensing, and honest grant/IP boundaries are in [`CHARTER.md`](CHARTER.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).

Want to join first or lead a cluster? Open a [`[Join]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md), [`[Claim]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=claim_task.md), or [`[Track Lead]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=track_lead.md) issue. Demo tape source: [`assets/demo.tape`](assets/demo.tape).

---

## Security, Citation & License
- Not affiliated with Anthropic. Integrates upstream [anthropics/via-align](https://github.com/anthropics/via-align) (`Apache-2.0`) and reads the public [Claude Conjectures](https://conjectures.claude.com) catalog.
- Per upstream `via-align` guidance, run untrusted third-party `.cif`/`.pdb` files or prebuilt indexes inside a sandbox/container. See [`SECURITY.md`](SECURITY.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- Cite via [`CITATION.cff`](CITATION.cff) (auto-updated on every merged receipt PR). Code: [`Apache-2.0`](LICENSE) · Receipts & benchmark data: `CC-BY-4.0`.
