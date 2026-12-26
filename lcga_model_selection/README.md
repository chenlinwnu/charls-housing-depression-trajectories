# LCGA model selection (corrected free mixing proportions) — with Mplus 8.3 verification

2026-12-26. 依据 `WorkBuddy_LMR_BLRT补算任务单_1225.md` 第二节“前置问题”与 `WorkBuddy_今日最新执行意见_先补算后定类数_1226.md`。
最终结论见上一级目录 `LCGA_Mplus复核与模型选择结论_1226.md`；本文只记录工程与文件。

## 背景

原 `analysis/upstream/lcga_core.py` 的 `posterior()` 在无协变量时用 `joint = ll - log(K)`
（即把混合比例 π_k 固定为 1/K），`fit()` 的 M 步只更新各类 β0、β1 与 s²，不更新 π_k；
而 `metrics()` 的自由参数按 `3K + (K-1)` 计（含 K−1 个比例参数）。因此旧结果的似然是
“等比例先验”模型的似然，却按“自由比例”模型计 AIC/BIC，两者不一致。

本目录把 EM 的 M 步改为 π_k = mean_i posterior_ik（自由混合比例），用 Python 重新拟合 K=1–5，
并在 Mplus 8.3 中独立复算（同一数据、同一模型设定），逐项交叉验证后提取正式 TECH11/TECH14。

其余设定：三点线性增长 t = 0/2/4；类内截距、斜率方差固定为 0（LCGA）；
类内残差方差跨时点相等、类间自由，残差协方差 0；FIML；n = 1,910。

## Python 拟合（自由 π）

| 文件 | 内容 |
|---|---|
| `lcga_free_core.py` | 修正后的 LCGA 核心（自由 π；EM） |
| `run_fit.py` / `run_fit.log` | K=1–5 多起点拟合、独立起点复现、梯度与 Hessian 检查 |
| `fit_summary.csv` / `fit_params.json` | Python 拟合汇总与参数 |
| `input_y1910.csv` | 固定输入（ID + 2011/2013/2015 CES-D-10），SHA-256 记入 manifest |
| `posterior_k3.csv` | 修正后 K=3 的个体后验概率与最大后验类别 |
| `compare.py` → `compare_*.csv`、`preview_corrected_k3_*.csv` | 旧（π=1/K）与新（自由 π）对比、K=3 归属交叉表、下游影响预览 |
| `blrt.py` → `blrt_summary.csv` / `blrt_results.json` / `blrt_log.txt` | 自由 π 模型的 Python 补充参数化自助 LRT（非正式），K=2–5 vs K−1，B=500；p=(count+1)/(B+1) |
| `make_source_data.py` → `LCGA_model_selection_source_data.xlsx` | 第一轮 Source Data 汇总工作簿 |

## Mplus 8.3 复核（正式 TECH11 / TECH14）

| 文件 | 内容 |
|---|---|
| `mplus_runs/lcga_k1.out` … `lcga_k5.out` | 首轮运行：`STARTS = 1000 200`、`LRTBOOTSTRAP = 1000`、`LRTSTARTS = 0 0 40 8` |
| `mplus_runs/lcga_k3_lrt100.out`、`lcga_k4_lrt100.out` | 增强起点复跑：`LRTSTARTS = 0 0 100 20`、`LRTBOOTSTRAP = 1000` |
| `mplus_runs/lcga_k5_lrt100b2000.out` | 增强起点与自助次数：`LRTSTARTS = 0 0 100 20`、`LRTBOOTSTRAP = 2000` |
| `parse_mplus.py` | 解析 `.out` → `mplus_fit_summary.csv`、`mplus_lmr_blrt_summary.csv`、`mplus_vs_python.csv`、`mplus_all_runs_summary.csv`；并把正式检验并入 `lmr_blrt_status_summary.csv` |
| `finalize_mplus.py` | 将正式检验并入 `candidate_evidence.csv`、`fit_summary_K1_K5_full.csv`；向 `run_manifest.json` 追加 `mplus_verification` 块 |
| `mplus_fit_summary.csv` | K=1–5 Mplus 拟合（含 TECH11/TECH14 汇总） |
| `mplus_lmr_blrt_summary.csv` | K=2–5 主运行的 VLMR / adjusted LMR / BLRT（统计量、P、有效次数、失败数、局部极大警告数） |
| `mplus_vs_python.csv` | Mplus 与 Python 的逐项差值（LL、AIC/BIC/aBIC、π、指派、β、s²、类内 AvePP） |
| `mplus_all_runs_summary.csv` | 全部完成的 Mplus 运行（首轮 + 复跑）并列，用于审慎核查起点/自助次数敏感性 |
| `lcga_data.dat` | Mplus 输入（3 列 y11 y13 y15，缺失 −999，n=1,910；个人层数据，勿上传公共仓库） |
| `mplus_templates/` | 最早准备的参考模板（实际运行的输入见 `mplus_runs/*.inp`；首轮模板未含 `LRTBOOTSTRAP`/`LRTSTARTS`） |

