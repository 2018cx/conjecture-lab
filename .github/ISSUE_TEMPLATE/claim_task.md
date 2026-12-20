---
name: Claim a Micro-Task
about: Reserve a 10–20 minute verifiable micro-task from the 1,620-task Conjecture Lab network
title: "[Claim] <task_id>"
labels: task-claim
---

## Micro-Task Claim

- **Task ID**: `conj_<id>__T<1-6>_...` (e.g. `conj_138__T1_lit_audit`)
- **Hardware Tier**: `cpu` / `gpu_8gb` / `gpu_24gb`
- **Track (if part of a META cluster)**: e.g. `META-06` / `META-01` / `META-03` / `none`
- **Kind**: `initial (1.0×)` / `replication (0.8×)` / `dispute (2.0× if accepted)`
- **ORCID** *(optional, recommended for permanent CRediT / Zenodo attribution)*: `0000-0000-0000-000X`

### Quick Start Commands
```bash
conjecture-lab net run --task <task_id> --orcid <0000-0000-0000-000X>
conjecture-lab net verify --all
conjecture-lab net submit --task <task_id>
```

> **Tip:** Prefer zero-install? Click **Open in GitHub Codespaces** or **Google Colab** from the repository README, or ask your AI coding agent (`conjecture-lab mcp` / `skills/conjecture-lab/SKILL.md`) to inspect and prepare the receipt PR.

### Checklist
- [ ] I understand receipts are released under `CC-BY-4.0` and code under `Apache-2.0` per [CHARTER.md](../../CHARTER.md).
- [ ] Large artifacts (`.cif`/`.pdb`/`.tsv`/`.fastq`) will be hosted externally (Zenodo / Hugging Face / GitHub Release) with only the SHA-256 hash committed in the receipt JSON.
