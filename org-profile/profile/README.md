<div align="center">

<img src="./banner.svg" alt="LBD Research — Literature-Based &amp; Biological Discovery" width="100%" />

<br/><br/>

[![Live Observatory](https://img.shields.io/badge/Live_Observatory-8_Tabs_EN%2FZH-38BDF8?style=for-the-badge&logo=githubpages&logoColor=white)](https://lbd-literature-based-discovery.github.io/conjecture-lab/)
[![Codespaces](https://img.shields.io/badge/Codespaces-Zero_Install-24292F?style=for-the-badge&logo=github&logoColor=white)](https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab)
[![Colab](https://img.shields.io/badge/Colab-Quickstart-F9AB00?style=for-the-badge&logo=googlecolab&logoColor=white)](https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb)
[![Join Org](https://img.shields.io/badge/Join_LBD-Auto_Invite-A78BFA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md)
[![Charter](https://img.shields.io/badge/Charter-CRediT_%2B_ORCID-FBBF24?style=for-the-badge&logo=orcid&logoColor=white)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CHARTER.md)

[![Code: Apache-2.0](https://img.shields.io/badge/Code-Apache_2.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
[![Data: CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)
[![MCP: 7 Offline Tools](https://img.shields.io/badge/MCP-7_Offline_Tools-A78BFA.svg)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/skills/conjecture-lab/SKILL.md)
[![CI](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml)

</div>

---

**LBD Research** (*Literature-Based & Biological Discovery*) is an open, GitHub-native AI4Science collective that tackles the **Hypothesis Backlog**: agentic AI can now propose hundreds of biological conjectures overnight, far faster than any single lab can test them. We break those conjectures into **10–20 minute, deterministically verifiable micro-tasks** coordinated over Git Pull Requests — with **zero custom servers, zero tokens/blockchains, zero required API keys, a zero-dependency MCP server, and permanent CRediT + ORCID authorship** for every merged contribution.

<details>
<summary><b>中文简介 · 关于 LBD Research（点击展开）</b></summary>
<br/>

**LBD Research（Literature-Based & Biological Discovery）** 是一个面向独立开发者、生信研究者与 GPU 贡献者的开源 AI4Science 协作研究组织。

面对 AI 智能体一夜生成数百项科学猜想而单家实验室验证不过来的「假说堆积」瓶颈，我们将 Anthropic 公开的 270 项 *Claude Conjectures* 拆解为 **1,620 个 10–20 分钟、可被 CI 确定性校验的微任务**，全部基于 **Git PR + GitHub Actions** 零服务器协同：
- **零 API Key 可离线跑通**，8 GB 显存笔记本友好（重型 Boltz-2 / AlphaFold Server 复合物自动导出云卡任务包）；
- **内置 7 工具零依赖 stdio MCP 服务**（`conjecture-lab mcp`），支持 Codespaces / Colab 浏览器零安装启动；
- **鼓励独立复现（`0.8×`）与严谨打假（`2.0×`）**，拦截空跑 `SKIP` 回执防止刷分；
- **每次合并 PR 自动更新 `CONTRIBUTORS.md`、`CITATION.cff` 与 8 标签页中英研究舱**，并自动发送只读组织邀请。代码采用 `Apache-2.0`，验证回执与基准数据采用 `CC-BY-4.0`。

</details>

---

## How the Consortium Works

<div align="center">
<img src="./workflow.svg" alt="Pick Task -> Run &amp; Hash -> CI Verify -> Auto Credit" width="100%" />
</div>

### Let Your Coding Agent Join for You (Claude Code / Cursor / Codex / Antigravity / OpenClaw)
```text
Clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab, install it with uv, run `conjecture-lab quickstart` and `conjecture-lab net next --gpu cpu --track META-06 --ready-only --json`, execute one data-ready micro-task with `net run`, verify the SHA-256 receipt, and show me the PR command before submitting.
```

---

## Official Catalog vs. LBD Conjecture Lab

| Dimension | Official Static Catalog (`conjectures.claude.com`) | LBD `conjecture-lab` |
| :--- | :--- | :--- |
| **Structure** | 270 mostly isolated conjecture cards | **Resonance graph (`421 ms`)**: **220 strong edges** (**157** cross-section, **120** verified blind spots absent from `body.related`) & **12 `META-*` clusters** |
| **`VIA-align` Artifact Control** | README warns reversed helices often hit `Z ≥ 8` | Built-in `struct-redteam`: continuous `N ↔ C` retro-backbone + planar `O` (`1.23 Å`, mean `C_k-N_{k+1}` = `1.3281 Å`) + `x → -x` mirror (`1mbo_A` vs `1ash_A`: `z_fwd=17.45`, `z_rev=-0.32`, `ΔZ=+17.77`) |
| **Prioritization** | Manual browsing | **Bayesian `bits / USD`** planner with Sagan priors & interactive What-If simulator |
| **Non-Triplet Signal** | Not exposed directly | **Voss FFT** periodicity spectrum (`8-bp SNR=98.89` vs `3-bp 1.08`, **91.99×**; **41.74×** vs `sample_phage.fasta`) + `zlib/LZMA` NCD |
| **Lab Claim Tracking** | Per-card `outcome` block | Daily-synced **Opportunity Map**: **248 unclaimed (91.9%)**, **18 being tested**, **4 supported** (`#31–#34`) |
| **Agent & Browser Access** | Static web pages | **7-tool zero-dep stdio MCP server**, `SKILL.md`, `context7.json`, **Codespaces** & **Colab** quickstarts |
| **Verification & Credit** | Single-lab grant applications | **1,620 micro-tasks** (`6` substantive `T3` `SUPPORT` baselines submitted, `152` CPU `T3` data-ready), SHA-256 PR receipts, `SKIP` guard, `CITATION.cff` & **4-tier co-authorship ladder** |

---

## Active Research Tracks (Recruiting Track Leads)

| Track | Sections Bridged | Conjectures | Anchors / Focus | Join |
| :---: | :--- | :--- | :--- | :---: |
| **`META-06`** | `gene-editors × splicing` | `5` (`#230, #288, #284, #58, #150`) | `crispr, trna, pyrobaculum, fanzor` — archaeal tRNA splicing × TnpB/Cas12f/IS1380 | [Apply](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=track_lead.md) |
| **`META-01`** | `gene-editors × genetic-codes × genome-rearrangement × mobile-dna` | `5` (`#90, #98, #255, #216, #78`) | `crispr` — phage DNA modifications & CRISPR-guided editing | [Apply](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=track_lead.md) |
| **`META-03`** | `animals-and-humans × gene-editors × genome-rearrangement × mobile-dna × splicing` | `5` (`#122, #257, #271, #296, #33`) | `coral, nematostella` — cnidarian spliceosomes, retrotransposons & Eco29kI | [Explore](https://lbd-literature-based-discovery.github.io/conjecture-lab/#tab=meta) |
| **`META-02`** | `animals-and-humans × gene-editors × mobile-dna × splicing` | `5` (`#220, #304, #300, #25, #18`) | Retrocopies, LINE-1 piRNAs & vertebrate noncoding ORFs | [Explore](https://lbd-literature-based-discovery.github.io/conjecture-lab/#tab=meta) |

---

## Repositories & Roadmap

| Repository | Description | Status |
| :--- | :--- | :---: |
| [**`conjecture-lab`**](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab) | Flagship Python 3.11+ workbench, CLI, 7-tool MCP server, `SKILL.md`, 1,620 micro-tasks, benchmarks & Observatory builder. | `v0.4.0` · Active |
| [**Live Observatory**](https://lbd-literature-based-discovery.github.io/conjecture-lab/) | Single-file bilingual EN/ZH HTML5 app (zero external CDN): Overview, Star Map, Meta-Clusters, Bayesian Lab, Signal Scope, Tribunal, Opportunities, Bounty Board. | Live · Daily Sync |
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
<sub>Independent, community-driven collective · Not affiliated with Anthropic · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CONTRIBUTING.md">Contributing</a> · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/SECURITY.md">Security</a> · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CODE_OF_CONDUCT.md">Code of Conduct</a> · <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/discussions">Discussions</a></sub>
</div>
