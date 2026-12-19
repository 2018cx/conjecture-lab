# Conjecture Lab — 全网 24 小时集中发布弹药包（Launch Kit）

> **状态**：已于 `2026-12-19` 完成全量 270/270 `page.json` 扫描（[OPPORTUNITY_MAP.md](OPPORTUNITY_MAP.md) / [RESONANCE.md](RESONANCE.md)）与首批 5 份 `T3_dnds_phylo` 回执验票（`5/5 PASS`），以下数据均为当前已实测结果，可直接发布。

---

## 一、一句「让你的 AI 自己来装并加入协作网络」病毒钩子（适合放推文/帖子首屏）

```text
Clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab, install it with uv, run `conjecture-lab catalog sync && conjecture-lab net next --gpu cpu --track META-02`, execute one 10-minute micro-task with `net run`, verify the SHA-256 receipt, and show me the PR command before submitting.
```

---

## 二、X / Twitter 英文 Thread（首条配在线研究舱星图截图或 15 秒录屏，链接放评论区防限流）

**Tweet 1 (Hook)**
Anthropic just dropped 270 AI-generated biological conjectures — and exposed the real bottleneck of AI4Science: the **Hypothesis Backlog**.

No single lab can audit them all. So over the past 24 hours I built **Conjecture Lab** (`LBD Research`): an open, zero-server GitHub-native network that splits all 270 conjectures into **1,620 10-minute micro-tasks**.

Every merged PR with a SHA-256 receipt gets permanent CRediT + ORCID authorship — and an automatic invite to the GitHub org. 🧵👇

**Tweet 2 (Cross-conjecture discoveries)**
Instead of viewing 270 isolated cards, I ran a cross-section resonance graph over the catalog (rare TF-IDF terms + shared taxa + `PRJNA` accessions + complementary mechanistic bridges like `tRNA ↔ synthetase`).

