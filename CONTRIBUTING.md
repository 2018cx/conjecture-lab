# Contributing to Conjecture Lab

Contributions are welcome! High-impact ways to help right now:

1. **New Discovery Profiles (`configs/profiles/*.yaml`)**: Add curated CPU prescreen profiles for new scientific domains (e.g., extreme-environment archaea, plant microproteins, Materials Project CIF/JSONL, TESS/ZTF light curves, GNPS mass spectra).
2. **Calibration Benchmarks (`data/samples/calibration_set.json`)**: Add real positive (experimentally confirmed) and negative (retracted/artifact/contamination) biological conjectures to sharpen the 5-seat Tribunal rubric.
3. **Bayesian Assay Catalog (`src/conjecture_lab/audit/bayesian.py`)**: Refine realistic sensitivity (`tpr`), false-positive rate (`fpr`), cost, and turnaround time for domain-specific dry-lab and wet-lab assays.
4. **Structural Red-Team Controls (`src/conjecture_lab/tools/struct_redteam.py`)**: Add helix-fraction stratification, secondary-structure-preserving shuffles, or `Foldseek` decoy parity.

## Local Development

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e ".[dev]"
bash scripts/setup_tools.sh   # optional: builds anthropics/via-align + mkdssp without root
.venv/bin/pytest -v
```

Please keep PRs focused, include offline unit tests under `tests/`, and avoid committing API keys, `.env`, or bulky `data/runs/` artifacts.
