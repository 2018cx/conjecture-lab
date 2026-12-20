# Changelog

All notable changes to **Conjecture Lab** are documented in this file.

## [0.5.0] - 2026-12-20

### Added
- **Zero-dependency Stdio MCP Server (`conjecture-lab mcp`)**: Native JSON-RPC 2.0 (`2024-11-05`) server exposing 7 offline tools (`get_network_status`, `list_open_tasks`, `get_conjecture`, `get_opportunity_map`, `search_resonance`, `run_offline_audit`, `analyze_signal`) for Claude Code, Cursor, Antigravity, Codex, and OpenClaw.
- **Zero-Install Onboarding**: Added `.devcontainer/devcontainer.json` (GitHub Codespaces), `notebooks/conjecture_lab_quickstart.ipynb` (Google Colab), `conjecture-lab quickstart`, `conjecture-lab net status`, `--ready-only`, and `--json` output across core CLI commands.
- **Interactive Bilingual Observatory V2**: 8-tab zero-CDN single-file HTML5 Research Cabin with EN / 中文 toggle, Overview & Live Receipts landing tab, stratified 160-task Bounty Board (`T1–T6` across CPU / 8GB / 24GB), slide-over Task Drawer (1-click CLI copy, pre-filled GitHub Claim Issue, MCP prompt, `#tab=net&task=` deep links), Star Map zoom/pan/auto-scaled `fMin` slider, SEO/OpenGraph/JSON-LD, and automatic `docs/observatory_snapshot.json` fallback for GitHub Pages and fresh clones.
- **Reproducible Offline Benchmarks**: Added `benchmarks/run_benchmarks.py`, `benchmarks/results.json`, and `benchmarks/README.md` (Voss FFT 8-bp 91.99× SNR contrast, retro-backbone 1.3281 Å peptide-bond continuity, 270-conjecture resonance graph in 421 ms, and MCP tool latencies).
- **AI & Community Discovery Assets**: Global English flagship `README.md` + `README_ZH.md`, rewritten `CONTRIBUTING.md`, `context7.json`, `docs/social-preview.{svg,png}`, `assets/demo.tape`, `.github/ISSUE_TEMPLATE/claim_task.md`, and PyPI Trusted Publishing workflow (`.github/workflows/publish-pypi.yml`).

### Fixed
- **Anti-Gaming `SKIP` Receipt Guard**: `runner.py` now returns `mode="needs_input"` instead of packing empty `INCONCLUSIVE` receipts when `T2`/`T3`/`T5` gates hit `SKIP`; `verify.py` and `ledger.py` flag zero-signal `SKIP` receipts and award `0` points.
- **Canonical Starter Receipts & META Cluster Alignment**: Replaced 4 empty `SKIP` starter receipts with 6 substantive multi-BioProject `T3_dnds_phylo` `SUPPORT` receipts (`#138`, `#258`, `#68`, `#257`, `#300`, `#284`), cleared stale `meta_cluster` drift in `network/registry.jsonl`, unified default `top_edges=220`, and guarded filtered CLI runs from clobbering the live resonance cache.
- **Path Sanitization & Fresh-Clone Snapshot Fallback**: Relativized local paths in `docs/observatory_snapshot.json` and enabled snapshot fallback in `cli.py` (`resonance`, `catalog opportunities`) and `observatory.py`.

## [0.4.0] - 2026-12-19

### Added
- LBD Research consortium charter (`CHARTER.md`), 1,620-micro-task network (`network/`), automated receipt verification & attribution ledger (`CONTRIBUTORS.md`, `CITATION.cff`), full 270-conjecture scan (`docs/OPPORTUNITY_MAP.md`, `docs/RESONANCE.md`), and initial GitHub Pages Observatory.
