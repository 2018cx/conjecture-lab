"""Integration test for local anthropics/via-align binary + mkdssp."""

from __future__ import annotations

from pathlib import Path

import pytest

from conjecture_lab.config import load_config
from conjecture_lab.discovery.prescreen import run_prescreen
from conjecture_lab.tools.structure import run_via_align, via_align_status


def test_via_align_pair_example(tmp_path: Path):
    cfg = load_config()
    st = via_align_status(cfg.paths.via_align_bin)
    if not st["ready"]:
        pytest.skip(f"via-align/mkdssp not ready: {st}")

    ex = cfg.root / "vendor" / "via-align" / "example"
    q = ex / "1mbo.cif"
    t = ex / "1ash.cif"
    out_tsv = tmp_path / "pair.tsv"
    rows = run_via_align(q, t, out_tsv, via_align_bin=cfg.paths.via_align_bin, threads=2)
    assert len(rows) >= 1
    assert rows[0]["z"] is not None and rows[0]["z"] > 10.0

    # Also verify Direction 1's remote_structure profile picks up this twilight-zone globin pair (~15% identity)
    prof = load_profile_remote(cfg.root)
    cands = run_prescreen(out_tsv, prof)
    assert len(cands) == 1
    assert cands[0].features["identity"] < 20.0


def load_profile_remote(root: Path):
    from conjecture_lab.config import load_profile

    return load_profile("remote_structure", root=root)
