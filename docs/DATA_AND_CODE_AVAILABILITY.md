# Draft availability statements for the manuscript

The repository is public at https://github.com/chenlinwnu/charls-housing-depression-trajectories. Only the Zenodo archive DOI remains to be inserted after minting (the bracketed `[DOI / Zenodo record]` placeholders). Update the repository URL in this file, `README.md` and `CITATION.cff` if the repository is ever renamed.

## Data availability (English, for submission)

> The data analysed in this study are available from the China Health and Retirement Longitudinal Study (CHARLS), National School of Development, Peking University (https://charls.pku.edu.cn), to researchers who register and agree to the CHARLS data use agreement. We used the 2011, 2013 and 2015 waves. Because the data use agreement does not permit redistribution of participant-level records, the derived individual-level analysis files cannot be deposited in a public repository; they can be regenerated from the original CHARLS files with the cohort-construction scripts (`upstream/`) and `01_build_master.py` in the accompanying code repository. Aggregate data supporting the findings, including all values plotted in Figs. 1–5 and reported in Tables 1–3, are provided as Source Data files (Table 1–3 Source Data) and in the repository's aggregate results (`results_*.json`, `numbers.json`).

## Code availability (English, for submission)

> All analysis code (Python 3.8.8; NumPy 1.24.4, pandas 2.0.3, SciPy 1.10.1, statsmodels 0.14.1, matplotlib 3.7.5) is available at https://github.com/chenlinwnu/charls-housing-depression-trajectories and archived at [DOI / Zenodo record]. The repository contains the cohort and residential-environment score construction, the free-proportion latent class growth model implementation (K = 4 main model), the multinomial logistic, one-step and sensitivity models, and the code that generates every figure and table. The one-step joint model is reported as an exploratory numerical estimate only: its covariance in the anxiety-proxy specification was near-singular (smallest Hessian eigenvalue ~2.3e-8) and Mplus 8.3 one-step fits did not converge to a stable non-degenerate solution. Model selection (K = 1–5) and the Vuong–Lo–Mendell–Rubin, adjusted Lo–Mendell–Rubin and bootstrap likelihood-ratio tests were performed in Mplus 8.3 (TYPE = MIXTURE, ESTIMATOR = MLR, TECH11/TECH14) and cross-checked against the Python implementation (all |ΔLL| ≤ 0.0004; identical modal class assignment).

## 中文对照（用于当前中文底稿的 Data / Code Availability 两节）

**数据可得性。** 本研究数据来自中国健康与养老追踪调查（CHARLS，北京大学国家发展研究院，https://charls.pku.edu.cn）2011、2013、2015 年三波。研究者在注册并同意 CHARLS 数据使用协议后可申请获取原始数据；协议不允许再分发个体层记录，故本研究生成的个体层分析文件不放入公共仓库，可用代码仓库中 `upstream/` 的队列构建脚本与 `01_build_master.py` 从原始 CHARLS 文件重建。支持全部图表结论的聚合数据以 Source Data 文件（Table 1–3 Source Data）及仓库中的聚合结果（`results_*.json`、`numbers.json`）提供。

**代码可得性。** 全部分析代码（Python 3.8.8；NumPy 1.24.4、pandas 2.0.3、SciPy 1.10.1、statsmodels 0.14.1、matplotlib 3.7.5）见 https://github.com/chenlinwnu/charls-housing-depression-trajectories，并在 [DOI / Zenodo 归档号] 长期存档；含队列与环境评分构建、自由比例潜类别增长模型实现（主模型 K=4）、多项 Logistic、一步法联合模型与敏感性分析，以及全部图表生成代码（一步法联合模型因协方差近奇异仅作探索性数值估计，Mplus 8.3 一步法拟合未收敛至稳定非退化解）；模型选择（K=1—5）与 VLMR、校正 LMR、BLRT 在 Mplus 8.3（TYPE=MIXTURE，ESTIMATOR=MLR，TECH11/TECH14）中完成，并与 Python 实现交叉核对（|ΔLL|≤0.0004，最大后验指派一致）。

## Checklist before submission

- [x] Repository is public (https://github.com/chenlinwnu/charls-housing-depression-trajectories).
- [x] Tagged release `v1.2.1` pushed (1226 full-draft review corrections: direction, annual slopes, non-prespecified main model, exploratory one-step).
- [ ] Enable the Zenodo–GitHub integration, archive `v1.2.1`, mint a DOI and insert it above (replacing the two `[DOI / Zenodo record]` placeholders).
- [x] Filled the Code Availability repository/licence placeholders (repository URL, MIT licence, v1.2.1 tag, Mplus 8.3 model-selection statement) and the Data Availability section (CHARLS application URL https://charls.pku.edu.cn and waves 2011/2013/2015; no data-version placeholder remained).
- [ ] Insert the Zenodo DOI in Code Availability once minted.
- [ ] Confirm the final repository name and update `CITATION.cff`, `README.md` and this file if renamed.
- [ ] Remove internal working appendices from the manuscript (figure/style specification and the pre-submission checklist pages).
