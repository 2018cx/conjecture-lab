"""Configuration loader combining default.yaml, optional profile YAML, and .env."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def find_project_root(start: Path | None = None) -> Path:
    cur = (start or Path.cwd()).resolve()
    for candidate in (cur, *cur.parents):
        if (candidate / "pyproject.toml").exists() and (candidate / "configs").exists():
            return candidate
    return Path(__file__).resolve().parents[2]


class TierConfig(BaseModel):
    provider: Literal["openai_compat", "anthropic"] = "openai_compat"
    model: str
    base_url: str = "https://api.openai.com/v1"
    api_key: str = ""


class EnvSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CONJ_", extra="ignore")

    llm_mode: Literal["auto", "llm", "heuristic"] = "auto"
    provider: Literal["openai_compat", "anthropic"] = "openai_compat"
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"

    explorer_model: str = "gpt-4o-mini"
    explorer_provider: str = ""
    explorer_base_url: str = ""
    explorer_api_key: str = ""

    investigator_model: str = "gpt-4o"
    investigator_provider: str = ""
    investigator_base_url: str = ""
    investigator_api_key: str = ""

    critic_model: str = "o3-mini"
    critic_provider: str = ""
    critic_base_url: str = ""
    critic_api_key: str = ""

    max_concurrency: int = 4
    timeout_seconds: int = 90

    ncbi_email: str = "researcher@example.com"
    ncbi_api_key: str = ""


class PathsConfig(BaseModel):
    db: Path
    catalog_dir: Path
    runs_dir: Path
    cache_dir: Path
    via_align_bin: Path


class AuditConfig(BaseModel):
    literature_max_hits: int = 15
    gc_window_bp: int = 500
    gc_step_bp: int = 250
    gc_zscore_warn: float = 2.5
    gc_zscore_fail: float = 3.5
    min_independent_projects: int = 2
    max_dnds_purifying: float = 0.85
    iptm_pass: float = 0.60
    plddt_pass: float = 80.0
    via_align_score_plus_z_strong: float = 20.0
    via_align_score_plus_z_maybe: float = 12.0
    via_align_z_strong: float = 8.0
    local_esmfold_max_len: int = 400
    local_gpu_vram_gb: int = 8


class DiscoveryConfig(BaseModel):
    prescreen_top_k: int = 100
    explorer_max_windows: int = 50
    investigator_max_leads: int = 20
    critic_max_leads: int = 10
    critic_pass_score: int = 70
    skeptic_veto_enabled: bool = True


class OrgConfig(BaseModel):
    name: str = "LBD"
    display_name: str = "LBD Research"
    tagline: str = "Literature-Based & Biological Discovery"
    repo_slug: str = "LBD-Literature-Based-Discovery/conjecture-lab"
    consortium_name: str = "The LBD Conjecture-Lab Consortium"


class AppConfig(BaseModel):
    root: Path
    paths: PathsConfig
    org: OrgConfig = Field(default_factory=OrgConfig)
    catalog_base_url: str = "https://conjectures.claude.com"
    catalog_index_path: str = "/data/index.json"
    audit: AuditConfig = Field(default_factory=AuditConfig)
    discovery: DiscoveryConfig = Field(default_factory=DiscoveryConfig)
    env: EnvSettings = Field(default_factory=EnvSettings)
    anthropic_api_key: str = ""

    def tier(self, name: Literal["explorer", "investigator", "critic"]) -> TierConfig:
        e = self.env
        provider = getattr(e, f"{name}_provider") or e.provider
        model = getattr(e, f"{name}_model")
        base_url = getattr(e, f"{name}_base_url") or e.base_url
        api_key = getattr(e, f"{name}_api_key") or e.api_key
        if provider == "anthropic" and not api_key:
            api_key = self.anthropic_api_key
        return TierConfig(
            provider=provider,  # type: ignore[arg-type]
            model=model,
            base_url=base_url,
            api_key=api_key,
        )

    def ensure_dirs(self) -> None:
        self.paths.db.parent.mkdir(parents=True, exist_ok=True)
        self.paths.catalog_dir.mkdir(parents=True, exist_ok=True)
        self.paths.runs_dir.mkdir(parents=True, exist_ok=True)
        self.paths.cache_dir.mkdir(parents=True, exist_ok=True)


def _resolve(root: Path, raw: str | Path) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (root / p).resolve()


def load_config(config_path: Path | None = None, root: Path | None = None) -> AppConfig:
    import os

    proj_root = find_project_root(root)
    load_dotenv(proj_root / ".env", override=False)

    cfg_file = config_path or (proj_root / "configs" / "default.yaml")
    data: dict[str, Any] = {}
    if cfg_file.exists():
        data = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {}

    p_raw = data.get("paths", {})
    paths = PathsConfig(
        db=_resolve(proj_root, p_raw.get("db", "data/runs/conjecture_lab.duckdb")),
        catalog_dir=_resolve(proj_root, p_raw.get("catalog_dir", "data/catalog")),
        runs_dir=_resolve(proj_root, p_raw.get("runs_dir", "data/runs")),
        cache_dir=_resolve(proj_root, p_raw.get("cache_dir", "data/cache")),
        via_align_bin=_resolve(proj_root, p_raw.get("via_align_bin", ".local/bin/via-align")),
    )
    cat = data.get("catalog", {})
    env = EnvSettings()
    return AppConfig(
        root=proj_root,
        paths=paths,
        org=OrgConfig(**(data.get("organization") or {})),
        catalog_base_url=cat.get("base_url", "https://conjectures.claude.com"),
        catalog_index_path=cat.get("index_path", "/data/index.json"),
        audit=AuditConfig(**(data.get("audit") or {})),
        discovery=DiscoveryConfig(**(data.get("discovery") or {})),
        env=env,
        anthropic_api_key=os.environ.get("ANTHROPIC_API_KEY", ""),
    )


def load_profile(name_or_path: str | Path, root: Path | None = None) -> dict[str, Any]:
    proj_root = find_project_root(root)
    p = Path(name_or_path)
    if not p.exists():
        candidate = proj_root / "configs" / "profiles" / f"{name_or_path}.yaml"
        if candidate.exists():
            p = candidate
    if not p.exists():
        raise FileNotFoundError(f"Profile not found: {name_or_path}")
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
