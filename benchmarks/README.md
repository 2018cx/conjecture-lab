# Reproducible Offline Benchmarks

Deterministic, CPU-only benchmarks covering Conjecture Lab's core scientific detectors, structural red-team decoy generator, cross-section resonance graph, and zero-dependency MCP server latency.

## Reproduce

```bash
source .venv/bin/activate
python benchmarks/run_benchmarks.py
```

Raw machine-readable output is saved to [`results.json`](./results.json).

**Recorded Environment** (`conjecture-lab v0.4.0`):
- Python `3.12.16`
- `Linux-7.2.15+kali-amd64-x86_64-with-glibc2.43`
- CPU-only (zero GPU, zero external API calls)

---

## 1. Voss 4-Channel FFT Periodicity (`analyze_dna_signal`)

| Sample | Length (bp) | 8-bp SNR | 4-bp SNR | 2-bp SNR | 3-bp SNR | Non-Triplet Ratio | Anomaly Flag Triggered | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| `data/samples/sample_alien_8bp.fasta` | 2,400 | **98.888** | 110.476 | 138.797 | 1.075 | **129.113** | Yes (`non_triplet_period_peak`) | 9.45 ms |
| `data/samples/sample_phage.fasta` | 16,000 | 2.369 | 3.817 | 4.894 | 0.655 | 4.894 | No (`[]`) | 25.17 ms |

- **8-bp SNR vs 3-bp coding baseline (alien sample):** **91.99×** (`98.888 / 1.075`).
- **8-bp SNR contrast (alien vs phage control):** **41.74×** (`98.888 / 2.369`).
- **Harmonic note:** An 8-bp periodic repeat naturally generates strong FFT harmonics at divisor periods (`2 bp`, `4 bp`, `8 bp`). Always inspect `period_snr[8]` alongside `dominant_period`.

---

## 2. Retro-Backbone & Chiral-Mirror Decoy Generator (`struct_redteam.py`)

Measured on `vendor/via-align/example/1mbo.cif` (153 residues, myoglobin):

| Metric | Original | Reversed (retro-backbone) | Mirror (enantiomer) |
| --- | ---: | ---: | ---: |
| Residue count | 153 | 153 | 153 |
| Mean peptide bond `C_k - N_{k+1}` (Å) | 1.3281 | **1.3281** | **1.3281** |
| Max peptide bond `C_k - N_{k+1}` (Å) | 1.3835 | **1.3835** | **1.3835** |
| Runtime (ms) | — | **34.68 ms** | **36.10 ms** |

- `max_ca_trace_error_A`: **`0.0`**
- `max_nc_swap_error_A`: **`0.0`**
- `max_bfactor_delta`: **`0.0`**
- `max_mirror_x_error_A`: **`0.0`**

**Cached VIA-align Red-Team Control** (`data/runs/struct_redteam/srd_20261218_210620/redteam_summary.tsv`):
- Pair: `1mbo_A` vs `1ash_A` (`15.1%` identity, `2.0 Å` RMSD, `139` aligned residues, `90.8%` coverage)
- Scores: `z_fwd = 17.45`, `z_rev_pair = -0.32`, `z_mir_pair = 0.27`, **`delta_z_pair = +17.77`**
- Verdict: **`GENUINE_FOLD_PREFERENCE`**

---

## 3. Resonance Graph & Verified Blind-Spot Yield

Measured live from local DuckDB (`top_edges=220`, `min_score=0.22`):

| Metric | Value |
| --- | ---: |
| Cached conjectures (`n_nodes` / `n_cached_details`) | **270 / 270** |
| Candidate edges scanned | **4,475** |
| Top resonance edges kept | **220** |
| Cross-section edges | **157 (71.4%)** |
| Verified blind-spot edges (not in official `related`) | **120 (54.5%)** |
| Shared accession edges (`PRJ*`/`SRR*`/`GCA*`/`GCF*`) | **90** |
| Meta-Conjecture clusters | **12** |
| Full graph build runtime | **420.96 ms** |

Highlighted clusters:
- **`META-01`**: `['90', '98', '255', '216', '78']` | anchors: `['crispr']`
- **`META-02`**: `['220', '304', '300', '25', '18']` | anchors: `[]`
- **`META-03`**: `['122', '257', '271', '296', '33']` | anchors: `['coral', 'nematostella']`
- **`META-06`**: `['230', '288', '284', '58', '150']` | anchors: `['crispr', 'trna', 'pyrobaculum', 'fanzor']`

---

## 4. Zero-Dependency MCP Server Tool Latency

Averaged over 5 warm in-process calls per tool (`conjecture_lab.mcp_server.call_tool`):

| Tool | Mean (ms) | Min (ms) | Max (ms) | Payload (bytes) |
| --- | ---: | ---: | ---: | ---: |
| `get_opportunity_map` | **0.80 ms** | 0.77 ms | 0.88 ms | 10,790 B |
| `search_resonance` | **1.20 ms** | 1.12 ms | 1.31 ms | 30,912 B |
| `run_offline_audit` | **1.23 ms** | 1.08 ms | 1.78 ms | 3,551 B |
| `analyze_signal` | **1.68 ms** | 1.64 ms | 1.80 ms | 805 B |
| `list_open_tasks` | **8.94 ms** | 8.41 ms | 9.52 ms | 7,516 B |
| `get_network_status` | **16.94 ms** | 7.09 ms | 53.80 ms | 2,674 B |
| `get_conjecture` (`#138`) | **39.77 ms** | 28.82 ms | 64.40 ms | 4,674 B |

*(Timings vary slightly by host CPU load; re-run `python benchmarks/run_benchmarks.py` to refresh on your machine.)*
