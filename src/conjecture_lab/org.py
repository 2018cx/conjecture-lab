"""Organization transfer & slug migration helper (e.g. liubendou -> lbd / lbd-research)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

_ORG_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")

MIGRATION_FILES: tuple[str, ...] = (
    "configs/default.yaml",
    "pyproject.toml",
    "README.md",
    "README_EN.md",
    "CHARTER.md",
    "CITATION.cff",
    "CONTRIBUTORS.md",
    "network/ledger.json",
    "org-profile/profile/README.md",
    "org-profile/README.md",
    "scripts/publish_org_profile.sh",
    "src/conjecture_lab/catalog.py",
    "src/conjecture_lab/network/ledger.py",
    ".github/workflows/auto-invite.yml",
)


def current_repo_slug(root_dir: Path) -> str:
    cfg_p = root_dir / "configs" / "default.yaml"
    if cfg_p.exists():
        data = yaml.safe_load(cfg_p.read_text(encoding="utf-8")) or {}
        slug = (data.get("organization") or {}).get("repo_slug")
        if slug:
            return str(slug).strip()
    return "LBD-Literature-Based-Discovery/conjecture-lab"


def migrate_org_slug(
    root_dir: Path,
    new_org: str,
    repo_name: str = "conjecture-lab",
    dry_run: bool = False,
) -> dict[str, Any]:
    org = new_org.strip().lstrip("@")
    if not _ORG_RE.match(org):
        raise ValueError(f"Invalid GitHub organization name: {new_org}")
    rname = repo_name.strip()
    if not _ORG_RE.match(rname.replace(".", "-").replace("_", "-")):
        raise ValueError(f"Invalid repository name: {repo_name}")

    old_slug = current_repo_slug(root_dir)
    if "/" not in old_slug:
        raise ValueError(f"Malformed current repo_slug: {old_slug}")
    old_org, old_repo = old_slug.split("/", 1)
    new_slug = f"{org}/{rname}"
    old_pages = f"{old_org.lower()}.github.io/{old_repo}"
    new_pages = f"{org.lower()}.github.io/{rname}"

    changed: list[dict[str, Any]] = []
    for rel in MIGRATION_FILES:
        fp = root_dir / rel
        if not fp.exists():
            continue
        text = fp.read_text(encoding="utf-8")
        updated = (
            text.replace(old_slug, new_slug)
            .replace(old_pages, new_pages)
            .replace(f"TARGET_ORG: {old_org}", f"TARGET_ORG: {org}")
        )
        # Update placeholder org in org-profile docs & script
        updated = updated.replace("<your-lbd-org>", org)
        if updated != text:
            n_hits = (
                text.count(old_slug)
                + text.count(old_pages)
                + text.count("<your-lbd-org>")
            )
            changed.append({"file": rel, "replacements": n_hits})
            if not dry_run:
                fp.write_text(updated, encoding="utf-8")

    commands = [
        f"gh repo transfer {old_slug} {org}",
        f"git remote set-url origin git@github.com:{new_slug}.git",
        "git add -A && git commit -m \"chore(org): migrate repository metadata to " + new_slug + "\" && git push",
        f"bash scripts/publish_org_profile.sh {org}",
    ]
    return {
        "old_slug": old_slug,
        "new_slug": new_slug,
        "old_pages": old_pages,
        "new_pages": new_pages,
        "dry_run": dry_run,
        "changed_files": changed,
        "commands": commands,
    }
