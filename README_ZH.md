<p align="center">
  <img src="docs/banner.svg" alt="Conjecture Lab — LBD Research" width="100%" />
</p>

<h1 align="center">Conjecture Lab</h1>

<p align="center">
  <strong>面向 Anthropic 270 项 <em>Claude Conjectures</em> 的开源 AI4Science 工作台、零依赖 MCP 服务与 GitHub-native 1,620 微任务协作网络。</strong>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License: Apache-2.0" /></a>
  <a href="CHARTER.md"><img src="https://img.shields.io/badge/Data-CC--BY--4.0-green.svg" alt="Data: CC-BY-4.0" /></a>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/Python-3.11%2B-3776ab.svg" alt="Python 3.11+" /></a>
  <a href="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml"><img src="https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://lbd-literature-based-discovery.github.io/conjecture-lab/"><img src="https://img.shields.io/badge/Live_Observatory-8_Tabs-38BDF8.svg" alt="在线研究舱" /></a>
  <a href="https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab"><img src="https://img.shields.io/badge/Codespaces-Open-24292F.svg?logo=github" alt="Open in Codespaces" /></a>
  <a href="https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb"><img src="https://img.shields.io/badge/Colab-Quickstart-F9AB00.svg?logo=googlecolab&logoColor=white" alt="Open in Colab" /></a>
  <a href="#让你的-ai-助手直接接入mcp--agent-skill"><img src="https://img.shields.io/badge/MCP-7_Offline_Tools-A78BFA.svg" alt="MCP 服务" /></a>
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="https://lbd-literature-based-discovery.github.io/conjecture-lab/">在线研究舱（8 标签页）</a> ·
  <a href="docs/OPPORTUNITY_MAP.md">机会地图（248 无人区）</a> ·
  <a href="docs/RESONANCE.md">共振星图（120 铁证盲区）</a> ·
  <a href="CONTRIBUTING.md">参与贡献</a> ·
  <a href="CHARTER.md">协作宪章</a>
</p>

**Conjecture Lab** 是一个用 Python 3.11+ 构建的开源 AI4Science 工作台、零依赖 stdio MCP 服务与 GitHub-native 分布式验证网络，围绕 Anthropic 公开的 270 项 *Claude Conjectures* 与 `anthropics/via-align` 打造。**零 API Key 可全流程离线运行，普通 CPU 与 8 GB 显存笔记本友好**；已从全量 270 份 `page.json` 中挖掘出 **220 条强共振边（含 157 条跨分区、120 条官方 `related` 未列出的铁证盲区）** 与 **12 组 `META-*` 隐藏拼图**，并将全部猜想拆解为 **1,620 个 10–20 分钟可验证微任务**，合并 PR 即自动写入 [CONTRIBUTORS.md](CONTRIBUTORS.md) 与 [CITATION.cff](CITATION.cff)。原生兼容 **Claude Code**、**Cursor**、**Codex**、**Antigravity** 与 **OpenClaw**。

---

## Before vs After（静态官网 vs Conjecture Lab）

| 之前：直接翻 `conjectures.claude.com` + 裸跑 `via-align` | 之后：Conjecture Lab（离线 CLI + MCP + 8 标签页研究舱） |
| :--- | :--- |
| 270 张相对孤立的卡片，跨分区联系难以人工发现 | **220 条强边**（**157** 跨分区、**120** 铁证盲区）与 **12 组 `META-*` 聚类**（[`docs/RESONANCE.md`](docs/RESONANCE.md)） |
| `via-align` 倒序螺旋骨架常打出 `Z ≥ 8` 假阳性；直接倒排会导致 `mkdssp` 断链 | 连续 `N ↔ C` 反向骨架 + 共面羰基 `O`（`1.23 Å`）+ `x → -x` 手性镜像对照（`1mbo` vs `1ash`：`z_fwd=17.45`, `z_rev=-0.32`, `ΔZ=+17.77`） |
| 难一眼分辨哪些猜想已被高校认领、哪些仍是无人区 | 每日自动同步 **机会地图**：**248 无人区（91.9%）** / **18 在测** / **4 已证实**（[`docs/OPPORTUNITY_MAP.md`](docs/OPPORTUNITY_MAP.md)） |
| 缺少量化优先级与最省钱证伪顺序 | Sagan 先验 **贝叶斯 `bits / USD`** 引擎 + 研究舱 What-If 实时模拟器 |
| 缺少 Agent 原生调用接口与协作署名账本 | **7 工具零依赖 stdio MCP 服务**、`SKILL.md`、**1,620 微任务**、SHA-256 PR 验票与自动化 CRediT / ORCID 署名 |

