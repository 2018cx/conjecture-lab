"""Layer 3 entry point delegating to the 5-seat Scientific Tribunal."""

from __future__ import annotations

from typing import Any

from ..llm import LLMRouter
from ..models import CriticVerdict, LeadRecord, LeadStatus
from .tribunal import MANDATORY_QUESTIONS, convene_tribunal

__all__ = ["MANDATORY_QUESTIONS", "critique_evidence", "critique_lead"]


def critique_evidence(
    title: str,
    hypothesis: str,
    evidence: dict[str, Any],
    router: LLMRouter,
    pass_score: int = 70,
    veto_enabled: bool = True,
) -> CriticVerdict:
    return convene_tribunal(
        title=title,
        hypothesis=hypothesis,
        evidence=evidence,
        router=router,
        pass_score=pass_score,
        veto_enabled=veto_enabled,
    )


def critique_lead(
    lead: LeadRecord,
    router: LLMRouter,
    pass_score: int = 70,
    veto_enabled: bool = True,
) -> LeadRecord:
    verdict = critique_evidence(
        title=lead.title,
        hypothesis=lead.hypothesis,
        evidence=lead.evidence_card,
        router=router,
        pass_score=pass_score,
        veto_enabled=veto_enabled,
    )
    lead.critic = verdict
    lead.final_score = float(verdict.score)
    lead.status = LeadStatus.CRITIC_PASSED if verdict.passed else LeadStatus.REJECTED
    return lead
