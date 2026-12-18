"""Generate a targeted PI outreach cold email + $120K Anthropic Grant co-application skeleton."""

from __future__ import annotations

from pathlib import Path

from ..models import AuditReport


def render_grant_pitch(report: AuditReport, sender_name: str = "[Your Name]") -> str:
    b = report.bayesian
    prior_s = f"{b.prior:.1%}" if b else "N/A"
    post_s = f"{b.posterior:.1%}" if b else "N/A"
    bf_s = f"{b.total_log10_bf:+.2f}" if b else "N/A"
    top_steps = (b.falsification_plan[:4] if b else [])

    step_bullets_en = "\n".join(
        f"  {i}. {s.name} (`{s.stage}`, est. ${s.cost_usd:.0f}, ~{s.time_hours:g}h) — "
        f"EIG {s.eig_bits:.3f} bits (posterior: {s.posterior_if_pos:.1%} if+, {s.posterior_if_neg:.1%} if-)"
        for i, s in enumerate(top_steps, 1)
    ) or "  1. Re-verify raw SRA reads & run cell-free assay with catalytic-mutant negative control."

    outcome_warn = ""
    if report.outcome_note:
        outcome_warn = (
            f"\n> **Note on existing status**: Official catalog lists `{report.outcome_note}`. "
            "Position this outreach either as an independent replication or offer computational support directly to the active group.\n"
        )

    return f"""# Collaboration Pitch & Grant Skeleton — {report.target_id}

**Target**: {report.title}  
**Audit Run**: `{report.run_id}` | **Verdict**: `{report.verdict.value}` | **Bayesian Posterior**: `{prior_s} → {post_s}` (`log10 BF = {bf_s}`)
{outcome_warn}
---

## Part 1. English Cold Email to a Wet-Lab PI / Postdoc (Copy-Ready)

**Subject**: Joint $120K Anthropic Claude Conjectures grant? Pre-completed computational audit for {report.target_id}

Dear Prof. [Last Name],

I am an independent researcher/developer following your work on [insert 1 specific paper/topic of their lab]. Yesterday/recently, Anthropic released *Claude Conjectures* alongside up to $120,000 in cash + $100,000 in Claude compute credits per project (100% IP retained by the academic lab) to experimentally test 270 candidate discoveries.

I ran an independent, reproducible dry-lab audit on **"{report.title}"** (`{report.target_id}`):
- **Prior → Posterior**: {prior_s} → **{post_s}** (`log10 Bayes Factor = {bf_s}`)
- **Core claim**: {report.claim}
- **Audit summary**: {report.synthesis}

I have also prepared ready-to-run computational artifacts (reproducible scripts, Boltz-2 / AlphaFold Server configs, and a minimal-cost falsification plan ranked by expected information gain per dollar):
{step_bullets_en}

If this aligns with your group's wet-lab capabilities, I would be glad to contribute the full computational package, help write the grant proposal, and run follow-up structure/evolutionary analyses at no cost — while your lab leads the experimental validation and retains institutional eligibility and IP.

Would you be open to a 15-minute call next week, or should I send over the 2-page technical report first?

Best regards,  
{sender_name}  
[GitHub / Homepage / Email]

---

## Part 2. 中文合作意向邮件（面向国内/华人课题组）

**主题**：联合申请 Anthropic 12 万美元「Claude 猜想」资助——已完成 `{report.target_id}` 独立干实验审计

[老师姓氏] 老师您好：

长期关注您课题组在 [具体方向/代表论文] 的工作。近期 Anthropic 发布了 270 项 *Claude Conjectures* 生物学猜想，并同步设立每项最高 **12 万美元现金 + 10 万美元算力** 的外部验证资助（数据与知识产权 100% 归属高校/非营利实验室）。

作为独立开发者与研究者，我已针对 **「{report.title}」**（`{report.target_id}`）完成了可复现的独立六关干实验审计与贝叶斯证伪规划：
- **贝叶斯更新**：先验 `{prior_s}` → 当前后验 **`{post_s}`**（`log10 BF = {bf_s}`）
- **初步结论**：{report.synthesis}

我愿意免费提供全套可复现计算代码、云端 Boltz-2 / AlphaFold Server 复合物预测包、以及后续生信与申请书撰写支持；由贵课题组牵头湿实验验证并作为申报依托单位与知识产权主体。如果您有兴趣，我可以先将完整的 2 页审计报告发您审阅。

祝研安！  
{sender_name}

---

## Part 3. 1-Page Grant Application Skeleton ($120K Cash + $100K Compute)

1. **Specific Aim 1 — Pre-Wet-Lab Falsification & Decoy Controls (Month 1, ~$500 cloud)**  
   Execute top dry-lab/cloud actions above (raw SRA read mapping, multi-project `dN/dS`, Boltz-2/Protenix/Chai-1 tri-model cross-check, alanine-scan $\\Delta\\Delta G$, and reversed-backbone `VIA-align` decoys).
2. **Specific Aim 2 — Rapid Cell-Free Functional Proof / Refutation (Months 2–3, ~$5K–$15K)**  
   {report.recommended_wet_experiment}
3. **Specific Aim 3 — Mechanistic Depth & Generalization (Months 4–9, remaining budget)**  
   If Aim 2 is positive, expand to natural homolog panel, structural characterization, and physiological context; if negative, publish a definitive negative result explaining the exact computational artifact (high value for the community).
4. **Stop/Go Kill Criterion**  
   Halt wet-lab scaling immediately if Aim 1 drives Bayesian posterior below **5%** or if Aim 2 wild-type fails to outperform the catalytic-mutant negative control.
"""


def write_grant_pitch(report: AuditReport, out_path: Path | None = None, sender_name: str = "[Your Name]") -> Path:
    target = out_path or (Path(report.report_dir) / "PITCH.md")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render_grant_pitch(report, sender_name=sender_name), encoding="utf-8")
    return target
