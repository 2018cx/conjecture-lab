"""Five-seat Scientific Tribunal + Cross-Disciplinary Analogy Hunter.

Seats:
1. Advocate        — builds the strongest evidence-grounded defense.
2. Skeptic         — methodology reviewer holding 5-question veto power.
3. Artifact Hunter — specialist in sequencing/assembly/annotation/database artifacts & red-team decoys.
4. Evolutionist    — evaluates fitness cost, purifying selection, and evolutionary plausibility.
5. Analogy Hunter  — maps the anomaly to CS/cryptography/materials/synbio & proposes engineering spin-offs
                     even if the natural-biology claim turns out to be a byproduct or exaptation!
"""

from __future__ import annotations

import json
from typing import Any

from ..llm import LLMRouter
from ..models import CriticVerdict


MANDATORY_QUESTIONS = {
    "q1_multi_project": "是否仅出现在单一测序项目/样本中？",
    "q2_contamination_or_transposon": "会不会是已知转座子、载体接头或常见细菌污染？",
    "q3_annotation_or_start_codon": "是不是传统基因预测软件起始密码子/边界标错？",
    "q4_prior_literature_alias": "换用历史别名在 PubMed/OpenAlex/bioRxiv 中是否已被报道？",
    "q5_negative_control": "是否通过了阴性对照 / 红队反事实替身（Markov/反转/嵌合）盲测？",
}


def _heuristic_spin_offs(title: str, hypothesis: str, evidence: dict[str, Any]) -> list[str]:
    text = f"{title} {hypothesis}".lower()
    ideas: list[str] = []
    if any(k in text for k in ("repeat", "crispr", "fridge", "nuclease", "guide")):
        ideas.append("合成生物学：即便天然底物不是 DNA 免疫，超小重复阵列+结合蛋白也可改造成正交转录调控开关或 AAV 友好型定位器。")
    if any(k in text for k in ("codon", "trna", "amino acid", "8-bp", "5-bp", "non-triplet")):
        ideas.append("生物安全/密码子防火墙：非三联体或重分配密码子天然等价于计算机“指令集随机化（ISA randomization）”，可用于构建抗病毒/防逃逸正交翻译菌株。")
    if any(k in text for k in ("intein", "splic", "hairpin", "rna")):
        ideas.append("分子逻辑门：自剪接蛋白/RNA 可作为无转录延迟的蛋白质级 AND/OR 逻辑门或条件激活前药开关。")
    if any(k in text for k in ("receptor", "olfactory", "gpr", "sensor")):
        ideas.append("生物传感芯片：高灵敏度冷门受体家族（如 GPR139 类）可迁移到酵母/无细胞微流控阵列表达，做痕量小分子电子鼻。")
    if any(k in text for k in ("hgt", "gc", "island", "alien")):
        ideas.append("基因组安防：异常压缩/GC 岛特征可直接作为宏基因组“未知防御模块/合成插入片段”零样本扫描器的正例特征。")
    if any(k in text for k in ("thermal", "bandgap", "density", "outlier")):
        ideas.append("逆向设计锚点：极端多维离群点可作为主动学习/贝叶斯优化的种子区，在其局部晶格或配体空间做定向插值搜索。")
    if not ideas:
        ideas.append("跨学科迁移：将该异常模式抽象为“高信噪比压缩残差 / 非局部周期特征”，复用到非生物序列或时序异常检测。")
    return ideas[:3]


