<div align="center">

<img src="./banner.svg" alt="LBD Research — Literature-Based &amp; Biological Discovery" width="100%" />

<br/><br/>

[![Live Observatory](https://img.shields.io/badge/Live_Observatory-7_Tabs-38BDF8?style=for-the-badge&logo=githubpages&logoColor=white)](https://lbd-literature-based-discovery.github.io/conjecture-lab/)
[![Start in 30s](https://img.shields.io/badge/Good_First_Task-30s_Start-34D399?style=for-the-badge&logo=github&logoColor=white)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/1)
[![Join Org](https://img.shields.io/badge/Join_LBD-Auto_Invite-A78BFA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md)
[![Charter](https://img.shields.io/badge/Charter-CRediT_%2B_ORCID-FBBF24?style=for-the-badge&logo=orcid&logoColor=white)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CHARTER.md)

[![Code: Apache-2.0](https://img.shields.io/badge/Code-Apache_2.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
[![Data: CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Release](https://img.shields.io/github/v/release/LBD-Literature-Based-Discovery/conjecture-lab?color=38BDF8)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/releases/latest)
[![CI](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml)

</div>

---

**LBD Research** (*Literature-Based & Biological Discovery*) is an open, GitHub-native AI4Science collective that tackles the **Hypothesis Backlog**: agentic AI can now propose hundreds of biological conjectures overnight, far faster than any single lab can test them. We break those conjectures into **10–20 minute, deterministically verifiable micro-tasks** coordinated over Git Pull Requests — with **zero custom servers, zero tokens/blockchains, zero required API keys, and permanent CRediT + ORCID authorship** for every merged contribution.

<details>
<summary><b>中文简介 · 关于 LBD Research（点击展开）</b></summary>
<br/>

**LBD Research（Literature-Based & Biological Discovery）** 是一个面向独立开发者、生信研究者与 GPU 贡献者的开源 AI4Science 协作研究组织。

面对 AI 智能体一夜生成数百项科学猜想而单家实验室验证不过来的「假说堆积」瓶颈，我们将 Anthropic 公开的 270 项 *Claude Conjectures* 拆解为 **1,620 个 10–20 分钟、可被 CI 确定性校验的微任务**，全部基于 **Git PR + GitHub Actions** 零服务器协同：
- **零 API Key 可离线跑通**，8 GB 显存笔记本友好（重型 Boltz-2 / AlphaFold Server 复合物自动导出云卡任务包）；
- **鼓励独立复现（`0.8×`）与严谨打假（`2.0×`）**，防止脚本刷分；
- **每次合并 PR 自动更新 `CONTRIBUTORS.md`、`CITATION.cff` 与在线研究舱排行榜**，并自动发送只读组织邀请。代码采用 `Apache-2.0`，验证回执与基准数据采用 `CC-BY-4.0`。

</details>

---

## How the Consortium Works

<div align="center">
<img src="./workflow.svg" alt="Pick Task -> Run &amp; Hash -> CI Verify -> Auto Credit" width="100%" />
</div>

### Let Your Coding Agent Join for You (Claude Code / Cursor / Codex)
```text
Clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab, install it with uv, run `conjecture-lab catalog sync && conjecture-lab net next --gpu cpu --track META-02`, execute one micro-task with `net run`, verify the SHA-256 receipt, and show me the PR command before submitting.
```

---

## Official Catalog vs. LBD Conjecture Lab

| Dimension | Official Static Catalog (`conjectures.claude.com`) | LBD `conjecture-lab` |
| :--- | :--- | :--- |
| **Structure** | 270 mostly isolated conjecture cards | **Resonance graph**: 126 cross-section edges & **12 Meta-Conjecture clusters** (plus verified blind-spot filtering against `body.related`) |
| **`VIA-align` Artifact Control** | README warns reversed helices often hit `Z ≥ 8` | Built-in `struct-redteam`: continuous `N ↔ C` retro-backbone + planar `O` (1.23 Å) for `mkdssp` + `x → -x` mirror (`1mbo` vs `1ash`: `z_fwd=17.45`, `z_rev=-0.32`, `ΔZ=+17.77`) |
| **Prioritization** | Manual browsing | **Bayesian `bits / USD`** planner with Sagan priors & interactive What-If simulator |
| **Non-Triplet Signal** | Not exposed directly | **Voss FFT** periodicity spectrum (`8-bp SNR=98.89` vs `3-bp 1.075` on synthetic fixture) + `zlib/LZMA` NCD + hotspot red-teaming |
| **Lab Claim Tracking** | Per-card `outcome` block | Daily-synced **Opportunity Map** ranking unclaimed targets with independent `PRJNA` BioProjects |
| **Verification & Credit** | Single-lab grant applications | **1,620 micro-tasks**, SHA-256 PR receipts, anti-impersonation CI, automated `CITATION.cff` & **4-tier co-authorship ladder** |

---

## Active Research Tracks (Recruiting Track Leads)

| Track | Sections Bridged | Conjectures | Why It Matters | Join |
| :---: | :--- | :---: | :--- | :---: |
| **`META-02`** | `gene-editors × genetic-codes × splicing` | 5 (`#284, #288, #58, #230, #246`) | Archaeal tRNA splicing/modification × TnpB & Cas12f gene editors | [Issue #2](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/2) |
| **`META-01`** | `central-dogma × gene-editors × splicing` | 5 (`#24, #57, #142, #84, #10`) | Large-scale mitochondrial RNA rewriting in eukaryotic protists | [Issue #3](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/3) |
| **`META-03`** | `mobile-dna × splicing` | 5 (incl. `#150, #257`) | Group I intron-like elements & BEL/Pao retrotransposon symbiosis | [Explore in Observatory](https://lbd-literature-based-discovery.github.io/conjecture-lab/#tab=meta) |

---

## Repositories & Roadmap

| Repository | Description | Status |
| :--- | :--- | :---: |
| [**`conjecture-lab`**](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab) | Flagship Python 3.11+ workbench, CLI, `skills/conjecture-lab/SKILL.md`, 1,620 micro-tasks & Observatory builder. | `v0.4.0` · Active |
| [**Live Observatory**](https://lbd-literature-based-discovery.github.io/conjecture-lab/) | Single-file HTML5 app (zero external CDN): Star Map, Meta board, Bayesian Lab, FFT Scope, Tribunal, Opportunity Map, Leaderboard. | Live · Daily Sync |
| `conjecture-benchmarks` | Snapshotted `CC-BY-4.0` community-audited datasets & Zenodo DOI releases. | Planned |
| `via-align-packages` | Prebuilt Linux binaries, containers & Bioconda recipes for `anthropics/via-align`. | Planned |

---

## Authorship & Integrity (Summary)

| Tier | How to Reach | Attribution |
| :--- | :--- | :--- |
| **Tier 1 · Contributor** | `≥ 1` merged receipt or code PR | `CONTRIBUTORS.md`, Observatory wall, Zenodo metadata, Consortium banner |
| **Tier 2 · Co-Author** | `≥ 50` pts **OR** all 6 tasks on `≥ 1` conjecture **OR** `≥ 1` accepted dispute (`2.0×`) | Named author in `CITATION.cff` & benchmark preprint (with CRediT + ORCID) |
| **Tier 3 · Track Lead** | Coordinate 1 `META` cluster or section; review `≥ 5` peer PRs | Leading track author & priority wet-lab collaboration partner |
| **Tier 4 · Steward** | Governance, CI integrity & dispute arbitration | Listed in `network/stewards.json` |

> **Honest IP & Grant Boundary**: External `$120K` validation grants require eligible academic/non-profit institutions; LBD Research does **not** split third-party grant cash. Contributors earn transparent, permanent `CC-BY-4.0` / `Apache-2.0` attribution and co-authorship eligibility. Full rules in [CHARTER.md](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CHARTER.md).

<div align="center">
<sub>Independent, community-driven collective · Not affiliated with Anthropic · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/SECURITY.md">Security</a> · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CODE_OF_CONDUCT.md">Code of Conduct</a> · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/discussions">Discussions</a></sub>
</div>
