"""Schemas, CRediT taxonomy, and 6 micro-task definitions for the Conjecture Lab Network."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from ..models import utc_now

ORCID_RE = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
HANDLE_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")

# Standard 14 NISO/CASRAI CRediT contributor roles
CREDIT_ROLES: tuple[str, ...] = (
    "Conceptualization",
    "Data curation",
    "Formal analysis",
    "Funding acquisition",
    "Investigation",
    "Methodology",
    "Project administration",
    "Resources",
    "Software",
    "Supervision",
    "Validation",
    "Visualization",
    "Writing – original draft",
    "Writing – review & editing",
)
CREDIT_ROLE_SET = set(CREDIT_ROLES)

HardwareTier = Literal["cpu", "gpu_8gb", "gpu_24gb"]
HARDWARE_RANK: dict[str, int] = {"cpu": 0, "gpu_8gb": 1, "gpu_24gb": 2}

TaskType = Literal[
    "T1_lit_audit",
    "T2_sra_contam",
    "T3_dnds_phylo",
    "T4_boltz2_fold",
    "T5_via_decoy",
    "T6_ala_md",
]

TASK_SPECS: dict[TaskType, dict[str, Any]] = {
    "T1_lit_audit": {
        "label": "深度文献核查（换别名/全文复核）",
        "hardware": "cpu",
        "est_minutes": 10,
        "points": 5,
        "cost_usd": 0.0,
        "priority_weight": 0.85,
        "default_credit": ["Investigation", "Data curation"],
        "required_metrics": ["strict_hits"],
        "metric_bounds": {"strict_hits": (0, 1_000_000)},
        "require_artifact": False,
        "hint": "检索 PubMed/OpenAlex/bioRxiv（含历史别名），核实是否已有先发报道并记录 DOI。",
    },
    "T2_sra_contam": {
        "label": "原始 SRA reads 回帖 & 污染/嵌合核验",
        "hardware": "gpu_8gb",
        "est_minutes": 20,
        "points": 12,
        "cost_usd": 0.0,
        "priority_weight": 1.25,
        "default_credit": ["Data curation", "Validation"],
        "required_metrics": ["max_gc_zscore"],
        "metric_bounds": {"max_gc_zscore": (0.0, 50.0), "ambiguous_frac": (0.0, 1.0)},
        "require_artifact": True,
        "hint": "检查 contig GC 偏移、测序深度连续性、载体接头残留与四核苷酸嵌合度。",
    },
    "T3_dnds_phylo": {
        "label": "跨 BioProject 同源检索 + dN/dS 纯化选择",
        "hardware": "cpu",
        "est_minutes": 20,
        "points": 15,
        "cost_usd": 0.0,
        "priority_weight": 1.30,
        "default_credit": ["Formal analysis", "Validation"],
        "required_metrics": ["independent_projects"],
        "metric_bounds": {"independent_projects": (0, 100_000), "dN_dS": (0.0, 20.0)},
        "require_artifact": False,
        "hint": "在独立实验室测序项目中复现同源序列，并对框内对齐 CDS 估算 dN/dS。",
    },
    "T4_boltz2_fold": {
        "label": "Boltz-2 / Protenix / Chai-1 复合物结构预测",
        "hardware": "gpu_24gb",
        "est_minutes": 15,
        "points": 18,
        "cost_usd": 3.0,
        "priority_weight": 1.20,
        "default_credit": ["Investigation", "Resources"],
        "required_metrics": ["iptm", "plddt"],
        "metric_bounds": {"iptm": (0.0, 1.0), "plddt": (0.0, 100.0)},
        "require_artifact": True,
        "hint": "在 24 GB+ GPU 运行导出的 `.boltz2.yaml`（或 AlphaFold Server），上传 `.cif` 至 Zenodo/HF 并填 sha256。",
    },
    "T5_via_decoy": {
        "label": "VIA-align 反向骨架 & 手性镜像红队对照",
        "hardware": "cpu",
        "est_minutes": 10,
        "points": 10,
        "cost_usd": 0.0,
        "priority_weight": 1.15,
        "default_credit": ["Validation", "Formal analysis"],
        "required_metrics": ["z_fwd", "z_rev_pair", "delta_z_pair"],
        "metric_bounds": {"z_fwd": (-10.0, 200.0), "z_rev_pair": (-10.0, 200.0), "delta_z_pair": (-200.0, 200.0)},
        "require_artifact": True,
        "hint": "运行 `conjecture-lab struct-redteam --query q.cif --target t.cif` 并附 `redteam_summary.tsv`。",
    },
    "T6_ala_md": {
        "label": "催化位点丙氨酸突变对照 / 短时 OpenMM MD",
        "hardware": "gpu_24gb",
        "est_minutes": 90,
        "points": 25,
        "cost_usd": 12.0,
        "priority_weight": 0.95,
        "default_credit": ["Formal analysis", "Resources", "Validation"],
        "required_metrics": ["ddg"],
        "metric_bounds": {"ddg": (-30.0, 30.0)},
        "require_artifact": True,
        "hint": "对比野生型与关键活性残基突变体的结合能 ΔΔG 或 50 ns MD 稳定性。",
    },
}

# Numeric tolerances used to flag replication conflicts as DISPUTED
REPLICATION_TOLERANCES: dict[str, float] = {
    "iptm": 0.12,
    "plddt": 10.0,
    "delta_z_pair": 3.0,
    "z_fwd": 2.5,
    "dN_dS": 0.35,
    "ddg": 1.2,
    "max_gc_zscore": 1.2,
}


class MicroTask(BaseModel):
    task_id: str
    conjecture_id: str
    section: str
    title: str
    task_type: TaskType
    hardware: HardwareTier
    est_minutes: int
    points: int
    priority: float
    status: Literal["OPEN", "SUBMITTED", "VERIFIED", "DISPUTED", "CLOSED"] = "OPEN"
    receipt_count: int = 0
    verified_by: list[str] = Field(default_factory=list)
    lab_status: str = "UNCACHED"
    meta_cluster: str = ""


class ArtifactRef(BaseModel):
    filename: str
    sha256: str
    size_bytes: int = Field(ge=0)
    url: str = ""
    kind: str = "file"

    @field_validator("sha256")
    @classmethod
    def _check_sha(cls, v: str) -> str:
        if not SHA256_RE.match(v.strip()):
            raise ValueError("sha256 must be a 64-character hex digest")
        return v.strip().lower()


class Receipt(BaseModel):
    schema_version: int = 1
    task_id: str
    conjecture_id: str
    task_type: TaskType
    contributor: str
    display_name: str = ""
    orcid: str = ""
    affiliation: str = ""
    credit_roles: list[str] = Field(default_factory=list)
    kind: Literal["initial", "replication", "dispute"] = "initial"
    verdict: Literal["SUPPORT", "REFUTE", "INCONCLUSIVE"] = "INCONCLUSIVE"
    metrics: dict[str, Any] = Field(default_factory=dict)
    tool_versions: dict[str, str] = Field(default_factory=dict)
    parameters: dict[str, Any] = Field(default_factory=dict)
    hardware_used: str = ""
    artifacts: list[ArtifactRef] = Field(default_factory=list)
    notes: str = ""
    disputes_contributor: str = ""
    dispute_accepted: bool = False
    license: str = "CC-BY-4.0"
    created_at: str = Field(default_factory=utc_now)

    @field_validator("contributor")
    @classmethod
    def _check_handle(cls, v: str) -> str:
        h = v.strip().lstrip("@")
        if not HANDLE_RE.match(h):
            raise ValueError(f"Invalid GitHub handle: {v}")
        return h

    @field_validator("orcid")
    @classmethod
    def _check_orcid(cls, v: str) -> str:
        val = v.strip().replace("https://orcid.org/", "").replace("http://orcid.org/", "")
        if val and not ORCID_RE.match(val):
            raise ValueError(f"Invalid ORCID format (expected 0000-0000-0000-000X): {v}")
        return val

    @field_validator("credit_roles")
    @classmethod
    def _check_credit(cls, roles: list[str]) -> list[str]:
        bad = [r for r in roles if r not in CREDIT_ROLE_SET]
        if bad:
            raise ValueError(f"Unknown CRediT role(s): {bad}")
        return list(dict.fromkeys(roles))
