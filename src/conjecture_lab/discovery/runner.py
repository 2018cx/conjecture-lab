"""End-to-end 4-layer discovery funnel runner with resumable DuckDB state."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..config import AppConfig
from ..db import LabDB
from ..llm import LLMRouter, make_run_id
from ..models import LeadRecord, LeadStatus
from .critic import critique_lead
from .explorer import run_explorer
from .investigator import investigate_lead
from .prescreen import run_prescreen


def run_discovery(
    input_path: Path,
    profile: dict[str, Any],
    cfg: AppConfig,
    db: LabDB,
    router: LLMRouter,
    offline: bool = False,
    run_id: str | None = None,
    max_windows: int | None = None,
    max_investigate: int | None = None,
    max_critic: int | None = None,
) -> dict[str, Any]:
    profile_name = str(profile.get("name", "custom"))
    rid = run_id or make_run_id(f"disc_{profile_name}")
    out_dir = cfg.paths.runs_dir / "discovery" / rid
    out_dir.mkdir(parents=True, exist_ok=True)

    # Layer 0: CPU prescreen
    candidates = run_prescreen(input_path, profile)
    cand_map = {c.candidate_id: c for c in candidates}
    (out_dir / "prescreen.json").write_text(
        json.dumps([c.model_dump() for c in candidates], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Layer 1: Explorer (skip already-created leads for this run_id when resuming)
    existing = db.get_leads(run_id=rid, limit=10000)
    if not existing:
        raw_leads = run_explorer(
            candidates=candidates,
            run_id=rid,
            profile=profile,
            router=router,
            max_windows=max_windows or cfg.discovery.explorer_max_windows,
            concurrency=cfg.env.max_concurrency,
        )
        for ld in raw_leads:
            db.upsert_lead(ld, note="layer1_explorer")
    raw_list = db.get_leads(run_id=rid, status=LeadStatus.RAW, limit=max_investigate or cfg.discovery.investigator_max_leads)

    # Layer 2: Investigator
    for ld in raw_list:
        investigate_lead(ld, cand_map.get(ld.candidate_id), cfg, router, offline=offline)
        db.upsert_lead(ld, note="layer2_investigator")

    enriched_list = db.get_leads(
        run_id=rid,
        status=LeadStatus.ENRICHED,
        limit=max_critic or cfg.discovery.critic_max_leads,
    )

    # Layer 3: Adversarial Critic
    for ld in enriched_list:
        critique_lead(
            ld,
            router=router,
            pass_score=cfg.discovery.critic_pass_score,
            veto_enabled=cfg.discovery.skeptic_veto_enabled,
        )
        db.upsert_lead(ld, note="layer3_critic")

    all_leads = db.get_leads(run_id=rid, limit=10000)
    passed = [l for l in all_leads if l.status == LeadStatus.CRITIC_PASSED]
    rejected = [l for l in all_leads if l.status == LeadStatus.REJECTED]

    md_path = _write_digest_md(out_dir, rid, profile_name, len(candidates), all_leads, passed, rejected)
    return {
        "run_id": rid,
        "profile": profile_name,
        "prescreened": len(candidates),
        "total_leads": len(all_leads),
        "passed": len(passed),
        "rejected": len(rejected),
        "out_dir": str(out_dir),
        "digest_md": str(md_path),
    }


def _write_digest_md(
    out_dir: Path,
    run_id: str,
    profile_name: str,
    prescreened: int,
    all_leads: list[LeadRecord],
    passed: list[LeadRecord],
    rejected: list[LeadRecord],
) -> Path:
    lines = [
        f"# Mini-Conjectures 发现简报：`{run_id}`",
        "",
        f"- **Profile**: `{profile_name}`",
        f"- **漏斗统计**: 预筛 `{prescreened}` → 提名 `{len(all_leads)}` → 通过审稿 `{len(passed)}` → 淘汰 `{len(rejected)}`",
        "",
        "## 通过对抗审稿的候选猜想（待人工终审）",
        "",
    ]
    if not passed:
        lines.append("_本轮暂无通过硬性审稿阈值的候选；请查看下方淘汰列表或补充独立跨项目证据。_")
        lines.append("")
    for ld in passed:
        lines.extend(
            [
                f"### [{ld.final_score:.0f}/100] {ld.title}",
                f"- **Lead ID**: `{ld.lead_id}` | **坐标**: `{ld.coords}` | **类型**: `{ld.anomaly_type}`",
                f"- **猜想**: {ld.hypothesis}",
                f"- **辩方**: {ld.critic.advocate_brief if ld.critic else ''}",
                f"- **控方**: {ld.critic.skeptic_brief if ld.critic else ''}",
                f"- **鉴假师**: {ld.critic.artifact_hunter_brief if ld.critic else ''}",
                f"- **演化席**: {ld.critic.evolutionist_brief if ld.critic else ''}",
                f"- **类比猎手**: {ld.critic.analogy_hunter_brief if ld.critic else ''}",
                "",
            ]
        )
    lines.extend(["## 已淘汰线索摘要", "", "| Lead ID | 分数 | 标题 | 否决原因 |", "| :--- | :---: | :--- | :--- |"])
    for ld in rejected[:30]:
        reasons = ", ".join(ld.critic.veto_reasons) if ld.critic and ld.critic.veto_reasons else "score_below_threshold"
        lines.append(f"| `{ld.lead_id}` | {ld.final_score:.0f} | {ld.title} | `{reasons}` |")
    md_path = out_dir / "DIGEST.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return md_path
