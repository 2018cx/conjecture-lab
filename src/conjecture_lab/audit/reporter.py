"""Markdown report renderer for Direction 2 audit runs."""

from __future__ import annotations

from pathlib import Path

from ..models import AuditReport, GateStatus


_BADGE = {
    GateStatus.PASS: "✅ PASS",
    GateStatus.WARN: "⚠️ WARN",
    GateStatus.FAIL: "❌ FAIL",
    GateStatus.SKIP: "⏭️ SKIP",
    GateStatus.PENDING_CLOUD: "☁️ PENDING_CLOUD",
}


def render_audit_markdown(report: AuditReport) -> str:
    lines: list[str] = [
        f"# 干实验独立审计报告：{report.title}",
        "",
        f"- **Run ID**: `{report.run_id}`",
        f"- **Target ID**: `{report.target_id}`",
        f"- **生成时间 (UTC)**: `{report.created_at}`",
        f"- **运行模式**: `offline={report.offline}`, `llm={report.llm_mode}`",
        f"- **综合裁决**: **`{report.verdict.value}`**（**{report.overall_score} / 100**）",
    ]
    if report.outcome_note:
        lines.append(f"- **官方外部验证动态**: {report.outcome_note}")
    if report.bayesian:
        b = report.bayesian
        lines.append(
            f"- **贝叶斯后验概率**: `{b.prior:.1%}`（先验） → **`{b.posterior:.1%}`**（总 `log10 BF = {b.total_log10_bf:+.2f}`，剩余不确定性 `{b.entropy_bits:.3f} bits`）"
        )
    lines.extend([
        "",
        "## 核心猜想",
        "",
        report.claim,
        "",
        "## 综合评语",
        "",
        report.synthesis,
        "",
        "## 六关审计总览",
        "",
        "| 关卡 | 名称 | 状态 | 得分 | 摘要 |",
        "| :---: | :--- | :---: | :---: | :--- |",
    ])
    for g in report.gates:
        lines.append(
            f"| G{g.gate} | {g.name} | {_BADGE.get(g.status, g.status.value)} | {g.score:.1f} | {g.summary} |"
        )
    lines.append("")

    for g in report.gates:
        lines.extend([f"### Gate {g.gate}：{g.name}", "", f"- 状态：{_BADGE.get(g.status, g.status.value)}（{g.score:.1f}/100）", f"- 结论：{g.summary}"])
        if g.notes:
            lines.append("- 要点：")
            for n in g.notes:
                lines.append(f"  - {n}")
        if g.gate == 1 and (g.metrics.get("papers") or []):
            lines.append("- 相关文献 Top 5：")
            for p in g.metrics["papers"][:5]:
                doi = f" (`doi:{p['doi']}`)" if p.get("doi") else ""
                lines.append(
                    f"  - [{p.get('year') or '?'}] {p.get('title')} — *{p.get('journal') or p.get('source')}*{doi}"
                )
        if g.gate == 5 and (g.metrics.get("via_align_top_hits") or []):
            lines.extend(
                [
                    "",
                    "| Target | Score | Z | Score+Z | Aligned | Cover% | Identity% | RMSD |",
                    "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
                ]
            )
            for h in g.metrics["via_align_top_hits"][:8]:
                lines.append(
                    f"| `{h['target']}` | {h.get('score')} | {h.get('z')} | {h.get('score_plus_z')} "
                    f"| {h.get('aligned')} | {h.get('cover')} | {h.get('identity')} | {h.get('rmsd')} |"
                )
        if g.gate == 5 and (g.metrics.get("reverse_decoy") or {}).get("hits"):
            rd = g.metrics["reverse_decoy"]
            lines.extend(
                [
                    "",
                    f"**VIA-align 反向骨架红队对照**（库内最高倒序 Z=`{rd.get('max_z_rev_library')}`，最高镜像 Z=`{rd.get('max_z_mirror_library')}`）：",
                    "",
                    "| Target | `z_fwd` | `z_rev` | `z_mirror` | `ΔZ` | 裁决 |",
                    "| :--- | :---: | :---: | :---: | :---: | :---: |",
                ]
            )
            for rh in rd["hits"][:8]:
                lines.append(
                    f"| `{rh['target']}` | {rh['z_fwd']} | {rh['z_rev_pair']} | {rh.get('z_mir_pair','-')} "
                    f"| {rh['delta_z_pair']:+.2f} | `{rh['verdict']}` |"
                )
        if g.artifacts:
            lines.append("- 产物文件：")
            for a in g.artifacts:
                lines.append(f"  - `{a}`")
        lines.append("")

    if report.bayesian:
        b = report.bayesian
        lines.extend(
            [
                "## 贝叶斯证据瀑布（Prior → Posterior）",
                "",
                "| 步骤 | 证据 | 似然比 LR | log10 BF | 更新后概率 | 说明 |",
                "| :---: | :--- | :---: | :---: | :---: | :--- |",
            ]
        )
        for w in b.waterfall:
            lines.append(
                f"| `{w['step']}` | {w['label']} | {w['lr']} | {w['log10_bf']:+.3f} | **{w['prob']:.1%}** | {w['note']} |"
            )
        lines.extend(
            [
                "",
                "## 最省钱「一刀毙命」证伪路径（按 `bits / USD` 排序）",
                "",
                "| 排名 | 动作 | 阶段 | 预算 (USD) | 耗时 (h) | EIG (bits) | 效率 (`bits/$`) | 若阳性 → | 若阴性 → |",
                "| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            ]
        )
        for idx, s in enumerate(b.falsification_plan[:8], 1):
            lines.append(
                f"| {idx} | {s.name} | `{s.stage}` | ${s.cost_usd:.0f} | {s.time_hours:g} | "
                f"{s.eig_bits:.3f} | {s.bits_per_dollar:.4f} | {s.posterior_if_pos:.1%} | {s.posterior_if_neg:.1%} |"
            )
        lines.append("")

    if report.redteam and not report.redteam.get("error"):
        rt = report.redteam
        lines.extend(
            [
                "## 红队反事实盲测（Real vs Synthetic Decoys）",
                "",
                f"- 结果：**{'PASS' if rt.get('passed') else 'FAIL'}** — {rt.get('summary')}",
                f"- 真实结构分：`{rt['real']['composite']}` | 双核苷酸 Markov 均值：`{rt['markov_mean']} ± {rt['markov_std']}` | "
                f"反转序列：`{rt['reversed_score']}` | 合成嵌合体：`{rt['chimera_score']}`",
                "",
            ]
        )

    if report.signal_profile and not (report.signal_profile.get("fft") or {}).get("error"):
        sp = report.signal_profile
        fft = sp["fft"]
        pr2 = sp["pr2"]
        lines.extend(
            [
                "## 信息论与 Voss FFT「外星语法」指纹",
                "",
                f"- 主导周期：**{fft.get('dominant_period')} bp**（SNR=`{fft.get('dominant_snr')}`） | "
                f"3-bp 编码 SNR=`{fft.get('snr_3bp')}` | 最强非三联体：**{fft.get('best_non3_period')} bp**（SNR=`{fft.get('best_non3_snr')}`，比值 `{fft.get('non3_to_3_ratio')}`）",
                f"- LZMA 压缩率：`{sp.get('lzma_ratio')}` | Chargaff PR2 偏倚：`{pr2.get('pr2_bias')}` | CGR 4-mer 占用率：`{sp['cgr'].get('cgr_occupancy')}`",
                "",
            ]
        )

    lines.extend(
        [
            "## 推荐的决定性湿实验",
            "",
            report.recommended_wet_experiment,
            "",
        ]
    )
    if report.cloud_jobs:
        lines.extend(["## 已导出的云端 GPU 复核任务", ""])
        for cj in report.cloud_jobs:
            lines.append(f"- `{cj}`")
        lines.extend(
            [
                "",
                "在 24 GB+ 云端 GPU 机器上运行：",
                "```bash",
                f"bash scripts/run_boltz2_cloud.sh {Path(report.cloud_jobs[0]).parent}",
                "```",
                "",
            ]
        )
    return "\n".join(lines)


def write_audit_markdown(report: AuditReport) -> Path:
    out_dir = Path(report.report_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / "REPORT.md"
    md_path.write_text(render_audit_markdown(report), encoding="utf-8")
    return md_path
