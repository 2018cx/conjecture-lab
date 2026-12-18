<div align="center">

<img src="./logo.svg" width="76" height="76" alt="LBD Research" />

# LBD Research

**Literature-Based & Biological Discovery**  
*An open, GitHub-native research collective turning AI-generated scientific hypotheses into community-verified knowledge.*

[![License: Apache-2.0](https://img.shields.io/badge/Code-Apache_2.0-blue.svg)](https://www.apache.org/licenses/LICENSE-2.0)
[![Data: CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-green.svg)](https://creativecommons.org/licenses/by/4.0/)

</div>

---

## Why LBD?

Modern AI agents can now propose hundreds of compelling scientific conjectures overnight — far faster than any single lab can verify them (**the Hypothesis Backlog**).

**LBD** is an open, distributed consortium of independent developers, bioinformaticians, and GPU contributors. Instead of building closed pipelines or bloated servers, we break hard scientific claims into **10–20 minute, deterministically verifiable micro-tasks** coordinated over Git, Pull Requests, and automated CI:

- **Every verified contribution is permanently credited** (ORCID + [CRediT](https://credit.niso.org/) roles + `CITATION.cff` + Zenodo DOI).
- **We reward falsification (`2.0×`) and independent replication (`0.8×`)**, not blind volume.
- **Open by default**: Code under `Apache-2.0`, verification receipts & benchmarks under `CC-BY-4.0`.

> **关于 LBD（中文简介）**：LBD（*Literature-Based & Biological Discovery*）是一个面向独立开发者与研究者的开源 AI4Science 协作研究组织。我们通过 **GitHub-native 零服务器微任务网络**，把海量 AI 生成的科学猜想拆解为 10–20 分钟、可被 CI 确定性校验的小任务；每一位贡献者（无论只跑了一张 GPU 卡还是牵头一个专题）都会通过 **CRediT 角色与 ORCID** 获得永久署名权与 4 级论文共同作者晋升通道。

---

## Flagship Repositories

| Repository | Role | Status |
| :--- | :--- | :---: |
| [**`conjecture-lab`**](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab) | Core AI4Science workbench: 6-gate Bayesian auditor (`bits/$`), `VIA-align` retro-backbone red-teaming, Voss FFT / LZMA NCD discovery engine, 1,620 micro-bounties, and the offline 7-tab HTML5 Observatory. | Active (`v0.4.0`) |
| [**Live Observatory**](https://lbd-literature-based-discovery.github.io/conjecture-lab/) | Interactive 270-conjecture resonance star map, Meta-Conjectures, Bayesian What-If simulator, opportunity map, and live contributor leaderboard. | Live (Pages) |
| `conjecture-benchmarks` *(planned)* | Snapshotted `CC-BY-4.0` community-audited datasets & Zenodo DOI releases. | Roadmap |
| `via-align-packages` *(planned)* | Prebuilt Linux binaries / Docker images / Bioconda recipes for `anthropics/via-align`. | Roadmap |

---

## Join the Consortium in 30 Seconds

1. **Read the rules**: [CHARTER.md](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CHARTER.md) (4-tier authorship ladder, anti-farming scoring, grant & wet-lab IP boundaries).
2. **Pick a micro-task matching your hardware** (`cpu`, `gpu_8gb`, or `gpu_24gb`):
   ```bash
   conjecture-lab net next --gpu cpu
   conjecture-lab net next --track META-02   # team up on a specific Meta-Conjecture paper!
   ```
3. **Run, pack with SHA-256, and submit a PR**:
   ```bash
   conjecture-lab net run --task conj_4__T1_lit_audit --orcid 0000-0000-0000-000X
   conjecture-lab net submit --task conj_4__T1_lit_audit
   ```
4. **Join the GitHub Organization automatically**: Merge your first PR to receive an instant invite, or [open a `[Join]` issue](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md).
5. **Want to lead a paper track?** Open a `[Track Lead]` issue in `conjecture-lab` to coordinate a `META-XX` cluster or catalog section.

---

*LBD Research is an independent, community-driven collective and is not affiliated with Anthropic.*