要点：
- Mplus 8.3（64-bit，`D:/Program Files/Mplus/Mplus.exe`）逐项复现 Python 自由 π 解：
  K=1–5 的 LL 差 ≤0.0004，AIC/BIC/aBIC/Entropy 相同到 0.001，π 差 ≤1e−5，类别指派 100% 相同，β0/β1/s² 与类内 AvePP 相同到 0.001。
- 正式检验（主运行）：
  - 2 vs 1：VLMR P<0.0001，adjusted LMR 1113.087（P<0.0001），BLRT P<0.0001（有效 1000/1000）。
  - 3 vs 2：VLMR P<0.0001，adjusted LMR 175.979（P<0.0001），BLRT P<0.0001（有效 990/1000，10 次未收敛，无局部极大警告）。
  - 4 vs 3：VLMR P=0.0073，adjusted LMR 71.602（P=0.0083），BLRT P<0.0001（有效 979/1000，21 次未收敛，无局部极大警告）。
  - 5 vs 4：VLMR P=0.7229，adjusted LMR 34.762（P=0.7264，不显著），BLRT P=0.0076（B=2000，有效 1973/2000，27 次未收敛；**Mplus 警告 1113/1973 个抽样未复现 5 类最佳 LL、P 值可能受局部极大影响**）。
- 首轮 5 vs 4：BLRT P=0.0061（有效 986/1000，725/986 被局部极大警告）；起点增至 100 20、B 增至 2000 后 P=0.0076，结论方向不变（显著但带警告），且 adjusted LMR 始终不显著（P=0.7264）。
- 结论：K=3 不成立；推荐 K=4（最小类 8.9%，n=146）；K=5 不宜采用（adjusted LMR 不支持、解不稳、极小类 3.7% n=69、BLRT 带局部极大警告）。详见 `../LCGA_Mplus复核与模型选择结论_1226.md`。

## 第二轮证据包（Python 稳定性、并列证据）

| 文件 | 内容 |
|---|---|
| `evidence_pack.py` | 重算后验并生成证据表（运行后会先重置 Mplus 列为占位，须再做第 3 步） |
| `posterior_validation.csv` | 从 `fit_params.json` 重算后验与 `fit_summary.csv` 的一致性 |
| `fit_summary_K1_K5_full.csv` | K=1–5 完整拟合表（含 Mplus TECH11/TECH14 列） |
| `candidate_evidence.csv` | K=3/4/5 并列证据表（含 Mplus 正式检验行） |
| `stability_summary.csv` | 起点命中率、独立复现率、众数、次优差距、Hessian、边界标记 |
| `class_morphology_K1_K5.csv` | 各类参数、预测/实测均值、≥10 比例、分类确定性 |
| `candidate_preview_env.csv` | 基线环境构成描述性预览（无检验、不用于选类） |
| `lmr_blrt_status_summary.csv` | Python 补充 BLRT 与 Mplus 正式 TECH11/TECH14 逐层并列 |
| `recommendation.json` | Mplus 复核后的推荐（K=4，待 PI 批准）、支持/反证/风险 |
| `LCGA模型选择证据包_1226.xlsx` / `make_evidence_xlsx.py` | 审阅工作簿（12 表：说明、并列证据、拟合、稳定性、形态、环境预览、LMR/BLRT、建议、Mplus 拟合/检验/比较/全部运行） |
| `run_manifest.json` / `run_log.txt` | 输入与全部输出哈希、软件版本、settings、Mplus 验证块 |

## 复现顺序

```bash
cd "E:/毕业以后的心理学院/韩祚君的研究指导方案/5-Nature Communication/analysis/lcga_model_selection"
PY="E:/毕业以后的心理学院/venv/Scripts/python.exe"
# 1) Python 拟合与自助（已保存结果；重跑会覆盖同名文件）
"$PY" run_fit.py && "$PY" compare.py && "$PY" blrt.py && "$PY" make_source_data.py && "$PY" make_mplus_dat.py
# 2) Python 证据包（会把 Mplus 列重置为占位）
"$PY" evidence_pack.py
# 3) 解析 Mplus .out 并合并正式检验、重建工作簿
"$PY" parse_mplus.py
"$PY" finalize_mplus.py
"$PY" make_evidence_xlsx.py
```

环境：Python 3.8.8、NumPy 1.24.4、pandas 2.0.3、openpyxl；Mplus 8.3（64-bit，单线程；该版本不接受 `PROCESSES` 选项）。
Mplus 运行输入与完整 `.out` 均已保存在 `mplus_runs/`；运行哈希见 `run_manifest.json` 的 `mplus_verification` 块。
