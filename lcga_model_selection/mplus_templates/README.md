# Mplus 模板（历史参考；正式运行见 `mplus_runs/`）

本目录的 `lcga_k1.inp`–`lcga_k5.inp` 是最初为有 Mplus 环境准备的参考模板（`STARTS = 500 100`，K≥2 含 `TECH11 TECH14`）。
2026-12-26 Mplus 8.3 安装后，**实际运行的输入与输出保存在 `../mplus_runs/`**，本目录模板未直接作为最终运行文件：

- 正式主运行（首轮）：`mplus_runs/lcga_k1.out` … `lcga_k5.out`，`STARTS = 1000 200`、`LRTBOOTSTRAP = 1000`、`LRTSTARTS = 0 0 40 8`。
- 增强起点复跑：`lcga_k3_lrt100.out`、`lcga_k4_lrt100.out`（`LRTSTARTS = 0 0 100 20`、B=1000）；`lcga_k5_lrt100b2000.out`（`LRTSTARTS = 0 0 100 20`、B=2000）。

模型设定（两软件一致）：三点线性增长（t = 0/2/4）；类内截距、斜率方差固定 0（LCGA）；
类内残差方差跨时点相等、类间自由（`y11 y13 y15 (g);`）；残差协方差 0；类别比例自由估计（Mplus `TYPE = MIXTURE` 默认）；FIML。
Mplus 8.3 语法要点：`TECH11`/`TECH14` 写在 `OUTPUT`；`LRTBOOTSTRAP`/`LRTSTARTS` 写在 `ANALYSIS`；该版本不接受 `PROCESSES`。
