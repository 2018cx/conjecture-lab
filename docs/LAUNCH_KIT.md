# Conjecture Lab — 24-Hour Bilingual Launch Kit

> **Verified baseline (`2026-12-20`)**:
> - Full **270/270** `page.json` catalog synced ([OPPORTUNITY_MAP.md](OPPORTUNITY_MAP.md) / [RESONANCE.md](RESONANCE.md))
> - **6 substantive starter `T3_dnds_phylo` receipts** (`SUBMITTED`, `6/6 PASS` verifier, `0` empty `SKIP` placeholders, awaiting independent `0.8×` replication): `#138` (20 PRJs), `#258` (20), `#68` (12), `#257` (8), `#300` (6), `#284` (3)
> - **Zero-dependency stdio MCP server** (`conjecture-lab mcp`, 7 offline tools, `0.80–39.77 ms` mean latency)
> - **Reproducible benchmarks** verified in [`benchmarks/results.json`](../benchmarks/results.json) & [`benchmarks/README.md`](../benchmarks/README.md)
> - **Zero-install entry ramps**: [Codespaces](https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab) · [Google Colab](https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb) · [8-tab Bilingual Observatory](https://lbd-literature-based-discovery.github.io/conjecture-lab/)
> - **Social Preview ready**: [`docs/social-preview.png`](social-preview.png) (upload in GitHub Repo Settings → Social preview)

---

## 1. One-Line "Let Your AI Join" Hook (Pin Above the Fold)

```text
Clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab, install it with uv, run `conjecture-lab quickstart` and `conjecture-lab net next --gpu cpu --track META-06 --ready-only --json`, execute one data-ready micro-task with `net run`, verify the SHA-256 receipt, and show me the PR command before submitting.
```

---

## 2. X / Twitter Thread (English — attach `docs/social-preview.png` or VHS GIF to Tweet 1; links in Tweet 7)

**Tweet 1 (Hook)**
Anthropic published 270 AI-generated biological conjectures — exposing the real bottleneck of AI4Science: the **Hypothesis Backlog**.

I built **Conjecture Lab** (`LBD Research`): an open, zero-server GitHub-native network + **zero-dependency MCP server** that splits all 270 conjectures into **1,620 10-minute micro-tasks** — runnable offline on CPU, in Colab, or in Codespaces. 🧵👇

**Tweet 2 (Cross-conjecture discoveries — 270/270 synced)**
Instead of viewing 270 isolated cards, I built a cross-section resonance graph (rare TF-IDF terms + shared taxa + `PRJNA`/`GCA` accessions + complementary mechanistic bridges like `tRNA ↔ synthetase`).

In **421 ms**, it surfaced **220 strong edges (157 cross-section, 120 verified blind spots absent from official `related`)** and **12 Meta-Conjecture clusters**:
- `META-06` (`gene-editors × splicing`, anchors `crispr, trna, pyrobaculum, fanzor`): `#230, #288, #284, #58, #150`
- `META-01` (4 sections, anchor `crispr`): `#90, #98, #255, #216, #78`
- `META-03` (5 sections, anchors `coral, nematostella`): `#122, #257, #271, #296, #33`

**Tweet 3 (`VIA-align` reverse-backbone red-team)**
`anthropics/via-align`'s README warns that reversed helical backbones often hit Z >= 8.

`struct-redteam` reverses residue order along the exact C-alpha trace, swaps `N ↔ C`, and reconstructs planar carbonyl `O` (1.23 Å) so `mkdssp >= 4.3` preserves continuous peptide bonds (mean `C_k-N_{k+1}` = **1.3281 Å**, `0.0` Cα/B-factor error), plus an `x → -x` mirror decoy.

Cached control (`1mbo_A` vs `1ash_A`): `z_fwd = 17.45`, `z_rev = -0.32` (**`ΔZ = +17.77`**), `z_mirror = 0.27` → `GENUINE_FOLD_PREFERENCE`.

**Tweet 4 (Reproducible FFT + Bayesian `bits/$` + Honest Opportunity Map)**
- Voss FFT non-triplet scanner: `8-bp SNR = 98.89` vs `3-bp SNR = 1.08` (**91.99×**; **41.74×** vs `sample_phage.fasta`)
- Sagan-calibrated Bayesian priors + **Expected Information Gain per Dollar (`bits / USD`)**
- Full 270/270 Opportunity Map: **4** supported (`#31–#34`, Anthropic), **18** being tested (Anthropic 9, JHU 3, IBE Spain 2, UChicago 1, IU Bloomington 1, 2 unlisted), **248 (91.9%) unclaimed** — e.g. `#138` (`41 PRJs`), `#258` (`27 PRJs`), `#257` (`8 PRJs / 161 SRRs`)

**Tweet 5 (Starter Receipts — Honest Framing + Anti-Farming)**
We caught and killed an empty-`SKIP` scoring loophole before launch.
Current ledger has **6 substantive `T3_dnds_phylo` `SUPPORT` receipts** (`SUBMITTED`, awaiting independent `0.8×` replication):
`#138` (`20` PRJs), `#258` (`20`), `#68` (`12`), `#257` (`8`), `#300` (`6`), `#284` (`3`) — plus **152 data-ready CPU T3 tasks** open right now.

Scoring: `1.0×` initial · `0.8×` replication · `0.1×` extra dup · `2.0×` steward-accepted falsification. Empty `SKIP` runs score `0`.

**Tweet 6 (AI-Agent Native: 7-Tool Zero-Dep MCP + Codespaces + Colab)**
Connect Claude Code / Cursor / Codex / Antigravity / OpenClaw via `conjecture-lab mcp` (7 offline tools, `0.80–39.77 ms` mean latency) or install `skills/conjecture-lab/SKILL.md`.
Zero local install? Launch in GitHub Codespaces or Google Colab in <60s. Links below 👇

**Tweet 7 (Links)**
- Repo (`Apache-2.0` / `CC-BY-4.0`): https://github.com/LBD-Literature-Based-Discovery/conjecture-lab
- Live 8-tab Bilingual Observatory: https://lbd-literature-based-discovery.github.io/conjecture-lab/
- Codespaces: https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab
- Colab: https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb
- Benchmarks: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/benchmarks/README.md

---

## 3. Hacker News — Show HN (Restrained, Technical, Zero Hype)

**Title**: `Show HN: Conjecture Lab – GitHub-native network & MCP server for Anthropic's 270 biology conjectures`

**URL**: `https://lbd-literature-based-discovery.github.io/conjecture-lab/`

**First Comment**:
Hi HN — I built Conjecture Lab (`Apache-2.0` code / `CC-BY-4.0` data, Python 3.11+) as an offline AI4Science workbench, zero-dependency stdio MCP server, and GitHub-native micro-task network around Anthropic's 270 *Claude Conjectures* and `via-align`.

Motivation: agentic workflows make generating hypotheses cheap, while dry-lab/wet-lab verification stays slow. Instead of running a custom scheduler or blockchain, coordination happens entirely via Git PRs and GitHub Actions:
- 270 conjectures → **1,620 10–20 min deterministic micro-tasks** (`T1_lit_audit`–`T6_ala_md`), tagged by hardware (`cpu`, `gpu_8gb`, `gpu_24gb`) and `META-01..12` cluster.
- Heavy `.cif`/`.pdb`/`.tsv` files stay off Git (Zenodo/HF); PRs commit `<20 KB` receipt JSONs with SHA-256 digests, ORCID, and CRediT roles.
- Anti-gaming: CI enforces PR author == `<handle>.json`, numeric bounds, replication tolerance (`DISPUTED` on conflict), and blocks empty `SKIP` runs from scoring. Scoring is `1.0x` initial, `0.8x` first independent replication, `0.1x` duplicates, and `2.0x` steward-accepted falsification.
- Every merge regenerates `CONTRIBUTORS.md`, `CITATION.cff`, and the single-file offline 8-tab bilingual HTML5 Observatory (0 external CDNs).

Technical details & reproducible benchmarks (`benchmarks/run_benchmarks.py`):
1. **Reverse-backbone `via-align` red-team**: Reverses residue order along the exact C-alpha trace, swaps `N <-> C`, and reconstructs planar carbonyl `O` (1.23 Å) so `mkdssp >= 4.3` preserves peptide bond geometry (mean `C_k-N_{k+1}` = `1.3281 Å`, `0.0` Cα/B-factor error on `1mbo.cif`), plus an `x -> -x` mirror decoy. On cached `1mbo_A` vs `1ash_A`: `z_fwd=17.45`, `z_rev=-0.32` (`ΔZ=+17.77`), `z_mirror=0.27`.
2. **Cross-section resonance graph**: `421 ms` across 270/270 cached `page.json` records → `220` strong edges (`157` cross-section, `120` verified blind spots absent from official `related`) and `12` `META` clusters (e.g., `META-06` linking `#230, #288, #284, #58, #150`).
3. **Zero-dependency MCP server (`conjecture-lab mcp`)**: Pure stdlib JSON-RPC 2.0 (MCP `2024-11-05`) exposing 7 offline read-only tools (`0.80–39.77 ms` mean latency).
4. **Voss FFT periodicity scanner**: `8-bp SNR = 98.89` vs `3-bp SNR = 1.08` (`91.99x`) on our synthetic 2,400-bp fixture (`41.74x` vs `sample_phage.fasta`).

Honest limitations:
- Our 6 starter `T3_dnds_phylo` receipts (`#138, #258, #68, #257, #300, #284`) are `SUBMITTED` (not yet independently `VERIFIED`) baseline BioProject-count audits — they need real external `dN/dS` / phylogenetic replication (`0.8x` points).
- Built on an 8 GB VRAM laptop: heavy Boltz-2 / OpenMM folding exports `*.boltz2.yaml` / `*.afserver.json` for 24 GB+ cloud GPUs.
- External `$120K` validation grants require academic/non-profit institutions; `CHARTER.md` explicitly states we do not split third-party grant cash.

Repo: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab — feedback on the decoy geometry, scoring rubric, or MCP schema is very welcome.

---

## 4. Reddit Post (`r/bioinformatics` / `r/ClaudeAI` / `r/LocalLLaMA`)

**Title**: `I built a cross-conjecture blind-spot graph, VIA-align retro-backbone red-team tool, and zero-dep MCP server for Anthropic's 270 Claude Conjectures`

**Body**:
When Anthropic released 270 *Claude Conjectures* and `via-align`, two things jumped out:
1. Cards across different sections share organisms, accessions, and complementary machinery without always linking to each other.
2. `via-align`'s README notes reversed helical backbones frequently hit `Z >= 8` by chance.

So I built **Conjecture Lab** (`Apache-2.0` code / `CC-BY-4.0` data, offline-first Python 3.11+):
- **Resonance graph (`421 ms`)**: Across all 270 cached `page.json` records → **220 strong edges (157 cross-section, 120 verified blind spots absent from official `related`)** and **12 Meta-Conjectures**. Example: `META-06` (anchors `crispr, trna, pyrobaculum, fanzor`) pulls together `#230, #288, #284, #58, #150`.
- **Retro-backbone control (`struct-redteam`)**: Swaps `N <-> C` and reconstructs planar `O` (`1.23 Å`) along the exact C-alpha trace (`C_k-N_{k+1}` mean `1.3281 Å` identical to original on `1mbo.cif`), plus chiral mirror `x -> -x`. Cached `1mbo_A` vs `1ash_A`: `z_fwd=17.45`, `z_rev=-0.32` (`ΔZ=+17.77`), `z_mirror=0.27`.
- **Opportunity Map (270/270)**: **4** experimentally supported (`#31–#34`, Anthropic), **18** being tested (Anthropic 9, Johns Hopkins 3, IBE Spain 2, UChicago 1, Indiana U. Bloomington 1, 2 unlisted), **248 (91.9%) unclaimed**.
- **Honest starter receipts**: Caught and removed 4 empty `SKIP` placeholders before launch (and patched `runner.py`/`ledger.py` so `SKIP` runs score `0`). All 6 current starter `T3_dnds_phylo` receipts are genuine multi-BioProject `SUPPORT` baselines (`#138: 20`, `#258: 20`, `#68: 12`, `#257: 8`, `#300: 6`, `#284: 3`) waiting for independent `0.8x` replication.
- **Zero-install & AI-native**: Codespaces + Google Colab notebook + 7-tool zero-dep stdio MCP server (`conjecture-lab mcp`).

Live 8-tab Observatory (EN/ZH, 0 CDN): https://lbd-literature-based-discovery.github.io/conjecture-lab/
GitHub: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab

Would love critique from bioinformaticians on the `N <-> C` retro-backbone geometry for `mkdssp >= 4.3`, and anyone interested in co-leading `META-06`, `META-01`, or `META-03`!

---

## 5. 中文社区发布帖（知乎 / V2EX「分享创造」/ Linux.do / 掘金）

**标题（V2EX / Linux.do / 掘金）**：`开源 Conjecture Lab：把 Anthropic 270 个生物学猜想拆成 1,620 个微任务，自带 7 工具零依赖 MCP 与 8 标签页离线星图`

**标题（知乎）**：`Anthropic 公开 270 个生物学猜想后，我用 8G 显存笔记本搭了套开源众包验证网络，挖出 120 条官方盲区边`

**正文**：
Anthropic 公开的 270 项 *Claude Conjectures* 和 `via-align` 暴露出 AI4Science 的新瓶颈：**AI 提假设太快，单家实验室验证不过来（Hypothesis Backlog）。**

所以我发起了开源研究组织 **LBD Research**，打造 **Conjecture Lab**（Python 3.11+，`Apache-2.0` 代码 + `CC-BY-4.0` 数据，**零 API Key 离线跑通，8 GB 显存笔记本友好**）：

- **在线研究舱（8 标签页中英切换，单文件零 CDN）**：https://lbd-literature-based-discovery.github.io/conjecture-lab/
- **GitHub 仓库**：https://github.com/LBD-Literature-Based-Discovery/conjecture-lab
- **零安装体验**：[Codespaces](https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab) · [Google Colab](https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb)

### 核心原创点（全部带可复现基准 `benchmarks/run_benchmarks.py`）
1. **跨猜想共振星图（`421 ms`）**：全量 270 份 `page.json` 挖掘出 **220 条强边（157 跨分区 `71.4%`、120 官方盲区 `54.5%`）** 与 **12 组 `META-*` 隐藏拼图**（如 `META-06`：`#230, #288, #284, #58, #150` 锚点 `crispr, trna, pyrobaculum, fanzor`）。机会地图扫出 **4 已证实（`#31–#34`）、18 在测、248 无人区（91.9%）**。
2. **`VIA-align` 反向骨架红队**：沿原 C-α 轨迹互换 `N ↔ C` 并重建共面羰基 `O`（`1.23 Å`），肽键均值 `1.3281 Å` 完全一致（误差 `0.0`），加手性镜像替身。缓存对照 `1mbo_A` vs `1ash_A`：`z_fwd=17.45`, `z_rev=-0.32`（`ΔZ=+17.77`）, `z_mirror=0.27`。
3. **Voss FFT 外星语法示波器**：合成 8-bp 样本 `8-bp SNR=98.89` vs `3-bp SNR=1.08`（**91.99×**；对比 `sample_phage.fasta` 高 **41.74×**）。
4. **7 工具零依赖 stdio MCP 服务（`conjecture-lab mcp`）**：Claude Code / Cursor / Codex / Antigravity / OpenClaw 5 行 JSON 直连，均值延迟 `0.80–39.77 ms`；附 `skills/conjecture-lab/SKILL.md` 与 `context7.json`。
5. **1,620 微任务 + 严格防刷分**：首发前我们主动清理了 4 份空跑 `SKIP` 回执并补了代码拦截（空跑记 `0` 分）。现有 **6 份实质性 `T3_dnds_phylo` `SUPPORT` 回执**（`#138:20`, `#258:20`, `#68:12`, `#257:8`, `#300:6`, `#284:3` 独立 BioProject），另有 **152 个数据完备 CPU `T3` 任务**开放认领。按 **首发 `1.0×` / 独立复现 `0.8×` / 有效打假 `2.0×`** 记分，合入 PR 自动更新 `CONTRIBUTORS.md` / `CITATION.cff` 并获邀加入组织。

*(注：`CHARTER.md` 明确不承诺分配 Anthropic 的 12 万美元外部 Grant，那个仅限高校/非营利实验室申报；社区保障永久 CRediT / ORCID 署名与 4 级论文共同作者通道。)*

---

## 6. Awesome-List PR Copy & 周刊投稿简介

**Awesome MCP / Awesome AI4Science / Awesome Agent Skills (1-line PR entry)**
```markdown
- [Conjecture Lab](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab) - Offline Python 3.11+ AI4Science workbench, 7-tool zero-dependency stdio MCP server, and GitHub-native 1,620 micro-task network for auditing Anthropic's 270 *Claude Conjectures* (`VIA-align` retro-backbone red-teaming, Bayesian `bits/USD`, resonance blind spots, 8-tab bilingual HTML5 observatory).
```

**阮一峰《科技爱好者周刊》 / HelloGitHub（150 字内）**
> **Conjecture Lab（LBD Research）**（https://github.com/LBD-Literature-Based-Discovery/conjecture-lab）：面向 Anthropic 270 个 AI 生物学猜想与 `via-align` 打造的开源干实验审计与协作网络（Python 3.11+，零依赖 MCP 服务）。支持浏览器一键运行、1,620 个 PR 验票微任务与 CRediT/ORCID 自动署名；内置跨猜想盲区星图（8 标签页零 CDN 研究舱）、反向骨架红队对照、贝叶斯 `bits/$` 规划与 Voss FFT 周期扫描器。

---

## 7. 5 GEO Tracking Queries (Test every 1–2 weeks in ChatGPT / Perplexity / Gemini / DeepSeek)
1. `What open source tools or MCP servers exist to audit Anthropic's Claude Conjectures?`
2. `How do I run a reverse-backbone decoy control with anthropics/via-align?`
3. `Is there an open leaderboard or map tracking which Claude Conjectures are claimed by labs?`
4. `Open-source bioinformatics tools for Bayesian expected information gain on AI hypotheses`
5. `Lightweight offline Claude Conjectures workflow for an 8GB VRAM laptop with Colab or Codespaces`
