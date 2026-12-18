# Conjecture Lab Consortium Charter（协作网络宪章）

> Transparent rules for distributed auditing, scoring, authorship, licensing, and grant/IP boundaries.  
> Version: `1.0` · Effective: `2026-12-18`

---

## 1. Mission & Core Principle
Anthropic's *Claude Conjectures* and agentic science generate candidate hypotheses faster than any single lab can verify (**Hypothesis Backlog**). **Conjecture Lab** coordinates independent developers, bioinformaticians, and GPU contributors via a **GitHub-native, zero-server micro-bounty network** so that every reproducible contribution — whether a 10-minute CPU check or a 24 GB GPU fold — is permanently verified, credited, and translated into open scientific outputs.

## 2. Licensing (Open by Default)
- **Code & scripts**: `Apache-2.0` (copyright remains with respective contributors).
- **Receipts, metrics, reports & benchmark data** (`network/receipts/**`, `network/ledger.json`, exported tables): `CC-BY-4.0`.
- **Large artifacts** (`.cif`, `.pdb`, `.tsv`, trajectories): host externally (Zenodo, Hugging Face Dataset, GitHub Release) and commit only the lightweight `< 20 KB` `Receipt JSON` containing the **64-hex SHA-256 digest** and URL.

## 3. Micro-Tasks & Anti-Farming Scoring
Each of the 270 conjectures is split into 6 verifiable micro-tasks (`T1_lit_audit` … `T6_ala_md`) tracked in `network/registry.jsonl`.

| Submission Type | Multiplier | Effect on Task State |
| :--- | :---: | :--- |
| Initial valid receipt | **1.0×** | `OPEN → SUBMITTED` |
| First independent consistent replication | **0.8×** | `SUBMITTED → VERIFIED` |
| Additional consistent duplicates | **0.1×** | Recorded (prevents point farming) |
| Conflicting replication (exceeds tolerance) | **0.2×** | `→ DISPUTED` (calls 3rd-party arbitration) |
| Steward-accepted falsification / dispute | **2.0×** | Rewards catching errors, contamination, or artifacts |

**Integrity guardrails**:
- Self-replication (same GitHub account) is rejected by CI.
- Contributors **cannot** self-set `dispute_accepted: true` inside a receipt; accepted disputes are recorded solely by Stewards in `network/accepted_disputes.json` (protected by `.github/CODEOWNERS`).
- Fabricating metrics, copying another user's artifact hash, or spamming unverified LLM output leads to receipt removal and disqualification from authorship.

## 4. 4-Tier Authorship Ladder & CRediT Attribution
Every merged PR triggers `conjecture-lab net ledger`, deterministically regenerating `CONTRIBUTORS.md` and `CITATION.cff` with [CRediT](https://credit.niso.org/) roles and **ORCID**.

1. **Tier 1 · Contributor** (`≥ 1` merged receipt or code PR)  
   Listed permanently in `CONTRIBUTORS.md`, the Observatory leaderboard, Zenodo dataset metadata, and the consortium banner (**The Conjecture-Lab Consortium**) on community publications.
2. **Tier 2 · Co-Author** (`≥ 50` points, **OR** completed all 6 micro-tasks for `≥ 1` conjecture, **OR** `≥ 1` accepted dispute, **OR** major merged engineering/method PR)  
   Named author on `CITATION.cff` and the corresponding community benchmark paper / preprint (with explicit CRediT roles and ORCID), subject to standard ICMJE manuscript review approval.
3. **Tier 3 · Track Lead** (appointed via issue for 1 `META` cluster or section; reviews `≥ 5` peer PRs & drafts section text)  
   Leading author on the corresponding track paper and priority collaborator for academic wet-lab outreach.
4. **Tier 4 · Steward / Maintainer**  
   Governance, CI integrity, dispute arbitration, and final coordination.

## 5. Grant & Wet-Lab IP Boundary（重要边界说明）
- External grants (such as Anthropic's `$120,000` validation grants) require eligible **academic or non-profit institutions**, and wet-lab experimental IP belongs to the executing lab under the funder's terms.
- **This consortium does NOT promise cash revenue-sharing or splitting of third-party grants among receipt submitters.**
- What the consortium guarantees is **permanent credit, open `CC-BY-4.0`/`Apache-2.0` attribution, transparent co-authorship eligibility, and fair introductions** when wet labs request computational partners on specific conjectures. Any future community compute sponsorships (e.g., Open Collective) will be governed transparently with public ledgers.
