"""Tests for v0.4.0 upgrades: org slug migration, META track filtering, by_track ledger, and auto_run_task."""

from __future__ import annotations

import json
from pathlib import Path

from conjecture_lab.config import load_config
from conjecture_lab.db import LabDB
from conjecture_lab.models import ConjectureRecord
from conjecture_lab.network.ledger import rebuild_ledger
from conjecture_lab.network.registry import generate_registry, load_registry, pick_next_tasks, save_registry
from conjecture_lab.network.runner import auto_run_task, claim_task_issue
from conjecture_lab.org import migrate_org_slug


def test_org_migrate_dry_run_and_apply(tmp_path: Path):
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs" / "default.yaml").write_text(
        "organization:\n  repo_slug: liubendou/conjecture-lab\n",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text(
        "Repo: https://github.com/liubendou/conjecture-lab\n"
        "Pages: https://liubendou.github.io/conjecture-lab/\n",
        encoding="utf-8",
    )
    dry = migrate_org_slug(tmp_path, new_org="lbd-research", dry_run=True)
    assert dry["new_slug"] == "lbd-research/conjecture-lab"
    assert len(dry["changed_files"]) == 2
    assert "liubendou/conjecture-lab" in (tmp_path / "README.md").read_text(encoding="utf-8")

    applied = migrate_org_slug(tmp_path, new_org="lbd-research", dry_run=False)
    assert applied["dry_run"] is False
    readme = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "lbd-research/conjecture-lab" in readme
    assert "lbd-research.github.io/conjecture-lab" in readme
    assert any("gh repo transfer" in c for c in applied["commands"])


def test_track_filtering_by_track_ledger_and_auto_run(tmp_path: Path):
    cfg = load_config()
    cfg.root = tmp_path
    cfg.paths.db = tmp_path / "db.duckdb"
    cfg.paths.catalog_dir = tmp_path / "catalog"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.ensure_dirs()
    net = tmp_path / "network"
    (net / "receipts").mkdir(parents=True)
    (net / "stewards.json").write_text('["founder"]\n', encoding="utf-8")

    recs = [
        ConjectureRecord(id="4", title="GAA 23rd aa", section="genetic-codes", summary="*Solirubrobacterales*", url="https://example.org/4"),
        ConjectureRecord(id="31", title="FRIDGE nuclease", section="gene-editors", summary="Phage nuclease", url="https://example.org/31"),
    ]
    with LabDB(cfg.paths.db) as db:
        db.upsert_conjectures(recs)
        tasks, reg_path = generate_registry(cfg, db, out_path=net / "registry.jsonl")
        for t in tasks:
            if t.conjecture_id == "4":
                t.meta_cluster = "META-02"
        save_registry(tasks, reg_path)

        m2 = pick_next_tasks(load_registry(reg_path), hardware="gpu_24gb", track="META-02", limit=20)
        assert len(m2) == 6
        assert all(t.meta_cluster == "META-02" for t in m2)

        # Auto-run T1 offline -> should pack and pass local verification
        res = auto_run_task(
            cfg=cfg,
            db=db,
            task_id="conj_4__T1_lit_audit",
            contributor="alice",
            offline=True,
            orcid="0000-0002-1825-0097",
        )
        assert res["mode"] == "packed"
        assert res["verified_ok"] is True
        assert Path(res["receipt_path"]).exists()

        # T4 without protein -> returns cloud_exported guidance instead of broken receipt
        res4 = auto_run_task(cfg=cfg, db=db, task_id="conj_4__T4_boltz2_fold", contributor="alice", offline=True)
        assert res4["mode"] == "cloud_exported"

    # Dry-run soft claim
    cl = claim_task_issue(tmp_path, "conj_4__T4_boltz2_fold", "lbd-research/conjecture-lab", dry_run=True)
    assert cl["dry_run"] is True and "[Claim] conj_4__T4_boltz2_fold" in cl["title"]

    # Ledger includes by_track stats
    ledger = rebuild_ledger(net, tmp_path, write_files=True)
    assert "META-02" in ledger["stats"]["by_track"]
    assert ledger["stats"]["by_track"]["META-02"]["submitted"] == 1


def test_runner_blocks_empty_t3_skip_and_registry_clears_stale_meta(tmp_path: Path):
    cfg = load_config()
    cfg.root = tmp_path
    cfg.paths.db = tmp_path / "db.duckdb"
    cfg.paths.catalog_dir = tmp_path / "catalog"
    cfg.paths.runs_dir = tmp_path / "runs"
    cfg.ensure_dirs()
    net = tmp_path / "network"
    (net / "receipts").mkdir(parents=True)
    (net / "stewards.json").write_text('["founder"]\n', encoding="utf-8")

    recs = [
        ConjectureRecord(id="999", title="No PRJ conjecture", section="splicing", summary="Minimal text.", url="https://example.org/999"),
        ConjectureRecord(id="888", title="Has PRJ conjecture", section="mobile-dna", summary="See PRJNA1 and PRJNA2.", url="https://example.org/888"),
    ]
    with LabDB(cfg.paths.db) as db:
        db.upsert_conjectures(recs)
        tasks, reg_path = generate_registry(cfg, db, out_path=net / "registry.jsonl")
        # Inject stale META cluster tag and verify regeneration clears it
        for t in tasks:
            if t.conjecture_id == "999":
                t.meta_cluster = "STALE-99"
        save_registry(tasks, reg_path)
        refreshed, _ = generate_registry(cfg, db, out_path=reg_path, keep_existing_status=True)
        assert all(t.meta_cluster == "" for t in refreshed if t.conjecture_id == "999")

        # T3 without BioProjects must return needs_input instead of packing an empty SKIP receipt
        res = auto_run_task(cfg=cfg, db=db, task_id="conj_999__T3_dnds_phylo", contributor="alice", offline=True)
        assert res["mode"] == "needs_input"
        assert not (net / "receipts" / "conj_999__T3_dnds_phylo").exists()

    # ready_only filters out T3 tasks whose conjecture has < 2 BioProjects
    opp_path = tmp_path / "opp.json"
    opp_path.write_text(
        json.dumps({"entries": [{"id": "999", "bioproject_count": 0}, {"id": "888", "bioproject_count": 5}]}),
        encoding="utf-8",
    )
    picks = pick_next_tasks(
        load_registry(reg_path),
        hardware="cpu",
        task_type="T3_dnds_phylo",
        limit=10,
        ready_only=True,
        opportunity_map_path=opp_path,
    )
    assert [t.conjecture_id for t in picks] == ["888"]
