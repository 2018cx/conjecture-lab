# Conjecture Lab — Agent 规则

## 定位与技术栈
- 面向个人研究者的 AI4Science 一体化工作台（Python 3.11+，`typer` / `rich` / `duckdb` / `biopython` / `pydantic` / `scipy`），围绕 *Claude Conjectures* 与 `VIA-align` 构建，支持方向 2（六关干实验审计）与方向 1（四层发现机）。
- 虚拟环境：`.venv/`；本地工具：`.local/bin/via-align`；配置：`configs/default.yaml` 与 `configs/profiles/`；源码：`src/conjecture_lab/`；测试：`tests/`。

## 常用命令
- 激活环境：`source .venv/bin/activate && export PATH="$PWD/.local/bin:$PATH"`
- 环境体检：`conjecture-lab doctor`
- 离线单测：`pytest -q`
- 离线冒烟审计：`conjecture-lab audit run --input data/samples/sample_conjecture_fridge.json --offline`
- 离线发现机：`conjecture-lab discover run --input data/samples/sample_phage.fasta --profile phage_gazing --max-windows 6 --offline`
- 构建研究舱：`conjecture-lab observatory build`（产物：`data/runs/observatory/index.html`）

## 硬禁忌
1. **8 GB 显存限制**：本机仅跑轻量 CPU 与 `VIA-align`；长蛋白/复合物（> `local_esmfold_max_len=400`）一律导出 `*.boltz2.yaml` / `*.afserver.json` 交给云卡脚本 `scripts/run_boltz2_cloud.sh`，严禁在本机硬跑重型结构预测。
2. **禁止烧光 Token / API 额度**：修改发现机时保留 `configs/default.yaml` 中的四层漏斗配额；默认先用 `--offline`（heuristic 模式）验证逻辑。
3. **二进制安全**：上游 `via-align` 关闭了部分编译防护，处理来源不明的第三方 `.cif`/`.pdb` 或索引时请在隔离沙盒/容器中执行。
4. **严禁提交 `.env` / 密钥**：只维护 `.env.example`。

## 当前重点
- 保持离线全流程与 CI 全绿，优先跑出 1–2 个经得起外部复验的真实干实验审计/共振盲区案例。