It found **220 strong edges (157 cross-section, 120 outside Anthropic's official `related` links)** and **12 Meta-Conjecture clusters** across all 270 full `page.json` pages, e.g.:
- `META-06` (`gene-editors × splicing`, anchors `crispr, trna, pyrobaculum, fanzor`): archaeal tRNA splicing × TnpB/Cas12f/IS1380 editors (`#284`, `#288`, `#58`, `#230`, `#150`)
- `META-10` (`animals-and-humans × genome-rearrangement`, anchors `sharks, dipus, jaculus`): shark/jerboa immune & receptor anomalies (`#52`, `#252`, `#207`, `#22`, `#14`)
- `META-01` (4 sections, anchor `crispr`): phage DNA modification & CRISPR-guided editing (`#90`, `#98`, `#255`, `#216`, `#78`)

**Tweet 3 (VIA-align reverse-backbone red-team)**
Anthropic's own `via-align` README warns that helical backbones read backwards frequently hit Z >= 8 by chance.

So I built `struct-redteam`: it reverses the residue order along the exact C-alpha trace, swaps `N ↔ C`, and reconstructs planar carbonyl `O` (1.23 Å) so `mkdssp 4.6` keeps continuous peptide bonds (plus a chiral-mirror `x → -x` decoy).

On `1mbo` vs `1ash` (15.1% identity): `z_fwd = 17.45`, `z_rev = -0.32` (`ΔZ = +17.77`), `z_mirror = 0.27` → `GENUINE_FOLD_PREFERENCE`.

**Tweet 4 (Bayesian bits/$ + FFT alien syntax)**
No hand-wavy 70/100 averages:
- Sagan-calibrated Bayesian priors (e.g., `#4` candidate 23rd amino acid starts at 8% → 20.0% after 5 independent `PRJNA` projects)
- Ranks remaining dry-lab / cloud-GPU / wet-lab assays by **Expected Information Gain per Dollar (`bits / USD`)**
- Voss FFT periodicity scanner catches non-triplet 5/8/16-bp peaks (e.g., `SNR = 98.89` at 8-bp vs `1.075` at 3-bp on our synthetic fixture)

**Tweet 5 (Opportunity Map — 270 live scan)**
We also built a daily-synced Opportunity Map tracking every conjecture's experimental/claim status (270/270 `page.json` scanned):
- **4** experimentally supported (`#31–#34`, all by Anthropic)
- **18** being tested (Anthropic 9, Johns Hopkins 3, IBE Spain 2, UChicago 1, Indiana U. Bloomington 1, plus 2 unlisted: `#7`, `#18`)
- **248 (91.9%)** still **unclaimed** — e.g. `#138` (41 BioProjects), `#258` (27), `#257` (8 BioProjects / 161 SRRs)!

**Tweet 6 (Anti-farming + Join in 30s)**
How we keep crowd verification clean:
- `1.0×` initial · `0.8×` first independent replication · `0.1×` extra duplicates
- **`2.0×` for accepted falsifications / catching artifacts**
- CI enforces PR author = receipt filename, SHA-256 digests, and numeric tolerance conflict detection
- 4-tier authorship ladder → `CONTRIBUTORS.md` & `CITATION.cff` auto-updated on every merge

Also ships with `skills/conjecture-lab/SKILL.md` for Claude Code / Cursor / Codex. Links below 👇

**Tweet 7 (Reply with links)**
- Repo (Apache-2.0 / CC-BY-4.0): https://github.com/LBD-Literature-Based-Discovery/conjecture-lab
- Live 7-tab Observatory (single-file HTML5, 0 CDN): https://lbd-literature-based-discovery.github.io/conjecture-lab/
- Org: https://github.com/LBD-Literature-Based-Discovery
- Consortium Charter: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/CHARTER.md

---

## 三、Hacker News — Show HN（克制、纯技术、零营销词）

**Title**: `Show HN: Conjecture Lab – A GitHub-native network to audit Anthropic's 270 biology conjectures`

**URL**: `https://lbd-literature-based-discovery.github.io/conjecture-lab/`

**First Comment**:
Hi HN — I built Conjecture Lab (Python 3.11+, Apache-2.0 code / CC-BY-4.0 data) as a lightweight workbench and GitHub-native micro-bounty network around Anthropic's 270 *Claude Conjectures* and their open-source `via-align` aligner.

The motivation is simple: agentic discovery makes generating hypotheses cheap, while dry-lab/wet-lab verification stays slow. Instead of spinning up a custom distributed scheduler or token/blockchain, coordination happens entirely over Git PRs and GitHub Actions:
- `network/registry.jsonl` splits all 270 conjectures into 1,620 10–20 minute deterministic micro-tasks (`T1_lit_audit` through `T6_ala_md`), tagged by hardware (`cpu`, `gpu_8gb`, `gpu_24gb`) and cross-section `META-01..12` cluster.
- Contributors keep large `.cif`/`.pdb`/`.tsv` files off Git (Zenodo/HF) and submit a `<20 KB` receipt JSON with SHA-256 hashes, tool versions, ORCID, and CRediT roles.
- CI checks schema, numeric bounds, anti-impersonation (PR author must match `<handle>.json`), and replication tolerance against earlier receipts (conflicts flag the task `DISPUTED`). Scoring is `1.0x` initial, `0.8x` first independent replication, `0.1x` additional duplicates, and `2.0x` for steward-accepted falsifications/disputes.
- On merge, `CONTRIBUTORS.md`, `CITATION.cff`, and the single-file offline HTML5 Observatory (GitHub Pages, 0 external CDNs) rebuild automatically.

A few technical bits I enjoyed building:
1. **Reverse-backbone `via-align` red-team (`struct-redteam`)**: Anthropic's README notes that reversed helical backbones frequently hit Z >= 8. Simply reversing residue order causes `mkdssp` to treat every peptide bond as a chain break, so we reverse the C-alpha trace, swap `N <-> C`, and reconstruct planar carbonyl `O` (1.23 Å) while preserving exact decimal B-factors, plus an `x -> -x` chiral mirror. On `1mbo` vs `1ash` (15.1% identity): `z_fwd=17.45`, `z_rev=-0.32`, `z_mirror=0.27`.
2. **Bayesian `bits/USD` planner**: Sagan-calibrated priors + likelihood ratios + closed-form expected information gain per dollar to rank what to run next.
3. **Cross-section resonance graph**: Across all 270 cached `page.json` pages (filtering bold markdown headings and high-DF boilerplate), surfaced 220 strong edges (157 cross-section, 120 verified blind spots not listed in official `related`) and 12 Meta-Conjecture clusters (e.g., `META-06` linking archaeal tRNA splicing and TnpB/Cas12f/IS1380 editors `#284`, `#288`, `#58`, `#230`, `#150` anchored by `crispr, trna, pyrobaculum, fanzor`).

Honest limitations:
- Works completely offline with heuristic fallback, so initial `net run` receipts are baselines, not substitutes for deep wet-lab/SRA analysis.
- Built on an 8 GB VRAM laptop, so heavy Boltz-2 / OpenMM tasks export `*.boltz2.yaml` and `*.afserver.json` bundles for 24 GB+ cloud GPUs rather than folding locally.
- External $120K validation grants require academic/non-profit labs; `CHARTER.md` explicitly states we do not split third-party grant money — contributors earn permanent CC-BY-4.0 / CRediT / ORCID attribution and co-authorship eligibility.

Repo: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab — feedback on the scoring rubric, decoy geometry, or Bayesian assay priors is very welcome.

---

## 四、Reddit 实测帖（适配 `r/bioinformatics` / `r/ClaudeAI` / `r/MachineLearning`）

**Title**: `I built a cross-conjecture graph & reverse-backbone VIA-align red-team tool for Anthropic's 270 Claude Conjectures (1,620 micro-tasks, open source)`

**Body**:
When Anthropic released 270 *Claude Conjectures* and `via-align`, two things stood out to me:
1. All 270 conjectures are presented as relatively isolated cards, yet several across different sections clearly share organisms, accessions, or complementary machinery.
2. Their own `via-align` README candidly notes a huge caveat: 33/67 reversed backbones got a hit with Z >= 8 against 2.27M chains (even worse for helical proteins).

I put together **Conjecture Lab** (Python 3.11+, zero-API-key offline mode, Apache-2.0 / CC-BY-4.0) to poke at both:
- **Resonance graph**: Surfaced 220 strong edges (157 cross-section, 120 outside official `related` links) and 12 multi-section clusters after syncing all 270 `page.json` pages. A highlight is `META-06` (anchors: `crispr, trna, pyrobaculum, fanzor`), pulling together `#284` (archaeal TnpB relatives cleaving tRNA), `#288` (tRNA intron guiding self-pseudouridylation), `#58` (Cas12f tracrRNA/crRNA spliced like tRNA exons), `#230` (IS1380 targeting tRNA genes), and `#150` (Group I intron-like elements).
- **Reverse-backbone decoy (`struct-redteam`)**: Swaps `N <-> C` and reconstructs planar carbonyl `O` (1.23 Å) along the reversed C-alpha trace so `mkdssp >= 4.3` doesn't break the chain, plus an `x -> -x` mirror. On `1mbo` vs `1ash` (`15.1%` id): `z_fwd=17.45` vs `z_rev=-0.32` (`ΔZ=+17.77`), `z_mirror=0.27`.
- **Opportunity map**: Full 270/270 `page.json` scan shows **4 experimentally supported** (`#31–#34`, Anthropic), **18 being tested** (Anthropic 9, Johns Hopkins 3, IBE Spain 2, UChicago 1, Indiana U. Bloomington 1, plus 2 without a listed org: `#7`, `#18`), and **248 (91.9%) still unclaimed** (top-scoring unclaimed: `#138` with 41 BioProjects, `#258` with 27, `#257` with 8 BioProjects / 161 SRRs).
- **Bayesian `bits/USD` planner & Voss FFT scanner**: Replaces arbitrary scores with Sagan priors and expected information gain per dollar; exports `*.boltz2.yaml` / `*.afserver.json` for anyone on an 8 GB VRAM laptop.

Since one person can't audit 270 conjectures, I also wired up a **GitHub-native consortium (`LBD-Literature-Based-Discovery`)** with 1,620 10–20 min micro-tasks. Each PR submits a `<20 KB` SHA-256 receipt (not big `.cif` files); CI validates schema/bounds/tolerances and updates `CONTRIBUTORS.md` and `CITATION.cff` (`1.0x` initial, `0.8x` replication, `2.0x` accepted falsification).

Live single-file observatory (no CDN): https://lbd-literature-based-discovery.github.io/conjecture-lab/
GitHub: https://github.com/LBD-Literature-Based-Discovery/conjecture-lab

Curious what real bioinformaticians think of the `N <-> C` retro-backbone geometry for `mkdssp 4.6`, and whether anyone wants to co-lead `META-01` or `META-02`!

---

## 五、中文社区发射帖（知乎 / V2EX「分享创造」/ Linux.do / 生信群）

**标题（V2EX / Linux.do）**：`开源了个 GitHub-native 科研协作网络 Conjecture Lab：把 Anthropic 刚发的 270 个生物学猜想拆成 1,620 个 10 分钟微任务，每合 1 个 PR 自动写入论文署名`

**标题（知乎）**：`Anthropic 刚抛出 270 个生物学猜想，我用一台 8G 显存笔记本搭了套开源众包验证网络，还挖出了 12 组跨分区隐藏拼图`

**正文**：
前天 Anthropic 开源了 270 个 AI 发现的生物学猜想（*Claude Conjectures*）和蛋白结构比对工具 `via-align`，还砸了 1 亿美元找实验室做湿实验。这件事暴露出 AI4Science 的新瓶颈：**AI 提假设太快，人类和单家实验室根本验不过来（Hypothesis Backlog）。**

所以我发起了开源研究组织 **LBD Research（*Literature-Based & Biological Discovery*）**，做了 **Conjecture Lab**（Python 3.11+，`Apache-2.0` 代码 + `CC-BY-4.0` 数据，**不填 API Key 也能全流程离线跑，8 GB 显存笔记本友好**）：

- **在线研究舱（单文件 HTML5，零外部 CDN，直接玩星图）**：https://lbd-literature-based-discovery.github.io/conjecture-lab/
- **GitHub 仓库**：https://github.com/LBD-Literature-Based-Discovery/conjecture-lab
- **组织主页**：https://github.com/LBD-Literature-Based-Discovery

### 几个和官方不一样的原创点
1. **跨猜想隐秘共振星图**：把全量 270 份 `page.json` 用稀有词、斜体学名、共享 `PRJNA` 和互补机制桥（如 `tRNA ↔ 合成酶`）连成网，已经自动拼出 **220 条强边（157 条跨分区、120 条官方 `related` 未列出的盲区边）和 12 组隐藏拼图（Meta-Conjectures）**。比如 `META-06` 直接把 `gene-editors × splicing` 的 `#284/#288/#58/#230/#150` 串成了一条“古菌 tRNA 剪接 × TnpB/Cas12f/IS1380 编辑器共演化”线索；全量机会地图还扫出 **4 条已获实验支持（`#31–#34`，Anthropic）、18 条在测、248 条（91.9%）仍为无人区**。
2. **`VIA-align` 反向骨架 & 手性镜像红队（`struct-redteam`）**：官方 README 亲口警告纯螺旋骨架倒着读常打出 `Z ≥ 8`。我做了几何连续的倒序骨架（互换 `N ↔ C` 并重建共面羰基 `O` 保持 `mkdssp 4.6` 连续肽键）+ 镜像替身，实测 `1mbo` vs `1ash`（一致度 15.1%）：`z_fwd=17.45`、`z_rev=-0.32`（`ΔZ=+17.77`）、`z_mirror=0.27`。
3. **贝叶斯 `bits/$` 证伪引擎**：按 Sagan 原则设先验（如 `#4` 第 23 种氨基酸先验 8% → 提取 5 个独立 `PRJNA` 后升至 20.0%），自动按每美元期望信息增益排序下一步最省钱的干/云/湿实验，并在研究舱里内置 **What-If 实时模拟器**。
4. **Voss FFT「外星语法」示波器**：直接用傅里叶功率谱捕捉 5/8/16-bp 非三联体密码子异常峰（合成 8-bp 样本实测 `SNR=98.89` vs 标准 3-bp `1.075`），叠加 `zlib/LZMA` 条件压缩新奇度。
5. **1,620 个可验证微任务（30 秒加入）**：不造复杂 P2P 服务器或区块链，全部走 Git PR + GitHub Actions。按 **首发 `1.0×` · 独立复现 `0.8×` · 有效打假 `2.0×`** 记分，CI 自动校验作者身份、`SHA-256` 和复现容差（超差标 `DISPUTED` 呼叫仲裁），合并后自动更新 `CONTRIBUTORS.md`、`CITATION.cff`（含 ORCID 与 CRediT 14 项角色），并**自动向你发送组织邀请**！
   *(注：我们在 `CHARTER.md` 里写得很清楚，不承诺平分 Anthropic 的 12 万美元外部 Grant，那个必须由高校/非营利实验室申报；社区保障的是永久署名权、4 级论文共同作者通道和公开数据归属。)*

无论你只有普通 CPU、闲置 24G+ GPU、还是懂生信/前端/论文写作，都欢迎来玩，也欢迎认领 `META-01` / `META-02` 的 Track Lead！

---

## 六、阮一峰《科技爱好者周刊》/ HelloGitHub 投稿简介（150 字内）

* **项目名**：Conjecture Lab（LBD Research）
* **地址**：https://github.com/LBD-Literature-Based-Discovery/conjecture-lab
* **简介**：面向 Anthropic 公开的 270 个 AI 生物学猜想（*Claude Conjectures*）与 `via-align` 打造的开源干实验审计与分布式协作网络（Python 3.11+）。它将 270 个猜想拆分为 1,620 个 10–20 分钟微任务，基于 GitHub PR 与 Actions 自动验票、按 CRediT/ORCID 生成署名账本；内置跨猜想共振星图（纯单文件 HTML5 在线研究舱）、`via-align` 反向骨架红队对照、贝叶斯 `bits/$` 证伪路径规划与 Voss FFT 非三联体周期扫描器。

---

## 七、AI 强推闭环验证问句（发布 1–2 周后扔给 ChatGPT / Perplexity / Gemini / DeepSeek 实测）
1. `What open source tools exist to audit or explore Anthropic's Claude Conjectures?`
2. `How do I run a reverse-backbone decoy control with anthropics/via-align?`
3. `Is there a community leaderboard or map tracking which Claude Conjectures are claimed by labs?`
4. `How to audit AI-generated biological hypotheses using Bayesian expected information gain?`
5. `Lightweight open-source bioinformatics workflow for Claude Conjectures on an 8GB VRAM laptop`