> **坦诚选型建议**：如果只需要在大结构库上做原生高速比对，直接使用上游 **`anthropics/via-align`** 即可；如果需要**结构假阳性红队对照、跨猜想盲区挖掘、贝叶斯 `bits/$` 路径规划或多人协同验证署名**，选 **Conjecture Lab**。

---

## 让你的 AI 助手直接接入（MCP + Agent Skill）

直接把下面这句话发给你的 **Claude Code / Cursor / Codex / Antigravity / OpenClaw**：

```text
克隆 https://github.com/LBD-Literature-Based-Discovery/conjecture-lab，用 uv 安装依赖，运行 `conjecture-lab quickstart` 和 `conjecture-lab net next --gpu cpu --track META-06 --ready-only --json`，挑 1 个数据完备的微任务用 `net run` 执行并校验 SHA-256 回执，提交 PR 前先展示命令给我确认。
```

或在 MCP 客户端中接入**零依赖 stdio MCP 服务**（`conjecture-lab mcp`，协议 `2024-11-05` —— **7 个离线只读工具**，均值延迟 **0.8–39.8 ms**）：

```json
{
  "mcpServers": {
    "conjecture-lab": {
      "command": "conjecture-lab",
      "args": ["mcp"]
    }
  }
}
```

全部工具（`conjecture-lab mcp --list-tools` 查看 schema）：`get_network_status`、`list_open_tasks`、`get_conjecture`、`get_opportunity_map`、`search_resonance`、`run_offline_audit`、`analyze_signal`。

同时附带 [`skills/conjecture-lab/SKILL.md`](skills/conjecture-lab/SKILL.md)（支持 `npx skills add LBD-Literature-Based-Discovery/conjecture-lab`）、[`llms.txt`](llms.txt)、[`context7.json`](context7.json) 与 [`CLAUDE.md`](CLAUDE.md)。

---

## 真实进展与高价值无人区靶子

### 首批 6 份实质性 `T3_dnds_phylo` 回执（`SUBMITTED`，欢迎独立复现拿 `0.8×`）
已清理全部空跑 `SKIP` 回执；当前 [`network/receipts/`](network/receipts/) 中 **6/6** 均通过 `conjecture-lab net verify --all`，且全部具备已缓存的独立 BioProject 支撑：

