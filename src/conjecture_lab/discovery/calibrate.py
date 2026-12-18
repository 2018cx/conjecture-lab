"""Calibrate the Layer-3 Adversarial Critic rubric on labeled positive/negative examples."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..llm import LLMRouter
from .critic import critique_evidence


def run_calibration(
    dataset_path: Path,
    router: LLMRouter,
    pass_score: int = 70,
    veto_enabled: bool = True,
) -> dict[str, Any]:
    items = json.loads(dataset_path.read_text(encoding="utf-8"))
    tp = fp = tn = fn = 0
    details: list[dict[str, Any]] = []
    for item in items:
        label = str(item["label"]).lower() in {"positive", "pos", "true", "1"}
        v = critique_evidence(
            title=item["title"],
            hypothesis=item["hypothesis"],
            evidence=item.get("evidence") or {},
            router=router,
            pass_score=pass_score,
            veto_enabled=veto_enabled,
        )
        if label and v.passed:
            tp += 1
        elif (not label) and v.passed:
            fp += 1
        elif (not label) and (not v.passed):
            tn += 1
        else:
            fn += 1
        details.append(
            {
                "id": item.get("id", ""),
                "label": "positive" if label else "negative",
                "predicted": "PASS" if v.passed else "REJECT",
                "score": v.score,
                "veto_reasons": v.veto_reasons,
            }
        )
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    return {
        "total": len(items),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "accuracy": round((tp + tn) / max(1, len(items)), 3),
        "details": details,
    }
