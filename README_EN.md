<p align="center">
  <img src="docs/banner.svg" alt="Conjecture Lab — LBD Research" width="100%" />
</p>

# Conjecture Lab

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab.svg)](pyproject.toml)
[![CI](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml)

[中文文档](README.md)

A unified **personal AI4Science workbench & GitHub-native distributed verification network** for Anthropic's open *Claude Conjectures* catalog (270 candidate biological discoveries) and `VIA-align`. Combines a **6-gate Bayesian dry-lab auditor**, a **4-layer mini agentic discovery engine**, and **1,620 verifiable micro-bounties** — **works offline with zero API keys and is friendly to 8 GB VRAM laptops**.

> **🤝 Join the LBD Consortium in 30 Seconds — Every Merged PR Earns Permanent Credit!**  
> Hosted by **LBD Research (*Literature-Based & Biological Discovery*)**. All 270 conjectures are split into **1,620 deterministic 10–20 min micro-tasks** (team up per paper track via `--track META-02`). Every merged PR carrying a `SHA-256` receipt is author-checked & verified by GitHub Actions, scored (**`1.0×` initial · `0.8×` independent replication · `2.0×` accepted falsification**), and written straight into [CONTRIBUTORS.md](CONTRIBUTORS.md), [CITATION.cff](CITATION.cff), and the [live Observatory](https://lbd-literature-based-discovery.github.io/conjecture-lab/). See [CHARTER.md](CHARTER.md) and [org-profile/](org-profile/README.md).
> ```bash
> conjecture-lab net next --gpu cpu --track META-02
> conjecture-lab net run --task conj_4__T1_lit_audit --orcid 0000-0000-0000-000X
> conjecture-lab net submit --task conj_4__T1_lit_audit            # Opens PR; auto-invited to the org once merged!
> ```
> Want to join first? [**Open a `[Join]` issue**](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md).

---

## Key Innovations

1. **Cross-Conjecture Resonance Graph & Opportunity Map** (`resonance`, `catalog sync-details`, `catalog opportunities`)
   - Links isolated conjectures via IDF-weighted rare terms, shared italic taxa/entities, shared `PRJNA`/`GCA` accessions, and **complementary mechanistic bridges** (`tRNA ↔ synthetase`, `repeat ↔ nuclease`, `intein ↔ retrotransposon`).
   - Distinguishes `official_known` vs `verified_blind_spot` (both details cached and absent from `body.related`) vs `unverified_blind_spot`, clustering cross-section **Meta-Conjectures**.
   - Politely caches all 270 `page.json` files with bounded concurrency and resume, extracting lab claim status to rank **unclaimed, high-evidence targets** for the $120K grant program.
2. **`VIA-align` Reverse-Backbone & Chiral-Mirror Red-Team Control** (`struct-redteam`)
   - Directly targets the known false-positive mode documented in `anthropics/via-align` (helical/repetitive backbones read backwards frequently achieve high Z-scores).
   - Builds **geometrically continuous retro-backbone decoys**: reverses residue order along the exact C-alpha trace while swapping `N ↔ C` and reconstructing planar carbonyl `O` (1.23 Å) so `mkdssp >= 4.3` assigns continuous secondary structure without spurious chain breaks, preserving exact decimal B-factors (pLDDT), plus optional `x → -x` chiral-mirror decoys.
   - Computes `ΔZ = z_fwd - z_rev`, exports an enriched TSV, and feeds straight into Gate 5 & Bayesian likelihood-ratio updating.
3. **Information-Theoretic & Voss FFT "Alien Syntax" Scanner** (`signal`, `discover` Layer 0)
   - `zlib`/`lzma` conditional compression novelty (NCD, **domain-agnostic**).
   - **Voss-indicator FFT periodicity spectrum** to spot **non-triplet (5/8/16-bp) peaks** vs canonical 3-bp coding SNR.
   - Chargaff's second parity rule violation (PR2) and CGR 4-mer fingerprint.
4. **Bayesian Falsification Engine & `bits/$` Planner** (`audit`, `pitch`)
   - Sagan-calibrated priors (*extraordinary claims require extraordinary evidence*), per-gate likelihood ratios, and red-team updates.
   - Ranks remaining dry-lab, cloud-GPU, and wet-lab assays by **Expected Information Gain per Dollar (`EIG bits / USD`)**.
   - `pitch` generates ready-to-send EN/ZH PI cold emails and a 1-page $120K grant co-application skeleton.
5. **5-Seat Scientific Tribunal & Zero-Dependency HTML5 Observatory** (`discover` Layer 3, `observatory build`)
   - Five distinct seats: `Advocate`, `Skeptic` (5-question veto), `Artifact Hunter`, `Evolutionist`, and `Analogy Hunter` (proposing synthetic-biology/engineering spin-offs even if the natural claim fails).
   - Outputs a single-file, offline HTML5 observatory with 6 tabs: Resonance Star Map, Meta-Conjectures, interactive Bayesian What-If simulator, FFT/NCD oscilloscope, Discovery Tribunal, and Opportunity Map.

---

## Quick Start

```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab

uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Optional (recommended on Linux): build anthropics/via-align & install mkdssp >= 4.3 without root
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"

# Optional: configure 3-tier LLM routing (OpenAI-compat / DeepSeek / OpenRouter / Gemini / Ollama / Anthropic)
cp .env.example .env

conjecture-lab doctor
```

## Example Workflow

```bash
conjecture-lab catalog sync
conjecture-lab catalog sync-details --concurrency 6
conjecture-lab catalog opportunities
conjecture-lab resonance --min-score 0.22

conjecture-lab audit run --id 4
conjecture-lab pitch --id 4 --sender "Your Name"
conjecture-lab struct-redteam --query query.cif --target target_or_dir/

conjecture-lab signal --input data/samples/sample_alien_8bp.fasta
conjecture-lab discover run --input data/samples/sample_phage.fasta --profile phage_gazing --max-windows 6 --offline
conjecture-lab discover calibrate --dataset data/samples/calibration_set.json

conjecture-lab observatory build
# Open data/runs/observatory/index.html in your browser
```

For heavy protein/nucleic-acid complexes on 8 GB VRAM laptops, `audit run` automatically exports `*.boltz2.yaml` and `*.afserver.json` bundles ready for `bash scripts/run_boltz2_cloud.sh` on any 24 GB+ cloud GPU.

## Security & License
- Not affiliated with Anthropic. Integrates upstream [anthropics/via-align](https://github.com/anthropics/via-align) (Apache-2.0) and reads the public [Claude Conjectures](https://conjectures.claude.com) catalog.
- Per upstream `via-align` guidance, run untrusted third-party structure files or prebuilt indexes inside a sandbox/container.
- Licensed under [Apache-2.0](LICENSE).