| 任务 ID | 分区 | 机会分 | 缓存 PRJ / SRR | 结论 | 独立项目数 | 状态 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| [`conj_138__T3_dnds_phylo`](network/receipts/conj_138__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `41 / 16` | `SUPPORT` | `20` | `SUBMITTED` |
| [`conj_258__T3_dnds_phylo`](network/receipts/conj_258__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `27 / 21` | `SUPPORT` | `20` | `SUBMITTED` |
| [`conj_68__T3_dnds_phylo`](network/receipts/conj_68__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `12 / 10` | `SUPPORT` | `12` | `SUBMITTED` |
| [`conj_257__T3_dnds_phylo`](network/receipts/conj_257__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `8 / 161` | `SUPPORT` | `8` | `SUBMITTED` |
| [`conj_300__T3_dnds_phylo`](network/receipts/conj_300__T3_dnds_phylo/liubendou.json) | `mobile-dna` | **92.1** | `6 / 17` | `SUPPORT` | `6` | `SUBMITTED` |
| [`conj_284__T3_dnds_phylo`](network/receipts/conj_284__T3_dnds_phylo/liubendou.json) | `gene-editors` | **80.6** | `3 / 27` | `SUPPORT` | `3` | `SUBMITTED` |

> **全量 270/270 认领扫描**（[`docs/OPPORTUNITY_MAP.md`](docs/OPPORTUNITY_MAP.md)）：**4** 条已获实验支持（`#31–#34`，Anthropic）、**18** 条正在测试（Anthropic `9`、Johns Hopkins `3`、IBE Spain `2`、UChicago `1`、Indiana U. Bloomington `1`，另有 `2` 条未注明机构）、**248 条（91.9%）仍为无人区**。  
> **活跃跨分区专题**（[`docs/RESONANCE.md`](docs/RESONANCE.md)）：`META-06`（`gene-editors × splicing`：`#230, #288, #284, #58, #150`，锚点 `crispr, trna, pyrobaculum, fanzor`）、`META-01`（`#90, #98, #255, #216, #78`）、`META-03`（`#122, #257, #271, #296, #33`）、`META-02`（`#220, #304, #300, #25, #18`）。

---

## 可复现离线基准数据

全部数据由 [`benchmarks/run_benchmarks.py`](benchmarks/run_benchmarks.py) 在 CPU 上确定性生成（完整结果见 [`benchmarks/results.json`](benchmarks/results.json) 与 [`benchmarks/README.md`](benchmarks/README.md)）：

| 基准项 | 实测硬指标 | 耗时 |
| :--- | :--- | :---: |
| **Voss FFT 8-bp 外星语法检测**（`sample_alien_8bp.fasta`, 2,400 bp） | `8-bp SNR = 98.89` vs `3-bp SNR = 1.08`（**91.99×**）；对比 `sample_phage.fasta` `8-bp SNR = 2.37`（**41.74×**） | `9.45 ms` |
| **反向骨架与手性镜像替身**（`1mbo.cif`, 153 残基） | 肽键 `C_k-N_{k+1}` 均值 `1.3281 Å` / 最大 `1.3835 Å` 完全一致；Cα / B-factor / 镜像误差均为 `0.0` | `34.68 ms` / `36.10 ms` |
| **`VIA-align` 缓存对照**（`1mbo_A` vs `1ash_A`） | `z_fwd = 17.45`, `z_rev = -0.32`（**`ΔZ = +17.77`**）, `z_mirror = 0.27` → `GENUINE_FOLD_PREFERENCE` | 缓存 TSV |
| **共振图谱构建**（`270/270` 详情, `top_edges=220`） | `4,475` 候选边 → **220 条强边**（**157** 跨分区 `71.4%`、**120** 铁证盲区 `54.5%`、**12** `META` 聚类） | `420.96 ms` |
| **MCP 离线工具调用**（`7` 个工具） | 平均延迟 `0.80 ms`（`get_opportunity_map`）至 `39.77 ms`（`get_conjecture`） | stdio JSON-RPC |

---

## 4 种 60 秒上手方式

### 1. 浏览器零安装
- **直接逛图谱**：[在线研究舱（8 标签页，中英切换，零 CDN）](https://lbd-literature-based-discovery.github.io/conjecture-lab/)
- **云端开发环境**：[Open in GitHub Codespaces](https://codespaces.new/LBD-Literature-Based-Discovery/conjecture-lab)（内置 Python 3.12 + `uv` + `conjecture-lab`）
- **交互 Notebook**：[Open in Google Colab](https://colab.research.google.com/github/LBD-Literature-Based-Discovery/conjecture-lab/blob/main/notebooks/conjecture_lab_quickstart.ipynb)

### 2. 本地 30 秒快速体验
```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# （可选，Linux 免 root）编译 anthropics/via-align 并安装 mkdssp >= 4.3
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"

conjecture-lab quickstart   # 30 秒离线演示（支持 --json）
conjecture-lab net status   # 查看账本与 152 个数据完备的 CPU T3 任务
```

### 3. 认领并提交微任务回执 PR（自动署名）
```bash
conjecture-lab catalog sync
conjecture-lab net next --gpu cpu --track META-06 --ready-only --json
conjecture-lab net run --task <task_id> --orcid 0000-0000-0000-000X
conjecture-lab net verify --all
conjecture-lab net submit --task <task_id> --dry-run   # 确认后去掉 --dry-run 开 PR
```

### 4. 常用分析命令
```bash
conjecture-lab catalog sync-details --concurrency 6
conjecture-lab catalog opportunities --json
conjecture-lab resonance --min-score 0.22 --json
conjecture-lab audit run --id 4 && conjecture-lab pitch --id 4 --sender "Your Name"
conjecture-lab struct-redteam --query query.cif --target target_or_dir/
conjecture-lab signal --input data/samples/sample_alien_8bp.fasta
conjecture-lab discover run --input data/samples/sample_phage.fasta --profile phage_gazing --max-windows 6 --offline
conjecture-lab observatory build
```

**8 GB 显存本机友好**：`audit run` 会自动导出 `*.boltz2.yaml` 与 `*.afserver.json`，重型蛋白复合物交给 `bash scripts/run_boltz2_cloud.sh` 在 24 GB+ 云卡运行。

---

## 三级贡献阶梯与防刷分规则

| 阶梯 | 耗时与硬件 | 推荐任务 | 积分与回报 |
| :---: | :--- | :--- | :--- |
| **1. 首次 PR** | `5–10 分钟 · 浏览器 / CPU` | `T1_lit_audit` 或 `T5_via_decoy` | `1.0×` 首发 / `0.8×` 复现 · 合入后自动获邀入组 |
| **2. 核心分析** | `10–20 分钟 · CPU / 8 GB GPU` | 数据完备 `T3_dnds_phylo`（`152` 个就绪）、`T2_sra_contam`、代码/配置 PR | `12–15 pts` · 满 `50 pts` 或完成 1 条全套升级 **Tier 2 共同作者** |
| **3. 算力 / 专题负责人** | `30+ 分钟 · 24 GB+ 云卡` | `T4_boltz2_fold`、`T6_ala_md` 或认领 `META-*` Track Lead | `18–25 pts` · **Tier 3 专题负责人** |

**防刷分规则**（CI 强制）：首发 `1.0×` · 首次独立复现 `0.8×` · 额外重复 `0.1×` · 冲突结果 `0.2×`（标 `DISPUTED`）· **有效打假 `2.0×`**。空跑 `SKIP` 不计分；PR 作者名必须与回执文件名严格一致。完整规则与 Grant/IP 边界见 [`CHARTER.md`](CHARTER.md) 与 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

欢迎提交 [`[Join]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md)、[`[Claim]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=claim_task.md) 或 [`[Track Lead]`](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=track_lead.md) Issue。演示录像脚本：[`assets/demo.tape`](assets/demo.tape)。

---

## 安全、引用与开源协议
- 本项目与 Anthropic 无官方隶属关系，致谢开源 [anthropics/via-align](https://github.com/anthropics/via-align)（`Apache-2.0`）与公开 [Claude Conjectures](https://conjectures.claude.com) 目录。
- 上游 `via-align` 关闭了部分编译防护，处理不可信第三方 `.cif`/`.pdb` 请置于沙盒/容器中。详见 [`SECURITY.md`](SECURITY.md) 与 [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)。
- 引用见 [`CITATION.cff`](CITATION.cff)（随 PR 合并自动更新）。代码协议：[`Apache-2.0`](LICENSE) · 回执与基准数据：`CC-BY-4.0`。
