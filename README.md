<p align="center">
  <img src="docs/banner.svg" alt="Conjecture Lab — LBD Research" width="100%" />
</p>

# Conjecture Lab

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776ab.svg)](pyproject.toml)
[![CI](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/actions/workflows/ci.yml)

[English Documentation](README_EN.md)

面向个人开发者与独立研究者的 **AI4Science 一体化工作台与 GitHub-native 协作网络**，围绕 Anthropic 公开的 *Claude Conjectures*（270 项生物学猜想）与 `VIA-align` 构建，融合 **方向 2（干实验审计）**、**方向 1（迷你 AI 科学发现机）** 与 **1,620 个可验证微任务众包网络** —— **零 API Key 可离线全流程运行，8 GB 显存笔记本友好**。

> **🤝 30 秒加入 LBD 协作网络，每次贡献都永久署名！**  
> 由 **LBD Research（*Literature-Based & Biological Discovery*）** 发起。我们把 270 条猜想拆成了 **1,620 个 10–20 分钟的确定性微任务**（支持 `--track META-02` 按专题论文抱团）。每合并 1 个带 `SHA-256` 的回执 PR，GitHub Actions 自动校验作者身份与数据、按 **首发 `1.0×` / 独立复现 `0.8×` / 有效打假 `2.0×`** 计分，并自动写入 [CONTRIBUTORS.md](CONTRIBUTORS.md)、[CITATION.cff](CITATION.cff) 与 [在线研究舱](https://lbd-literature-based-discovery.github.io/conjecture-lab/)。详见 [CHARTER.md](CHARTER.md)（4 级署名阶梯 / CRediT / `CC-BY-4.0` / Grant 与 IP 边界）与 [org-profile/](org-profile/README.md)（组织主页迁移套件）。
> ```bash
> conjecture-lab net next --gpu cpu --track META-02                # 按硬件与专题抱团挑任务
> conjecture-lab net run --task conj_4__T1_lit_audit --orcid 0000-0000-0000-000X   # 一键运行+打包+验票
> conjecture-lab net submit --task conj_4__T1_lit_audit            # 一键开 PR，CI 自动验票；合入后自动获邀加入组织！
> ```
> 想先加入组织再挑任务？直接点此 [**提交 `[Join]` 入组申请**](https://github.com/LBD-Literature-Based-Discovery/conjecture-lab/issues/new?template=join_org.md)。

---

## 核心创新（为什么不只是简单复刻？）

1. **270 条猜想「隐秘共振图谱」+ 机会地图**（`resonance` / `catalog sync-details` / `catalog opportunities`）
   - 用 TF-IDF 稀有词 + 共享斜体学名/实体 + 共享 `PRJNA`/`GCA` 测序项目 + **互补机制桥**（如 `tRNA ↔ synthetase`、`repeat ↔ nuclease`、`intein ↔ retrotransposon`）将孤立卡片连成网。
   - 精确区分 **`official_known`（官方已关联）**、**`verified_blind_spot`（双方已缓存详情且互不在 `body.related` 的铁证盲区）** 与 **`unverified_blind_spot`**，自动聚合成跨分区 **Meta-Conjectures（隐藏拼图）**。
   - 批量并发缓存全量 270 条 `page.json`，自动提取认领机构（如 `Being tested by ...`），输出 **「已认领大学 vs 无人区黄金靶子」机会地图**，帮个人研究者与年轻 PI 精准锁定还没被抢走的 12 万美元 Grant 候选。
2. **`VIA-align` 反向骨架 & 手性镜像红队对照**（`struct-redteam`）
   - 直接针对 Anthropic 官方 `via-align` README 指出的已知伪影（纯螺旋/重复骨架倒着读仍常打出高 Z-score）。
   - 生成**几何连续的倒序骨架（retro-backbone）**：严格沿原 C-α 轨迹倒排残基并互换 `N ↔ C`、按理想肽平面重建共面羰基 `O`（1.23 Å），保证 `mkdssp >= 4.3` 识别连续肽键不产生假断链，并完整保留精确小数 B-factor（pLDDT）；同步生成手性镜像替身（`x → -x`）。
   - 自动计算 `ΔZ = z_fwd - z_rev` 并输出增强 TSV，直接联动 Gate 5 裁决与贝叶斯似然比修正（拦下螺旋假阳性）。
3. **信息论 + Voss FFT「外星语法」探测**（`signal` / `discover` Layer-0）
   - `zlib`/`lzma` 条件压缩新奇度（NCD，**天然跨学科**）；
   - **Voss FFT 碱基周期功率谱**：直接捕捉 **5-bp / 8-bp / 16-bp 非三联体密码子** 异常尖峰并对比标准 3-bp 编码 SNR；
   - Chargaff 第二宇称律破缺（PR2）与 CGR 4-mer 指纹。
4. **贝叶斯证伪引擎 & `bits/$` 最省钱证伪路径**（`audit` / `pitch`）
   - 遵循 Sagan 原则设先验（如改写遗传密码先验 8%），叠加每关似然比（LR）与 DNA/结构红队盲测；
   - 计算每个未做干/云/湿实验的 **每美元期望信息增益（`EIG bits / USD`）**，给出“花最少钱最快一刀毙命”的下一步；
   - 配套 `pitch` 命令一键生成中英文 PI 冷邮件与 12 万美元 Grant 联合申请书骨架。
5. **五席科学陪审团 + 零依赖单文件研究舱**（`discover` Layer-3 / `observatory build`）
   - `Advocate`（辩方）/ `Skeptic`（控方，5 题一票否决）/ `Artifact Hunter`（鉴假师）/ `Evolutionist`（演化席）/ `Analogy Hunter`（跨学科类比猎手，**反向挖掘合成生物学/密码学/工程脑洞**）。
   - 一键输出**零外部 CDN 的单文件 HTML5 研究舱**（6 大交互标签页：共振星图、隐藏拼图 Meta 榜、贝叶斯 What-If 实时模拟器、FFT/NCD 示波器、发现漏斗与陪审团、机会地图）。

---

## 快速安装

```bash
git clone https://github.com/LBD-Literature-Based-Discovery/conjecture-lab.git
cd conjecture-lab

# 1. 创建 Python 3.12 环境并安装
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# 2. （可选，推荐）无 root 编译 anthropics/via-align 并通过 micromamba 安装 mkdssp >= 4.3
bash scripts/setup_tools.sh
export PATH="$PWD/.local/bin:$PATH"

# 3. （可选）配置三档 LLM API Key（支持 OpenAI / DeepSeek / OpenRouter / Gemini / Ollama / Anthropic）
#    不配置时自动使用 heuristic 模式离线零费用运行
cp .env.example .env

# 4. 环境体检
conjecture-lab doctor
```

---

## 常用命令

```bash
# --- 1. 同步目录、全量详情与机会地图 ---
conjecture-lab catalog sync
conjecture-lab catalog sync-details --concurrency 6   # 并发断点缓存 270 条 page.json
conjecture-lab catalog opportunities                  # 生成无人区黄金靶子与认领机构排行
conjecture-lab resonance --min-score 0.22             # 挖掘跨分区盲区共振与 Meta-Conjectures

# --- 2. 方向 2：六关干实验审计 + 贝叶斯 bits/$ 证伪 + Grant 合作信 ---
conjecture-lab audit run --id 4                       # 第 23 种氨基酸
conjecture-lab audit run --id 22                      # 鲨鱼 GPR139
conjecture-lab audit run --input data/samples/sample_conjecture_fridge.json --offline
conjecture-lab pitch --id 4 --sender "Your Name"      # 生成中英文 PI 冷邮件与 Grant 骨架

# --- 3. VIA-align 反向骨架红队对照 ---
conjecture-lab struct-redteam --query query.cif --target target_or_dir/

# --- 4. 外星语法信号示波器 & 方向 1 四层发现机 ---
conjecture-lab signal --input data/samples/sample_alien_8bp.fasta
conjecture-lab discover run --input data/samples/sample_phage.fasta --profile phage_gazing --max-windows 6 --offline
conjecture-lab discover run --input data/samples/sample_materials.jsonl --profile generic_anomaly --max-windows 5 --offline
conjecture-lab discover calibrate --dataset data/samples/calibration_set.json

# --- 5. 一键生成离线单文件交互研究舱 ---
conjecture-lab observatory build
# 用浏览器打开 data/runs/observatory/index.html
```

### 8 GB 显存本机友好策略
`audit run` 会自动为蛋白/核酸/小分子复合物导出 `*.boltz2.yaml` 与 `*.afserver.json`；本机只跑轻量 CPU 与 `VIA-align`，重型复合物可一键丢到 24 GB+ 云卡运行：
```bash
bash scripts/run_boltz2_cloud.sh data/runs/audits/<run_id>/cloud_jobs
```

---

## 安全与致谢
- 本项目使用并致谢 Anthropic 开源的 [via-align](https://github.com/anthropics/via-align)（Apache 2.0）及公开的 [Claude Conjectures](https://conjectures.claude.com) 目录。
- 注意 `via-align` 上游为追求性能关闭了部分二进制防护（stack protector / FORTIFY / PIE），处理来源不明的第三方结构文件或预建索引时请在隔离沙盒/容器中运行。
- 本项目与 Anthropic 无任何官方隶属关系。License：[Apache-2.0](LICENSE)。