def _heuristic_tribunal(
    title: str,
    hypothesis: str,
    evidence: dict[str, Any],
    pass_score: int,
    veto_enabled: bool,
) -> CriticVerdict:
    veto_reasons: list[str] = []
    checks: dict[str, str] = {}

    adv_score = 68
    skep_score = 62
    art_score = 65
    evo_score = 60
    ana_score = 72

    # Q1: Multi-project replication
    n_proj = evidence.get("independent_projects")
    if isinstance(n_proj, int):
        if n_proj >= 3:
            adv_score += 22
            skep_score += 20
            art_score += 18
            checks["q1_multi_project"] = f"PASS：在 {n_proj} 个独立项目中复现。"
        elif n_proj == 2:
            adv_score += 10
            skep_score += 8
            checks["q1_multi_project"] = "WARN：在 2 个独立项目中复现。"
        elif n_proj <= 1:
            skep_score -= 35
            art_score -= 35
            checks["q1_multi_project"] = f"FAIL：仅出现在 {n_proj} 个项目中。"
            veto_reasons.append("single_project_only")
    else:
        checks["q1_multi_project"] = "UNKNOWN：尚未提供跨项目计数，需人工/mgdb 核验。"

    # Q2: Contamination / vector / transposon
    contam = evidence.get("contamination") or {}
    vec_hits = contam.get("vector_hits") or []
    ambig = float(contam.get("ambiguous_frac") or 0.0)
    if vec_hits or ambig > 0.05 or evidence.get("is_known_contamination"):
        art_score -= 50
        skep_score -= 30
        checks["q2_contamination_or_transposon"] = f"FAIL：检出载体/污染信号（{vec_hits or ambig}）。"
        veto_reasons.append("contamination_or_vector")
    else:
        art_score += 10
        checks["q2_contamination_or_transposon"] = "PASS/UNFLAGGED：未检出常见接头/载体或高 N 比例。"

    # Q3: Annotation / pseudogene / dN/dS
    dnds = evidence.get("dnds")
    if evidence.get("is_annotation_artifact"):
        art_score -= 30
        evo_score -= 25
        checks["q3_annotation_or_start_codon"] = "FAIL：标记为注释边界或假基因伪影。"
        veto_reasons.append("annotation_artifact")
    elif isinstance(dnds, (int, float)):
        if dnds <= 0.5:
            evo_score += 32
            adv_score += 15
            skep_score += 12
            checks["q3_annotation_or_start_codon"] = f"PASS：强纯化选择（dN/dS={dnds}）。"
        elif dnds >= 0.95:
            evo_score -= 35
            skep_score -= 20
            checks["q3_annotation_or_start_codon"] = f"FAIL：缺乏纯化选择（dN/dS={dnds}）。"
            veto_reasons.append("no_purifying_selection")
        else:
            evo_score += 5
            checks["q3_annotation_or_start_codon"] = f"WARN：dN/dS={dnds}。"
    else:
        checks["q3_annotation_or_start_codon"] = "UNKNOWN：未提供 dN/dS 或 Ribo-seq 证据。"

    # Q4: Prior literature
    lit = evidence.get("literature") or {}
    strict_hits = lit.get("strict_hits")
    if evidence.get("is_already_published") or (
        isinstance(strict_hits, int) and strict_hits > 15 and not lit.get("offline")
    ):
        skep_score -= 30
        adv_score -= 15
        checks["q4_prior_literature_alias"] = f"FAIL：文献命中 {strict_hits} 篇或已被先发报道。"
        veto_reasons.append("prior_literature")
    elif isinstance(strict_hits, int) and strict_hits == 0 and not lit.get("offline"):
        adv_score += 10
        skep_score += 10
        ana_score += 10
        checks["q4_prior_literature_alias"] = "PASS：严格文献检索 0 命中。"
    else:
        checks["q4_prior_literature_alias"] = "UNKNOWN：离线模式或仅轻度命中。"

    # Q5: Negative control & Red-Team counterfactual decoys
    rt = evidence.get("redteam") or {}
    if evidence.get("negative_control_failed"):
        art_score -= 35
        skep_score -= 30
        checks["q5_negative_control"] = "FAIL：阴性对照出现同类信号。"
        veto_reasons.append("negative_control_failed")
    elif evidence.get("negative_control_passed"):
        art_score += 20
        skep_score += 15
        checks["q5_negative_control"] = "PASS：阴性对照清晰区分。"
    elif "passed" in rt and not rt.get("error"):
        if rt["passed"]:
            art_score += 22
            adv_score += 12
            checks["q5_negative_control"] = (
                f"PASS：击败红队反事实替身（z={rt.get('z_margin')}, p≈{rt.get('empirical_p')}）。"
            )
        else:
            art_score -= 22
            skep_score -= 12
            checks["q5_negative_control"] = (
                f"WARN/FAIL：未击败红队伪影替身（z={rt.get('z_margin')}, p≈{rt.get('empirical_p')}）。"
            )
    else:
        checks["q5_negative_control"] = "UNKNOWN：待补充阴性对照或红队盲测。"

    # Signal-processing bonus (non-triplet FFT, repeat array, alien compression syntax)
    feats = evidence.get("candidate_features") or {}
    if float(feats.get("direct_repeat_density") or 0) >= 0.08 and not vec_hits:
        adv_score += 10
        ana_score += 12
    if float(feats.get("non3_to_3_ratio") or 0) >= 1.8 and float(feats.get("best_non3_snr") or 0) >= 6.0:
        adv_score += 12
        evo_score += 10
        ana_score += 14
    if float(feats.get("gc_diff") or 0) >= 0.15 and float(contam.get("half_tetranuc_cosine") or 1.0) >= 0.72:
        adv_score += 8

    seats = {
        "advocate": max(0, min(100, adv_score)),
        "skeptic": max(0, min(100, skep_score)),
        "artifact_hunter": max(0, min(100, art_score)),
        "evolutionist": max(0, min(100, evo_score)),
        "analogy_hunter": max(0, min(100, ana_score)),
    }
    # Weighted tribunal consensus (Skeptic + Artifact Hunter carry 50% combined rigor weight)
    score = int(
        round(
            0.20 * seats["advocate"]
            + 0.25 * seats["skeptic"]
            + 0.25 * seats["artifact_hunter"]
            + 0.20 * seats["evolutionist"]
            + 0.10 * seats["analogy_hunter"]
        )
    )
    veto = veto_enabled and len(veto_reasons) > 0
    passed = (score >= pass_score) and (not veto)
    spin_offs = _heuristic_spin_offs(title, hypothesis, evidence)

    return CriticVerdict(
        score=score,
        passed=passed,
        veto_triggered=veto,
        veto_reasons=veto_reasons,
        advocate_brief=f"辩方（{seats['advocate']}）：`{title}` 在异常度/结构特征上具备可验证突破口，建议优先用低成本计算对照推进。",
        skeptic_brief=(
            f"控方（{seats['skeptic']}）：触发硬性一票否决 {veto_reasons}。"
            if veto
            else f"控方（{seats['skeptic']}）：暂未触发硬否决，但须补齐所有 UNKNOWN 必答项。"
        ),
        artifact_hunter_brief=(
            f"鉴假师（{seats['artifact_hunter']}）：{rt.get('summary') or checks['q2_contamination_or_transposon']}"
        ),
        evolutionist_brief=(
            f"演化席（{seats['evolutionist']}）：{checks['q3_annotation_or_start_codon']} "
            "需持续评估该机制的代谢/翻译保真度代价及维持它的生态选择压。"
        ),
        analogy_hunter_brief=f"类比猎手（{seats['analogy_hunter']}）：核心工程启发——{spin_offs[0]}",
        engineering_spin_offs=spin_offs,
        seat_scores=seats,
        mandatory_checks=checks,
    )


def convene_tribunal(
    title: str,
    hypothesis: str,
    evidence: dict[str, Any],
    router: LLMRouter,
    pass_score: int = 70,
    veto_enabled: bool = True,
) -> CriticVerdict:
    if router.effective_mode("critic") == "heuristic":
        return _heuristic_tribunal(title, hypothesis, evidence, pass_score, veto_enabled)

    payload = {
        "title": title,
        "hypothesis": hypothesis,
        "evidence": evidence,
        "mandatory_questions": MANDATORY_QUESTIONS,
    }
    sys_prompt = (
        "你主持一个由 5 位独立专家组成的科学陪审团（Scientific Tribunal）：\n"
        "1. advocate（辩方） 2. skeptic（控方，握有 5 题一票否决权） "
        "3. artifact_hunter（鉴假师，专查污染/组装/注释/红队替身） "
        "4. evolutionist（演化生物学家） "
        "5. analogy_hunter（跨学科类比猎手，把异常映射到 CS/密码学/材料/合成生物学，提出 2 条即便天然假设为假也有价值的工程脑洞）。\n"
        "返回严格 JSON：\n"
        '{"score": 0-100, "veto_triggered": true/false, "veto_reasons": ["..."], '
        '"seat_scores": {"advocate":0,"skeptic":0,"artifact_hunter":0,"evolutionist":0,"analogy_hunter":0}, '
        '"advocate_brief":"...","skeptic_brief":"...","artifact_hunter_brief":"...",'
        '"evolutionist_brief":"...","analogy_hunter_brief":"...",'
        '"engineering_spin_offs":["...","..."],'
        '"mandatory_checks":{"q1_multi_project":"...","q2_contamination_or_transposon":"...",'
        '"q3_annotation_or_start_codon":"...","q4_prior_literature_alias":"...","q5_negative_control":"..."}}'
    )
    res = router.complete_json("critic", sys_prompt, json.dumps(payload, ensure_ascii=False), max_tokens=2800)
    if not isinstance(res, dict):
        return _heuristic_tribunal(title, hypothesis, evidence, pass_score, veto_enabled)

    score = max(0, min(100, int(res.get("score", 50))))
    veto_reasons = [str(x) for x in (res.get("veto_reasons") or [])]
    veto = bool(veto_enabled and (res.get("veto_triggered") or veto_reasons))
    return CriticVerdict(
        score=score,
        passed=(score >= pass_score) and (not veto),
        veto_triggered=veto,
        veto_reasons=veto_reasons,
        advocate_brief=str(res.get("advocate_brief") or ""),
        skeptic_brief=str(res.get("skeptic_brief") or ""),
        artifact_hunter_brief=str(res.get("artifact_hunter_brief") or ""),
        evolutionist_brief=str(res.get("evolutionist_brief") or ""),
        analogy_hunter_brief=str(res.get("analogy_hunter_brief") or ""),
        engineering_spin_offs=[str(x) for x in (res.get("engineering_spin_offs") or [])],
        seat_scores={str(k): int(v) for k, v in (res.get("seat_scores") or {}).items()},
        mandatory_checks={str(k): str(v) for k, v in (res.get("mandatory_checks") or {}).items()},
    )
